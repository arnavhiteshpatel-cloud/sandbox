#!/usr/bin/env python3
"""Render a launch kit (Markdown) for one option from its deep_dive.json, prospects.csv and response_to_red_team.json.
Usage: render_launch_kit.py <ID> <dest.md> [front_matter.md]
The front matter (coordinator-written: why this option, revised test, daily/90-day schedule) is prepended if given."""
import json, csv, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fid, dest = sys.argv[1], sys.argv[2]
front = open(sys.argv[3]).read().rstrip() + "\n\n" if len(sys.argv) > 3 else ""
base = os.path.join(ROOT, "research", "deep_dives", fid)
d = json.load(open(os.path.join(base, "deep_dive.json")))
rp = os.path.join(base, "response_to_red_team.json")
resp = json.load(open(rp)) if os.path.exists(rp) else None
lk = d.get("launch_kit") or {}
o = [front]


def esc(x):
    return str(x if x is not None else "").replace("|", "/").replace("\n", " ")


def table(rows, cols, heads=None):
    if not rows:
        return "_none recorded_\n"
    out = ["| " + " | ".join(heads or cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join(esc(r.get(c)) for c in cols) + " |")
    return "\n".join(out) + "\n"


def bullets(xs):
    return "\n".join(f"- {esc(x)}" for x in (xs or [])) + "\n"


o.append(f"## Source: deep dive {fid} — {d.get('name')}\n")
o.append("Everything below is taken from the deep-dive analyst's structured record (research/deep_dives/"
         f"{fid}/deep_dive.json), followed by the analyst's own revisions after the red-team audit. Grades: A primary · "
         "B association/research · C press/company · D forum/listing · E estimate · U unknown.\n")
o.append("### 1. Business model\n" + esc(d.get("business_model")) + "\n")
o.append("### 2. Ideal customer profiles\n" + table(d.get("icps"), ["name", "firmographics", "pain", "budget_evidence"],
                                                   ["ICP", "Firmographics", "Pain", "Budget evidence"]))
o.append("### 3. Offer\n" + esc(d.get("offer")) + "\n")
pr = d.get("pricing") or {}
o.append(f"### 4. Pricing\n**Our price:** {esc(pr.get('our_price'))}\n\n**Rationale:** {esc(pr.get('rationale'))}\n\n"
         + table(pr.get("competitor_prices"), ["competitor", "price", "grade", "source_id"], ["Competitor", "Price", "Grade", "Source"]))
o.append("### 5. Market and competitors\n" + table((d.get("market") or {}).get("counts"), ["geo", "metric", "value", "grade", "source_id"])
         + "\n" + table(d.get("competitors"), ["name", "pricing", "positioning", "weakness"]))
acq = d.get("acquisition") or {}
o.append("### 6. Acquisition channels (ranked)\n" + table(acq.get("channels_ranked"), ["channel", "why", "cost_per_month", "expected_conversion", "grade"])
         + "\n**Funnel assumptions:** " + esc(json.dumps(acq.get("funnel"))) + "\n")
o.append("### 7. Scripts and templates\n#### Cold-call script\n" + str(lk.get("cold_call_script", "")) + "\n")
for i, e in enumerate(lk.get("cold_emails") or [], 1):
    o.append(f"#### Cold email {i}\n```\n{e}\n```\n")
o.append("#### LinkedIn message\n" + str(lk.get("linkedin_message", "")) + "\n\n#### Voicemail\n" + str(lk.get("voicemail", "")) + "\n")
o.append("#### Discovery questions\n" + bullets(lk.get("discovery_questions")))
o.append("#### Objections and responses\n" + table(lk.get("objections"), ["objection", "response"], ["Objection", "Response"]))
o.append("#### Proposal outline\n" + esc(lk.get("proposal_outline")) + "\n")
o.append("### 8. Fulfilment / operations\n" + table((d.get("operations") or {}).get("steps"), ["step", "who", "hours_per_unit", "tools"]))
o.append("### 9. Suppliers, partners and software\n" + table(lk.get("suppliers_or_partners"), ["name", "role", "source_id"])
         + "\n" + table(lk.get("software_stack"), ["tool", "price", "purpose"]))
o.append("### 10. Regulatory and legal checklist\n" + table(d.get("regulatory"), ["requirement", "authority_or_statute", "founder_can_do_at_19", "cost_usd", "source_id"],
                                                          ["Requirement", "Authority", "Can do at 19?", "Cost $", "Source"]))
ue = d.get("unit_economics") or {}
o.append("### 11. Unit economics (analyst, pre-audit)\n" + table([ue], ["price_per_unit", "variable_cost_per_unit", "gross_margin_pct", "cac", "ltv", "payback_months", "grade"])
         + esc(ue.get("notes")) + "\n")
v = d.get("validation_1000") or {}
o.append("### 12. $1,000 validation test (analyst version; see red-team revisions in section 15)\n" + table(v.get("spend_items"), ["item", "usd", "why"]))
for k in ("day1", "week1", "month1", "day90"):
    o.append(f"**{k}:**\n" + bullets(v.get(k)))
o.append(f"**Continue if:** {esc(v.get('continue_if'))}\n\n**Pivot if:** {esc(v.get('pivot_if'))}\n\n**Kill if:** {esc(v.get('kill_if'))}\n\n"
         f"**Why this tests real demand:** {esc(v.get('why_this_tests_real_demand'))}\n")
o.append("### 13. Weekly schedule and metrics\n" + esc(lk.get("student_weekly_schedule")) + "\n\n"
         + table(lk.get("weekly_metrics"), ["metric", "target"], ["Metric", "Weekly target"]))
o.append("### 14. First 10 actions\n" + "\n".join(f"{i}. {esc(x)}" for i, x in enumerate(lk.get("first_10_actions") or [], 1)) + "\n")
if resp:
    o.append("### 15. Revisions after the independent red-team audit (analyst's own response)\n")
    o.append(f"**Overall:** {resp.get('overall')}. **Revised base year-3 SDE:** {esc(resp.get('revised_base_y3_sde_estimate'))}\n\n"
             f"**Revised verdict:** {esc(resp.get('revised_verdict'))}\n\n")
    o.append(table(resp.get("responses"), ["criticism_or_correction", "position", "evidence", "proposed_value_if_any"],
                   ["Criticism / correction", "Position", "Evidence", "Proposed value"]))
    o.append(f"\n**What would change the analyst's mind:** {esc(resp.get('what_would_change_your_mind'))}\n")
o.append("### 16. Failure modes and what would make this wrong\n" + bullets(d.get("failure_modes")) + "\n" + bullets(d.get("wrong_if")))
pp = os.path.join(base, "prospects.csv")
if os.path.exists(pp):
    rows = list(csv.DictReader(open(pp)))
    o.append(f"### 17. Prospect list ({len(rows)} entries retrieved from public sources; verify before contacting)\n")
    cols = list(rows[0].keys())[:6] if rows else []
    o.append(table(rows, cols))
open(dest, "w").write("\n".join(o))
print(dest, sum(len(x.split()) for x in o), "words")
