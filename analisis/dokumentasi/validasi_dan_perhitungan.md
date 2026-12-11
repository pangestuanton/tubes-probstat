# Validasi data dan statistika deskriptif target 1 Desember 2026

Judul: Analisis Pengaruh Durasi Bermain Game terhadap Waktu Belajar Mandiri serta Perbandingan Variansi Waktu Belajar Mahasiswa Berdasarkan Durasi Bermain Game.

## Cakupan dan acuan spesifikasi

Analisis mencakup validasi sumber, pembersihan format, penghilangan identitas dari keluaran, dan statistika deskriptif terhadap 108 responden. Target 1 Desember 2026 berasal dari instruksi pengerjaan; spesifikasi yang tersedia menetapkan tenggat akhir 11 Desember 2026 pukul 23.59 WIB, tanpa rincian jadwal harian.

Acuan: [spesifikasi tugas](../../../docs/spek-tugas.pdf), halaman 1 untuk minimal 50 sampel nyata, dua variabel numerik, dan penjelasan pengumpulan data; halaman 2 untuk minimum, maksimum, mean, variansi, dan standar deviasi. Median, modus, kuartil, IQR, skewness, dan kurtosis ditambahkan sesuai kebutuhan analisis. Tahapan inferensial, regresi, diagnostik, dan visualisasi dilanjutkan dalam paket analisis lanjutan dengan keputusan metodologis final yang sama.

## Definisi variabel dan cakupan sampel

X adalah total durasi bermain game selama tujuh hari terakhir. Y adalah total durasi belajar mandiri selama tujuh hari terakhir. Satuan keduanya jam/7 hari. Nilai tidak dibagi tujuh. Kedua aktivitas dipilih untuk mendeskripsikan penggunaan waktu mahasiswa; persaingan alokasi waktu hanya merupakan alasan konseptual, belum merupakan hasil analisis hubungan.

Sumbernya dua ekspor CSV survei dalam `docs/`: berkas berakhiran `Responden.csv` memuat jawaban asli dan identitas, sedangkan `Clean.csv` memuat ID berkode serta X dan Y. Cap waktu menunjukkan periode pengisian 2026-11-23 sampai 2026-11-27. Format ekspor konsisten dengan kuesioner daring. Detail penyebaran tidak tercatat dalam CSV; klasifikasi teknik sampling mengikuti keputusan metodologis final project. Dengan demikian, rancangan sampling acak maupun keterwakilan populasi tidak diasumsikan.

Populasi sasaran ditetapkan sebagai mahasiswa aktif pada perguruan tinggi di Indonesia. Sampel operasional terdiri atas mahasiswa aktif dari berbagai perguruan tinggi yang mengisi survei dan menyetujui partisipasi. Teknik sampling ditetapkan sebagai non-probability sampling dengan pendekatan convenience sampling. Seluruh 108 respons dipertahankan. Hasil terutama merupakan deskripsi sampel ini dan generalisasi ke seluruh populasi dibatasi karena peluang pemilihan tidak diketahui.

## Rekonsiliasi dan kelengkapan

Kedua berkas masing-masing memiliki 108 baris data. Seluruh pasangan X dan Y cocok secara numerik menurut urutan baris, tanpa perbedaan. `Responden.csv` tidak memiliki ID anonim, sehingga hubungan dengan ID Clean.csv didasarkan pada urutan ekspor dan kecocokan pasangan nilai, bukan identitas independen untuk pasangan yang berulang.

Tidak ada nilai kosong pada seluruh kolom kedua sumber. Semua X dan Y numerik setelah normalisasi format. Seluruh ID R001 sampai R108 unik; seluruh responden menyatakan setuju berpartisipasi dan berstatus mahasiswa aktif. Pemeriksaan email, NIM, nama, cap waktu, dan baris penuh tidak menemukan pengulangan berdasarkan kesamaan teks setelah pemangkasan spasi dan penyamaan huruf besar-kecil. Pemeriksaan ini tidak dapat menjamin satu orang tidak mengisi dengan identitas berbeda.

