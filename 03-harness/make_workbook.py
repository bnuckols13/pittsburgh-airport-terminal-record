#!/usr/bin/env python3
"""
make_workbook.py -- build the OTB-house-style .xlsx from the committed CSVs.

    python 03-harness/make_workbook.py

Start here / one tab per ledger / Sources. The workbook is derived; regenerate it, never
hand-edit. Needs openpyxl (pip install openpyxl).
"""
import csv, json, pathlib, sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill
    from openpyxl.utils import get_column_letter
except ImportError:
    print("openpyxl not installed; skipped the workbook. pip install openpyxl, then re-run.")
    sys.exit(0)

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "02-data"
ARCH = ROOT / "01-sources-archive"
OUT = ROOT / "spreadsheet" / "Pittsburgh-Airport-Terminal-Record.xlsx"
OUT.parent.mkdir(exist_ok=True)

HEAD = Font(bold=True, color="FFFFFF")
HEADFILL = PatternFill("solid", fgColor="1C5CAB")
TITLE = Font(bold=True, size=14)

def read(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.reader(f))

wb = Workbook()

# Start here
ws = wb.active
ws.title = "Start here"
ws["A1"] = "Pittsburgh Airport Terminal Record"; ws["A1"].font = TITLE
lines = [
    "",
    "Companion data to \"Pittsburgh Airport cuts ribbon on $1.75 billion terminal\"",
    "Brian Nuckols, West Hills Gazette, Oct. 11, 2025.",
    "",
    "The finding: a $1.7B terminal (budget up 54% / ~$600M), designed for 13-15M passengers",
    "while 2024 demand was 9.95M, financed by ~$1.66B in airport revenue bonds whose $2.5B",
    "lifetime debt service the Authority did not disclose at the ribbon-cutting but its audited",
    "2024 financial report does.",
    "",
    "Every figure traces to an archived, SHA-256-hashed source (see the Sources tab and",
    "01-sources-archive/). Reproduce with: python 03-harness/check.py",
    "Data is CC BY 4.0. Figures marked 'authority_claim' are the Authority's own numbers.",
]
for i, t in enumerate(lines, start=2):
    ws[f"A{i}"] = t
ws.column_dimensions["A"].width = 92

TABS = [
    ("Cost", "cost_revisions.csv"),
    ("Passengers", "passengers.csv"),
    ("Capacity", "capacity.csv"),
    ("Financing", "financing.csv"),
    ("Debt service", "debt_service.csv"),
    ("Summary", "airport_summary.csv"),
]
for title, fname in TABS:
    if not (DATA / fname).exists():
        continue
    ws = wb.create_sheet(title)
    for r, row in enumerate(read(fname), start=1):
        for c, val in enumerate(row, start=1):
            cell = ws.cell(row=r, column=c, value=val)
            if r == 1:
                cell.font = HEAD; cell.fill = HEADFILL
    for c in range(1, (ws.max_column or 1) + 1):
        width = max((len(str(ws.cell(row=r, column=c).value or "")) for r in range(1, ws.max_row + 1)), default=10)
        ws.column_dimensions[get_column_letter(c)].width = min(max(width + 2, 10), 60)
    ws.freeze_panes = "A2"

# Sources tab
ws = wb.create_sheet("Sources")
cfg = json.loads((ARCH / "sources.json").read_text(encoding="utf-8"))
ws.append(["id", "title", "publisher", "url", "archived_path", "supports"])
for c in range(1, 7):
    ws.cell(row=1, column=c).font = HEAD; ws.cell(row=1, column=c).fill = HEADFILL
for s in cfg["sources"]:
    ws.append([s["id"], s.get("title", ""), s.get("publisher", ""), s["url"], s["path"], s.get("supports", "")])
for c, w in zip("ABCDEF", (26, 46, 34, 50, 26, 60)):
    ws.column_dimensions[c].width = w
ws.freeze_panes = "A2"

wb.save(OUT)
print(f"wrote {OUT.relative_to(ROOT)}  ({len(wb.sheetnames)} tabs: {', '.join(wb.sheetnames)})")
