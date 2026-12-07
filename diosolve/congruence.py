"""Penyelesaian sistem kongruensi x ≡ aᵢ (mod mᵢ) dengan Chinese Remainder Theorem.

Dua kasus ditangani:

1. Modulus relatif prima sepasang-sepasang → CRT klasik:
       M = m₁m₂⋯mₖ,  Mᵢ = M/mᵢ,  yᵢ ≡ Mᵢ⁻¹ (mod mᵢ),  x ≡ Σ aᵢMᵢyᵢ (mod M).
   Invers yᵢ dicari dengan Algoritma Euclid + Identitas Bezout.

2. Modulus tidak relatif prima → CRT umum:
       sistem punya solusi ⇔ aᵢ ≡ aⱼ (mod FPB(mᵢ, mⱼ)) untuk setiap i, j.
   Jika syarat terpenuhi, kongruensi digabung satu per satu memakai Bezout,
   dan solusinya tunggal modulo KPK(m₁, …, mₖ).
"""

from __future__ import annotations

from itertools import combinations
from math import gcd
from typing import List, Tuple

from .euclid import bezout_pair, euclid, modular_inverse
from .formatting import MINUS, TIMES, affine, congruence, lin, num, par, sub
from .steps import Chain, Group, MathLines, Solution, Step, Table, Text

System = List[Tuple[int, int]]


def _system_lines(system: System) -> List[str]:
    return [congruence(a, m) for a, m in system]


def _reduce_step(original: System) -> Tuple[Step, System]:
    reduced = [(a % m, m) for a, m in original]
    rows = []
    for i, ((a, m), (r, _)) in enumerate(zip(original, reduced), start=1):
        if a == r:
            how = f"sudah 0 ≤ {a} < {m}"
        else:
            how = f"{num(a)} = {par(a // m)} {TIMES} {m} + {r}"
        rows.append([str(i), congruence(a, m), how, congruence(r, m)])
    step = Step(
        title="Menuliskan sistem dan menyederhanakan sisa",
        reason=(
            "Sisa aᵢ boleh diganti dengan aᵢ mod mᵢ (bilangan 0 sampai mᵢ − 1) karena keduanya "
            "kongruen modulo mᵢ. Himpunan solusinya tidak berubah, tetapi angkanya lebih kecil."
        ),
        formula=["x ≡ aᵢ (mod mᵢ),   i = 1, 2, …, k", "aᵢ ≡ (aᵢ mod mᵢ)  (mod mᵢ)"],
        substitution=_system_lines(original),
        work=[Table(headers=["i", "Kongruensi", "Penyederhanaan", "Bentuk baku"], rows=rows)],
        result="Sistem baku: " + ";  ".join(_system_lines(reduced)),
    )
    return step, reduced


def _coprime_step(system: System) -> Tuple[Step, bool, list]:
    moduli = [m for _, m in system]
    rows, bad = [], []
    for (i, mi), (j, mj) in combinations(enumerate(moduli, start=1), 2):
        big, small = max(mi, mj), min(mi, mj)
        e = euclid(big, small)
        ok = e.gcd == 1
        if not ok:
            bad.append((i, j, e.gcd))
        rows.append([
            f"m{sub(i)} = {mi}, m{sub(j)} = {mj}",
            e.chain_text(),
            str(e.gcd),
            "Ya" if ok else "Tidak",
        ])
    all_ok = not bad
    if all_ok:
        result = "Semua pasangan relatif prima, sehingga CRT klasik dapat digunakan."
    else:
        listed = ", ".join(f"FPB(m{sub(i)}, m{sub(j)}) = {g}" for i, j, g in bad)
        result = (
            f"Ada pasangan yang tidak relatif prima ({listed}). CRT klasik tidak dapat langsung "
            "dipakai, sehingga digunakan CRT umum."
        )
    step = Step(
        title="Memeriksa syarat CRT: modulus relatif prima sepasang-sepasang",
        reason=(
            "Chinese Remainder Theorem menjamin solusi tunggal modulo M = m₁m₂⋯mₖ apabila setiap "
            "pasangan modulus relatif prima (FPB = 1). FPB setiap pasangan dihitung dengan "
            "Algoritma Euclid."
        ),
        formula=["FPB(mᵢ, mⱼ) = 1   untuk setiap i ≠ j"],
        substitution=[", ".join(f"m{sub(i)} = {m}" for i, m in enumerate(moduli, start=1))],
        work=[Table(headers=["Pasangan", "Algoritma Euclid", "FPB", "Relatif prima?"], rows=rows)],
        result=result,
        status="ok" if all_ok else "",
    )
    return step, all_ok, bad


