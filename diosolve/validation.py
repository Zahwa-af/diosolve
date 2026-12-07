"""Validasi input pengguna dengan pesan berbahasa Indonesia."""

from __future__ import annotations

import re
from typing import Dict, List, Optional

from .formatting import num

MAX_DIGITS = 18
MIN_CONGRUENCES = 2
MAX_CONGRUENCES = 8

_INTEGER = re.compile(r"[+-]?[0-9]+")
_DECIMAL = re.compile(r"[+-]?[0-9]*[.,][0-9]+")
# "1.000" atau "12.500.000": di Indonesia titik dipakai sebagai pemisah ribuan.
_THOUSANDS = re.compile(r"[+-]?[1-9][0-9]{0,2}([.,][0-9]{3})+")  # "0.125" tetap desimal
_ECHO_LIMIT = 24


def _echo(raw: str) -> str:
    """Kutipan input pengguna di pesan kesalahan, dipotong bila terlalu panjang."""
    text = raw.strip()
    return text if len(text) <= _ECHO_LIMIT else text[:_ECHO_LIMIT] + "…"


class InputError(Exception):
    """Input tidak valid. ``messages`` berisi pesan untuk pengguna, ``fields`` nama kolom yang salah."""

    def __init__(self, messages: List[str], fields: Optional[List[str]] = None):
        super().__init__("; ".join(messages))
        self.messages = messages
        self.fields = fields or []


def parse_int(raw: Optional[str], label: str, min_value: Optional[int] = None) -> int:
    """Ubah teks menjadi bilangan bulat, atau lempar ``ValueError`` dengan pesan yang jelas."""
    text = (raw or "").strip().replace("−", "-").replace(" ", "")
    if text == "":
        raise ValueError(f"{label} wajib diisi.")
    if not _INTEGER.fullmatch(text):
        if _THOUSANDS.fullmatch(text):
            raise ValueError(
                f"{label} harus ditulis tanpa titik atau koma (Anda mengisi “{_echo(raw)}”). "
                f"Jika maksudnya ribuan, tulis {re.sub(r'[.,]', '', text)}; bilangan desimal "
                "tidak diperbolehkan."
            )
        if _DECIMAL.fullmatch(text):
            raise ValueError(
                f"{label} harus bilangan bulat, bukan desimal (Anda mengisi “{_echo(raw)}”)."
            )
        raise ValueError(
            f"{label} harus berupa bilangan bulat, misalnya 12 atau -5 "
            f"(Anda mengisi “{_echo(raw)}”)."
        )
    if len(text.lstrip("+-")) > MAX_DIGITS:
        raise ValueError(f"{label} terlalu besar (maksimal {MAX_DIGITS} digit).")
    value = int(text)
    if min_value is not None and value < min_value:
        raise ValueError(f"{label} harus bernilai minimal {min_value} (Anda mengisi {num(value)}).")
    return value


def parse_diophantine(values: Dict[str, str]):
    """Validasi input a, b, c untuk persamaan ax + by = c."""
    labels = {"a": "Koefisien a", "b": "Koefisien b", "c": "Konstanta c"}
    parsed, messages, fields = {}, [], []
    for key, label in labels.items():
        try:
            parsed[key] = parse_int(values.get(key), label)
        except ValueError as exc:
            messages.append(str(exc))
            fields.append(key)
    if not messages and parsed["a"] == 0 and parsed["b"] == 0:
        c = parsed["c"]
        detail = (
            "karena c = 0, setiap pasangan (x, y) memenuhi 0x + 0y = 0"
            if c == 0
            else f"ruas kiri selalu 0 sehingga tidak mungkin sama dengan {num(c)}"
        )
        messages.append(
            "Koefisien a dan b tidak boleh keduanya 0. FPB(0, 0) tidak terdefinisi sehingga "
            f"Algoritma Euclid tidak dapat dipakai ({detail})."
        )
        fields.extend(["a", "b"])
    if messages:
        raise InputError(messages, fields)
    return parsed["a"], parsed["b"], parsed["c"]


def parse_congruences(residues: List[str], moduli: List[str]):
    """Validasi daftar kongruensi x ≡ aᵢ (mod mᵢ)."""
    # Nomor baris mengikuti urutan di formulir; baris yang kosong seluruhnya diabaikan.
    rows = [
        (i, r, m)
        for i, (r, m) in enumerate(zip(residues, moduli), start=1)
        if (r or "").strip() or (m or "").strip()
    ]
    if len(rows) < MIN_CONGRUENCES:
        raise InputError(
            [f"Masukkan minimal {MIN_CONGRUENCES} kongruensi agar menjadi sebuah sistem."]
        )
    if len(rows) > MAX_CONGRUENCES:
        raise InputError([f"Maksimal {MAX_CONGRUENCES} kongruensi dalam satu sistem."])

    system, messages, fields = [], [], []
    for i, raw_a, raw_m in rows:
        a = m = None
        try:
            a = parse_int(raw_a, f"Sisa a pada kongruensi ke-{i}")
        except ValueError as exc:
            messages.append(str(exc))
            fields.append(f"a{i}")
        try:
            m = parse_int(raw_m, f"Modulus m pada kongruensi ke-{i}", min_value=2)
        except ValueError as exc:
            messages.append(str(exc))
            fields.append(f"m{i}")
        system.append((a, m))
    if messages:
        raise InputError(messages, fields)
    return system
