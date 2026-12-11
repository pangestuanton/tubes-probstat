# Tugas Besar Probabilitas dan Statistika

**Kelas RC · Kelompok 3 · Semester Ganjil 2026/2027**

Program Studi Teknik Informatika, Fakultas Teknologi Industri, Institut Teknologi Sumatera.

Dosen pengampu **Imam Eko Wicaksono, S.Si., M.Si.**

## Ringkasan penelitian

**Analisis Pengaruh Durasi Bermain Game terhadap Waktu Belajar Mandiri serta Perbandingan Variansi Waktu Belajar Mahasiswa Berdasarkan Durasi Bermain Game**

Penelitian ini menggunakan data survei dari 108 mahasiswa aktif di berbagai perguruan tinggi. Setiap responden melaporkan durasi bermain game dan waktu belajar mandiri selama tujuh hari terakhir. Analisis mencakup statistika deskriptif, penaksiran rata-rata dan variansi, uji rata-rata, uji perbandingan variansi antarkelompok berdasarkan durasi bermain, serta regresi linier sederhana.

Pada sampel, durasi bermain dan waktu belajar mandiri menunjukkan hubungan linier positif yang lemah (*r* = 0,2634). Hasil uji perbandingan variansi belum memberikan bukti yang cukup untuk menyimpulkan perbedaan variansi waktu belajar antarkelompok.

## Dokumen

| Dokumen | Isi | Berkas |
| --- | --- | --- |
| Laporan | Metodologi, hasil, pembahasan, daftar pustaka, dan lampiran. | [PDF laporan](main.pdf) |
| Presentasi | Ringkasan penelitian dalam 17 slide yang disusun secara manual. | [PDF presentasi](presentasi/Durasi%20Bermain%20Game%20dan%20Waktu%20Belajar%20Mandiri.pdf) |
| Perhitungan manual | Lembar kerja dengan rumus yang dapat diperiksa. | [Lembar kerja Excel](lampiran/perhitungan-manual.xlsx) |
| Spesifikasi tugas | Ketentuan analisis, penyusunan laporan, dan pengumpulan. | [PDF spesifikasi](docs/spek-tugas.pdf) |

## Paket pengumpulan

Arsip `Tugas-Besar-Probstat-RC - 3.zip` tersedia di folder lokal `dist/`. Paket berukuran **9,43 MB** dan memenuhi batas unggahan **10 MB**. Arsip berisi dua PDF dengan nama sesuai spesifikasi.

- `Laporan-Tubes-Probstat-RC - 3.pdf` memuat laporan lengkap.
- `Slide-Probstat-RC - 3.pdf` memuat versi presentasi yang telah dikompresi untuk pengumpulan.

## Anggota kelompok

| Nama | NIM |
| --- | --- |
| Falih Aufa Salim | 125140012 |
| Zhico Apta Pradita | 125140030 |
| Pangestu Anton Widodo | 125140069 |
| Seysar Rizky Sujadi | 125140148 |
| Vito Ariyanta Lukmana | 125140211 |

## Struktur repositori

| Lokasi | Isi |
| --- | --- |
| `main.tex`, `isi.tex` | Dokumen utama, bab laporan, daftar pustaka, dan lampiran. |
| `identitas.tex`, `cover.tex`, `kata_pengantar.tex` | Identitas kelompok, sampul, dan kata pengantar. |
| `config.sty`, `referensi.bib` | Tata letak laporan dan sumber pustaka. |
| [`analisis/`](analisis/) | Kode Python, data survei berkode, serta hasil analisis deskriptif dan inferensial. |
| `gambar/` | Grafik analisis, logo, dan dokumentasi survei. |
| `lampiran/` | Lembar kerja dan PDF perhitungan manual yang disertakan dalam Lampiran 5. |

## Kompilasi laporan

Gunakan TeX Live atau MiKTeX dengan XeLaTeX, Biber, dan font Times New Roman. Jalankan perintah berikut dari direktori utama repositori.

```sh
xelatex -interaction=nonstopmode -halt-on-error main.tex
biber main
xelatex -interaction=nonstopmode -halt-on-error main.tex
xelatex -interaction=nonstopmode -halt-on-error main.tex
```

Kompilasi menghasilkan `main.pdf` dari sumber LaTeX, tabel dan grafik analisis yang tersedia, serta PDF perhitungan manual.
