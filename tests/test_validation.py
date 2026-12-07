"""Uji validasi input."""

import unittest

from diosolve.validation import InputError, parse_congruences, parse_diophantine, parse_int


class TestParseInt(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(parse_int("12", "a"), 12)
        self.assertEqual(parse_int("  -5 ", "a"), -5)
        self.assertEqual(parse_int("+7", "a"), 7)
        self.assertEqual(parse_int("−3", "a"), -3)  # tanda minus Unicode

    def test_invalid(self):
        cases = {
            "": "wajib diisi",
            "   ": "wajib diisi",
            "2.5": "bukan desimal",
            "2,5": "bukan desimal",
            "abc": "bilangan bulat",
            "1e3": "bilangan bulat",
            "١٢": "bilangan bulat",  # angka Arab tidak diterima
            "1_000": "bilangan bulat",
            "9" * 19: "terlalu besar",
        }
        for raw, expected in cases.items():
            with self.assertRaises(ValueError, msg=raw) as ctx:
                parse_int(raw, "a")
            self.assertIn(expected, str(ctx.exception), raw)

    def test_min_value(self):
        with self.assertRaises(ValueError) as ctx:
            parse_int("1", "Modulus", min_value=2)
        self.assertIn("minimal 2", str(ctx.exception))


class TestForms(unittest.TestCase):
    def test_diophantine_ok(self):
        self.assertEqual(parse_diophantine({"a": "172", "b": "20", "c": "1000"}), (172, 20, 1000))

    def test_diophantine_errors(self):
        with self.assertRaises(InputError) as ctx:
            parse_diophantine({"a": "x", "b": "", "c": "3"})
        self.assertEqual(ctx.exception.fields, ["a", "b"])
        with self.assertRaises(InputError) as ctx:
            parse_diophantine({"a": "0", "b": "0", "c": "5"})
        self.assertIn("keduanya 0", ctx.exception.messages[0])

    def test_congruences(self):
        self.assertEqual(parse_congruences(["2", "3", "2"], ["3", "5", "7"]), [(2, 3), (3, 5), (2, 7)])
        # baris yang kosong seluruhnya diabaikan
        self.assertEqual(parse_congruences(["2", "", "2"], ["3", "", "7"]), [(2, 3), (2, 7)])
        with self.assertRaises(InputError) as ctx:
            parse_congruences(["2", ""], ["3", ""])
        self.assertIn("minimal 2", ctx.exception.messages[0])
        with self.assertRaises(InputError) as ctx:
            parse_congruences(["2", "1", "4"], ["3", "0", ""])
        self.assertEqual(ctx.exception.fields, ["m2", "m3"])
        with self.assertRaises(InputError):
            parse_congruences(["1"] * 9, ["5"] * 9)


if __name__ == "__main__":
    unittest.main()
