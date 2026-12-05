"""Build the Operation Cashflow master opportunity database.

Reads every research/<team>/opportunities.jsonl (tolerant of missing fields and stray lines), applies the
red-team/coordinator overrides in coordination/overrides.json, and writes:
  deliverables/02_master_opportunity_database/opportunities.sqlite   (tables: opportunities, evidence)
  deliverables/02_master_opportunity_database/opportunities.csv
  deliverables/02_master_opportunity_database/opportunities.xlsx     (if openpyxl is installed)
  deliverables/12_rejected_opportunities.md                           (every REJECT with its exact reason)

Run from anywhere:  python3 cashflow/software/opportunity_db/build_db.py
Stdlib only (openpyxl optional). Deterministic: same inputs, same outputs.
"""
from __future__ import annotations

import csv
import json
import os
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # .../cashflow
RESEARCH = ROOT / "research"
OVERRIDES = ROOT / "coordination" / "overrides.json"
OUT = ROOT / "deliverables" / "02_master_opportunity_database"
REJECTS_MD = ROOT / "deliverables" / "12_rejected_opportunities.md"

VERDICTS = ["BUILD AND LAUNCH", "VALIDATE WITH A LOW-COST EXPERIMENT", "PROMISING BUT REQUIRES ADDITIONAL EVIDENCE", "REJECT"]
LABELS = ["VERIFIED", "OBSERVED", "THIRD-PARTY", "ESTIMATED", "UNKNOWN"]
DEMAND_WEIGHT = {"VERIFIED": 1.0, "OBSERVED": 0.8, "THIRD-PARTY": 0.35, "ESTIMATED": 0.1, "UNKNOWN": 0.0}

COLUMNS = ["id", "team", "name", "verdict", "verdict_source", "verdict_reason", "score", "score_method", "gates_failed",
           "mechanism", "what_is_sold", "buyer", "acq_channels", "first_customer_plan", "cac_usd", "acq_hours_week",
           "startup_cost_usd", "working_capital_usd", "max_capital_loss_usd", "net_d30", "net_d90", "net_d365_base",
           "net_d365_cons", "net_d365_opt", "owner_hours_week", "time_to_first_revenue_days", "runs_without_claude",
           "platform_dependency", "legal_regulatory", "smallest_experiment", "fatal_flaw", "confidence",
           "n_evidence", "best_demand_label", "prior_overlap", "source_file"]
NUMERIC = {"score", "acq_hours_week", "startup_cost_usd", "working_capital_usd", "max_capital_loss_usd", "net_d30",
           "net_d90", "net_d365_cons", "net_d365_base", "net_d365_opt", "owner_hours_week",
           "time_to_first_revenue_days", "n_evidence"}


def _norm_verdict(v):
    s = (v or "").upper().strip()
    if s.startswith("BUILD"):
        return VERDICTS[0]
    if s.startswith("VALIDATE"):
        return VERDICTS[1]
    if s.startswith("PROMISING"):
        return VERDICTS[2]
    if s.startswith("REJECT"):
        return VERDICTS[3]
    return "UNSCORED"


def _norm_label(lab):
    s = (lab or "").upper().replace("_", "-").strip()
    if s in ("THIRD PARTY", "THIRDPARTY"):
        s = "THIRD-PARTY"
    return s if s in LABELS else "UNKNOWN"


def _num(x):
    """First number in x (handles 12, "12", "$1,200", "~5-10" -> 5, ".5", "−60" with a Unicode minus, "1.5k").
    None if absent."""
    if x is None or isinstance(x, bool):
        return None
    if isinstance(x, (int, float)):
        return float(x)
    t = str(x).strip().replace("\u2212", "-")          # Unicode minus sign
    if t[:1] == "\u2013":                                 # an en dash used as a leading minus
        t = "-" + t[1:]
    # A minus counts only at the start or after a space or "(" ("Year-1", "pre-2027" and "COVID-19" are not
    # negative); k/m must follow the digits directly ("1.5k", "$2m"), so "3 m" or "2 months" stay plain numbers.
    m = re.search(r"(?:(?<![\w-])(-))?\$?(\d[\d,]*\.?\d*|\.\d+)([kKmM](?![a-zA-Z]))?", t)
    if not m:
        return None
    v = float(m.group(2).replace(",", "")) * {"k": 1e3, "m": 1e6}.get((m.group(3) or "").lower(), 1)
    return -v if m.group(1) else v


