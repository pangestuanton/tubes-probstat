# Catatan analisis dan verifikasi

## Data dan reproduksi

Analisis memakai [dataset berkode](../data/data_bersih_anonim.csv) yang berisi 108 baris dengan kolom ID Responden, X, dan Y. Satuan kedua durasi adalah jam/7 hari. Pengulangan validasi dan perhitungan deskriptif mencocokkan seluruh pasangan dengan kedua ekspor survei. Seluruh responden tercatat aktif dan setuju berpartisipasi. Normalisasi dua sel sumber menyelaraskan format untuk satu nilai 10,5, dengan nol perubahan numerik, imputasi, atau penghapusan. Nol, nilai ekstrem yang layak secara waktu, dan pasangan durasi yang kebetulan sama tetap dipakai. Bukti serta rincian perhitungan ada di [validasi awal](../dokumentasi/validasi_dan_perhitungan.md).

Jalankan dari folder utama repositori. Pada Linux, gunakan `python`/`.venv/bin/python` yang menunjuk Python 3.12 atau versi yang cocok dengan pin paket. Urutan berikut membangun keluaran analisis, tabel laporan, dan grafik:

```sh
python -m pip install -r analisis/2026-12-01/requirements.txt
python analisis/2026-12-01/src/analisis_deskriptif.py
python analisis/2026-12-01/tests/qa_deskriptif.py
python analisis/2026-12-01/lanjutan/analisis_inferensial.py
python analisis/2026-12-01/lanjutan/tabel_laporan.py
python analisis/2026-12-01/lanjutan/visualisasi.py
latexmk -xelatex -interaction=nonstopmode -halt-on-error -file-line-error main.tex
```

Lingkungan build yang diuji pada audit ini: Python 3.12.16, NumPy 2.5.0, pandas 3.0.3, SciPy 1.18.0, statsmodels 0.15.0, Matplotlib 3.11.2, PyMuPDF 1.28.2, XeTeX/TeX Live 2025, Biber 2.21, dan latexmk 4.87. Ekspor sumber beridentitas pada `docs/` harus tersedia secara lokal untuk tahap validasi deskriptif, tetapi tidak dilacak Git.

Tahap validasi ulang memerlukan dua ekspor sumber lokal. Dua perintah terakhir memakai dataset berkode dan keluaran deskriptif. Setelah menjalankan analisis pada data yang berubah, periksa ulang keputusan metodologis, contoh prediksi, dan angka dalam narasi. Tabel yang dihasilkan ulang memakai angka hasil eksekusi terbaru.

| Keluaran | Isi |
| --- | --- |
| [analisis_inferensial.py](analisis_inferensial.py) | Perhitungan, pemeriksaan silang, dan ekspor sumber gambar. |
| [tabel_laporan.py](tabel_laporan.py) | Baris tabel laporan dari data dan keluaran analisis yang sudah diperiksa. |
| [inferensi.json](hasil/inferensi.json) | Hasil lengkap berpresisi penuh, versi pustaka, sidik dataset, dan pengaturan bootstrap. |
| [interval.csv](hasil/interval.csv), [uji_rata_rata.csv](hasil/uji_rata_rata.csv), [titik_f.csv](hasil/titik_f.csv) | Selang, daerah penolakan, dan parameter distribusi. |
| [kelompok.csv](hasil/kelompok.csv), [anggota_kelompok.csv](hasil/anggota_kelompok.csv) | Statistik kelompok dan alokasi tiap ID berkode. |
| [histogram.csv](hasil/histogram.csv), [koordinat_regresi.csv](hasil/koordinat_regresi.csv), [qq_residual.csv](hasil/qq_residual.csv) | Frekuensi kelas, pasangan pengamatan, hasil taksiran, residual, leverage, Cook, dan kuantil Q–Q. |
| [panduan-gambar.md](../../../panduan-gambar.md) | Nama, lokasi, data, sumbu, titik kritis, dan pemeriksaan visual setiap gambar. |
| [perhitungan-manual.xlsx](../../../lampiran/perhitungan-manual.xlsx) | Dokumentasi substitusi dan formula perhitungan statistik berbasis spreadsheet. |

Pertahankan ekspor beridentitas dalam arsip lokal tim yang terbatas. Berkas berakhiran `Responden.csv` dikecualikan dari pelacakan Git. Kode dan urutan dari ekspor awal memungkinkan penautan kembali bagi pihak yang memiliki ekspor sumber. Bagikan data berkode dan ringkasan saja untuk analisis. Identitas penyusun tercantum pada sampul sesuai spesifikasi.

