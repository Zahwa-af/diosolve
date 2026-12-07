# DioSolve — Diophantine and Congruence Solver

DioSolve adalah aplikasi web untuk menyelesaikan **persamaan Diophantine linear** `ax + by = c` dan **sistem kongruensi linear** `x ≡ aᵢ (mod mᵢ)`. Setiap jawaban selalu disertai langkah penyelesaian yang lengkap, bukan hanya hasil akhirnya.

Topik PKM-KC **KC-5: Solver Cerdas Persamaan Diophantine dan Sistem Kongruensi dengan Penjelasan Langkah demi Langkah**. Perhitungannya memakai Algoritma Euclid, Identitas Bezout, dan Chinese Remainder Theorem (CRT).

- Semua perhitungan ditulis dalam Python, tanpa API berbayar dan tanpa AI eksternal.
- Tampilan memakai HTML, CSS, dan JavaScript biasa. Tidak ada CDN, dan font Inter disimpan di dalam proyek.
- Tampilan menyesuaikan layar laptop maupun HP.

---

## 1. Fitur

### A. Persamaan Diophantine `ax + by = c`

Masukkan nilai a, b, dan c. Contohnya, 172, 20, 1000 dibaca sebagai `172x + 20y = 1000`.

1. **Mengenali bentuk persamaan.** Aplikasi menentukan nilai a, b, dan c.
2. **Algoritma Euclid.** FPB(a, b) dihitung dalam tabel pembagian `rₖ₋₁ = qₖ · rₖ + rₖ₊₁`.
3. **Cek keberadaan solusi.** Solusi bulat ada jika dan hanya jika `d | c`, dengan `d = FPB(a, b)`. Bila tidak ada solusi, aplikasi menjelaskan alasannya dan menyarankan nilai c terdekat yang membuat persamaan punya solusi.
4. **Identitas Bezout.** Substitusi balik dari tabel Euclid menghasilkan `d = au + bv`.
5. **Menyesuaikan tanda.** Langkah ini hanya muncul bila a atau b negatif.
6. **Solusi khusus.** `x₀ = u · c/d` dan `y₀ = v · c/d`.
7. **Solusi umum.** `x = x₀ + (b/d)t` dan `y = y₀ − (a/d)t` untuk `t ∈ ℤ`, beserta tabel contoh nilai t.
8. **Solusi bulat positif.** Aplikasi menghitung batas t, lalu mendaftar semua pasangan positif. Jika banyaknya tak hingga, aplikasi menyatakannya.

Aplikasi juga menampilkan *bentuk sederhana* solusi umum, yaitu bentuk dengan x₀ terkecil yang tidak negatif.

### B. Sistem kongruensi (CRT)

Isi 2 sampai 8 baris `x ≡ a (mod m)`. Baris dapat ditambah atau dihapus. Jumlah langkah bergantung pada jenis sistem.

1. **Menyederhanakan sisa.** Setiap aᵢ dinyatakan dalam rentang `0 ≤ aᵢ < mᵢ`.
2. **Mengecek apakah modulus relatif prima.** FPB setiap pasangan modulus dihitung.
3. **Penyelesaian.** Caranya tergantung hasil langkah 2.
   - Jika semua modulus relatif prima, dipakai **CRT klasik**. Aplikasi menghitung M = m₁·m₂·…, Mᵢ = M/mᵢ, dan invers yᵢ = Mᵢ⁻¹ (mod mᵢ) lewat Euclid dan Bezout. Hasilnya `x ≡ Σ aᵢMᵢyᵢ (mod M)`.
   - Jika ada modulus yang tidak relatif prima, dipakai **CRT umum**. Syarat `FPB(mᵢ, mⱼ) | (aⱼ − aᵢ)` dicek untuk setiap pasangan. Bila syarat terpenuhi, kongruensi digabung satu per satu. Hasilnya berlaku modulo KPK semua modulus. Bila ada pasangan yang bertentangan, aplikasi menjelaskan pertentangannya.
4. **Pemeriksaan.** Jawaban disubstitusikan kembali ke setiap kongruensi.

### C. Format setiap langkah

Setiap langkah ditampilkan dalam lima bagian:

