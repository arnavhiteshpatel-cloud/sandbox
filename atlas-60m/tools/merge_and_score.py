#!/usr/bin/env python3
"""Merge all team opportunity records, compute the two scoring systems, sensitivity variants and funnel stages.

Usage: python3 merge_and_score.py            (reads research/teams/*/opportunities.jsonl)
Outputs: research/screening/master_opportunities.csv / .json and sensitivity tables.
"""
import json, glob, os, re, csv, statistics

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEAMS = os.path.join(ROOT, "research", "teams")
OUT = os.path.join(ROOT, "research", "screening")
os.makedirs(OUT, exist_ok=True)

CAP_W = {"owner_income": .25, "acquire_customers": .20, "unit_economics": .20,
         "time_to_revenue": .15, "capital_efficiency": .10, "skills_network": .10}
ENT_W = {"wealth_potential": .25, "prove_demand_cheaply": .20, "benefit_from_capital": .20,
         "sustainable_profit": .15, "defensibility": .10, "execution_feasibility": .10}

# Alternative weightings for sensitivity analysis (each sums to 1)
CAP_VARIANTS = {
    "equal": {k: 1/6 for k in CAP_W},
    "income_heavy": {"owner_income": .40, "acquire_customers": .15, "unit_economics": .20,
                     "time_to_revenue": .10, "capital_efficiency": .10, "skills_network": .05},
    "speed_heavy": {"owner_income": .15, "acquire_customers": .25, "unit_economics": .15,
                    "time_to_revenue": .30, "capital_efficiency": .10, "skills_network": .05},
    "skills_heavy": {"owner_income": .20, "acquire_customers": .15, "unit_economics": .15,
                     "time_to_revenue": .10, "capital_efficiency": .10, "skills_network": .30},
    "frugal": {"owner_income": .20, "acquire_customers": .20, "unit_economics": .15,
               "time_to_revenue": .10, "capital_efficiency": .30, "skills_network": .05},
}
ENT_VARIANTS = {
    "equal": {k: 1/6 for k in ENT_W},
    "ceiling_heavy": {"wealth_potential": .40, "prove_demand_cheaply": .15, "benefit_from_capital": .15,
                      "sustainable_profit": .10, "defensibility": .10, "execution_feasibility": .10},
    "moat_heavy": {"wealth_potential": .20, "prove_demand_cheaply": .15, "benefit_from_capital": .15,
                   "sustainable_profit": .20, "defensibility": .20, "execution_feasibility": .10},
    "feasibility_heavy": {"wealth_potential": .15, "prove_demand_cheaply": .25, "benefit_from_capital": .15,
                          "sustainable_profit": .15, "defensibility": .05, "execution_feasibility": .25},
    "capital_heavy": {"wealth_potential": .20, "prove_demand_cheaply": .15, "benefit_from_capital": .35,
                      "sustainable_profit": .15, "defensibility": .05, "execution_feasibility": .10},
}


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        if isinstance(x, str):
            m = re.search(r"-?\d+(\.\d+)?", x.replace(",", ""))
            return float(m.group()) if m else None
        return None


def wscore(scores, weights):
    if not isinstance(scores, dict):
        return None
    tot = 0.0
    for k, w in weights.items():
        v = num(scores.get(k))
        if v is None:
            return None
        tot += w * max(0, min(10, v))
    return round(tot, 3)


