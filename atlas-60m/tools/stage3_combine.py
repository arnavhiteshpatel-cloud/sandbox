#!/usr/bin/env python3
"""Stage 3: combine the two blind re-scores, measure author inflation, run weight-sensitivity, rank candidates.

Final score for each record = mean of blind scorer A and B (author self-scores are reported but not used for ranking).
Any DISQUALIFY flag from either blind scorer removes the record from ranking (reported separately).
"""
import json, os, csv, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from merge_and_score import CAP_W, ENT_W, CAP_VARIANTS, ENT_VARIANTS, wscore

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCR = os.path.join(ROOT, "research", "screening")
key = json.load(open(os.path.join(SCR, "stage2_blind_key_DO_NOT_SHARE_WITH_SCORERS.json")))
raw = {r["id"]: r for r in json.load(open(os.path.join(SCR, "all_records_raw.json")))}


def load(fn):
    out = {}
    p = os.path.join(SCR, fn)
    if not os.path.exists(p):
        return out
    for line in open(p):
        line = line.strip()
        if not line:
            continue
        try:
            o = json.loads(line)
        except json.JSONDecodeError:
            continue
        out[o["blind_key"]] = o
    return out


A, B = load("blind_scores_A.jsonl"), load("blind_scores_B.jsonl")
rows = []
for bk, rid in key.items():
    a, b = A.get(bk), B.get(bk)
    if not a or not b:
        continue
    r = raw[rid]
    avg_cap = {k: (a["cap_scores"][k] + b["cap_scores"][k]) / 2 for k in CAP_W}
    avg_ent = {k: (a["ent_scores"][k] + b["ent_scores"][k]) / 2 for k in ENT_W}
    flags = [str(v) for s in (a, b) for k, v in (s.get("risk_flags") or {}).items()]
    disq = any("DISQUAL" in f.upper() for f in flags)
    row = dict(id=rid, blind_key=bk, team=r["_team_folder"], name=r.get("name"),
               CAP=round(wscore(avg_cap, CAP_W), 3), ENT=round(wscore(avg_ent, ENT_W), 3),
               CAP_A=wscore(a["cap_scores"], CAP_W), CAP_B=wscore(b["cap_scores"], CAP_W),
               ENT_A=wscore(a["ent_scores"], ENT_W), ENT_B=wscore(b["ent_scores"], ENT_W),
               CAP_author=wscore(r.get("cap_scores"), CAP_W), ENT_author=wscore(r.get("ent_scores"), ENT_W),
               y3_author=(r.get("owner_income_y3_usd") or {}).get("base") if isinstance(r.get("owner_income_y3_usd"), dict) else None,
               y3_blind_A=a.get("credible_y3_owner_income_base_usd"), y3_blind_B=b.get("credible_y3_owner_income_base_usd"),
               evidence_A=a.get("evidence_quality"), evidence_B=b.get("evidence_quality"),
               blind_disqualified=disq, fatal_A=a.get("fatal_flaw"), fatal_B=b.get("fatal_flaw"),
               rationale_A=a.get("one_line_rationale"), rationale_B=b.get("one_line_rationale"),
               dup_A=a.get("near_duplicate_of"), dup_B=b.get("near_duplicate_of"),
               risk_A=json.dumps(a.get("risk_flags")), risk_B=json.dumps(b.get("risk_flags")))
    for vn, w in CAP_VARIANTS.items():
        row["CAPv_" + vn] = round(wscore(avg_cap, w), 3)
    for vn, w in ENT_VARIANTS.items():
        row["ENTv_" + vn] = round(wscore(avg_ent, w), 3)
    row["COMBINED"] = round((row["CAP"] + row["ENT"]) / 2, 3)
    rows.append(row)


def rank(key_):
    v = sorted([x for x in rows if not x["blind_disqualified"]], key=lambda x: -x[key_])
    for i, x in enumerate(v, 1):
        x["rank_" + key_] = i


for k in ["CAP", "ENT", "COMBINED"] + ["CAPv_" + v for v in CAP_VARIANTS] + ["ENTv_" + v for v in ENT_VARIANTS]:
    rank(k)
