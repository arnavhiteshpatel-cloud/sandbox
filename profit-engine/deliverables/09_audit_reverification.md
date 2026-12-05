# 09 Addendum: independent re-verification of the audit fixes

**Scope:** commits through aa752d2, plus the new `ecpr_converter`. I did not write this code and did not modify it. All tests ran on copies of `signals.db`. The repro suite is in `09_audit_repro/`; `run_all.sh` now uses `t_pipe2.js`, which tests the app's own export, and `fin.cjs` shows results with and without `equipmentCost`.

## 1. Original findings

| ID | Sev | Status | Evidence |
|---|---|---|---|
| SE-01 | crit | FIXED | 3 contacts now give 3 signals. Live copy: 0 orphans. Owner rules fire 20× vs `contractor_big` 938. |
| SE-02 | major | FIXED | The two entities stay separate and USDOT 111 is kept. No live entity has more than one USDOT. |
| SE-03 | minor | FIXED | 0 same-name duplicate pairs remain. |
| SE-04 | major | FIXED | Export cells are `'`-guarded; 0 of 1,135 `reasons` start with "+". |
| SE-05 | major | FIXED | URLs are encoded; the dashboard has no non-http hrefs. |
| SE-06 | major | **PARTIAL** | The per-permit URL template works (HTTP 200, permit number on the page). But all 18 live Louisville signals keep the old invalid `source_url`, because inserts are INSERT OR IGNORE and `reprocess` does not backfill it. Result: 11 equipment_finance leads now show no evidence link. |
| SE-07 | major | **PARTIAL** | 148 individuals are now excluded. Three-word personal names still score, e.g. KENNETH DEAN TAYLOR (insurance 69.0, B) and ROBERT JAMES BOYD (51.0, B), many with phone/email. Real businesses are excluded as people (NOYOLA INFRASTRUCTURE, MAYBERRY CONVEYANCE, DIAMOND STRUCTURES). The FMCSA org-field override is inert: the field is None on all 184 signals. |
| SE-08 | major | FIXED | USAspending, Socrata and the FMCSA census raise on a changed shape. Minor gaps: the authority feed is unchecked, and see N-2. |
| SE-09 | minor | FIXED | Script/onerror payloads render escaped; the counter reads "1500 of 2686 shown". |
| SE-10 | minor | FIXED | 60 → 60, no flag. |
| SE-11 | minor | FIXED | Indexed lookup: 7.5 ms per resolve at 100k entities. |
| SE-12 | minor | FIXED | Outputs go next to `--db`; email errors are caught; `mark 99999999` exits 2; SMTP_SSL is supported. |
| AW-01 | major | FIXED | HI shows ✗ for Maxim and Quality. Continental US shows AK as "check". "US only" shows IL ✓. "small-ticket" shows "check". |
| AW-02 | major | FIXED | "funded" and "1,500" are parsed correctly. A bad row is rejected with a reason. KPI shows $900 weighted. |
| AW-03 | major | FIXED | The app's own export writes `"'=HYPERLINK(...)"`. |
| AW-04 | minor | FIXED | `calc()` passes `equipmentCost`: PUT residual 8,500, FMV 12,750. The library default `equipmentCost=amount` is backward-compatible and acceptable; document it in the JSDoc. |
| AW-05 | minor | FIXED | 600% APR solves to 6.0. `#foo` falls back to the first tab. Corrupt storage is handled. Hrefs are https-only. |
| AE-01 | major | FIXED | Asks of 49,999 and 50,000 both give 44,400 (but see N-3). |
| AE-02 | major | FIXED | KDP and marketplace types are recognised. Link-selling and IPTV are fatal. 0 stale rows in the committed CSV. |
| AE-03 | minor | FIXED | The 2.5x cap is documented; the band rule now applies to SaaS only. |
| AE-04 | minor | FIXED | Verdict reads UNVERIFIED. 55 is read as 55% with a warning. An empty CSV gives a clean error. |
| DOC-01 | major | FIXED | All four systems have a README (§5). |

**Totals:** 20 FIXED, 2 PARTIAL (both major), 0 NOT FIXED.

## 2. New defects and regressions