def _triple(v):
    """[cons, base, opt] from a list, dict or scalar."""
    if isinstance(v, dict):
        return [_num(v.get(k)) for k in ("conservative", "base", "optimistic")]
    if isinstance(v, (list, tuple)):
        vals = [_num(x) for x in v] + [None, None, None]
        return vals[:3]
    n = _num(v)
    return [n, n, n]


def _txt(v):
    if v is None:
        return ""
    if isinstance(v, (list, tuple)):
        return "; ".join(_txt(x) for x in v)
    if isinstance(v, dict):
        return "; ".join(f"{k}: {_txt(x)}" for k, x in v.items())
    return str(v)


def load_records():
    recs, problems = [], []
    for f in sorted(RESEARCH.glob("*/opportunities.jsonl")):
        team_dir = f.parent.name
        for i, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            line = line.strip()
            if not line or line.startswith("//"):
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError as e:
                problems.append(f"{f.relative_to(ROOT)}:{i}: bad JSON ({e.msg})")
                continue
            if not isinstance(r, dict) or not r.get("name"):
                problems.append(f"{f.relative_to(ROOT)}:{i}: record without a name")
                continue
            r["_file"] = str(f.relative_to(ROOT))
            r["_team_dir"] = team_dir
            recs.append(r)
    seen = {}
    for r in recs:  # unique ids
        rid = str(r.get("id") or f"{r['_team_dir']}-auto{len(seen) + 1:03d}")   # can't collide with real ids
        base, k = rid, 2
        while rid in seen:
            rid, k = f"{base}#{k}", k + 1
        seen[rid] = 1
        r["id"] = rid
    return recs, problems


def gates(row):
    """Owner's hard gates. Returns the list of gates the record fails (using base-case figures)."""
    failed = []
    if row["net_d365_base"] is not None and row["net_d365_base"] < 75:
        failed.append("profit")  # cannot even be a portfolio component
    if row["owner_hours_week"] is not None and row["owner_hours_week"] > 5:
        failed.append("hours")
    cap = (row["startup_cost_usd"] or 0) + (row["working_capital_usd"] or 0)
    if cap > 2000:
        failed.append("capital")
    if row["time_to_first_revenue_days"] is not None and row["time_to_first_revenue_days"] > 90:
        failed.append("speed")
    if row["runs_without_claude"] == "no":
        failed.append("needs_claude")
    return failed


def heuristic_score(row, rec):
    """0-100 screening score. Hand scores in overrides.json replace it for finalists."""
    ev = rec.get("demand_evidence") or rec.get("evidence") or []
    best = max((DEMAND_WEIGHT[_norm_label(e.get("label"))] for e in ev if isinstance(e, dict)), default=0.0)
    demand = 25 * best
    acq = rec.get("acquisition") or {}
    acq_pts = 0.0
    if isinstance(acq, dict):
        acq_pts += 8 if acq.get("first_customer_plan") else 0
        acq_pts += 8 if acq.get("evidence_channel_works") else 0
        h = _num(acq.get("ongoing_acq_hours_week"))
        acq_pts += 9 if (h is not None and h <= 2) else (4 if (h is not None and h <= 4) else 0)
    net = row["net_d365_base"] or 0
    profit = 15 * max(0.0, min(1.0, net / 1000))
    hrs = row["owner_hours_week"]
    hours = 15 if hrs is None else 15 * max(0.0, min(1.0, (6 - hrs) / 5))
    cap = (row["startup_cost_usd"] or 0) + (row["working_capital_usd"] or 0)
    capital = 10 * (1.0 if cap <= 50 else 0.7 if cap <= 500 else 0.4 if cap <= 2000 else 0.0)
    t = row["time_to_first_revenue_days"]
    speed = 5 if (t is not None and t <= 30) else 2.5 if (t is not None and t <= 90) else 0
    durable = 5 if not re.search(r"single|one platform|high", row["platform_dependency"] or "", re.I) else 2
    s = demand + acq_pts + profit + hours + capital + speed + durable
    return round(s, 1)


