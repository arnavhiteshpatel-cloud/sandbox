#!/usr/bin/env python3
"""Build deliverable databases:
  deliverables/02_MASTER_OPPORTUNITY_DATABASE/Atlas60M_Master_Opportunity_Database.xlsx (+ .csv)
  deliverables/14_SOURCE_DATABASE/Atlas60M_Source_Database.xlsx (+ .csv)

Reads research/screening/{all_records_raw.json, master_scored.csv, stage2_selected.csv, stage3_blind_combined.csv (optional),
stage_status.json (optional: {id: {"stage": "...", "reason": "..."}})} and every sources.jsonl under research/.
"""
import json, csv, os, glob
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCR = os.path.join(ROOT, "research", "screening")
OUT2 = os.path.join(ROOT, "deliverables", "02_MASTER_OPPORTUNITY_DATABASE")
OUT14 = os.path.join(ROOT, "deliverables", "14_SOURCE_DATABASE")
os.makedirs(OUT2, exist_ok=True); os.makedirs(OUT14, exist_ok=True)

raw = json.load(open(os.path.join(SCR, "all_records_raw.json")))
scored = {r["id"]: r for r in csv.DictReader(open(os.path.join(SCR, "master_scored.csv")))}
st2 = {r["id"]: r for r in csv.DictReader(open(os.path.join(SCR, "stage2_selected.csv")))}
p3 = os.path.join(SCR, "stage3_blind_combined.csv")
st3 = {r["id"]: r for r in csv.DictReader(open(p3))} if os.path.exists(p3) else {}
ps = os.path.join(SCR, "stage_status.json")
status = json.load(open(ps)) if os.path.exists(ps) else {}
notsel = {r["id"]: r for r in csv.DictReader(open(os.path.join(SCR, "stage2_not_selected.csv")))}

HDR = Font(bold=True, color="FFFFFF"); FILL = PatternFill("solid", fgColor="1F3864")


def s(v):
    if v is None:
        return ""
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False)
    return v


def sheet(ws, header, rows, widths=None):
    ws.append(header)
    for c in ws[1]:
        c.font = HDR; c.fill = FILL; c.alignment = Alignment(wrap_text=True, vertical="top")
    for r in rows:
        ws.append([s(x) for x in r])
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = ws.dimensions
    for i, h in enumerate(header, 1):
        ws.column_dimensions[get_column_letter(i)].width = (widths or {}).get(h, 14 if len(h) < 14 else min(40, len(h) + 2))


def num(x):
    try:
        return round(float(x), 3)
    except (TypeError, ValueError):
        return None


# ---------- master DB ----------
def category(r):
    t = r["_team_folder"]
    return "investment" if t.startswith("T26") else ("employment/career" if t.startswith(("T15", "T25")) else "business")


master_hdr = ["id", "team", "category", "name", "final_stage", "stage_reason", "team_verdict", "disqualified_by_team_flags",
              "CAP_author", "ENT_author", "CAP_blind", "ENT_blind", "blind_combined_rank", "cap_rank_range_blind",
              "ent_rank_range_blind", "y3_owner_income_low", "y3_owner_income_base_author", "y3_owner_income_high",
              "y3_base_blind_A", "y3_base_blind_B", "time_to_first_revenue_months", "startup_capital_usd",
              "capital_to_scale_usd", "recurring", "evidence_grade", "risk_regulatory", "risk_ethical", "risk_financial",
              "risk_operational", "risk_notes", "blind_fatal_flaw_A", "blind_fatal_flaw_B", "description", "who_pays",
              "why_they_pay", "price_evidence", "gross_margin", "sales_cycle", "licences_insurance", "competitors",
              "how_incumbents_acquire", "validation_with_1000", "kill_criteria", "realistic_ceiling", "capital_unlocks",
              "recession_behaviour", "exit_path", "key_risks", "failure_modes", "founder_fit_notes", "verdict_reason",
              "source_ids"]
rows = []
for r in raw:
    i = r["id"]; sc = scored.get(i, {}); b = st3.get(i, {}); rf = r.get("risk_flags") or {}
    y3 = r.get("owner_income_y3_usd") if isinstance(r.get("owner_income_y3_usd"), dict) else {}
    if i in status:
        stage, why = status[i]["stage"], status[i].get("reason", "")
    elif i in st3:
        stage, why = "Stage 2 (75) - blind re-scored", "selected: " + st2[i]["selection_reason"]
    elif i in st2:
        stage, why = "Stage 2 (75)", st2[i]["selection_reason"]
    else:
        stage, why = "Stage 1 (screened out)", notsel.get(i, {}).get("elimination_reason", "")
    rows.append([i, r["_team_folder"], category(r), r.get("name"), stage, why, r.get("team_verdict"), sc.get("disqualified"),
                 num(sc.get("CAP")), num(sc.get("ENT")), num(b.get("CAP")), num(b.get("ENT")), num(b.get("rank_COMBINED")),
                 b.get("cap_rank_range"), b.get("ent_rank_range"), y3.get("low"), y3.get("base"), y3.get("high"),
                 b.get("y3_blind_A"), b.get("y3_blind_B"), r.get("time_to_first_revenue_months"),
                 r.get("startup_capital_usd"), r.get("capital_to_scale_usd"), r.get("recurring"),
                 r.get("evidence_grade_overall"), rf.get("regulatory"), rf.get("ethical"), rf.get("financial"),
                 rf.get("operational"), rf.get("notes"), b.get("fatal_A"), b.get("fatal_B"), r.get("description"),
                 r.get("who_pays"), r.get("why_they_pay"), r.get("price_evidence"), r.get("gross_margin"),
                 r.get("sales_cycle"), r.get("licences_insurance"), r.get("competitors"), r.get("how_incumbents_acquire"),
                 r.get("validation_with_1000"), r.get("kill_criteria"), r.get("realistic_ceiling"),
                 r.get("capital_unlocks"), r.get("recession_behaviour"), r.get("exit_path"), r.get("key_risks"),
                 r.get("failure_modes"), r.get("founder_fit_notes"), r.get("verdict_reason"), r.get("source_ids")])
