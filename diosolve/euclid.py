"""Algoritma Euclid, Identitas Bezout, dan invers modulo — beserta jejak langkahnya.

Semua fungsi di sini adalah implementasi langsung dari teori:

* Algoritma Euclid  : r₍ᵢ₋₁₎ = qᵢ·rᵢ + r₍ᵢ₊₁₎, dengan FPB(r₍ᵢ₋₁₎, rᵢ) = FPB(rᵢ, r₍ᵢ₊₁₎).
* Identitas Bezout  : ada bilangan bulat u, v sehingga A·u + B·v = FPB(A, B).
                      u dan v dicari dengan substitusi balik langkah-langkah Euclid.
* Invers modulo     : a·y ≡ 1 (mod m) punya solusi ⇔ FPB(a, m) = 1; y diperoleh dari Bezout.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

from .formatting import MINUS, TIMES, lin, num, par, plus
from .steps import Chain, ChainLine, MathLines, Table, Text


@dataclass
class DivisionRow:
    """Satu baris pembagian Euclid: dividend = quotient × divisor + remainder."""

    index: int
    dividend: int
    divisor: int
    quotient: int
    remainder: int

    def text(self) -> str:
        return f"{self.dividend} = {self.quotient} {TIMES} {self.divisor} + {self.remainder}"


@dataclass
class EuclidResult:
    a: int
    b: int
    rows: List[DivisionRow]
    gcd: int

    def table(self) -> Table:
        return Table(
            # Kolom tidak memakai huruf a, b agar tidak tertukar dengan koefisien/sisa pada soal.
            headers=["Langkah", "Pembagian", "Hasil bagi q", "Sisa r"],
            rows=[[str(r.index), r.text(), str(r.quotient), str(r.remainder)] for r in self.rows],
        )

    def chain_text(self) -> List[str]:
        """Langkah Euclid dalam bentuk baris singkat (untuk sel tabel)."""
        return [r.text() for r in self.rows]


@dataclass
class BezoutResult:
    """A·u + B·v = gcd, disertai langkah substitusi balik."""

    a: int
    b: int
    gcd: int
    u: int
    v: int
    chain: List[ChainLine] = field(default_factory=list)
    note: str = ""

    def check(self) -> str:
        """Baris verifikasi: 2 × 172 + (−17) × 20 = 344 − 340 = 4 ✓."""
        p1, p2 = self.u * self.a, self.v * self.b
        return (
            f"Cek: {par(self.u)} {TIMES} {self.a} + {par(self.v)} {TIMES} {self.b} "
            f"= {plus(p1, p2)} = {num(p1 + p2)} ✓"
        )


def euclid(a: int, b: int) -> EuclidResult:
    """Algoritma Euclid untuk a, b ≥ 0 (tidak keduanya nol), dikerjakan sesuai urutan input."""
    if a < 0 or b < 0:
        raise ValueError("Algoritma Euclid di sini menerima bilangan tak negatif.")
    if a == 0 and b == 0:
        raise ValueError("FPB(0, 0) tidak terdefinisi.")
    rows: List[DivisionRow] = []
    x, y, i = a, b, 1
    while y != 0:
        q, r = divmod(x, y)
        rows.append(DivisionRow(i, x, y, q, r))
        x, y, i = y, r, i + 1
    return EuclidResult(a, b, rows, x)


def bezout(e: EuclidResult) -> BezoutResult:
    """Identitas Bezout dengan substitusi balik dari hasil Algoritma Euclid.

    Misalkan r₀ = A, r₁ = B, dan langkah ke-i adalah r₍ᵢ₋₁₎ = qᵢ·rᵢ + r₍ᵢ₊₁₎ (i = 1..n),
    dengan rₙ = FPB dan r₍ₙ₊₁₎ = 0. Mulai dari langkah n−1:

        FPB = r₍ₙ₋₂₎ − q₍ₙ₋₁₎·r₍ₙ₋₁₎

    lalu berulang kali ganti r₍ₖ₊₁₎ = r₍ₖ₋₁₎ − qₖ·rₖ (k = n−2, …, 1) sampai tersisa A dan B.
    """
    A, B, d, rows = e.a, e.b, e.gcd, e.rows
    n = len(rows)

    if n == 0:  # B = 0, sehingga FPB(A, 0) = A = 1·A + 0·B
        return BezoutResult(
            A, B, d, 1, 0,
            [ChainLine(str(d), lin(1, A, 0, B), f"karena FPB({A}, 0) = {A}")],
            note="Tidak ada langkah pembagian karena salah satu bilangan bernilai 0.",
        )
    if n == 1:  # A = q·B + 0, sehingga FPB = B = 0·A + 1·B
        return BezoutResult(
            A, B, d, 0, 1,
            [ChainLine(str(d), lin(0, A, 1, B), f"karena {B} membagi habis {A}")],
            note="Pembagian pertama sudah bersisa 0, jadi FPB adalah pembaginya.",
        )

    r = [A, B] + [row.remainder for row in rows]  # r[0..n+1]
    q = [0] + [row.quotient for row in rows]  # q[1..n]

    chain: List[ChainLine] = []
    # Mulai dari langkah n−1: r[n−2] = q[n−1]·r[n−1] + r[n]  ⇒  d = r[n−2] − q[n−1]·r[n−1]
    u, v = 1, -q[n - 1]
    chain.append(
        ChainLine(
            str(d),
            lin(u, r[n - 2], v, r[n - 1]),
            f"dari langkah {n - 1}: {rows[n - 2].text()}",
        )
    )
    # Pasangan (u, v) selalu merupakan koefisien dari (r[k], r[k+1]).
    for k in range(n - 2, 0, -1):
        replaced = f"({r[k - 1]} {MINUS} {q[k]} {TIMES} {r[k]})"
        chain.append(
            ChainLine(
                "",
                lin(u, r[k], v, replaced),
                f"ganti {r[k + 1]} = {r[k - 1]} {MINUS} {q[k]} {TIMES} {r[k]} (langkah {k})",
            )
        )
        u, v = v, u - v * q[k]
        chain.append(ChainLine("", lin(u, r[k - 1], v, r[k]), "kelompokkan suku yang sama"))

    assert u * A + v * B == d, "Substitusi balik menghasilkan koefisien yang salah"
    return BezoutResult(A, B, d, u, v, chain)


def bezout_pair(x: int, y: int):
    """Bezout untuk x, y ≥ 0 dengan Euclid dikerjakan dari bilangan yang lebih besar.

    Mengembalikan (euclid_result, bezout_result, cx, cy) dengan cx·x + cy·y = FPB(x, y).
    """
    if x >= y:
        e = euclid(x, y)
        bz = bezout(e)
        return e, bz, bz.u, bz.v
    e = euclid(y, x)
    bz = bezout(e)
    return e, bz, bz.v, bz.u


def extended_gcd(a: int, b: int):
    """Versi ringkas (tanpa jejak) untuk keperluan pengecekan: (g, x, y) dengan ax + by = g ≥ 0."""
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1
    while r != 0:
        quotient = old_r // r
        old_r, r = r, old_r - quotient * r
        old_s, s = s, old_s - quotient * s
        old_t, t = t, old_t - quotient * t
    if old_r < 0:
        old_r, old_s, old_t = -old_r, -old_s, -old_t
    return old_r, old_s, old_t


@dataclass
class InverseResult:
    """Hasil pencarian invers a (mod m) beserta item penjelasannya."""

    a: int
    m: int
    inverse: Optional[int]
    items: list


def modular_inverse(a: int, m: int, label: str = "y") -> InverseResult:
    """Cari y dengan a·y ≡ 1 (mod m) memakai Algoritma Euclid + Identitas Bezout (m ≥ 2)."""
    if m < 2:
        raise ValueError("Modulus harus ≥ 2.")
    items: list = []
    r = a % m
    if r != a:
        items.append(
            MathLines([
                f"{a} mod {m} = {r}, karena {a} = {a // m} {TIMES} {m} + {r}",
                f"Jadi cukup selesaikan {r}·{label} ≡ 1 (mod {m}).",
            ])
        )
    if r == 0:
        items.append(Text(f"FPB({m}, {r}) = {m} ≠ 1, sehingga invers tidak ada."))
        return InverseResult(a, m, None, items)
    if r == 1:
        items.append(Text(f"Karena {r}·1 = 1, langsung diperoleh {label} ≡ 1 (mod {m})."))
        return InverseResult(a, m, 1, items)

    e = euclid(m, r)
    items.append(Text(f"Algoritma Euclid untuk FPB({m}, {r}):"))
    items.append(e.table())
    if e.gcd != 1:
        items.append(Text(f"FPB({m}, {r}) = {e.gcd} ≠ 1, sehingga invers tidak ada."))
        return InverseResult(a, m, None, items)

    bz = bezout(e)
    items.append(Text(f"Substitusi balik (Identitas Bezout) untuk menyatakan 1 = {m}·u + {r}·v:"))
    items.append(Chain(bz.chain))
    inverse = bz.v % m
    lines = [
        f"Diperoleh 1 = {lin(bz.u, m, bz.v, r)}, sehingga {r} {TIMES} {par(bz.v)} ≡ 1 (mod {m}).",
    ]
    if bz.v != inverse:
        shift = (inverse - bz.v) // m
        added = f"{m}" if shift == 1 else f"{shift} {TIMES} {m}"
        lines.append(
            f"{label} ≡ {num(bz.v)} ≡ {num(bz.v)} + {added} = {inverse} (mod {m})"
            "  (dibuat positif agar 0 ≤ invers < modulus)"
        )
    else:
        lines.append(f"{label} ≡ {inverse} (mod {m})")
    product = a * inverse
    lines.append(
        f"Cek: {a} {TIMES} {inverse} = {product} = {product // m} {TIMES} {m} + {product % m} ✓"
    )
    items.append(MathLines(lines))
    return InverseResult(a, m, inverse, items)
