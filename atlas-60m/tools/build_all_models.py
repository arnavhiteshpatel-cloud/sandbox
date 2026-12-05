#!/usr/bin/env python3
"""Build and verify one driver-based model per finalist/benchmark, plus a comparison workbook.

For each research/deep_dives/<ID>/model_spec.json:
  - if research/red_team/*/input_corrections.json contains corrections for <ID>, a CORRECTED spec is also built
    (red-team values replace the analyst's p/b/o for those params) -> <ID>_model_redteam.xlsx
  - xlsx is written to deliverables/08_FINANCIAL_MODELS/ and recalculated in LibreOffice; cells are checked against
    the Python mirror (simulate).
Outputs: deliverables/08_FINANCIAL_MODELS/Atlas60M_Finalist_Comparison.xlsx and model_verification.json
"""
import json, os, glob, copy, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_model import build, verify, simulate, val, PARAMS
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "deliverables", "08_FINANCIAL_MODELS")
RECALC = "/tmp/claude-0/s/532916807590/scratchpad/recalc_all"
os.makedirs(OUT, exist_ok=True)

from scenarios import corrections, corrected, fulltime, HARMONISE_EXEMPT


def metrics(spec, s):
    rows = simulate(spec, s)
    yr = lambda y, k: sum(r[k] for r in rows if r["yr"] == y)
    out = {}
    for y in (1, 2, 3, 5, 10):
        out[f"rev_y{y}"] = yr(y, "rev"); out[f"sde_y{y}"] = yr(y, "sde"); out[f"ebitda_mw_y{y}"] = yr(y, "ebitda_mw")
    out["min_cum_cash"] = min(r["cum"] for r in rows)
    out["cum_cash_m120"] = rows[-1]["cum"]
    first = lambda thr: next((r["m"] for r in rows if r["sde"] >= thr), None)
    for t in (1000, 5000, 10000, 25000, 50000, 100000, 83333, 250000):
        out[f"first_month_sde_{t}"] = first(t)
    ev = float(val(spec, "ev_multiple", s)); own = float(val(spec, "founder_ownership", s))
    for y in (5, 10):
        out[f"equity_value_y{y}"] = max(0, yr(y, "ebitda_mw")) * ev * own
    out["active_m120"] = rows[-1]["active"]
    return out


results, verif = [], {}
for spec_path in sorted(glob.glob(os.path.join(ROOT, "research", "deep_dives", "*", "model_spec.json"))):
    fid = os.path.basename(os.path.dirname(spec_path))
    try:
        spec = json.load(open(spec_path))
    except json.JSONDecodeError as e:
        verif[fid] = {"error": f"model_spec.json invalid: {e}"}; continue
    missing = [k for k, *_ in PARAMS if k not in spec.get("params", {})]
    variants = [("analyst", spec)]
    cs, applied = corrected(spec, corrections.get(fid, {}), fid)
    variants.append(("corrected", cs))
    verif[fid + "_corrections_applied"] = applied
    for tag, sp in variants:
        name = f"{fid}_model{'_CORRECTED' if tag == 'corrected' else ''}.xlsx"
        path = os.path.join(OUT, name)
        try:
            build(sp, path)
            v = verify(sp, path, RECALC)
        except Exception as e:  # noqa
            verif[f"{fid}_{tag}"] = {"error": repr(e)}; continue
        v["missing_params_defaulted"] = missing
        verif[f"{fid}_{tag}"] = v
        for s in ("p", "b", "o"):
            m = metrics(sp, s)
            results.append(dict(id=fid, inputs=tag, scenario={"p": "Pessimistic", "b": "Base", "o": "Optimistic"}[s],
                                name=sp.get("name", ""), **m))
    m = metrics(fulltime(cs), "b")
    results.append(dict(id=fid, inputs="corrected_fulltime_from_y2", scenario="Base", name=cs.get("name", "") + " [full-time from year 2]", **m))
json.dump(verif, open(os.path.join(OUT, "model_verification.json"), "w"), indent=1)

wb = Workbook(); ws = wb.active; ws.title = "Comparison"
cols = list(results[0].keys()) if results else []
ws.append(cols)
for c in ws[1]:
    c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F3864")
    c.alignment = Alignment(wrap_text=True)
for r in results:
    ws.append([round(r[k]) if isinstance(r[k], float) else r[k] for k in cols])
for i, c in enumerate(cols, 1):
    ws.column_dimensions[get_column_letter(i)].width = 40 if c == "name" else 13
ws.freeze_panes = "E2"; ws.auto_filter.ref = ws.dimensions
rd = wb.create_sheet("Read_Me")
for line in ["Values computed by the Python mirror of each model (identical to the xlsx formulas; see model_verification.json).",
             "sde = seller's discretionary earnings (owner's pre-tax cash before paying themselves). ebitda_mw = SDE minus a market wage",
             "for the founder's time (what an acquirer would value). equity_value = max(0, EBITDA after market wage) x ev_multiple x",
             "founder_ownership. min_cum_cash = lowest cumulative cash balance starting from $1,000 (negative = funding needed).",
             "first_month_sde_X = first month in which monthly SDE >= X (blank = never within 10 years).",
             "inputs = analyst (deep-dive analyst's assumptions); corrected (independent red-team input corrections + coordinator",
             "harmonisation: fractional delivery staff, founder delivery time charged at market wage, base selling time capped at",
             "0.25/0.30 FTE while premed, except F10); corrected_fulltime_from_y2 (corrected inputs, founder full-time from year 2).",
             "THE CORRECTED BASE CASE IS THE PROJECT'S RECOMMENDED BASIS FOR DECISIONS."]:
    rd.append([line])
wb.save(os.path.join(OUT, "Atlas60M_Finalist_Comparison.xlsx"))
json.dump(results, open(os.path.join(OUT, "comparison_metrics.json"), "w"), indent=1)
print(json.dumps(verif, indent=1)[:3000])
for r in results:
    if r["scenario"] == "Base" and r["inputs"] != "analyst":
        print(f"{r['id']:<4} {r['inputs']:<8} SDE y1 {r['sde_y1']:>10,.0f} y3 {r['sde_y3']:>10,.0f} y5 {r['sde_y5']:>11,.0f} y10 {r['sde_y10']:>12,.0f}"
              f"  minCash {r['min_cum_cash']:>10,.0f}  EqY10 {r['equity_value_y10']:>13,.0f}  $10k/mo@m{r['first_month_sde_10000']}")
