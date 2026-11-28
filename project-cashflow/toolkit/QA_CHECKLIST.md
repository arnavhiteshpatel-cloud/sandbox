# QA checklist (mandatory before any delivery)

`new_job.py` copies the Universal block plus the block for the job's type into each job's `QA.md`.

## Universal
- [ ] Every numbered requirement in REQUIREMENTS.md is met, and I can point to where.
- [ ] The buyer allows AI-assisted work (the listing doesn't forbid it). If the platform requires disclosure (PeoplePerHour Offers, Upwork guidance), it's in the proposal or delivery note.
- [ ] Client data: processed only with permission. Use API-based tools (no training on data), not a consumer chat. If a consumer plan is used, model training is **off**. Nothing from `input/` is committed to git or shared.
- [ ] Opened the deliverable **the way the client will**: Excel *and* a non-Excel viewer (`preview_xlsx.py`, or LibreOffice). No `#REF!`, `#VALUE!`, zeros where formulas should show values, or cut-off columns.
- [ ] File names are clear. No stray debug sheets, scratch columns, or personal paths.
- [ ] The delivery note lists what was checked, what needs the client's eyes, and the assumptions made.
- [ ] Time spent is logged in `tracking/cashflow_tracker.xlsx` → Time Log.

## data-extraction
- [ ] Ran the extractor (`invoice_extract.py` or an adapted version) on all inputs. File count in = records out.
- [ ] Arithmetic checks pass or are flagged (line × qty, lines → subtotal, subtotal + tax → total).
- [ ] Duplicates checked (same vendor + number).
- [ ] Hand spot-check: at least 10% of documents (minimum 5), including the messiest and any flagged REVIEW. Every field compared to the PDF.
- [ ] Ambiguous dates (01/02/2026) resolved using locale, and disclosed.
- [ ] Scanned/no-text documents: used the `--llm` path or OCR, then double-checked by hand.
- [ ] Values recorded **as printed**. Errors in the source are flagged, never "fixed".

## data-cleaning
- [ ] Rows in = rows out + rows removed (reconciles on the Summary sheet).
- [ ] Every removed row appears on the Duplicates sheet with a reason. Fuzzy matches are **flagged, not merged**, unless the client agreed a rule.
- [ ] Change Log reviewed: 20 random changes look right.
- [ ] Original file untouched. The client gets the original column order unless they asked otherwise.

## spreadsheet-automation
- [ ] Formulas carry cached values (xlsxwriter `value=`) or the client opens in Excel.
- [ ] Tested with blank rows, text in number columns, extra rows beyond the sample, and a different month or period.
- [ ] Apps Script/VBA: tested on a **copy** of the client sheet. Triggers and permissions documented. No hard-coded personal IDs.
- [ ] A short "how to use / how to change" note is included.

## reporting
- [ ] Totals reconcile to the source export (sum of net = report net).
- [ ] Period boundaries are correct (week starts/ends, time zone). Nothing after the report period leaks in.
- [ ] Re-ran on the previous period to check the layout is stable.
- [ ] Anomaly notes are true statements (check the numbers quoted).

## scraping
- [ ] The site's terms and robots.txt allow it. Public data only, no logins bypassed, polite rate. If in doubt, ask the client to confirm their right to the data.
- [ ] No personal data beyond what the client is entitled to process (GDPR/CCPA). No contact-scraping for spam.
- [ ] Record count matches the site's own count (or the gap is explained). The source URL is kept per record. Deduplicated.
- [ ] Re-runnable script delivered if the job implies repeats.

## python-script
- [ ] Runs from a clean environment with the documented command. Requirements pinned.
- [ ] Tests or a reproducible demo run on the client's sample, plus edge cases (empty input, malformed row, large file).
- [ ] Errors are readable. No secrets in code. Paths are configurable.

## web-fix
- [ ] Reproduced the bug first, and the fix is confirmed in the same environment (staging or a theme duplicate, never live-first).
- [ ] Shopify: worked on a **duplicate theme**, then previewed and the client published. WordPress: backup or staging, and plugin updates noted.
- [ ] Checked mobile and desktop, plus one other browser. No console errors introduced.
- [ ] Credentials: collaborator/staff access only, removed or handed back at the end. Never ask for a client's personal password.

## integration
- [ ] Tested with real (or sandbox) events end to end, including the failure path (bad payload, auth expiry).
- [ ] Secrets stored in the platform's secret store, not in plain text.
- [ ] Documented: trigger → steps → outputs, plus who owns each account.

## oss-bounty
- [ ] The repo's CONTRIBUTING and AI policy are read and followed. AI use disclosed if the repo asks.
- [ ] The issue was actually open and unassigned. The /attempt or claim followed the repo's process.
- [ ] Tests added or updated and the full test suite passes locally. Lint/format pass.
- [ ] I can explain every line of the diff in review. Small, focused PR. No unrelated changes.
