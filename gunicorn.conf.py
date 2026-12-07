"""Konfigurasi Gunicorn (server produksi) untuk DioSolve di Render.

Dipakai oleh perintah:
    gunicorn --config gunicorn.conf.py app:app

Gunicorn hanya berjalan di Linux/macOS. Di Windows, jalankan aplikasi dengan
`python app.py` atau `jalankan.bat`.
"""

import os

# Render mewajibkan server mendengarkan di host 0.0.0.0 dan port dari variabel PORT
# (nilai bawaan Render: 10000).
bind = f"0.0.0.0:{os.environ.get('PORT', '10000')}"

# Paket gratis Render: 0,1 CPU dan 512 MB RAM. Dua worker sudah cukup dan hemat memori.
workers = int(os.environ.get("WEB_CONCURRENCY", "2"))

# Perhitungan DioSolve selesai dalam hitungan milidetik; batas 60 detik hanya pengaman.
timeout = 60
graceful_timeout = 20

# Catatan akses dan galat dikirim ke layar, sehingga tampil di menu "Logs" di Render.
accesslog = "-"
errorlog = "-"
loglevel = "info"
