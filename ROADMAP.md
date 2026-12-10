# Roadmap Project

## Status akhir

Semua fase pengerjaan tugas besar telah selesai dan diverifikasi pada 10 Desember 2026. Workbook manual telah diedit dan terintegrasi sebagai Lampiran 5. Paket pengumpulan final siap kirim berada di `dist/`.

| Fase | Cakupan | Status |
|---:|---|---:|
| 1 | Validasi sumber survei, pembersihan format, dan dataset berkode | Selesai |
| 2 | Statistika deskriptif dan dokumentasi awal | Selesai |
| 3 | Inferensi parameter, uji rata-rata, uji variansi, regresi, dan diagnostik | Selesai |
| 4 | Integrasi hasil ke laporan LaTeX dan pemeriksaan struktur | Selesai |
| 5 | Pembuatan serta validasi slide Beamer | Selesai |
| 6 | Uraian perhitungan manual berbasis workbook, evaluasi LibreOffice, dan integrasi PDF | Selesai |
| 7 | Audit kepatuhan, validasi statistik/dokumen, pemeriksaan privasi, dan packaging final | Selesai |

## Kriteria kelulusan final

- Laporan final: 64 halaman PDF A4 (termasuk 15 halaman PDF workbook Lampiran 5).
- Slide final: 13 halaman PDF 16:9.
- Workbook: 10 lembar, formula aktif, 0 error formula setelah kalkulasi LibreOffice, terintegrasi pada Lampiran 5.
- Validasi silang workbook–Python: 17/17 `LULUS`; selisih maksimum `2,503568×10⁻⁵`.
- QA dataset/deskriptif: 9/9 pemeriksaan lulus.
- ZIP final: tepat dua PDF sesuai spesifikasi, tanpa source code, workbook, dataset, atau CSV beridentitas.
- Identitas keluaran: Kelas RC, Kelompok 3, lima anggota.

Rincian compliance matrix dan bukti audit tersedia di `docs/compliance-matrix-phase7.md`. Arsip `dist/` sengaja tidak dilacak Git agar source repository tidak tercampur dengan berkas pengumpulan lokal.
