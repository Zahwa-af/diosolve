"""Uji Algoritma Euclid, Identitas Bezout, dan invers modulo."""

import math
import random
import unittest

from diosolve.euclid import bezout, bezout_pair, euclid, extended_gcd, modular_inverse


class TestEuclid(unittest.TestCase):
    def test_manual_172_20(self):
        # Hitungan manual: 172 = 8·20 + 12; 20 = 1·12 + 8; 12 = 1·8 + 4; 8 = 2·4 + 0
        e = euclid(172, 20)
        self.assertEqual(
            [(r.dividend, r.quotient, r.divisor, r.remainder) for r in e.rows],
            [(172, 8, 20, 12), (20, 1, 12, 8), (12, 1, 8, 4), (8, 2, 4, 0)],
        )
        self.assertEqual(e.gcd, 4)

    def test_manual_bezout_172_20(self):
        # Substitusi balik manual: 4 = 2·172 − 17·20
        bz = bezout(euclid(172, 20))
        self.assertEqual((bz.u, bz.v), (2, -17))

    def test_manual_bezout_240_46(self):
        # 240 = 5·46 + 10; 46 = 4·10 + 6; 10 = 1·6 + 4; 6 = 1·4 + 2; 4 = 2·2
        # 2 = −9·240 + 47·46
        e = euclid(240, 46)
        bz = bezout(e)
        self.assertEqual(e.gcd, 2)
        self.assertEqual((bz.u, bz.v), (-9, 47))

    def test_edge_cases(self):
        self.assertEqual(euclid(7, 0).gcd, 7)
        bz = bezout(euclid(7, 0))
        self.assertEqual(bz.u * 7 + bz.v * 0, 7)
        bz = bezout(euclid(12, 4))  # 4 membagi 12 → hanya satu baris
        self.assertEqual((bz.u, bz.v), (0, 1))
        with self.assertRaises(ValueError):
            euclid(0, 0)
        with self.assertRaises(ValueError):
            euclid(-3, 5)

    def test_random_bezout(self):
        rng = random.Random(2026)
        for _ in range(3000):
            a, b = rng.randint(0, 10**6), rng.randint(0, 10**6)
            if a == 0 and b == 0:
                continue
            e, bz, cx, cy = bezout_pair(a, b)
            self.assertEqual(e.gcd, math.gcd(a, b))
            self.assertEqual(cx * a + cy * b, e.gcd)
            g, x, y = extended_gcd(a, b)
            self.assertEqual(g, math.gcd(a, b))
            self.assertEqual(a * x + b * y, g)

    def test_modular_inverse(self):
        self.assertEqual(modular_inverse(35, 3).inverse, 2)  # 35·2 = 70 ≡ 1 (mod 3)
        self.assertEqual(modular_inverse(21, 5).inverse, 1)
        self.assertEqual(modular_inverse(15, 7).inverse, 1)
        self.assertIsNone(modular_inverse(6, 9).inverse)
        rng = random.Random(7)
        for _ in range(2000):
            m = rng.randint(2, 5000)
            a = rng.randint(-10**6, 10**6)
            res = modular_inverse(a, m)
            if math.gcd(a, m) == 1:
                self.assertEqual(a * res.inverse % m, 1 % m)
                self.assertTrue(0 <= res.inverse < m)
            else:
                self.assertIsNone(res.inverse)


if __name__ == "__main__":
    unittest.main()
