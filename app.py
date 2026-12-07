"""DioSolve — Diophantine and Congruence Solver (aplikasi web Flask).

Menjalankan secara lokal:
    python app.py                  → http://127.0.0.1:5000
    python app.py --host 0.0.0.0   → dapat dibuka perangkat lain di jaringan yang sama

Di hosting (Render) aplikasi dijalankan oleh server produksi Gunicorn:
    gunicorn --config gunicorn.conf.py app:app
Mode debug tidak pernah aktif di hosting: Gunicorn tidak memanggil app.run(), dan
`--debug` hanya berlaku saat dijalankan manual dengan `python app.py --debug`.
"""

from __future__ import annotations

import argparse
import logging
import mimetypes
import os
import re

from flask import Flask, render_template, request
from markupsafe import Markup, escape

from diosolve import __version__
from diosolve.congruence import solve_crt
from diosolve.diophantine import equation_text, solve_diophantine
from diosolve.euclid import bezout, euclid, modular_inverse
from diosolve.formatting import congruence, lin, num
from icons import ICONS
from diosolve.validation import (
    MAX_CONGRUENCES,
    MAX_DIGITS,
    MIN_CONGRUENCES,
    InputError,
    parse_congruences,
    parse_diophantine,
)

# Daftar tipe file bawaan Python berbeda antara Windows dan Linux; pastikan font
# selalu dikirim dengan tipe yang benar di mana pun aplikasi dijalankan.
mimetypes.add_type("font/woff2", ".woff2")

app = Flask(__name__)
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 3600  # file statis boleh di-cache 1 jam
log = logging.getLogger("diosolve")


@app.after_request
def security_headers(response):
    """Header keamanan dasar, berguna saat aplikasi di-hosting online."""
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    return response

NAV = [
    ("home", "/", "Beranda", "home"),
    ("diophantine", "/diophantine", "Persamaan Diophantine", "lattice"),
    ("kongruensi", "/kongruensi", "Sistem Kongruensi", "cycle"),
    ("panduan", "/panduan", "Panduan Materi", "book"),
    ("tentang", "/tentang", "Tentang Aplikasi", "info"),
]

DIOPHANTINE_EXAMPLES = [
    {"a": 172, "b": 20, "c": 1000, "note": "contoh buku teks"},
    {"a": 5, "b": 3, "c": 100, "note": "soal cerita, solusi positif"},
    {"a": -12, "b": 18, "c": 30, "note": "koefisien negatif"},
    {"a": 6, "b": 9, "c": 10, "note": "tidak ada solusi"},
]

CRT_EXAMPLES = [
    {"rows": [(2, 3), (3, 5), (2, 7)], "note": "soal klasik Sun Zi"},
    {"rows": [(1, 5), (3, 7)], "note": "dua kongruensi"},
    {"rows": [(1, 4), (3, 6)], "note": "modulus tidak relatif prima"},
    {"rows": [(1, 4), (2, 6)], "note": "tidak ada solusi"},
]

# Huruf tunggal (variabel) ditulis miring: x, y, a, b, M, t, ... — tetapi tidak di dalam kata (FPB, mod).
_VARIABLE = re.compile(r"(?<![A-Za-z])([A-Za-z])(?![A-Za-z])")


_NUMBER = re.compile(r"[−-]?\d+")

app.jinja_env.globals["ICONS"] = ICONS


# Perkalian dua variabel yang ditulis berdempetan pada rumus: ax + by, qb, au + bv.
_PRODUCT = re.compile(r"(?<![A-Za-z])(ax|by|qb|au|bv)(?![A-Za-z])")


@app.template_filter("m")
def math_text(value) -> Markup:
    """Escape teks lalu bungkus variabel dengan <var> agar tampil miring seperti di buku."""
    text = _PRODUCT.sub(r"<var>\1</var>", str(escape(value)))
    text = _VARIABLE.sub(r"<var>\1</var>", text)
    return Markup(text)


@app.template_test("numeric")
def is_numeric(value) -> bool:
    """Sel tabel yang hanya berisi bilangan (dirata-kanankan)."""
    return isinstance(value, str) and bool(_NUMBER.fullmatch(value))


@app.context_processor
def inject_globals():
    return {"nav": NAV, "version": __version__}


def _examples_with_text():
    dio = [
        dict(ex, text=equation_text(ex["a"], ex["b"], ex["c"]),
             query=f"a={ex['a']}&b={ex['b']}&c={ex['c']}")
        for ex in DIOPHANTINE_EXAMPLES
    ]
    crt = [
        dict(
            ex,
            text="; ".join(congruence(a, m) for a, m in ex["rows"]),
            parts=[congruence(a, m) for a, m in ex["rows"]],
            query="&".join(f"a={a}&m={m}" for a, m in ex["rows"]),
        )
        for ex in CRT_EXAMPLES
    ]
    return dio, crt