def load():
    recs, bad = [], []
    for f in sorted(glob.glob(os.path.join(TEAMS, "*", "opportunities.jsonl"))):
        team_folder = os.path.basename(os.path.dirname(f))
        with open(f, encoding="utf-8") as fh:
            for i, line in enumerate(fh, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                except json.JSONDecodeError as e:
                    bad.append((team_folder, i, str(e)[:80]))
                    continue
                r["_team_folder"] = team_folder
                recs.append(r)
    return recs, bad


def flag_disq(r):
    rf = r.get("risk_flags") or {}
    if isinstance(rf, dict):
        return any(isinstance(v, str) and "DISQUAL" in v.upper() for k, v in rf.items() if k != "notes")
    return "DISQUAL" in str(rf).upper()


def main():
    recs, bad = load()
    rows = []
    for r in recs:
        cap = wscore(r.get("cap_scores"), CAP_W)
        ent = wscore(r.get("ent_scores"), ENT_W)
        inc = r.get("owner_income_y3_usd") or {}
        row = {
            "id": r.get("id"), "team": r.get("team") or r["_team_folder"], "name": r.get("name"),
            "team_verdict": r.get("team_verdict"), "verdict_reason": r.get("verdict_reason"),
            "disqualified": flag_disq(r), "CAP": cap, "ENT": ent,
            "combined": round((cap or 0) * .5 + (ent or 0) * .5, 3) if cap is not None and ent is not None else None,
            "y3_low": num(inc.get("low")) if isinstance(inc, dict) else None,
            "y3_base": num(inc.get("base")) if isinstance(inc, dict) else None,
            "y3_high": num(inc.get("high")) if isinstance(inc, dict) else None,
            "startup_capital_usd": num(r.get("startup_capital_usd")),
            "capital_to_scale_usd": num(r.get("capital_to_scale_usd")),
            "time_to_first_revenue_months": num(r.get("time_to_first_revenue_months")),
            "recurring": r.get("recurring"), "evidence_grade": r.get("evidence_grade_overall"),
        }
        for k in CAP_W:
            row["cap_" + k] = num((r.get("cap_scores") or {}).get(k)) if isinstance(r.get("cap_scores"), dict) else None
        for k in ENT_W:
            row["ent_" + k] = num((r.get("ent_scores") or {}).get(k)) if isinstance(r.get("ent_scores"), dict) else None
        for vn, w in CAP_VARIANTS.items():
            row["CAPv_" + vn] = wscore(r.get("cap_scores"), w)
        for vn, w in ENT_VARIANTS.items():
            row["ENTv_" + vn] = wscore(r.get("ent_scores"), w)
        rf = r.get("risk_flags") or {}
        for k in ("regulatory", "ethical", "financial", "operational"):
            row["risk_" + k] = rf.get(k) if isinstance(rf, dict) else None
        rows.append(row)

    # ranks
    def rank(key):
        valid = [x for x in rows if x.get(key) is not None and not x["disqualified"]]
        valid.sort(key=lambda x: -x[key])
        for i, x in enumerate(valid, 1):
            x["rank_" + key] = i
    for key in ["CAP", "ENT", "combined"] + ["CAPv_" + v for v in CAP_VARIANTS] + ["ENTv_" + v for v in ENT_VARIANTS]:
        rank(key)

    # rank stability: worst and best rank across variants
    for x in rows:
        cr = [x.get("rank_CAP")] + [x.get("rank_CAPv_" + v) for v in CAP_VARIANTS]
        er = [x.get("rank_ENT")] + [x.get("rank_ENTv_" + v) for v in ENT_VARIANTS]
        cr = [c for c in cr if c]; er = [e for e in er if e]
        x["cap_rank_range"] = f"{min(cr)}-{max(cr)}" if cr else ""
        x["ent_rank_range"] = f"{min(er)}-{max(er)}" if er else ""

    cols = list(rows[0].keys()) if rows else []
    allcols = []
    for x in rows:
        for k in x:
            if k not in allcols:
                allcols.append(k)
    with open(os.path.join(OUT, "master_scored.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=allcols)
        w.writeheader()
        for x in sorted(rows, key=lambda x: (x.get("rank_combined") or 9999)):
            w.writerow(x)
    with open(os.path.join(OUT, "all_records_raw.json"), "w", encoding="utf-8") as fh:
        json.dump(recs, fh, indent=1, ensure_ascii=False)

    # summary
    by_team = {}
    for x in rows:
        by_team.setdefault(x["team"], 0)
        by_team[x["team"]] += 1
    print(f"records={len(rows)} malformed_lines={len(bad)} disqualified={sum(x['disqualified'] for x in rows)}")
    for b in bad[:20]:
        print("BAD", b)
    print("teams:", len(set(x['_team_folder'] for x in recs)))
    print("\nTOP 30 CAP"); [print(f"{x['rank_CAP']:>3} {x['CAP']:.2f} {x['id']:<9} {str(x['name'])[:80]}") for x in sorted([r for r in rows if r.get('rank_CAP')], key=lambda r: r['rank_CAP'])[:30]]
    print("\nTOP 30 ENT"); [print(f"{x['rank_ENT']:>3} {x['ENT']:.2f} {x['id']:<9} {str(x['name'])[:80]}") for x in sorted([r for r in rows if r.get('rank_ENT')], key=lambda r: r['rank_ENT'])[:30]]


if __name__ == "__main__":
    main()
