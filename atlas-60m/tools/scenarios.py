"""Scenario construction shared by build_all_models.py and decision_table.py."""
import json, os, glob, copy
from build_model import val

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
corrections = {}
for f in glob.glob(os.path.join(ROOT, "research", "red_team", "*", "input_corrections.json")):
    try:
        for fid, params in json.load(open(f)).items():
            corrections.setdefault(fid, {}).update(params)
    except Exception as e:  # noqa
        print("bad corrections file", f, e)


HARMONISE_EXEMPT = {"F10"}  # F10's post-buyout years assume he has left medicine and works the business full-time


def corrected(spec, corr, fid):
    """Analyst spec + red-team corrections + coordinator harmonisation (see deliverable 08 README)."""
    s = copy.deepcopy(spec)
    applied = []
    for k, v in corr.items():
        if k not in s["params"] or not isinstance(v, dict):
            continue
        for sc in ("p", "b", "o"):
            if isinstance(v.get(sc), (int, float)):
                s["params"][k][sc] = v[sc]
        s["params"][k]["source"] = "RED TEAM CORRECTION: " + str(v.get("reason", ""))[:300]
        applied.append(k)
    # harmonisation 1: part-time/contract delivery staff instead of whole full-time hires (RT4 finding)
    s["params"]["fractional_staffing"] = {"p": 1, "b": 1, "o": 1, "unit": "0/1", "grade": "E",
                                          "source": "Coordinator harmonisation after RT4: fractional/part-time delivery staff"}
    # harmonisation 2: charge founder delivery time at market wage (RT1/RT2/RT5 finding)
    if float(val(s, "founder_delivery_capacity", "b")) > 0:
        s["params"]["founder_delivery_fte_at_capacity"] = {"p": 0.15, "b": 0.15, "o": 0.15, "unit": "FTE", "grade": "E",
            "source": "Coordinator harmonisation after RT1/RT5: founder delivery time charged at market wage"}
    # harmonisation 3: premed-constrained founder selling time in the BASE case (RT1/RT5: time was double-counted).
    # ~15 h/week in term + full-time summers ~ 0.45 FTE per year in total; 0.25/0.30 selling + 0.15 delivering.
    if fid not in HARMONISE_EXEMPT:
        for k, cap in (("founder_eff_y1", 0.25), ("founder_eff_y2p", 0.30)):
            b = s["params"][k].get("b")
            if isinstance(b, (int, float)) and b > cap:
                s["params"][k]["b"] = cap
                s["params"][k]["source"] = f"Coordinator harmonisation: base capped at {cap} FTE selling while premed (was {b})"
                applied.append(k + "(cap)")
    # harmonisation 4: fixed overhead growth capped at 15%/yr in every scenario. Uncapped compounding (30-70%/yr for 10
    # years, i.e. 10-100x) charged overhead unrelated to business size (F04 analyst response; model-limitation note).
    fg = s["params"].get("fixed_opex_growth_per_year")
    if isinstance(fg, dict):
        for sc in ("p", "b", "o"):
            if isinstance(fg.get(sc), (int, float)) and fg[sc] > 0.15:
                fg[sc] = 0.15
                if "fixed_opex_growth_per_year(cap)" not in applied:
                    applied.append("fixed_opex_growth_per_year(cap)")
        fg["source"] = str(fg.get("source", "")) + " | coordinator harmonisation: capped at 0.15/yr"
    s["name"] = s.get("name", "") + " [red-team corrected + harmonised]"
    return s, applied


def fulltime(spec):
    s = copy.deepcopy(spec)
    s["params"]["founder_eff_y2p"]["b"] = 0.8
    if float(val(s, "founder_delivery_capacity", "b")) > 0:
        s["params"]["founder_delivery_fte_at_capacity"]["b"] = 0.2
    return s


