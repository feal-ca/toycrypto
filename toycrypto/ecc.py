"""Textbook elliptic-curve arithmetic over F_p, for toy sizes only.

Curve: y^2 = x^3 + a x + b over F_p, p an odd prime. Points are (x, y) tuples;
the point at infinity is None. Affine coordinates, one modular inverse per add:
slow, but short and easy to check.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass

from .numth import is_prime, random_prime

O = None  # point at infinity


@dataclass(frozen=True)
class Curve:
    p: int
    a: int
    b: int

    def is_on(self, P) -> bool:
        if P is O:
            return True
        x, y = P
        return (y * y - (x * x * x + self.a * x + self.b)) % self.p == 0

    def neg(self, P):
        if P is O:
            return O
        return (P[0], (-P[1]) % self.p)

    def add(self, P, Q):
        if P is O:
            return Q
        if Q is O:
            return P
        p = self.p
        x1, y1 = P
        x2, y2 = Q
        if x1 == x2:
            if (y1 + y2) % p == 0:
                return O
            lam = (3 * x1 * x1 + self.a) * pow(2 * y1, -1, p) % p
        else:
            lam = (y2 - y1) * pow(x2 - x1, -1, p) % p
        x3 = (lam * lam - x1 - x2) % p
        return (x3, (lam * (x1 - x3) - y1) % p)

    def mul(self, k: int, P):
        if k < 0:
            return self.mul(-k, self.neg(P))
        R = O
        while k:
            if k & 1:
                R = self.add(R, P)
            P = self.add(P, P)
            k >>= 1
        return R

    def random_point(self, rng: random.Random):
        p = self.p
        while True:
            x = rng.randrange(p)
            rhs = (x * x * x + self.a * x + self.b) % p
            y = sqrt_mod(rhs, p)
            if y is not None:
                if rng.random() < 0.5:
                    y = (-y) % p
                return (x, y)

    def points(self):
        """All affine points, by brute force. Only for tiny p (plots, tests)."""
        p = self.p
        squares: dict[int, list[int]] = {}
        for y in range(p):
            squares.setdefault(y * y % p, []).append(y)
        out = []
        for x in range(p):
            for y in squares.get((x * x * x + self.a * x + self.b) % p, []):
                out.append((x, y))
        return out


def sqrt_mod(n: int, p: int):
    """Square root mod an odd prime p (Tonelli-Shanks), or None."""
    n %= p
    if n == 0:
        return 0
    if pow(n, (p - 1) // 2, p) != 1:
        return None
    if p % 4 == 3:
        return pow(n, (p + 1) // 4, p)
    q, s = p - 1, 0
    while q % 2 == 0:
        q //= 2
        s += 1
    z = 2
    while pow(z, (p - 1) // 2, p) != p - 1:
        z += 1
    m, c, t, r = s, pow(z, q, p), pow(n, q, p), pow(n, (q + 1) // 2, p)
    while t != 1:
        i, t2 = 0, t
        while t2 != 1:
            t2 = t2 * t2 % p
            i += 1
        b = pow(c, 1 << (m - i - 1), p)
        m, c, t, r = i, b * b % p, t * b * b % p, r * b % p
    return r


def order_in_hasse(E: Curve, P):
    """Multiples m of ord(P) with p+1-2sqrt(p) <= m <= p+1+2sqrt(p).

    Baby-step giant-step over the Hasse interval, ~sqrt(4 sqrt p) steps.
    """
    p = E.p
    w = 2 * math.isqrt(p) + 2
    lo, hi = p + 1 - w, p + 1 + w
    m = math.isqrt(hi - lo) + 1
    baby = {}
    R = O
    for j in range(m):  # R = jP
        key = R
        baby.setdefault(key, []).append(j)
        R = E.add(R, P)
    step = E.neg(E.mul(m, P))  # -mP
    found = []
    Q = E.mul(lo, P)  # want (lo + i m + j) P = O  <=>  jP = -(lo + i m) P
    Q = E.neg(Q)
    for i in range((hi - lo) // m + 2):
        for j in baby.get(Q, ()):
            cand = lo + i * m + j
            if lo <= cand <= hi:
                found.append(cand)
        Q = E.add(Q, step)
    return sorted(set(found))


def random_prime_order_curve(bits: int, rng: random.Random):
    """A random curve over a `bits`-bit prime field whose group order n is prime.

    Returns (E, G, n). Since n is prime and n > 4 sqrt(p) for p > 30, n is the
    only multiple of ord(G) in the Hasse interval, so finding it gives #E.
    """
    while True:
        p = random_prime(bits, rng)
        a, b = rng.randrange(p), rng.randrange(p)
        if (4 * a ** 3 + 27 * b * b) % p == 0:
            continue
        E = Curve(p, a, b)
        G = E.random_point(rng)
        ms = order_in_hasse(E, G)
        if len(ms) == 1 and is_prime(ms[0]) and E.mul(ms[0], G) is O:
            return E, G, ms[0]
