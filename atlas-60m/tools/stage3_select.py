#!/usr/bin/env python3
"""Stage 3 (~25) and Stage 4 (10 finalists + 3 benchmark comparators) selection from blind scores.

Stage 3 rule: top 25 by blind COMBINED rank, plus anything in the blind top 10 for CAP or ENT not already included.
Stage 4 rule (coordinator judgement, documented per cluster below): near-duplicates found independently by both blind
scorers are merged into one finalist; one finalist per distinct business model; at least one employment/apprenticeship
pathway; at least one acquisition pathway. Benchmarks are deep-dived because the brief asks direct questions about them
(equipment finance, UGC/AI advertising, e-commerce) even though they did not rank in the top 25.
Writes research/screening/stage3_selected.csv, stage4_finalists.json, stage_status.json.
"""
import csv, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCR = os.path.join(ROOT, "research", "screening")
rows = list(csv.DictReader(open(os.path.join(SCR, "stage3_blind_combined.csv"))))
by = {r["id"]: r for r in rows}
rk = lambda r, k: int(r["rank_" + k]) if r.get("rank_" + k) else 999

s3 = [r["id"] for r in rows if rk(r, "COMBINED") <= 25]
for k in ("CAP", "ENT"):
    for r in rows:
        if rk(r, k) <= 10 and r["id"] not in s3:
            s3.append(r["id"])

FINALISTS = {
    "F01": dict(ids=["T23-001"], name="Niche bookkeeping + payroll-admin + tax firm for owner-operated trades businesses",
                why="Blind combined #1; top-5 on both CAP and ENT; recurring; rolls up (accounting-practice M&A)."),
    "F02": dict(ids=["T21-004"], name="Fire-extinguisher / life-safety inspection route (Illinois)",
                why="Blind combined #2, ENT #2, rank range 1-4 under every ENT weighting; mandated recurring demand; route roll-up comps."),
    "F03": dict(ids=["T22-003", "T04-012", "T04-001", "T04-002", "T04-003"],
                name="Licensed P&C producer -> own agency -> acquire retiring books (insurance-agency roll-up)",
                why="Blind combined #3 (T22-003) and ENT #1 (T04-012); five near-duplicates from two teams merged; licence available at 18."),
    "F04": dict(ids=["T14-001", "T13-004", "T14-002"], name="Pay-per-held-meeting B2B appointment setting (niche: lab-equipment vendors / P&C agencies / MSPs)",
                why="Blind CAP #1 (rank 1-2 in every CAP weighting); three near-duplicates merged; fastest cash."),
    "F05": dict(ids=["T13-001"], name="Flat-fee Google Local Services Ads + Google Ads management for home-service contractors",
                why="Blind CAP #2 (rank 1-4 in every CAP weighting); recurring retainers."),
    "F06": dict(ids=["T11-001", "T05-001", "T27-003"], name="Used / refurbished laboratory equipment recommerce (consignment -> buy-test-resell)",
                why="Three teams proposed it independently; blind combined #7-9; uses founder's chemistry/lab knowledge; the inventory model makes capital use predictable."),
    "F07": dict(ids=["T21-002", "T21-001"], name="Lab calibration & certification services (pipette/balance calibration -> biosafety-cabinet/fume-hood certification)",
                why="Blind combined #6 and #19; mandated recurring; founder-fit (lab science); ISO 17025 moat."),
    "F08": dict(ids=["T08-002", "T08-001"], name="Credentialing -> specialty billing/RCM for small outpatient practices",
                why="Blind ENT #6 (T08-002) and CAP #7 (T08-001); credentialing is the entry offer, billing the recurring core; healthcare-adjacent founder."),
    "F09": dict(ids=["T06-001", "T06-003"], name="Small-commercial janitorial (sell contracts, subcontract delivery) in Champaign-Urbana",
                why="Blind combined #10 and #17; local, testable in weeks; the classic sales-led service aggregator."),
    "F10": dict(ids=["T22-006", "T22-001"], name="Employee-to-owner: work at a retiring owner's route business (e.g. pest control), then SBA/seller-financed buyout -> platform",
                why="Blind combined #11 and ENT #4; the brief requires an employment/apprenticeship pathway and an acquisition path; SBA SOP 50 10 8.1 favours insider buyouts."),
}
BENCHMARKS = {
    "C01": dict(ids=["T02-001", "T01-001", "T01-005"], name="Equipment-finance / commercial-loan / factoring brokerage (prior Atlas recommendation)",
                why="Brief asks directly whether equipment finance beats other middleman models. Blind rank 41 (T02-001), 61, 36."),
    "C02": dict(ids=["T10-001", "T09-003", "T09-006"], name="UGC / AI-video (Higgsfield-class) creative-testing studio",
                why="Brief asks directly whether UGC/AI advertising is attractive. Blind rank 40, 37, 42."),
    "C03": dict(ids=["T12-001", "T11-002", "T11-003"], name="Real e-commerce: own-made consumable brand vs authorised marketplace reseller vs B2B consumables delivery",
                why="Brief asks directly about e-commerce. Blind rank 34, 60, 32."),
}
in_final = {i for f in list(FINALISTS.values()) + list(BENCHMARKS.values()) for i in f["ids"]}

