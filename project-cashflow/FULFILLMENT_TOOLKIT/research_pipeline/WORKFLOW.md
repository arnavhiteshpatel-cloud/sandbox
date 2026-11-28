# Research deliverable workflow: brief → delivered PDF + XLSX

Each stage says who does it, the tool or prompt, and how long *you* spend. Claude runs every stage marked **C**. You only touch the stages marked **You**.

| # | Stage | Who | Tool / prompt | Your minutes |
|---|-------|-----|---------------|-------------:|
| 1 | Requirement intake | You forward the client's answers. C normalises them | `CLIENT_INTAKE/INTAKE_FORM.md` → `new_research_job.py` | 3 |
| 2 | Scope definition | C drafts, You approve and send | `CLIENT_INTAKE/SCOPE_CONFIRMATION_TEMPLATE.md` | 5 |
| 3 | Research planning | C | `RESEARCH_PLAN.md` (package-specific) + prompt P1 below | 0 |
| 4 | Data collection | C (subagents in parallel per competitor/topic) | prompt P2 → `evidence.jsonl` | 0 |
| 5 | Source verification | C | `QUALITY_CONTROL/qc.py sources` + prompt P3 | 0 |
| 6 | Data cleaning | C | pandas / `clean_table.py` | 0 |
| 7 | Analytical processing | C | prompt P4 (findings → implications), scoring models in Python | 0 |
| 8 | Spreadsheet creation | C | `render.py` companion XLSX; formula models + `recalc.py` | 0 |
| 9 | Report writing | C | prompt P5 (style rules) → `spec.json` | 0 |
| 10 | Visual design | C | `svgcharts.py` + `render.py` (cover, figures, tables, sources) | 0 |
| 11 | Independent internal review | C (fresh subagent) | `QUALITY_CONTROL/INDEPENDENT_REVIEW_PROMPT.md` | 0 |
| 12 | Numerical verification | C, then You recompute 2 numbers | `qc.py`, workbook | 5 |
| 13 | Editorial review | You | read exec summary + spot-check 5 sources (`QC_CHECKLIST.md` Layer 3) | 15–30 |
| 14 | Final preparation | C | re-render, `qc.py all` blockers = 0, delivery note | 0 |
| 15 | Delivery | You send (platform or email) | `DELIVERY_NOTE.md` | 3 |
| 16 | Revision handling | C drafts changes, You approve | same job folder; re-run 9–14 | 5–15 |

**Your total per standard package: about 35–60 minutes** (plus client messages). Claude's elapsed time: 1–3 hours of autonomous work.

## Stage prompts (paste into Claude Code inside the job folder)

**P1 Plan:** "Read brief.json and RESEARCH_PLAN.md. List the exact facts to collect per question, the best primary source for each, and what would make each question unanswerable. Propose the competitor/company list if the brief doesn't fix one. Output: an updated RESEARCH_PLAN.md with a checklist."

**P2 Collect:** "For each checklist item, find the fact on the best available public source. Append one line per fact to evidence.jsonl with id, claim, value, url, verbatim quote, publisher, title, accessed (today), source_type, confidence. Never write a value you didn't see on the page. If not found, log claim with value 'not publicly available' and the URLs you checked. Use parallel subagents, one per company."

**P3 Verify:** "Run `python3 ../../QUALITY_CONTROL/qc.py sources spec.json` once spec exists. Before that, re-open every evidence URL with confidence below high, confirm the quote, and downgrade or remove anything you can't confirm."

**P4 Analyse:** "From evidence.jsonl only, produce findings (what is true, cited by evidence id), comparisons (tables), and implications for the decision in brief.json. Every implication must reference at least one finding. Flag weak evidence explicitly."

**P5 Write:** "Fill build.py's spec: an executive summary (headline + 4–5 bullets + 3–4 KPIs), sections with tables and charts (svgcharts), a 'What this means for you' callout per section, methodology, limitations. Style: plain, specific sentences. Numbers with units and dates. No generic phrases (see qc.py GENERIC). Cite with cite('E#'). Then run build.py and `qc.py all output/deliverable --spec spec.json`, fix all warnings, and re-run."

## Recurring jobs
Monthly monitors use `FULFILLMENT_TOOLKIT/monitor/` (snapshot → diff → change log). The monthly report is the same pipeline with stages 3–4 replaced by `monitor.py run`.
