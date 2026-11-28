# Fulfilment toolkit

Everything here has been run end to end on the portfolio samples. Python 3.11+ with pandas, openpyxl, xlsxwriter, pdfplumber, pypdf. PDFs use the preinstalled Node Playwright (Chromium). Workbook recalculation uses LibreOffice via the xlsx skill's `recalc.py`.

## Production (primary: grant funder research)
| Tool | What it does | Verified |
|---|---|---|
| `grants/fetch_990pf.py` | IRS master file → state's private foundations → IRS e-file index → downloads the needed XML batches (Deflate64 via `unzip`), extracts only those filings, parses every grant, the "pre-selected only" flag and published application instructions → `foundations.csv`, `grants.csv` | AZ: 10 batches in 26 s → 782 foundations, 7,570 grants |
| `grants/funder_report.py` | Brief parameters (state, cause, keywords, exclusions, client) → scored funder list, open vs relationship funders, peer map, charts → PDF + Excel. Client mode removes the sample-only sections | Reproduces Sample 04 exactly. Second cause (animal welfare) tested |

## Production (shared engine)
| Tool | What it does |
|---|---|
| `report_engine/render.py` | Report spec (JSON) → designed PDF (cover, contents, numbered sections, figures, tables, linked citations, sources) + companion XLSX. White-label mode removes provider branding |
| `report_engine/svgcharts.py` | Print-quality SVG charts: bars, grouped bars, columns, lines, price-ladder dots. Validated categorical palette, thin marks, single axis |
| `research_pipeline/new_research_job.py` | Brief → job folder (brief.json, package-specific RESEARCH_PLAN, evidence log, build.py, delivery note) |
| `research_pipeline/evidence.py` | evidence.jsonl → numbered sources + citation helper |
| `research_pipeline/WORKFLOW.md` | The 16-stage workflow with your minutes per stage and the stage prompts |
| `monitor/monitor.py` | Recurring page snapshots → diff → change log (prices added/removed, keyword lines). Polite, public pages only. Tested with a simulated price change |

## Business tooling
| Tool | Output |
|---|---|
| `build_profitability_tracker.py` | `PROFITABILITY_TRACKER.xlsx` (the operating ledger; rebuilding wipes entries) |
| `build_strategy_workbooks.py` | `BUSINESS_MODEL_COMPARISON.xlsx`, `PRICING_AND_UNIT_ECONOMICS.xlsx`, `PERSONAL_TIME_REQUIREMENTS.xlsx` |
| `build_databases.py` | `IMMEDIATE_PAID_OPPORTUNITIES.xlsx`, `WHITE_LABEL_AGENCY_PROSPECTS.xlsx`, `MONETIZATION_CHANNELS.xlsx`, `RESEARCH_SOURCES.xlsx` |
| `scan_freelancer.py --profile research` / `scan_pph.py --sections …` | Live, read-only marketplace scans → JSONL |
| `rank_opportunities.py` | v1 cross-source ranking (kept) |

## v1 data-service tools (kept)
`invoice_extract.py`, `clean_table.py`, `weekly_report.py`, `preview_xlsx.py`, `new_job.py`, `QA_CHECKLIST.md`, `tests/`.

## Typical grant order (your time ≈ 45–60 min)
```bash
python3 FULFILLMENT_TOOLKIT/grants/fetch_990pf.py --states CO --years 2025 2026 --work /tmp/grants_co --out jobs/<job>/data   # 2 release years → multi-year history
python3 FULFILLMENT_TOOLKIT/grants/funder_report.py --data jobs/<job>/data --state CO --state-name Colorado \
   --cause "Youth Mentoring" --cause-adj "youth-mentoring" --keywords "(mentor|youth|boys|girls|after.?school)" \
   --exclude "(mentor graphics)" --client "<client>" --bmf-count <n> --out jobs/<job>/output/Funder_Report
python3 QUALITY_CONTROL/qc.py all jobs/<job>/output/Funder_Report --spec jobs/<job>/output/spec.json
```
Then do the human gates in `QUALITY_CONTROL/QC_CHECKLIST.md` (spot-check 5 funders against their filings).
