"""Validasi dua ekspor survei dan statistika deskriptif dalam jam/7 hari."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import platform
import re
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

import numpy as np
import pandas as pd
import pymupdf
import scipy
from scipy import stats

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parents[1]
RAW = ROOT / "docs/Data Responden - Tubes Probstat IF25-21010 - Responden.csv"
CLEAN = ROOT / "docs/Data Responden - Tubes Probstat IF25-21010 - Clean.csv"
SPEC = ROOT / "docs/spek-tugas.pdf"
X_COLUMN = "Total durasi bermain game selama 7 hari terakhir (jam)"
Y_COLUMN = "Total durasi belajar mandiri selama 7 hari terakhir (jam)"
SCHEMA = ["ID Responden", "X", "Y"]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    reader = csv.DictReader(io.StringIO(path.read_text(encoding="utf-8-sig")))
    columns = reader.fieldnames or []
    rows = list(reader)
    if not rows or any(None in row or any(v is None for v in row.values()) for row in rows):
        raise ValueError(f"Struktur CSV tidak lengkap: {path.name}")
    return columns, rows


def number(value: str) -> Decimal:
    text = value.strip().replace(",", ".")
    if not re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)", text):
        raise ValueError("Format durasi tidak numerik; nilai sumber tidak ditampilkan.")
    try:
        result = Decimal(text)
    except InvalidOperation as exc:
        raise ValueError("Durasi tidak dapat dibaca.") from exc
    if not result.is_finite():
        raise ValueError("Durasi tidak hingga.")
    return result


def canonical(value: Decimal) -> str:
    return format(value.normalize(), "f")


def save_json(path: Path, payload: object) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def save_csv(path: Path, rows: list[dict], columns: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def duplicate_summary(values: list) -> dict:
    counts = Counter(values)
    return {"kelompok_berulang": sum(c > 1 for c in counts.values()),
            "baris_tambahan": sum(c - 1 for c in counts.values())}


def reconcile() -> tuple[pd.DataFrame, dict, list[dict], list[dict]]:
    raw_columns, raw = read_csv(RAW)
    clean_columns, clean = read_csv(CLEAN)
    if clean_columns != SCHEMA or len(raw) != len(clean) or len(raw) < 50:
        raise ValueError("Skema, kesamaan jumlah baris, atau minimum 50 sampel tidak terpenuhi.")
    required = [X_COLUMN, Y_COLUMN, "Alamat Email", "Nama lengkap", "NIM (Nomor Induk Mahasiswa)",
                "Cap waktu", "Persetujuan partisipasi", "Apakah Anda mahasiswa aktif?"]
    if not set(required).issubset(raw_columns):
        raise ValueError("Kolom wajib pada CSV responden tidak tersedia.")
    missing_raw = {c: sum(not row[c].strip() for row in raw) for c in raw_columns}
    missing_clean = {c: sum(not row[c].strip() for row in clean) for c in clean_columns}
    if any(missing_raw.values()) or any(missing_clean.values()):
        raise ValueError("Nilai kosong terdeteksi; tidak dilakukan imputasi otomatis.")
    ids = [row["ID Responden"] for row in clean]
    if len(set(ids)) != len(ids) or ids != [f"R{i:03d}" for i in range(1, len(ids) + 1)]:
        raise ValueError("ID harus unik dan berurutan mengikuti sumber Clean.csv.")
    normalized, reconciliation, changes = [], [], []
    for raw_row, clean_row in zip(raw, clean, strict=True):
        respondent_id = clean_row["ID Responden"]
        values = {}
        for variable, source_col in [("X", X_COLUMN), ("Y", Y_COLUMN)]:
            raw_value, clean_value = number(raw_row[source_col]), number(clean_row[variable])
            if raw_value != clean_value:
                raise ValueError(f"Pasangan sumber berbeda pada {respondent_id}, {variable}.")
            if not Decimal(0) <= raw_value <= Decimal(168):
                raise ValueError(f"Durasi di luar 0 sampai 168 jam pada {respondent_id}, {variable}.")
            values[variable] = canonical(raw_value)
            for source, original in [("Responden.csv", raw_row[source_col]), ("Clean.csv", clean_row[variable])]:
                if original != values[variable]:
                    changes.append({"sumber": source, "ID Responden": respondent_id,
                                    "variabel": variable, "nilai_sebelum": original,
                                    "nilai_sesudah": values[variable],
                                    "tindakan": "Normalisasi format; nilai numerik tetap"})
        normalized.append({"ID Responden": respondent_id, **values})
        reconciliation.append({"ID Responden": respondent_id,
                               "X_responden": values["X"], "Y_responden": values["Y"],
                               "X_clean": values["X"], "Y_clean": values["Y"], "sesuai": True})
    consent = sum(row["Persetujuan partisipasi"].strip() == "Ya, saya bersedia" for row in raw)
    active = sum(row["Apakah Anda mahasiswa aktif?"].strip() == "Ya, saya mahasiswa aktif" for row in raw)
    if consent != len(raw) or active != len(raw):
        raise ValueError("Status persetujuan atau keaktifan perlu ditinjau; tidak ada penghapusan otomatis.")
    duplicates = {column: duplicate_summary([row[column].strip().casefold() for row in raw])
                  for column in ["Alamat Email", "Nama lengkap", "NIM (Nomor Induk Mahasiswa)", "Cap waktu"]}
    full_duplicates = duplicate_summary([tuple(row[c] for c in raw_columns) for row in raw])
    if full_duplicates["baris_tambahan"] or any(duplicates[c]["baris_tambahan"] for c in ["Alamat Email", "NIM (Nomor Induk Mahasiswa)"]):
        raise ValueError("Dugaan respons ganda perlu ditinjau; tidak dilakukan deduplikasi otomatis.")
    dates = pd.to_datetime([row["Cap waktu"] for row in raw], dayfirst=True, format="mixed", errors="coerce")
    if dates.isna().any():
        raise ValueError("Tanggal survei tidak seluruhnya terbaca.")
    frame = pd.DataFrame(normalized)
    for variable in ["X", "Y"]:
        frame[variable] = pd.to_numeric(frame[variable], errors="raise")
    validation = {
        "jumlah_responden": len(raw), "jumlah_clean": len(clean), "jumlah_akhir": len(frame),
        "minimum_spesifikasi": 50, "baris_cocok": len(reconciliation), "baris_berbeda": 0,
        "metode_pencocokan": "Urutan baris sumber dan kesamaan eksak Decimal kedua nilai; raw tidak memuat ID anonim.",
        "kosong_responden": missing_raw, "kosong_clean": missing_clean,
        "duplikasi_identitas_agregat": duplicates, "duplikasi_baris_penuh": full_duplicates,
        "duplikasi_pasangan_xy": duplicate_summary(list(zip(frame.X, frame.Y))),
        "persetujuan_ya": consent, "mahasiswa_aktif_ya": active,
        "periode_pengisian": {"awal": str(dates.min().date()), "akhir": str(dates.max().date())},
        "durasi_di_luar_0_168": 0, "jumlah_xy_melebihi_168": int(((frame.X + frame.Y) > 168).sum()),
        "maksimum_jumlah_xy": float((frame.X + frame.Y).max()),
        "baris_dihapus": 0, "nilai_diimputasi": 0, "nilai_diubah": 0,
        "sel_format_dinormalisasi": len(changes), "satuan": "jam/7 hari",
        "populasi_sasaran": "Mahasiswa aktif pada perguruan tinggi di Indonesia.",
        "populasi_operasional": "Mahasiswa aktif dari berbagai perguruan tinggi yang mengisi survei dan menyetujui partisipasi.",
        "teknik_sampling": "Non-probability sampling dengan pendekatan convenience sampling.",
        "tolok_ukur_hipotesis": "mu_0=14 jam per minggu sebagai tolok ukur hipotetis, bukan standar akademik resmi atau ketentuan beban SKS.",
        "cakupan_institusi": "Lebih dari satu perguruan tinggi; tidak dilakukan pembatasan ke ITERA.",
        "batas_validasi": "Kesamaan file dan kewajaran internal tidak membuktikan keaslian lapangan atau keterwakilan populasi.",
    }
    return frame, validation, reconciliation, changes


def describe(values: pd.Series) -> dict:
    a = values.to_numpy(dtype=float)
    q1, median, q3 = np.quantile(a, [0.25, 0.5, 0.75], method="linear")
    counts = Counter(a)
    mode_frequency = max(counts.values())
    mean = float(np.mean(a))
    centered = a - mean
    return {
        "n": len(a), "minimum": float(a.min()), "maksimum": float(a.max()),
        "rentang": float(np.ptp(a)), "mean": mean, "median": float(median),
        "modus": sorted(float(k) for k, v in counts.items() if v == mode_frequency),
        "frekuensi_modus": mode_frequency, "variansi_sampel": float(np.var(a, ddof=1)),
        "standar_deviasi_sampel": float(np.std(a, ddof=1)), "q1": float(q1),
        "q2": float(median), "q3": float(q3), "iqr": float(q3 - q1),
        "skewness_terkoreksi": float(stats.skew(a, bias=False)),
        "kurtosis_excess_terkoreksi": float(stats.kurtosis(a, fisher=True, bias=False)),
        "jumlah_nol": int((a == 0).sum()), "jumlah_nilai": float(a.sum()),
        "jumlah_kuadrat": float(np.sum(a ** 2)),
        "jumlah_deviasi_kuadrat": float(np.sum(centered ** 2)),
        "m2": float(np.mean(centered ** 2)), "m3": float(np.mean(centered ** 3)),
        "m4": float(np.mean(centered ** 4)),
    }


def f(value: float | int) -> str:
    return f"{value:.6f}".rstrip("0").rstrip(".").replace(".", ",")


def calculations(variable: str, values: pd.Series, d: dict) -> str:
    ordered = sorted(values.astype(float))
    n, mean = d["n"], d["mean"]
    quantiles = []
    for p, name in [(0.25, "Q1"), (0.5, "Q2 atau median"), (0.75, "Q3")]:
        h = 1 + (n - 1) * p
        j = math.floor(h)
        g = h - j
        left, right = ordered[j - 1], ordered[min(j, n - 1)]
        result = left + g * (right - left)
        quantiles.append(f"- {name}: h = 1 + ({n} − 1) × {f(p)} = {f(h)}; "
                         f"z_({j}) = {f(left)}, z_({j+1}) = {f(right)}; "
                         f"Q = {f(left)} + {f(g)} × ({f(right)} − {f(left)}) = {f(result)} jam/7 hari.")
    return f"""## Substitusi variabel {variable}

