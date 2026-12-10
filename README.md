# Tugas Besar Probabilitas dan Statistika

Repositori ini berisi sumber LaTeX dan PDF laporan tugas besar mata kuliah Probabilitas dan Statistika, Kelas RC, Kelompok 3, Semester Ganjil 2026/2027, Program Studi Teknik Informatika, Fakultas Teknologi Industri, Institut Teknologi Sumatera.

Dosen pengampu: Imam Eko Wicaksono, S.Si., M.Si.

## Judul penelitian

**Analisis Pengaruh Durasi Bermain Game terhadap Waktu Belajar Mandiri serta Perbandingan Variansi Waktu Belajar Mahasiswa Berdasarkan Durasi Bermain Game**

Penelitian ini mengkaji hubungan durasi bermain game dengan waktu belajar mandiri mahasiswa, sekaligus membandingkan variasi waktu belajar antara dua kelompok berdasarkan durasi bermain game.

| Variabel | Definisi operasional | Satuan |
| --- | --- | --- |
| X: durasi bermain game | Total durasi bermain game selama tujuh hari terakhir menurut jawaban responden. | jam/7 hari |
| Y: waktu belajar mandiri | Total durasi belajar mandiri selama tujuh hari terakhir menurut jawaban responden. | jam/7 hari |

Istilah *pengaruh* dalam judul dianalisis sebagai hubungan statistik melalui regresi linier sederhana. Data survei observasional tidak cukup untuk menyimpulkan hubungan sebab akibat.

## Anggota kelompok

| No. | Nama | NIM |
| --- | --- | --- |
| 1 | Falih Aufa Salim | 125140012 |
| 2 | Zhico Apta Pradita | 125140030 |
| 3 | Pangestu Anton Widodo | 125140069 |
| 4 | Seysar Rizky Sujadi | 125140148 |
| 5 | Vito Ariyanta Lukmana | 125140211 |

## Status pengerjaan

Phase 1 sampai Phase 7 selesai. Laporan [PDF](main.pdf) memuat analisis 108 pasangan durasi dari mahasiswa aktif berbagai perguruan tinggi dan tabel pasangan berkode. Workbook telah selesai diedit manual dan terintegrasi sebagai Lampiran 5. Kode, hasil terperinci, pemeriksaan, dan perintah reproduksi tercantum dalam [catatan verifikasi](analisis/2026-12-01/lanjutan/catatan-verifikasi.md).

Tujuh grafik analisis telah dibuat dalam format PDF vektor dan diintegrasikan ke laporan. Salinan raster seluruh grafik tersedia di folder khusus `gambar/png/`. Workbook manual dengan 10 lembar telah diedit, dievaluasi LibreOffice, dan terintegrasi pada Lampiran 5. Paket pengumpulan final siap kirim berada di `dist/`.

## Alur pengerjaan tugas

Tahapan berikut mengikuti [spesifikasi tugas besar](docs/spek-tugas.pdf) dan kerangka dalam `isi.tex`.

1. Menetapkan populasi, sampel, dan instrumen survei. Populasi sasaran adalah mahasiswa aktif perguruan tinggi di Indonesia; sampel terdiri atas 108 mahasiswa aktif dari berbagai perguruan tinggi. Pengumpulan dilakukan melalui Google Forms dengan non-probability sampling menggunakan pendekatan convenience sampling.
2. Mengumpulkan sedikitnya 50 pasangan data numerik X dan Y dari responden nyata. Mencatat sumber, prosedur pengumpulan, dan bukti survei, lalu menyusun tabel data mentah dengan satu baris per responden.
3. Memeriksa kelengkapan dan konsistensi satuan data. Menghitung minimum, maksimum, rentang, rata-rata, variansi sampel, dan standar deviasi, kemudian membuat histogram X dan Y.
4. Menaksir rata-rata dan variansi populasi pada tingkat kepercayaan 90% dan 95%. Menyertakan langkah perhitungan, galat estimasi, serta visualisasi distribusi normal dan chi-square yang diminta dalam spesifikasi.
5. Menguji hipotesis rata-rata satu arah dan dua arah pada tingkat kepercayaan 90%, 95%, dan 99% dengan tolok ukur hipotetis μ₀=14 jam per minggu. Nilai tersebut bukan standar akademik resmi. Menentukan hipotesis nol dan alternatif, statistik uji, daerah kritis, keputusan, dan interpretasi.
6. Membagi responden menjadi dua kelompok yang tidak beririsan berdasarkan X, dengan batas yang logis dan dijelaskan. Contoh dalam kerangka memakai X kurang dari atau sama dengan median dan X lebih dari median. Membandingkan variansi Y pada kedua kelompok menggunakan distribusi F dengan titik kritis f(0,05) dan f(0,01).
7. Membentuk model regresi linier sederhana `Y_hat = a + bX`, menghitung korelasi Pearson dan koefisien determinasi, lalu menguji signifikansi koefisien regresi melalui uji-t pada tingkat kepercayaan 95%. Menyertakan scatter plot, garis regresi, serta contoh prediksi interpolasi dan ekstrapolasi.
8. Menghubungkan hasil deskriptif, penaksiran, uji hipotesis, uji variansi, dan regresi dalam satu pembahasan. Menulis kesimpulan yang menjawab rumusan masalah, memeriksa perhitungan dengan dokumentasi spreadsheet, dan mengganti seluruh placeholder sebelum menyusun keluaran akhir.

## Susunan laporan