| ID | Sev | Finding and repro |
|---|---|---|
| N-1 | **major** (latent) | `resolve._merge_into` loses the merged entity's `do_not_contact` status (the target's `new` wins) and deletes its distinct-role signal for the same permit. Repro: two entities that renormalise to one, the merged one marked do_not_contact → `lead_status [(1,'new','')]`. Latent because live `lead_status` is empty; it becomes live with the first `renormalize` after anyone uses `mark`. Losing an opt-out is a compliance risk. |
| N-2 | minor | Socrata leaves out null keys. If `contact_1_name` is null on every row of a valid window, the schema check raises "schema changed" and the source fails. Repro: a single row with only `contact_2`. |
| N-3 | minor | acqeval max-bid cliff: SDE 17,100 → $35,600; SDE 17,150 → $42,900 (+20%). |
| N-4 | minor | `classify_business_type` rule order: the `\bstore\b` rule runs before the saas and kdp rules. "SaaS app store listing" → ecommerce; "Ebook store" → kdp. |
| N-5 | minor | `monthly_churn 0.5`, meant as 0.5%, is read as 50% with no warning. |
| N-6 | minor | When only email fails, `daily` exits 1 with the message "source errors". |
| N-7 | minor | `atlas_workbench/build.py` builds silently with 0 funders when the CSV is missing (e.g. a copy outside the repo tree). |

**Migration:** `db._migrate` is OK. On an old-schema copy it kept all 4,872 signals, recreated the indexes, backfilled 2,640 `entity_ids`, and is idempotent. `renormalize` run twice gave 580 renamed / 4 merged, then 0/0, with no orphans.

**Other checks:**
- `annotate_same_address`: 183 checked, 35 flagged, quoting correct. The only risk is false positives by design.
- `funders.js`: no new defects.

## 3. ecpr_converter

**Verdict: ready for its stated scope; no critical or major defects.**

**Fixtures:** `eCPR-v2.xsd` and `V2-eCPR-Sample-Schema.xml` are byte-identical to the files downloaded today from dir.ca.gov.

**Conversion:** the sample CSV converts to XML that is byte-identical to DIR's sample and passes `xmllint --schema`. I ran 21 edge cases:
- negative hours, 3 decimal places, `1e1`, an 8-digit SSN, a 9-digit ZIP, apprentice "05"
- statement of non-performance, more than 56 characters, more than 24 hours a day, an invalid date, lowercase state
- control characters and a lone surrogate

Each one either failed with a clear row/column error or produced XML that passes the XSD.

**Injection:** `</CPR:firstName><x>&"'` and quotes inside the classification attribute are fully escaped and the file still validates. Characters invalid in XML 1.0 are stripped with a warning. The summary CSV guards `= + - @` and masks SSNs to the last 4 digits.

**Privacy:** the CSP sets `default-src` and `connect-src` to `'none'`, and `form-action 'none'`. There is no fetch, XHR, WebSocket, sendBeacon or innerHTML; text is set with `textContent`. The Playwright test asserts zero network requests and passes.

**Build:** dist equals src with `ecpr.js` inlined. `npm test` passes 40/40.

**Nit:** length limits count UTF-16 units, so text with emoji is over-rejected.

## 4. Dashboard math (`10_financial_dashboard.html`)

I ran every model with its default inputs.

**eCPR:** base case M12 net $678, M24 $3,391, first profitable month M7, build cost repaid in M19. No arithmetic errors.

**Atlas:** base Y5 hand-checked: 324 deals, $972,000 revenue, $345,600 commissions, $290,000 overhead → $336,400. That matches 08, and the "2.5 deals/rep → $142k" sensitivity also checks.
- **N-8 (minor):** `Math.round` on surviving hires distorts the scenarios. At 60% failure, 2 hires × 0.4 rounds to 1 survivor. With fractional survivors, conservative Y5 is about $95k, not the $121k shown, and optimistic is about $791k, not $671k.
- **Text error in 08:** "revenue ±$1k → ±$190k" should be ±$209k.

**Acquisition and funnel:** arithmetic is correct (base cost per funded deal: $823).

## 5. READMEs

| README | Result |
|---|---|
| signal_engine | Venv plus `pip install -e .` works. On a copy, these ran correctly: status, score, leads (including the `--need`/`--state`/`--tier` filters), export (1,135 rows), dashboard, `mark 693`, and `ingest --days 1`. 22 tests pass. The README omits `pip install pytest` (05 mentions it). |
| ecpr_converter | `build.py` and `npm test` (40/40) work. |
| atlas_workbench | An in-tree rebuild is byte-identical to the committed dist (36 funders). 33 tests pass. |
| acquisition_evaluator | `evaluate` and `--out` work. 21 tests pass in the repo; 1 is skipped when the copy has no `research/` directory. |
| 05_software.md | Every command works. |

## 6. Updated verdicts

| System | Verdict |
|---|---|
| signal_engine | **Ready for supervised use.** Before outreach: backfill `source_url` (SE-06), widen the individual detector (SE-07), and fix N-1 before running `renormalize` once `mark` is in use. |
| atlas_workbench | **Ready.** |
| acquisition_evaluator | **Ready**, with human review of each listing. |
| ecpr_converter | **Ready.** Do one real upload to DIR's portal before launch. |
| Dashboard | **Usable.** Fix N-8 and the 08 text. |