## Pilihan metode dan hasil

| Analisis | Keputusan dan pemeriksaan |
| --- | --- |
| Rata-rata dan variansi | Selang 90% dan 95% memakai pendekatan normal dengan galat baku sampel dan pembanding Student-t dengan 107 derajat kebebasan. Variansi memakai selang chi-kuadrat dengan 107 derajat kebebasan dan pembanding bootstrap persentil dari 20.000 ulangan, dengan seed 20261201. Kemencengan dan hasil Shapiro–Wilk, terutama untuk X, membatasi interpretasi cakupan metode klasik. Bootstrap mewarisi keterbatasan sampel sukarela dan independensi. |
| Uji rata-rata | Tolok ukur hipotetis μ₀=14 jam/7 hari, setara dengan 2 jam sehari selama tujuh hari. Nilai tersebut bukan standar akademik resmi dan dipakai sebagai skenario pembanding untuk tiga arah pengujian. Uji Student-t satu sampel memberi nilai-p 0,8909 untuk kiri, 0,1091 untuk kanan, dan 0,2181 untuk dua arah. Semua keputusan gagal menolak H₀ pada taraf 10%, 5%, dan 1%. |
| Uji variansi | Median X sebesar 3 jam/7 hari membagi data menjadi 59 dan 49 responden. Enam jawaban tepat pada median masuk kelompok 1. Uji F memakai rasio variansi Y kelompok 1 terhadap kelompok 2, yaitu 0,6944, dengan df (58, 48) dan nilai-p 0,1841. Kedua taraf gagal menolak H₀. Brown–Forsythe menghasilkan nilai-p 0,6627. Shapiro–Wilk memberi bukti penyimpangan dari normalitas di kedua kelompok. |
| Regresi | Kemiringan 0,3016, korelasi 0,2634, dan R² 0,0694. Uji t klasik memberi nilai-p 0,0059 dan HC3 memberi 0,1128. Prediksi interpolasi pada X = 14 adalah 17,5091 dan ekstrapolasi pada X = 90 adalah 40,4273 jam/7 hari. |
| Diagnostik | Shapiro–Wilk residual memberi nilai-p 2,27 × 10⁻⁶. Breusch–Pagan versi Koenker memberi 0,0131 dan RESET dengan HC3 memberi 0,4766. Tujuh pengamatan melewati ambang Cook 4/108. Kemiringan sesudah mengecualikan sementara R032 adalah 0,4405 dengan nilai-p HC3 0,0333. Setelah mengecualikan seluruh pengamatan bertanda Cook, kemiringannya 0,1063 dengan nilai-p 0,3665. Model utama tetap memakai seluruh 108 pasangan. |

Keputusan metodologis final project: populasi sasaran adalah mahasiswa aktif perguruan tinggi di Indonesia; sampel adalah 108 mahasiswa aktif dari berbagai perguruan tinggi; pengumpulan data menggunakan kuesioner daring Google Forms; teknik sampling adalah non-probability sampling dengan pendekatan convenience sampling. Nilai pembanding final adalah μ₀=14 jam/7 hari sebagai tolok ukur hipotetis, bukan standar akademik resmi atau ketentuan beban SKS. Keputusan ini telah difinalkan untuk laporan dan seluruh hasil analisis.

Pengukuran berlangsung selama satu pekan per responden dengan pelaporan durasi mandiri. Kesalahan ingatan, pembulatan, atau lingkungan akademik yang sama dapat memengaruhi jawaban. Non-probability sampling membatasi generalisasi ke seluruh mahasiswa aktif perguruan tinggi di Indonesia. Desain observasional dan regresi tanpa manipulasi variabel membatasi inferensi kausal; hasil regresi hanya ditafsirkan sebagai asosiasi.

## Bukti verifikasi

