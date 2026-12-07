"""Fungsi bantu untuk menuliskan bilangan dan ekspresi matematika secara rapi.

Semua keluaran berupa teks biasa (Unicode), sehingga aman ditampilkan di HTML
tanpa perlu library matematika tambahan dan tetap bisa dibuka tanpa internet.
"""

from fractions import Fraction

MINUS = "−"  # tanda minus matematis "−"
TIMES = "×"  # tanda kali "×"

_SUBSCRIPT = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def num(x: int) -> str:
    """Tulis bilangan bulat dengan tanda minus matematis: -4 -> "−4"."""
    return f"{MINUS}{-x}" if x < 0 else str(x)


def par(x: int) -> str:
    """Bilangan di dalam kurung bila negatif, untuk perkalian: 3 × (−4)."""
    return f"({num(x)})" if x < 0 else num(x)


def sub(i) -> str:
    """Indeks bawah: sub(12) -> "₁₂"."""
    return str(i).translate(_SUBSCRIPT)


def mul(*factors: int) -> str:
    """Perkalian beberapa bilangan: mul(2, -3, 5) -> "2 × (−3) × 5"."""
    return f" {TIMES} ".join(par(f) for f in factors)


def plus(a: int, b: int) -> str:
    """Penjumlahan dua bilangan dengan tanda yang rapi: plus(5, -3) -> "5 − 3"."""
    return f"{num(a)} {MINUS} {-b}" if b < 0 else f"{num(a)} + {b}"


def lin(c1: int, x1, c2: int, x2) -> str:
    """Kombinasi linear c1 × x1 + c2 × x2.

    ``x1`` dan ``x2`` boleh berupa bilangan atau teks (misalnya ekspresi dalam kurung).
    Contoh: lin(2, 172, -17, 20) -> "2 × 172 − 17 × 20".
    """
    x1s = par(x1) if isinstance(x1, int) else x1
    x2s = par(x2) if isinstance(x2, int) else x2
    first = f"{num(c1)} {TIMES} {x1s}"
    if c2 < 0:
        return f"{first} {MINUS} {-c2} {TIMES} {x2s}"
    return f"{first} + {c2} {TIMES} {x2s}"


def affine(const: int, coef: int, var: str = "t") -> str:
    """Bentuk const + coef·var yang disederhanakan.

    affine(500, 5) -> "500 + 5t", affine(-4250, -43) -> "−4250 − 43t",
    affine(7, 1) -> "7 + t", affine(0, -3) -> "−3t", affine(4, 0) -> "4".
    """
    if coef == 0:
        return num(const)
    mag = abs(coef)
    term = var if mag == 1 else f"{mag}{var}"
    if const == 0:
        return f"{MINUS}{term}" if coef < 0 else term
    sign = MINUS if coef < 0 else "+"
    return f"{num(const)} {sign} {term}"


def decimal_id(value: Fraction, places: int = 2) -> str:
    """Desimal gaya Indonesia (koma sebagai pemisah): Fraction(-4250, 43) -> "−98,84"."""
    rounded = round(value, places)
    text = f"{abs(rounded):.{places}f}".replace(".", ",")
    return f"{MINUS}{text}" if rounded < 0 else text


def frac(numerator: int, denominator: int) -> str:
    """Pecahan yang disederhanakan; bila tidak bulat disertai pendekatan desimal.

    frac(-500, 5) -> "−100", frac(4250, -43) -> "−4250/43 ≈ −98,84".
    """
    value = Fraction(numerator, denominator)
    if value.denominator == 1:
        return num(value.numerator)
    return f"{num(value.numerator)}/{value.denominator} ≈ {decimal_id(value)}"


def congruence(residue: int, modulus: int, var: str = "x") -> str:
    """Tulis kongruensi: congruence(2, 3) -> "x ≡ 2 (mod 3)"."""
    return f"{var} ≡ {num(residue)} (mod {modulus})"