Terdapat 19 pasangan X–Y berulang, dengan 36 baris tambahan di luar kemunculan pertama. Kesamaan durasi tidak cukup untuk menyimpulkan duplikasi responden. Tidak ada baris yang dihapus.

## Pembersihan format dan perlindungan identitas

Normalisasi menggunakan Decimal agar `10.5 ` pada X di CSV responden dan `10,5` di Clean.csv sama-sama dibaca tepat sebagai `10.5` untuk R009. Jumlah sel sumber yang dinormalisasi: 2. Titik dipakai sebagai pemisah desimal CSV keluaran; koma hanya dipakai dalam tampilan angka dokumentasi. Tidak ada imputasi, pembulatan data mentah, penggantian nilai, pemotongan nilai ekstrem, perubahan satuan, atau penghapusan data valid.

Dataset keluaran hanya memuat `ID Responden | X | Y`, mempertahankan ID Clean.csv. Email, nama, NIM, institusi individual, program studi individual, dan cap waktu individual tidak diekspor. Tidak dibuat tabel pemetaan identitas atau hash identitas per orang. Karena ID dan urutan diwarisi dari sumber, pemegang sumber asli tetap dapat menautkan data; perlindungan ini merupakan deidentifikasi atau pseudonimisasi, bukan jaminan anonimitas yang tidak dapat dibalik. Berkas sumber tetap memuat data pribadi dan tidak menjadi bagian keluaran untuk dibagikan.

## Kewajaran dan penandaan nilai ekstrem

Seluruh durasi berada dalam 0 sampai 168 jam per tujuh hari. Maksimum X + Y adalah 105 jam, dan tidak ada jumlah yang melebihi 168 jam. Pemeriksaan jumlah merupakan pemeriksaan kewajaran tambahan; ada atau tidaknya aktivitas yang tumpang tindih tidak dapat dibuktikan dari dua kolom durasi.

Rentang X adalah 0 sampai 84 jam/7 hari dan rentang Y 0 sampai 70 jam/7 hari. Nol merupakan jawaban numerik yang valid, bukan data hilang. Nilai maksimum tetap dipertahankan karena masih mungkin secara waktu dan tidak ada bukti kesalahan pencatatan.

Aturan deskriptif Tukey menandai nilai di bawah Q1 − 1,5 IQR atau di atas Q3 + 1,5 IQR. X memiliki batas -16,3125 dan 27,1875; Y memiliki batas -21,5 dan 46,5. Sebanyak 9 nilai X dan 5 nilai Y ditandai. Daftar ID anonim tersedia pada `hasil/penandaan_iqr.csv`; tanda ini bukan bukti data tidak valid atau hasil uji asumsi. Semua nilai tetap dianalisis.

## Rumus dan konvensi perhitungan

Untuk satu variabel z dengan n observasi, z̄ = Σzᵢ/n, rentang = maksimum − minimum, s² = Σ(zᵢ − z̄)²/(n − 1), dan s = √s². Variansi menggunakan pembagi n − 1, bukan n. Modus adalah seluruh nilai dengan frekuensi tertinggi.

Kuartil menggunakan interpolasi linear tipe 7: urutkan z_(1) sampai z_(n), hitung h = 1 + (n − 1)p, j = floor(h), g = h − j, kemudian Q(p) = z_(j) + g[z_(j+1) − z_(j)]. Q1, Q2, dan Q3 memakai p = 0,25; 0,50; 0,75. Median adalah Q2; untuk n genap, sama dengan rata-rata dua nilai tengah. IQR = Q3 − Q1.

