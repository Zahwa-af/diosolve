"""Uji kebenaran PENJELASAN langkah demi langkah, bukan hanya jawaban akhirnya.

Setiap teks yang tampil (tabel Euclid, rantai substitusi balik, baris "Cek", tabel CRT, dll.)
dipindai; setiap rangkaian "A = B = C" yang seluruhnya berupa ekspresi angka dihitung ulang
dan harus bernilai sama. Setiap baris rantai Bezout juga harus bernilai sama dengan FPB.
"""

import random
import re
import unittest
from fractions import Fraction

from diosolve.congruence import solve_crt
from diosolve.diophantine import solve_diophantine
from diosolve.steps import Chain, Group, MathLines, Table, Text
from diosolve.validation import parse_int

_TOKEN = re.compile(r"\s*(\d+|[-+*/()])")
_RUN = re.compile(r"[0-9\s+−×·/()=]+")
_WORDCHAR = re.compile(r"[A-Za-z0-9₀-₉ᵢⱼₖ'’]")


def evaluate(expr):
    """Nilai ekspresi bilangan bulat (+ − × · / dan kurung), atau None bila bukan ekspresi angka."""
    s = expr.replace("−", "-").replace("×", "*").replace("·", "*").strip()
    if not re.search(r"\d", s):
        return None
    tokens, pos = [], 0
    while pos < len(s):
        m = _TOKEN.match(s, pos)
        if not m:
            return None
        tokens.append(m.group(1))
        pos = m.end()
    i = 0

    def peek():
        return tokens[i] if i < len(tokens) else None

    def take():
        nonlocal i
        i += 1
        return tokens[i - 1]

    def atom():
        t = take()
        if t == "(":
            v = add()
            if take() != ")":
                raise ValueError
            return v
        if t in ("+", "-"):
            v = atom()
            return v if t == "+" else -v
        if t.isdigit():
            return Fraction(int(t))
        raise ValueError

    def mul():
        v = atom()
        while peek() in ("*", "/"):
            v = v * atom() if take() == "*" else v / atom()
        return v

    def add():
        v = mul()
        while peek() in ("+", "-"):
            v = v + mul() if take() == "+" else v - mul()
        return v

    try:
        v = add()
        return v if i == len(tokens) else None
    except (ValueError, ZeroDivisionError, IndexError):
        return None


def equalities(s):
    """Pasangan ruas (kiri, kanan) dari setiap "A = B" yang keduanya ekspresi angka."""
    for m in _RUN.finditer(s):
        run = m.group(0)
        if "=" not in run:
            continue
        parts = run.split("=")
        before = s[: m.start()].rstrip()
        if before.endswith("mod") and not run.startswith("="):
            parts[0] = ""  # "mod 5 = 2": angka 5 milik kata "mod"
        if before and _WORDCHAR.match(before[-1]) and not run.startswith((" ", "=")):
            parts[0] = ""
        after = s[m.end(): m.end() + 1]
        if parts[-1].rstrip().endswith("("):
            parts[-1] = parts[-1].rstrip()[:-1]
        elif after and _WORDCHAR.match(after) and not run.endswith(" "):
            parts[-1] = ""  # "= 5t": angka terakhir melekat pada variabel
        values = [evaluate(p) for p in parts]
        for p1, v1, p2, v2 in zip(parts, values, parts[1:], values[1:]):
            if v1 is not None and v2 is not None:
                yield p1.strip(), v1, p2.strip(), v2


def collect(items, texts, chains):
    for it in items:
        if isinstance(it, Text):
            texts.append(it.text)
        elif isinstance(it, MathLines):
            texts.extend(it.lines)
        elif isinstance(it, Table):
            for row in it.rows:
                for cell in row:
                    texts.extend(cell if isinstance(cell, list) else [cell])
        elif isinstance(it, Chain):
            chains.append(it)
            texts.extend(line.note for line in it.lines)
        elif isinstance(it, Group):
            texts.extend([it.title, it.result])
            collect(it.items, texts, chains)


def explanation_errors(sol):
    """Daftar kesalahan hitung pada seluruh teks penjelasan sebuah solusi."""
    errors, checked = [], 0
    texts = list(sol.problem) + list(sol.conclusion) + list(sol.answer) + [t for p in sol.summary for t in p]
    chains = []
    for step in sol.steps:
        texts += [step.title, step.result] + list(step.formula) + list(step.substitution)
        collect(step.work, texts, chains)
        for part in ("reason", "formula", "substitution", "work", "result"):
            if not getattr(step, part):
                errors.append(f"langkah «{step.title}» tidak punya bagian {part}")
    for t in texts:
        for p1, v1, p2, v2 in equalities(t):
            checked += 1
            if v1 != v2:
                errors.append(f"«{p1} = {p2}» salah ({v1} ≠ {v2}) di: {t}")
        lines = t.split("\n")
        if any(a == b for a, b in zip(lines, lines[1:])):
            errors.append(f"baris berulang: {t}")
    for chain in chains:
        target = evaluate(chain.lines[0].lhs)
        for line in chain.lines:
            checked += 1
            if evaluate(line.rhs) != target:
                errors.append(f"baris substitusi balik «{line.rhs}» ≠ {target}")
    return errors, checked


