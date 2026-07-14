#!/usr/bin/env python3
"""
build.py -- reduce the airport ledgers to the figures the story turns on.

Three ledgers, one summary: the cost curve (how far the budget moved), the capacity gap
(how far demand sits below what the terminal was built for), and the financing stack (what
the public can see versus what the authority did not disclose). Writes 02-data/airport_summary.csv.

    python 03-harness/build.py           # write airport_summary.csv
    python 03-harness/build.py --check   # recompute in memory and compare; write nothing

Deterministic and offline: reads only the committed CSVs.
"""
import argparse, csv, io, pathlib, sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ap = argparse.ArgumentParser()
ap.add_argument("--check", action="store_true")
ARGS = ap.parse_args()

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "02-data"

def rows(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def fnum(x):
    x = (x or "").strip()
    try:
        return float(x)
    except ValueError:
        return None

# --- cost curve ---
cost = rows("cost_revisions.csv")
budgets = [(r["date"], fnum(r["budget_billions"])) for r in cost if fnum(r["budget_billions"]) is not None]
original, final = budgets[0][1], budgets[-1][1]
# The escalation is 54.5%; the published story reports it as 54% (600/1100 floored). Match
# the published figure rather than round up to 55 and contradict the story of record.
esc_pct = int((final - original) / original * 100)
esc_millions = round((final - original) * 1000)

# --- capacity gap ---
cap = {r["metric"]: fnum(r["value_millions"]) for r in rows("capacity.csv")}
demand = cap["Current demand (2024)"]
lo, hi = cap["Designed capacity (low)"], cap["Designed capacity (high)"]
util_hi = round(demand / lo * 100, 1)   # utilization against the low design
util_lo = round(demand / hi * 100, 1)   # utilization against the high design
excess_lo = round((lo - demand) / demand * 100)  # excess capacity above demand
excess_hi = round((hi - demand) / demand * 100)

# --- financing (reconstructed from the audited 2024 ACFR) ---
fin = rows("financing.csv")
grants = sum(fnum(r["amount_millions"]) or 0 for r in fin if r["type"] in ("federal_grant", "state_grant"))
# The Modernization Program bond stack outstanding at year-end 2024 (Series 2021 + 2023).
mod_bonds = round(sum(fnum(r["amount_millions"]) or 0 for r in fin
                      if r["type"] == "revenue_bond" and ("2021" in r["source"] or "2023" in r["source"])), 2)
# Including the ~$410.5M issued April 2025.
all_bonds = round(sum(fnum(r["amount_millions"]) or 0 for r in fin if r["type"] == "revenue_bond"), 2)
ds = rows("debt_service.csv")
ds_total = next(fnum(r["total_debt_service_millions"]) for r in ds if r["period"] == "Total")
near = [fnum(r["total_debt_service_millions"]) for r in ds if r["period"] in ("2026", "2027", "2028", "2029")]
ds_near = f"{round(min(near))}-{round(max(near))}"

summary = [
    ("cost_original_billions", original, "Announced budget, Sept 2017"),
    ("cost_final_billions", final, "Final cost, April 2025"),
    ("cost_escalation_pct", esc_pct, "Percent over the original budget"),
    ("cost_escalation_millions", esc_millions, "Dollars over the original budget"),
    ("demand_2024_millions", demand, "Actual 2024 passengers"),
    ("design_capacity_millions", f"{lo}-{hi}", "Designed annual capacity"),
    ("utilization_pct_range", f"{util_lo}-{util_hi}", "2024 demand as a share of design capacity"),
    ("excess_capacity_pct_range", f"{excess_lo}-{excess_hi}", "Design capacity above current demand"),
    ("financing_grants_millions", grants, "Federal + state grants (the disclosed public money)"),
    ("modernization_bonds_outstanding_millions", mod_bonds, "Series 2021 + 2023 revenue bonds, per the 2024 ACFR (the total the authority did not give at the ribbon-cutting)"),
    ("all_terminal_bonds_incl_2025_millions", all_bonds, "Including the ~$410.5M issued April 2025"),
    ("debt_service_to_maturity_millions", ds_total, "Total principal + interest on the 2021 + 2023 bonds through 2056"),
    ("annual_debt_service_near_term_millions", ds_near, "Roughly this per year in 2026-2029"),
]

# Guardrails anchoring the showcase.
assert esc_pct == 54, f"cost escalation drifted from 54% (got {esc_pct}%)"
assert esc_millions == 600, f"cost escalation drifted from $600M (got ${esc_millions}M)"
assert 30 <= excess_lo and excess_hi <= 51, f"excess-capacity range drifted (got {excess_lo}-{excess_hi}%)"
assert 1240 <= mod_bonds <= 1255, f"Modernization bond total drifted from ~$1,247.7M (got ${mod_bonds}M)"
assert 2500 <= ds_total <= 2510, f"debt service to maturity drifted from ~$2,505M (got ${ds_total}M)"

def render():
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["metric", "value", "definition"])
    for k, v, d in summary:
        w.writerow([k, v, d])
    return buf.getvalue()

out = DATA / "airport_summary.csv"
if ARGS.check:
    committed = out.read_text(encoding="utf-8") if out.exists() else ""
    norm = lambda s: s.replace("\r\n", "\n").replace("\r", "\n")
    if norm(render()) != norm(committed):
        print("REPRODUCTION FAILED: recomputed summary differs from the committed airport_summary.csv")
        sys.exit(1)
    print(f"reproduced airport_summary.csv; cost +{esc_pct}% (${esc_millions}M); "
          f"2024 demand {demand}M vs design {lo}-{hi}M ({excess_lo}-{excess_hi}% excess); "
          f"Modernization bonds ${mod_bonds}M, debt service to maturity ${ds_total}M")
    sys.exit(0)

with open(out, "w", newline="", encoding="utf-8") as f:
    f.write(render())
print(f"wrote {out.name}")
print(f"  cost rose {esc_pct}% (${esc_millions}M) from ${original}B to ${final}B")
print(f"  2024 demand {demand}M against a {lo}-{hi}M design ({excess_lo}-{excess_hi}% excess capacity)")
print(f"  public grants ${grants}M; Modernization Program bonds ${mod_bonds}M (Series 2021+2023, per the 2024 ACFR)")
print(f"  debt service to maturity ${ds_total}M through 2056; roughly ${ds_near}M/year near-term")
