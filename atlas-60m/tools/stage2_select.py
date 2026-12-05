#!/usr/bin/env python3
"""Stage 2: categorise records, pick ~75 credible candidates, and write a blinded packet for independent re-scorers.

Selection rule (business records only; employment and investment records are evaluated separately):
  1. exclude DISQUALIFIED records;
  2. include every team ADVANCE;
  3. fill to ~75 with the highest-scoring PARK records by max(rank_CAP, rank_ENT), at most 4 per team in total.
The blinded packet strips team scores, verdicts and risk flags so re-scorers form their own view.
"""
import json, csv, os, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCR = os.path.join(ROOT, "research", "screening")
raw = json.load(open(os.path.join(SCR, "all_records_raw.json")))
scored = {r["id"]: r for r in csv.DictReader(open(os.path.join(SCR, "master_scored.csv")))}

EMPLOYMENT_TEAMS = {"T15_high_income_sales", "T25_medicine_vs_entrepreneurship"}
INVEST_TEAMS = {"T26_investment_capital_allocation"}


def category(r):
    if r["_team_folder"] in INVEST_TEAMS:
        return "investment"
    if r["_team_folder"] in EMPLOYMENT_TEAMS:
        return "employment/career"
    return "business"


for r in raw:
    r["_category"] = category(r)

TARGET = 75
biz = [r for r in raw if r["_category"] == "business" and scored.get(r["id"], {}).get("disqualified") != "True"]
adv = [r for r in biz if str(r.get("team_verdict", "")).upper().startswith("ADV")]
chosen = {r["id"] for r in adv}
per_team = collections.Counter(r["_team_folder"] for r in adv)


def best_rank(r):
    s = scored.get(r["id"], {})
    rk = [int(s[k]) for k in ("rank_CAP", "rank_ENT") if s.get(k)]
    return min(rk) if rk else 9999


park = sorted([r for r in biz if r["id"] not in chosen and str(r.get("team_verdict", "")).upper().startswith("PARK")],
              key=best_rank)
for r in park:
    if len(chosen) >= TARGET:
        break
    if per_team[r["_team_folder"]] >= 4:
        continue
    chosen.add(r["id"]); per_team[r["_team_folder"]] += 1

KEEP = ["id", "name", "description", "who_pays", "why_they_pay", "who_pays / why_they_pay", "purchase_frequency",
        "competitors", "how_incumbents_acquire", "price_evidence", "gross_margin", "sales_cycle", "licences_insurance",
        "startup_capital_usd", "capital_to_scale_usd", "validation_with_1000", "kill_criteria",
        "time_to_first_revenue_months", "recurring", "owner_income_y3_usd", "realistic_ceiling", "capital_unlocks",
        "recession_behaviour", "exit_path", "skills_built", "key_risks", "failure_modes", "founder_fit_notes",
        "evidence_grade_overall"]
packet = []
for r in raw:
    if r["id"] in chosen:
        packet.append({k: r.get(k) for k in KEEP if k in r})
# shuffle deterministically so team order does not cue scorers
import random
random.Random(60).shuffle(packet)
for i, p in enumerate(packet, 1):
    p["blind_key"] = f"B{i:03d}"
json.dump(packet, open(os.path.join(SCR, "stage2_blind_packet.json"), "w"), indent=1, ensure_ascii=False)

# stage-2 list with reasons; rejection log for everything else
with open(os.path.join(SCR, "stage2_selected.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["id", "blind_key", "team", "name", "team_verdict", "CAP", "ENT", "selection_reason"])
    bk = {p["id"]: p["blind_key"] for p in packet}
    for r in raw:
        if r["id"] in chosen:
            s = scored[r["id"]]
            reason = "team ADVANCE" if r in adv else f"top PARK by score (best rank {best_rank(r)})"
            w.writerow([r["id"], bk[r["id"]], r["_team_folder"], r.get("name"), r.get("team_verdict"), s["CAP"], s["ENT"], reason])
with open(os.path.join(SCR, "stage2_not_selected.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["id", "team", "category", "name", "team_verdict", "disqualified", "CAP", "ENT", "elimination_reason"])
    for r in raw:
        if r["id"] in chosen:
            continue
        s = scored.get(r["id"], {})
        if r["_category"] != "business":
            why = f"evaluated separately as {r['_category']} pathway (see deliverables 13/15)"
        elif s.get("disqualified") == "True":
            why = "DISQUALIFIED on risk: " + str((r.get("risk_flags") or {}).get("notes", ""))[:200]
        elif str(r.get("team_verdict", "")).upper().startswith("REJ"):
            why = "team REJECT: " + str(r.get("verdict_reason", ""))[:250]
        else:
            why = "PARK and below stage-2 score cut-off/team cap: " + str(r.get("verdict_reason", ""))[:200]
        w.writerow([r["id"], r["_team_folder"], r["_category"], r.get("name"), r.get("team_verdict"), s.get("disqualified"),
                    s.get("CAP"), s.get("ENT"), why])
print("business records", len(biz), "advance", len(adv), "selected", len(chosen))
print(collections.Counter(r["_category"] for r in raw))
