"""Uji penyelesaian sistem kongruensi dengan Chinese Remainder Theorem."""

import math
import random
import unittest

from diosolve.congruence import solve_crt


def lcm(values):
    out = 1
    for v in values:
        out = out * v // math.gcd(out, v)
    return out


class TestManualExamples(unittest.TestCase):
    def test_sun_tzu(self):
        # x ≡ 2 (mod 3), x ≡ 3 (mod 5), x ≡ 2 (mod 7)
        # Manual: M = 105; M₁ = 35, y₁ = 2; M₂ = 21, y₂ = 1; M₃ = 15, y₃ = 1
        # x = 2·35·2 + 3·21·1 + 2·15·1 = 233 ≡ 23 (mod 105)
        sol = solve_crt([(2, 3), (3, 5), (2, 7)])
        self.assertTrue(sol.solvable)
        self.assertEqual(sol.data, {"x0": 23, "modulus": 105, "method": "klasik"})
        texts = [s.result for s in sol.steps]
        self.assertIn("M = 105", texts)
        self.assertIn("y₁ = 2,  y₂ = 1,  y₃ = 1", texts)
        self.assertIn("x = 233", texts)

    def test_two_congruences(self):
        # x ≡ 1 (mod 5), x ≡ 3 (mod 7): M = 35, M₁ = 7 (y₁ = 3), M₂ = 5 (y₂ = 3)
        # x = 1·7·3 + 3·5·3 = 66 ≡ 31 (mod 35)
        sol = solve_crt([(1, 5), (3, 7)])
        self.assertEqual((sol.data["x0"], sol.data["modulus"]), (31, 35))

    def test_negative_and_large_residues(self):
        # x ≡ −1 (mod 4) ≡ 3, x ≡ 25 (mod 9) ≡ 7 ⇒ x ≡ 7 (mod 36)
        sol = solve_crt([(-1, 4), (25, 9)])
        self.assertEqual((sol.data["x0"], sol.data["modulus"]), (7, 36))

    def test_general_crt_solvable(self):
        # x ≡ 1 (mod 4), x ≡ 3 (mod 6) ⇒ x ≡ 9 (mod 12)
        sol = solve_crt([(1, 4), (3, 6)])
        self.assertEqual(sol.data, {"x0": 9, "modulus": 12, "method": "umum"})

    def test_general_crt_unsolvable(self):
        # x ≡ 1 (mod 4) memaksa x ganjil, x ≡ 2 (mod 6) memaksa x genap
        sol = solve_crt([(1, 4), (2, 6)])
        self.assertFalse(sol.solvable)
        self.assertIn("tidak memiliki solusi", sol.conclusion[0])
        self.assertIn("x ≡ 1 (mod 2)", sol.conclusion[1])
        self.assertIn("x ≡ 0 (mod 2)", sol.conclusion[1])

    def test_redundant_congruence(self):
        # x ≡ 2 (mod 6) sudah mengakibatkan x ≡ 2 (mod 3)
        sol = solve_crt([(2, 6), (2, 3)])
        self.assertEqual((sol.data["x0"], sol.data["modulus"]), (2, 6))

    def test_steps_have_explanations(self):
        for system in [[(2, 3), (3, 5), (2, 7)], [(1, 4), (3, 6)], [(1, 4), (2, 6)]]:
            sol = solve_crt(system)
            for step in sol.steps:
                self.assertTrue(step.reason, step.title)
                self.assertTrue(step.formula, step.title)
                self.assertTrue(step.substitution, step.title)
                self.assertTrue(step.result, step.title)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            solve_crt([(1, 5)])
        with self.assertRaises(ValueError):
            solve_crt([(1, 5), (2, 1)])


class TestRandomSystems(unittest.TestCase):
    """Bandingkan dengan pencarian brute force atas 0 ≤ x < KPK semua modulus."""

    def test_random(self):
        rng = random.Random(42)
        for _ in range(1500):
            k = rng.randint(2, 4)
            system = [(rng.randint(-30, 30), rng.randint(2, 18)) for _ in range(k)]
            L = lcm(m for _, m in system)
            brute = [x for x in range(L) if all((x - a) % m == 0 for a, m in system)]
            sol = solve_crt(system)
            self.assertEqual(sol.solvable, bool(brute), system)
            if brute:
                self.assertEqual(brute, [sol.data["x0"]], system)
                self.assertEqual(sol.data["modulus"], L, system)

    def test_pairwise_coprime_uses_classic(self):
        sol = solve_crt([(3, 4), (4, 9), (1, 25), (6, 7)])
        self.assertEqual(sol.data["method"], "klasik")
        self.assertEqual(sol.data["modulus"], 4 * 9 * 25 * 7)
        x0 = sol.data["x0"]
        for a, m in [(3, 4), (4, 9), (1, 25), (6, 7)]:
            self.assertEqual(x0 % m, a % m)


if __name__ == "__main__":
    unittest.main()
