"""Build the master opportunity database (deliverable 02) from every research team's opportunities.jsonl.

Outputs (in deliverables/02_master_opportunity_database/):
  master_opportunities.sqlite   tables: opportunities, evidence, competitors, scores
  master_opportunities.xlsx     sheets: Opportunities, Score breakdown, Evidence, Competitors, Rubric
  master_opportunities.csv
Scores: Category A /100 and Category B /100 per the owner's rubrics. score_method says whether components were
hand-set by the coordinator (with justification, coordination/score_overrides.json) or derived by the heuristic
below from the record's own fields. Heuristic scores are coarse and only rank the long tail."""
from __future__ import annotations

import csv
import glob
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "deliverables" / "02_master_opportunity_database"
RUBRIC_A = {"demand": 20, "acquisition": 20, "profit": 15, "automation": 15, "maintenance": 10, "startup": 5,
            "ttr": 5, "competitive": 5, "sustainability": 5}
RUBRIC_B = {"demand": 20, "long_term_profit": 20, "acquisition": 15, "advantage": 15, "unit_economics": 10,
            "capital_efficiency": 10, "scalability": 5, "regulatory": 5}
VERDICT_BAND = {"BUILD AND LAUNCH": 1.0, "VALIDATE WITH A LOW-COST EXPERIMENT": 0.6,
                "PROMISING BUT REQUIRES MORE EVIDENCE": 0.45, "SUITABLE FOR ATLAS ONLY": 0.45, "REJECT": 0.15}


def _num(x, default=None):
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def heuristic_a(r, verdict):
    band = VERDICT_BAND.get(verdict, 0.3)
    base = _num((r.get("monthly_net_profit") or {}).get("base"), 0)
    hrs = _num(r.get("hours_per_week"), 5)
    cost = _num(r.get("startup_cost_usd"), 500)
    ttr = _num(r.get("time_to_first_revenue_days"), 120)
    priced = sum(1 for c in r.get("competitors") or [] if c.get("price"))
    ch = (r.get("acquisition_channel") or "").lower()
    acq = 8 if any(k in ch for k in ("marketplace", "seo", "inbound", "search", "store")) else 6 if "email" in ch else 4
    s = {
        "demand": round(20 * band * (1.2 if priced else 0.9)),
        "acquisition": round(min(20, acq * (0.6 + band))),
        "profit": 0 if base <= 0 else 3 if base < 200 else 6 if base < 500 else 9 if base < 1000 else 12 if base < 3000 else 15,
        "automation": 15 if hrs <= 1 else 12 if hrs <= 2 else 8 if hrs <= 5 else 4 if hrs <= 10 else 1,
        "maintenance": 10 if hrs <= 1 else 8 if hrs <= 2 else 5 if hrs <= 5 else 2,
        "startup": 5 if cost <= 50 else 4 if cost <= 500 else 3 if cost <= 2000 else 1 if cost <= 10000 else 0,
        "ttr": 5 if ttr <= 30 else 4 if ttr <= 60 else 3 if ttr <= 90 else 2 if ttr <= 180 else 0,
        "competitive": 1 if verdict == "REJECT" else 2,
        "sustainability": 1 if verdict == "REJECT" else 2,
    }
    return {k: min(v, RUBRIC_A[k]) for k, v in s.items()}


def heuristic_b(r, verdict):
    band = VERDICT_BAND.get(verdict, 0.3)
    opt = _num((r.get("monthly_net_profit") or {}).get("optimistic"), 0)
    base = _num((r.get("monthly_net_profit") or {}).get("base"), 0)
    cost = _num(r.get("startup_cost_usd"), 5000)
    s = {
        "demand": round(20 * band),
        "long_term_profit": 0 if opt <= 0 else 5 if opt < 2000 else 10 if opt < 10000 else 15 if opt < 25000 else 20,
        "acquisition": round(15 * band),
        "advantage": round(15 * band * 0.8),
        "unit_economics": 2 if base <= 0 else 5 if base < 2000 else 7,
        "capital_efficiency": 8 if cost <= 5000 else 6 if cost <= 25000 else 4 if cost <= 100000 else 1,
        "scalability": 2 if verdict == "REJECT" else 3,
        "regulatory": 2 if verdict == "REJECT" else 3,
    }
    return {k: min(v, RUBRIC_B[k]) for k, v in s.items()}