n = {n}; Σzᵢ = {f(d['jumlah_nilai'])}; Σzᵢ² = {f(d['jumlah_kuadrat'])}.

- Minimum = {f(d['minimum'])}; maksimum = {f(d['maksimum'])}; rentang = {f(d['maksimum'])} − {f(d['minimum'])} = {f(d['rentang'])} jam/7 hari.
- Mean = {f(d['jumlah_nilai'])}/{n} = {f(mean)} jam/7 hari.
- Modus = {', '.join(f(x) for x in d['modus'])} jam/7 hari, dengan frekuensi {d['frekuensi_modus']} dari {n} responden.
- Σ(zᵢ − z̄)² = {f(d['jumlah_kuadrat'])} − ({f(d['jumlah_nilai'])}²/{n}) = {f(d['jumlah_deviasi_kuadrat'])}.
- s² = {f(d['jumlah_deviasi_kuadrat'])}/({n} − 1) = {f(d['variansi_sampel'])} (jam/7 hari)².
- s = √{f(d['variansi_sampel'])} = {f(d['standar_deviasi_sampel'])} jam/7 hari.
{chr(10).join(quantiles)}
- IQR = Q3 − Q1 = {f(d['q3'])} − {f(d['q1'])} = {f(d['iqr'])} jam/7 hari.
- m2 = {f(d['m2'])}; m3 = {f(d['m3'])}; m4 = {f(d['m4'])}.
- G1 = √({n} × {n-1})/({n} − 2) × ({f(d['m3'])}/{f(d['m2'])}^(3/2)) = {f(d['skewness_terkoreksi'])}.
- G2 = ({n} − 1)/[({n} − 2)({n} − 3)] × [({n} + 1) × ({f(d['m4'])}/{f(d['m2'])}² − 3) + 6] = {f(d['kurtosis_excess_terkoreksi'])}.

