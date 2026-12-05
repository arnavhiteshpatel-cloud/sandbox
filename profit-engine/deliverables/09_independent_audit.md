# 09 Independent audit (commercial + technical)

All reviewers worked separately from the people who did the research or wrote the code. They inspected primary evidence or ran the code themselves. Full reports:

- **Commercial red teams:** `research/RT_redteam/RT1_drop_benchmarking.md`, `RT2_trucking_permits.md`, `RT3_category_b.md`
- **Technical audit:**
  - `09_audit_technical_raw.md` (first pass)
  - `09_audit_reverification.md` (re-check after fixes)
  - `09_audit_repro/` (runnable reproductions)

## A. Commercial audit: red teams

| Red team | Finalists attacked | Verdict | Decisive evidence (label) |
|---|---|---|---|
| RT1 | M01 DROP data-broker compliance | **REJECT** | ≥4 vendors (DataGrail, Mine, Ketch, OneTrust) shipped DROP support before 2026-08-01. DataGrail open-sourced the hashing code and a mock server. Manual upload is allowed. 68% of registry contacts are privacy-intake inboxes, not buyers (observed). |
| RT1 | M02 benchmarking non-compliance rescue | **REJECT** | Seattle publicly warns owners about solicitors. The city help desk and utility auto-upload are free. Fines are small (observed / third_party). |
| RT2 | B-OPP-01 pending-authority trucking leads | **REJECT** | New Authority Leads already sells pending applications plus X-dates at $79/state or $249 nationwide; CarrierOk charges $149–499; ~35 Apify actors sell records for $0.0016–0.02 each (observed). |
| RT2 | B-OPP-02 permit alerts | **REJECT** | Chicago Cityscape $75–125/mo with pre-permit data; ConstructConnect $129–199 (observed). |
| RT3 | Atlas + Workbench + Signal Engine | **BUILD AND LAUNCH**, dealer-led (70/100) | Revenue per deal with no cost of goods or credit risk; under $75k capital. Weaknesses: the signal channel's estimated acquisition cost is $1.1–4.5k per funded deal against $300–800 through dealers. `fleet_growth` had produced 0 signals. Start-up truckers are restricted by funders (observed funders.csv). |
| RT3 | D-01/D-02 procurement reseller | **REJECT** (55) | 68% of GovParts' FY26 dollars are awards ≥$44k (observed). CMMC applies to DoD awards above the micro-purchase threshold (32 CFR 170.3, observed). DFARS 252.246-7008 counterfeit-parts traceability (observed). 41 of 50 sampled micro-awards had no set-aside (observed). |
| RT3 | F-01 $25–100k SaaS purchase | **REJECT** as Category B (43) | All 30 logged listings carried red flags. Empire Flippers: 17 SaaS sales since 2023 (observed). Our evaluator bid 3.12x, above our own 2.5x rule; fixed. |

**What the red teams changed:**
- Overrides to 7 verdicts.
- Signal Engine scoring changes:
  - start-up authorities and single trucks dropped;
  - awards over $2M down-weighted;
  - a new re-registration check, which flagged 35 of 183 multi-truck "new" fleets.
- Two evaluator fixes.
- They are why the executive report recommends no Category A launch.

**Commercial limits:**
- The shared web-search budget ran out before the red teams started, so they fetched known URLs directly.
- California statute text and the FCC TCPA page were behind bot walls.
- No forum or review evidence of buyer pain was collected (403s).
- Rep productivity and dealer conversion rates are estimates; no public data exists.

## B. Technical audit

**First pass** (independent auditor, 2026-12-05):

| System | Findings |
|---|---|
| Signal Engine | 1 critical, 7 major |
| Atlas Workbench | 3 major |
| Acquisition evaluator | 2 major |
| Documentation | 1 major (no READMEs) |

**Verified correct on the first pass:**
- Finance maths, re-derived independently to 1e-6.
- Parameterised SQL.
- Idempotent re-runs.
- Stdlib-only portability on Python 3.9, 3.10 and 3.13.
- Record-level provenance for FMCSA, USAspending and Chicago.

**Fixes applied** (by the coordinator and a separate helper, not the auditor):