def build():
    recs, problems = load_records()
    ov = json.loads(OVERRIDES.read_text()) if OVERRIDES.exists() else {}
    v_over, s_over = ov.get("verdicts", {}), ov.get("scores", {})
    known = {r["id"] for r in recs}
    for oid in sorted((set(v_over) | set(s_over)) - known):
        print(f"[warning] override for unknown id {oid!r} ignored (check coordination/overrides.json)", file=sys.stderr)
    rows, evidence = [], []
    for r in recs:
        acq = r.get("acquisition") if isinstance(r.get("acquisition"), dict) else {}
        mnp = r.get("monthly_net_profit") if isinstance(r.get("monthly_net_profit"), dict) else {}
        d30, d90, d365 = _triple(mnp.get("d30")), _triple(mnp.get("d90")), _triple(mnp.get("d365"))
        hrs = r.get("owner_hours_week")
        steady = _num(hrs.get("steady_state")) if isinstance(hrs, dict) else _num(hrs)
        auto = _txt(r.get("automation")).lower()
        no_claude = "no" if re.search(r"without claude\W+no\b|needs claude|requires claude", auto) else ("yes" if "yes" in auto else "")
        ev = r.get("demand_evidence") or r.get("evidence") or []
        ev = [e for e in ev if isinstance(e, dict)]
        best = max(ev, key=lambda e: DEMAND_WEIGHT[_norm_label(e.get("label"))], default=None)
        row = {
            "id": r["id"], "team": str(r.get("team") or r["_team_dir"][:1]), "name": _txt(r.get("name")),
            "verdict": _norm_verdict(r.get("prelim_verdict")), "verdict_source": "research team (preliminary)",
            "verdict_reason": _txt(r.get("verdict_reason") or r.get("fatal_flaw")),
            "mechanism": _txt(r.get("mechanism")), "what_is_sold": _txt(r.get("what_is_sold")), "buyer": _txt(r.get("buyer")),
            "acq_channels": _txt(acq.get("channels")), "first_customer_plan": _txt(acq.get("first_customer_plan")),
            "cac_usd": _txt(acq.get("cac_usd")), "acq_hours_week": _num(acq.get("ongoing_acq_hours_week")),
            "startup_cost_usd": _num(r.get("startup_cost_usd")), "working_capital_usd": _num(r.get("working_capital_usd")),
            "max_capital_loss_usd": _num(r.get("max_capital_loss_usd")),
            "net_d30": d30[1], "net_d90": d90[1], "net_d365_cons": d365[0], "net_d365_base": d365[1], "net_d365_opt": d365[2],
            "owner_hours_week": steady, "time_to_first_revenue_days": _num(r.get("time_to_first_revenue_days")),
            "runs_without_claude": no_claude, "platform_dependency": _txt(r.get("platform_dependency")),
            "legal_regulatory": _txt(r.get("legal_regulatory")), "smallest_experiment": _txt(r.get("smallest_experiment")),
            "fatal_flaw": _txt(r.get("fatal_flaw")), "confidence": _txt(r.get("confidence")), "n_evidence": len(ev),
            "best_demand_label": _norm_label(best.get("label")) if best else "UNKNOWN",
            "prior_overlap": _txt(r.get("prior_overlap")), "source_file": r["_file"],
        }
        row["score"], row["score_method"] = heuristic_score(row, r), "heuristic screen (build_db.py)"
        if row["id"] in s_over:
            row["score"], row["score_method"] = s_over[row["id"]]["score"], "red team / coordinator: " + s_over[row["id"]].get("why", "")
        if row["id"] in v_over:
            row["verdict"] = _norm_verdict(v_over[row["id"]]["verdict"])
            row["verdict_source"] = v_over[row["id"]].get("source", "red team")
            row["verdict_reason"] = v_over[row["id"]].get("reason", row["verdict_reason"])
        g = gates(row)
        row["gates_failed"] = ",".join(g)
        if row["verdict"] == "REJECT":
            row["score"] = min(row["score"], 30)
        rows.append(row)
        for e in ev:
            evidence.append((row["id"], _txt(e.get("claim")), _norm_label(e.get("label")), _txt(e.get("url")),
                             _txt(e.get("retrieved")), _txt(e.get("note"))))
    rank = {v: i for i, v in enumerate(VERDICTS + ["UNSCORED"])}
    rows.sort(key=lambda x: (rank[x["verdict"]], -(x["score"] or 0), x["id"]))

    OUT.mkdir(parents=True, exist_ok=True)
    db, tmp = OUT / "opportunities.sqlite", OUT / "opportunities.sqlite.tmp"
    if tmp.exists():
        tmp.unlink()
    con = sqlite3.connect(tmp)
    con.execute(f"CREATE TABLE opportunities ({', '.join(c + (' REAL' if c in NUMERIC else ' TEXT') for c in COLUMNS)})")
    con.execute("CREATE TABLE evidence (opp_id TEXT, claim TEXT, label TEXT, url TEXT, retrieved TEXT, note TEXT)")
    cell = lambda c, v: None if v is None else (float(v) if c in NUMERIC else str(v))
    con.executemany(f"INSERT INTO opportunities VALUES ({', '.join('?' * len(COLUMNS))})",
                    [[cell(c, row[c]) for c in COLUMNS] for row in rows])
    con.executemany("INSERT INTO evidence VALUES (?,?,?,?,?,?)", evidence)
    con.commit()
    con.close()
    os.replace(tmp, db)                     # readers never see a half-written database

    def safe(v):  # spreadsheet formula-injection guard
        s = "" if v is None else str(v)
        return "'" + s if s[:1] in ("=", "+", "-", "@", "\t", "\r") and not re.fullmatch(r"-?\d+(\.\d+)?", s) else s

    with open(OUT / "opportunities.csv.tmp", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        for row in rows:
            w.writerow([safe(row[c]) for c in COLUMNS])
    os.replace(OUT / "opportunities.csv.tmp", OUT / "opportunities.csv")
    try:
        import openpyxl
        from openpyxl.styles import Alignment, Font
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "opportunities"
        ws.append(COLUMNS)
        for row in rows:
            ws.append([row[c] if (c in NUMERIC and row[c] is not None) else safe(row[c]) for c in COLUMNS])
        for c in ws[1]:
            c.font = Font(bold=True)
        ws.freeze_panes = "D2"
        for col, width in zip("ABCDEFG", (9, 5, 48, 30, 26, 60, 7)):
            ws.column_dimensions[col].width = width
        for r_ in ws.iter_rows(min_row=2):
            for c in r_:
                c.alignment = Alignment(vertical="top", wrap_text=False)
        ws2 = wb.create_sheet("evidence")
        ws2.append(["opp_id", "claim", "label", "url", "retrieved", "note"])
        for e in evidence:
            ws2.append([safe(x) for x in e])
        wb.save(OUT / "opportunities.xlsx.tmp")
        os.replace(OUT / "opportunities.xlsx.tmp", OUT / "opportunities.xlsx")
    except ImportError:
        print("openpyxl not installed: skipped XLSX", file=sys.stderr)

    rej = [r for r in rows if r["verdict"] == "REJECT"]
    lines = ["# 12 Rejected opportunities and exact reasons", "",
             f"{len(rej)} rejected of {len(rows)} investigated. Generated by `software/opportunity_db/build_db.py` from the "
             "team records and red-team overrides; edit those, not this file.", "",
             "| ID | Opportunity | Who rejected it | Exact reason |", "|---|---|---|---|"]
    for r in sorted(rej, key=lambda x: x["id"]):
        reason = (r["verdict_reason"] or r["fatal_flaw"] or "no reason recorded").replace("|", "/").replace("\n", " ")
        lines.append(f"| {r['id']} | {r['name'].replace('|', '/')} | {r['verdict_source']} | {reason} |")
    tmp = REJECTS_MD.with_suffix(".md.tmp")
    tmp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.replace(tmp, REJECTS_MD)

    counts = {}
    for r in rows:
        counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1
    print(f"{len(rows)} opportunities, {len(evidence)} evidence items -> {OUT}")
    for v in VERDICTS + ["UNSCORED"]:
        if counts.get(v):
            print(f"  {v}: {counts[v]}")
    for p in problems:
        print("  warning:", p, file=sys.stderr)
    return rows


if __name__ == "__main__":
    build()
