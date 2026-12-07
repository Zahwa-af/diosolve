"""Penyelesaian Persamaan Diophantine linear ax + by = c, langkah demi langkah.

Dasar teori:
1. Algoritma Euclid  → d = FPB(a, b).
2. Teorema           → ax + by = c punya solusi bulat ⇔ d | c.
3. Identitas Bezout  → ada u, v dengan |a|·u + |b|·v = d (dari substitusi balik Euclid).
4. Solusi khusus     → x₀ = x'·(c/d), y₀ = y'·(c/d).
5. Solusi umum       → x = x₀ + (b/d)·t, y = y₀ − (a/d)·t, t ∈ ℤ.
"""

from __future__ import annotations

from typing import List, Optional, Tuple

from .euclid import bezout_pair
from .formatting import MINUS, TIMES, affine, frac, lin, num, par, plus
from .steps import Chain, MathLines, Solution, Step, Table, Text

MAX_LISTED_POSITIVE = 20


def equation_text(a: int, b: int, c: int) -> str:
    """Tulis persamaan dengan rapi: (12, -18, 30) -> "12x − 18y = 30"."""

    def term(coef: int, var: str, first: bool) -> str:
        mag = abs(coef)
        body = var if mag == 1 else f"{mag}{var}"
        if first:
            return f"{MINUS}{body}" if coef < 0 else body
        return f" {MINUS} {body}" if coef < 0 else f" + {body}"

    return f"{term(a, 'x', True)}{term(b, 'y', False)} = {num(c)}"