| Bagian | Isi |
|---|---|
| **Alasan** | Mengapa langkah atau metode ini dipakai |
| **Rumus** | Rumus umum yang digunakan |
| **Substitusi** | Rumus dengan angka dari soal |
| **Perhitungan** | Proses hitung (tabel Euclid, rantai substitusi balik, dll.) |
| **Hasil langkah** | Hasil yang dibawa ke langkah berikutnya |

Halaman hasil diakhiri kartu **Kesimpulan**.

### D. Halaman dan fitur lain

- **Beranda.** Berisi pengantar dan contoh penyelesaian yang dihitung langsung oleh solver.
- **Jawaban Akhir.** Kartu ringkasan yang dapat disalin, dicetak, atau disimpan sebagai PDF lewat menu cetak browser.
- **Daftar langkah.** Langkah-langkah dapat diringkas atau dibuka semua. Di layar lebar, daftar isi langkah ikut bergulir.
- **Panduan Materi.** Penjelasan Algoritma Euclid, Identitas Bezout, persamaan Diophantine, kongruensi, CRT klasik, dan CRT umum, dengan contoh yang dihitung oleh kode yang sama.
- **Tentang Aplikasi.** Berisi tujuan, fitur, cara kebenaran hasil dijaga, teknologi, dan batasan aplikasi.
- **Validasi input.** Input diperiksa di browser dan diperiksa ulang di server. Pesan kesalahan muncul di bawah kolom yang salah dan sebagai notifikasi.
- **Contoh soal siap klik** di setiap halaman solver.
- **Tautan hasil dapat dibagikan**, misalnya `/diophantine?a=172&b=20&c=1000`.

---

## 2. Struktur folder

```
Projek UAS Teori Bilangan/
├── app.py                 Aplikasi web Flask (rute halaman)
├── icons.py               Ikon SVG yang dipakai di tampilan
├── wsgi.py                Titik masuk untuk PythonAnywhere
├── requirements.txt       Daftar pustaka Python (versi dikunci)
├── render.yaml            Konfigurasi deploy Render (Blueprint)
├── gunicorn.conf.py       Pengaturan server produksi Gunicorn
├── .python-version        Versi Python untuk hosting (3.12.10)
├── Procfile               Perintah start untuk hosting lain
├── jalankan.bat           Jalankan aplikasi di Windows dengan klik dua kali
├── diosolve/              Inti matematika (tanpa Flask)
│   ├── euclid.py          Euclid, Bezout (substitusi balik), invers modulo
│   ├── diophantine.py     Solver ax + by = c
│   ├── congruence.py      Solver CRT klasik dan CRT umum
│   ├── validation.py      Pemeriksaan input dan pesan kesalahan
│   ├── steps.py           Struktur data langkah penyelesaian
│   └── formatting.py      Penulisan angka dan rumus (−, ×, subskrip)
├── templates/             Halaman HTML (Jinja2)
├── static/                CSS, JavaScript, font, dan ikon situs
└── tests/                 Pengujian otomatis
```

---

## 3. Menjalankan di komputer sendiri