status = {}
for r in rows:
    i = r["id"]
    if any(i in f["ids"] for f in FINALISTS.values()):
        fid = [k for k, f in FINALISTS.items() if i in f["ids"]][0]
        status[i] = dict(stage="Stage 4 finalist " + fid, reason=FINALISTS[fid]["why"])
    elif any(i in f["ids"] for f in BENCHMARKS.values()):
        fid = [k for k, f in BENCHMARKS.items() if i in f["ids"]][0]
        status[i] = dict(stage="Stage 4 benchmark " + fid, reason=BENCHMARKS[fid]["why"])
    elif i in s3:
        status[i] = dict(stage="Stage 3 (25)", reason=f"blind combined rank {r['rank_COMBINED']}; not a finalist: "
                         "lower than the cluster representative or a narrower variant of a finalist; see stage3_selected.csv")
    else:
        status[i] = dict(stage="Stage 2 (75) - cut at Stage 3",
                         reason=f"blind combined rank {r.get('rank_COMBINED')} (CAP {r['CAP']}, ENT {r['ENT']}); blind y3 owner income "
                                f"A ${r['y3_blind_A']} / B ${r['y3_blind_B']}" + (f"; fatal flaw: {r['fatal_A']}" if r.get("fatal_A") else ""))

NOT_FINAL_REASON = {
    "T27-001": "Water treatment: strong ENT but needs chemical-programme expertise and a supplier relationship; Legionella liability; parked as Pathway-C extension of F07.",
    "T17-001": "Insurance back-office desk: subsumed by F03 (same buyer) and F04 (appointment-setting variant).",
    "T07-001": "Lab/QC recruiting: placement fees good but blind ENT rank 36-41; kept as an alternative inside F06/F07's lab network.",
    "T23-002": "R&D tax-credit studies: needs CPA/EA sign-off and technical writing credibility; overlaps F01.",
    "T18-001": "Student-rental make-ready crews: seasonal (August) concentration; overlaps F09.",
    "T17-019": "White-label AI automation for MSPs: low defensibility per both blind scorers.",
    "T14-009": "Public-records datasets: low ENT, data freely available.",
    "T20-001": "Freight agent: host-broker split and 2023-26 freight recession; lower than F04 for the same selling skill.",
    "T03-003": "Transaction coordination: cash-flow only, ceiling ~$35k/yr per blind scorers.",
    "T22-001": None,
}
with open(os.path.join(SCR, "stage3_selected.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["id", "name", "blind_rank_combined", "CAP_blind", "ENT_blind", "cap_rank_range", "ent_rank_range",
                "y3_blind_A", "y3_blind_B", "stage4_outcome", "reason"])
    for i in sorted(s3, key=lambda x: rk(by[x], "COMBINED")):
        r = by[i]
        out = status[i]["stage"]
        reason = status[i]["reason"] if i in in_final else (NOT_FINAL_REASON.get(i) or status[i]["reason"])
        if i not in in_final and NOT_FINAL_REASON.get(i):
            status[i]["reason"] = NOT_FINAL_REASON[i]
        w.writerow([i, r["name"], r["rank_COMBINED"], r["CAP"], r["ENT"], r["cap_rank_range"], r["ent_rank_range"],
                    r["y3_blind_A"], r["y3_blind_B"], out, reason])
json.dump(dict(finalists=FINALISTS, benchmarks=BENCHMARKS), open(os.path.join(SCR, "stage4_finalists.json"), "w"), indent=1)
json.dump(status, open(os.path.join(SCR, "stage_status.json"), "w"), indent=1)
print("stage3", len(s3)); print(sorted(s3, key=lambda x: rk(by[x], "COMBINED")))
missing = [i for i in in_final if i not in by]
print("finalist ids not in blind set:", missing)