@app.route("/")
def index():
    # Contoh pada hero dihitung langsung oleh solver, bukan teks yang ditulis tangan.
    a, b, c = 172, 20, 1000
    demo = solve_diophantine(a, b, c)
    bz = bezout(euclid(a, b))
    d = demo.data
    demo_lines = [
        ("Soal", demo.problem[0]),
        ("Euclid", f"FPB({a}, {b}) = {d['d']}"),
        ("Syarat", f"{d['d']} | {c}, maka solusi bulat ada"),
        ("Bezout", f"{d['d']} = {lin(bz.u, a, bz.v, b)}"),
        ("Khusus", f"(x₀, y₀) = ({num(d['x0'])}, {num(d['y0'])})"),
        ("Umum", f"{demo.answer[0]},  {demo.answer[1]}"),
    ]
    dio_examples, crt_examples = _examples_with_text()
    return render_template(
        "index.html",
        active="home",
        demo_lines=demo_lines,
        dio_examples=dio_examples,
        crt_examples=crt_examples,
    )


@app.route("/diophantine")
def diophantine():
    values = {key: request.args.get(key, "") for key in ("a", "b", "c")}
    submitted = any(key in request.args for key in ("a", "b", "c"))
    solution, errors, error_fields = None, [], []
    if submitted:
        try:
            a, b, c = parse_diophantine(values)
            solution = solve_diophantine(a, b, c)
        except InputError as exc:
            errors, error_fields = exc.messages, exc.fields
        except Exception:  # pragma: no cover - pengaman bila terjadi kesalahan tak terduga
            log.exception("Gagal menyelesaikan Diophantine %s", values)
            errors = ["Terjadi kesalahan saat menghitung. Periksa kembali input Anda lalu coba lagi."]
    dio_examples, _ = _examples_with_text()
    return render_template(
        "diophantine.html",
        active="diophantine",
        values=values,
        solution=solution,
        errors=errors,
        error_fields=error_fields,
        examples=dio_examples,
        max_digits=MAX_DIGITS,
    )


@app.route("/kongruensi")
def kongruensi():
    residues = request.args.getlist("a")
    moduli = request.args.getlist("m")
    submitted = bool(residues or moduli)
    # Samakan panjang daftar agar setiap baris punya pasangan a dan m.
    length = max(len(residues), len(moduli))
    residues += [""] * (length - len(residues))
    moduli += [""] * (length - len(moduli))
    rows = list(zip(residues, moduli))[: MAX_CONGRUENCES + 4] or [("", "")] * 3

    solution, errors, error_fields = None, [], []
    if submitted:
        try:
            system = parse_congruences(residues, moduli)
            solution = solve_crt(system)
        except InputError as exc:
            errors, error_fields = exc.messages, exc.fields
        except Exception:  # pragma: no cover
            log.exception("Gagal menyelesaikan sistem kongruensi %s %s", residues, moduli)
            errors = ["Terjadi kesalahan saat menghitung. Periksa kembali input Anda lalu coba lagi."]
    _, crt_examples = _examples_with_text()
    return render_template(
        "kongruensi.html",
        active="kongruensi",
        rows=rows,
        solution=solution,
        errors=errors,
        error_fields=error_fields,
        examples=crt_examples,
        min_rows=MIN_CONGRUENCES,
        max_rows=MAX_CONGRUENCES,
        max_digits=MAX_DIGITS,
    )


@app.route("/panduan")
def panduan():
    euclid_example = euclid(172, 20)
    system = [(2, 3), (3, 5), (2, 7)]
    crt_example = solve_crt(system)
    M = crt_example.data["modulus"]
    crt_rows, crt_total = [], 0
    for i, (a, m) in enumerate(system, start=1):
        Mi = M // m
        yi = modular_inverse(Mi, m).inverse
        term = a * Mi * yi
        crt_total += term
        crt_rows.append([str(i), str(a), str(m), str(Mi), str(yi), str(term)])
    return render_template(
        "panduan.html",
        active="panduan",
        euclid_example=euclid_example,
        bezout_example=bezout(euclid_example),
        crt_example=crt_example,
        crt_rows=crt_rows,
        crt_total=crt_total,
    )


@app.route("/tentang")
def tentang():
    return render_template(
        "tentang.html",
        active="tentang",
        max_digits=MAX_DIGITS,
        max_rows=MAX_CONGRUENCES,
    )


@app.errorhandler(404)
def not_found(_error):
    return render_template("error.html", active="", code=404,
                           title="Halaman tidak ditemukan",
                           message="Alamat yang Anda buka tidak tersedia di DioSolve."), 404


@app.errorhandler(500)
def server_error(_error):  # pragma: no cover
    return render_template("error.html", active="", code=500,
                           title="Terjadi kesalahan",
                           message="Server mengalami masalah saat memproses permintaan. Silakan coba lagi."), 500


def default_host() -> str:
    """127.0.0.1 di komputer sendiri; 0.0.0.0 di hosting (yang selalu menyediakan variabel PORT)."""
    if os.environ.get("HOST"):
        return os.environ["HOST"]
    return "0.0.0.0" if os.environ.get("PORT") else "127.0.0.1"


def main() -> None:
    parser = argparse.ArgumentParser(description="Jalankan DioSolve (server pengembangan).")
    parser.add_argument("--host", default=default_host(),
                        help="alamat server (0.0.0.0 agar bisa dibuka perangkat lain)")
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "5000")))
    parser.add_argument("--debug", action="store_true", help="mode pengembangan (jangan dipakai di hosting)")
    args = parser.parse_args()
    print(f"DioSolve berjalan di http://{'127.0.0.1' if args.host == '0.0.0.0' else args.host}:{args.port}")
    app.run(host=args.host, port=args.port, debug=args.debug)


if __name__ == "__main__":
    main()
