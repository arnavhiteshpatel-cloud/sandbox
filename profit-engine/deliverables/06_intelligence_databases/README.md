# 06 Commercial intelligence databases

Three databases came out of this project. The first is the only one that updates itself.

| Database | Location | Refresh | Purpose |
|---|---|---|---|
| **Signal Engine lead database** | `software/signal_engine/data/signals.db` (git-ignored, rebuilt locally) | daily (`signalengine daily`) | Internal Atlas prospecting: which Midwest businesses show a public sign of an equipment, insurance or working-capital need |
| **Funder database** | `research/L_atlas/funders.csv` (36 funders) and `categories.csv` | manual, quarterly | Atlas funder credit boxes, embedded in the Atlas Workbench |
| **Master opportunity database** | `deliverables/02_master_opportunity_database/` | rerun `software/opportunity_db/build_master.py` | Every opportunity investigated, with evidence, scores and verdicts |

**Why lead contacts are not in git.** The lead database holds business phone numbers and emails copied from public filings. It stays on your computer: the repository is shared infrastructure, and redistributing some sources is restricted (see Licensing). This folder holds statistics, the data dictionary, provenance and two top-40 samples with contacts redacted. Recreate the full data with `signalengine ingest --days 30 && signalengine score`, which takes about 15 minutes.

## Snapshot (2026-12-05, 30-day backfill, after the post-audit rebuild; full numbers in `stats.json`)

- **Volume:** 4,942 source records → 3,701 businesses → 6,110 signals, plus 114,199 FMCSA baseline snapshots.
- **Signals by type:**
  - pending trucking authority: 1,879
  - building permit (every contact on a permit): 1,667
  - new USDOT carrier: 1,167
  - authority granted: 723
  - new business license: 514
  - new federal award: 160
- **Equipment-finance tiers:** A 0, B 29, C 332, D 771. Pending authorities, single trucks and licenses are excluded per red team RT3, and sole proprietors are excluded per audit SE-07.
- **Commercial-insurance tiers:** A 7, B 404, C 1,046, D 1,241.
- **How to read this:** volume is modest, because the strict filters remove most raw records. The value lies in joining several sources and in explained scores, not in list size. Raw lists of this kind sell for about $4 per 1,000 records (observed, Apify). That is why this database is an internal tool, not a product.

## Data dictionary: `signals.db`

### `records`: one row per source row, stored raw (the audit trail)
| Column | Type | Meaning |
|---|---|---|
| id | int | Internal id |
| source_id | text | Source key from `config/sources.json` (`fmcsa_census`, `usaspending_awards`, `chi_permits`, `chi_business_licenses`, `louisville_permits`) |
| source_record_id | text | The source's own id: permit id, `new:<USDOT>`, `auth:<docket>:<status>:<date>`, `upd:<USDOT>:<mcs150 date>`, or the USAspending generated award id |
| fetched_at | ISO time | When first or last fetched |
| record_date | date | Event date at the source |
| source_url | text | Public link to this exact record, where the source has one |
| raw_json | json | The row exactly as received, sorted keys |

Unique key: (source_id, source_record_id).

### `entities`: one row per resolved business
| Column | Meaning |
|---|---|
| id | Entity id. This is what `signalengine mark <id>` uses. |
| norm_name | Normalised name: upper case, trailing legal suffixes stripped, abbreviations expanded, '&'/'AND' removed |
| display_name | Name as first seen |
| state, city, zip | Location (first non-empty seen) |
| email, phone, website | First public business contact seen; never overwritten |
| first_seen, last_seen | When the entity was first and last observed |
| ids_json | Strong identifiers, e.g. `{"usdot": "7832547"}`, `{"uei": "..."}` |

### `entity_ids`: identifier index
(id_key, id_value) → entity_id. Primary key (id_key, id_value). Two entities holding different values for the same id_key are never merged.

