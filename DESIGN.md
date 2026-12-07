# DESIGN.md — Sistem visual DioSolve

Arah visual yang dipilih pengguna adalah *Modern Tech Mathematics Dashboard*: rapi seperti aplikasi SaaS, dengan dominasi navy, ungu, dan putih serta aksen cyan. Gradient dipakai halus dan hanya di beberapa tempat. Prioritas utamanya adalah keterbacaan langkah matematika.

Sumber kebenaran untuk semua nilai di bawah ini adalah `static/css/style.css`, bagian `:root`. Jika nilai di sana berubah, perbarui juga dokumen ini.

## Warna

| Token | Nilai | Dipakai untuk |
|---|---|---|
| `--navy-900` / `--navy-950` | #0c1230 / #080c24 | Sidebar, panel demo di hero |
| `--ink` | #141a36 | Teks utama |
| `--ink-2` / `--ink-3` | #4b5375 / #646c8c | Teks sekunder, keterangan |
| `--ground` | #f4f5fb | Latar halaman |
| `--surface` | #ffffff | Kartu |
| `--line` / `--line-strong` | #e4e6f0 / #d3d6e4 | Garis kartu dan tabel |
| `--violet-600` / `--violet-700` | #5b3ff0 / #4a2fd6 | Aksi utama, tautan, menu aktif |
| `--violet-50…200` | #f5f3ff … #d9d1ff | Latar lembut, chip |
| `--cyan-400` / `--cyan-700` | #22c7e8 / #0b7d99 | Aksen; cyan-700 dipakai untuk teks |
| `--ok-700` / `--ok-50` | #0d7a5a / #e7f6ef | Status "ada solusi" |
| `--fail-700` / `--fail-50` | #b42536 / #fdeef0 | Status "tidak ada solusi" dan kesalahan input |
| `--grad` | ungu #7c5cff → biru #3d8bff | Tombol utama, logo |
| `--grad-deep` | navy → ungu dengan cahaya cyan | Kartu Jawaban Akhir dan hero |

Aturan penggunaan warna:

- Teks berwarna harus memakai tingkat 700. Cyan-400 dan violet-500 tidak boleh dipakai untuk teks kecil di atas putih.
- Status hasil selalu ditandai dengan ikon dan teks, tidak hanya dengan warna.

## Tipografi

- **UI**: Inter variable, disimpan di `static/fonts` (latin dan latin-ext), dengan cadangan `system-ui`.
- **Matematika**: tumpukan serif matematika, yaitu Cambria Math, STIX Two, Latin Modern Math, lalu Noto Serif.
- **Variabel**: setiap variabel (`x`, `y`, `t`, `a`, `m`, ...) dibungkus `<var>` oleh filter Jinja `|m` (fungsi `math_text` di `app.py`), sehingga tampil miring seperti di buku.
- **Tanda**: pakai tanda minus asli (−, U+2212), tanda kali ×, dan subskrip Unicode (x₀, mᵢ). Fungsinya ada di `diosolve/formatting.py`.

## Bentuk, bayangan, gerak

- **Radius**: `--radius` 14 px untuk kartu, `--radius-lg` 16 px untuk kartu besar, `--radius-sm` 10 px untuk kolom dan chip.
- **Bayangan**: `--shadow-1` untuk keadaan diam, `--shadow-2` untuk hover dan kartu yang ditonjolkan.
- **Easing**: `--ease-out` cubic-bezier(0.16, 1, 0.3, 1).
- **Animasi**:
  - Perpindahan halaman memakai *view transition* lintas dokumen.
  - Elemen masuk dengan sedikit gerakan naik. Animasi ini hanya mengubah transform; opasitas tidak pernah dimulai dari 0, supaya konten tetap terlihat walau animasi gagal.
  - Semua animasi dimatikan pada `prefers-reduced-motion`.

## Tata letak

- **Desktop (≥ 1024 px)**: sidebar tetap selebar 264 px di kiri, konten di kanan.
- **Hasil (≥ 1280 px)**: daftar isi langkah menempel di sisi kanan.
- **Tablet dan HP (≤ 1023 px)**: bilah atas ditambah *tab bar* di bawah dengan 5 menu.
- **Titik henti lain**: 1100, 860, 640, dan 480 px.
- **Cetak**: navigasi disembunyikan dan semua langkah dibuka.

## Komponen inti

- **Kartu Jawaban Akhir** (`_solution.html`): latar gradient gelap, badge status, soal, jawaban utama, ringkasan fakta, saran, dan aksi (lihat langkah, salin, cetak/PDF, ubah soal).
- **Langkah** (`render_step` di `_macros.html`): elemen `<details>` bernomor dengan lima bagian tetap, yaitu Alasan, Rumus, Substitusi, Perhitungan, dan Hasil langkah.
- **Isi langkah** (`render_item`): teks, baris rumus, tabel data (angka rata kanan), rantai substitusi (`=` sejajar), dan grup bersarang.
- **Formulir solver**:
  - kolom berbentuk persamaan (`[a] x + [b] y = [c]` dan `x ≡ [a] (mod [m])`);
  - pratinjau langsung;
  - pesan kesalahan di bawah kolom, ditambah notifikasi (*toast*);
  - tombol dengan indikator "Menghitung…".
- **Ikon**: SVG garis 24×24 dari `icons.py`. Jangan memakai emoji atau karakter Unicode sebagai ikon.

## Larangan

- Teks gradient.
- Garis tepi kiri berwarna sebagai hiasan.
- Label kecil berhuruf kapital di atas judul (*kicker*).
- Informasi tim atau klaim yang tidak dapat dibuktikan (lihat PRODUCT.md).
