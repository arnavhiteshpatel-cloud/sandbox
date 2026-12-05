# 05 Software

Five working systems. Each one:
- runs on your own computer with no paid services, no API keys and no AI model;
- is deterministic, so the same inputs always give the same outputs;
- has its own README with install steps, tests and limits.

Nothing in this list is a dashboard over synthetic data. The Atlas simulator's practice cases are generated, and they are labelled as such.

| System | Path | What it does | Tech | Tests | Audit status | Status |
|---|---|---|---|---|---|---|
| **Signal Engine** | `software/signal_engine/` | Daily public-record ingest (FMCSA, USAspending, Chicago permits/licenses, Louisville permits) → entity resolution → explainable lead scores → CLI, CSV, digest, dashboard | Python 3.9+, stdlib, SQLite | 26 pass | SE-01..12 and N-1/2/6 fixed, regression test for each; see 09 | Internal Atlas prospecting |
| **Atlas Workbench** | `software/atlas_workbench/` | Single offline HTML: payment calculator (advance payments, residuals), spread commission, funder match over 36 real funders, deal-structuring simulator, objection scripts, local pipeline | Vanilla JS; `build.py` embeds the funder CSV | 33 pass | Finance maths verified independently; AW-01..05 fixed; see 09 | Daily Atlas tool |
| **eCPR converter** | `software/ecpr_converter/` | Single offline HTML: certified-payroll CSV → California DIR eCPR V2 XML + summary CSV; validation by row number | Vanilla JS | 40 pass; XSD-valid; byte-identical to DIR's sample | Built by a separate builder and tested against the official schema; see 09 | E02 validation asset (not published) |
| **Acquisition evaluator** | `software/acquisition_evaluator/` | `acqeval evaluate listing.json`: conservative SDE, risk-adjusted multiple (capped at 2.5x), max bid, verdict, due-diligence plan. `acqeval screen listings.csv`: bulk red-flag screen | Python stdlib | 24 pass | AE-01..04 and N-3/4/5 fixed; see 09 | Use for single listings, with human review |
| **Opportunity DB builder** | `software/opportunity_db/build_master.py` | Merges every research team's JSONL, applies red-team overrides and hand scores (`coordination/score_overrides.json`), writes SQLite + XLSX + CSV | Python + openpyxl (XLSX only) | Rerun to verify | — | Re-run when evidence changes |

Also delivered: `deliverables/10_financial_dashboard.html`. It is a single offline HTML page with four adjustable scenario models (Atlas 5-year, E02 SaaS, micro-acquisition, signal funnel), checked in headless Chromium with no console errors.

## Install everything (macOS)

```bash
git clone <this repo> && cd sandbox/profit-engine
# Signal Engine
cd software/signal_engine && python3 -m venv .venv && source .venv/bin/activate && pip install -e . && cd ../..
# Workbench, eCPR converter, dashboard: just open the HTML files
open software/atlas_workbench/dist/atlas_workbench.html
open software/ecpr_converter/dist/ecpr_converter.html
open deliverables/10_financial_dashboard.html
# Acquisition evaluator
cd software/acquisition_evaluator && python3 -m acqeval evaluate examples/saas_example.json
```

## Run all tests

```bash
cd software/signal_engine && python3 -m pytest -q tests
cd ../acquisition_evaluator && python3 -m pytest -q tests
cd ../atlas_workbench && node --test tests/*.test.js
cd ../ecpr_converter && npm test
```

The test commands need pytest (`pip install pytest`) and Node 18 or newer.

## How it survives without Claude
- No runtime calls to any AI model, paid API or hosted service. Public data APIs are the only network dependency, and only for the Signal Engine.
- Every rule is plain text you can edit:
  - Signal Engine: `config/sources.json` and `config/scoring.json`
  - Workbench: `research/L_atlas/funders.csv`
  - Evaluator: `data/valuation_factors.json`
  - Master DB: `coordination/score_overrides.json`
- When a data source changes, the Signal Engine fails loudly ("source fields missing") rather than silently. `signalengine status` shows which source failed.