class TestExplanationArithmetic(unittest.TestCase):
    def assert_clean(self, sol, label):
        errors, checked = explanation_errors(sol)
        self.assertEqual(errors, [], label)
        # Soal tanpa solusi berhenti setelah ±3 langkah, jadi perhitungannya memang sedikit.
        minimum = 6 if sol.solvable else 1
        self.assertGreaterEqual(checked, minimum, f"{label}: hampir tidak ada perhitungan yang diperiksa")

    def test_checker_catches_mistakes(self):
        """Pemeriksa harus benar-benar menangkap kesalahan (uji mutasi)."""
        sol = solve_diophantine(240, 46, 6)
        sol.steps[1].work[0].rows[2][1] = "10 = 1 × 6 + 5"
        sol.steps[-3].work[0].lines[0] = "x₀ = (−9) × 3 = −26"
        errors, _ = explanation_errors(sol)
        self.assertEqual(len(errors), 2, errors)

    def test_manual_examples(self):
        for a, b, c in [(240, 46, 6), (7, -3, 1), (-5, -3, -100), (0, 5, 15), (5, 0, -15), (12, 18, 0),
                        (1, 1, 2), (6, 9, -10), (-12, 18, 30), (20, 172, 1000),
                        (987654321987654321, 123456789123456789, 9)]:
            self.assert_clean(solve_diophantine(a, b, c), f"{a}x + {b}y = {c}")
        for system in [[(1, 3), (4, 5), (6, 7)], [(3, 4), (5, 6), (2, 9)], [(3, 4), (5, 6), (1, 9)],
                       [(0, 3), (0, 5)], [(-1, 4), (100, 7)], [(3, 4), (1, 2)], [(2, 5), (7, 5)],
                       [(123456789, 999999999999999989), (987654321, 1000000000000000003)]]:
            self.assert_clean(solve_crt(system), str(system))

    def test_random_diophantine(self):
        rng = random.Random(7)
        for _ in range(700):
            a, b = rng.randint(-60, 60), rng.randint(-60, 60)
            if a or b:
                c = rng.randint(-300, 300)
                self.assert_clean(solve_diophantine(a, b, c), f"{a}x + {b}y = {c}")
        for _ in range(60):
            a, b, c = (rng.randint(-10 ** 17, 10 ** 17) for _ in range(3))
            self.assert_clean(solve_diophantine(a, b, c), f"{a}x + {b}y = {c}")

    def test_random_crt(self):
        rng = random.Random(11)
        for _ in range(500):
            system = [(rng.randint(-50, 50), rng.randint(2, 30)) for _ in range(rng.randint(2, 5))]
            self.assert_clean(solve_crt(system), str(system))


class TestAuditRegressions(unittest.TestCase):
    """Kesalahan yang ditemukan saat audit dan sudah diperbaiki."""

    def test_crt_zero_solution_conclusion(self):
        sol = solve_crt([(0, 3), (0, 5)])
        text = " ".join(sol.conclusion)
        self.assertIn("x = 15k", text)
        self.assertNotIn("0 + 15k", text)
        self.assertIn("terkecil adalah x = 15", text)
        self.assertIn("berikutnya: 30, 45, 60", text)  # dulu: 15, 30, 45 (15 tertulis dua kali)
        self.assertIn(("Solusi umum", "x = 15k,  k ∈ ℤ"), sol.summary)

    def test_no_division_by_zero_wording(self):
        sol = solve_diophantine(0, 5, 15)
        self.assertFalse(any("(0)" in s for s in sol.steps[1].substitution))

    def test_fraction_not_repeated(self):
        sol = solve_diophantine(240, 46, 6)
        lines = [ln for w in sol.steps[-1].work if isinstance(w, MathLines) for ln in w.lines]
        self.assertIn("t > 27/23 ≈ 1,17", lines)  # dulu: "t > 27/23 = 27/23 ≈ 1,17"
        self.assertFalse(any(a == b for a, b in zip(lines, lines[1:])))

    def test_constant_condition_wording(self):
        sol = solve_diophantine(0, 5, 15)  # y = 3 tidak bergantung pada t
        lines = [ln for w in sol.steps[-1].work if isinstance(w, MathLines) for ln in w.lines]
        self.assertIn("Tidak memuat t dan selalu benar, jadi berlaku untuk setiap t.", lines)

    def test_thousands_separator_message(self):
        with self.assertRaises(ValueError) as ctx:
            parse_int("1.000", "Konstanta c")
        self.assertIn("tulis 1000", str(ctx.exception))
        with self.assertRaises(ValueError) as ctx:
            parse_int("0.125", "Konstanta c")
        self.assertIn("bukan desimal", str(ctx.exception))

    def test_long_input_is_truncated_in_message(self):
        with self.assertRaises(ValueError) as ctx:
            parse_int("x" * 5000, "Koefisien a")
        self.assertLess(len(str(ctx.exception)), 200)


if __name__ == "__main__":
    unittest.main()
