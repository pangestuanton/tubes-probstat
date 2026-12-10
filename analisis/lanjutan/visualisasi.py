"""Buat tujuh grafik analisis dalam format PDF dan PNG.

PDF vektor dipakai oleh laporan LaTeX, sedangkan PNG disimpan di folder
khusus untuk pratinjau dan penggunaan umum. Sumber numerik hanya dataset
pseudonim dan keluaran analisis terverifikasi; tidak ada identitas langsung
responden yang dibaca atau diekspor.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats


BASE = Path(__file__).resolve().parent
DATA = BASE.parent / "data/data_bersih_anonim.csv"
OUTPUT = BASE / "hasil"
FIGURES = BASE.parents[2] / "gambar/figure"
PNG_FIGURES = BASE.parents[2] / "gambar/png"
INFERENCE = OUTPUT / "inferensi.json"

# Pengaturan yang stabil untuk PDF LaTeX: teks tetap vektor dan font sans-serif
# tersedia lintas instalasi TeX/Linux.
mpl.rcParams.update(
    {
        "figure.dpi": 150,
        "savefig.dpi": 300,
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.titlesize": 10,
        "axes.labelsize": 9,
        "legend.fontsize": 8,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "axes.unicode_minus": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "grid.linewidth": 0.6,
    }
)

COLORS = {"X": "#1f77b4", "Y": "#d62728"}


def save(fig: plt.Figure, filename: str) -> None:
    """Simpan grafik untuk laporan (PDF) dan pratinjau (PNG 300 dpi)."""
    FIGURES.mkdir(parents=True, exist_ok=True)
    PNG_FIGURES.mkdir(parents=True, exist_ok=True)
    stem = Path(filename).stem
    metadata = {"Creator": "visualisasi.py", "Title": stem}
    for folder, suffix, options in [(FIGURES, ".pdf", {"format": "pdf"}),
                                    (PNG_FIGURES, ".png", {"format": "png", "dpi": 300})]:
        fig.savefig(folder / f"{stem}{suffix}", bbox_inches="tight", metadata=metadata, **options)
    plt.close(fig)


def load() -> tuple[pd.DataFrame, dict]:
    data = pd.read_csv(DATA)
    result = json.loads(INFERENCE.read_text(encoding="utf-8"))
    if list(data.columns) != ["ID Responden", "X", "Y"]:
        raise ValueError("Skema dataset analisis tidak sesuai.")
    if len(data) != result["n"]:
        raise ValueError("Jumlah data dan hasil inferensi berbeda.")
    if data[["X", "Y"]].isna().any().any():
        raise ValueError("Nilai kosong ditemukan pada dataset analisis.")
    return data, result


def central_interval(ax, distribution, low: float, high: float, label: str) -> None:
    x = np.linspace(low, high, 1000)
    y = distribution.pdf(x)
    ax.plot(x, y, color="#333333", linewidth=1.3)
    ax.fill_between(x, y, where=(x >= low) & (x <= high), color="#4daf4a", alpha=0.26,
                    label=label)


def histogram_xy(data: pd.DataFrame) -> None:
    edges_x = np.arange(0, 91, 10)
    edges_y = np.arange(0, 81, 10)
    fig, axes = plt.subplots(1, 2, figsize=(11.8, 4.4), constrained_layout=True)
    for ax, variable, edges, title, xlabel in [
        (axes[0], "X", edges_x, "Durasi bermain game", "Durasi bermain game (jam/7 hari)"),
        (axes[1], "Y", edges_y, "Waktu belajar mandiri", "Waktu belajar mandiri (jam/7 hari)"),
    ]:
        counts, _ = np.histogram(data[variable], bins=edges)
        widths = np.diff(edges)
        ax.bar(edges[:-1], counts, width=widths, align="edge", color=COLORS[variable],
               alpha=0.78, edgecolor="white", linewidth=0.8)
        ax.set_title(title)
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Frekuensi (responden)")
        ax.set_xticks(edges)
        ax.set_xlim(edges[0], edges[-1])
        # Skala frekuensi disamakan sesuai panduan gambar agar X dan Y
        # dapat dibandingkan secara visual tanpa mengubah frekuensi asli.
        ax.set_ylim(0, 80)
        ax.set_yticks(np.arange(0, 81, 10))
        ax.text(0.98, 0.95, f"n = {len(data)}", transform=ax.transAxes,
                ha="right", va="top", bbox={"facecolor": "white", "alpha": 0.8, "edgecolor": "none"})
    fig.suptitle("Histogram durasi bermain game dan waktu belajar mandiri", fontsize=12, fontweight="bold")
    save(fig, "histogram_xy.pdf")


def normal_intervals(result: dict) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(10.8, 7.2), constrained_layout=True, sharex=True)
    for row, variable in enumerate(["X", "Y"]):
        entries = [e for e in result["estimates"] if e["variable"] == variable]
        for col, entry in enumerate(entries):
            alpha = entry["alpha"]
            z = entry["z"]
            ax = axes[row, col]
            dist = stats.norm()
            x = np.linspace(-4, 4, 1000)
            y = dist.pdf(x)
            ax.plot(x, y, color="#333333", linewidth=1.3)
            ax.fill_between(x, y, where=(x >= -z) & (x <= z), color="#4daf4a", alpha=0.28)
            ax.axvline(-z, color="#2166ac", linestyle="--", linewidth=1)
            ax.axvline(z, color="#2166ac", linestyle="--", linewidth=1)
            ax.axvline(0, color="#555555", linewidth=0.8)
            ax.set_title(f"{variable}, tingkat kepercayaan {entry['level']}%")
            ax.set_xlabel("Nilai z")
            ax.set_ylabel("Kepadatan probabilitas")
            ax.set_xlim(-4, 4)
            ax.text(0.03, 0.92, f"z* = +/-{z:.4f}\narea tengah = {1 - alpha:.2f}",
                    transform=ax.transAxes, va="top",
                    bbox={"facecolor": "white", "alpha": 0.82, "edgecolor": "none"})
    fig.suptitle("Daerah tengah pada distribusi normal baku", fontsize=12, fontweight="bold")
    save(fig, "selang_normal.pdf")


def chi_square_intervals(result: dict) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(10.8, 7.2), constrained_layout=True)
    df = result["estimates"][0]["df"]
    dist = stats.chi2(df)
    x = np.linspace(max(0, dist.ppf(1e-5)), dist.ppf(1 - 1e-5), 1200)
    y = dist.pdf(x)
    for row, variable in enumerate(["X", "Y"]):
        entries = [e for e in result["estimates"] if e["variable"] == variable]
        for col, entry in enumerate(entries):
            alpha = entry["alpha"]
            q_low, q_high = entry["q_low"], entry["q_high"]
            ax = axes[row, col]
            ax.plot(x, y, color="#333333", linewidth=1.3)
            central = (x >= q_low) & (x <= q_high)
            ax.fill_between(x, y, where=central, color="#4daf4a", alpha=0.28)
            ax.axvline(q_low, color="#2166ac", linestyle="--", linewidth=1)
            ax.axvline(q_high, color="#2166ac", linestyle="--", linewidth=1)
            ax.set_title(f"{variable}, tingkat kepercayaan {entry['level']}%")
            ax.set_xlabel(r"Nilai pivot $\chi^2$")
            ax.set_ylabel("Kepadatan probabilitas")
            ax.text(0.03, 0.92, f"df = {df}\nq bawah = {q_low:.4f}\nq atas = {q_high:.4f}",
                    transform=ax.transAxes, va="top",
                    bbox={"facecolor": "white", "alpha": 0.82, "edgecolor": "none"})
    fig.suptitle(r"Daerah tengah pada distribusi $\chi^2_{107}$", fontsize=12, fontweight="bold")
    save(fig, "selang_chi_kuadrat.pdf")


def mean_tests(result: dict) -> None:
    fig, axes = plt.subplots(3, 3, figsize=(12.2, 9.0), constrained_layout=True, sharex=True)
    stat = result["mean_tests"][0]["statistic"]
    directions = [("kiri", "Uji satu arah kiri"), ("kanan", "Uji satu arah kanan"), ("dua", "Uji dua arah")]
    levels = [90, 95, 99]
    for row, (direction, direction_label) in enumerate(directions):
        for col, level in enumerate(levels):
            test = next(t for t in result["mean_tests"]
                        if t["direction"] == direction and t["level"] == level)
            alpha = test["alpha"]
            ax = axes[row, col]
            dist = stats.t(test["df"])
            x = np.linspace(-4, 4, 1200)
            y = dist.pdf(x)
            ax.plot(x, y, color="#333333", linewidth=1.1)
            if direction == "kiri":
                critical = test["low"]
                mask = x <= critical
                region = f"t < {critical:.4f}"
                ax.axvline(critical, color="#d95f02", linestyle="--", linewidth=0.9)
            elif direction == "kanan":
                critical = test["high"]
                mask = x >= critical
                region = f"t > {critical:.4f}"
                ax.axvline(critical, color="#d95f02", linestyle="--", linewidth=0.9)
            else:
                critical = abs(test["high"])
                mask = np.abs(x) >= critical
                region = f"|t| > {critical:.4f}"
                ax.axvline(-critical, color="#d95f02", linestyle="--", linewidth=0.9)
                ax.axvline(critical, color="#d95f02", linestyle="--", linewidth=0.9)
            ax.fill_between(x, y, where=mask, color="#e41a1c", alpha=0.28)
            ax.axvline(stat, color="#542788", linewidth=1.1)
            ax.set_title(f"{direction_label}\n{level}%")
            ax.set_xlim(-4, 4)
            ax.set_xlabel("Nilai t")
            ax.set_ylabel("Kepadatan")
            ax.text(0.03, 0.93, f"t hitung = {stat:.4f}\n{region}", transform=ax.transAxes,
                    va="top", fontsize=7.4,
                    bbox={"facecolor": "white", "alpha": 0.82, "edgecolor": "none"})
    fig.suptitle(r"Uji Student-$t_{107}$ terhadap tolok ukur hipotetis $\mu_0=14$", fontsize=12, fontweight="bold")
    save(fig, "uji_rata_rata.pdf")


def f_test(result: dict) -> None:
    variance = result["variance_test"]
    df1, df2 = variance["df1"], variance["df2"]
    ratio = variance["ratio"]
    fig, axes = plt.subplots(1, 2, figsize=(11.8, 4.6), constrained_layout=True)
    dist = stats.f(df1, df2)
    x = np.linspace(0, max(2.7, dist.ppf(0.999)), 1400)
    y = dist.pdf(x)
    for ax, limit in zip(axes, variance["limits"]):
        alpha = limit["alpha"]
        low, high, requested = limit["low"], limit["high"], limit["requested"]
        ax.plot(x, y, color="#333333", linewidth=1.3)
        ax.fill_between(x, y, where=(x <= low) | (x >= high), color="#e41a1c", alpha=0.28,
                        label="Daerah penolakan")
        ax.axvline(ratio, color="#542788", linewidth=1.2, label=f"F hitung = {ratio:.4f}")
        ax.axvline(requested, color="#2166ac", linestyle="--", linewidth=1,
                   label=f"f0,{alpha:.2f} = {requested:.4f}")
        ax.axvline(low, color="#d95f02", linestyle=":", linewidth=1)
        ax.axvline(high, color="#d95f02", linestyle=":", linewidth=1)
        ax.set_title(f"Taraf signifikansi alpha = {alpha:.2f}")
        ax.set_xlabel(r"Nilai $F$")
        ax.set_ylabel("Kepadatan probabilitas")
        ax.set_xlim(0, max(2.7, high * 1.25))
        ax.text(0.03, 0.93, f"df = ({df1}, {df2})\nbatas dua arah: {low:.4f}; {high:.4f}",
                transform=ax.transAxes, va="top", fontsize=8,
                bbox={"facecolor": "white", "alpha": 0.82, "edgecolor": "none"})
        ax.legend(loc="upper right", framealpha=0.9)
    fig.suptitle(r"Uji perbandingan variansi $Y$ dengan distribusi $F_{58,48}$", fontsize=12, fontweight="bold")
    save(fig, "distribusi_f.pdf")


def regression(data: pd.DataFrame, result: dict) -> None:
    model = result["regression"]
    x, y = data["X"].to_numpy(), data["Y"].to_numpy()
    fig, ax = plt.subplots(figsize=(8.8, 5.8), constrained_layout=True)
    ax.scatter(x, y, s=28, alpha=0.68, color="#1f77b4", edgecolor="white", linewidth=0.35,
               label="Pasangan observasi")
    a, b = model["a"], model["classical"]["b"]
    x_main = np.linspace(x.min(), x.max(), 300)
    x_extra = np.linspace(x.max(), 90, 80)
    ax.plot(x_main, a + b * x_main, color="#d62728", linewidth=1.8,
            label=rf"Garis regresi: $\hat{{Y}}={a:.4f}+{b:.4f}X$")
    ax.plot(x_extra, a + b * x_extra, color="#d62728", linewidth=1.4, linestyle="--",
            label="Bagian ekstrapolasi")
    ax.axvline(14, color="#777777", linestyle=":", linewidth=0.9)
    ax.axhline(a + b * 14, color="#777777", linestyle=":", linewidth=0.9)
    ax.scatter([14], [a + b * 14], color="#542788", s=40, zorder=4)
    ax.annotate(f"Interpolasi X=14\nY-hat={a + b * 14:.4f}", (14, a + b * 14),
                xytext=(18, a + b * 14 + 10), arrowprops={"arrowstyle": "->", "lw": 0.8}, fontsize=8)
    ax.scatter([90], [a + b * 90], color="#e66101", s=40, zorder=4)
    ax.annotate(f"Ekstrapolasi X=90\nY-hat={a + b * 90:.4f}", (90, a + b * 90),
                xytext=(66, a + b * 90 + 10), arrowprops={"arrowstyle": "->", "lw": 0.8}, fontsize=8)
    ax.set_xlabel("Durasi bermain game (jam/7 hari)")
    ax.set_ylabel("Waktu belajar mandiri (jam/7 hari)")
    ax.set_xlim(0, 92)
    ax.set_ylim(0, max(75, y.max() + 5))
    ax.set_title("Diagram pencar dan garis regresi linier sederhana", fontweight="bold")
    ax.legend(loc="upper left", framealpha=0.9)
    ax.text(0.98, 0.04, f"r = {model['r']:.4f}; R^2 = {model['classical']['r2']:.4f}",
            transform=ax.transAxes, ha="right", va="bottom",
            bbox={"facecolor": "white", "alpha": 0.85, "edgecolor": "none"})
    save(fig, "regresi_xy.pdf")


def diagnostics(data: pd.DataFrame, result: dict) -> None:
    coordinates = pd.read_csv(OUTPUT / "koordinat_regresi.csv")
    qq = pd.read_csv(OUTPUT / "qq_residual.csv")
    diagnostic = result["diagnostics"]
    fig, axes = plt.subplots(1, 3, figsize=(13.0, 4.5), constrained_layout=True)

    ax = axes[0]
    ax.scatter(coordinates["y_hat"], coordinates["residual"], s=24, alpha=0.7,
               color="#1f77b4", edgecolor="white", linewidth=0.3)
    ax.axhline(0, color="#d62728", linewidth=1)
    ax.set_xlabel("Nilai taksiran Y-hat (jam/7 hari)")
    ax.set_ylabel("Residual (jam/7 hari)")
    ax.set_title("Residual terhadap nilai taksiran")

    ax = axes[1]
    ax.scatter(qq["kuantil_normal"], qq["residual_urut"], s=22, alpha=0.72,
               color="#1f77b4", edgecolor="white", linewidth=0.3)
    q1x, q3x = np.quantile(qq["kuantil_normal"], [0.25, 0.75])
    q1y, q3y = np.quantile(qq["residual_urut"], [0.25, 0.75])
    slope = (q3y - q1y) / (q3x - q1x)
    intercept = q1y - slope * q1x
    line_x = np.array([qq["kuantil_normal"].min(), qq["kuantil_normal"].max()])
    ax.plot(line_x, intercept + slope * line_x, color="#d62728", linewidth=1)
    ax.set_xlabel("Kuantil normal teoretis")
    ax.set_ylabel("Residual terurut (jam/7 hari)")
    ax.set_title("Q-Q residual")

    ax = axes[2]
    order = np.arange(1, len(coordinates) + 1)
    cook = coordinates["cook"].to_numpy()
    cutoff = diagnostic["cook_cutoff"]
    ax.stem(order, cook, linefmt="#1f77b4", markerfmt=" ", basefmt=" ")
    ax.axhline(cutoff, color="#d62728", linestyle="--", linewidth=1,
               label=f"Ambang 4/n = {cutoff:.4f}")
    ax.scatter(order[cook > cutoff], cook[cook > cutoff], color="#e66101", s=20, zorder=3,
               label=f"{int((cook > cutoff).sum())} observasi bertanda")
    ax.set_xlabel("Urutan observasi")
    ax.set_ylabel("Jarak Cook")
    ax.set_title("Jarak Cook")
    ax.legend(loc="upper right", framealpha=0.9)

    fig.suptitle("Diagnostik model regresi linier", fontsize=12, fontweight="bold")
    save(fig, "diagnostik_regresi.pdf")


def main() -> None:
    data, result = load()
    histogram_xy(data)
    normal_intervals(result)
    chi_square_intervals(result)
    mean_tests(result)
    f_test(result)
    regression(data, result)
    diagnostics(data, result)
    expected = {
        "histogram_xy", "selang_normal", "selang_chi_kuadrat",
        "uji_rata_rata", "distribusi_f", "regresi_xy", "diagnostik_regresi",
    }
    actual_pdf = {p.stem for p in FIGURES.glob("*.pdf") if p.stem in expected}
    actual_png = {p.stem for p in PNG_FIGURES.glob("*.png") if p.stem in expected}
    if actual_pdf != expected or actual_png != expected:
        raise RuntimeError(
            f"Grafik tidak lengkap: PDF={sorted(expected - actual_pdf)}, "
            f"PNG={sorted(expected - actual_png)}"
        )
    print(f"Berhasil menghasilkan {len(actual_pdf)} grafik PDF di {FIGURES}.")
    print(f"Berhasil menghasilkan {len(actual_png)} grafik PNG di {PNG_FIGURES}.")


if __name__ == "__main__":
    main()