| ID | Severity | Defect | Fix | Regression test |
|---|---|---|---|---|
| SE-01 | critical | Only the first contact on each permit got a signal | Unique key now includes entity; table migrated in place; `reprocess` recovered **1,321** permit-contact signals | yes |
| SE-02 | major | False merges across conflicting USDOT numbers; legal words stripped mid-name | Conflict-safe resolution; IDs never overwritten; suffixes stripped only at the end | yes |
| SE-03 | minor | Near-duplicates missed | Synonym map, '&'/AND removed, phone match; `renormalize` merged 161 duplicates | yes |
| SE-04 | major | CSV formula injection | Formula-safe export | yes |
| SE-05/06/09 | major/minor | Unsafe or broken dashboard links; script breakout; wrong row count | http(s)-only links; per-permit Louisville URL; full JSON escaping; "1500 of N" label | yes |
| SE-07 | major | Individuals scored as leads | Sole proprietors excluded from scoring by default (registry org form overrides the name check) | yes |
| SE-08 | major | Schema changes failed silently | Loud failure on schema change (USAspending, Socrata, FMCSA) | yes |
| SE-10 | minor | Suppressed signals still applied penalties | Flags only from scoring signals | yes |
| SE-11 | minor | Unindexed ID lookup | Indexed `entity_ids` table | indirectly |
| SE-12 | minor | `daily` output location, email crash, STARTTLS only, `mark` accepted bad ids | Outputs next to DB; email errors contained; SSL option; `mark` validates ids | CLI smoke test |
| AW-01 | major | Substring state and equipment matching | Structured state sets; whole-word equipment; ambiguous → "check" | yes (all repro cases) |
| AW-02/03 | major | Silent import corruption; export injection | Import validation with a rejected-rows list; formula-safe export | yes |
| AW-04 | minor | Residual on amount financed instead of equipment cost | Residual on equipment cost | yes |
| AW-05 | minor | Edge cases | Wide implied-rate search; "not achievable"; tab fallback; corrupt-storage recovery; URL scheme check | yes |
| AE-01 | major | Max bid depended on the seller's ask | Price band chosen from the buyer's own value | yes |
| AE-02 | major | Bulk screen mistyped businesses and missed restrictions | Explicit type map; restricted-keyword scan of title/type/notes; no bid when ruled out; CSV regenerated and test-locked | yes |
| AE-03 | minor | Method deviations | 2.5x cap documented; small-band rule SaaS-only | yes |
| AE-04 | minor | Unknown verifiability said "proceed" | UNVERIFIED verdict; hurdle defined above $100k; input validation | yes |
| DOC-01 | major | No READMEs | READMEs for all systems, plus 05 and 12 | — |

**Test counts after all fixes (first pass and re-verification):**

| System | Tests passing |
|---|---|
| Signal Engine | 26 |
| Atlas Workbench | 33 |
| Acquisition evaluator | 24 |
| eCPR converter | 40, including DIR XSD validation and a headless browser run |

**Re-verification by the original auditor:** see `09_audit_reverification.md`. Its verdicts are summarised in the next section.

## C. Re-verification result

The original auditor re-checked every fix on copies of the live data (`09_audit_reverification.md`).

**Result:** 20 of 22 findings FIXED, 2 PARTIAL (SE-06, SE-07), 0 NOT FIXED, and 8 new defects (N-1 to N-8; one latent major, the rest minor).

**Auditor's verdicts at that point:**

| System | Verdict |
|---|---|
| Signal Engine | Ready for supervised use, once SE-06, SE-07 and N-1 are fixed |
| Atlas Workbench | Ready |
| Acquisition evaluator | Ready, with human review of each listing |
| eCPR converter | Ready. Do one real upload to DIR's portal before launch |
| Dashboard | Usable. Fix N-8 and the 08 text |

**Fixed after the re-verification** (by the coordinator; **not yet re-checked by the auditor**):

| ID | Sev | Fix | Test |
|---|---|---|---|
| SE-06 | major | Re-ingest refreshes `source_url` on existing signals and records; `reprocess --rebuild` re-created all 18 Louisville signals with per-permit links (18 of 18 valid) | yes |
| SE-07 | major | Person check now uses a given-names list and middle initials; business words always win; permit owner fields use a stricter rule. On the live data KENNETH DEAN TAYLOR and ROBERT JAMES BOYD now score 0, and NOYOLA INFRASTRUCTURE, MAYBERRY CONVEYANCE and DIAMOND STRUCTURES score again. The inert FMCSA org override is documented. Still a heuristic: see the engine README | yes |
| N-1 | major | On merge, the most restrictive `lead_status` wins (`do_not_contact` > `ignore` > `won` > … > `new`). A duplicate signal for the same record and type is dropped by design, since both now belong to one entity | yes |
| N-2 | minor | The field check counts a missing key as a schema change only on windows of 25+ rows | yes |
| N-3 | minor | Price-band medians are interpolated between band midpoints, and the small-SaaS weight slides from $35k to $65k. A $50 SDE change now moves the bid by at most ~2.5% (rounding), down from 20% | yes |
| N-4 | minor | Specific types (KDP, SaaS) are matched before the generic "store" rule | yes |
| N-5 | minor | A monthly churn of 0.2–1 triggers a "did you mean %?" warning | yes |
| N-6 | minor | When only email fails, `daily` says so and exits 1 | yes |
| N-7 | minor | `build.py` stops with an error when no funders load (`--allow-empty` overrides) | manual |
| N-8 | minor | Dashboard reps are expected values, not rounded. Conservative Y5 is now $95k and optimistic $791k; base is unchanged at $336k. 01, 03 and 08 now quote the dashboard, and 08's sensitivity reads ±$209k | headless check |
| AW-04 note | — | The `equipmentCost` default is documented in `finance.js` | — |

After these fixes the screened-listings CSV was regenerated; six indicative bids moved by $200–3,600 and no type or verdict changed. The live Signal Engine database was rebuilt for the two permit sources: 134 entities left without signals were removed, and equipment-finance tiers now read B 29, C 332, D 771.

**What this means for you:**
- Everything is usable in its stated scope.
- A second independent re-check of the items above has not been done. If you want one, run `09_audit_repro/run_all.sh` and the four test suites (05).
- Two bugs in the auditor's repro harness were fixed so it runs to the end: a comment on the `for` line of `run_all.sh` swallowed its `do`, and `se_repro.py` stopped at the first schema check that now (correctly) raises. `run_all.sh` also accepts `CHROME=/path/to/chromium`. On 2026-12-05 it ran clean, and every repro shows the fixed behaviour.
- The Signal Engine stays a supervised, internal tool: check each lead's source link and business status before any contact.