### `signals`: one row per (record, signal type, entity)
| Column | Meaning |
|---|---|
| entity_id, record_id, source_id | Which business, which raw record, which source |
| signal_type | `new_motor_carrier`, `fleet_growth`, `authority_pending`, `authority_granted`, `federal_contract_award`, `building_permit`, `business_license` |
| signal_date | Event date (filing, award, permit issue) |
| state, city, zip | Where the event happened (may differ from the entity's address) |
| amount | Power units (FMCSA), award amount in $ (USAspending), reported or project cost in $ (permits) |
| category | Rule-derived industry: food_service, medical, industrial, auto_service, fitness, retail, office, residential, trucking, general |
| title | Human-readable one-line summary |
| details_json | Source-specific fields: role on permit, NAICS and PSC codes, docket, cargo, org form, `flags`, `same_address_carriers` |
| source_url | Link to the record |

Unique key: (source_id, record_id, signal_type, entity_id). Before audit fix SE-01 the key lacked entity_id, which silently dropped every contact after the first on a permit.

### `snapshots`: fleet baselines for growth detection
(source_id, key = USDOT, snapshot_date = MCS-150 date) → value_json `{power_units, drivers, seen}`.

### `scores`: one row per (entity, need), recomputed by `signalengine score`
score (0–100), tier (A/B/C/D), explanation_json (`parts`: points, rule, recency, source URL; `flags`), computed_at.

### `lead_status`: your outcomes
(entity_id, need) → status (`new` … `do_not_contact`), note, updated_at. This table is the training data for retuning weights.

### `runs`, `meta`
Per-source run log (status, counts, error); `meta` holds bootstrap progress.

## Provenance and licensing

| Source | Endpoint | Cadence / lag | Fields used | Terms (label) | Redistribution |
|---|---|---|---|---|---|
| FMCSA Company Census | `data.transportation.gov/resource/az4n-8mr2.json` | daily; new USDOTs within about 1 day | USDOT, legal/DBA name, add date, MCS-150 date, address, phone, email, power units, drivers, operation class, cargo, org form | U.S. DOT open data; U.S. Government work (observed) | Allowed. Contacts are self-reported by carriers, so respect TCPA and CAN-SPAM. |
| FMCSA authority history (Motus) | `datahub.transportation.gov/resource/yu5v-wbh6.json` | daily | docket, USDOT, authority type and status, reason, status change date | U.S. DOT open data (observed) | Allowed |
| USAspending awards | `api.usaspending.gov/api/v2/search/spending_by_award/` | daily; awards appear 1–5 days after signing | award id, recipient, UEI, amount, NAICS, PSC, agency, description, place of performance | Public domain, U.S. Government work (observed) | Allowed |
| Chicago building permits | `data.cityofchicago.org/resource/ydr8-5enu.json` | daily | permit id, type, work description, reported cost, contacts 1–15 (type, name, address) | City of Chicago Data Portal Terms: "as is", requires the City's disclaimer when republishing, includes an indemnity clause (observed, Team B) | Internal use; if republished, include the disclaimer |
| Chicago business licenses | `data.cityofchicago.org/resource/r5kz-chrr.json` | daily | account, legal/DBA name, license description, application type, address | same as above | same as above |
| Louisville construction permits | ArcGIS `services1.arcgis.com/79kfd2K6fskCAkyg/.../active_construction_permits/FeatureServer/0` | daily | permit number, type, work type, contractor, project cost, address | Louisville Metro Open Data. **License text not retrieved (unknown).** | Internal use only until verified |

Rejected or unavailable sources, with reasons, are in `research/B_data_sources/source_registry.csv` (41 sources). Highlights:

- Scraping Illinois SOS is prohibited.
- Kentucky's bulk file costs $2,000/month.
- Iowa's Socrata API now returns 404.
- Kansas City and Milwaukee permit feeds are stale.
- SAM.gov, OSHA and USPTO need keys you would have to create.

## Update procedure

| What | How | When |
|---|---|---|
| Lead database | `signalengine daily` (launchd/cron; see the software README) | Daily |
| Fleet baseline | `signalengine fmcsa-bootstrap` | Once; rerun only after a long gap (90+ days) |
| Weights | Edit `config/scoring.json`, log the change in `_changes`, then `signalengine score` | After 90 days of `mark` outcomes |
| Funder database | Re-check each funder's public page; edit `research/L_atlas/funders.csv`; `python3 build.py` in `software/atlas_workbench` | Quarterly |
| Master opportunity database | Edit `coordination/score_overrides.json` or team JSONL files; `python3 software/opportunity_db/build_master.py` | When new evidence arrives |

## Master opportunity database (deliverable 02): dictionary

`master_opportunities.sqlite` / `.xlsx` / `.csv`. One row per opportunity (80 rows). Key columns:

| Column | Meaning |
|---|---|
| id, team, name, category (A, B, both), vertical | Identity of the opportunity |
| verdict, verdict_source, verdict_reason | Final verdict; whether it comes from the team or from a red-team or coordinator override, and why |
| score_cat_a, score_cat_b, primary_score, score_*_method | Rubric scores (/100). The method is `coordinator` (hand-set, justified in `score_justification`) or `heuristic` (derived from the record's own fields; coarse). Scores are capped at 30 when the verdict is REJECT or a fatal flaw exists. |
| net_monthly_conservative, _base, _optimistic, profit_label, profit_assumptions | Monthly net-profit scenarios. All are estimates with the stated assumptions. |
| hours_per_week, startup_cost_usd, time_to_first_revenue_days, build_effort_days | Operating parameters |
| key_risks, fatal_flaw, next_experiment, confidence | Risk, the cheapest next test, and confidence |
| evidence_count, evidence_observed_or_verified | Evidence quality at a glance |

Other tables (sheets in the XLSX): `evidence` (claim, label, url, retrieved, note), `competitors` (name, price, url), `scores` (per-component points with method), plus a `Rubric` sheet.