def _strict_inequality(coef: int, rhs: int) -> Tuple[List[str], Optional[int], Optional[int], bool]:
    """Selesaikan coef·t > rhs untuk t bilangan bulat.

    Mengembalikan (baris penjelasan, batas_bawah, batas_atas, selalu_mungkin).
    Batas bernilai None bila tidak ada batas pada arah itu.
    """
    if coef == 0:
        # Syaratnya berbentuk "konstanta > 0": tidak memuat t sama sekali.
        ok = 0 > rhs
        verdict = (
            "Tidak memuat t dan selalu benar, jadi berlaku untuk setiap t."
            if ok
            else "Tidak memuat t dan selalu salah, jadi tidak ada t yang memenuhi."
        )
        return [verdict], None, None, ok
    lhs = "t" if coef == 1 else (f"{MINUS}t" if coef == -1 else f"{num(coef)}t")
    lines = [f"{lhs} > {num(rhs)}"]
    if coef > 0:
        bound = rhs // coef + 1  # t > rhs/coef  ⇒  t ≥ ⌊rhs/coef⌋ + 1
        if coef != 1:
            lines.append(f"t > {_quotient(rhs, coef)}")
        lines.append(f"Karena t bilangan bulat: t ≥ {num(bound)}")
        return lines, bound, None, True
    bound = -((-rhs) // coef) - 1  # t < rhs/coef  ⇒  t ≤ ⌈rhs/coef⌉ − 1
    if coef == -1:
        lines.append(f"t < {num(-rhs)}   (kedua ruas dikali −1, tanda berbalik)")
    else:
        lines.append(f"t < {_quotient(rhs, coef)}   (dibagi bilangan negatif, tanda berbalik)")
    lines.append(f"Karena t bilangan bulat: t ≤ {num(bound)}")
    return lines, None, bound, True


def _quotient(numerator: int, denominator: int) -> str:
    """rhs/coef beserta bentuk sederhananya, tanpa menulis hal yang sama dua kali.

    _quotient(-500, 5) -> "−500/5 = −100";  _quotient(27, 23) -> "27/23 ≈ 1,17".
    """
    raw = f"{num(numerator)}/{par(denominator)}"
    simplified = frac(numerator, denominator)
    if simplified == raw or simplified.startswith(raw + " "):
        return simplified
    return f"{raw} = {simplified}"


def _without_repeats(lines: List[str]) -> List[str]:
    """Buang baris yang sama persis dengan baris sebelumnya (mis. "t > 0" lalu "t > 0")."""
    return [line for i, line in enumerate(lines) if i == 0 or line != lines[i - 1]]


def positive_solutions(x0: int, p: int, y0: int, q: int):
    """Cari t bulat sehingga x = x₀ + p·t > 0 dan y = y₀ − q·t > 0.

    Mengembalikan (lo, hi, feasible, x_lines, y_lines); lo/hi None berarti tak terbatas.
    """
    x_lines, x_lo, x_hi, x_ok = _strict_inequality(p, -x0)
    y_lines, y_lo, y_hi, y_ok = _strict_inequality(-q, -y0)
    lows = [v for v in (x_lo, y_lo) if v is not None]
    highs = [v for v in (x_hi, y_hi) if v is not None]
    lo = max(lows) if lows else None
    hi = min(highs) if highs else None
    feasible = x_ok and y_ok and (lo is None or hi is None or lo <= hi)
    return lo, hi, feasible, x_lines, y_lines


def solve_diophantine(a: int, b: int, c: int) -> Solution:
    if a == 0 and b == 0:
        raise ValueError("a dan b tidak boleh keduanya nol")

    eq = equation_text(a, b, c)
    A, B = abs(a), abs(b)
    steps: List[Step] = []

    method = [
        "Persamaan berbentuk ax + by = c dengan a, b, c bilangan bulat dan yang dicari adalah "
        "x, y bilangan bulat. Persamaan seperti ini disebut Persamaan Diophantine linear.",
        "Algoritma Euclid dipakai untuk menghitung d = FPB(a, b) karena cepat dan pasti berhenti. "
        "Nilai d menentukan ada atau tidaknya solusi: persamaan punya solusi bulat jika dan hanya "
        "jika d membagi c.",
        "Identitas Bezout dipakai untuk menuliskan d sebagai kombinasi a dan b. Kombinasi itu "
        "tinggal dikalikan c/d untuk mendapatkan solusi awal, lalu diperluas menjadi solusi umum.",
    ]

    # ── Langkah 1: mengenali bentuk persamaan ───────────────────────────────
    steps.append(
        Step(
            title="Mengenali bentuk persamaan",
            reason=(
                "Sebelum menghitung, kita cocokkan soal dengan bentuk umum ax + by = c "
                "agar nilai a, b, dan c jelas."
            ),
            formula=["ax + by = c,  dengan a, b, c ∈ ℤ dan x, y ∈ ℤ yang dicari"],
            substitution=[f"a = {num(a)},  b = {num(b)},  c = {num(c)}", eq],
            work=[
                Text(
                    "Teorema: persamaan ax + by = c memiliki solusi bilangan bulat jika dan hanya "
                    "jika d = FPB(a, b) membagi c. Jadi langkah pertama adalah menghitung d."
                )
            ],
            result=f"Persamaan yang diselesaikan: {eq}",
        )
    )

    # ── Langkah 2: Algoritma Euclid ─────────────────────────────────────────
    euc, bz, u, v = bezout_pair(A, B)
    d = euc.gcd
    big, small = (A, B) if A >= B else (B, A)
    subst = [f"|a| = {A},  |b| = {B}"]
    if a < 0 or b < 0:
        subst.append("Tanda negatif tidak memengaruhi FPB, sehingga dipakai nilai mutlaknya.")
    if 0 < A < B:  # bila salah satunya 0 tidak ada pembagian (tidak boleh membagi dengan 0)
        subst.append(f"Bilangan yang lebih besar ({B}) dibagi oleh yang lebih kecil ({A}).")
    work2: list = []
    if euc.rows:
        work2.append(euc.table())
        work2.append(Text(f"Sisa tak nol terakhir adalah {d}, maka FPB({big}, {small}) = {d}."))
    else:
        work2.append(
            Text(f"Karena salah satu koefisien bernilai 0, FPB({big}, 0) = {big} "
                 "(setiap bilangan membagi 0).")
        )
    steps.append(
        Step(
            title="Menghitung FPB(a, b) dengan Algoritma Euclid",
            reason=(
                "Algoritma Euclid memakai sifat FPB(a, b) = FPB(b, r), dengan r sisa pembagian a "
                "oleh b. Pembagian diulang sampai sisanya 0; sisa tak nol terakhir adalah FPB."
            ),
            formula=["a = q · b + r,   0 ≤ r < b", "FPB(a, b) = FPB(b, r)"],
            substitution=subst,
            work=work2,
            result=f"d = FPB({num(a)}, {num(b)}) = {d}",
        )
    )

    # ── Langkah 3: memeriksa d | c ──────────────────────────────────────────
    quotient, remainder = divmod(c, d)
    solvable = remainder == 0
    a_d, b_d = a // d, b // d
    factored = f"{d}({equation_text(a_d, b_d, 0).split(' = ')[0]})"
    steps.append(
        Step(
            title="Memeriksa apakah solusi bulat ada",
            reason=(
                "Karena d membagi a dan d membagi b, nilai ax + by selalu kelipatan d untuk "
                "x, y bulat berapa pun. Jadi solusi hanya mungkin jika c juga kelipatan d."
            ),
            formula=["Solusi bulat ada  ⇔  d | c   (c habis dibagi d)"],
            substitution=[f"d = {d},  c = {num(c)}"],
            work=[
                MathLines(
                    [f"d = 1 membagi setiap bilangan bulat, termasuk {num(c)}."]
                    if d == 1
                    else [
                        f"{equation_text(a, b, 0).split(' = ')[0]} = {factored}  (selalu kelipatan {d})",
                        f"{num(c)} = {par(quotient)} {TIMES} {d} + {remainder}  →  sisa {remainder}",
                    ]
                )
            ],
            result=(
                f"{d} | {num(c)}, sehingga persamaan MEMILIKI solusi bilangan bulat."
                if solvable
                else f"{d} ∤ {num(c)} (sisa {remainder}), sehingga persamaan TIDAK memiliki "
                "solusi bilangan bulat."
            ),
            status="ok" if solvable else "fail",
        )
    )

    if not solvable:
        lower = c - c % d
        upper = lower + d
        conclusion = [
            f"Persamaan {eq} tidak memiliki solusi bilangan bulat.",
            f"Alasannya: FPB({num(a)}, {num(b)}) = {d}, dan {num(c)} tidak habis dibagi {d}. "
            f"Untuk x, y bulat berapa pun, ruas kiri {factored} selalu kelipatan {d}, "
            f"sedangkan ruas kanan {num(c)} bukan kelipatan {d}.",
        ]
        tip = (
            f"Agar persamaan memiliki solusi, c harus kelipatan {d}. Nilai c terdekat yang "
            f"memenuhi adalah {num(lower)} atau {num(upper)}."
        )
        return Solution(
            solvable=False,
            headline="Tidak ada solusi bilangan bulat",
            problem=[eq],
            method=method,
            steps=steps,
            conclusion=conclusion,
            summary=[("FPB(a, b)", str(d)), ("Syarat d | c", f"{d} ∤ {num(c)}")],
            tip=tip,
            answer=["Tidak ada solusi bilangan bulat"],
            data={"d": d},
        )

    # ── Langkah 4: Identitas Bezout (substitusi balik) ───────────────────────
    work4: list = []
    if bz.note:
        work4.append(Text(bz.note))
    work4.append(Chain(bz.chain))
    work4.append(MathLines([bz.check()]))
    if A < B:
        # Euclid dikerjakan dari bilangan yang lebih besar, jadi suku-sukunya ditulis ulang
        # mengikuti urutan |a|, |b| pada soal.
        work4.append(
            Text(f"Ditulis sesuai urutan |a| = {A} dan |b| = {B}:  {d} = {lin(u, A, v, B)}.")
        )
    steps.append(
        Step(
            title="Identitas Bezout: menyatakan d sebagai kombinasi |a| dan |b|",
            reason=(
                "Identitas Bezout menjamin ada bilangan bulat u dan v dengan |a|·u + |b|·v = d. "
                "Nilai u dan v didapat dengan menelusuri langkah Euclid dari bawah ke atas "
                "(substitusi balik): setiap sisa ditulis ulang sebagai (yang dibagi) − q × (pembagi)."
            ),
            formula=["|a| · u + |b| · v = d", "r = (yang dibagi) − q × (pembagi)"],
            substitution=[f"{A} · u + {B} · v = {d}"],
            work=work4,
            result=f"{d} = {lin(u, A, v, B)}  →  u = {num(u)}, v = {num(v)}",
        )
    )

    # ── Langkah 5 (bila perlu): menyesuaikan tanda ───────────────────────────
    xp = -u if a < 0 else u
    yp = -v if b < 0 else v
    if a < 0 or b < 0:
        lines = []
        if a < 0:
            lines.append(f"a = {num(a)} < 0, maka x' = −u = {num(xp)}")
        else:
            lines.append(f"a = {num(a)} ≥ 0, maka x' = u = {num(xp)}")
        if b < 0:
            lines.append(f"b = {num(b)} < 0, maka y' = −v = {num(yp)}")
        else:
            lines.append(f"b = {num(b)} ≥ 0, maka y' = v = {num(yp)}")
        lines.append(
            f"Cek: {par(a)} {TIMES} {par(xp)} + {par(b)} {TIMES} {par(yp)} "
            f"= {plus(a * xp, b * yp)} = {num(a * xp + b * yp)} ✓"
        )
        steps.append(
            Step(
                title="Menyesuaikan tanda koefisien",
                reason=(
                    "Euclid dan Bezout dikerjakan pada |a| dan |b|. Jika a negatif, maka "
                    "a·(−u) = |a|·u, sehingga tanda u perlu dibalik (begitu pula v untuk b)."
                ),
                formula=["x' = u jika a ≥ 0, x' = −u jika a < 0",
                         "y' = v jika b ≥ 0, y' = −v jika b < 0"],
                substitution=[f"u = {num(u)},  v = {num(v)}"],
                work=[MathLines(lines)],
                result=f"{par(a)} · {par(xp)} + {par(b)} · {par(yp)} = {d}",
            )
        )

    # ── Langkah 6: solusi khusus ────────────────────────────────────────────
    k = c // d
    x0, y0 = xp * k, yp * k
    check = (
        f"Cek: {par(a)} {TIMES} {par(x0)} + {par(b)} {TIMES} {par(y0)} "
        f"= {plus(a * x0, b * y0)} = {num(a * x0 + b * y0)} ✓"
    )
    steps.append(
        Step(
            title="Menentukan solusi khusus (x₀, y₀)",
            reason=(
                f"Kita punya a·x' + b·y' = {d} dan ruas kanan yang diinginkan juga {num(c)}, "
                "sehingga c/d = 1 dan (x', y') sendiri sudah merupakan solusi khusus."
                if k == 1
                else f"Kita punya a·x' + b·y' = {d}, padahal yang diinginkan ruas kanan = {num(c)}. "
                f"Kalikan kedua ruas dengan c/d = {num(k)} (pasti bulat karena d | c)."
            ),
            formula=[
                "a·x' + b·y' = d   ⇒   a·(x'·c/d) + b·(y'·c/d) = c",
                "x₀ = x' · (c/d),   y₀ = y' · (c/d)",
            ],
            substitution=[
                f"c/d = {num(c)}/{d} = {num(k)}",
                f"x₀ = {mul2(xp, k)},   y₀ = {mul2(yp, k)}",
            ],
            work=[
                MathLines([
                    f"x₀ = {mul2(xp, k)} = {num(x0)}",
                    f"y₀ = {mul2(yp, k)} = {num(y0)}",
                    check,
                ])
            ],
            result=f"(x₀, y₀) = ({num(x0)}, {num(y0)})",
            status="ok",
        )
    )

    # ── Langkah 7: solusi umum ──────────────────────────────────────────────
    p, q = b_d, a_d  # x = x₀ + p·t, y = y₀ − q·t
    x_gen = affine(x0, p)
    y_gen = affine(y0, -q)
    sample_rows = []
    for t in range(-2, 3):
        xt, yt = x0 + p * t, y0 - q * t
        sample_rows.append([
            num(t), num(xt), num(yt),
            f"{par(a)} {TIMES} {par(xt)} + {par(b)} {TIMES} {par(yt)} = {num(a * xt + b * yt)} ✓",
        ])
    work7: list = [
        MathLines([
            f"x = {num(x0)} + ({num(b)}/{d})·t = {x_gen}",
            f"y = {num(y0)} − ({num(a)}/{d})·t = {y_gen}",
        ]),
        Text("Beberapa contoh solusi (substitusi nilai t):"),
        Table(headers=["t", "x", "y", "Cek a·x + b·y = c"], rows=sample_rows),
    ]

    # Bentuk setara yang lebih sederhana: geser t agar 0 ≤ x₀ < |b/d|.
    simple_x0, simple_y0 = x0, y0
    if p != 0:
        simple_x0 = x0 % abs(p)
        shift = (x0 - simple_x0) // p
        simple_y0 = y0 + q * shift
        if simple_x0 != x0:
            work7.append(
                Text(
                    f"Bentuk setara yang angkanya lebih kecil: ganti t = {_shifted('s', -shift)}, "
                    f"yaitu s = {_shifted('t', shift)}. Diperoleh x = {affine(simple_x0, p, 's')} dan "
                    f"y = {affine(simple_y0, -q, 's')}, s ∈ ℤ. Keduanya menghasilkan "
                    "himpunan solusi yang sama."
                )
            )
    steps.append(
        Step(
            title="Menentukan solusi umum",
            reason=(
                "Jika (x₀, y₀) solusi, maka menambah (b/d)·t pada x dan mengurangi (a/d)·t dari y "
                "tidak mengubah nilai ax + by, sebab a·(b/d)·t − b·(a/d)·t = 0. "
                "Teorema menjamin semua solusi bulat berbentuk seperti ini."
            ),
            formula=["x = x₀ + (b/d)·t", "y = y₀ − (a/d)·t,   t ∈ ℤ"],
            substitution=[
                f"b/d = {num(b)}/{d} = {num(p)},   a/d = {num(a)}/{d} = {num(q)}",
            ],
            work=work7,
            result=f"x = {x_gen},   y = {y_gen},   t ∈ ℤ",
            status="ok",
        )
    )

    # ── Langkah 8: solusi bulat positif ─────────────────────────────────────
    lo, hi, feasible, x_lines, y_lines = positive_solutions(x0, p, y0, q)
    work8: list = [
        Text("Syarat x > 0:"),
        MathLines(_without_repeats([f"{x_gen} > 0"] + x_lines)),
        Text("Syarat y > 0:"),
        MathLines(_without_repeats([f"{y_gen} > 0"] + y_lines)),
    ]
    positive_summary: str
    if not feasible:
        work8.append(Text("Tidak ada bilangan bulat t yang memenuhi kedua syarat sekaligus."))
        positive_summary = "tidak ada"
        positive_count = 0
        result8 = "Tidak ada solusi dengan x > 0 dan y > 0."
    elif lo is not None and hi is not None:
        count = positive_count = hi - lo + 1
        work8.append(MathLines([f"Gabungan kedua syarat: {num(lo)} ≤ t ≤ {num(hi)}  →  {count} nilai t"]))
        shown = range(lo, hi + 1) if count <= MAX_LISTED_POSITIVE else range(lo, lo + 10)
        work8.append(
            Table(
                headers=["t", "x", "y"],
                rows=[[num(t), num(x0 + p * t), num(y0 - q * t)] for t in shown],
                caption="" if count <= MAX_LISTED_POSITIVE else f"Ditampilkan 10 dari {count} solusi.",
            )
        )
        pairs = [f"({num(x0 + p * t)}, {num(y0 - q * t)})" for t in shown]
        if count == 1:
            positive_summary = f"1 pasang: {pairs[0]}"
        elif count <= MAX_LISTED_POSITIVE:
            positive_summary = f"{count} pasang: " + ", ".join(pairs)
        else:
            positive_summary = f"{count} pasang"
        result8 = f"Ada {count} solusi bulat positif."
    else:
        start = lo if lo is not None else hi
        direction = 1 if lo is not None else -1
        bound_text = f"t ≥ {num(lo)}" if lo is not None else f"t ≤ {num(hi)}"
        work8.append(MathLines([f"Gabungan kedua syarat: {bound_text}  →  tak hingga banyak nilai t"]))
        shown = [start + direction * i for i in range(5)]
        work8.append(
            Table(
                headers=["t", "x", "y"],
                rows=[[num(t), num(x0 + p * t), num(y0 - q * t)] for t in shown],
                caption="Lima contoh pertama.",
            )
        )
        positive_summary = "tak hingga banyak"
        positive_count = None  # tak hingga
        result8 = "Ada tak hingga banyak solusi bulat positif."
    steps.append(
        Step(
            title="Solusi bilangan bulat positif (x > 0 dan y > 0)",
            reason=(
                "Pada soal cerita (misalnya banyak barang atau uang), x dan y biasanya harus "
                "positif. Kita cari nilai t yang membuat kedua syarat terpenuhi."
            ),
            formula=["x₀ + (b/d)·t > 0", "y₀ − (a/d)·t > 0"],
            substitution=[f"{x_gen} > 0", f"{y_gen} > 0"],
            work=work8,
            result=result8,
            status="ok" if feasible else "",
        )
    )

    conclusion = [
        f"Persamaan {eq} memiliki tak hingga banyak solusi bilangan bulat karena "
        f"FPB({num(a)}, {num(b)}) = {d} membagi {num(c)}.",
        f"Solusi khusus dari Identitas Bezout: (x₀, y₀) = ({num(x0)}, {num(y0)}).",
        f"Solusi umum: x = {x_gen} dan y = {y_gen}, untuk setiap bilangan bulat t.",
        f"Solusi bulat positif (x > 0, y > 0): {positive_summary}.",
    ]
    summary = [
        ("FPB(a, b)", str(d)),
        ("Solusi khusus", f"({num(x0)}, {num(y0)})"),
        ("Solusi bulat positif", positive_summary),
    ]
    if simple_x0 != x0:
        summary.append(("Bentuk sederhana", f"x = {affine(simple_x0, p, 's')},  y = {affine(simple_y0, -q, 's')}"))
    return Solution(
        solvable=True,
        headline="Persamaan memiliki solusi bilangan bulat",
        problem=[eq],
        method=method,
        steps=steps,
        conclusion=conclusion,
        summary=summary,
        answer=[f"x = {x_gen}", f"y = {y_gen}", "t ∈ ℤ"],
        data={"d": d, "x0": x0, "y0": y0, "p": p, "q": q, "positive_count": positive_count,
              "positive_range": (lo, hi) if feasible else None},
    )


def mul2(a: int, b: int) -> str:
    return f"{par(a)} {TIMES} {par(b)}"


def _shifted(var: str, amount: int) -> str:
    """var + amount dengan tanda rapi: _shifted("s", -100) -> "s − 100"."""
    if amount == 0:
        return var
    return f"{var} {MINUS} {-amount}" if amount < 0 else f"{var} + {amount}"
