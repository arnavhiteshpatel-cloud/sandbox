#!/usr/bin/env python3
"""Stage-2 bias check (RT4 finding): blind re-score of the 40 highest author-scored PARK records, ranked on the same
scale as the original 76 blind-scored records. Writes research/screening/park_blind_combined.csv and park_summary.json."""
import json, os, csv, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from merge_and_score import CAP_W, ENT_W, wscore
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCR = os.path.join(ROOT, "research", "screening")
key = json.load(open(os.path.join(SCR, "park_blind_key_DO_NOT_SHARE_WITH_SCORERS.json")))
raw = {r["id"]: r for r in json.load(open(os.path.join(SCR, "all_records_raw.json")))}
ld = lambda f: {o["blind_key"]: o for o in (json.loads(l) for l in open(os.path.join(SCR, f)) if l.strip())}
A, B = ld("blind_scores_park_A.jsonl"), ld("blind_scores_park_B.jsonl")
orig = list(csv.DictReader(open(os.path.join(SCR, "stage3_blind_combined.csv"))))
rows = []
for bk, rid in key.items():
    a, b = A[bk], B[bk]; r = raw[rid]
    cap = wscore({k: (a["cap_scores"][k] + b["cap_scores"][k]) / 2 for k in CAP_W}, CAP_W)
    ent = wscore({k: (a["ent_scores"][k] + b["ent_scores"][k]) / 2 for k in ENT_W}, ENT_W)
    rows.append(dict(id=rid, blind_key=bk, team=r["_team_folder"], name=r.get("name"), CAP=round(cap, 3), ENT=round(ent, 3),
                     COMBINED=round((cap + ent) / 2, 3), CAP_author=wscore(r.get("cap_scores"), CAP_W), ENT_author=wscore(r.get("ent_scores"), ENT_W),
                     y3_blind_A=a.get("credible_y3_owner_income_base_usd"), y3_blind_B=b.get("credible_y3_owner_income_base_usd"),
                     dup_A=a.get("near_duplicate_of"), dup_B=b.get("near_duplicate_of"), fatal_A=a.get("fatal_flaw"), fatal_B=b.get("fatal_flaw"),
                     rationale_A=a.get("one_line_rationale"), rationale_B=b.get("one_line_rationale")))
comb = sorted([float(o["COMBINED"]) for o in orig], reverse=True)
cap25, ent10, cap10 = comb[24], sorted([float(o["ENT"]) for o in orig], reverse=True)[9], sorted([float(o["CAP"]) for o in orig], reverse=True)[9]
for r in rows:
    r["would_rank_among_76"] = 1 + sum(c > r["COMBINED"] for c in comb)
    r["would_enter_stage3"] = r["COMBINED"] >= cap25 or r["ENT"] >= ent10 or r["CAP"] >= cap10
rows.sort(key=lambda r: -r["COMBINED"])
with open(os.path.join(SCR, "park_blind_combined.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
infl = [((r["CAP_author"] + r["ENT_author"]) / 2 - r["COMBINED"]) for r in rows]
summ = dict(n=len(rows), stage3_cutoff_combined_25th=cap25, would_enter=[(r["id"], r["name"], r["COMBINED"], r["would_rank_among_76"]) for r in rows if r["would_enter_stage3"]],
            mean_author_minus_blind=round(sum(infl) / len(infl), 3))
json.dump(summ, open(os.path.join(SCR, "park_summary.json"), "w"), indent=1)
print(json.dumps(summ, indent=1)); [print(r["id"], r["COMBINED"], r["CAP"], r["ENT"], r["would_rank_among_76"], (r["name"] or "")[:80]) for r in rows[:12]]
