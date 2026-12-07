"""Struktur data untuk penjelasan langkah demi langkah.

Setiap :class:`Step` memuat lima unsur yang diminta pada penjelasan:

1. ``reason``       – alasan penggunaan metode / langkah,
2. ``formula``      – rumus yang digunakan,
3. ``substitution`` – substitusi angka ke dalam rumus,
4. ``work``         – proses perhitungan (teks, baris matematika, tabel, rantai persamaan),
5. ``result``       – hasil langkah tersebut.

Kesimpulan akhir disimpan di :class:`Solution`.
Template HTML membaca atribut ``kind`` untuk menentukan cara menampilkan setiap item.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar, List, Optional, Tuple, Union


@dataclass
class Text:
    """Paragraf penjelasan biasa."""

    text: str
    kind: ClassVar[str] = "text"


@dataclass
class MathLines:
    """Beberapa baris perhitungan matematika."""

    lines: List[str]
    kind: ClassVar[str] = "math"


@dataclass
class Table:
    """Tabel perhitungan. Sel boleh berupa teks atau daftar teks (ditampilkan bertumpuk)."""

    headers: List[str]
    rows: List[List[Union[str, List[str]]]]
    caption: str = ""
    kind: ClassVar[str] = "table"


@dataclass
class ChainLine:
    """Satu baris rantai persamaan: ``lhs = rhs`` dengan catatan di sampingnya."""

    lhs: str
    rhs: str
    note: str = ""


@dataclass
class Chain:
    """Rantai persamaan yang sejajar pada tanda "=" (dipakai untuk substitusi balik)."""

    lines: List[ChainLine]
    kind: ClassVar[str] = "chain"


@dataclass
class Group:
    """Kelompok perhitungan kecil di dalam satu langkah (misalnya per kongruensi)."""

    title: str
    items: list
    result: str = ""
    kind: ClassVar[str] = "group"


@dataclass
class Step:
    """Satu langkah penyelesaian."""

    title: str
    reason: str = ""
    formula: List[str] = field(default_factory=list)
    substitution: List[str] = field(default_factory=list)
    work: list = field(default_factory=list)
    result: str = ""
    status: str = ""  # "" (biasa), "ok" (berhasil), atau "fail" (gagal/tidak ada solusi)


@dataclass
class Solution:
    """Hasil lengkap penyelesaian sebuah soal."""

    solvable: bool
    headline: str
    problem: List[str]
    method: List[str]
    steps: List[Step]
    conclusion: List[str]
    summary: List[Tuple[str, str]] = field(default_factory=list)
    answer: List[str] = field(default_factory=list)  # jawaban utama (ditampilkan besar)
    tip: Optional[str] = None
    data: dict = field(default_factory=dict)  # nilai numerik hasil (dipakai pengujian)