- [x] Rekonsiliasi kedua ekspor, kelengkapan, kode unik, persetujuan, status mahasiswa aktif, batas durasi, dan angka deskriptif. Kesembilan pemeriksaan [QA deskriptif](../hasil/qa.json) lulus. Sidik SHA-256 CSV sumber dan spesifikasi sesuai [manifest](../hasil/manifest.json).
- [x] Pemeriksaan silang inferensi. Selang rata-rata dibandingkan dengan fungsi interval SciPy, kuantil chi-kuadrat dengan fungsi gamma tak lengkap, dan peluang ekor F dengan fungsi beta tak lengkap serta pertukaran derajat kebebasan. Uji rata-rata diperiksa dengan uji satu sampel SciPy. Brown–Forsythe setara dengan ANOVA simpangan mutlak dari median kelompok.
- [x] Verifikasi regresi dan keputusan. Rumus jumlah terpusat dan kandidat uji dibandingkan dengan SciPy serta Statsmodels. Jarak Cook dan kovariansi HC3 diperiksa lewat rumus. Keputusan uji klasik berdasarkan nilai kritis cocok dengan keputusan berdasarkan nilai-p. Frekuensi histogram dijumlahkan untuk tiap variabel dan diperiksa dengan pengelompokan kedua.
- [x] Kerangka dan substansi sesuai [spesifikasi](../../../docs/spek-tugas.pdf). Bab I–IV, subbab 3.1–3.6, parameter 90% dan 95%, sembilan uji rata-rata, titik f(0,01) dan f(0,05), contoh interpolasi dan ekstrapolasi, uji kemiringan 95%, diagnostik, dan interpretasi terintegrasi tercantum.
- [x] Daftar pustaka APA dan rujukan silang muncul pada hasil kompilasi. Sumber metodologi yang dipakai ialah [Montgomery dan Runger (2018)](https://www.wiley.com/en-us/applied-statistics-and-probability-for-engineers-7th-edition-p-9781119400363) dan [Brown dan Forsythe (1974)](https://doi.org/10.1080/01621459.1974.10482955). Konteks penelitian merujuk pada studi penggunaan waktu mahasiswa oleh [Park dan Swanson (2021)](https://doi.org/10.1177/2332858421995215).
- [x] Sampul dan lampiran. Judul 16 pt Times New Roman tebal menempati empat baris dengan bidang judul 15,3 cm. Pasangan data yang diekstrak dari PDF identik dengan semua 108 baris dataset berkode. Pencarian nama lengkap, NIM, dan email responden pada keluaran analisis serta bagian laporan di luar sampul tidak menemukan padanan.
- [x] PDF 64 halaman dikompilasi dengan XeLaTeX dan Biber melalui `latexmk`, termasuk 15 halaman PDF perhitungan manual pada Lampiran 5. Latar Belakang menempati halaman 1. Tabel selebar bidang teks, bergaris di setiap sel, dan memiliki judul rata tengah di bawahnya. Tabel responden mengulang kepala kolom pada beberapa halaman dan tautan dari Daftar Tabel menuju halaman awal tabel. Tujuh grafik PDF vektor terintegrasi dan tidak ada placeholder grafik tersisa. Log akhir bersih dari galat, kotak yang melampaui margin, dan rujukan atau sitasi yang belum terselesaikan. Lampiran 5 terintegrasi dengan sempurna.
- [x] Kode Python Lampiran 4 pada halaman 24–31 dijalankan ulang dengan dataset berkode. Statistik deskriptif, selang kepercayaan, uji rata-rata, uji variansi, regresi, diagnostik, dan frekuensi kelas cocok dengan keluaran analisis terverifikasi. Baris kode yang panjang diperiksa pada PDF dan berada di dalam margin.
- [x] Lampiran 3 pada halaman 23 menampilkan Gambar A.1–A.3 berupa cuplikan formulir, jumlah 108 jawaban, dan rekap durasi beserta kriteria responden. Luas cuplikan diperiksa pada PDF dan gambar yang tertanam di dalamnya. Tautan responden berhasil dibuka. Tangkapan layar asli dan tautan rekap disimpan di arsip internal yang dikecualikan dari Git.

## Status finalisasi metodologis

- [x] Tujuh grafik PDF vektor dipasang, diperiksa secara visual, dan laporan dikompilasi ulang setelah pemasangan.
- [x] Nilai pembanding final μ₀=14 jam/7 hari ditetapkan sebagai tolok ukur hipotetis, bukan standar akademik resmi atau ketentuan beban SKS.
- [x] Uraian perhitungan manual didokumentasikan menggunakan spreadsheet `lampiran/perhitungan-manual.xlsx`; dokumentasi tulisan tangan tidak diwajibkan dan tidak menjadi prasyarat laporan.
- [x] Pemilihan μ₀, populasi, sampel, teknik sampling, dan bentuk dokumentasi perhitungan telah difinalkan.

Pekerjaan slide dan ZIP pengumpulan telah diselesaikan pada Phase 7. Keluaran final berada di `dist/` dan hanya memuat dua PDF yang diwajibkan spesifikasi. Workbook manual telah diedit dan terintegrasi pada Lampiran 5.