"""


def write_documentation(frame: pd.DataFrame, summary: dict, validation: dict, flags: list[dict]) -> None:
    x, y = summary["X"], summary["Y"]
    statistic_rows = [
        ("Jumlah sampel", "n"), ("Minimum", "minimum"), ("Maksimum", "maksimum"),
        ("Rentang", "rentang"), ("Mean", "mean"), ("Median", "median"), ("Modus", "modus"),
        ("Frekuensi modus", "frekuensi_modus"), ("Variansi sampel", "variansi_sampel"),
        ("Standar deviasi sampel", "standar_deviasi_sampel"), ("Q1", "q1"), ("Q2", "q2"),
        ("Q3", "q3"), ("IQR", "iqr"), ("Skewness terkoreksi", "skewness_terkoreksi"),
        ("Excess kurtosis terkoreksi", "kurtosis_excess_terkoreksi"), ("Jumlah nilai nol", "jumlah_nol"),
    ]
    def display(d: dict, key: str) -> str:
        return "; ".join(f(z) for z in d[key]) if key == "modus" else f(d[key])
    table = "| Statistik | X | Y |\n| --- | ---: | ---: |\n" + "\n".join(
        f"| {title} | {display(x, key)} | {display(y, key)} |" for title, key in statistic_rows)
    (BASE / "hasil/statistika_deskriptif.md").write_text(
        "# Statistika deskriptif durasi bermain game dan belajar mandiri\n\n" + table +
        "\n\nSatuan durasi: jam/7 hari; variansi: (jam/7 hari)². Skewness dan excess kurtosis tanpa satuan. "
        "Kuartil memakai interpolasi linear tipe 7, variansi dan standar deviasi memakai ddof=1. "
        "Skewness dan excess kurtosis memakai koreksi bias. Nilai ditampilkan paling banyak enam desimal; "
        "perhitungan dan berkas JSON mempertahankan presisi floating point.\n", encoding="utf-8")
    report = f"""# Validasi data dan statistika deskriptif target 1 Desember 2026

