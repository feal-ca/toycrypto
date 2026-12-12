import random
import unittest

import numpy as np

from toycrypto import lwe
from toycrypto.attacks import bsgs_ecdlp, pollard_rho_ecdlp, pollard_rho_factor, trial_division
from toycrypto.ecc import O, Curve, order_in_hasse, random_prime_order_curve, sqrt_mod
from toycrypto.numth import is_prime, random_semiprime

# Textbook example: y^2 = x^3 + 2x + 2 over F_17, G = (5, 1) has order 19.
E17 = Curve(17, 2, 2)
G17 = (5, 1)
MULTIPLES_17 = [(5, 1), (6, 3), (10, 6), (3, 1), (9, 16), (16, 13), (0, 6), (13, 7),
                (7, 6), (7, 11), (13, 10), (0, 11), (16, 4), (9, 1), (3, 16), (10, 11),
                (6, 14), (5, 16)]


class TestNumberTheory(unittest.TestCase):
    def test_is_prime_against_sieve(self):
        sieve = [True] * 5000
        sieve[0] = sieve[1] = False
        for i in range(2, 71):
            if sieve[i]:
                for j in range(i * i, 5000, i):
                    sieve[j] = False
        self.assertEqual([n for n in range(5000) if is_prime(n)], [n for n in range(5000) if sieve[n]])
        self.assertFalse(is_prime(3215031751))  # strong pseudoprime to bases 2, 3, 5, 7
        self.assertTrue(is_prime(2 ** 61 - 1))

    def test_sqrt_mod(self):
        for p in (13, 17, 97, 10007, 2 ** 31 - 1):
            for n in range(1, 60):
                r = sqrt_mod(n, p)
                if r is None:
                    self.assertEqual(pow(n, (p - 1) // 2, p), p - 1)
                else:
                    self.assertEqual(r * r % p, n % p)


class TestCurve(unittest.TestCase):
    def test_multiples_match_textbook_table(self):
        R = O
        for expected in MULTIPLES_17:
            R = E17.add(R, G17)
            self.assertEqual(R, expected)
            self.assertTrue(E17.is_on(R))
        self.assertIs(E17.add(R, G17), O)
        self.assertIs(E17.mul(19, G17), O)
        self.assertEqual(E17.mul(7, G17), MULTIPLES_17[6])

    def test_point_count_and_hasse_order(self):
        self.assertEqual(len(E17.points()) + 1, 19)
        self.assertEqual(order_in_hasse(E17, G17), [19])

    def test_group_laws_random(self):
        rng = random.Random(1)
        E, G, n = random_prime_order_curve(24, rng)
        for _ in range(50):
            a, b = rng.randrange(n), rng.randrange(n)
            self.assertEqual(E.add(E.mul(a, G), E.mul(b, G)), E.mul(a + b, G))
            self.assertEqual(E.mul(a, E.mul(b, G)), E.mul(a * b % n, G))

    def test_prime_order_curve_matches_brute_force(self):
        rng = random.Random(2)
        for _ in range(5):
            E, G, n = random_prime_order_curve(12, rng)
            self.assertTrue(is_prime(n))
            self.assertEqual(len(E.points()) + 1, n)


class TestAttacks(unittest.TestCase):
    def test_factoring(self):
        rng = random.Random(3)
        for bits in (20, 32, 48, 64):
            N, p, q = random_semiprime(bits, rng)
            f, _ = pollard_rho_factor(N, rng)
            self.assertIn(f, (p, q))
            self.assertEqual(f * (N // f), N)
            if bits <= 32:
                d, _ = trial_division(N)
                self.assertEqual(d, p)

    def test_ecdlp_recovers_planted_key(self):
        rng = random.Random(4)
        for bits in (16, 24, 32):
            E, G, n = random_prime_order_curve(bits, rng)
            k = rng.randrange(1, n)
            Q = E.mul(k, G)
            self.assertEqual(bsgs_ecdlp(E, G, Q, n)[0], k)
            self.assertEqual(pollard_rho_ecdlp(E, G, Q, n, rng)[0], k)


class TestLWE(unittest.TestCase):
    def test_roundtrip(self):
        rng = np.random.default_rng(5)
        pk, sk = lwe.keygen(rng=rng)
        bits = rng.integers(0, 2, 500)
        out = [lwe.decrypt(sk, lwe.encrypt(pk, int(b), rng)) for b in bits]
        self.assertEqual(out, bits.tolist())


if __name__ == "__main__":
    unittest.main()
