#!/usr/bin/env python3
"""Compile deliverable 09 (independent red-team audit + team responses + revised ranking inputs).

Hand-written synthesis lives in deliverables/09_INDEPENDENT_RED_TEAM_AUDIT/_synthesis.md (coordinator); this script
appends the per-option verdict/response table, the PARK bias check, and the five red-team reports verbatim, plus each
analyst's response hand-back.
"""
import json, os, glob, csv

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "deliverables", "09_INDEPENDENT_RED_TEAM_AUDIT")
os.makedirs(OUT, exist_ok=True)
dt = {}
for r in json.load(open(os.path.join(ROOT, "deliverables", "08_FINANCIAL_MODELS", "Atlas60M_Decision_Table.json"))):
    dt.setdefault(r["id"], {})["ft" if r["founder_case"].startswith("full") else "st"] = r
an = {r["id"]: r for r in json.load(open(os.path.join(ROOT, "deliverables", "08_FINANCIAL_MODELS", "comparison_metrics.json")))
      if r["inputs"] == "analyst" and r["scenario"] == "Base"}
k = lambda v: "—" if v is None else f"${v/1e3:,.0f}k"

lines = []
syn = os.path.join(OUT, "_synthesis.md")
if os.path.exists(syn):
    lines.append(open(syn).read().rstrip() + "\n")

lines.append("\n## A. Every option: red-team verdict, analyst response and corrected numbers\n")
lines.append("Analyst base = deep-dive analyst's original inputs. Corrected = red-team input corrections + coordinator harmonisation "
             "(08 README). Year-3 SDE shown for the student founder; full-time = founder full-time from year 2. "
             "'Analyst revised' is the analyst's own number after reading the critique (free text, E).\n")
lines.append("| ID | Red-team verdict | Analyst response | Analyst base y3 | Corrected y3 (student) | Corrected y10 (student) | Corrected y3 (full-time) | Analyst revised y3 |")
lines.append("|---|---|---|---|---|---|---|---|")
for d in sorted(glob.glob(os.path.join(ROOT, "research", "deep_dives", "*", "red_team_critique.json"))):
    fid = d.split(os.sep)[-2]
    crit = json.load(open(d))
    v = "; ".join(f"{i['red_team']}: {i.get('verdict')}" for i in crit["red_team_items"])
    rp = os.path.join(os.path.dirname(d), "response_to_red_team.json")
    resp = json.load(open(rp)) if os.path.exists(rp) else {}
    rev = resp.get("revised_base_y3_sde_estimate")
    if isinstance(rev, dict):
        rev = rev.get("value") or rev.get("point") or json.dumps(rev)[:60]
    rev = str(rev or "pending")[:70].replace("|", "/")
    st, ft = dt.get(fid, {}).get("st", {}), dt.get(fid, {}).get("ft", {})
    lines.append(f"| {fid} | {v} | {resp.get('overall', 'pending')} | {k(an.get(fid, {}).get('sde_y3'))} | {k(st.get('sde_y3'))} | "
                 f"{k(st.get('sde_y10'))} | {k(ft.get('sde_y3'))} | {rev} |")

lines.append("\n## B. Stage-2 selection-bias check (RT4 finding)\n")
ps = json.load(open(os.path.join(ROOT, "research", "screening", "park_summary.json")))
lines.append(f"RT4 found Stage 2 admitted only team-ADVANCE records. The coordinator sent the 40 highest author-scored PARK "
             f"business records, anonymised and shuffled, to both blind scorers on the original calibration "
             f"(tools/park_combine.py). Mean author-minus-blind gap for these PARK records: +{ps['mean_author_minus_blind']} "
             f"(ADVANCE records: about +0.85). Records that would have entered Stage 3 (rank among the original 76):\n")
lines.append("| ID | Name | Blind combined | Would-be rank | Disposition |")
lines.append("|---|---|---|---|---|")
disp = {"T14-004": "Same model as F05 (Google LSA for contractors): no new deep dive",
        "T27-009": "Distinct: deep-dived as R04", "T05-004": "Distinct: deep-dived as R05",
        "T04-018": "Merged into R03 (insurance-agency back office)",
        "T23-004": "Practice acquisition = F01's long-term path; covered in 13 roadmap",
        "T22-008": "Practice acquisition = F01's long-term path; covered in 13 roadmap",
        "T21-018": "Fire/calibration acquisition = F02/F07 acquisition leg (RT3 deal table)",
        "T22-002": "Fire/life-safety acquisition = F02 acquisition leg (RT3 deal table)",
        "T14-010": "Outbound infrastructure service: commodity, below F04 on both scorers' rationale; not deep-dived",
        "T13-014": "Upwork PPC freelancing: a wage; not deep-dived"}
for rid, name, c, rank in ps["would_enter"]:
    lines.append(f"| {rid} | {name[:90]} | {c:.2f} | {rank} | {disp.get(rid, '')} |")

lines.append("\n## C. The five red-team reports (verbatim as compiled)\n")
for p in sorted(glob.glob(os.path.join(ROOT, "research", "red_team", "RT*", "RED_TEAM_REPORT.md"))):
    body = open(p).read().split("\n")
    body = [l for l in body if not l.startswith(">")]
    lines.append("\n".join("#" + l if l.startswith("#") else l for l in body))
lines.append("\n## D. Analyst responses (verbatim hand-backs; structured versions in research/deep_dives/<ID>/response_to_red_team.json)\n")
for p in sorted(glob.glob(os.path.join(ROOT, "research", "deep_dives", "*", "RESPONSE_TO_RED_TEAM.md"))):
    body = [l for l in open(p).read().split("\n") if not l.startswith(">")]
    lines.append("\n".join("##" + l if l.startswith("#") else l for l in body))
open(os.path.join(OUT, "09_INDEPENDENT_RED_TEAM_AUDIT.md"), "w").write("\n".join(lines) + "\n")
print("written", sum(len(l.split()) for l in lines), "words")
