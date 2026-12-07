"""Uji aplikasi web: setiap halaman, contoh soal, dan penanganan input tidak valid."""

import unittest

try:
    from app import app, math_text
except ImportError:  # Flask belum terpasang
    app = None


@unittest.skipIf(app is None, "Flask belum terpasang (pip install -r requirements.txt)")
class TestPages(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def get(self, url, status=200):
        response = self.client.get(url)
        self.assertEqual(response.status_code, status, url)
        return response.get_data(as_text=True)

    def test_static_pages(self):
        for url, text in [
            ("/", "Solve Math. Understand Every"),
            ("/diophantine", "Persamaan Diophantine"),
            ("/kongruensi", "Sistem Kongruensi"),
            ("/panduan", "Identitas Bezout"),
            ("/tentang", "Topik KC-5"),
        ]:
            html = self.get(url)
            self.assertIn(text, html, url)
            self.assertIn('aria-current="page"', html, url)

    def test_home_demo_comes_from_solver(self):
        html = self.get("/")
        self.assertIn("FPB(172, 20) = 4", html)
        self.assertIn("500 + 5<var>t</var>", html)

    def test_diophantine_result(self):
        html = self.get("/diophantine?a=172&b=20&c=1000")
        self.assertIn("Jawaban Akhir", html)
        self.assertIn("Persamaan memiliki solusi bilangan bulat", html)
        self.assertIn("172 = 8 × 20 + 12", html)  # tabel Euclid
        self.assertIn("(5, 7)", html)  # solusi positif
        for part in ("Alasan", "Rumus", "Substitusi", "Perhitungan", "Hasil langkah", "Kesimpulan"):
            self.assertIn(part, html)

    def test_diophantine_no_solution(self):
        html = self.get("/diophantine?a=6&b=9&c=10")
        self.assertIn("Tidak ada solusi bilangan bulat", html)
        self.assertIn("9 atau 12", html)

    def test_diophantine_invalid_input(self):
        html = self.get("/diophantine?a=1.5&b=abc&c=")
        self.assertIn("Input belum valid", html)
        self.assertIn("bukan desimal", html)
        self.assertIn("wajib diisi", html)
        self.assertNotIn('id="hasil"', html)
        html = self.get("/diophantine?a=0&b=0&c=4")
        self.assertIn("tidak boleh keduanya 0", html)

    def test_kongruensi_results(self):
        html = self.get("/kongruensi?a=2&m=3&a=3&m=5&a=2&m=7")
        self.assertIn("<var>x</var> ≡ 23 (mod 105)", html)
        self.assertIn("CRT klasik", html)
        html = self.get("/kongruensi?a=1&m=4&a=3&m=6")
        self.assertIn("<var>x</var> ≡ 9 (mod 12)", html)
        html = self.get("/kongruensi?a=1&m=4&a=2&m=6")
        self.assertIn("Sistem tidak memiliki solusi", html)

    def test_kongruensi_invalid(self):
        html = self.get("/kongruensi?a=1&m=1&a=2&m=5")
        self.assertIn("minimal 2", html)
        html = self.get("/kongruensi?a=1&m=5")
        self.assertIn("minimal 2 kongruensi", html)

    def test_all_examples_render(self):
        from app import _examples_with_text

        dio, crt = _examples_with_text()
        for ex in dio:
            self.assertIn('id="hasil"', self.get("/diophantine?" + ex["query"]))
        for ex in crt:
            self.assertIn('id="hasil"', self.get("/kongruensi?" + ex["query"]))

    def test_404(self):
        html = self.get("/tidak-ada", status=404)
        self.assertIn("Halaman tidak ditemukan", html)

    def test_math_filter(self):
        self.assertEqual(str(math_text("ax + by = c")), "<var>ax</var> + <var>by</var> = <var>c</var>")
        self.assertEqual(str(math_text("FPB(a, b) mod m")), "FPB(<var>a</var>, <var>b</var>) mod <var>m</var>")
        self.assertEqual(str(math_text("<script>")), "&lt;script&gt;")  # input selalu di-escape


if __name__ == "__main__":
    unittest.main()