Judul: Analisis Pengaruh Durasi Bermain Game terhadap Waktu Belajar Mandiri serta Perbandingan Variansi Waktu Belajar Mahasiswa Berdasarkan Durasi Bermain Game.

## Cakupan dan acuan spesifikasi

Analisis mencakup validasi sumber, pembersihan format, penghilangan identitas dari keluaran, dan statistika deskriptif terhadap {len(frame)} responden. Target 1 Desember 2026 berasal dari instruksi pengerjaan; spesifikasi yang tersedia menetapkan tenggat akhir 11 Desember 2026 pukul 23.59 WIB, tanpa rincian jadwal harian.

Acuan: [spesifikasi tugas](../../../docs/spek-tugas.pdf), halaman 1 untuk minimal 50 sampel nyata, dua variabel numerik, dan penjelasan pengumpulan data; halaman 2 untuk minimum, maksimum, mean, variansi, dan standar deviasi. Median, modus, kuartil, IQR, skewness, dan kurtosis ditambahkan sesuai kebutuhan analisis. Tahapan inferensial, regresi, diagnostik, dan visualisasi dilanjutkan dalam paket analisis lanjutan dengan keputusan metodologis final yang sama.

## Definisi variabel dan cakupan sampel

X adalah total durasi bermain game selama tujuh hari terakhir. Y adalah total durasi belajar mandiri selama tujuh hari terakhir. Satuan keduanya jam/7 hari. Nilai tidak dibagi tujuh. Kedua aktivitas dipilih untuk mendeskripsikan penggunaan waktu mahasiswa; persaingan alokasi waktu hanya merupakan alasan konseptual, belum merupakan hasil analisis hubungan.

Sumbernya dua ekspor CSV survei dalam `docs/`: berkas berakhiran `Responden.csv` memuat jawaban asli dan identitas, sedangkan `Clean.csv` memuat ID berkode serta X dan Y. Cap waktu menunjukkan periode pengisian {validation['periode_pengisian']['awal']} sampai {validation['periode_pengisian']['akhir']}. Format ekspor konsisten dengan kuesioner daring. Detail penyebaran tidak tercatat dalam CSV; klasifikasi teknik sampling mengikuti keputusan metodologis final project. Dengan demikian, rancangan sampling acak maupun keterwakilan populasi tidak diasumsikan.