ORDER = {"FINAL": 0, "Stage 4": 1, "Stage 3": 2, "Stage 2": 3, "Stage 1": 4}
rows.sort(key=lambda x: (min([v for k, v in ORDER.items() if str(x[4]).startswith(k)] or [9]), x[12] or 999, -(x[8] or 0)))

wb = Workbook(); ws = wb.active; ws.title = "All_Opportunities"
sheet(ws, master_hdr, rows, {"name": 45, "description": 60, "stage_reason": 45, "final_stage": 26})
ws2 = wb.create_sheet("Funnel")
from collections import Counter
cnt = Counter(x[4] for x in rows)
sheet(ws2, ["stage", "count"], sorted(cnt.items()))
ws3 = wb.create_sheet("By_Team")
tc = {}
for x in rows:
    t = tc.setdefault(x[1], Counter()); t["records"] += 1; t[str(x[6]).upper()[:3]] += 1
    t["stage2"] += 0 if str(x[4]).startswith("Stage 1") else 1
sheet(ws3, ["team", "records", "ADVANCE", "PARK", "REJECT", "reached_stage2"],
      [[k, v["records"], v["ADV"], v["PAR"], v["REJ"], v["stage2"]] for k, v in sorted(tc.items())])
ws4 = wb.create_sheet("Read_Me")
for line in [
    "Atlas-60M master opportunity database. One row per opportunity record produced by the 27 research teams.",
    "CAP = capital-generation score; ENT = enterprise score (weights per the brief). *_author = the proposing team's own scores;",
    "*_blind = mean of two independent blind re-scorers who saw the record without team name, scores or verdict (Stage 2 only).",
    "Ranking from Stage 3 onward uses blind scores, not author scores. Rank ranges show min-max rank across 6 weight variants.",
    "final_stage/stage_reason show how far each record progressed and why it stopped. All income figures are estimates unless",
    "the record cites a graded source; see evidence_grade and source_ids (look up in deliverable 14).",
    "Evidence grades: A primary/official, B association/research, C press/company, D forum/listing, E estimate, U unknown."]:
    ws4.append([line])
wb.move_sheet("Read_Me", -3)
wb.save(os.path.join(OUT2, "Atlas60M_Master_Opportunity_Database.xlsx"))
with open(os.path.join(OUT2, "Atlas60M_Master_Opportunity_Database.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(master_hdr); [w.writerow([s(x) for x in r]) for r in rows]

# ---------- source DB ----------
src_rows = []
for f in sorted(glob.glob(os.path.join(ROOT, "research", "**", "sources.jsonl"), recursive=True)):
    origin = os.path.relpath(os.path.dirname(f), os.path.join(ROOT, "research"))
    for line in open(f):
        line = line.strip()
        if not line:
            continue
        try:
            o = json.loads(line)
        except json.JSONDecodeError:
            continue
        src_rows.append([o.get("id"), origin, o.get("grade"), o.get("title"), o.get("publisher"), o.get("url"),
                         o.get("published_or_observed"), o.get("finding"), o.get("limitations")])
src_hdr = ["source_id", "produced_by", "grade", "title", "publisher", "url", "published_or_observed", "finding", "limitations"]
wb = Workbook(); ws = wb.active; ws.title = "Sources"
sheet(ws, src_hdr, src_rows, {"title": 40, "finding": 70, "url": 40, "limitations": 40})
g = Counter(str(r[2])[:1] for r in src_rows)
ws2 = wb.create_sheet("Grade_Summary")
sheet(ws2, ["grade", "count", "meaning"], [[k, v, {"A": "primary/official", "B": "association/research", "C": "press/company",
                                                     "D": "forum/listing", "E": "estimate", "U": "unknown"}.get(k, "")]
                                          for k, v in sorted(g.items())])
wb.save(os.path.join(OUT14, "Atlas60M_Source_Database.xlsx"))
with open(os.path.join(OUT14, "Atlas60M_Source_Database.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(src_hdr); [w.writerow([s(x) for x in r]) for r in src_rows]
print("master rows", len(rows), dict(cnt)); print("sources", len(src_rows), dict(g))