def load():
    recs = []
    files = sorted(glob.glob(str(ROOT / "research" / "*" / "opportunities.jsonl")))
    files.append(str(ROOT / "coordination" / "coordinator_records.jsonl"))   # cross-team finalists (e.g. ATLAS-CORE)
    for f in files:
        if not Path(f).exists():
            continue
        team = Path(f).parent.name
        for line in open(f):
            if line.strip():
                r = json.loads(line)
                r["team"] = team
                recs.append(r)
    return recs


def main():
    ov = json.loads((ROOT / "coordination" / "score_overrides.json").read_text())
    recs = load()
    OUT.mkdir(parents=True, exist_ok=True)
    rows, evid, comps, scores = [], [], [], []
    for r in recs:
        vid = r["id"]
        verdict, vreason, vsource = r.get("prelim_verdict"), "", ""
        if vid in ov["verdict_overrides"]:
            o = ov["verdict_overrides"][vid]
            verdict, vreason, vsource = o["verdict"], o["reason"], o["source"]
        cat = r.get("category", "A")
        man = ov["components"].get(vid)
        if man and set(man["scores"]) == set(RUBRIC_A):
            a, a_method = man["scores"], "coordinator"
        else:
            a, a_method = heuristic_a(r, verdict), "heuristic"
        man_b = ov.get("components_b", {}).get(vid)
        if man_b:
            b, b_method = man_b["scores"], "coordinator (red team RT3 rubric)"
        else:
            b, b_method = heuristic_b(r, verdict), "heuristic"
        fatal = r.get("fatal_flaw") or (vreason if verdict == "REJECT" and vreason else None)
        score_a, score_b = sum(a.values()), sum(b.values())
        if fatal or verdict == "REJECT":     # an aggregate score must not hide a fatal weakness
            score_a, score_b = min(score_a, 30), min(score_b, 30)
        mp = r.get("monthly_net_profit") or {}
        ev = r.get("evidence") or []
        row = {
            "id": vid, "team": r["team"], "name": r["name"], "category": cat, "vertical": r.get("vertical"),
            "verdict": verdict, "verdict_source": "red team / coordinator override" if vreason else "research team",
            "verdict_reason": vreason, "score_cat_a": score_a, "score_a_method": a_method, "score_cat_b": score_b,
            "score_b_method": b_method, "primary_score": score_a if cat == "A" else score_b if cat == "B" else max(score_a, score_b),
            "confidence": r.get("confidence"), "mechanism": r.get("mechanism"), "customer": r.get("customer"),
            "problem": r.get("problem"), "pricing_hypothesis": r.get("pricing_hypothesis"),
            "acquisition_channel": r.get("acquisition_channel"),
            "net_monthly_conservative": mp.get("conservative"), "net_monthly_base": mp.get("base"),
            "net_monthly_optimistic": mp.get("optimistic"), "profit_label": mp.get("label"),
            "profit_assumptions": mp.get("assumptions"), "hours_per_week": r.get("hours_per_week"),
            "startup_cost_usd": r.get("startup_cost_usd"), "time_to_first_revenue_days": r.get("time_to_first_revenue_days"),
            "build_effort_days": r.get("build_effort_days"), "key_risks": " | ".join(r.get("key_risks") or []),
            "fatal_flaw": fatal, "next_experiment": r.get("next_experiment"),
            "evidence_count": len(ev), "evidence_observed_or_verified": sum(1 for e in ev if e.get("label") in ("observed", "verified")),
            "score_justification": " | ".join(x["why"] for x in (man, man_b) if x),
        }
        rows.append(row)
        for e in ev:
            evid.append({"id": vid, **{k: e.get(k) for k in ("claim", "label", "url", "retrieved", "note")}})
        for c in r.get("competitors") or []:
            comps.append({"id": vid, "name": c.get("name"), "price": c.get("price"), "url": c.get("url")})
        for k, v in a.items():
            scores.append({"id": vid, "rubric": "A", "component": k, "points": v, "max": RUBRIC_A[k], "method": a_method})
        for k, v in b.items():
            scores.append({"id": vid, "rubric": "B", "component": k, "points": v, "max": RUBRIC_B[k], "method": b_method})
    rows.sort(key=lambda x: (x["verdict"] == "REJECT", -x["primary_score"]))

    db = OUT / "master_opportunities.sqlite"
    db.unlink(missing_ok=True)
    con = sqlite3.connect(db)
    for name, data in (("opportunities", rows), ("evidence", evid), ("competitors", comps), ("scores", scores)):
        cols = list(data[0])
        con.execute(f"CREATE TABLE {name} ({', '.join(c + ' ' + ('REAL' if isinstance(data[0][c], (int, float)) and not isinstance(data[0][c], bool) else 'TEXT') for c in cols)})")
        con.executemany(f"INSERT INTO {name} VALUES ({','.join('?' * len(cols))})",
                        [[None if v is None else v if isinstance(v, (int, float, str)) else json.dumps(v) for v in d.values()] for d in data])
    con.commit()

    def safe(v):   # CSV/XLSX formula-injection guard
        return "'" + v if isinstance(v, str) and v[:1] in ("=", "+", "-", "@") else v

    with open(OUT / "master_opportunities.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows([{k: safe(v) for k, v in r.items()} for r in rows])

    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = Workbook()
    for i, (title, data) in enumerate((("Opportunities", rows), ("Score breakdown", scores), ("Evidence", evid),
                                       ("Competitors", comps))):
        ws = wb.active if i == 0 else wb.create_sheet()
        ws.title = title
        cols = list(data[0])
        ws.append(cols)
        for d in data:
            ws.append([safe(v) if not isinstance(v, (list, dict)) else json.dumps(v) for v in d.values()])
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="2C4A6E")
        ws.freeze_panes = "C2"
        ws.auto_filter.ref = ws.dimensions
        for col in ws.columns:
            width = min(60, max(10, max(len(str(c.value or "")) for c in col[:50]) + 2))
            ws.column_dimensions[col[0].column_letter].width = width
            for c in col[1:]:
                c.alignment = Alignment(vertical="top", wrap_text=width >= 60)
    ws = wb.create_sheet("Rubric")
    ws.append(["rubric", "component", "max points"])
    for k, v in RUBRIC_A.items():
        ws.append(["Category A (automated income)", k, v])
    for k, v in RUBRIC_B.items():
        ws.append(["Category B (scalable business)", k, v])
    ws.append([])
    ws.append(["Notes", "Scores of REJECT records or records with a fatal flaw are capped at 30.", ""])
    ws.append(["", "score_*_method = coordinator (hand-set with justification) or heuristic (derived from the record's own fields).", ""])
    ws.append(["", "All profit figures are estimates from stated assumptions unless the evidence sheet says otherwise.", ""])
    wb.save(OUT / "master_opportunities.xlsx")
    n_rej = sum(r["verdict"] == "REJECT" for r in rows)
    print(f"{len(rows)} opportunities ({n_rej} rejected), {len(evid)} evidence items, {len(comps)} competitors -> {OUT}")
    for r in rows[:25]:
        print(f"{r['primary_score']:5.0f} {r['category']:4s} {r['id']:9s} {r['verdict'][:34]:34s} {r['name'][:60]}")


if __name__ == "__main__":
    main()
