"""Uji penyelesaian Persamaan Diophantine ax + by = c."""

import math
import unittest

from diosolve.diophantine import equation_text, solve_diophantine


def brute_solutions(a, b, c, window=60):
    """Semua (x, y) bulat dengan |x| ≤ window yang memenuhi ax + by = c (y dicari dari x)."""
    out = []
    for x in range(-window, window + 1):
        rest = c - a * x
        if b == 0:
            if rest == 0:
                out.extend((x, y) for y in range(-3, 4))
        elif rest % b == 0:
            out.append((x, rest // b))
    return out


class TestManualExamples(unittest.TestCase):
    def test_172x_20y_1000(self):
        # Contoh buku Rosen; dihitung manual di laporan.
        sol = solve_diophantine(172, 20, 1000)
        self.assertTrue(sol.solvable)
        d = sol.data
        self.assertEqual((d["d"], d["x0"], d["y0"], d["p"], d["q"]), (4, 500, -4250, 5, 43))
        self.assertEqual(d["positive_count"], 1)
        lo, hi = d["positive_range"]
        self.assertEqual((lo, hi), (-99, -99))
        self.assertEqual((500 + 5 * lo, -4250 - 43 * lo), (5, 7))

    def test_no_solution_6x_9y_10(self):
        sol = solve_diophantine(6, 9, 10)
        self.assertFalse(sol.solvable)
        self.assertEqual(sol.data["d"], 3)
        self.assertIn("tidak memiliki solusi", sol.conclusion[0])
        self.assertIn("9 atau 12", sol.tip)

    def test_3x_5y_7(self):
        # Manual: 1 = 2·3 − 1·5 ⇒ x₀ = 14, y₀ = −7; x = 14 + 5t, y = −7 − 3t; tidak ada solusi positif.
        sol = solve_diophantine(3, 5, 7)
        d = sol.data
        self.assertEqual((d["x0"], d["y0"], d["p"], d["q"]), (14, -7, 5, 3))
        self.assertEqual(d["positive_count"], 0)

    def test_negative_coefficient(self):
        # −12x + 18y = 30: d = 6, 6 = 18 − 12 ⇒ x' = 1, y' = 1 ⇒ (x₀, y₀) = (5, 5)
        sol = solve_diophantine(-12, 18, 30)
        d = sol.data
        self.assertEqual((d["d"], d["x0"], d["y0"]), (6, 5, 5))
        self.assertIsNone(d["positive_count"])  # tak hingga banyak
        self.assertTrue(any("Menyesuaikan tanda" in s.title for s in sol.steps))

    def test_zero_coefficient(self):
        sol = solve_diophantine(0, 5, 10)
        self.assertTrue(sol.solvable)
        self.assertEqual(sol.data["y0"], 2)
        self.assertFalse(solve_diophantine(0, 5, 7).solvable)

    def test_c_zero(self):
        sol = solve_diophantine(4, 6, 0)
        self.assertEqual((sol.data["x0"], sol.data["y0"]), (0, 0))

    def test_steps_have_explanations(self):
        for args in [(172, 20, 1000), (6, 9, 10), (-7, -3, 5)]:
            sol = solve_diophantine(*args)
            for step in sol.steps:
                self.assertTrue(step.reason, step.title)
                self.assertTrue(step.formula, step.title)
                self.assertTrue(step.substitution, step.title)
                self.assertTrue(step.result, step.title)
            self.assertTrue(sol.conclusion)

    def test_equation_text(self):
        self.assertEqual(equation_text(12, -18, 30), "12x − 18y = 30")
        self.assertEqual(equation_text(-1, 1, -5), "−x + y = −5")


class TestExhaustive(unittest.TestCase):
    """Bandingkan solver dengan pencarian brute force untuk banyak persamaan kecil."""

    def test_all_small_equations(self):
        for a in range(-12, 13):
            for b in range(-12, 13):
                if a == 0 and b == 0:
                    continue
                for c in range(-30, 31):
                    sol = solve_diophantine(a, b, c)
                    g = math.gcd(a, b)
                    brute = brute_solutions(a, b, c)
                    self.assertEqual(sol.solvable, c % g == 0, (a, b, c))
                    self.assertEqual(sol.solvable, bool(brute), (a, b, c))
                    if not sol.solvable:
                        continue
                    d = sol.data
                    x0, y0, p, q = d["x0"], d["y0"], d["p"], d["q"]
                    self.assertEqual(a * x0 + b * y0, c)
                    for t in range(-3, 4):  # setiap anggota solusi umum memenuhi persamaan
                        self.assertEqual(a * (x0 + p * t) + b * (y0 - q * t), c)
                    for x, y in brute:  # setiap solusi brute force tercakup oleh solusi umum
                        if p != 0:
                            self.assertEqual((x - x0) % p, 0, (a, b, c, x, y))
                            t = (x - x0) // p
                        else:
                            self.assertEqual(x, x0)
                            t = (y0 - y) // q
                        self.assertEqual((x0 + p * t, y0 - q * t), (x, y))

    def test_positive_counts(self):
        for a in range(1, 13):
            for b in range(1, 13):
                for c in range(0, 80):
                    sol = solve_diophantine(a, b, c)
                    expected = sum(
                        1 for x in range(1, c // a + 1) if c - a * x > 0 and (c - a * x) % b == 0
                    )
                    got = sol.data.get("positive_count", 0) if sol.solvable else 0
                    self.assertEqual(got, expected, (a, b, c))

    def test_positive_infinite_when_signs_differ(self):
        for a, b, c in [(3, -5, 1), (-4, 6, 2), (7, -7, 0)]:
            sol = solve_diophantine(a, b, c)
            self.assertIsNone(sol.data["positive_count"], (a, b, c))
            lo, hi = sol.data["positive_range"]
            t = lo if lo is not None else hi
            x, y = sol.data["x0"] + sol.data["p"] * t, sol.data["y0"] - sol.data["q"] * t
            self.assertTrue(x > 0 and y > 0 and a * x + b * y == c)

    def test_large_numbers(self):
        a, b, c = 987654321987654321, 123456789123456789, 9
        sol = solve_diophantine(a, b, c)
        if sol.solvable:
            self.assertEqual(a * sol.data["x0"] + b * sol.data["y0"], c)
        else:
            self.assertNotEqual(c % math.gcd(a, b), 0)


if __name__ == "__main__":
    unittest.main()
