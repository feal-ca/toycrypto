"""Run E1 (factoring), E2 (ECDLP) and E3 (toy LWE); write data/*.csv.

Each task is single-threaded; tasks run in parallel on a process pool, so the
times are per-core wall-clock times on a laptop CPU.

    python3 -m experiments.run [--quick]
"""
from __future__ import annotations

import argparse
import csv
import os
import platform
import random
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from toycrypto import lwe
from toycrypto.attacks import bsgs_ecdlp, pollard_rho_ecdlp, pollard_rho_factor, trial_division
from toycrypto.ecc import random_prime_order_curve
from toycrypto.numth import random_semiprime

DATA = Path(__file__).resolve().parent.parent / "data"


def factor_task(args):
    method, bits, seed = args
    rng = random.Random(seed)
    N, p, q = random_semiprime(bits, rng)
    t = time.perf_counter()
    if method == "trial":
        f, ops = trial_division(N)
    else:
        f, ops = pollard_rho_factor(N, rng)
    dt = time.perf_counter() - t
    return dict(method=method, bits=bits, seed=seed, seconds=dt, ops=ops, ok=int(f in (p, q)))


def ecdlp_task(args):
    method, bits, seed = args
    rng = random.Random(seed)
    E, G, n = random_prime_order_curve(bits, rng)
    k = rng.randrange(1, n)
    Q = E.mul(k, G)
    t = time.perf_counter()
    if method == "bsgs":
        found, ops = bsgs_ecdlp(E, G, Q, n)
    else:
        found, ops = pollard_rho_ecdlp(E, G, Q, n, rng)
    dt = time.perf_counter() - t
    return dict(method=method, bits=bits, n_bits=n.bit_length(), seed=seed,
                seconds=dt, ops=ops, ok=int(found == k))


def lwe_run(seed=0, trials=2000):
    """Decryption error rate vs noise width, n=64, m=256, q=3329."""
    rows = []
    for sigma in (0.5, 1, 2, 4, 8, 12, 16, 24, 32):
        rng = np.random.default_rng(seed)
        pk, sk = lwe.keygen(sigma=sigma, rng=rng)
        bits = rng.integers(0, 2, trials)
        wrong = sum(lwe.decrypt(sk, lwe.encrypt(pk, int(b), rng)) != b for b in bits)
        rows.append(dict(sigma=sigma, trials=trials, errors=int(wrong)))
    return rows


def write(name, rows):
    DATA.mkdir(exist_ok=True)
    with open(DATA / name, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote data/{name} ({len(rows)} rows)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="small sizes, for a smoke test")
    ap.add_argument("--reps", type=int, default=8)
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    a = ap.parse_args()

    if a.quick:
        fac = [("trial", b) for b in range(20, 33, 4)] + [("rho", b) for b in range(20, 57, 8)]
        ecd = [("bsgs", b) for b in range(16, 29, 4)] + [("rho", b) for b in range(16, 29, 4)]
    else:
        fac = [("trial", b) for b in range(20, 53, 4)] + [("rho", b) for b in range(20, 97, 4)]
        ecd = [("bsgs", b) for b in range(16, 41, 4)] + [("rho", b) for b in range(16, 49, 4)]
    reps = 2 if a.quick else a.reps
    fac_jobs = [(m, b, 1000 * b + r) for m, b in fac for r in range(reps)]
    ecd_jobs = [(m, b, 1000 * b + r) for m, b in ecd for r in range(reps)]
    # Biggest jobs first so the pool stays busy.
    ecd_jobs.sort(key=lambda j: -j[1])
    fac_jobs.sort(key=lambda j: -j[1])

    print(platform.processor() or platform.machine(), os.cpu_count(), "cores,", a.workers, "workers")
    t0 = time.time()
    with Pool(a.workers) as pool:
        ecd_async = pool.map_async(ecdlp_task, ecd_jobs, chunksize=1)
        fac_rows = pool.map(factor_task, fac_jobs, chunksize=1)
        ecd_rows = ecd_async.get()
    suffix = "_quick" if a.quick else ""
    write(f"e1_factoring{suffix}.csv", sorted(fac_rows, key=lambda r: (r["method"], r["bits"])))
    write(f"e2_ecdlp{suffix}.csv", sorted(ecd_rows, key=lambda r: (r["method"], r["bits"])))
    write(f"e3_lwe{suffix}.csv", lwe_run(trials=300 if a.quick else 2000))
    bad = [r for r in fac_rows + ecd_rows if not r["ok"]]
    print(f"done in {time.time() - t0:.0f}s; failed runs: {len(bad)}")
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
