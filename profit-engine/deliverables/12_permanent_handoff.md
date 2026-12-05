# 12 Permanent handoff

This file is for you, months from now, without Claude. Everything lives in the git repository `sandbox`, branch `claude/quirky-lovelace-6e696k`, folder `profit-engine/`.

## 1. What to do, in priority order
1. **Atlas (BUILD AND LAUNCH).** Follow `11_first_30_days.md`, then the 90-day tests in `08_atlas_package.md`.
2. **E02 (VALIDATE).** Publish the free eCPR converter once you approve hosting. Judge it at day 60 against `07_customer_acquisition/e02_ecpr_converter_validation.md`.
3. **Everything else waits.** E01, A-01, M03, M04 and F-02 have their next cheap test written in `03_top_opportunities.md`.

## 2. Map of the folder
| Path | What |
|---|---|
| `deliverables/01`–`12` | The reports (start with 01) |
| `deliverables/02_master_opportunity_database/` | All 80 opportunities, evidence, competitors and scores (SQLite, XLSX, CSV) |
| `research/<team>/` | Each team's findings, `opportunities.jsonl` and raw samples. Labels follow `coordination/EVIDENCE_STANDARD.md` |
| `research/RT_redteam/` | Independent red teams RT1–RT3 |
| `software/` | The five systems (see `05_software.md`) |
| `coordination/` | Evidence standard, state log, coordinator overrides and records |

## 3. Routine maintenance
| Cadence | Task | Command / file |
|---|---|---|
| Daily (automatic) | Signal Engine ingest + score + dashboard | launchd job (`software/signal_engine/README.md`) |
| Weekly | Check source health | `signalengine status` |
| Weekly | Log lead outcomes | `signalengine mark <id> <status>` |
| Monthly | Update the Workbench pipeline; export a CSV backup | Workbench → pipeline → export |
| Quarterly | Re-check every funder's public broker page; edit `research/L_atlas/funders.csv`; rebuild the Workbench | `cd software/atlas_workbench && python3 build.py` |
| Quarterly | Re-verify compliance items (MO renewal Jan 31, CA AB 2116, NY disclosures) | `research/L_atlas/compliance.md` |
| After 90 days of outcomes | Retune lead weights; log the change in `_changes` | `config/scoring.json`, then `signalengine score` |
| When evidence changes | Edit overrides; rebuild the master DB | `python3 software/opportunity_db/build_master.py` |

Back up `software/signal_engine/data/signals.db` (git-ignored) with Time Machine or a copy. To rebuild it from scratch: `signalengine ingest --days 30 && signalengine fmcsa-bootstrap && signalengine score`. Your `lead_status` history exists only in this file, so back it up.

## 4. When something breaks
| Symptom | Likely cause | Fix |
|---|---|---|
| `[error] <source>: source fields missing` | The publisher renamed columns | Update field names in `config/sources.json`; `signalengine ingest --source <id> -v`; `signalengine reprocess` |
| `CERTIFICATE_VERIFY_FAILED` on macOS | Python certificates missing | Run "Install Certificates.command" from your python.org install |
| HTTP 429 / timeouts | Rate limit | Already retried with backoff; raise `min_interval` for that source |
| Dashboard empty | No scores yet | `signalengine score` |
| Workbench shows "check manually" for a funder's states | Free-text states in `funders.csv` are ambiguous | Write the states as two-letter codes, or "nationwide except XX, YY" |
| FMCSA dataset retired | DOT moved the data (it did once, in May 2026, to `yu5v-wbh6`) | Find the new dataset id on data.transportation.gov and update `adapters/fmcsa.py` `BASE`/`AUTH` |

## 5. Rules that must not be broken
These are carried over from your brief.
- No message, listing, purchase, bid, offer, contract or registration without your explicit decision. The tools only prepare drafts.
- No scraping of sites whose robots file or terms forbid it. The blocked list is in `research/*/findings.md`: Illinois SOS, Kubota locator, MachineryTrader, IronPlanet search, Google Maps.
- TCPA: hand-dial, scrub against Do Not Call, no autodialed or prerecorded calls to cell numbers. CAN-SPAM on every email.
- Do not market to sole proprietors from public filings without a compliance review. The engine excludes them by default.
- Never claim lender relationships, approval rates or speeds you have not actually set up and seen.

## 6. Known limitations (honest)
- Every profit figure is an estimate. No opportunity has observed revenue yet. Atlas's biggest unknowns, funded deals per dealer and per rep, can only come from your own outreach.
- Several official sites blocked automated fetches: CA legislature/DFPI, Utah DFI, Capterra/G2, DIBBS, GovDeals. Those facts are labelled third_party or unknown.
- The shared web-search budget ran out mid-project. Some competitor scans were cut short; each team's findings note its gaps.
- Signal Engine coverage: six states, five sources. Kansas City, Milwaukee and Indianapolis permit feeds are stale or missing; Iowa's API moved; SAM.gov, OSHA and USPTO need keys you would create.
- `fleet_growth` signals start appearing only in the weeks after the bootstrap.

## 7. If you want to extend it
- **New Socrata or ArcGIS permit/license feed:** add an entry to `config/sources.json` (copy `chi_permits` or `louisville_permits`), then `signalengine ingest --source <id> --days 30 -v`.
- **New need** (e.g. `equipment_rental`): add a block to `config/scoring.json`.
- **New funder:** add a row to `funders.csv`, then `python3 build.py`.
- **New opportunity:** append a JSON line to a team's `opportunities.jsonl` (schema in `EVIDENCE_STANDARD.md`), then rebuild the master DB.
