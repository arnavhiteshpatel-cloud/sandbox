# Portfolio

Every sample is built from public sources (or clearly labelled fictional inputs) and is reproducible with one command. Each one passed the automated QC with zero blockers: citations resolved, every source URL live-checked, no generic language, workbooks recalculated. Each carries a "SAMPLE DELIVERABLE" banner. None is presented as client work.

| # | Sample | Line | What it proves | Files |
|---|---|---|---|---|
| **04** | **Arizona Funders of Hunger Relief & Food Security** (9 pp + workbook) | **PRIMARY** | Parses foundations' own IRS 990-PF filings (782 foundations, 7,570 grants) to find who actually funds a cause, how much, and whether they accept applications. 76% of foundations stating a policy accept no unsolicited applications | `04-grant-funder-report/output/` |
| 01 | Field Service Software: Competitive Intelligence Pack (10 pp + workbook) | Fallback | 5 competitors, 38 live-checked sources, verbatim review quotes, published price ladders, openings for a challenger | `01-competitive-intelligence-fsm/output/` |
| 02 | Plumbing & HVAC Contractors: Market Structure, Growth & Acquisition Landscape (10 pp + workbook) | Fallback | Census CBP/SUSB/permits data → state scorecard with transparent weights, fragmentation, consolidation context | `02-market-opportunity-hvac/output/` |
| 03 | Acquisition Screening Model + memo (177-formula workbook + 5 pp) | Fallback | Formula-driven SBA deal model, sensitivities, memo numbers read from the recalculated workbook; fictional company | `03-acquisition-model/output/` |
| v1 | Data services demos (invoice extraction, data cleanup, weekly report) | Earlier work | Kept for data-service jobs | `data-services-v1/` |

Preview images for marketplace profiles: `*/previews/cover.png` and `*/previews/key_page.png`.

## Rebuild
```bash
python3 PORTFOLIO/04-grant-funder-report/build.py
python3 PORTFOLIO/01-competitive-intelligence-fsm/build.py
python3 PORTFOLIO/02-market-opportunity-hvac/build.py
cd PORTFOLIO/03-acquisition-model && python3 build_model.py && python3 build_memo.py
python3 QUALITY_CONTROL/qc.py all <output stem> --spec <spec.json>
```

## Sharing
- Attach the PDFs to marketplace proposals, or upload the preview images as portfolio items. No public URL is needed.
- If you later want a shareable link, publish privately and decide case by case. Don't push to the public `sandbox` repository.