def _verify_step(x0: int, original: System) -> Step:
    rows = []
    for i, (a, m) in enumerate(original, start=1):
        r = x0 % m
        ok = (x0 - a) % m == 0
        rows.append([
            congruence(a, m),
            f"{x0} = {x0 // m} {TIMES} {m} + {r}",
            "✓ terpenuhi" if ok else "✗ tidak terpenuhi",
        ])
        assert ok, "Verifikasi CRT gagal"
    return Step(
        title="Verifikasi hasil",
        reason="Substitusikan x₀ ke setiap kongruensi awal untuk memastikan semuanya terpenuhi.",
        formula=["x₀ ≡ aᵢ (mod mᵢ)  ⇔  mᵢ | (x₀ − aᵢ)"],
        substitution=[f"x₀ = {x0}"],
        work=[Table(headers=["Kongruensi", "Pembagian x₀ oleh mᵢ", "Status"], rows=rows)],
        result=f"x₀ = {x0} memenuhi semua kongruensi ✓",
        status="ok",
    )


def _general_form(x0: int, modulus: int) -> str:
    """x = x₀ + M·k, tanpa "0 +" bila x₀ = 0: (0, 15) -> "x = 15k"."""
    return f"x = {affine(x0, modulus, 'k')}"


def _conclusion(x0: int, modulus: int, modulus_name: str) -> List[str]:
    # Bila x₀ = 0, solusi positif terkecil adalah M (bukan 0), dan daftar
    # "berikutnya" harus dimulai sesudah M agar M tidak tertulis dua kali.
    smallest_positive = x0 if x0 > 0 else modulus
    examples = ", ".join(str(smallest_positive + modulus * k) for k in range(1, 4))
    return [
        f"Sistem memiliki solusi tunggal modulo {modulus_name} = {modulus}, yaitu "
        f"x ≡ {x0} (mod {modulus}).",
        f"Solusi umum: {_general_form(x0, modulus)}, untuk setiap bilangan bulat k.",
        f"Solusi bilangan bulat positif terkecil adalah x = {smallest_positive}. "
        f"Solusi positif berikutnya: {examples}, …",
    ]


