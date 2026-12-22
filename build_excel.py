import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference

raw = pd.read_csv(r"d:\Swiggy\survey_raw.csv")
clean = pd.read_csv(r"d:\Swiggy\survey_clean.csv")

wb = openpyxl.Workbook()

# Swiggy Brand Palette
OR_FILL = PatternFill("solid", fgColor="FF5200")
SOFT_OR = PatternFill("solid", fgColor="FFF4EE")
DARK_FILL = PatternFill("solid", fgColor="1F2433")
ZEBRA = PatternFill("solid", fgColor="FAF8F6")
GREEN_FILL = PatternFill("solid", fgColor="E8F7F0")
RED_FILL = PatternFill("solid", fgColor="FEECEE")
WHITE_FILL = PatternFill("solid", fgColor="FFFFFF")

F_TITLE = Font(name="Calibri", size=18, bold=True, color="FFFFFF")
F_SUB = Font(name="Calibri", size=10, italic=True, color="FFD4BF")
F_SEC = Font(name="Calibri", size=12, bold=True, color="FF5200")
F_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
F_BODY = Font(name="Calibri", size=10, color="1F2433")
F_BOLD = Font(name="Calibri", size=10, bold=True, color="1F2433")
F_KPI = Font(name="Calibri", size=20, bold=True, color="FF5200")
F_KPI_LBL = Font(name="Calibri", size=9, bold=True, color="686B78")

thin = Side(border_style="thin", color="EAE6E3")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)

# --------------------------------------------------------------------------
# TAB 1: Summary & Calculations (100% live Excel formulas!)
# --------------------------------------------------------------------------
ws = wb.active
ws.title = "Summary & Calculations"
ws.views.sheetView[0].showGridLines = True