Definisikan mᵣ = Σ(zᵢ − z̄)ʳ/n. Skewness terkoreksi Fisher–Pearson adalah G1 = √[n(n − 1)]/(n − 2) × m3/m2^(3/2). Excess kurtosis terkoreksi adalah G2 = (n − 1)/[(n − 2)(n − 3)] × [(n + 1)(m4/m2² − 3) + 6]. Program menggunakan `scipy.stats.skew(bias=False)` dan `scipy.stats.kurtosis(fisher=True, bias=False)`. Excess kurtosis acuan distribusi normal adalah 0; kurtosis Pearson terkoreksi dapat diperoleh sebagai G2 + 3. Keduanya hanya dipakai sebagai ukuran bentuk sebaran sampel, bukan pengujian normalitas.

Angka berikut ditampilkan sampai enam desimal. Perhitungan dilakukan tanpa pembulatan antara; CSV dan JSON menyimpan presisi floating point.

## Substitusi variabel X

n = 108; Σzᵢ = 845,5; Σzᵢ² = 22223,25.

- Minimum = 0; maksimum = 84; rentang = 84 − 0 = 84 jam/7 hari.
- Mean = 845,5/108 = 7,828704 jam/7 hari.
- Modus = 0 jam/7 hari, dengan frekuensi 42 dari 108 responden.
- Σ(zᵢ − z̄)² = 22223,25 − (845,5²/108) = 15604,081019.
- s² = 15604,081019/(108 − 1) = 145,832533 (jam/7 hari)².
- s = √145,832533 = 12,076114 jam/7 hari.
- Q1: h = 1 + (108 − 1) × 0,25 = 27,75; z_(27) = 0, z_(28) = 0; Q = 0 + 0,75 × (0 − 0) = 0 jam/7 hari.
- Q2 atau median: h = 1 + (108 − 1) × 0,5 = 54,5; z_(54) = 3, z_(55) = 3; Q = 3 + 0,5 × (3 − 3) = 3 jam/7 hari.
- Q3: h = 1 + (108 − 1) × 0,75 = 81,25; z_(81) = 10,5, z_(82) = 12; Q = 10,5 + 0,25 × (12 − 10,5) = 10,875 jam/7 hari.
- IQR = Q3 − Q1 = 10,875 − 0 = 10,875 jam/7 hari.
- m2 = 144,482232; m3 = 5168,258627; m4 = 342972,703137.
- G1 = √(108 × 107)/(108 − 2) × (5168,258627/144,482232^(3/2)) = 3,018009.
- G2 = (108 − 1)/[(108 − 2)(108 − 3)] × [(108 + 1) × (342972,703137/144,482232² − 3) + 6] = 14,130553.

## Substitusi variabel Y

n = 108; Σzᵢ = 1690; Σzᵢ² = 46902.

- Minimum = 0; maksimum = 70; rentang = 70 − 0 = 70 jam/7 hari.
- Mean = 1690/108 = 15,648148 jam/7 hari.
- Modus = 14 jam/7 hari, dengan frekuensi 17 dari 108 responden.
- Σ(zᵢ − z̄)² = 46902 − (1690²/108) = 20456,62963.
- s² = 20456,62963/(108 − 1) = 191,183454 (jam/7 hari)².
- s = √191,183454 = 13,826911 jam/7 hari.
- Q1: h = 1 + (108 − 1) × 0,25 = 27,75; z_(27) = 4, z_(28) = 4; Q = 4 + 0,75 × (4 − 4) = 4 jam/7 hari.
- Q2 atau median: h = 1 + (108 − 1) × 0,5 = 54,5; z_(54) = 14, z_(55) = 14; Q = 14 + 0,5 × (14 − 14) = 14 jam/7 hari.
- Q3: h = 1 + (108 − 1) × 0,75 = 81,25; z_(81) = 21, z_(82) = 21; Q = 21 + 0,25 × (21 − 21) = 21 jam/7 hari.
- IQR = Q3 − Q1 = 21 − 4 = 17 jam/7 hari.
- m2 = 189,413237; m3 = 3191,40568; m4 = 162842,211642.
- G1 = √(108 × 107)/(108 − 2) × (3191,40568/189,413237^(3/2)) = 1,241551.
- G2 = (108 − 1)/[(108 − 2)(108 − 3)] × [(108 + 1) × (162842,211642/189,413237² − 3) + 6] = 1,670231.

