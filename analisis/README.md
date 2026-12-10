# Analisis deskriptif target 1 Desember 2026

Paket ini memvalidasi kedua CSV survei dan menghitung statistika deskriptif durasi bermain game (X) dan belajar mandiri (Y), dengan satuan **jam/7 hari**. Seluruh 108 mahasiswa aktif dari berbagai perguruan tinggi dipertahankan. Sumber asli di `docs/` tidak diubah. Target tanggal mengikuti instruksi pengguna; waktu eksekusi aktual dicatat terpisah dalam manifest.

## Menjalankan program

Gunakan Python 3.12+ atau lingkungan yang kompatibel. Dari direktori utama repositori, jalankan dalam urutan ini:

### 1. Install dependencies
```bash
python -m pip install -r analisis/requirements.txt
```
Perintah ini hanya diperlukan jika dependensi belum tersedia.

### 2. Jalankan analisis deskriptif
```bash
python analisis/src/analisis_deskriptif.py
```
Output: Dataset anonim, statistika deskriptif, validasi data, dokumentasi.

### 3. Jalankan quality assurance
```bash
python analisis/tests/qa_deskriptif.py
```
QA menggunakan `unittest` bawaan Python. Jalankan setelah setiap eksekusi analisis.

### 4. Jalankan analisis inferensial & regresi
```bash
python analisis/lanjutan/analisis_inferensial.py
```
Output: Penaksiran parameter, uji hipotesis, uji variansi, regresi, diagnostik.

### 5. Generate tabel LaTeX untuk laporan
```bash
python analisis/lanjutan/tabel_laporan.py
```
Output: Perintah LaTeX untuk integrasi ke laporan (`tabel_laporan.tex`, `baris_sampel.tex`).

### 6. Generate grafik PDF dan PNG
```bash
python analisis/lanjutan/visualisasi.py
```
Output: 7 grafik vektor PDF (`gambar/figure/`) dan PNG (`gambar/png/`).

### 7. Generate workbook manual dengan formula
```bash
python analisis/lanjutan/generate_perhitungan_manual.py
```
Output: Spreadsheet XLSX dengan perhitungan aktif (`lampiran/perhitungan-manual.xlsx`).

**Catatan:** 
- Program dapat dipanggil dari direktori mana pun karena jalur sumber dihitung relatif terhadap lokasi program.
- Tidak ada data contoh atau respons buatan yang ditambahkan.
- Semua program menulis ulang keluaran pada jalur yang sama.

## Struktur dan keluaran

| Jalur | Isi |
| --- | --- |
| `src/analisis_deskriptif.py` | Validasi, normalisasi format, statistika, dan pembuatan dokumentasi |
| `tests/qa_deskriptif.py` | Sembilan pemeriksaan QA terhadap data aktual |
| `data/data_bersih_anonim.csv` | Dataset analisis dengan kolom ID Responden, X, Y |
| `hasil/validasi_data.json` | Hasil kelengkapan, duplikasi agregat, kewajaran, dan cakupan sampel |
| `hasil/rekonsiliasi.csv` | Perbandingan numerik kedua sumber per ID anonim |
| `hasil/log_cleaning.csv` | Jejak normalisasi format tanpa perubahan nilai |
| `hasil/statistika_deskriptif.csv` | Tabel numerik seluruh ukuran dan komponen perhitungan |
| `hasil/statistika_deskriptif.json` | Hasil berpresisi penuh dan momen terpusat |
| `hasil/statistika_deskriptif.md` | Tabel ringkas yang dapat dibaca langsung |
| `hasil/frekuensi_nilai.csv` | Frekuensi nilai aktual untuk memeriksa modus |
| `hasil/penandaan_iqr.csv` | Penanda ekstrem deskriptif yang tetap dipertahankan |
| `hasil/manifest.json` | SHA-256 sumber dan keluaran, waktu eksekusi, dan versi dependensi |
| `hasil/qa.json` | Status dan daftar pemeriksaan QA dari eksekusi aktual |
| `dokumentasi/validasi_dan_perhitungan.md` | Definisi, validasi, rumus, substitusi, interpretasi, dan checklist target |

## Konvensi dan perlindungan data

Variansi dan standar deviasi menggunakan pembagi n − 1. Kuartil memakai interpolasi linear tipe 7. Skewness Fisher–Pearson dan excess kurtosis Fisher memakai koreksi bias; excess kurtosis acuan normal bernilai nol. Dokumentasi memakai koma desimal dan paling banyak enam desimal, sedangkan CSV memakai titik desimal. Nilai `10,5` pada Clean.csv dinormalisasi menjadi `10.5`, bukan dihapus atau dibulatkan.

Dataset hanya memuat ID dan durasi. Identitas tidak disalin ke keluaran, log, atau tabel pemetaan. ID diwarisi dari Clean.csv sehingga sumber asli masih memungkinkan penautan kembali; jangan menyebutnya anonimitas yang tidak dapat dibalik. Pemeriksaan kewajaran dan kecocokan CSV tidak membuktikan keaslian survei atau keterwakilan seluruh mahasiswa.

Definisi jam/7 hari, populasi mahasiswa aktif perguruan tinggi di Indonesia, sampel 108 mahasiswa dari berbagai perguruan tinggi, serta non-probability sampling dengan pendekatan convenience sampling mengikuti keputusan metodologis final project. Pengumpulan data dilakukan melalui kuesioner daring Google Forms. Generalisasi dibatasi karena peluang pemilihan tidak diketahui. Nilai pembanding μ₀=14 jam per minggu diperlakukan sebagai tolok ukur hipotetis, bukan standar akademik resmi.

Pipeline analisis telah dilanjutkan hingga statistika inferensial, regresi, diagnostik, visualisasi, dan laporan PDF. Nilai pembanding final μ₀=14 jam per minggu digunakan sebagai tolok ukur hipotetis, bukan standar akademik resmi atau ketentuan beban SKS. Uraian perhitungan manual didokumentasikan dalam spreadsheet `lampiran/perhitungan-manual.xlsx`; dokumentasi tulisan tangan tidak diwajibkan. Seluruh keputusan metodologis project telah difinalkan.
