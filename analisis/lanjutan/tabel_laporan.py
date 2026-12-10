"""Siapkan baris tabel LaTeX dari data dan hasil analisis terverifikasi."""

import json

import pandas as pd

from analisis_inferensial import DATA, DESCRIPTIVE, OUTPUT


def number(value, digits=4):
    return f"{value:.{digits}f}".replace(".", "{,}")


def p_value(value):
    if value >= 0.0001:
        return number(value)
    mantissa, exponent = f"{value:.2e}".split("e")
    return rf"{mantissa.replace('.', '{,}')}\times 10^{{{int(exponent)}}}"


def math_number(value, digits=4):
    return f"${number(value, digits)}$"


def interval(limits):
    return rf"$[{number(limits[0])}\,;\,{number(limits[1])}]$"


def rows(entries):
    return "\n".join("  " + " & ".join(map(str, entry)) + r" \\ \hline" for entry in entries)


def decisions(reject):
    return r"Tolak $H_0$" if reject else r"Gagal menolak $H_0$"


def mean_region(test):
    low, high = test["low"], test["high"]
    if test["direction"] == "dua":
        return rf"$|t|>{number(high)}$"
    if low is not None:
        return rf"$t<{number(low)}$"
    return rf"$t>{number(high)}$"


def main():
    desc = json.loads(DESCRIPTIVE.read_text(encoding="utf-8"))
    result = json.loads((OUTPUT / "inferensi.json").read_text(encoding="utf-8"))
    labels = [
        ("Jumlah sampel", "n", 0), (r"Jumlah nilai ($\sum z_i$)", "jumlah_nilai", 1),
        ("Minimum", "minimum", 0), ("Maksimum", "maksimum", 0), ("Rentang", "rentang", 0),
        ("Rata-rata", "mean", 4), ("Median", "median", 0), ("Modus", "modus", 0),
        ("Frekuensi modus", "frekuensi_modus", 0), ("Jumlah nol", "jumlah_nol", 0),
        ("Variansi sampel", "variansi_sampel", 4), ("Simpangan baku", "standar_deviasi_sampel", 4),
        ("$Q_1$", "q1", 0), ("$Q_3$", "q3", 3), ("Rentang antarkuartil", "iqr", 3),
        ("Kemencengan", "skewness_terkoreksi", 4),
        (r"\textit{Excess kurtosis}", "kurtosis_excess_terkoreksi", 4),
    ]
    descriptive = []
    for label, key, digits in labels:
        descriptive.append([label, *[
            ", ".join(math_number(mode, digits) for mode in desc[name][key]) if key == "modus"
            else math_number(desc[name][key], digits)
            for name in ("X", "Y")
        ]])
    means = [[d["variable"], rf'{d["level"]}\%', math_number(d["se"]), math_number(d["z"]),
              math_number(d["e_z"]), interval(d["ci_z"])] for d in result["estimates"]]
    student = [[d["variable"], rf'{d["level"]}\%', math_number(d["t"]), math_number(d["e_t"]),
                interval(d["ci_t"])] for d in result["estimates"]]
    variances = [[d["variable"], rf'{d["level"]}\%', math_number(d["q_low"]),
                  math_number(d["q_high"]), interval(d["ci_chi"]), interval(d["ci_boot"])]
                 for d in result["estimates"]]
    mean_tests = [[d["direction"].capitalize(), rf'{d["level"]}\%', mean_region(d),
                   f'${p_value(d["p_value"])}$', decisions(d["reject"])]
                  for d in result["mean_tests"]]
    f_tests = [[math_number(d["alpha"], 2), math_number(d["requested"]),
                math_number(d["low"]), math_number(d["high"]), decisions(d["reject"])]
               for d in result["variance_test"]["limits"]]

    model = result["regression"]
    model_tests = [[label, d["n"], math_number(d["b"]), math_number(d["se"]),
                    math_number(d["t"]), f'${p_value(d["p_value"])}$', interval(d["ci"])]
                   for label, d in [("Klasik", model["classical"]), ("HC3", model["hc3"]),
                                    ("HC3 tanpa " + result["diagnostics"]["cook_max_id"],
                                     model["sensitivity"]["tanpa_cook_maks"]),
                                    (f'HC3 tanpa {len(result["diagnostics"]["cook_ids"])} kasus',
                                     model["sensitivity"]["tanpa_semua_cook"])]]
    normality = [[d["variable"], d["n"], math_number(d["w"]), f'${p_value(d["p_value"])}$']
                 for d in result["diagnostics"]["shapiro"]]
    histogram = []
    freq = {(d["variable"], d["low"]): d for d in result["histogram"]}
    for low in sorted({d["low"] for d in result["histogram"]}):
        entries = []
        for name in ("X", "Y"):
            entry = freq.get((name, low))
            if entry is None:
                entries.extend([r"\textendash", r"\textendash"])
                continue
            end = "]" if entry["right_closed"] else ")"
            entries.extend([rf"$[{low}\,;\,{entry['high']}{end}$", entry["frequency"]])
        histogram.append(entries)
    group_stats = [[title, *[math_number(d[key], digits) for d in result["variance_test"]["groups"]]]
                   for title, key, digits in [
                       ("Jumlah anggota", "n", 0), ("Minimum $X$", "x_min", 0),
                       ("Maksimum $X$", "x_max", 0), ("Minimum $Y$", "y_min", 0),
                       ("Maksimum $Y$", "y_max", 0), ("Rata-rata $Y$", "mean", 4),
                       ("Median $Y$", "median", 0), ("Variansi $Y$", "variance", 4),
                       ("Simpangan baku $Y$", "sd", 4)]]
    tables = {
        "BarisDeskriptif": descriptive, "BarisHistogram": histogram,
        "BarisIntervalNormal": means, "BarisIntervalStudent": student,
        "BarisIntervalVariansi": variances, "BarisUjiRataRata": mean_tests,
        "BarisKelompok": group_stats, "BarisUjiF": f_tests,
        "BarisUjiKoefisien": [[row[0], row[1], 106 if row[0] == "Klasik" else row[1] - 2, *row[2:]]
                              for row in model_tests],
        "BarisNormalitas": normality,
    }
    line = "% Dihasilkan oleh tabel_laporan.py.\n"
    (OUTPUT / "tabel_laporan.tex").write_text(
        line + "\n".join(rf"\newcommand{{\{name}}}{{%" + "\n" + rows(entries) + "\n}"
                         for name, entries in tables.items()) + "\n", encoding="utf-8")
    data = pd.read_csv(DATA, dtype=str)
    (OUTPUT / "baris_sampel.tex").write_text(
        line + rows([[code, f"${x.replace('.', '{,}')}$", f"${y.replace('.', '{,}')}$"]
                     for code, x, y in data.itertuples(index=False, name=None)]) + "\n",
        encoding="utf-8")


if __name__ == "__main__":
    main()
