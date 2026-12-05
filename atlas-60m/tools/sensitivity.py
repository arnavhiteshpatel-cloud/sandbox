#!/usr/bin/env python3
"""One-at-a-time driver sensitivity on the corrected student base case (better hiring policy per decision_table).
Writes deliverables/08_FINANCIAL_MODELS/Atlas60M_Sensitivity.{csv,xlsx}."""
import json, os, glob, copy, csv, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_model import simulate
from scenarios import corrections, corrected
from decision_table import nohires  # noqa  (decision_table runs on import; acceptable, it is idempotent)
from openpyxl import Workbook
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "deliverables", "08_FINANCIAL_MODELS")
pol = {r["id"]: r["hiring_policy"] for r in json.load(open(os.path.join(OUT, "Atlas60M_Decision_Table.json"))) if r["founder_case"].startswith("student")}
FLEX = [("new_cust_per_seller_month", 0.5, "close rate x0.5"), ("new_cust_per_seller_month", 1.5, "close rate x1.5"),
        ("monthly_churn", 2.0, "churn x2"), ("monthly_churn", 0.5, "churn x0.5"),
        ("recurring_rev_per_cust_month", 0.8, "recurring price x0.8"), ("one_time_rev_per_new_cust", 0.8, "one-time price x0.8"),
        ("founder_eff_y2p", 0.67, "founder selling y2+ x0.67 (~0.2 FTE)"), ("founder_eff_y2p", 2.67, "founder full-time y2+ (0.8 FTE)"),
        ("variable_cost_pct", 1.2, "variable cost x1.2"), ("launch_lag_months", 2.0, "launch lag x2")]
def run(spec):
    r = simulate(spec, "b"); y = lambda n: sum(x["sde"] for x in r if x["yr"] == n)
    return y(3), y(10), sum(x["sde"] for x in r)
rows = []
for p in sorted(glob.glob(os.path.join(ROOT, "research", "deep_dives", "*", "model_spec.json"))):
    fid = p.split(os.sep)[-2]
    if fid not in pol:
        continue
    cs, _ = corrected(json.load(open(p)), corrections.get(fid, {}), fid)
    if pol[fid] == "no hired sellers":
        cs = nohires(cs)
    b3, b10, bc = run(cs)
    rows.append(dict(id=fid, driver="BASE", y3=b3, y10=b10, cum10=bc, d_y3=0, d_y10=0))
    for k, m, lab in FLEX:
        s = copy.deepcopy(cs); v = s["params"][k]["b"]
        if not isinstance(v, (int, float)) or v == 0:
            continue
        s["params"][k]["b"] = min(v * m, 0.95) if k == "founder_eff_y2p" else v * m
        y3, y10, c = run(s)
        rows.append(dict(id=fid, driver=lab, y3=y3, y10=y10, cum10=c, d_y3=y3 - b3, d_y10=y10 - b10))
with open(os.path.join(OUT, "Atlas60M_Sensitivity.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); [w.writerow({k: (round(v) if isinstance(v, float) else v) for k, v in r.items()}) for r in rows]
wb = Workbook(); ws = wb.active; ws.title = "Sensitivity"; ws.append(list(rows[0]))
[ws.append([round(v) if isinstance(v, float) else v for v in r.values()]) for r in rows]
rd = wb.create_sheet("Read_Me")
for l in ["One-at-a-time flex of the corrected student BASE case (red-team corrected + harmonised; better hiring policy).",
          "y3/y10 = SDE in year 3/10; cum10 = 10-year cumulative SDE; d_* = change vs BASE. Model outputs on E-graded drivers."]:
    rd.append([l])
wb.save(os.path.join(OUT, "Atlas60M_Sensitivity.xlsx"))
for fid in dict.fromkeys(r["id"] for r in rows):
    rr = [r for r in rows if r["id"] == fid]
    print(fid, " | ".join(f"{r['driver'][:18]} {r['y3']/1e3:.0f}/{r['y10']/1e3:.0f}" for r in rr))
