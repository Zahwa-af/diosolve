# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Python (Flask) untuk logika matematika dan server; HTML + CSS + JavaScript biasa untuk tampilan (ditetapkan pengguna). Tanpa CDN, tanpa API berbayar atau AI eksternal. Harus dapat di-hosting online agar bisa dibuka dari perangkat apa pun tanpa jaringan Wi-Fi yang sama.

## Users

Siapa saja yang mempelajari Teori Bilangan: mahasiswa yang belajar mandiri, dosen, dan juri PKM-KC yang menilai aplikasi. Dipakai dari HP maupun laptop, di mana saja.

## Product Purpose

DioSolve (Diophantine and Congruence Solver) menyelesaikan Persamaan Diophantine linear ax + by = c dan sistem kongruensi x ≡ aᵢ (mod mᵢ) secara otomatis, dan menampilkan seluruh proses dari awal sampai hasil akhir. Berhasil bila pengguna memahami *mengapa* jawabannya benar, bukan hanya melihat jawabannya.

## Positioning

Proyek PKM-KC topik KC-5: "Solver Cerdas Persamaan Diophantine dan Sistem Kongruensi dengan Penjelasan Langkah demi Langkah". Setiap fitur berlandaskan Algoritma Euclid, Identitas Bezout, dan Chinese Remainder Theorem. Setiap langkah memuat alasan, rumus, substitusi angka, proses perhitungan, dan hasil.

## Capabilities and Constraints

- Diophantine: Euclid → cek d | c → Bezout (substitusi balik) → solusi khusus → solusi umum → solusi bulat positif.
- Kongruensi: 2–8 kongruensi; CRT klasik bila modulus relatif prima, CRT umum (penggabungan dengan Bezout) bila tidak; pesan jelas bila tidak ada solusi.
- Menu: Beranda, Persamaan Diophantine, Sistem Kongruensi, Panduan Materi, Tentang Aplikasi.
- Bahasa Indonesia yang mudah dipahami; input tidak valid ditangani dengan pesan yang jelas.

## Brand Commitments

Nama: DioSolve (Diophantine and Congruence Solver). Tampilan modern, sederhana, mudah digunakan (permintaan pengguna).

## Evidence on Hand

Tidak ada logo, foto, data tim, atau testimoni. Halaman Tentang tidak memuat info tim (keputusan pengguna). Jangan mengarang nama, kampus, atau klaim.

## Product Principles

1. Proses lebih penting daripada jawaban: tidak pernah hanya menampilkan hasil akhir.
2. Matematika harus benar: setiap hasil diverifikasi di dalam penjelasan itu sendiri.
3. Bisa dipakai siapa saja, di perangkat apa saja.