for x in rows:
    if x["blind_disqualified"]:
        continue
    cr = [x["rank_CAP"]] + [x["rank_CAPv_" + v] for v in CAP_VARIANTS]
    er = [x["rank_ENT"]] + [x["rank_ENTv_" + v] for v in ENT_VARIANTS]
    x["cap_rank_range"] = f"{min(cr)}-{max(cr)}"
    x["ent_rank_range"] = f"{min(er)}-{max(er)}"
    x["cap_top15_in_all_variants"] = max(cr) <= 15
    x["ent_top15_in_all_variants"] = max(er) <= 15

cols = []
for x in rows:
    for k in x:
        if k not in cols:
            cols.append(k)
with open(os.path.join(SCR, "stage3_blind_combined.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols)
    w.writeheader()
    for x in sorted(rows, key=lambda x: x.get("rank_COMBINED", 999)):
        w.writerow(x)

# inflation and inter-rater agreement
inf_cap = [x["CAP_author"] - x["CAP"] for x in rows if x["CAP_author"] is not None]
inf_ent = [x["ENT_author"] - x["ENT"] for x in rows if x["ENT_author"] is not None]
ab_cap = [abs(x["CAP_A"] - x["CAP_B"]) for x in rows]
ab_ent = [abs(x["ENT_A"] - x["ENT_B"]) for x in rows]


def corr(xs, ys):
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    den = (sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys)) ** .5
    return num / den if den else float("nan")


summary = {
    "n_scored_by_both": len(rows), "missing_A": len(key) - len(A), "missing_B": len(key) - len(B),
    "author_minus_blind_CAP_mean": round(statistics.mean(inf_cap), 3) if inf_cap else None,
    "author_minus_blind_ENT_mean": round(statistics.mean(inf_ent), 3) if inf_ent else None,
    "A_vs_B_CAP_mean_abs_diff": round(statistics.mean(ab_cap), 3) if ab_cap else None,
    "A_vs_B_ENT_mean_abs_diff": round(statistics.mean(ab_ent), 3) if ab_ent else None,
    "A_vs_B_CAP_correlation": round(corr([x["CAP_A"] for x in rows], [x["CAP_B"] for x in rows]), 3) if len(rows) > 2 else None,
    "A_vs_B_ENT_correlation": round(corr([x["ENT_A"] for x in rows], [x["ENT_B"] for x in rows]), 3) if len(rows) > 2 else None,
    "blind_disqualified": [x["id"] for x in rows if x["blind_disqualified"]],
}
by_team = {}
for x in rows:
    if x["CAP_author"] is not None:
        by_team.setdefault(x["team"], []).append(x["CAP_author"] - x["CAP"])
summary["author_inflation_CAP_by_team"] = {t: round(statistics.mean(v), 2) for t, v in sorted(by_team.items())}
json.dump(summary, open(os.path.join(SCR, "stage3_summary.json"), "w"), indent=1)
print(json.dumps(summary, indent=1))
print("\nTOP 30 COMBINED (blind)")
for x in sorted([r for r in rows if r.get("rank_COMBINED")], key=lambda r: r["rank_COMBINED"])[:30]:
    print(f"{x['rank_COMBINED']:>3} C{x['CAP']:.2f}({x['cap_rank_range']}) E{x['ENT']:.2f}({x['ent_rank_range']}) {x['id']:<8} {x['name'][:70]}")
print("\nTOP 15 CAP"); [print(f"{x['rank_CAP']:>3} {x['CAP']:.2f} {x['id']:<8} y3A={x['y3_blind_A']} y3B={x['y3_blind_B']} {x['name'][:60]}") for x in sorted([r for r in rows if r.get('rank_CAP')], key=lambda r: r['rank_CAP'])[:15]]
print("\nTOP 15 ENT"); [print(f"{x['rank_ENT']:>3} {x['ENT']:.2f} {x['id']:<8} {x['name'][:70]}") for x in sorted([r for r in rows if r.get('rank_ENT')], key=lambda r: r['rank_ENT'])[:15]]