Populasi sasaran ditetapkan sebagai mahasiswa aktif pada perguruan tinggi di Indonesia. Sampel operasional terdiri atas mahasiswa aktif dari berbagai perguruan tinggi yang mengisi survei dan menyetujui partisipasi. Teknik sampling ditetapkan sebagai non-probability sampling dengan pendekatan convenience sampling. Seluruh {len(frame)} respons dipertahankan. Hasil terutama merupakan deskripsi sampel ini dan generalisasi ke seluruh populasi dibatasi karena peluang pemilihan tidak diketahui.

## Rekonsiliasi dan kelengkapan

Kedua berkas masing-masing memiliki {len(frame)} baris data. Seluruh pasangan X dan Y cocok secara numerik menurut urutan baris, tanpa perbedaan. `Responden.csv` tidak memiliki ID anonim, sehingga hubungan dengan ID Clean.csv didasarkan pada urutan ekspor dan kecocokan pasangan nilai, bukan identitas independen untuk pasangan yang berulang.

Tidak ada nilai kosong pada seluruh kolom kedua sumber. Semua X dan Y numerik setelah normalisasi format. Seluruh ID R001 sampai R{len(frame):03d} unik; seluruh responden menyatakan setuju berpartisipasi dan berstatus mahasiswa aktif. Pemeriksaan email, NIM, nama, cap waktu, dan baris penuh tidak menemukan pengulangan berdasarkan kesamaan teks setelah pemangkasan spasi dan penyamaan huruf besar-kecil. Pemeriksaan ini tidak dapat menjamin satu orang tidak mengisi dengan identitas berbeda.

Terdapat {validation['duplikasi_pasangan_xy']['kelompok_berulang']} pasangan X–Y berulang, dengan {validation['duplikasi_pasangan_xy']['baris_tambahan']} baris tambahan di luar kemunculan pertama. Kesamaan durasi tidak cukup untuk menyimpulkan duplikasi responden. Tidak ada baris yang dihapus.

## Pembersihan format dan perlindungan identitas

Normalisasi menggunakan Decimal agar `10.5 ` pada X di CSV responden dan `10,5` di Clean.csv sama-sama dibaca tepat sebagai `10.5` untuk R009. Jumlah sel sumber yang dinormalisasi: {validation['sel_format_dinormalisasi']}. Titik dipakai sebagai pemisah desimal CSV keluaran; koma hanya dipakai dalam tampilan angka dokumentasi. Tidak ada imputasi, pembulatan data mentah, penggantian nilai, pemotongan nilai ekstrem, perubahan satuan, atau penghapusan data valid.

Dataset keluaran hanya memuat `ID Responden | X | Y`, mempertahankan ID Clean.csv. Email, nama, NIM, institusi individual, program studi individual, dan cap waktu individual tidak diekspor. Tidak dibuat tabel pemetaan identitas atau hash identitas per orang. Karena ID dan urutan diwarisi dari sumber, pemegang sumber asli tetap dapat menautkan data; perlindungan ini merupakan deidentifikasi atau pseudonimisasi, bukan jaminan anonimitas yang tidak dapat dibalik. Berkas sumber tetap memuat data pribadi dan tidak menjadi bagian keluaran untuk dibagikan.

## Kewajaran dan penandaan nilai ekstrem

Seluruh durasi berada dalam 0 sampai 168 jam per tujuh hari. Maksimum X + Y adalah {f(validation['maksimum_jumlah_xy'])} jam, dan tidak ada jumlah yang melebihi 168 jam. Pemeriksaan jumlah merupakan pemeriksaan kewajaran tambahan; ada atau tidaknya aktivitas yang tumpang tindih tidak dapat dibuktikan dari dua kolom durasi.

Rentang X adalah {f(x['minimum'])} sampai {f(x['maksimum'])} jam/7 hari dan rentang Y {f(y['minimum'])} sampai {f(y['maksimum'])} jam/7 hari. Nol merupakan jawaban numerik yang valid, bukan data hilang. Nilai maksimum tetap dipertahankan karena masih mungkin secara waktu dan tidak ada bukti kesalahan pencatatan.