| Bagian | Isi |
| --- | --- |
| Bagian awal | Sampul, kata pengantar, daftar isi, daftar tabel, dan daftar gambar. |
| Bab I: Pendahuluan | Latar belakang, rumusan masalah, dan tujuan penelitian. |
| Bab II: Metodologi | Definisi variabel, populasi dan sampel, prosedur pengumpulan data, serta metode analisis. |
| Bab III: Hasil dan Pembahasan | Statistik deskriptif dan penaksiran parameter, uji hipotesis, pembagian kelompok, uji F, regresi linier sederhana, dan analisis hasil terintegrasi. |
| Bab IV: Kesimpulan | Jawaban atas rumusan masalah berdasarkan hasil penelitian. |
| Daftar pustaka | Referensi yang digunakan dalam laporan. |
| Lampiran | Pasangan durasi berkode, uraian perhitungan berbasis spreadsheet, dokumentasi survei, dan kode Python untuk analisis statistik. |

## Struktur berkas

| Berkas atau folder | Fungsi |
| --- | --- |
| [main.tex](main.tex) | Dokumen utama yang menyatukan seluruh bagian laporan. |
| [identitas.tex](identitas.tex) | Judul, identitas mata kuliah, Kelas RC, Kelompok 3, anggota kelompok, dosen, dan nama variabel. |
| [cover.tex](cover.tex) | Tata letak sampul laporan. |
| [kata_pengantar.tex](kata_pengantar.tex) | Teks kata pengantar. |
| [isi.tex](isi.tex) | Isi Bab I sampai Bab IV, daftar pustaka, dan lampiran. |
| [config.sty](config.sty) | Pengaturan font, margin, spasi, judul, daftar isi, sitasi, dan format halaman. |
| [referensi.bib](referensi.bib) | Basis data referensi untuk daftar pustaka. |
| [gambar/](gambar/) | Aset logo, dokumentasi survei, tujuh grafik PDF laporan, dan salinan PNG pada folder khusus `gambar/png/`. |
| [docs/spek-tugas.pdf](docs/spek-tugas.pdf) | Ketentuan dan spesifikasi tugas besar. |
| [main.pdf](main.pdf) | PDF hasil kompilasi laporan yang tersimpan di repositori. |
| [lampiran/perhitungan-manual.xlsx](lampiran/perhitungan-manual.xlsx) | Dokumentasi uraian perhitungan berbasis spreadsheet dengan formula yang dapat diperiksa. |
| [lampiran/perhitungan-manual.xlsx](lampiran/perhitungan-manual.xlsx) | Workbook manual dengan 10 lembar, 0 formula error, terintegrasi pada Lampiran 5 laporan. |
| [analisis/2026-12-01/lanjutan/generate_perhitungan_manual.py](analisis/2026-12-01/lanjutan/generate_perhitungan_manual.py) | Generator workbook dari dataset anonim dan keluaran inferensial tervalidasi. |
| [dist/](dist/) | Paket pengumpulan final: dua PDF sesuai spesifikasi dan ZIP siap kirim. |
| `.gitignore` | Mengecualikan folder `tmp/` dan berkas bantu kompilasi dari Git. |
| `.gitattributes` | Menandai PDF dan PNG sebagai berkas biner. |

Untuk memperbarui pembahasan, sunting `isi.tex`. Identitas laporan ada di `identitas.tex`. Letakkan grafik di `gambar/figure/` sesuai panduan gambar dan tambahkan sumber pustaka ke `referensi.bib` jika diperlukan.

## Kompilasi laporan

Gunakan distribusi LaTeX seperti MiKTeX atau TeX Live yang menyediakan XeLaTeX dan Biber. Font Times New Roman harus tersedia karena digunakan oleh `config.sty` melalui paket `fontspec`.

Jalankan pipeline analisis, generator workbook, evaluasi formula melalui LibreOffice, ekspor PDF, dan kompilasi laporan serta slide dari folder repositori:

```sh
.venv/bin/python analisis/2026-12-01/src/analisis_deskriptif.py
.venv/bin/python analisis/2026-12-01/tests/qa_deskriptif.py
.venv/bin/python analisis/2026-12-01/lanjutan/analisis_inferensial.py
.venv/bin/python analisis/2026-12-01/lanjutan/tabel_laporan.py
.venv/bin/python analisis/2026-12-01/lanjutan/visualisasi.py
.venv/bin/python analisis/2026-12-01/lanjutan/generate_perhitungan_manual.py
mkdir -p /tmp/opencode/lo-recalc
libreoffice --headless --convert-to xlsx --outdir /tmp/opencode/lo-recalc lampiran/perhitungan-manual.xlsx
cp /tmp/opencode/lo-recalc/perhitungan-manual.xlsx lampiran/perhitungan-manual.xlsx
libreoffice --headless --convert-to pdf --outdir lampiran lampiran/perhitungan-manual.xlsx
latexmk -xelatex -interaction=nonstopmode -halt-on-error -file-line-error main.tex
(cd presentasi && latexmk -xelatex -interaction=nonstopmode -halt-on-error slide.tex)
```

Hasilnya adalah `main.pdf` dengan Lampiran 5 terintegrasi. Pemanggilan ulang XeLaTeX memperbarui sitasi, daftar isi, dan referensi silang setelah Biber memproses daftar pustaka.

## Keluaran pengumpulan

Menurut spesifikasi, tugas dikumpulkan paling lambat **11 Desember 2026 pukul 23.59 WIB** dalam arsip `Tugas-Besar-Probstat-RC - 3.zip`, berisi:

- `Laporan-Tubes-Probstat-RC - 3.pdf`: laporan lengkap setelah data dan analisis selesai.
- `Slide-Probstat-RC - 3.pdf`: slide untuk presentasi sekitar 10 menit.

Deck Beamer tersedia sebagai source `presentasi/slide.tex`, data makro yang dibuat dari keluaran inferensial `presentasi/slide_data.tex`, dan PDF hasil kompilasi. Paket final pengumpulan berada di `dist/` dan siap kirim.
