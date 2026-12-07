---
version: 1
slug: "templates-base-html"
primary_target: "templates/base.html"
related_targets: ["templates/index.html","templates/diophantine.html","templates/kongruensi.html","templates/panduan.html","templates/tentang.html"]
---

# DioSolve web app (all routes)

Scope: Beranda, Persamaan Diophantine, Sistem Kongruensi, Panduan Materi, Tentang. Mode: Operate (solver pages, home), Read (Panduan, Tentang).
Audience/job: siapa saja yang belajar Teori Bilangan, di HP dan laptop; memasukkan soal, membaca penyelesaian langkah demi langkah sampai paham.
Constraints: Flask + HTML/CSS/JS, tanpa CDN (font di-host sendiri), Bahasa Indonesia, algoritma tidak boleh diubah demi tampilan.

## Direction contract

THESIS: A modern tech mathematics dashboard where the worked solution is the product: every step reads as a clean, ordered card (alasan, rumus, substitusi, perhitungan, hasil) under a final-answer card. Refuses the bare calculator that prints only an answer.
OWN-WORLD: Navy sidebar shell, white rounded cards (14px) on a cool near-white ground, purple-to-blue gradient used only on surfaces (hero panel, primary buttons, answer-card edge, active nav), cyan as the single accent for highlights and focus. Inter (self-hosted) for UI; a math serif stack for formulas with italic variables; tabular numerals everywhere numbers align. Consistent authored stroke icons.
STORY: Visitor sees "Solve Math. Understand Every Step.", picks a solver, enters numbers in a clear form, gets the final answer first, then follows numbered steps with a sticky step index, and can learn the theory in Panduan.
FIRST VIEWPORT: Desktop: navy sidebar left (logo, five nav items); main area hero panel with headline, short Indonesian description, two primary actions, and a live worked-example card computed by the real solver. Mobile: top bar with logo, bottom tab bar, hero stacked.
FORM: pinned by user; seed: none (pinned) — "Modern Tech Mathematics Dashboard ... Dominasi warna navy, ungu, putih, dan aksen cyan ... gradient ungu dan biru secara halus ... Inter atau Poppins".
FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
