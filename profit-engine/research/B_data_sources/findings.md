# Team B/I/J/K: Public data sources for lead signals (findings)
Retrieved 2026-12-05. Saved by the coordinator from Team B's hand-back (the team's own write was blocked). Full per-source detail: `source_registry.csv` (41 sources); samples in `raw/`; opportunities in `opportunities.jsonl`.

## Best live endpoints (no key, free, live-tested 2026-12-05)
1. **FMCSA authority history (Motus-era feed):** `https://datahub.transportation.gov/resource/yu5v-wbh6.json`. Daily, to 2026-12-04. Nov-2026 nationwide: 20,613 Pending, 10,942 granted (observed). The old feed `9mw4-x3tu` has nothing after May-2026, so tools still reading it miss new authorities.
2. **FMCSA Company Census:** `az4n-8mr2`. 1,408 new carriers in IL/WI/IN/IA/MO/KY since Nov 1, all with phone (observed).
3. **Chicago building permits** `ydr8-5enu`: daily, owner + contractor; Nov-2026: 2,379 permits, $694M reported cost (observed).
4. **Louisville construction permits (ArcGIS):** `https://services1.arcgis.com/79kfd2K6fskCAkyg/arcgis/rest/services/active_construction_permits/FeatureServer/0/query`. Daily, contractor + project cost.
5. **USAspending new awards** (`date_type: new_awards_only`): 426 new contract awards to Wisconsin businesses in ~5 weeks (observed).
6. **Also usable:** Chicago new business licenses (`r5kz-chrr`, 550 in Nov), Cook County permits (`6yjf-dfxs`) and parcel sales (`wvhk-k5uv`), SBA 7(a) loan data (borrower names, quarterly).

## Broken / blocked (observed)
- Iowa's old Socrata API returns 404 (data moved; no export path found).
- Kansas City: bogus dates (e.g. 3036); contractor-bearing permit dataset stopped May-2025. Milwaukee permit CSV ends 2026-06-15. No Indianapolis permit feed found. St. Louis host timed out (retry).
- SAM.gov, OSHA, USPTO, FMCSA lookup API need free keys the user must create. PatentsView / old USPTO bulk returned 502 at the proxy.
- Illinois prohibits bulk copying from its business search: scraping rejected.
- Chicago's terms require its verbatim disclaimer and include an indemnity clause.

## State business-registry products
| State | Product | Price | Cadence |
|---|---|---|---|
| Wisconsin | New entities (no officers) | $5/month | monthly |
| Wisconsin | UCC filings | $250/weekly file, $500 monthly refresh | weekly/monthly |
| Kentucky | Business records, daily new companies | $2,000/month commercial (rejected for resale economics) | daily |
| Kentucky | UCC filings / images | $1,500 / $300 per month | daily |
| Indiana | Bulk + monthly files | $9,500 + $500/month (third_party; conflicting) | monthly |
| Iowa | Active entities, CC BY | free, no API found | monthly |
| Illinois | Bulk lists by written contract | per contract | — |
| Missouri | No bulk product found | — | — |

## Signal → need → lead time (estimated)
| Signal | Predicts need for | Lead time |
|---|---|---|
| Pending trucking authority | insurance (must be filed before grant), truck finance | weeks ahead of list vendors |
| Permits | subcontractors, materials, equipment rental, builder's risk | days |
| New licenses | merchant services, insurance | same week |
| Federal awards | surety, staffing, working capital | 1–5 days |
| Cook County parcel sales | property insurance, property management | ~5 weeks |
| SBA loans | equipment vendors, lenders | 1–4 months (late) |
| WARN notices | outplacement, asset liquidation | 60 days before layoff |

## Competitor prices
| Vendor | Price | Label |
|---|---|---|
| Shovels (permit API) | Free / $599 / $999 per month | observed |
| ConstructConnect | $129–199/month per market; $10k+/yr Premium | observed |
| Construction Monitor | not published; 2012: $96/month | third_party |
| Dodge, BuildCentral | quote only | unknown |
| Apify FMCSA lead actors | $4 per 1,000 records | observed |
| Apify new-business actors | $1.25–4 per 1,000 | third_party |
| Salesgenie | from $99/month | third_party |
| GovSpend | ~ $11k/yr median | third_party |
| GovWin | $13k–119k/yr | third_party |

## Opportunities
- **B-OPP-01 (validate):** Midwest new-trucking-authority leads for insurance agents and lenders; competing raw lists ~$4/1,000, so the edge must be timing (pending stage) plus CRM delivery.
- **B-OPP-02 (validate):** permit alerts for Chicago, Cook, Louisville, Rockford at $49–99/month vs Shovels ($599–999) and ConstructConnect ($129–199 per market).
- **B-OPP-03, 04, 06, 10:** more evidence needed. **B-OPP-05:** multi-signal engine — internal use (Atlas).

## Market read
Raw public-record lists are commoditized. Value must come from timing, joining sources, and delivery into the buyer's workflow.
