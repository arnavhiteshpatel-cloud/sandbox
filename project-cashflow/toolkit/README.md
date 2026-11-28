# Fulfilment toolkit

Small, tested utilities for the service lines with real buyer demand. Each one has been run end to end on the portfolio data. Python 3.11+, with `pandas`, `openpyxl`, `xlsxwriter`, `pdfplumber` (and optional `anthropic`).

| Tool | Purpose | Status |
|------|---------|--------|
| `scan_freelancer.py` | Live, read-only scan of Freelancer.com projects (public API) → JSONL with bids, budget, age and buyer location/rating | Run 2026-11-28: 465 hits → 327 relevant |
| `scan_pph.py` | Live, read-only scan of PeoplePerHour listings → JSONL with proposal counts and buyer info | Run 2026-11-28: 147 recent jobs → 51 relevant |
| `rank_opportunities.py` | Merges all sources and scores with the brief's weights (assumptions are named constants) → `opportunities/opportunity_database.xlsx` | Working |
| `invoice_extract.py` | Invoice PDFs → validated Excel (Summary / Invoices / Line Items / Exceptions / Method). Deterministic parser plus optional Claude API cross-check (`--llm`) | Tested (`tests/`). The `--llm` path is written against the current SDK but **not yet exercised**: no API key in this environment |
| `clean_table.py` | Clean and de-duplicate any CSV/XLSX with a full change log, duplicate groups and an issues list | Tested on demo 2 (expected counts reproduced exactly) |
| `weekly_report.py` | Order/sales export → one-page weekly Excel report with KPIs, chart and anomaly notes; `--map` renames client columns | Tested on demo 3 (planted anomaly caught; duplicate line excluded) |
| `preview_xlsx.py` | Renders sheets to PNG/HTML from **cached** values (what non-Excel viewers show). Used for QA and portfolio images | Working (uses Node Playwright) |
| `new_job.py` | Scaffolds `jobs/<date>-<slug>/` with REQUIREMENTS, QA (service-specific) and DELIVERY templates. Client inputs are git-ignored | Working |
| `build_tracker.py` | Builds `tracking/cashflow_tracker.xlsx` (pipeline, income, expenses, time, live dashboard, scenario model) | Working. **Rebuilding overwrites entered data**, so only rebuild an empty tracker |
| `QA_CHECKLIST.md` | Mandatory per-service QA gates | — |

## Fulfilment workflow for a won job (target: ≤1.5 h of your time)
1. `python3 new_job.py "<title>" --client "<name>" --value <usd> --type <type> --listing post.txt`
2. Confirm acceptance criteria and AI/data permission with the client (questions are pre-written in REQUIREMENTS.md).
3. Put the client files in `input/` (never committed). Claude adapts the relevant tool and runs it into `output/`.
4. Work through QA.md: Claude runs the automated checks, then you do the spot-checks it lists (about 15–30 min).
5. Send the files with DELIVERY.md filled in. Log your hours.

## Extending
When a job needs something new (a different invoice layout, a Shopify fix, an Apps Script), build it inside the job folder first. Promote it into `toolkit/` only once a second job needs it.
