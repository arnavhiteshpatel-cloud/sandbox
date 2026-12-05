# 09 — Independent technical audit (raw) — 2026-12-05

Scope: signal_engine (SE), atlas_workbench (AW), acquisition_evaluator (AE). The suites pass (13/13/6). I wrote none of this code and changed none of it. Repros are in `deliverables/09_audit_repro/` (`bash run_all.sh`). Live-DB checks ran on copies of `data/signals.db`. The live ingest went only to a scratch DB (`--days 2`).

**Moving target:** another agent edited `scoring.py`, `scoring.json` (red-team change RT3) and `fmcsa.py` around 01:00 UTC, mid-audit. I re-checked all findings at 01:05 UTC; line numbers refer to that version.

**Verified OK:**
- Finance math (`payment` with advance and residual, `presentValue`, `impliedRate`, `spreadCommission`, `sellRateForPoints`) matches an independent Python discounted-cash-flow derivation to 1e-6. Example: 100k at 10%→12% over 60 months gives 4,694.3139.
- `query_leads` is fully parameterised (an injection probe returns 0 rows).
- Re-runs are idempotent.
- Standard library only; runs on CPython 3.9.25, 3.10.20 and 3.13; no Linux-only calls.
- 114k snapshots are PK-indexed.
- FMCSA, USAspending and Chicago signals all carry a record URL and a date.

## Defects