def _classic_crt(original: System, reduced: System, steps: List[Step]) -> Solution:
    k = len(reduced)
    moduli = [m for _, m in reduced]
    M = 1
    for m in moduli:
        M *= m

    steps.append(
        Step(
            title="Menghitung M = m₁ × m₂ × ⋯ × mₖ",
            reason="M adalah modulus solusi akhir: CRT menjamin solusi tunggal modulo M.",
            formula=["M = m₁ × m₂ × ⋯ × mₖ"],
            substitution=[f"M = {f' {TIMES} '.join(str(m) for m in moduli)}"],
            work=[MathLines([f"M = {f' {TIMES} '.join(str(m) for m in moduli)} = {M}"])],
            result=f"M = {M}",
        )
    )

    Ms = [M // m for m in moduli]
    steps.append(
        Step(
            title="Menghitung Mᵢ = M / mᵢ",
            reason=(
                "Mᵢ adalah hasil kali semua modulus kecuali mᵢ. Akibatnya Mᵢ habis dibagi setiap "
                "mⱼ dengan j ≠ i, sehingga suku ke-i tidak mengganggu kongruensi lainnya."
            ),
            formula=["Mᵢ = M / mᵢ"],
            substitution=[f"M{sub(i)} = {M} / {m}" for i, m in enumerate(moduli, start=1)],
            work=[
                Table(
                    headers=["i", "mᵢ", "Mᵢ = M / mᵢ"],
                    rows=[[str(i), str(m), f"{M} / {m} = {Mi}"] for i, (m, Mi) in enumerate(zip(moduli, Ms), start=1)],
                )
            ],
            result=",  ".join(f"M{sub(i)} = {Mi}" for i, Mi in enumerate(Ms, start=1)),
        )
    )

    groups, ys = [], []
    for i, (m, Mi) in enumerate(zip(moduli, Ms), start=1):
        inv = modular_inverse(Mi, m, label=f"y{sub(i)}")
        assert inv.inverse is not None, "Invers harus ada bila modulus relatif prima"
        ys.append(inv.inverse)
        groups.append(
            Group(
                title=f"i = {i}:  {Mi}·y{sub(i)} ≡ 1 (mod {m})",
                items=inv.items,
                result=f"y{sub(i)} = {inv.inverse}",
            )
        )
    steps.append(
        Step(
            title="Mencari invers yᵢ ≡ Mᵢ⁻¹ (mod mᵢ) dengan Euclid dan Bezout",
            reason=(
                "Kita membutuhkan yᵢ dengan Mᵢ·yᵢ ≡ 1 (mod mᵢ). Karena FPB(Mᵢ, mᵢ) = 1, Identitas "
                "Bezout menjamin ada u, v dengan mᵢ·u + Mᵢ·v = 1; maka Mᵢ·v ≡ 1 (mod mᵢ), "
                "sehingga v adalah invers yang dicari."
            ),
            formula=[
                "Mᵢ · yᵢ ≡ 1 (mod mᵢ)",
                "mᵢ·u + Mᵢ·v = 1   ⇒   yᵢ ≡ v (mod mᵢ)",
            ],
            substitution=[f"{Mi}·y{sub(i)} ≡ 1 (mod {m})" for i, (m, Mi) in enumerate(zip(moduli, Ms), start=1)],
            work=groups,
            result=",  ".join(f"y{sub(i)} = {y}" for i, y in enumerate(ys, start=1)),
        )
    )

    terms = [a * Mi * y for (a, _), Mi, y in zip(reduced, Ms, ys)]
    total = sum(terms)
    term_rows = [
        [str(i), str(a), str(Mi), str(y), f"{a} {TIMES} {Mi} {TIMES} {y} = {t}"]
        for i, ((a, _), Mi, y, t) in enumerate(zip(reduced, Ms, ys, terms), start=1)
    ]
    steps.append(
        Step(
            title="Menyusun solusi x = Σ aᵢMᵢyᵢ",
            reason=(
                "Untuk kongruensi ke-j: semua suku dengan i ≠ j habis dibagi mⱼ, sedangkan "
                "aⱼMⱼyⱼ ≡ aⱼ·1 = aⱼ (mod mⱼ). Jadi jumlah semua suku memenuhi seluruh kongruensi."
            ),
            formula=["x = a₁M₁y₁ + a₂M₂y₂ + ⋯ + aₖMₖyₖ"],
            substitution=[
                "x = " + " + ".join(f"{a} {TIMES} {Mi} {TIMES} {y}" for (a, _), Mi, y in zip(reduced, Ms, ys))
            ],
            work=[
                Table(headers=["i", "aᵢ", "Mᵢ", "yᵢ", "aᵢ × Mᵢ × yᵢ"], rows=term_rows),
                MathLines([f"x = {' + '.join(str(t) for t in terms)} = {total}"]),
            ],
            result=f"x = {total}",
        )
    )

    x0 = total % M
    steps.append(
        Step(
            title="Mereduksi hasil modulo M",
            reason=(
                "Setiap bilangan yang kongruen dengan x modulo M juga solusi. Wakil terkecil yang "
                "tidak negatif diperoleh dari sisa pembagian x oleh M."
            ),
            formula=["x₀ = x mod M,   0 ≤ x₀ < M"],
            substitution=[f"x₀ = {total} mod {M}"],
            work=[MathLines([f"{total} = {total // M} {TIMES} {M} + {x0}"])],
            result=f"x₀ = {x0}",
            status="ok",
        )
    )

    steps.append(_verify_step(x0, original))
    return Solution(
        solvable=True,
        headline="Sistem memiliki solusi (CRT klasik)",
        problem=_system_lines(original),
        method=_method_text(k),
        steps=steps,
        conclusion=_conclusion(x0, M, "M"),
        answer=[f"x ≡ {x0} (mod {M})"],
        data={"x0": x0, "modulus": M, "method": "klasik"},
        summary=[
            ("M", str(M)),
            ("Solusi umum", f"{_general_form(x0, M)},  k ∈ ℤ"),
            ("Solusi positif terkecil", str(x0 if x0 > 0 else M)),
        ],
    )


def _method_text(k: int) -> List[str]:
    return [
        f"Soal berupa sistem {k} kongruensi linear dengan satu variabel x. Chinese Remainder "
        "Theorem (CRT) adalah metode baku untuk mencari x yang memenuhi semua kongruensi sekaligus.",
        "Algoritma Euclid dipakai untuk memeriksa apakah modulus relatif prima, dan bersama "
        "Identitas Bezout dipakai untuk mencari invers modulo yang dibutuhkan CRT.",
    ]


def _general_crt(original: System, reduced: System, steps: List[Step], bad) -> Solution:
    k = len(reduced)
    method = _method_text(k) + [
        "Karena ada modulus yang tidak relatif prima, digunakan bentuk umum CRT: sistem diperiksa "
        "dulu apakah konsisten, lalu kongruensi digabung satu per satu dengan Identitas Bezout.",
    ]

    # ── Syarat keberadaan solusi ────────────────────────────────────────────
    rows, conflicts = [], []
    for (i, (ai, mi)), (j, (aj, mj)) in combinations(enumerate(reduced, start=1), 2):
        g = gcd(mi, mj)
        diff = aj - ai
        ok = diff % g == 0
        if not ok:
            conflicts.append((i, j, ai, mi, aj, mj, g))
        rows.append([
            f"({i}, {j})",
            f"FPB({mi}, {mj}) = {g}",
            f"{aj} {MINUS} {par(ai)} = {num(diff)}",
            ("Ya" if ok else "Tidak") + f" ({num(diff)} = {par(diff // g)} {TIMES} {g} + {diff % g})",
        ])
    solvable = not conflicts
    steps.append(
        Step(
            title="Memeriksa syarat keberadaan solusi (CRT umum)",
            reason=(
                "Jika dua modulus mempunyai faktor persekutuan d, kedua kongruensi sama-sama "
                "menentukan sisa x modulo d. Sistem hanya konsisten bila kedua sisa itu sama."
            ),
            formula=["Sistem punya solusi  ⇔  FPB(mᵢ, mⱼ) | (aⱼ − aᵢ)  untuk setiap i < j"],
            substitution=_system_lines(reduced),
            work=[Table(headers=["Pasangan (i, j)", "FPB(mᵢ, mⱼ)", "aⱼ − aᵢ", "Habis dibagi?"], rows=rows)],
            result=(
                "Semua pasangan memenuhi syarat, sehingga sistem memiliki solusi."
                if solvable
                else "Ada pasangan yang tidak memenuhi syarat, sehingga sistem TIDAK memiliki solusi."
            ),
            status="ok" if solvable else "fail",
        )
    )

    if not solvable:
        i, j, ai, mi, aj, mj, g = conflicts[0]
        conclusion = [
            "Sistem kongruensi ini tidak memiliki solusi bilangan bulat.",
            f"Perhatikan kongruensi ke-{i} ({congruence(ai, mi)}) dan ke-{j} ({congruence(aj, mj)}). "
            f"Karena {g} membagi {mi} dan {mj}, kongruensi ke-{i} memaksa x ≡ {ai % g} (mod {g}), "
            f"sedangkan kongruensi ke-{j} memaksa x ≡ {aj % g} (mod {g}). "
            "Kedua syarat ini saling bertentangan.",
        ]
        if len(conflicts) > 1:
            conclusion.append(f"Secara keseluruhan ada {len(conflicts)} pasangan kongruensi yang bertentangan.")
        return Solution(
            solvable=False,
            headline="Sistem tidak memiliki solusi",
            problem=_system_lines(original),
            method=method,
            steps=steps,
            conclusion=conclusion,
            summary=[("Pasangan bertentangan", f"ke-{i} dan ke-{j}"), (f"Sisa mod {g}", f"{ai % g} ≠ {aj % g}")],
            answer=["Tidak ada solusi"],
            data={"x0": None, "modulus": None, "method": "umum", "conflicts": len(conflicts)},
            tip="Ubah salah satu sisa atau modulus agar setiap pasangan memiliki sisa yang sama "
                "modulo FPB modulusnya.",
        )

    # ── Menggabungkan kongruensi satu per satu ──────────────────────────────
    a, m = reduced[0]
    for idx in range(1, k):
        b, n = reduced[idx]
        e, bz, cm, cn = bezout_pair(m, n)  # cm·m + cn·n = d
        d = e.gcd
        diff = b - a
        n_d, m_d = n // d, m // d
        L = m * n // d
        work: list = [
            Text(f"Algoritma Euclid untuk FPB({max(m, n)}, {min(m, n)}):"),
            e.table(),
            MathLines([f"d = FPB({m}, {n}) = {d}, dan {d} | {num(diff)} sehingga kongruensi dalam k dapat diselesaikan."]),
        ]
        if n_d == 1:
            k0 = 0
            work.append(
                Text(
                    f"Karena n/d = {n}/{d} = 1, kongruensi dalam k berlaku untuk setiap k "
                    f"(kongruensi {congruence(b, n)} sudah otomatis dipenuhi). Ambil k₀ = 0."
                )
            )
        else:
            k0 = (diff // d) * cm % n_d
            work += [
                Text("Substitusi balik (Identitas Bezout):"),
                Chain(bz.chain),
                MathLines([
                    f"{lin(cm, m, cn, n)} = {d}",
                    f"Bagi kedua ruas dengan d = {d}:  {lin(cm, m_d, cn, n_d)} = 1",
                    f"Jadi {m_d} {TIMES} {par(cm)} ≡ 1 (mod {n_d}): invers {m_d} modulo {n_d} adalah {num(cm)}.",
                    f"k ≡ {par(diff // d)} {TIMES} {par(cm)} = {num(diff // d * cm)} ≡ {k0} (mod {n_d})",
                ]),
            ]
        x_new = a + m * k0
        a_next = x_new % L
        work.append(
            MathLines([
                f"x = {a} + {m} {TIMES} {k0} = {x_new}",
                f"KPK({m}, {n}) = {m} {TIMES} {n} / {d} = {L}",
                f"x ≡ {x_new} ≡ {a_next} (mod {L})" if x_new != a_next else f"x ≡ {a_next} (mod {L})",
            ])
        )
        steps.append(
            Step(
                title=f"Menggabungkan {congruence(a, m)} dan {congruence(b, n)}",
                reason=(
                    "Dari kongruensi pertama x dapat ditulis x = a + m·k. Substitusi ke kongruensi "
                    "kedua menghasilkan kongruensi linear dalam k, yang diselesaikan dengan "
                    "Algoritma Euclid dan Identitas Bezout."
                ),
                formula=[
                    "x = a + m·k   ⇒   m·k ≡ b − a (mod n)",
                    "d = FPB(m, n):   (m/d)·k ≡ (b − a)/d  (mod n/d)",
                    "x ≡ a + m·k₀  (mod KPK(m, n)),   KPK(m, n) = m·n/d",
                ],
                substitution=[
                    f"a = {a}, m = {m}, b = {b}, n = {n}",
                    f"x = {a} + {m}k   ⇒   {m}k ≡ {b} {MINUS} {a} = {num(diff)} (mod {n})",
                    f"d = FPB({m}, {n}) = {d}   ⇒   {m_d}k ≡ {num(diff // d)} (mod {n_d})",
                ],
                work=work,
                result=f"x ≡ {a_next} (mod {L})",
                status="ok" if idx == k - 1 else "",
            )
        )
        a, m = a_next, L

    x0, L = a, m
    steps.append(_verify_step(x0, original))
    return Solution(
        solvable=True,
        headline="Sistem memiliki solusi (CRT umum)",
        problem=_system_lines(original),
        method=method,
        steps=steps,
        answer=[f"x ≡ {x0} (mod {L})"],
        data={"x0": x0, "modulus": L, "method": "umum"},
        conclusion=_conclusion(x0, L, "KPK(m₁, …, mₖ)"),
        summary=[
            ("KPK modulus", str(L)),
            ("Solusi umum", f"{_general_form(x0, L)},  k ∈ ℤ"),
            ("Solusi positif terkecil", str(x0 if x0 > 0 else L)),
        ],
    )


def solve_crt(system: System) -> Solution:
    if len(system) < 2:
        raise ValueError("Sistem minimal terdiri atas 2 kongruensi")
    if any(m < 2 for _, m in system):
        raise ValueError("Modulus harus ≥ 2")
    steps: List[Step] = []
    step1, reduced = _reduce_step(system)
    steps.append(step1)
    step2, all_coprime, bad = _coprime_step(reduced)
    steps.append(step2)
    if all_coprime:
        return _classic_crt(system, reduced, steps)
    return _general_crt(system, reduced, steps, bad)