Perlu **Python 3.10 atau lebih baru** (https://www.python.org/downloads/). Saat memasang Python di Windows, centang *Add Python to PATH*.

### Cara termudah (Windows)

Klik dua kali **`jalankan.bat`**. Pada pemakaian pertama, file ini:

1. membuat lingkungan virtual `.venv`;
2. memasang Flask;
3. menjalankan server;
4. membuka browser ke `http://127.0.0.1:5000`.

Untuk menghentikan aplikasi, tutup jendela hitamnya.

### Cara manual (Windows, macOS, Linux)

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
python app.py
```

Setelah itu, buka `http://127.0.0.1:5000`.

### Membuka dari HP di jaringan Wi-Fi yang sama

```bash
python app.py --host 0.0.0.0
```

Di HP, buka `http://<alamat-IP-laptop>:5000`. Alamat IP laptop dapat dilihat dengan perintah `ipconfig` (Windows), misalnya `192.168.1.5`.

Cara ini hanya berlaku dalam satu jaringan. Agar aplikasi dapat dibuka **dari mana saja tanpa Wi-Fi yang sama**, lakukan deploy online seperti di bagian 4.

---

## 4. Deploy online (bisa dibuka siapa saja, dari perangkat apa saja)

Setelah di-deploy, DioSolve memiliki alamat publik seperti `https://nama-aplikasi.onrender.com`. Alamat ini dapat dibuka dari HP atau laptop mana pun yang terhubung ke internet. Pilih salah satu cara berikut. Keduanya gratis, tetapi deploy harus dilakukan dengan akun Anda sendiri.

### Pilihan A — Render (disarankan)

Semua konfigurasi Render sudah tersedia di proyek ini:

| File | Isi |
|---|---|
| `render.yaml` | Layanan web gratis bernama `diosolve`, beserta perintah build dan start |
| `requirements.txt` | Flask dan Gunicorn, dengan versi yang sama seperti saat pengujian |
| `gunicorn.conf.py` | Server mendengarkan di `0.0.0.0` dan port dari variabel `PORT` |
| `.python-version` | Python 3.12.10. Tanpa file ini Render memakai versi terbarunya (3.14), yang belum diuji untuk DioSolve |

**Pengaturan yang dipakai Render:**

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn --config gunicorn.conf.py app:app`

#### Langkah 1 — Jalankan pengujian

Buka terminal di folder proyek (di VS Code: *Terminal → New Terminal*), lalu jalankan:

```powershell
.venv\Scripts\python -m unittest discover -s tests -t .
```

Lanjutkan hanya bila baris terakhir berbunyi `OK`.

#### Langkah 2 — Unggah proyek ke GitHub

1. Masuk ke https://github.com (buat akun bila belum punya).
2. Klik **+ → New repository**.
3. Isi kolom berikut:
   - *Repository name*: `diosolve`;
   - *Public* atau *Private*: keduanya bisa dipakai di Render;
   - **jangan** centang *Add a README file*, karena proyek ini sudah punya README.
4. Klik **Create repository**. Salin alamat yang muncul, misalnya `https://github.com/NAMA-ANDA/diosolve.git`.
5. Di terminal folder proyek, jalankan:

   ```powershell
   git init
   git add .
   git status
   ```

   Periksa daftar dari `git status`: harus ada `app.py`, `diosolve/`, `templates/`, `static/`, `requirements.txt`, `render.yaml`, `gunicorn.conf.py`, dan `.python-version`. Folder `.venv/` dan `__pycache__/` **tidak boleh** ada; keduanya sudah dikecualikan oleh `.gitignore`.
6. Simpan versi pertama, lalu kirim ke GitHub:

   ```powershell
   git commit -m "DioSolve siap deploy"
   git branch -M main
   git remote add origin https://github.com/NAMA-ANDA/diosolve.git
   git push -u origin main
   ```

   Saat `git push` pertama kali, jendela login GitHub akan terbuka di browser. Masuk dan izinkan aksesnya.
7. Muat ulang halaman repository di GitHub. File-file proyek harus sudah terlihat.

#### Langkah 3 — Deploy di Render

1. Buka https://render.com dan pilih **Get Started**, lalu daftar atau masuk **dengan akun GitHub**.
2. Di dasbor, klik **New → Blueprint**.
3. Hubungkan GitHub bila diminta (*Connect GitHub / Configure account*). Izinkan Render mengakses repository `diosolve`, lalu klik **Connect** pada repository tersebut.
4. Isi nama Blueprint (misalnya `diosolve`) dan pilih branch `main`. Render akan menampilkan layanan web **diosolve** dengan paket **Free**, yang dibaca dari `render.yaml`.
5. Klik **Deploy Blueprint**.

**Jika tidak memakai Blueprint**, pilih **New → Web Service**, hubungkan repository `diosolve`, lalu isi:

| Kolom | Isi |
|---|---|
| Name | `diosolve` |
| Language | `Python 3` |
| Branch | `main` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn --config gunicorn.conf.py app:app` |
| Compute plan | `Free` |

Kemudian klik **Deploy Web Service**.

#### Langkah 4 — Pantau proses deploy

Buka layanan **diosolve** di dasbor Render, lalu buka tab **Logs**. Proses build biasanya selesai dalam 2–5 menit. Urutan yang normal:

1. Render memasang Python 3.12.10.
2. Muncul baris `Successfully installed ... Flask-3.1.3 ... gunicorn-27.0.1`.
3. Gunicorn mulai berjalan, ditandai baris `Listening at: http://0.0.0.0:10000`.
4. Status layanan berubah menjadi **Live**.

Jika status berubah menjadi **Failed**, baca pesan merah di Logs, lalu lihat tabel masalah umum di bawah.

#### Langkah 5 — Dapatkan dan uji link publik

1. Link publik tertera di bagian atas halaman layanan, berbentuk `https://diosolve.onrender.com`. Jika nama `diosolve` sudah dipakai orang lain, Render menambahkan akhiran acak, misalnya `https://diosolve-ab12.onrender.com`.
2. Buka link tersebut di laptop.
3. Buka juga di HP **memakai data seluler, bukan Wi-Fi**. Jika halaman terbuka, DioSolve sudah bisa diakses dari mana saja.
4. Coba satu soal di setiap solver, misalnya:
   - `172x + 20y = 1000` → x = 500 + 5t;
   - x ≡ 2 (mod 3), x ≡ 3 (mod 5), x ≡ 2 (mod 7) → x ≡ 23 (mod 105).

#### Memperbarui aplikasi

Setelah mengubah kode, jalankan pengujian lagi. Lalu kirim perubahannya:

```powershell
git add .
git commit -m "Jelaskan perubahan di sini"
git push
```

Render akan membangun dan menayangkan versi baru secara otomatis.

#### Masalah yang umum terjadi

| Gejala di Render | Penyebab dan solusi |
|---|---|
| Halaman pertama butuh sekitar 1 menit untuk terbuka | Normal pada paket gratis: layanan "tidur" setelah 15 menit tanpa pengunjung, lalu bangun lagi saat dibuka |
| Logs menunjukkan Python 3.14 | File `.python-version` belum ikut terunggah. Jalankan `git add .python-version`, commit, lalu push |
| `ModuleNotFoundError` | Ada pustaka yang belum tercantum di `requirements.txt` |
| `No open ports detected` atau deploy gagal saat start | Start Command salah ketik. Isinya harus persis `gunicorn --config gunicorn.conf.py app:app` |
| `TemplateNotFound` atau CSS tidak termuat | Huruf besar/kecil pada nama file tidak sesuai (server Linux membedakannya). Jalankan pengujian; `tests/test_deploy.py` memeriksa hal ini |

Batas paket gratis Render: 0,1 CPU, 512 MB RAM, dan 750 jam per bulan. Jumlah ini cukup untuk DioSolve karena aplikasi tidak menyimpan data apa pun.

### Pilihan B — PythonAnywhere

1. **Buat akun.** Daftar akun *Beginner* (gratis) di https://www.pythonanywhere.com.
2. **Unggah proyek.**
   - Kompres folder proyek menjadi `diosolve.zip`, tanpa `.venv`.
   - Di tab **Files**, unggah file zip tersebut.
   - Buka **Bash console**, lalu jalankan:
     ```bash
     unzip diosolve.zip -d diosolve
     pip3 install --user -r diosolve/requirements.txt
     ```
   - Pastikan `app.py` berada tepat di `/home/<username>/diosolve/`. Jika masih berada di dalam subfolder, pindahkan isinya ke folder tersebut.
3. **Buat web app.** Di tab **Web**, pilih **Add a new web app → Manual configuration**, lalu pilih versi Python terbaru yang tersedia.
4. **Atur file WSGI.** Buka file WSGI yang tertera di tab Web, hapus semua isinya, lalu ganti dengan:
   ```python
   import sys
   sys.path.insert(0, "/home/<username>/diosolve")
   from wsgi import application
   ```
   Ganti `<username>` dengan nama akun PythonAnywhere Anda.
5. **Petakan file statis (opsional, membuat halaman lebih cepat).** Di bagian *Static files*, isi URL `/static/` dan directory `/home/<username>/diosolve/static/`.
6. **Aktifkan aplikasi.** Klik **Reload**. Aplikasi dapat dibuka di `https://<username>.pythonanywhere.com`.

Catatan: pada akun gratis, web app perlu diperpanjang secara berkala lewat tombol di tab **Web**.

### Pilihan C — Tautan sementara dari laptop (tanpa akun hosting)

Cara ini cocok untuk demo singkat, misalnya saat presentasi. Aplikasi hanya dapat dibuka selama laptop menyala dan perintah tetap berjalan.

1. Pasang **cloudflared**:
   ```bash
   winget install Cloudflare.cloudflared
   ```
2. Jalankan DioSolve seperti biasa dengan `python app.py`.
3. Di jendela terminal lain, jalankan:
   ```bash
   cloudflared tunnel --url http://127.0.0.1:5000
   ```
4. Bagikan alamat `https://….trycloudflare.com` yang muncul. Alamat ini berubah setiap kali perintah dijalankan ulang.

---

## 5. Contoh penggunaan

Contoh berikut adalah keluaran asli aplikasi. Semua contoh tersedia sebagai tombol di halaman solver.

### Persamaan Diophantine

| Soal | Hasil |
|---|---|
| `172x + 20y = 1000` | FPB = 4 dan 4 \| 1000, jadi ada solusi. Bezout memberi 4 = 2·172 − 17·20. Solusi khusus (500, −4250). Solusi umum **x = 500 + 5t, y = −4250 − 43t**. Solusi bulat positif hanya satu: **(5, 7)**. |
| `5x + 3y = 100` | FPB = 1. Solusi umum **x = −100 + 3t, y = 200 − 5t**. Ada 6 pasang solusi positif: (2, 30), (5, 25), (8, 20), (11, 15), (14, 10), (17, 5). |
| `−12x + 18y = 30` | FPB = 6. Langkah *menyesuaikan tanda* ikut muncul. Solusi umum **x = 5 + 3t, y = 5 + 2t**. Solusi positifnya tak hingga banyak. |
| `6x + 9y = 10` | **Tidak ada solusi bilangan bulat** karena FPB(6, 9) = 3 dan 3 ∤ 10. Saran: ganti c dengan kelipatan 3 terdekat, yaitu 9 atau 12. |

### Sistem kongruensi

| Soal | Hasil |
|---|---|
| x ≡ 2 (mod 3), x ≡ 3 (mod 5), x ≡ 2 (mod 7) | CRT klasik dengan M = 105. Jawaban **x ≡ 23 (mod 105)**. |
| x ≡ 1 (mod 5), x ≡ 3 (mod 7) | CRT klasik dengan M = 35. Jawaban **x ≡ 31 (mod 35)**. |
| x ≡ 1 (mod 4), x ≡ 3 (mod 6) | Modulus tidak relatif prima, tetapi FPB(4, 6) = 2 membagi 3 − 1 = 2. Dengan CRT umum, jawabannya **x ≡ 9 (mod 12)**, dengan 12 = KPK(4, 6). |
| x ≡ 1 (mod 4), x ≡ 2 (mod 6) | **Tidak ada solusi.** Kongruensi pertama membuat x ganjil (sisa 1 mod 2), sedangkan kongruensi kedua membuat x genap (sisa 0 mod 2). |

### Input tidak valid yang ditangani

| Input | Pesan |
|---|---|
| Kolom kosong | "… wajib diisi" |
| `1.5` | "… harus bilangan bulat, bukan desimal" |
| `1.000` | "… harus ditulis tanpa titik atau koma. Jika maksudnya ribuan, tulis 1000" |
| `abc` | "… harus berupa bilangan bulat" |
| Lebih dari 18 digit | "… terlalu besar" |
| a = 0 dan b = 0 | Tidak diterima karena FPB(0, 0) tidak terdefinisi |
| Modulus kurang dari 2 | "… harus bernilai minimal 2" |
| Kurang dari 2 kongruensi | Diminta mengisi minimal 2 kongruensi |

---

## 6. Pengujian

Jalankan semua pengujian dari folder proyek:

```bash
python -m unittest discover -s tests -t .
```

Di Windows, bila memakai lingkungan dari `jalankan.bat`, jalankan `.venv\Scripts\python -m unittest discover -s tests -t .`.

**Hasil terakhir: 66 pengujian, semuanya lulus (sekitar 40 detik).** Pengujian mencakup:

- **Contoh manual dari buku teks.** Contohnya FPB(172, 20) = 4 dengan tabel Euclid lengkap, Bezout untuk 172 dan 20 serta 240 dan 46, dan soal Sun Zi.
- **Diophantine menyeluruh.** Semua kombinasi a, b ∈ [−12, 12] dan c ∈ [−30, 30] diuji. Untuk setiap persamaan dicek bahwa keputusan ada atau tidak adanya solusi benar, dan bahwa solusi umum memenuhi persamaan. Dicek pula dengan *brute force* bahwa tidak ada solusi yang terlewat.
- **Jumlah solusi positif.** Untuk a, b ∈ [1, 12] dan c ∈ [0, 79], hasilnya dibandingkan dengan pencacahan langsung.
- **Bezout dan invers modulo.** Masing-masing diuji dengan 3000 dan 2000 pasangan acak.
- **CRT.** 1500 sistem acak (modulus 2–18, sisa −30 sampai 30, termasuk modulus yang tidak relatif prima) dibandingkan dengan pencarian *brute force* di seluruh rentang KPK.
- **Kebenaran penjelasan langkah.** Setiap persamaan angka yang tampil di langkah penyelesaian dihitung ulang, misalnya baris tabel Euclid, setiap baris substitusi balik Bezout, baris *Cek*, dan tabel CRT. Pemeriksaan ini dijalankan pada soal contoh dan ratusan soal acak (`tests/test_explanations.py`). Pemeriksanya sendiri juga diuji: kesalahan yang sengaja disisipkan harus tertangkap.
- **Validasi input.** Mencakup desimal, pemisah ribuan (`1.000`), huruf, kosong, terlalu besar, a = b = 0, modulus < 2, dan jumlah kongruensi.
- **Kesiapan deployment** (`tests/test_deploy.py`). Isinya:
  - setiap pustaka yang dipakai tercantum di `requirements.txt`;
  - Gunicorn memakai `0.0.0.0` dan port dari `PORT`;
  - isi `render.yaml` benar dan mode debug mati;
  - nama file template, CSS, JS, dan font cocok persis termasuk huruf besar/kecil;
  - CSS dan JS dikirim dengan tipe yang benar;
  - tidak ada password, API key, atau file `.env` di proyek.
- **Aplikasi web.** Semua halaman terbuka, setiap contoh soal menampilkan hasil, input tidak valid ditolak dengan pesan yang jelas, halaman 404 bekerja, dan teks input selalu di-*escape* (aman dari HTML sisipan).

Selain itu, tampilan diuji di browser (Edge) pada layar laptop dan HP. Yang diperiksa:

- menambah dan menghapus baris kongruensi;
- validasi di browser;
- indikator loading;
- tombol salin dan tombol ringkas/buka langkah;
- 9 halaman pada lebar 360 px dan 412 px (HP), 768 px (tablet), dan 1366 px (laptop): tidak ada geser horizontal, CSS dan font termuat, dan kelima menu terlihat.

---

## 7. Saran pengembangan

1. **Kongruensi linear berkoefisien**, yaitu `ax ≡ b (mod m)`, dan sistem yang memuat bentuk ini.
2. **Input berupa ketikan persamaan** seperti `172x + 20y = 1000`, tidak hanya kolom a, b, c.
3. **Persamaan Diophantine tiga variabel** `ax + by + cz = d`.
4. **Ekspor PDF langsung** dari server, tanpa lewat menu cetak browser.
5. **Mode gelap** dan pilihan ukuran huruf.
6. **Riwayat soal** yang tersimpan di browser (localStorage).
7. **Mode latihan.** Aplikasi memberi soal acak, pengguna mengisi tiap langkah, lalu aplikasi memeriksanya.
8. **Bahasa Inggris** sebagai pilihan bahasa kedua.

---

## Lisensi pihak ketiga

- **Font Inter** — SIL Open Font License 1.1 (`static/fonts/OFL.txt`).
- **Flask** — BSD-3-Clause.
