# Final Compliance Matrix — Phase 7

Audit akhir mengacu pada `docs/spek-tugas.pdf` dan dilakukan pada 9 Desember 2026.

| Kelompok persyaratan | Ketentuan | Status | Bukti utama |
|---|---|---:|---|
| Umum | Laporan ilmiah berkelompok, maksimum 5 anggota | LULUS | `dist/Laporan-Tubes-Probstat-RC - 3.pdf`, sampul; `identitas.tex` |
| Umum | Minimal 50 sampel nyata dan dua variabel numerik terkait | LULUS | 108 pasangan pada `analisis/2026-12-01/data/data_bersih_anonim.csv`; Lampiran 1 |
| Data | Definisi populasi, sampel, variabel, satuan, sumber, dan teknik sampling | LULUS | Bab II; `analisis/2026-12-01/dokumentasi/validasi_dan_perhitungan.md` |
| Data | Tabel data lengkap dan histogram | LULUS | Bab III dan Lampiran 1; `gambar/figure/histogram_xy.pdf` |
| Deskriptif | Minimum, maksimum, mean, variansi, simpangan baku, dan interpretasi | LULUS | Bab III §3.1 |
| Penaksiran | Selang mean dan variansi pada 90% serta 95%, galat, rumus, dan visualisasi | LULUS | Bab III §3.1; `selang_normal.pdf`, `selang_chi_kuadrat.pdf` |
| Uji hipotesis | Uji satu arah kiri/kanan dan dua arah pada 90%, 95%, 99% | LULUS | Bab III §3.2; `uji_rata_rata.pdf`; tolok ukur μ₀=14 jam/7 hari |
| Uji F | Kelompok berdasarkan X, variansi yang diuji adalah Y, kelompok tidak beririsan | LULUS | Bab III §3.3–3.4; n₁=59, n₂=49; `anggota_kelompok.csv` |
| Uji F | Rasio F, titik kritis 0,05 dan 0,01, grafik, keputusan, interpretasi | LULUS | Bab III §3.4; `distribusi_f.pdf`; Brown–Forsythe sebagai pembanding |
| Regresi | Model Ŷ=a+bX, a dan b, korelasi, R², scatter plot, garis regresi | LULUS | Bab III §3.5; `regresi_xy.pdf` |
| Regresi | Prediksi interpolasi dan ekstrapolasi | LULUS | Bab III §3.5; X=14 dan X=90 |
| Regresi | Uji-t kemiringan pada kepercayaan 95% dan interpretasi | LULUS | Bab III §3.5; `diagnostik_regresi.pdf` |
| Integrasi | Interpretasi terintegrasi dan keterbatasan kausalitas/generaliasi | LULUS | Bab III §3.6 dan Bab IV |
| Struktur | Sampul, daftar isi, Bab I–IV, daftar pustaka, dan lampiran | LULUS | Laporan 64 halaman termasuk Lampiran 5 |
| Lampiran | Data sampel, dokumentasi survei, kode Python, dan uraian perhitungan manual | LULUS | Lampiran 1–5 tersedia; Lampiran 5 adalah PDF workbook manual 15 halaman |
| Spreadsheet | Formula aktif, evaluasi LibreOffice, tanpa error formula | LULUS | `lampiran/perhitungan-manual.xlsx`; 10 lembar; 0 error formula |
| Reproduksibilitas | Pipeline Python, dependencies, generator workbook, dan instruksi build | LULUS | README, `requirements.txt`, catatan verifikasi |
| Privasi | Luaran final tidak memuat email, nama responden, atau NIM responden | LULUS | Pemeriksaan teks PDF; dataset analisis hanya ID berkode |
| Pengumpulan | ZIP hanya memuat dua PDF dengan nama spesifikasi | LULUS | `dist/Tugas-Besar-Probstat-RC - 3.zip`; `unzip -t` lulus |

## Ringkasan QA

Status submission sekarang **final** dan siap kirim. Workbook manual telah diedit dan terintegrasi sebagai Lampiran 5.

- QA deskriptif: 9/9 pemeriksaan lulus.
- Validasi silang workbook: 17/17 `LULUS`.
- Selisih maksimum workbook terhadap Python: `2,503568×10⁻⁵`, dalam toleransi fungsi distribusi spreadsheet `10⁻⁴`.
- Laporan: PDF A4, 64 halaman (termasuk 15 halaman Lampiran 5).
- Slide: PDF 16:9, 13 halaman.
- ZIP: tepat 2 entri PDF; tidak memasukkan source code, workbook, dataset, atau CSV beridentitas.
- Identitas final: Kelas RC, Kelompok 3, lima anggota.

Peringatan nonfatal yang tersisa hanya `Underfull \hbox`/font warning pada bagian tertentu slide dan laporan; tidak ada error LaTeX atau PDF rusak. Paket final siap kirim.