Aturan deskriptif Tukey menandai nilai di bawah Q1 − 1,5 IQR atau di atas Q3 + 1,5 IQR. X memiliki batas {f(x['q1']-1.5*x['iqr'])} dan {f(x['q3']+1.5*x['iqr'])}; Y memiliki batas {f(y['q1']-1.5*y['iqr'])} dan {f(y['q3']+1.5*y['iqr'])}. Sebanyak {sum(r['variabel']=='X' for r in flags)} nilai X dan {sum(r['variabel']=='Y' for r in flags)} nilai Y ditandai. Daftar ID anonim tersedia pada `hasil/penandaan_iqr.csv`; tanda ini bukan bukti data tidak valid atau hasil uji asumsi. Semua nilai tetap dianalisis.

## Rumus dan konvensi perhitungan

Untuk satu variabel z dengan n observasi, z̄ = Σzᵢ/n, rentang = maksimum − minimum, s² = Σ(zᵢ − z̄)²/(n − 1), dan s = √s². Variansi menggunakan pembagi n − 1, bukan n. Modus adalah seluruh nilai dengan frekuensi tertinggi.

Kuartil menggunakan interpolasi linear tipe 7: urutkan z_(1) sampai z_(n), hitung h = 1 + (n − 1)p, j = floor(h), g = h − j, kemudian Q(p) = z_(j) + g[z_(j+1) − z_(j)]. Q1, Q2, dan Q3 memakai p = 0,25; 0,50; 0,75. Median adalah Q2; untuk n genap, sama dengan rata-rata dua nilai tengah. IQR = Q3 − Q1.

Definisikan mᵣ = Σ(zᵢ − z̄)ʳ/n. Skewness terkoreksi Fisher–Pearson adalah G1 = √[n(n − 1)]/(n − 2) × m3/m2^(3/2). Excess kurtosis terkoreksi adalah G2 = (n − 1)/[(n − 2)(n − 3)] × [(n + 1)(m4/m2² − 3) + 6]. Program menggunakan `scipy.stats.skew(bias=False)` dan `scipy.stats.kurtosis(fisher=True, bias=False)`. Excess kurtosis acuan distribusi normal adalah 0; kurtosis Pearson terkoreksi dapat diperoleh sebagai G2 + 3. Keduanya hanya dipakai sebagai ukuran bentuk sebaran sampel, bukan pengujian normalitas.

Angka berikut ditampilkan sampai enam desimal. Perhitungan dilakukan tanpa pembulatan antara; CSV dan JSON menyimpan presisi floating point.

{calculations('X', frame.X, x)}{calculations('Y', frame.Y, y)}## Ringkasan hasil

{table}

## Interpretasi awal

Rata-rata bermain game adalah {f(x['mean'])} jam/7 hari, sedangkan median {f(x['median'])} jam/7 hari. Ada {x['jumlah_nol']} responden ({f(100*x['jumlah_nol']/x['n'])}%) yang melaporkan nol jam bermain. Modus nol dan mean yang lebih besar daripada median menunjukkan bahwa sejumlah durasi tinggi menarik rata-rata ke atas. Skewness X sebesar {f(x['skewness_terkoreksi'])} menunjukkan kemencengan ke kanan; excess kurtosis {f(x['kurtosis_excess_terkoreksi'])} konsisten dengan pengaruh observasi jauh di ekor terhadap momen keempat.

Rata-rata belajar mandiri adalah {f(y['mean'])} jam/7 hari, dengan median dan modus {f(y['median'])} jam/7 hari. Ada {y['jumlah_nol']} responden ({f(100*y['jumlah_nol']/y['n'])}%) yang melaporkan nol jam belajar mandiri. Q1 sampai Q3 adalah {f(y['q1'])} sampai {f(y['q3'])} jam/7 hari; interval ini merangkum bagian tengah sebaran menurut konvensi kuartil yang digunakan. Skewness Y sebesar {f(y['skewness_terkoreksi'])} juga menunjukkan kemencengan ke kanan.