## Ringkasan hasil

| Statistik | X | Y |
| --- | ---: | ---: |
| Jumlah sampel | 108 | 108 |
| Minimum | 0 | 0 |
| Maksimum | 84 | 70 |
| Rentang | 84 | 70 |
| Mean | 7,828704 | 15,648148 |
| Median | 3 | 14 |
| Modus | 0 | 14 |
| Frekuensi modus | 42 | 17 |
| Variansi sampel | 145,832533 | 191,183454 |
| Standar deviasi sampel | 12,076114 | 13,826911 |
| Q1 | 0 | 4 |
| Q2 | 3 | 14 |
| Q3 | 10,875 | 21 |
| IQR | 10,875 | 17 |
| Skewness terkoreksi | 3,018009 | 1,241551 |
| Excess kurtosis terkoreksi | 14,130553 | 1,670231 |
| Jumlah nilai nol | 42 | 9 |

## Interpretasi awal

Rata-rata bermain game adalah 7,828704 jam/7 hari, sedangkan median 3 jam/7 hari. Ada 42 responden (38,888889%) yang melaporkan nol jam bermain. Modus nol dan mean yang lebih besar daripada median menunjukkan bahwa sejumlah durasi tinggi menarik rata-rata ke atas. Skewness X sebesar 3,018009 menunjukkan kemencengan ke kanan; excess kurtosis 14,130553 konsisten dengan pengaruh observasi jauh di ekor terhadap momen keempat.

Rata-rata belajar mandiri adalah 15,648148 jam/7 hari, dengan median dan modus 14 jam/7 hari. Ada 9 responden (8,333333%) yang melaporkan nol jam belajar mandiri. Q1 sampai Q3 adalah 4 sampai 21 jam/7 hari; interval ini merangkum bagian tengah sebaran menurut konvensi kuartil yang digunakan. Skewness Y sebesar 1,241551 juga menunjukkan kemencengan ke kanan.

Standar deviasi X 12,076114 dan Y 13,826911 jam/7 hari menunjukkan variasi antarresponden. Variansi Y secara deskriptif lebih besar daripada X; perbandingan ini tidak merupakan uji signifikansi ataupun perbandingan variansi Y antarkelompok X. Analisis deskriptif masing-masing variabel belum menetapkan arah hubungan X dan Y, pengaruh signifikan, maupun sebab-akibat.

## Pemeriksaan kualitas dan batas pengerjaan

Program memeriksa SHA-256 kedua CSV dan spesifikasi sebelum serta setelah eksekusi, kesamaan pasangan nilai, kelengkapan, ID, status persetujuan, batas fisik, dan tidak adanya penghapusan. Uji QA terpisah menghitung ulang ukuran dengan aritmetika rasional dan rumus momen serta membandingkan keluaran dengan pustaka lain. Lihat `hasil/qa.json` untuk hasil eksekusi aktual dan `hasil/manifest.json` untuk sidik berkas dan versi perangkat lunak.

- [x] Membaca spesifikasi dan kedua CSV sumber.
- [x] Memvalidasi ukuran sampel, kelengkapan, duplikasi, konsistensi, dan kewajaran.
- [x] Menyiapkan dataset ID Responden, X, Y dalam jam/7 hari tanpa identitas langsung.
- [x] Mempertahankan seluruh 108 respons, tanpa perubahan nilai numerik.
- [x] Menghitung seluruh ukuran deskriptif yang diminta dengan Python.
- [x] Mendokumentasikan rumus, substitusi, hasil, dan interpretasi awal.
- [x] Menyediakan kode, data, hasil, dokumentasi, dan program QA yang dapat dijalankan ulang.

Status QA numerik ditetapkan oleh `hasil/qa.json`, bukan oleh checklist statis. Keaslian lapangan dan keterwakilan populasi tidak dapat dibuktikan hanya dari kedua CSV; karena itu hasil inferensial dibatasi pada sampel convenience sampling yang dianalisis.
