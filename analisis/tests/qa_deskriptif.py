"""QA menggunakan data sumber aktual, tanpa membuat atau menambah respons."""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import statistics
import sys
import unittest
from collections import Counter
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parents[1]


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def rational(text: str) -> Fraction:
    return Fraction(text.strip().replace(",", "."))


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def quantile(values: list[Fraction], p: Fraction) -> Fraction:
    ordered = sorted(values)
    position = (len(ordered) - 1) * p
    lower = position.numerator // position.denominator
    remainder = position - lower
    return ordered[lower] + remainder * (ordered[min(lower + 1, len(ordered) - 1)] - ordered[lower])


class QualityAssurance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = rows(ROOT / "docs/Data Responden - Tubes Probstat IF25-21010 - Responden.csv")
        cls.clean = rows(ROOT / "docs/Data Responden - Tubes Probstat IF25-21010 - Clean.csv")
        cls.output = rows(BASE / "data/data_bersih_anonim.csv")
        cls.summary = json.loads((BASE / "hasil/statistika_deskriptif.json").read_text(encoding="utf-8"))
        cls.manifest = json.loads((BASE / "hasil/manifest.json").read_text(encoding="utf-8"))
        cls.validation = json.loads((BASE / "hasil/validasi_data.json").read_text(encoding="utf-8"))

    def near(self, actual, expected):
        self.assertTrue(math.isclose(float(actual), float(expected), rel_tol=1e-11, abs_tol=1e-11),
                        "Perhitungan numerik tidak cocok dengan pembanding independen.")

    def values(self, variable):
        source = {"X": "Total durasi bermain game selama 7 hari terakhir (jam)",
                  "Y": "Total durasi belajar mandiri selama 7 hari terakhir (jam)"}[variable]
        return [rational(row[source]) for row in self.raw]

    def test_01_sumber_dan_keluaran_tidak_berubah(self):
        self.assertEqual(self.manifest["sha256_sumber_sebelum"], self.manifest["sha256_sumber_sesudah"])
        for relative, expected in self.manifest["sha256_sumber_sebelum"].items():
            self.assertEqual(digest(ROOT / relative), expected)
        for relative, expected in self.manifest["sha256_keluaran"].items():
            self.assertEqual(digest(BASE / relative), expected)
        self.assertEqual(digest(BASE / "src/analisis_deskriptif.py"), self.manifest["sha256_program"])

    def test_02_seluruh_respons_dipertahankan_dan_cocok(self):
        self.assertGreaterEqual(len(self.raw), 50)
        self.assertEqual(len(self.raw), len(self.clean))
        self.assertEqual(len(self.raw), len(self.output))
        for i, (source, result) in enumerate(zip(self.clean, self.output, strict=True)):
            self.assertEqual(list(result), ["ID Responden", "X", "Y"])
            self.assertEqual(source["ID Responden"], result["ID Responden"])
            self.assertEqual(result["ID Responden"], f"R{i+1:03d}")
            for variable in ["X", "Y"]:
                self.assertEqual(rational(source[variable]), rational(result[variable]))
                self.assertEqual(self.values(variable)[i], rational(result[variable]))
                self.assertTrue(Fraction(0) <= rational(result[variable]) <= Fraction(168))
        self.assertEqual(self.validation["baris_dihapus"], 0)
        self.assertEqual(self.validation["nilai_diubah"], 0)

    def test_03_deskriptif_dasar_dengan_aritmetika_rasional(self):
        for variable in ["X", "Y"]:
            a, d = self.values(variable), self.summary[variable]
            n = len(a)
            mean = sum(a) / n
            variance = sum((z - mean) ** 2 for z in a) / (n - 1)
            for key, expected in {"n": n, "minimum": min(a), "maksimum": max(a),
                                  "rentang": max(a)-min(a), "mean": mean,
                                  "median": statistics.median(a), "variansi_sampel": variance,
                                  "standar_deviasi_sampel": math.sqrt(variance),
                                  "jumlah_nilai": sum(a), "jumlah_kuadrat": sum(z*z for z in a),
                                  "jumlah_deviasi_kuadrat": variance * (n-1),
                                  "jumlah_nol": a.count(Fraction(0))}.items():
                self.near(d[key], expected)
            self.near(d["variansi_sampel"], statistics.variance(a))

    def test_04_kuartil_linear_tipe_7(self):
        for variable in ["X", "Y"]:
            a, d = self.values(variable), self.summary[variable]
            for key, p in [("q1", Fraction(1, 4)), ("q2", Fraction(1, 2)), ("q3", Fraction(3, 4))]:
                self.near(d[key], quantile(a, p))
            self.near(d["iqr"], quantile(a, Fraction(3, 4)) - quantile(a, Fraction(1, 4)))

    def test_05_modus_dan_frekuensi(self):
        frequency_rows = rows(BASE / "hasil/frekuensi_nilai.csv")
        for variable in ["X", "Y"]:
            counts = Counter(self.values(variable))
            expected = {value for value, count in counts.items() if count == max(counts.values())}
            d = self.summary[variable]
            self.assertEqual({Fraction(str(value)) for value in d["modus"]}, expected)
            self.assertEqual(d["frekuensi_modus"], max(counts.values()))
            observed = {rational(row["nilai"]): int(row["frekuensi"]) for row in frequency_rows if row["variabel"] == variable}
            self.assertEqual(dict(counts), observed)

    def test_06_skewness_kurtosis_dengan_momen_rasional(self):
        for variable in ["X", "Y"]:
            a, d = self.values(variable), self.summary[variable]
            n = len(a)
            mean = sum(a) / n
            moments = {r: sum((z-mean)**r for z in a)/n for r in [2, 3, 4]}
            g1 = math.sqrt(n*(n-1))/(n-2)*float(moments[3])/float(moments[2])**1.5
            g2 = Fraction(n-1, (n-2)*(n-3))*((n+1)*(moments[4]/moments[2]**2-3)+6)
            self.near(d["skewness_terkoreksi"], g1)
            self.near(d["kurtosis_excess_terkoreksi"], g2)
            series = pd.Series([float(value) for value in a])
            self.near(d["skewness_terkoreksi"], series.skew())
            self.near(d["kurtosis_excess_terkoreksi"], series.kurt())
            for r, value in moments.items():
                self.near(d[f"m{r}"], value)

    def test_07_kelompok_berulang_dan_penandaan_iqr(self):
        pairs = Counter((rational(row["X"]), rational(row["Y"])) for row in self.output)
        self.assertEqual(self.validation["duplikasi_pasangan_xy"]["kelompok_berulang"], sum(c>1 for c in pairs.values()))
        self.assertEqual(self.validation["duplikasi_pasangan_xy"]["baris_tambahan"], sum(c-1 for c in pairs.values()))
        actual_flags = {(r["ID Responden"], r["variabel"]) for r in rows(BASE / "hasil/penandaan_iqr.csv")}
        expected_flags = set()
        for variable in ["X", "Y"]:
            a = self.values(variable)
            q1, q3 = quantile(a, Fraction(1,4)), quantile(a, Fraction(3,4))
            lower, upper = q1 - Fraction(3,2)*(q3-q1), q3 + Fraction(3,2)*(q3-q1)
            expected_flags.update((row["ID Responden"], variable) for row in self.output if rational(row[variable]) < lower or rational(row[variable]) > upper)
        self.assertEqual(actual_flags, expected_flags)

    def test_08_privat_dan_batas_keluaran(self):
        exported = "\n".join(p.read_text(encoding="utf-8")
                             for folder in ["data", "hasil", "dokumentasi"]
                             for p in (BASE/folder).iterdir() if p.is_file() and p.name != "qa.json")
        self.assertFalse(re.search(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}", exported))
        for column in ["Alamat Email", "Nama lengkap", "NIM (Nomor Induk Mahasiswa)"]:
            for row in self.raw:
                personal_value = row[column].strip()
                if len(personal_value) >= 5:
                    self.assertFalse(re.search(r"(?<!\w)" + re.escape(personal_value) + r"(?!\w)", exported, flags=re.IGNORECASE),
                                     "Nilai identitas langsung ditemukan dalam keluaran; tidak ditampilkan.")
        self.assertFalse(any(p.suffix.lower() in {".pdf", ".png", ".svg", ".pptx"} for p in BASE.rglob("*") if p.is_file()))
        for file_name in ["src/analisis_deskriptif.py", "tests/qa_deskriptif.py"]:
            program = (BASE/file_name).read_text(encoding="utf-8")
            self.assertNotRegex(program, r"\b(?:linregress|pearsonr|ttest\w*|shapiro|normaltest|probplot)\s*\(")

    def test_09_konsistensi_csv_json_dan_satuan(self):
        table = rows(BASE / "hasil/statistika_deskriptif.csv")
        for row in table:
            d = self.summary[row["variabel"]]
            for key, value in d.items():
                if key == "modus":
                    self.assertEqual([float(v) for v in row[key].split(";")], value)
                else:
                    self.near(row[key], value)
        self.assertEqual(self.manifest["satuan"], "jam/7 hari")
        self.assertEqual(self.validation["satuan"], "jam/7 hari")
        self.assertEqual(self.validation["persetujuan_ya"], len(self.raw))
        self.assertEqual(self.validation["mahasiswa_aktif_ya"], len(self.raw))
        self.assertEqual(self.validation["sel_format_dinormalisasi"], len(rows(BASE / "hasil/log_cleaning.csv")))


class RecordedResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.records = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.records.append({"pemeriksaan": test._testMethodName, "status": "LULUS"})

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.records.append({"pemeriksaan": test._testMethodName, "status": "GAGAL"})

    def addError(self, test, err):
        super().addError(test, err)
        self.records.append({"pemeriksaan": getattr(test, "_testMethodName", str(test)), "status": "GALAT"})


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(QualityAssurance)
    result = unittest.TextTestRunner(verbosity=2, resultclass=RecordedResult).run(suite)
    record = {
        "waktu_qa_utc": datetime.now(timezone.utc).isoformat(),
        "status": "LULUS" if result.wasSuccessful() else "GAGAL",
        "jumlah_pemeriksaan": result.testsRun, "gagal": len(result.failures), "galat": len(result.errors),
        "toleransi_numerik": {"relatif": 1e-11, "absolut": 1e-11},
        "metode": "Fraction dan statistics untuk hitungan independen; pandas untuk pembanding momen terkoreksi.",
        "sha256_program_qa": digest(Path(__file__)),
        "sha256_manifest_diperiksa": digest(BASE / "hasil/manifest.json"),
        "pemeriksaan": result.records,
    }
    (BASE / "hasil/qa.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sys.exit(0 if result.wasSuccessful() else 1)