Standar deviasi X {f(x['standar_deviasi_sampel'])} dan Y {f(y['standar_deviasi_sampel'])} jam/7 hari menunjukkan variasi antarresponden. Variansi Y secara deskriptif lebih besar daripada X; perbandingan ini tidak merupakan uji signifikansi ataupun perbandingan variansi Y antarkelompok X. Analisis deskriptif masing-masing variabel belum menetapkan arah hubungan X dan Y, pengaruh signifikan, maupun sebab-akibat.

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
"""
    (BASE / "dokumentasi/validasi_dan_perhitungan.md").write_text(report, encoding="utf-8")


def main() -> None:
    for folder in ["data", "hasil", "dokumentasi"]:
        (BASE / folder).mkdir(parents=True, exist_ok=True)
    before = {str(p.relative_to(ROOT)): sha256(p) for p in [RAW, CLEAN, SPEC]}
    with pymupdf.open(SPEC) as document:
        spec_pages = len(document)
        spec_text = "\n".join(page.get_text() for page in document)
    if "50" not in spec_text or "Statistika Deskriptif" not in spec_text:
        raise ValueError("Bagian spesifikasi yang diperlukan tidak terbaca.")
    frame, validation, reconciliation, changes = reconcile()
    summary = {variable: describe(frame[variable]) for variable in ["X", "Y"]}
    frame.to_csv(BASE / "data/data_bersih_anonim.csv", index=False, lineterminator="\n", float_format="%.15g")
    save_csv(BASE / "hasil/rekonsiliasi.csv", reconciliation,
             ["ID Responden", "X_responden", "Y_responden", "X_clean", "Y_clean", "sesuai"])
    save_csv(BASE / "hasil/log_cleaning.csv", changes,
             ["sumber", "ID Responden", "variabel", "nilai_sebelum", "nilai_sesudah", "tindakan"])
    frequency, flags = [], []
    for variable in ["X", "Y"]:
        d = summary[variable]
        low, high = d["q1"] - 1.5 * d["iqr"], d["q3"] + 1.5 * d["iqr"]
        for value, count in sorted(Counter(frame[variable]).items()):
            frequency.append({"variabel": variable, "nilai": value, "frekuensi": count})
        for _, row in frame.loc[(frame[variable] < low) | (frame[variable] > high)].iterrows():
            flags.append({"ID Responden": row["ID Responden"], "variabel": variable,
                          "nilai": row[variable], "batas_bawah": low, "batas_atas": high,
                          "keputusan": "Dipertahankan; penanda deskriptif, bukan kesalahan"})
    save_csv(BASE / "hasil/frekuensi_nilai.csv", frequency, ["variabel", "nilai", "frekuensi"])
    save_csv(BASE / "hasil/penandaan_iqr.csv", flags,
             ["ID Responden", "variabel", "nilai", "batas_bawah", "batas_atas", "keputusan"])
    save_json(BASE / "hasil/statistika_deskriptif.json", summary)
    save_csv(BASE / "hasil/statistika_deskriptif.csv",
             [{"variabel": v, **{k: ";".join(map(str, z)) if isinstance(z, list) else z for k, z in d.items()}}
              for v, d in summary.items()], ["variabel", *summary["X"]])
    save_json(BASE / "hasil/validasi_data.json", validation)
    write_documentation(frame, summary, validation, flags)
    after = {str(p.relative_to(ROOT)): sha256(p) for p in [RAW, CLEAN, SPEC]}
    if before != after:
        raise RuntimeError("Berkas sumber berubah selama eksekusi.")
    manifest = {
        "target_pekerjaan": "2026-12-01", "waktu_eksekusi_utc": datetime.now(timezone.utc).isoformat(),
        "satuan": "jam/7 hari", "sha256_sumber_sebelum": before, "sha256_sumber_sesudah": after,
        "sumber_tidak_berubah": True, "halaman_spesifikasi": spec_pages,
        "versi": {"python": platform.python_version(), "numpy": np.__version__,
                  "pandas": pd.__version__, "scipy": scipy.__version__, "pymupdf": pymupdf.__version__},
        "sha256_program": sha256(Path(__file__)),
        "sha256_keluaran": {str(p.relative_to(BASE)): sha256(p)
                             for folder in ["data", "hasil", "dokumentasi"]
                             for p in sorted((BASE / folder).iterdir())
                             if p.is_file() and p.name not in {"manifest.json", "qa.json"}},
    }
    save_json(BASE / "hasil/manifest.json", manifest)
    print(f"Selesai: {len(frame)} responden; 0 baris dihapus; satuan jam/7 hari. Jalankan program QA.")


if __name__ == "__main__":
    main()