| ID | Sev | file:line | Defect | Repro → observed | Fix |
|---|---|---|---|---|---|
| SE-01 | **critical** | db.py:27; socrata.py:89-90 | `UNIQUE(source_id,record_id,signal_type)` + `INSERT OR IGNORE` keeps only the **first** contact per permit. Owner/tenant signals (the strong equipment rules) are silently lost. | `se_repro.py` SE-1: `[('SPARKY ELECTRIC INC',1),('TACO PALACE LLC',0),('BIG BUILD CORP',0)]`. Live: 1,914 eligible slots (223 owner/tenant) → 411 signals. Owner rules fire 5× vs contractor 197×. 811 entities have no signal. | Add the entity to the unique key (or `role_in_type`); backfill from `raw_json`. |
| SE-02 | major | resolve.py:39-41,61; normalize.py:29 | False merges. A name+state match beats a conflicting USDOT, and the old ID is overwritten. Legal tokens are stripped anywhere in the name. | SE-2: usdot 111 + 222, same name → one entity `{"usdot":"222"}`; 111 can no longer be found. `norm_name("PA Trucking LLC")`→`"TRUCKING"`. | Refuse merges whose IDs conflict; keep a list of IDs; strip suffixes only at the end. |
| SE-03 | minor | normalize.py | Near-duplicates are missed. | Live: "MK CONSTRUCTION & BUILDERS, INC."/"MK CONSTRUCTION BUILDERS INC" (same ZIP); "INTERSTATE MECHANICAL &"/"INTERSTATE MECHANICAL"; "ABERDEEN CONSTRUCTION SERVICES"/"…SVC". | Drop AND; synonym map; match on phone/email. |
| SE-04 | major | reports.py:62-70 | CSV formula injection. | Live export: 694/694 `reasons` start with "+". SE-4: `=HYPERLINK(...)` and `@SUM(1+1)` are written verbatim. | Prefix `'` to cells starting with `=+-@\t\r`. |
| SE-05 | major | reports.py:52,143 | Dashboard hrefs come from a space-split string, with no scheme allowlist. | SE-5 + headless Chrome: a record id containing a space yields `<a href="javascript:alert(document.cookie)">`. | Store a URL list; allow only `https:`; encode template values. |
| SE-06 | major | sources.json:251 | Louisville has no record-level provenance. `source_page` contains spaces, so 3 of its 4 links are broken. | Live: 11 leads; Chrome DOM `href="(Active"`, `"Construction"`, `"Permits)"` ×11. | Per-permit `url_template`. |
| SE-07 | major | sources.json:150; fmcsa `_entity` | Individuals become leads with personal phone/email, though the docstring says they are excluded. | Live, person-like names with contact data: 32 in equipment, 83 in insurance (e.g. "DOUGLAS J MININGER", tier B), 83 in working capital. | Tag individuals; exclude them or send them to a TCPA/CAN-SPAM review. |
| SE-08 | major | usaspending.py:42; socrata.py:71 | A schema change fails silently with run status `ok`. | SE-6: `{"data":[…]}` → fetched 0. Renamed Socrata columns → fetched 1, new 0, no error. | Validate the response shape; warn when parsed=0. |
| SE-09 | minor | reports.py:138-139,150 | Dashboard rendering bugs. (1) `<!--<script` in any field blanks the dashboard. (2) The label says "2504 shown" but only 1,500 rows render. | Chrome: an empty table with that string (baseline "2 shown"); 1,501 `<tr>` vs "2504 shown". | Escape `<` as `\u003c` in the embedded JSON; label "1500 of N". |
| SE-10 | minor | scoring.py:86-90,121 | Flags from group-suppressed (0-point) signals still apply penalties. | SE-3: 60.0 → 48.0 after adding the suppressed signal. | Take flags only from contributing parts. |
| SE-11 | minor | resolve.py:24 | Unindexed `json_extract` ID lookup. | `se_perf.py`: 25 ms per `resolve()` at 100k entities. | Add an indexed `entity_ids` table. |
| SE-12 | minor | cli.py:126,130,103 | Command issues. (1) `daily` writes outputs to the package `data/`, ignoring `--db`. (2) An SMTP error aborts the loop. (3) SMTP is STARTTLS-only. (4) `mark` accepts entity ids that do not exist. | `daily --db X --email-to y` (copied tree) → RuntimeError after a single dashboard. `mark 99999999` → "ok". | Output next to the DB; catch email errors; validate ids. |
| AW-01 | major | app.html:166-168 | Funder matching is wrong. States use substring matching and `/nation/` ignores exclusions. `/all/` matches "sm**all**". | `t_fund.js`: HI/AK ✓ for "nationwide except AK, HI, LA" and "national except HI". IL ✗ for "US only". MO/IN ✓ via "**MO**NITOR"/"CONT**IN**ENTAL". medical ✓ for "small-ticket equipment". | Structured state/exclusion columns; word-boundary matches. |
| AW-02 | major | app.html:221,247 | Pipeline CSV import corrupts data silently. | `t_pipe.js`: stage "funded" → "$NaN weighted open pipeline", funded $0. "1,500" → 0. | Validate enums and numbers; show a reject report. |
| AW-03 | major | app.html:239 | Pipeline CSV export has formula injection. | `=HYPERLINK(...)` is exported verbatim. | As SE-04. |
| AW-04 | minor | app.html:131; finance.js:68-69 | Residual is computed on the amount net of down payment. | `fin.cjs`: $85k cost with $20k down → PUT residual $6,500 (should be $8,500). | Base the residual on equipment cost. |
| AW-05 | minor | finance.js:31; app.html:126,175,216 | Silent 500% APR cap; "NaN%" on infeasible targets; unknown `#hash` gives a blank page; corrupt localStorage throws; funder href scheme is not checked. | `fin.cjs`: 600% APR → 5. `#foo` → 0 sections. `t_ls.js`: "pipe() threw…". | Range errors; fallback tab; try/catch; allow only `https:`. |
| AE-01 | major | core.py:126-132 | The value depends on the seller's **ask** (band chosen by asking price). | SaaS example: ask $49,999 → max bid $36,900; ask $50,000 → $44,400. | Band by buyer value or SDE. |
| AE-02 | major | cli.py:56-67 | Bulk `screen` mistypes, misses restricted categories, bids on fatal rows, and its committed output is stale. | "Amazon KDP" → saas, "request Stripe". "link selling" → bid $57,300. "rewriting" → $351,900. IPTV (fatal) → $20,300. Committed CSV differs on 2 rows. | Explicit type map; scan `business_type`/`notes`; bid 0 if fatal; regenerate. |
| AE-03 | minor | core.py:127,180 | Deviates from the `valuation_factors.json` method. The 2.5x cap (undocumented) is ≤ every p75, so the p75 cap and plus-adjustments rarely matter. The <$50k band applies to all recurring types; the method says SaaS only. | Subscription at $40k: base 2.08 (method gives a 3.17 blend). | Document the cap; limit the band rule to SaaS. |
| AE-04 | minor | core.py:177,196; cli.py:22-24,67 | Unknown verifiability → "ASK WITHIN MAX BID — proceed" while the warning says "treat as fatal". The hurdle is undefined above $100k. No input validation. | Verifiability None, ask 30k → proceed. `google_organic_share:55` → "5500%". "$60,000" → ValueError. Empty CSV → IndexError. | Tri-state verdict; range checks. |
| DOC-01 | major | — | No README in any system (`docs/` is empty; the UI says "see README"). Missing: cron/launchd setup, score-after-ingest, `fmcsa-bootstrap`, macOS certificate setup, TCPA notes. | `find software -iname '*readme*'` → none. | Write READMEs. |

## Verdicts
- **signal_engine: NOT READY as a whole.** FMCSA and USAspending leads are internal-use ready, with manual verification. SE-01 guts the permit source, and SE-02/04/07/08 are integrity and compliance risks.
- **atlas_workbench: INTERNAL-USE READY for the calculator and commission tabs** (math verified). Funder match and pipeline import/export need fixes first.
- **acquisition_evaluator: INTERNAL-USE READY for single-listing `evaluate`** with human review. Bulk `screen` and the ask-dependent base need fixes. Not production-ready.
