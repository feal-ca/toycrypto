"""Point additions per second: one core alone, and all logical CPUs at once.

The ECDLP runs in run.py share the machine with other jobs, and this laptop mixes
performance and efficiency cores, so their per-op times vary ~2x. This gives two
clean rates for converting operation counts into time.

    python3 -m experiments.throughput
"""
from __future__ import annotations

import json
import os
import random
import time
from multiprocessing import Pool
from pathlib import Path

from toycrypto.ecc import random_prime_order_curve

SECONDS = 20.0


def worker(seed):
    rng = random.Random(seed)
    E, G, n = random_prime_order_curve(48, rng)
    # Same work as one rho step: add a precomputed point to a moving point.
    steps = [E.mul(rng.randrange(n), G) for _ in range(20)]
    X = E.mul(rng.randrange(n), G)
    ops, t0 = 0, time.perf_counter()
    while True:
        for _ in range(10_000):
            X = E.add(X, steps[X[0] % 20])
        ops += 10_000
        dt = time.perf_counter() - t0
        if dt > SECONDS:
            return ops / dt


def main():
    single = worker(1)
    k = os.cpu_count() or 1
    with Pool(k) as pool:
        rates = pool.map(worker, range(100, 100 + k))
    res = dict(single_core_ops_per_sec=single, all_cpus=k, all_cpus_ops_per_sec=sum(rates),
               per_process_min=min(rates), per_process_max=max(rates), seconds_each=SECONDS)
    out = Path(__file__).resolve().parent.parent / "data" / "throughput.json"
    out.write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
