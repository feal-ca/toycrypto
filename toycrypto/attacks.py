"""Textbook attacks: factoring a semiprime, and the elliptic-curve discrete log.

Every function returns (answer, operations) so experiments can report work done
as well as wall-clock time.
"""
from __future__ import annotations

import math
import random

from .ecc import O, Curve


# ---------- factoring ----------

def trial_division(N: int):
    """Smallest factor of N by trial division. Operations = divisions tried."""
    if N % 2 == 0:
        return 2, 1
    ops = 1
    d = 3
    r = math.isqrt(N)
    while d <= r:
        ops += 1
        if N % d == 0:
            return d, ops
        d += 2
    return N, ops


def pollard_rho_factor(N: int, rng: random.Random):
    """A nontrivial factor of composite N, Pollard rho with Brent's cycle finding.

    Operations = evaluations of f(x) = x^2 + c mod N.
    """
    if N % 2 == 0:
        return 2, 1
    ops = 0
    while True:
        y, c, m = rng.randrange(1, N), rng.randrange(1, N), 128
        g, r, q = 1, 1, 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % N
            ops += r
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % N
                    q = q * abs(x - y) % N
                ops += min(m, r - k)
                g = math.gcd(q, N)
                k += m
            r *= 2
        if g == N:  # batch overshot: redo step by step
            while True:
                ys = (ys * ys + c) % N
                ops += 1
                g = math.gcd(abs(x - ys), N)
                if g > 1:
                    break
        if g != N:
            return g, ops


# ---------- elliptic-curve discrete log ----------

def bsgs_ecdlp(E: Curve, G, Q, n: int):
    """k with kG = Q, n = ord(G). Baby-step giant-step: ~2 sqrt(n) additions, sqrt(n) memory."""
    m = math.isqrt(n) + 1
    table = {}
    R = O
    for j in range(m):
        table.setdefault(R, j)
        R = E.add(R, G)
    step = E.neg(E.mul(m, G))
    ops = m
    S = Q
    for i in range(m + 1):
        j = table.get(S)
        if j is not None:
            return (i * m + j) % n, ops
        S = E.add(S, step)
        ops += 1
    raise ValueError("no discrete log found")


def pollard_rho_ecdlp(E: Curve, G, Q, n: int, rng: random.Random, branches: int = 20):
    """k with kG = Q, n = ord(G) prime. Pollard rho with an r-adding walk and
    Floyd cycle finding: ~sqrt(pi n / 2) steps expected, constant memory.

    Operations = point additions done by both walkers (three per iteration).
    """
    while True:
        # Precomputed steps M_i = c_i G + d_i Q; partition by x mod branches.
        cs = [rng.randrange(n) for _ in range(branches)]
        ds = [rng.randrange(n) for _ in range(branches)]
        Ms = [E.add(E.mul(c, G), E.mul(d, Q)) for c, d in zip(cs, ds)]

        def step(X, a, b):
            i = 0 if X is O else X[0] % branches
            return E.add(X, Ms[i]), (a + cs[i]) % n, (b + ds[i]) % n

        a0, b0 = rng.randrange(n), rng.randrange(n)
        X = E.add(E.mul(a0, G), E.mul(b0, Q))
        tort = (X, a0, b0)
        hare = (X, a0, b0)
        ops = 0
        while True:
            tort = step(*tort)
            hare = step(*step(*hare))
            ops += 3
            if tort[0] == hare[0]:
                break
        _, a1, b1 = tort
        _, a2, b2 = hare
        # a1 G + b1 Q = a2 G + b2 Q  =>  (b1 - b2) k = a2 - a1 (mod n)
        db = (b1 - b2) % n
        if db == 0:
            continue  # useless collision, restart with a new walk
        k = (a2 - a1) * pow(db, -1, n) % n
        return k, ops
