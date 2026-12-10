"""Generate the transparent spreadsheet documentation for the validated analysis.

The workbook contains active formulas rather than copied analysis results.  The
Python output is used only on the cross-validation sheet as an independent
reference.  Run from the repository root:

    python analisis/lanjutan/generate_perhitungan_manual.py
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.page import PageMargins
from openpyxl.worksheet.table import Table, TableStyleInfo

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "analisis/data/data_bersih_anonim.csv"
INFER_PATH = ROOT / "analisis/lanjutan/hasil/inferensi.json"
OUT_PATH = ROOT / "lampiran/perhitungan-manual.xlsx"

BLUE = "123B63"
TEAL = "008C95"
GOLD = "E5A93D"
INK = "1D2A35"
MUTED = "5C6B75"
PALE_BLUE = "EAF2F7"
PALE_TEAL = "E8F5F4"
PALE_GOLD = "FFF6E5"
PALE_GREEN = "EAF6EF"
PALE_RED = "FCECEC"
WHITE = "FFFFFF"
THIN = Side(style="thin", color="CBD5DB")
MEDIUM = Side(style="medium", color=BLUE)


def load_data():
    with DATA_PATH.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load_infer():
    return json.loads(INFER_PATH.read_text(encoding="utf-8"))


def setup_sheet(ws, widths: dict[str, float], landscape=False, fit_width=1):
    ws.sheet_view.showGridLines = False
    ws.freeze_panes = "A5"
    for col, width in widths.items():
        ws.column_dimensions[col].width = width
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.orientation = "landscape" if landscape else "portrait"
    ws.page_setup.fitToWidth = fit_width
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins = PageMargins(left=0.28, right=0.28, top=0.42, bottom=0.42, header=0.2, footer=0.2)
    ws.oddHeader.center.text = "&BPerhitungan Manual Probabilitas dan Statistika"
    ws.oddHeader.center.size = 8
    ws.oddFooter.left.text = "Data anonim | sumber analisis tervalidasi"
    ws.oddFooter.right.text = "Halaman &P dari &N"
    ws.oddFooter.left.size = 8
    ws.oddFooter.right.size = 8


def title(ws, text, subtitle=None, end_col=8):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=end_col)
    c = ws.cell(1, 1, text)
    c.font = Font(name="Aptos Display", size=16, bold=True, color=WHITE)
    c.fill = PatternFill("solid", fgColor=BLUE)
    c.alignment = Alignment(vertical="center")
    ws.row_dimensions[1].height = 28
    if subtitle:
        ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=end_col)
        c = ws.cell(2, 1, subtitle)
        c.font = Font(name="Aptos", size=9, italic=True, color=MUTED)
        c.alignment = Alignment(wrap_text=True, vertical="center")
        ws.row_dimensions[2].height = 28


def section(ws, row, text, end_col=8, fill=TEAL):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=end_col)
    c = ws.cell(row, 1, text)
    c.font = Font(name="Aptos", size=11, bold=True, color=WHITE)
    c.fill = PatternFill("solid", fgColor=fill)
    c.alignment = Alignment(vertical="center")
    ws.row_dimensions[row].height = 21


def header_row(ws, row, values):
    for col, value in enumerate(values, 1):
        c = ws.cell(row, col, value)
        c.font = Font(name="Aptos", size=9, bold=True, color=WHITE)
        c.fill = PatternFill("solid", fgColor=BLUE)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = Border(top=MEDIUM, bottom=MEDIUM)
    ws.row_dimensions[row].height = 28


def style_range(ws, min_row, max_row, min_col, max_col, wrap=False):
    for row in ws.iter_rows(min_row=min_row, max_row=max_row, min_col=min_col, max_col=max_col):
        for c in row:
            c.font = Font(name="Aptos", size=9, color=INK)
            c.alignment = Alignment(vertical="top", wrap_text=wrap)
            c.border = Border(bottom=THIN)


def formula_cell(ws, row, col, formula, number_format="0.0000"):
    c = ws.cell(row, col, formula)
    c.number_format = number_format
    c.font = Font(name="Aptos", size=9, color=INK)
    c.alignment = Alignment(vertical="top", wrap_text=True)
    return c


def note(ws, row, text, end_col=8, fill=PALE_GOLD):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=end_col)
    c = ws.cell(row, 1, text)
    c.fill = PatternFill("solid", fgColor=fill)
    c.font = Font(name="Aptos", size=9, color=INK)
    c.alignment = Alignment(wrap_text=True, vertical="center")
    c.border = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
    ws.row_dimensions[row].height = 34


def add_formula_help(ws, row, label, formula_text, result_formula, interpretation, end_col=8, number_format="0.0000"):
    ws.cell(row, 1, label)
    ws.cell(row, 2, formula_text)
    formula_cell(ws, row, 3, result_formula, number_format)
    ws.cell(row, 4, interpretation)
    for c in ws[row][0:4]:
        c.font = Font(name="Aptos", size=9, color=INK, bold=(c.column == 1))
        c.alignment = Alignment(vertical="top", wrap_text=True)
        c.border = Border(bottom=THIN)
    ws.row_dimensions[row].height = 34 if len(interpretation) > 75 else 22


def set_print_area(ws, min_row, max_row, max_col):
    ws.print_area = f"A1:{get_column_letter(max_col)}{max_row}"
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def make_workbook():
    rows = load_data()
    infer = load_infer()
    n = len(rows)
    last = n + 1
    wb = Workbook()
    default = wb.active
    wb.remove(default)
    wb.calculation.fullCalcOnLoad = True
    wb.calculation.forceFullCalc = True
    wb.calculation.calcMode = "auto"
    wb.properties.title = "Uraian Perhitungan Manual Probabilitas dan Statistika"
    wb.properties.subject = "Dokumentasi formula spreadsheet berbasis dataset anonim"
    wb.properties.creator = "Kelompok Probabilitas dan Statistika"

    # 1. Instructions
    ws = wb.create_sheet("Petunjuk")
    setup_sheet(ws, {"A": 25, "B": 95}, landscape=False)
    title(ws, "Uraian Perhitungan Manual", "Dokumentasi spreadsheet berbasis formula aktif; satuan durasi adalah jam/7 hari.", 2)
    section(ws, 4, "Tujuan dan sumber", 2)
    instructions = [
        ("Tujuan", "Mendokumentasikan substitusi numerik, tahapan formula, keputusan statistik, dan validasi silang secara reproducible."),
        ("Dataset", "108 pasangan data anonim dari data_bersih_anonim.csv. Seluruh observasi dipertahankan; tidak ada identitas responden."),
        ("Tolok ukur", "mu_0 = 14 jam/minggu, setara 14 jam/7 hari; tolok ukur hipotetis, bukan standar akademik resmi atau ketentuan beban SKS."),
        ("Metode", "Deskriptif, selang rata-rata dan variansi, uji-t satu sampel, pembagian median X, uji F, Brown-Forsythe, korelasi, regresi, prediksi, dan uji-t kemiringan."),
        ("Formula", "Kolom hasil berisi formula aktif. Kolom uraian menampilkan rumus matematis dan substitusi nilai. Sel berwarna kuning adalah input/asumsi; sel biru-hijau adalah hasil."),
        ("Validasi", "Lembar Validasi silang membandingkan formula spreadsheet dengan keluaran inferensi Python tervalidasi menggunakan toleransi 1e-4 untuk fungsi distribusi dan 1e-6 untuk hasil aljabar."),
    ]
    for r, (label, text) in enumerate(instructions, 5):
        ws.cell(r, 1, label).font = Font(name="Aptos", size=9, bold=True, color=BLUE)
        ws.cell(r, 2, text).font = Font(name="Aptos", size=9, color=INK)
        ws.cell(r, 2).alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[r].height = 34
    section(ws, 13, "Daftar lembar", 2)
    sheets = [
        ("Data Anonim", "Pasangan ID berkode dan kolom bantu X², Y², XY, kelompok."),
        ("Tabel Bantu", "Deviasi dari rata-rata, momen, residual, dan transformasi Brown-Forsythe."),
        ("Deskriptif", "Jumlah, jumlah kuadrat, rata-rata, median, kuartil, variansi, simpangan baku, skewness."),
        ("Selang Parameter", "Selang normal/Student-t untuk rata-rata dan chi-kuadrat untuk variansi."),
        ("Uji Mean", "Uji satu arah kiri, kanan, dan dua arah pada 90%, 95%, 99%."),
        ("Kelompok dan Uji F", "Pembagian median X, variansi Y, uji F, titik kritis, dan Brown-Forsythe."),
        ("Korelasi dan Regresi", "Sxx, Syy, Sxy, r, R², a, b, SSE, MSE, dan SE(b)."),
        ("Prediksi", "Interpolasi X=14 dan ekstrapolasi X=90 dengan pemeriksaan rentang."),
        ("Uji T Regresi", "Uji kemiringan klasik dan pembanding HC3 dari analisis Python."),
        ("Validasi Silang", "Perbandingan hasil spreadsheet dengan inferensi Python."),
    ]
    header_row(ws, 14, ["Lembar", "Isi"])
    for r, item in enumerate(sheets, 15):
        ws.cell(r, 1, item[0])
        ws.cell(r, 2, item[1])
    style_range(ws, 15, 24, 1, 2, True)
    set_print_area(ws, 1, 24, 2)

    # 2. Anonymous data
    ws = wb.create_sheet("Data Anonim")
    setup_sheet(ws, {"A": 14, "B": 15, "C": 15, "D": 12, "E": 14, "F": 14, "G": 14}, landscape=True)
    title(ws, "Dataset Anonim dan Tabel Dasar", "ID berkode; X = durasi bermain game, Y = waktu belajar mandiri; jam/7 hari.", 7)
    header_row(ws, 4, ["ID Responden", "X (jam/7 hari)", "Y (jam/7 hari)", "Kelompok X", "X kuadrat", "Y kuadrat", "XY"])
    for i, item in enumerate(rows, 5):
        source_row = i - 3
        ws.cell(i, 1, item["ID Responden"])
        ws.cell(i, 2, float(item["X"]))
        ws.cell(i, 3, float(item["Y"]))
        formula_cell(ws, i, 4, f'=IF(B{i}<=Deskriptif!$B$9,1,2)', "0")
        formula_cell(ws, i, 5, f"=B{i}^2", "0.0000")
        formula_cell(ws, i, 6, f"=C{i}^2", "0.0000")
        formula_cell(ws, i, 7, f"=B{i}*C{i}", "0.0000")
    style_range(ws, 5, last + 3, 1, 7)
    for row in range(5, last + 4):
        ws.cell(row, 2).number_format = "0.0###"
        ws.cell(row, 3).number_format = "0.0###"
    tab = Table(displayName="DataAnonim", ref=f"A4:G{last + 3}")
    tab.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True, showColumnStripes=False)
    ws.add_table(tab)
    ws.auto_filter.ref = f"A4:G{last + 3}"
    ws.freeze_panes = "B5"
    set_print_area(ws, 1, last + 3, 7)

    # 3. Helper calculations
    ws = wb.create_sheet("Tabel Bantu")
    setup_sheet(ws, {"A": 10, "B": 12, "C": 12, "D": 12, "E": 12, "F": 12, "G": 12, "H": 12, "I": 12, "J": 12, "K": 12, "L": 12, "M": 12, "N": 12, "O": 12}, landscape=True)
    title(ws, "Tabel Bantu Perhitungan", "Deviasi, momen sampel, residual regresi, dan transformasi Brown-Forsythe dihitung dari Data Anonim.", 15)
    section(ws, 4, "Parameter turunan", 15)
    params = [
        ("Rata-rata X", "=Deskriptif!$B$8", "0.0000"),
        ("Rata-rata Y", "=Deskriptif!$C$8", "0.0000"),
        ("Median Y kelompok 1", "=MEDIAN(H13:H120)", "0.0000"),
        ("Median Y kelompok 2", "=MEDIAN(I13:I120)", "0.0000"),
        ("Konstanta regresi a", "='Korelasi dan Regresi'!$B$16", "0.0000"),
        ("Kemiringan regresi b", "='Korelasi dan Regresi'!$B$17", "0.0000"),
    ]
    for r, (label, formula, fmt) in enumerate(params, 5):
        ws.cell(r, 1, label).font = Font(name="Aptos", size=9, bold=True, color=BLUE)
        formula_cell(ws, r, 2, formula, fmt)
        ws.cell(r, 3, "Formula aktif dari lembar lain").font = Font(name="Aptos", size=8, italic=True, color=MUTED)
    header_row(ws, 12, ["Baris", "X", "Y", "dx", "dy", "dx²", "dy²", "Y grup 1", "Y grup 2", "|Y-med1|", "|Y-med2|", "Residual", "Leverage", "Cook", "z BF"])
    for i in range(5, last + 4):
        data_row = i
        ws.cell(i + 8, 1, i - 4)
        formula_cell(ws, i + 8, 2, f"='Data Anonim'!B{data_row}", "0.0###")
        formula_cell(ws, i + 8, 3, f"='Data Anonim'!C{data_row}", "0.0###")
        formula_cell(ws, i + 8, 4, f"=B{i + 8}-$B$5", "0.0000")
        formula_cell(ws, i + 8, 5, f"=C{i + 8}-$B$6", "0.0000")
        formula_cell(ws, i + 8, 6, f"=D{i + 8}^2", "0.0000")
        formula_cell(ws, i + 8, 7, f"=E{i + 8}^2", "0.0000")
        formula_cell(ws, i + 8, 8, f'=IF(\'Data Anonim\'!D{data_row}=1,\'Data Anonim\'!C{data_row},"")', "0.0###")
        formula_cell(ws, i + 8, 9, f'=IF(\'Data Anonim\'!D{data_row}=2,\'Data Anonim\'!C{data_row},"")', "0.0###")
        formula_cell(ws, i + 8, 10, f'=IF(H{i + 8}="","",ABS(H{i + 8}-$B$7))', "0.0000")
        formula_cell(ws, i + 8, 11, f'=IF(I{i + 8}="","",ABS(I{i + 8}-$B$8))', "0.0000")
        formula_cell(ws, i + 8, 12, f"=C{i + 8}-('Korelasi dan Regresi'!$B$16+'Korelasi dan Regresi'!$B$17*B{i + 8})", "0.0000")
        formula_cell(ws, i + 8, 13, f"=1/{n}+D{i + 8}^2/Deskriptif!$B$13", "0.000000")
        formula_cell(ws, i + 8, 14, f"=L{i + 8}^2/(2*'Korelasi dan Regresi'!$B$22)*M{i + 8}/(1-M{i + 8})^2", "0.000000")
        formula_cell(ws, i + 8, 15, f'=IF(H{i + 8}<>"",J{i + 8},K{i + 8})', "0.0000")
    style_range(ws, 13, last + 11, 1, 15)
    ws.freeze_panes = "B13"
    set_print_area(ws, 1, last + 11, 15)

    # 4. Descriptive statistics
    ws = wb.create_sheet("Deskriptif")
    setup_sheet(ws, {"A": 28, "B": 18, "C": 18, "D": 52}, landscape=False)
    title(ws, "Statistika Deskriptif", "Perhitungan bertahap menggunakan seluruh 108 pasangan data.", 4)
    section(ws, 4, "Parameter, rumus, dan hasil", 4)
    header_row(ws, 5, ["Statistik", "X", "Y", "Rumus / interpretasi"])
    stats = [
        ("n", f"=COUNT('Data Anonim'!B5:B{last + 3})", f"=COUNT('Data Anonim'!C5:C{last + 3})", "n = banyak observasi"),
        ("Jumlah nilai", f"=SUM('Data Anonim'!B5:B{last + 3})", f"=SUM('Data Anonim'!C5:C{last + 3})", "Σz_i = jumlah seluruh nilai"),
        ("Rata-rata", "=B7/B6", "=C7/C6", "z̄ = Σz_i / n"),
        ("Median", f"=MEDIAN('Data Anonim'!B5:B{last + 3})", f"=MEDIAN('Data Anonim'!C5:C{last + 3})", "MEDIAN(z_i)"),
        ("Minimum", f"=MIN('Data Anonim'!B5:B{last + 3})", f"=MIN('Data Anonim'!C5:C{last + 3})", "min(z_i)"),
        ("Maksimum", f"=MAX('Data Anonim'!B5:B{last + 3})", f"=MAX('Data Anonim'!C5:C{last + 3})", "max(z_i)"),
        ("Jumlah kuadrat", f"=SUM('Data Anonim'!E5:E{last + 3})", f"=SUM('Data Anonim'!F5:F{last + 3})", "Σz_i²"),
        ("Sxx / jumlah deviasi kuadrat", f"=B12-B7^2/B6", f"=C12-C7^2/C6", "Σz_i² − (Σz_i)²/n"),
        ("Variansi sampel", "=B13/(B6-1)", "=C13/(C6-1)", "s² = [Σz_i² − (Σz_i)²/n]/(n−1)"),
        ("Simpangan baku sampel", "=SQRT(B14)", "=SQRT(C14)", "s = √s²"),
        ("Q1", f"=QUARTILE('Data Anonim'!B5:B{last + 3},1)", f"=QUARTILE('Data Anonim'!C5:C{last + 3},1)", "Kuartil tipe 7 / QUARTILE"),
        ("Q3", f"=QUARTILE('Data Anonim'!B5:B{last + 3},3)", f"=QUARTILE('Data Anonim'!C5:C{last + 3},3)", "Kuartil tipe 7 / QUARTILE"),
        ("IQR", "=B17-B16", "=C17-C16", "IQR = Q3 − Q1"),
        ("Kemencengan", f"=SKEW('Data Anonim'!B5:B{last + 3})", f"=SKEW('Data Anonim'!C5:C{last + 3})", "Fisher–Pearson terkoreksi; fungsi spreadsheet sebagai validasi"),
        ("Jumlah nol", f'=COUNTIF(\'Data Anonim\'!B5:B{last + 3},0)', f'=COUNTIF(\'Data Anonim\'!C5:C{last + 3},0)', "COUNTIF(z_i,0)"),
    ]
    for r, (label, fx, fy, desc) in enumerate(stats, 6):
        ws.cell(r, 1, label)
        formula_cell(ws, r, 2, fx, "0.0000")
        formula_cell(ws, r, 3, fy, "0.0000")
        ws.cell(r, 4, desc)
    style_range(ws, 6, 21, 1, 4, True)
    for r in [6, 20]:
        ws.cell(r, 2).number_format = "0"
        ws.cell(r, 3).number_format = "0"
    note(ws, 23, "Interpretasi: mean yang lebih besar daripada median dan skewness positif menunjukkan ekor kanan; semua observasi, termasuk nol dan nilai ekstrem yang masih wajar, dipertahankan.", 4)
    set_print_area(ws, 1, 23, 4)

    # 5. Confidence intervals
    ws = wb.create_sheet("Selang Parameter")
    setup_sheet(ws, {"A": 17, "B": 13, "C": 14, "D": 14, "E": 14, "F": 18, "G": 18, "H": 52}, landscape=True)
    title(ws, "Penaksiran Parameter", "Selang rata-rata pada 90% dan 95%; selang variansi chi-kuadrat dengan ν = n−1.", 8)
    section(ws, 4, "Rata-rata: substitusi dan formula aktif", 8)
    header_row(ws, 5, ["Variabel", "Tingkat", "SE", "Kuantil normal", "Kuantil t", "Galat normal", "Selang normal", "Substitusi / interpretasi"])
    interval_rows = [("X", 0.90, "Deskriptif!$B$8", "Deskriptif!$B$15", "X"), ("X", 0.95, "Deskriptif!$B$8", "Deskriptif!$B$15", "X"), ("Y", 0.90, "Deskriptif!$C$8", "Deskriptif!$C$15", "Y"), ("Y", 0.95, "Deskriptif!$C$8", "Deskriptif!$C$15", "Y")]
    for r, (varname, conf, mean_ref, var_ref, _) in enumerate(interval_rows, 6):
        ws.cell(r, 1, varname)
        ws.cell(r, 2, conf)
        mean_cell = f"={mean_ref}"
        sd_ref = "Deskriptif!$B$15" if varname == "X" else "Deskriptif!$C$15"
        formula_cell(ws, r, 3, f"={sd_ref}/SQRT(Deskriptif!$B$6)", "0.0000")
        formula_cell(ws, r, 4, f"=NORMSINV((1+B{r})/2)", "0.0000")
        formula_cell(ws, r, 5, f"=TINV(1-B{r},Deskriptif!$B$6-1)", "0.0000")
        formula_cell(ws, r, 6, f"=C{r}*D{r}", "0.0000")
        formula_cell(ws, r, 7, f"=[placeholder]", "General")
        # Replace placeholder with a formula referencing mean and margin.
        ws.cell(r, 7, f"={mean_ref}+{-1 if False else 0}*F{r}")
        ws.cell(r, 7, f"=TEXT({mean_ref}-F{r},\"0.0000\")&\" ; \"&TEXT({mean_ref}+F{r},\"0.0000\")")
        ws.cell(r, 8, f"{mean_ref} ± NORMSINV(({conf:.2f}+1)/2) × SE; Student-t menjadi pembanding.")
    # A numerical lower/upper table below, using formulas separately for validation.
    section(ws, 12, "Selang numerik dan selang variansi", 8)
    header_row(ws, 13, ["Variabel", "Tingkat", "Batas bawah mean", "Batas atas mean", "χ² bawah", "χ² atas", "Selang variansi", "Rumus"])
    for r, (varname, conf, mean_ref, var_ref, _) in enumerate(interval_rows, 14):
        mean_ref = "Deskriptif!$B$8" if varname == "X" else "Deskriptif!$C$8"
        var_ref = "Deskriptif!$B$14" if varname == "X" else "Deskriptif!$C$14"
        formula_cell(ws, r, 1, f'="{varname}"', "General")
        ws.cell(r, 2, conf)
        se_ref = f"C{r - 8}"
        formula_cell(ws, r, 3, f"={mean_ref}-INDEX($F$6:$F$9,MATCH(1,(($A$6:$A$9=\"{varname}\")*($B$6:$B$9=B{r})),0))", "0.0000")
        formula_cell(ws, r, 4, f"={mean_ref}+INDEX($F$6:$F$9,MATCH(1,(($A$6:$A$9=\"{varname}\")*($B$6:$B$9=B{r})),0))", "0.0000")
        formula_cell(ws, r, 5, f"=CHIINV(1-(1-B{r})/2,Deskriptif!$B$6-1)", "0.0000")
        formula_cell(ws, r, 6, f"=CHIINV((1-B{r})/2,Deskriptif!$B$6-1)", "0.0000")
        formula_cell(ws, r, 7, f"=TEXT((Deskriptif!$B$6-1)*{var_ref}/F{r},\"0.0000\")&\" ; \"&TEXT((Deskriptif!$B$6-1)*{var_ref}/E{r},\"0.0000\")", "General")
        ws.cell(r, 8, "[(n−1)s²/χ²atas ; (n−1)s²/χ²bawah]")
    # Use simple explicit formulas for mean interval numeric rows to avoid array formulas in LO.
    for r, source_r in zip(range(14, 18), range(6, 10)):
        ws.cell(r, 3, f"={('Deskriptif!$B$8' if ws.cell(r,1).value == '=\"X\"' else 'Deskriptif!$C$8')}")
    # Rewrite rows with literal variable labels and formulas.
    for r, (varname, conf, _, __, ___) in enumerate(interval_rows, 14):
        mean_ref = "Deskriptif!$B$8" if varname == "X" else "Deskriptif!$C$8"
        var_ref = "Deskriptif!$B$14" if varname == "X" else "Deskriptif!$C$14"
        se_row = 6 + interval_rows.index((varname, conf, _, __, ___))
        ws.cell(r, 1, varname)
        ws.cell(r, 3, f"={mean_ref}-F{se_row}")
        ws.cell(r, 4, f"={mean_ref}+F{se_row}")
        ws.cell(r, 3).number_format = ws.cell(r, 4).number_format = "0.0000"
    style_range(ws, 6, 9, 1, 8, True)
    style_range(ws, 14, 17, 1, 8, True)
    note(ws, 19, "Catatan asumsi: selang chi-kuadrat adalah selang nominal dan sensitif terhadap penyimpangan normalitas. Bootstrap persentil 20.000 ulangan tersedia pada keluaran Python sebagai pembanding, bukan dihitung ulang dalam formula spreadsheet.", 8)
    set_print_area(ws, 1, 19, 8)

    # 6. Mean tests
    ws = wb.create_sheet("Uji Mean")
    setup_sheet(ws, {"A": 15, "B": 12, "C": 14, "D": 16, "E": 18, "F": 18, "G": 48}, landscape=True)
    title(ws, "Pengujian Hipotesis Rata-rata", "Uji Student-t satu sampel terhadap μ₀ = 14 jam/minggu; tiga arah dan tiga tingkat kepercayaan.", 7)
    section(ws, 4, "Parameter dan statistik uji", 7)
    header_row(ws, 5, ["Parameter", "Nilai", "Formula spreadsheet", "Rumus matematis", "Substitusi aktual", "Hasil", "Interpretasi"])
    params = [
        ("μ₀", 14, "Input hipotetis", "μ₀", "14 jam/7 hari", "Tolok ukur, bukan standar akademik"),
        ("n", "=Deskriptif!$C$6", "=COUNT('Data Anonim'!C5:C112)", "n", "COUNT(Y)", "Jumlah observasi"),
        ("Rata-rata Y", "=Deskriptif!$C$8", "=SUM('Data Anonim'!C5:C112)/B7", "Ȳ = ΣY/n", "1690/108", "Rata-rata sampel"),
        ("SE Y", "=Deskriptif!$C$15/SQRT(B7)", "=B9", "SE = s/√n", "13,8269/√108", "Galat baku"),
        ("t hitung", "=(B8-B6)/B9", "=B10", "t = (Ȳ−μ₀)/SE", "(15,6481−14)/1,3305", "Statistik uji"),
    ]
    for r, item in enumerate(params, 6):
        ws.cell(r, 1, item[0])
        if isinstance(item[1], str) and item[1].startswith("="):
            formula_cell(ws, r, 2, item[1], "0.0000")
        else:
            ws.cell(r, 2, item[1])
        ws.cell(r, 3, "'" + item[2] if isinstance(item[2], str) and item[2].startswith("=") else item[2]); ws.cell(r, 4, item[3]); ws.cell(r, 5, item[4]); ws.cell(r, 6, item[5]); ws.cell(r, 7, item[5])
    section(ws, 13, "Sembilan kombinasi pengujian", 7)
    header_row(ws, 14, ["Arah", "Tingkat", "α", "Nilai-p", "Batas kritis", "Keputusan", "Hipotesis alternatif"])
    tests = [("Kiri", .90), ("Kiri", .95), ("Kiri", .99), ("Kanan", .90), ("Kanan", .95), ("Kanan", .99), ("Dua arah", .90), ("Dua arah", .95), ("Dua arah", .99)]
    for r, (direction, conf) in enumerate(tests, 15):
        ws.cell(r, 1, direction); ws.cell(r, 2, conf); formula_cell(ws, r, 3, f"=1-B{r}", "0.00%")
        if direction == "Kiri":
            p_formula = "=1-TDIST(ABS(B10),B7,1)"
            crit = f"=-TINV(2*C{r},B7)"
            alt = "μY < 14"
            decision = f'=IF(B10<E{r},"Tolak H0","Gagal menolak H0")'
        elif direction == "Kanan":
            p_formula = "=TDIST(ABS(B10),B7,1)"
            crit = f"=TINV(2*C{r},B7)"
            alt = "μY > 14"
            decision = f'=IF(B10>E{r},"Tolak H0","Gagal menolak H0")'
        else:
            p_formula = "=TDIST(ABS(B10),B7,2)"
            crit = f"=TINV(C{r},B7)"
            alt = "μY ≠ 14"
            decision = f'=IF(ABS(B10)>E{r},"Tolak H0","Gagal menolak H0")'
        formula_cell(ws, r, 4, p_formula, "0.0000")
        formula_cell(ws, r, 5, crit, "0.0000")
        formula_cell(ws, r, 6, decision, "General")
        ws.cell(r, 7, alt)
    style_range(ws, 6, 10, 1, 7, True); style_range(ws, 15, 23, 1, 7, True)
    note(ws, 25, "Keputusan formula: semua arah dan tingkat kepercayaan gagal menolak H₀. Nilai rata-rata sampel 15,6481 jam/7 hari di atas 14, tetapi bukti statistik belum cukup untuk menyimpulkan perbedaan populasi.", 7, PALE_GREEN)
    set_print_area(ws, 1, 25, 7)

    # 7. Groups and F
    ws = wb.create_sheet("Kelompok dan Uji F")
    setup_sheet(ws, {"A": 28, "B": 18, "C": 18, "D": 18, "E": 18, "F": 18, "G": 48}, landscape=True)
    title(ws, "Pembagian Kelompok dan Uji Perbandingan Variansi", "Batas kelompok ditetapkan oleh median X; variansi yang dibandingkan adalah Y.", 7)
    section(ws, 4, "Ringkasan kelompok", 7)
    header_row(ws, 5, ["Statistik Y", "Kelompok 1 (X ≤ median)", "Kelompok 2 (X > median)", "Formula", "Substitusi", "Hasil", "Interpretasi"])
    group_stats = [
        ("Median X", "=Deskriptif!$B$9", "=Deskriptif!$B$9", "MEDIAN(X)", "median X", "Batas logis yang ditetapkan sebelum uji"),
        ("Jumlah anggota", '=COUNTIF(\'Data Anonim\'!D5:D112,1)', '=COUNTIF(\'Data Anonim\'!D5:D112,2)', "COUNTIF(kelompok)", "59 dan 49", "59+49=108; kelompok tidak beririsan"),
        ("Rata-rata Y", '=AVERAGEIF(\'Data Anonim\'!D5:D112,1,\'Data Anonim\'!C5:C112)', '=AVERAGEIF(\'Data Anonim\'!D5:D112,2,\'Data Anonim\'!C5:C112)', "AVERAGEIF", "776/59 dan 914/49", "Perbedaan mean bersifat deskriptif"),
        ("Variansi Y", '=VAR.S(IF(\'Data Anonim\'!D5:D112=1,\'Data Anonim\'!C5:C112))', '=VAR.S(IF(\'Data Anonim\'!D5:D112=2,\'Data Anonim\'!C5:C112))', "Σ(Y−Ȳ)²/(n−1)", "154,5453 dan 222,5646", "Variansi kelompok 2 lebih besar secara deskriptif"),
    ]
    # Avoid array formulas for variance: use SUMIF and COUNTIF formula.
    for r, (label, f1, f2, form, sub, interp) in enumerate(group_stats, 6):
        ws.cell(r, 1, label)
        if label == "Variansi Y":
            f1 = "=(SUMIF('Data Anonim'!D5:D112,1,'Data Anonim'!F5:F112)-SUMIF('Data Anonim'!D5:D112,1,'Data Anonim'!C5:C112)^2/COUNTIF('Data Anonim'!D5:D112,1))/(COUNTIF('Data Anonim'!D5:D112,1)-1)"
            f2 = "=(SUMIF('Data Anonim'!D5:D112,2,'Data Anonim'!F5:F112)-SUMIF('Data Anonim'!D5:D112,2,'Data Anonim'!C5:C112)^2/COUNTIF('Data Anonim'!D5:D112,2))/(COUNTIF('Data Anonim'!D5:D112,2)-1)"
        formula_cell(ws, r, 2, f1, "0.0000"); formula_cell(ws, r, 3, f2, "0.0000")
        ws.cell(r, 4, form); ws.cell(r, 5, sub); ws.cell(r, 6, "Formula aktif"); ws.cell(r, 7, interp)
    section(ws, 12, "Uji F dua arah", 7)
    header_row(ws, 13, ["Parameter", "Nilai", "Formula spreadsheet", "Rumus matematis", "Substitusi aktual", "Hasil", "Keputusan / interpretasi"])
    frows = [
        ("F hitung", "=B9/C9", "s1²/s2²", "154,5453/222,5646", "0,6944", "Rasio variansi Y"),
        ("df pembilang", "=B7-1", "n1−1", "59−1", "58", "Derajat bebas"),
        ("df penyebut", "=C7-1", "n2−1", "49−1", "48", "Derajat bebas"),
        ("p-value dua arah", "=2*MIN(FDIST(B14,B15,B16),1-FDIST(B14,B15,B16))", "2 min(P(F≤f), P(F≥f))", "2 min(0,0921; 0,9079)", "0,1841", "Gagal menolak H0"),
        ("f kritis α=0,05 kanan", "=FINV(0.05,B15,B16)", "qF(0,95)", "F(58,48;0,95)", "1,5901", "Titik ekor kanan spesifikasi"),
        ("Batas bawah α=0,05", "=1/FINV(0.025,B16,B15)", "qF(0,025) = 1/qF terbalik", "1/F(48,58;0,975)", "0,5829", "Daerah penerimaan"),
        ("Batas atas α=0,05", "=FINV(0.025,B15,B16)", "qF(0,975)", "F(58,48;0,975)", "1,7401", "Daerah penerimaan"),
        ("f kritis α=0,01 kanan", "=FINV(0.01,B15,B16)", "qF(0,99)", "F(58,48;0,99)", "1,9343", "Titik ekor kanan spesifikasi"),
    ]
    for r, item in enumerate(frows, 14):
        ws.cell(r, 1, item[0]); formula_cell(ws, r, 2, item[1], "0.0000"); ws.cell(r, 3, "'" + item[2] if isinstance(item[2], str) and item[2].startswith("=") else item[2]); ws.cell(r, 4, item[3]); ws.cell(r, 5, item[4]); ws.cell(r, 6, item[5]); ws.cell(r, 7, "Gagal menolak H0 pada α=0,05 dan 0,01" if r == 17 else "")
    section(ws, 24, "Brown-Forsythe sebagai pembanding robust", 7)
    add_formula_help(ws, 25, "F Brown-Forsythe", "MS antar / MS dalam pada z=|Y−median kelompok|", "=(2-1)*((B7*(AVERAGE('Tabel Bantu'!J13:J121)-AVERAGE('Tabel Bantu'!O13:O121))^2)+(C7*(AVERAGE('Tabel Bantu'!K13:K121)-AVERAGE('Tabel Bantu'!O13:O121))^2))/(SUMIF('Data Anonim'!D5:D112,1,'Tabel Bantu'!J13:J121^2)+SUMIF('Data Anonim'!D5:D112,2,'Tabel Bantu'!K13:K121^2)-B7*AVERAGE('Tabel Bantu'!J13:J121)^2-C7*AVERAGE('Tabel Bantu'!K13:K121)^2)/(B7+C7-2)", "Hasil Python: F(1,106)=0,1914; p=0,6627")
    # Replace complex potentially invalid range arithmetic with direct formula based on sums of z and z².
    ws["C25"] = "=(B7*(AVERAGE('Tabel Bantu'!J13:J120)-AVERAGE('Tabel Bantu'!O13:O120))^2+C7*(AVERAGE('Tabel Bantu'!K13:K120)-AVERAGE('Tabel Bantu'!O13:O120))^2)/((SUMSQ('Tabel Bantu'!J13:J120)-SUM('Tabel Bantu'!J13:J120)^2/B7+SUMSQ('Tabel Bantu'!K13:K120)-SUM('Tabel Bantu'!K13:K120)^2/C7)/(B7+C7-2))"
    ws["C25"].number_format = "0.0000"
    ws["A26"] = "p-value Brown-Forsythe"; formula_cell(ws, 26, 3, "=FDIST(C25,1,B7+C7-2)", "0.0000"); ws["D26"] = "FDIST(F,1,106)"; ws["E26"] = "0,6627"; ws["F26"] = "Pembanding robust"; ws["G26"] = "Gagal menolak kesamaan variansi"
    style_range(ws, 6, 9, 1, 7, True); style_range(ws, 14, 21, 1, 7, True); style_range(ws, 25, 26, 1, 7, True)
    note(ws, 28, "Interpretasi: kelompok X>3 memiliki variansi Y lebih besar secara deskriptif, tetapi uji F dan Brown-Forsythe belum memberi bukti cukup bahwa variansi populasi berbeda.", 7, PALE_GREEN)
    set_print_area(ws, 1, 28, 7)

    # 8. Correlation and regression
    ws = wb.create_sheet("Korelasi dan Regresi")
    setup_sheet(ws, {"A": 29, "B": 19, "C": 20, "D": 20, "E": 19, "F": 52}, landscape=True)
    title(ws, "Korelasi Pearson dan Regresi Linier Sederhana", "Seluruh 108 pasangan digunakan; koefisien ditafsirkan sebagai asosiasi pada data observasional.", 6)
    section(ws, 4, "Jumlah dan komponen kuadrat terkoreksi", 6)
    header_row(ws, 5, ["Komponen", "Nilai formula", "Rumus spreadsheet", "Substitusi aktual", "Hasil Python", "Interpretasi"])
    components = [
        ("ΣX", "=SUM('Data Anonim'!B5:B112)", "SUM(X)", "845,5", infer["regression"]["sum_x"], "Jumlah X"),
        ("ΣY", "=SUM('Data Anonim'!C5:C112)", "SUM(Y)", "1690", infer["regression"]["sum_y"], "Jumlah Y"),
        ("ΣX²", "=SUM('Data Anonim'!E5:E112)", "SUM(X²)", "22223,25", infer["regression"]["sum_x2"], "Jumlah kuadrat X"),
        ("ΣY²", "=SUM('Data Anonim'!F5:F112)", "SUM(Y²)", "46902", infer["regression"]["sum_y2"], "Jumlah kuadrat Y"),
        ("ΣXY", "=SUM('Data Anonim'!G5:G112)", "SUM(XY)", "17936", infer["regression"]["sum_xy"], "Jumlah hasil kali"),
        ("Sxx", "=B7-B5^2/Deskriptif!$B$6", "ΣX²−(ΣX)²/n", "22223,25−845,5²/108", infer["regression"]["sxx"], "Variasi X terkoreksi"),
        ("Syy", "=B8-B6^2/Deskriptif!$B$6", "ΣY²−(ΣY)²/n", "46902−1690²/108", infer["regression"]["syy"], "Variasi Y terkoreksi"),
        ("Sxy", "=B9-B5*B6/Deskriptif!$B$6", "ΣXY−ΣXΣY/n", "17936−845,5×1690/108", infer["regression"]["sxy"], "Kovariasi terkoreksi"),
    ]
    for r, item in enumerate(components, 5):
        ws.cell(r, 1, item[0]); formula_cell(ws, r, 2, item[1], "0.0000"); ws.cell(r, 3, item[2]); ws.cell(r, 4, item[3]); ws.cell(r, 5, item[4]); ws.cell(r, 6, item[5])
    section(ws, 15, "Koefisien, kekuatan hubungan, dan galat model", 6)
    coeffs = [
        ("Konstanta a", "=Deskriptif!$C$8-B17*Deskriptif!$B$8", "Ȳ−bX̄", "15,6481−0,3016×7,8287", infer["regression"]["a"], "Taksiran Y saat X=0"),
        ("Kemiringan b", "=B12/B10", "Sxy/Sxx", "4705,4907/15604,0810", infer["regression"]["classical"]["b"], "Kenaikan taksiran Y per jam X"),
        ("Korelasi Pearson r", "=B12/SQRT(B10*B11)", "Sxy/√(SxxSyy)", "4705,4907/√(15604,0810×20456,6296)", infer["regression"]["r"], "Asosiasi linier positif lemah"),
        ("R kuadrat", "=B18^2", "r²", "0,2634²", infer["regression"]["classical"]["r2"], "Proporsi variasi Y yang dijelaskan garis"),
        ("SSE", "=B11-B17*B12", "Syy−bSxy", "20456,6296−0,3016×4705,4907", infer["regression"]["sse"], "Jumlah kuadrat residual"),
        ("SSR", "=B17*B12", "bSxy", "0,3016×4705,4907", infer["regression"]["ssr"], "Jumlah kuadrat regresi"),
        ("MSE", "=B20/(Deskriptif!$B$6-2)", "SSE/(n−2)", "19037,6647/106", infer["regression"]["mse"], "Kuadrat tengah residual"),
        ("SE(b) klasik", "=SQRT(B22/B10)", "√(MSE/Sxx)", "√(179,6006/15604,0810)", infer["regression"]["classical"]["se"], "Galat baku kemiringan"),
    ]
    for r, item in enumerate(coeffs, 16):
        ws.cell(r, 1, item[0]); formula_cell(ws, r, 2, item[1], "0.0000"); ws.cell(r, 3, item[2]); ws.cell(r, 4, item[3]); ws.cell(r, 5, item[4]); ws.cell(r, 6, item[5])
    style_range(ws, 5, 13, 1, 6, True); style_range(ws, 16, 23, 1, 6, True)
    note(ws, 25, "Model: Ŷ = a + bX. Hasil utama adalah Ŷ = 13,2874 + 0,3016X, r = 0,2634, dan R² = 0,0694. Hubungan ini bersifat asosiasi, bukan sebab-akibat.", 6, PALE_GREEN)
    set_print_area(ws, 1, 25, 6)

    # 9. Predictions
    ws = wb.create_sheet("Prediksi")
    setup_sheet(ws, {"A": 24, "B": 18, "C": 18, "D": 24, "E": 60}, landscape=False)
    title(ws, "Interpolasi dan Ekstrapolasi", "Prediksi menggunakan koefisien regresi dari seluruh 108 pasangan.", 5)
    header_row(ws, 4, ["Skenario", "X input", "Ŷ formula", "Klasifikasi", "Interpretasi"])
    predictions = [("Interpolasi", 14, "Nilai X berada dalam rentang teramati [0,84]."), ("Ekstrapolasi", 90, "Nilai X berada di luar rentang teramati; hasil hanya taksiran matematis model.")]
    for r, (label, x, interp) in enumerate(predictions, 5):
        ws.cell(r, 1, label); ws.cell(r, 2, x); formula_cell(ws, r, 3, f"='Korelasi dan Regresi'!$B$16+'Korelasi dan Regresi'!$B$17*B{r}", "0.0000")
        formula_cell(ws, r, 4, f'=IF(AND(B{r}>=MIN(\'Data Anonim\'!B5:B112),B{r}<=MAX(\'Data Anonim\'!B5:B112)),"Interpolasi","Ekstrapolasi")', "General")
        ws.cell(r, 5, interp)
    section(ws, 9, "Substitusi", 5)
    ws.cell(10, 1, "Rumus"); ws.cell(10, 2, "Ŷ = a + bX"); ws.cell(10, 3, "a dan b ditautkan ke Korelasi dan Regresi")
    ws.cell(11, 1, "X=14"); ws.cell(11, 2, "13,2874 + 0,3016×14"); ws.cell(11, 3, "17,5091 jam/7 hari")
    ws.cell(12, 1, "X=90"); ws.cell(12, 2, "13,2874 + 0,3016×90"); ws.cell(12, 3, "40,4273 jam/7 hari")
    style_range(ws, 5, 6, 1, 5, True); style_range(ws, 10, 12, 1, 3, True)
    note(ws, 14, "Ekstrapolasi tidak boleh diperlakukan sebagai hasil observasi atau bukti bahwa pola berlaku di luar rentang X=0 sampai 84 jam/7 hari.", 5)
    set_print_area(ws, 1, 14, 5)

    # 10. Regression t test
    ws = wb.create_sheet("Uji T Regresi")
    setup_sheet(ws, {"A": 26, "B": 19, "C": 20, "D": 20, "E": 19, "F": 56}, landscape=True)
    title(ws, "Uji-t Koefisien Regresi", "H₀: β₁ = 0 versus H₁: β₁ ≠ 0 pada tingkat kepercayaan 95%.", 6)
    section(ws, 4, "Uji klasik dari formula spreadsheet", 6)
    header_row(ws, 5, ["Parameter", "Nilai formula", "Rumus", "Substitusi", "Hasil Python", "Keputusan / interpretasi"])
    trows = [
        ("df", "=Deskriptif!$B$6-2", "n−2", "108−2", 106, "Derajat bebas"),
        ("t hitung klasik", "='Korelasi dan Regresi'!$B$17/'Korelasi dan Regresi'!$B$23", "b/SE(b)", "0,3016/0,1073", infer["regression"]["classical"]["t"], "Statistik uji"),
        ("p-value dua arah klasik", "=TDIST(ABS(B7),B6,2)", "2P(T≥|t|)", "2P(T≥2,8108)", infer["regression"]["classical"]["p_value"], "Tolak H₀ pada 5%"),
        ("t kritis 95%", "=TINV(0.05,B6)", "t(0,975;106)", "t(0,975;106)", infer["regression"]["critical"], "Batas keputusan"),
        ("Batas bawah CI b", "='Korelasi dan Regresi'!$B$17-B9*'Korelasi dan Regresi'!$B$23", "b−t*SE(b)", "0,3016−1,9826×0,1073", infer["regression"]["classical"]["ci"][0], "Selang kemiringan"),
        ("Batas atas CI b", "='Korelasi dan Regresi'!$B$17+B9*'Korelasi dan Regresi'!$B$23", "b+t*SE(b)", "0,3016+1,9826×0,1073", infer["regression"]["classical"]["ci"][1], "Selang kemiringan"),
    ]
    for r, item in enumerate(trows, 6):
        ws.cell(r, 1, item[0]); formula_cell(ws, r, 2, item[1], "0.0000"); ws.cell(r, 3, item[2]); ws.cell(r, 4, item[3]); ws.cell(r, 5, item[4]); ws.cell(r, 6, item[5])
    section(ws, 14, "Pembanding HC3 dan diagnostik", 6)
    rows_hc3 = [
        ("SE(b) HC3", infer["regression"]["hc3"]["se"], "Kovariansi HC3 dari residual dan leverage; dihitung pada analisis Python."),
        ("t HC3", infer["regression"]["hc3"]["t"], "b/SE_HC3(b)"),
        ("p-value HC3", infer["regression"]["hc3"]["p_value"], "Uji-t dengan galat baku HC3"),
        ("Breusch-Pagan/Koenker p", infer["diagnostics"]["bp_koenker"]["p_value"], "Indikasi heteroskedastisitas"),
        ("RESET HC3 p", infer["diagnostics"]["reset_hc3"]["p_value"], "Belum mendeteksi tambahan kuadrat/kubik"),
    ]
    header_row(ws, 15, ["Ukuran", "Nilai Python", "Rumus / catatan", "", "", "Interpretasi"])
    for r, (label, value, desc) in enumerate(rows_hc3, 16):
        ws.cell(r, 1, label); ws.cell(r, 2, value); ws.cell(r, 3, desc); ws.cell(r, 6, "Hasil HC3 tidak signifikan pada 5%" if label == "p-value HC3" else "")
    style_range(ws, 6, 11, 1, 6, True); style_range(ws, 16, 20, 1, 6, True)
    note(ws, 22, "Kesimpulan: uji klasik menolak H₀ (p=0,0059), tetapi HC3 gagal menolak H₀ (p=0,1128). Karena Breusch–Pagan/Koenker p=0,0131, signifikansi klasik ditafsirkan dengan hati-hati.", 6, PALE_GOLD)
    set_print_area(ws, 1, 22, 6)

    # 11. Cross validation
    ws = wb.create_sheet("Validasi Silang")
    setup_sheet(ws, {"A": 31, "B": 20, "C": 20, "D": 18, "E": 15, "F": 52}, landscape=True)
    title(ws, "Validasi Silang Spreadsheet dan Python", "Nilai spreadsheet berasal dari formula; nilai Python adalah referensi independen dari inferensi.json.", 6)
    section(ws, 4, "Toleransi numerik 1×10⁻⁴ (fungsi distribusi spreadsheet)", 6)
    header_row(ws, 5, ["Ukuran", "Spreadsheet", "Python", "Selisih absolut", "Status", "Sumber / catatan"])
    comparisons = [
        ("n", "=Deskriptif!B6", n, "inferensi.json n"),
        ("Mean X", "=Deskriptif!B8", infer["estimates"][0]["mean"], "inferensi.estimates X mean"),
        ("Mean Y", "=Deskriptif!C8", infer["estimates"][2]["mean"], "inferensi.estimates Y mean"),
        ("Variansi X", "=Deskriptif!B14", 145.83253288335064, "statistika_deskriptif.csv"),
        ("Variansi Y", "=Deskriptif!C14", 191.1834544825199, "statistika_deskriptif.csv"),
        ("t mean dua arah", "='Uji Mean'!B10", infer["mean_tests"][7]["statistic"], "inferensi.mean_tests"),
        ("p mean dua arah", "='Uji Mean'!D22", infer["mean_tests"][7]["p_value"], "inferensi.mean_tests"),
        ("F hitung", "='Kelompok dan Uji F'!B14", infer["variance_test"]["ratio"], "inferensi.variance_test"),
        ("p F dua arah", "='Kelompok dan Uji F'!B17", infer["variance_test"]["p_value"], "inferensi.variance_test"),
        ("Intercept a", "='Korelasi dan Regresi'!B16", infer["regression"]["a"], "inferensi.regression"),
        ("Slope b", "='Korelasi dan Regresi'!B17", infer["regression"]["classical"]["b"], "inferensi.regression.classical"),
        ("Pearson r", "='Korelasi dan Regresi'!B18", infer["regression"]["r"], "inferensi.regression"),
        ("R²", "='Korelasi dan Regresi'!B19", infer["regression"]["classical"]["r2"], "inferensi.regression.classical"),
        ("Prediksi X=14", "=Prediksi!C5", infer["regression"]["predictions"][0]["y_hat"], "inferensi.predictions"),
        ("Prediksi X=90", "=Prediksi!C6", infer["regression"]["predictions"][1]["y_hat"], "inferensi.predictions"),
        ("t slope klasik", "='Uji T Regresi'!B7", infer["regression"]["classical"]["t"], "inferensi.regression.classical"),
        ("p slope klasik", "='Uji T Regresi'!B8", infer["regression"]["classical"]["p_value"], "inferensi.regression.classical"),
    ]
    for r, (label, formula, pyvalue, source) in enumerate(comparisons, 6):
        ws.cell(r, 1, label); formula_cell(ws, r, 2, formula, "0.000000"); ws.cell(r, 3, pyvalue); formula_cell(ws, r, 4, f"=ABS(B{r}-C{r})", "0.000000"); formula_cell(ws, r, 5, f'=IF(D{r}<=1E-4,"LULUS","PERIKSA")', "General"); ws.cell(r, 6, source)
    style_range(ws, 6, 22, 1, 6, True)
    ws.conditional_formatting.add("E6:E22", CellIsRule(operator="equal", formula=['"LULUS"'], fill=PatternFill("solid", fgColor=PALE_GREEN)))
    ws.conditional_formatting.add("E6:E22", CellIsRule(operator="equal", formula=['"PERIKSA"'], fill=PatternFill("solid", fgColor=PALE_RED)))
    note(ws, 23, "Validasi tidak mengubah data atau metodologi. Nilai Python di sini adalah referensi audit; formula spreadsheet tetap menjadi sumber perhitungan pada lembar terkait.", 6, PALE_GREEN)
    set_print_area(ws, 1, 23, 6)

    # Global formatting and workbook metadata.
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                if cell.value is not None and cell.font == Font():
                    cell.font = Font(name="Aptos", size=9, color=INK)
        ws.sheet_view.zoomScale = 90
    return wb


if __name__ == "__main__":
    workbook = make_workbook()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(OUT_PATH)
    print(f"wrote {OUT_PATH}")