# Title Banner
ws.merge_cells("A1:G1")
ws["A1"] = "Swiggy Campus Kitchen — IIT Gandhinagar Survey Analysis (N = 53)"
ws["A1"].font = F_TITLE
ws["A1"].fill = DARK_FILL
ws["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws.row_dimensions[1].height = 38

ws.merge_cells("A2:G2")
ws["A2"] = "Food for Thought 2.0  |  Pincode 382355  |  22 Dec 2026  |  All summary numbers are LIVE formulas linked to Clean_Data"
ws["A2"].font = F_SUB
ws["A2"].fill = DARK_FILL
ws["A2"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws.row_dimensions[2].height = 20

N_ROWS = len(clean) + 1  # row 2 .. 54

# KPI Strip (Row 4-5)
kpis = [
    ("A", "TOTAL RESPONSES", f"=COUNTA(Clean_Data!B2:B{N_ROWS})", "0"),
    ("B", "CORE OCCASION (YES)", f'=COUNTIF(Clean_Data!B2:B{N_ROWS},"Yes")', "0"),
    ("C", "OCCASION %", "=B5/A5", "0.0%"),
    ("D", "MEDIAN SPEND (₹)", f"=MEDIAN(Clean_Data!I2:I{N_ROWS})", "₹#,##0.0"),
    ("E", "MEAN SPEND (₹)", f"=AVERAGE(Clean_Data!I2:I{N_ROWS})", "₹#,##0.0"),
    ("F", "TOP-2 INTENT (4–5)", f'=COUNTIF(Clean_Data!E2:E{N_ROWS},">=4")/A5', "0.0%"),
    ("G", "SWIGGY DISP. %", f'=COUNTIF(Clean_Data!F2:F{N_ROWS},"Ordered a full meal on Swiggy/Zomato")/A5', "0.0%"),
]
ws.row_dimensions[4].height = 18
ws.row_dimensions[5].height = 34
for col, lbl, formula, numfmt in kpis:
    c_lbl = ws[f"{col}4"]
    c_val = ws[f"{col}5"]
    c_lbl.value = lbl
    c_lbl.font = F_KPI_LBL
    c_lbl.fill = SOFT_OR
    c_lbl.alignment = Alignment(horizontal="center", vertical="center")
    c_lbl.border = BORDER
    c_val.value = formula
    c_val.font = F_KPI
    c_val.fill = SOFT_OR
    c_val.number_format = numfmt
    c_val.alignment = Alignment(horizontal="center", vertical="center")
    c_val.border = BORDER

def write_section_table(start_row, title, headers, rows_data, total_row=None):
    ws.cell(row=start_row, column=1, value=title).font = F_SEC
    ws.row_dimensions[start_row].height = 22
    hr = start_row + 1
    ws.row_dimensions[hr].height = 22
    for c_idx, h in enumerate(headers, 1):
        cell = ws.cell(row=hr, column=c_idx, value=h)
        cell.font = F_HDR
        cell.fill = OR_FILL
        cell.alignment = Alignment(horizontal="left" if c_idx == 1 else "right", vertical="center")
        cell.border = BORDER
    for r_off, r_vals in enumerate(rows_data, 1):
        rr = hr + r_off
        ws.row_dimensions[rr].height = 19
        for c_idx, (val, fmt) in enumerate(r_vals, 1):
            cell = ws.cell(row=rr, column=c_idx, value=val)
            cell.font = F_BODY
            cell.fill = ZEBRA if r_off % 2 == 0 else WHITE_FILL
            cell.border = BORDER
            cell.alignment = Alignment(horizontal="left" if c_idx == 1 else "right", vertical="center")
            if fmt:
                cell.number_format = fmt
    end_r = hr + len(rows_data)
    if total_row:
        tr = end_r + 1
        ws.row_dimensions[tr].height = 20
        for c_idx, (val, fmt) in enumerate(total_row, 1):
            cell = ws.cell(row=tr, column=c_idx, value=val)
            cell.font = F_BOLD
            cell.fill = SOFT_OR
            cell.border = BORDER
            cell.alignment = Alignment(horizontal="left" if c_idx == 1 else "right", vertical="center")
            if fmt:
                cell.number_format = fmt
        return tr
    return end_r

# Table 1: Q4 Alternatives among "Yes" respondents (A + B + C)
r = write_section_table(
    7, "1. What 45 Affected Students Did Instead (Q3 = Yes)",
    ["Action Taken", "Count", "% of Yes (45)"],
    [
        [("Bought side only", None), (f'=COUNTIFS(Clean_Data!B2:B{N_ROWS},"Yes",Clean_Data!M2:M{N_ROWS},"Bought side only")', "0"), ("=B9/$B$5", "0.0%")],
        [("Bought full meal", None), (f'=COUNTIFS(Clean_Data!B2:B{N_ROWS},"Yes",Clean_Data!M2:M{N_ROWS},"Bought full meal")', "0"), ("=B10/$B$5", "0.0%")],
        [("Made do / skipped", None), (f'=COUNTIFS(Clean_Data!B2:B{N_ROWS},"Yes",Clean_Data!M2:M{N_ROWS},"Made do / skipped")', "0"), ("=B11/$B$5", "0.0%")],
        [("N/A (skip-logic mismatch)", None), (f'=COUNTIFS(Clean_Data!B2:B{N_ROWS},"Yes",Clean_Data!M2:M{N_ROWS},"N/A")', "0"), ("=B12/$B$5", "0.0%")],
    ],
    total_row=[("Total (Yes)", None), ("=SUM(B9:B12)", "0"), ("=SUM(C9:C12)", "0.0%")]
)

# Table 2: Barriers (Q8)
r2 = write_section_table(
    15, "2. Top Barriers to Adoption (N = 53)",
    ["Barrier Category", "Count", "% of N"],
    [
        [("3 PM cutoff too early", None), (f'=COUNTIF(Clean_Data!L2:L{N_ROWS},"3 PM cutoff too early")', "0"), ("=B17/$A$5", "0.0%")],
        [("Pickup walk / timing", None), (f'=COUNTIF(Clean_Data!L2:L{N_ROWS},"Pickup walk / timing")', "0"), ("=B18/$A$5", "0.0%")],
        [("Price too high", None), (f'=COUNTIF(Clean_Data!L2:L{N_ROWS},"Price too high")', "0"), ("=B19/$A$5", "0.0%")],
        [("Prefer full meal", None), (f'=COUNTIF(Clean_Data!L2:L{N_ROWS},"Prefer full meal")', "0"), ("=B20/$A$5", "0.0%")],
        [("Mess / canteen fine", None), (f'=COUNTIF(Clean_Data!L2:L{N_ROWS},"Mess / canteen fine")', "0"), ("=B21/$A$5", "0.0%")],
        [("Speed & packaging quality", None), (f'=COUNTIF(Clean_Data!L2:L{N_ROWS},"Speed & packaging quality")', "0"), ("=B22/$A$5", "0.0%")],
    ],
    total_row=[("Total", None), ("=SUM(B17:B22)", "0"), ("=SUM(C17:C22)", "0.0%")]
)

# Table 3: Counterfactual (Displacement)
r3 = write_section_table(
    25, "3. Counterfactual — What They Would Do Otherwise (N = 53)",
    ["Alternative", "Count", "% of N"],
    [
        [("Eaten only the mess food", None), (f'=COUNTIF(Clean_Data!F2:F{N_ROWS},"Eaten only the mess food")', "0"), ("=B27/$A$5", "0.0%")],
        [("Bought from the campus canteen", None), (f'=COUNTIF(Clean_Data!F2:F{N_ROWS},"Bought from the campus canteen")', "0"), ("=B28/$A$5", "0.0%")],
        [("Ordered a full meal on Swiggy/Zomato", None), (f'=COUNTIF(Clean_Data!F2:F{N_ROWS},"Ordered a full meal on Swiggy/Zomato")', "0"), ("=B29/$A$5", "0.0%")],
        [("Skipped dinner / eaten snacks", None), (f'=COUNTIF(Clean_Data!F2:F{N_ROWS},"Skipped dinner / eaten snacks")', "0"), ("=B30/$A$5", "0.0%")],
    ],
    total_row=[("Total", None), ("=SUM(B27:B30)", "0"), ("=SUM(C27:C30)", "0.0%")]
)

# Table 4: Pre-Book Likelihood (1–5) & WTP Anomaly Check
write_section_table(
    33, "4. Likelihood (1–5) & WTP Anomaly Check",
    ["Score / Cohort", "Count", "Median Max WTP (₹)"],
    [
        [("Score 1 (Low)", None), (f'=COUNTIF(Clean_Data!E2:E{N_ROWS},1)', "0"), ("", None)],
        [("Score 2", None), (f'=COUNTIF(Clean_Data!E2:E{N_ROWS},2)', "0"), ("", None)],
        [("Score 3 (Neutral)", None), (f'=COUNTIF(Clean_Data!E2:E{N_ROWS},3)', "0"), ("", None)],
        [("Score 4", None), (f'=COUNTIF(Clean_Data!E2:E{N_ROWS},4)', "0"), ("", None)],
        [("Score 5 (High)", None), (f'=COUNTIF(Clean_Data!E2:E{N_ROWS},5)', "0"), ("", None)],
        [("Mean Score (1–5)", None), (f'=AVERAGE(Clean_Data!E2:E{N_ROWS})', "0.00"), ("", None)],
        [("All Respondents Max WTP (Median)", None), (f'=COUNT(Clean_Data!K2:K{N_ROWS})', "0"), (f'=MEDIAN(Clean_Data!K2:K{N_ROWS})', "₹#,##0.0")],
    ]
)

# Table 5: IIT Gandhinagar 3,200-Student Profit Guesstimate (Right Side!)
ws.cell(row=7, column=4, value="5. IIT Gandhinagar Profit Guesstimate (3,200 Students)").font = F_SEC
gs_hdrs = ["Metric", "Cons. (10%)", "Base (20%)", "Bull (30%)"]
for i, h in enumerate(gs_hdrs):
    c = ws.cell(row=8, column=4 + i, value=h)
    c.font = F_HDR
    c.fill = DARK_FILL
    c.alignment = Alignment(horizontal="left" if i == 0 else "right", vertical="center")
    c.border = BORDER

gs_rows = [
    ("Campus Students", 3200, 3200, 3200, "#,##0"),
    ("Interested Pool (× Q3% × Q6%)", "=ROUND(E9*$C$5*$F$5,0)", "=ROUND(F9*$C$5*$F$5,0)", "=ROUND(G9*$C$5*$F$5,0)", "#,##0"),
    ("Orders / Night", "=ROUND(E10*0.1,0)", "=ROUND(F10*0.2,0)", "=ROUND(G10*0.3,0)", "#,##0"),
    ("Trips / Night (cap 60)", "=ROUNDUP(E11/60,0)", "=ROUNDUP(F11/60,0)", "=ROUNDUP(G11/60,0)", "0"),
    ("Restaurant Profit / Mo (₹12/ea × 24)", "=E11*12*24", "=F11*12*24", "=G11*12*24", "₹#,##0"),
    ("Swiggy Pre-Disp. @ ₹59 / Mo", "=((59-47-3)*E11-180*E12-120)*24", "=((59-47-3)*F11-180*F12-120)*24", "=((59-47-3)*G11-180*G12-120)*24", "₹#,##0"),
    ("Swiggy Post-Disp. @ ₹59 / Mo", "=E14-ROUND(E11*$G$5,0)*20*24", "=F14-ROUND(F11*$G$5,0)*20*24", "=G14-ROUND(G11*$G$5,0)*20*24", "₹#,##0"),
    ("Swiggy Pre-Disp. @ ₹69★ / Mo", "=((69-47-3)*E11-180*E12-120)*24", "=((69-47-3)*F11-180*F12-120)*24", "=((69-47-3)*G11-180*G12-120)*24", "₹#,##0"),
    ("Swiggy Post-Disp. @ ₹69★ / Mo", "=E16-ROUND(E11*$G$5,0)*20*24", "=F16-ROUND(F11*$G$5,0)*20*24", "=G16-ROUND(G11*$G$5,0)*20*24", "₹#,##0"),
]
for idx, (lbl, c1, c2, c3, fmt) in enumerate(gs_rows):
    rr = 9 + idx
    vals = [lbl, c1, c2, c3]
    for ci, v in enumerate(vals):
        cell = ws.cell(row=rr, column=4 + ci, value=v)
        cell.font = F_BOLD if idx in (7, 8) else F_BODY
        cell.fill = GREEN_FILL if idx == 8 else (SOFT_OR if idx == 7 else (ZEBRA if idx % 2 == 1 else WHITE_FILL))
        cell.border = BORDER
        cell.alignment = Alignment(horizontal="left" if ci == 0 else "right", vertical="center")
        if ci > 0:
            cell.number_format = fmt

# Embedded Barriers Bar Chart on Summary Tab
ch = BarChart()
ch.type = "bar"
ch.title = "Top Barriers to Adoption (N = 53)"
ch.y_axis.title = None
ch.x_axis.title = "Students"
data_ref = Reference(ws, min_col=2, min_row=16, max_row=22)
cats_ref = Reference(ws, min_col=1, min_row=17, max_row=22)
ch.add_data(data_ref, titles_from_data=True)
ch.set_categories(cats_ref)
ch.series[0].graphicalProperties.solidFill = "FF5200"
ch.legend = None
ch.width = 16.5
ch.height = 9.0
ws.add_chart(ch, "D20")

# Column widths for Summary
widths = {"A": 38, "B": 15, "C": 18, "D": 32, "E": 15, "F": 15, "G": 15}
for col, w in widths.items():
    ws.column_dimensions[col].width = w

# --------------------------------------------------------------------------
# TAB 2: Clean_Data (All 53 cleaned records)
# --------------------------------------------------------------------------
ws_c = wb.create_sheet("Clean_Data")
clean_cols = list(clean.columns)
for ci, cname in enumerate(clean_cols, 1):
    cell = ws_c.cell(row=1, column=ci, value=cname)
    cell.font = F_HDR
    cell.fill = OR_FILL
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border = BORDER
ws_c.row_dimensions[1].height = 28

for ri, row in enumerate(clean.itertuples(index=False), 2):
    for ci, val in enumerate(row, 1):
        v = None if pd.isna(val) else val
        cell = ws_c.cell(row=ri, column=ci, value=v)
        cell.font = F_BODY
        cell.fill = ZEBRA if ri % 2 == 0 else WHITE_FILL
        cell.border = BORDER
        if clean_cols[ci - 1] in ("spend_inr", "max_wtp_inr") and v is not None:
            cell.number_format = "₹#,##0.0"

ws_c.freeze_panes = "A2"
ws_c.auto_filter.ref = f"A1:{get_column_letter(len(clean_cols))}{len(clean)+1}"
for ci, cname in enumerate(clean_cols, 1):
    ws_c.column_dimensions[get_column_letter(ci)].width = max(14, min(32, len(cname) + 8))

# --------------------------------------------------------------------------
# TAB 3: Raw_Responses (Unmodified Google Form responses)
# --------------------------------------------------------------------------
ws_r = wb.create_sheet("Raw_Responses")
for ci, cname in enumerate(raw.columns, 1):
    cell = ws_r.cell(row=1, column=ci, value=cname)
    cell.font = F_HDR
    cell.fill = DARK_FILL
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border = BORDER
ws_r.row_dimensions[1].height = 36

for ri, row in enumerate(raw.itertuples(index=False), 2):
    for ci, val in enumerate(row, 1):
        v = None if pd.isna(val) else val
        cell = ws_r.cell(row=ri, column=ci, value=v)
        cell.font = F_BODY
        cell.fill = ZEBRA if ri % 2 == 0 else WHITE_FILL
        cell.border = BORDER

ws_r.freeze_panes = "A2"
ws_r.auto_filter.ref = f"A1:{get_column_letter(len(raw.columns))}{len(raw)+1}"
for ci in range(1, len(raw.columns) + 1):
    ws_r.column_dimensions[get_column_letter(ci)].width = 28

OUT = r"d:\Swiggy\IITGN_Survey_Results.xlsx"
wb.save(OUT)
print("Saved:", OUT, "Sheets:", wb.sheetnames, "Clean cols:", clean_cols)
