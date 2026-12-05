#!/usr/bin/env python3
"""Decision table across finalists/benchmarks on red-team-corrected, harmonised inputs.

For each option it evaluates two hiring policies (the analyst's hired-seller schedule vs. no hired sellers) and reports the
better one by 10-year cumulative SDE, because the template otherwise forces hires that destroy value (RT1/RT3 finding).
Writes deliverables/08_FINANCIAL_MODELS/Atlas60M_Decision_Table.{xlsx,csv,json}.
"""
import json, os, glob, copy, csv, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_model import simulate, val
from scenarios import corrections, corrected, fulltime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "deliverables", "08_FINANCIAL_MODELS")


def nohires(spec):
    s = copy.deepcopy(spec)
    for y in range(1, 11):
        s["params"][f"reps_y{y}"] = {"p": 0, "b": 0, "o": 0}
    return s


def summ(spec, sc):
    r = simulate(spec, sc)
    y = lambda n, k: sum(x[k] for x in r if x["yr"] == n)
    ev = float(val(spec, "ev_multiple", sc))
    return dict(sde_y1=y(1, "sde"), sde_y3=y(3, "sde"), sde_y5=y(5, "sde"), sde_y10=y(10, "sde"),
                ebitda_after_wage_y5=y(5, "ebitda_mw"), ebitda_after_wage_y10=y(10, "ebitda_mw"),
                cum_sde_10y=sum(x["sde"] for x in r), min_cum_cash=min(x["cum"] for x in r),
                ev_y10=max(0, y(10, "ebitda_mw")) * ev,
                month_sde_5k=next((x["m"] for x in r if x["sde"] >= 5000), None),
                month_sde_10k=next((x["m"] for x in r if x["sde"] >= 10000), None),
                active_end=r[-1]["active"])


rows = []
for p in sorted(glob.glob(os.path.join(ROOT, "research", "deep_dives", "*", "model_spec.json"))):
    fid = p.split(os.sep)[-2]
    spec = json.load(open(p))
    cs, _ = corrected(spec, corrections.get(fid, {}), fid)
    for label, sp in (("student (corrected base)", cs), ("full-time from year 2 (corrected)", fulltime(cs))):
        a, b = summ(sp, "b"), summ(nohires(sp), "b")
        best, pol = (a, "analyst hire schedule") if a["cum_sde_10y"] >= b["cum_sde_10y"] else (b, "no hired sellers")
        pes = summ(nohires(sp), "p") if pol == "no hired sellers" else summ(sp, "p")
        opt = summ(sp, "o")
        rows.append(dict(id=fid, name=spec.get("name", "")[:90], founder_case=label, hiring_policy=pol, **best,
                         pess_sde_y3=pes["sde_y3"], pess_min_cash=pes["min_cum_cash"], opt_sde_y3=opt["sde_y3"],
                         opt_sde_y10=opt["sde_y10"]))
cols = list(rows[0].keys())
with open(os.path.join(OUT, "Atlas60M_Decision_Table.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader()
    for r in rows:
        w.writerow({k: (round(v) if isinstance(v, float) else v) for k, v in r.items()})
json.dump(rows, open(os.path.join(OUT, "Atlas60M_Decision_Table.json"), "w"), indent=1)
wb = Workbook(); ws = wb.active; ws.title = "Decision_Table"
ws.append(cols)
for c in ws[1]:
    c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F3864"); c.alignment = Alignment(wrap_text=True)
for r in rows:
    ws.append([round(v) if isinstance(v, float) else v for v in r.values()])
ws.freeze_panes = "D2"; ws.auto_filter.ref = ws.dimensions
ws.column_dimensions["B"].width = 50; ws.column_dimensions["C"].width = 30; ws.column_dimensions["D"].width = 22
n = wb.create_sheet("Read_Me")
for line in ["Base case on red-team-corrected and harmonised inputs (see 08 README). Two founder cases: stays premed (student) and",
             "full-time from year 2. For each, the better of two hiring policies by 10-year cumulative SDE is shown.",
             "SDE = owner earnings before paying the founder. ebitda_after_wage charges the founder's selling and delivery time",
             "at a market wage. ev_y10 = max(0, year-10 EBITDA after wage) x the analyst's EV multiple (no debt deducted).",
             "Pessimistic/optimistic columns use the same founder case. Values are model outputs on E-graded drivers."]:
    n.append([line])
wb.save(os.path.join(OUT, "Atlas60M_Decision_Table.xlsx"))
for r in rows:
    print(f"{r['id']:<4} {r['founder_case'][:12]:<12} {r['hiring_policy'][:9]:<9} y1 {r['sde_y1']/1e3:6.0f}k y3 {r['sde_y3']/1e3:6.0f}k y5 {r['sde_y5']/1e3:6.0f}k "
          f"y10 {r['sde_y10']/1e3:6.0f}k cum10 {r['cum_sde_10y']/1e3:6.0f}k aw10 {r['ebitda_after_wage_y10']/1e3:6.0f}k minC {r['min_cum_cash']/1e3:5.0f}k "
          f"$5k@{r['month_sde_5k']} p3 {r['pess_sde_y3']/1e3:5.0f}k o3 {r['opt_sde_y3']/1e3:5.0f}k")
