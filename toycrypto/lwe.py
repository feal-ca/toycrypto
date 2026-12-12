"""Toy Regev-style LWE encryption of single bits. Teaching sizes, not secure."""
from __future__ import annotations

import numpy as np


def keygen(n: int = 64, m: int = 256, q: int = 3329, sigma: float = 1.0, rng=None):
    rng = rng or np.random.default_rng()
    s = rng.integers(0, q, n)
    A = rng.integers(0, q, (m, n))
    e = np.rint(rng.normal(0, sigma, m)).astype(np.int64)
    b = (A @ s + e) % q
    return (A, b, q), (s, q)


def encrypt(pk, bit: int, rng=None):
    rng = rng or np.random.default_rng()
    A, b, q = pk
    r = rng.integers(0, 2, A.shape[0])  # random subset of the public samples
    u = (r @ A) % q
    v = (r @ b + bit * (q // 2)) % q
    return u, v


def decrypt(sk, ct) -> int:
    s, q = sk
    u, v = ct
    d = (v - u @ s) % q  # = noise + bit * q/2
    return int(q // 4 < d < 3 * q // 4)
