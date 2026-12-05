# eCPR Converter: CSV to California DIR eCPR XML (schema V2)

Opportunity E02 validation asset (Operation Profit Engine). A free, single-file, offline web page that turns a
simple certified-payroll CSV into the XML file California DIR accepts for electronic certified payroll records
(eCPR), **schema version 2.0**. Target users: small prevailing-wage subcontractors whose payroll runs in
Gusto/QuickBooks/ADP or a spreadsheet, which do not produce eCPR XML.

Nothing has been published. Nothing in this folder contacts any server.

## What it does

* CSV template (one row per employee x classification x week), column guide, and an example loaded from
  DIR's official V2 sample.
* Validation with spreadsheet row numbers and plain-English messages (required fields, dates, week-ending vs.
  day dates, numeric hours, 24 h/day limit across classifications, hour and deduction totals, SSN/ITIN format and
  uniqueness, PWCR/project ID format, employee/apprentice level, fringe-paid flags, length limits, max 500 employees).
  Non-blocking warnings for things DIR stores as entered (total hourly rates, net pay) and FAQ red flags.
* XML output in the exact element order and layout of DIR's V2 sample, XML-escaped. One file per
  contractor PWCR + project ID + week ending. Statement of non-performance weeks supported.
* A "WH-347-style" weekly summary CSV per payroll for the contractor's own review (SSNs masked to the last 4).
  It is not the official WH-347 or any official form.
* Privacy: everything runs in the browser. The page has no network code, and a Content-Security-Policy
  (`default-src 'none'; connect-src 'none'; form-action 'none'`) blocks all requests. The email sign-up box is an
  inactive placeholder (disabled, no form, no destination).

## Files

| Path | Purpose |
|---|---|
| `src/ecpr.js` | Pure library (no deps; browser `window.ECPR` / Node `require`): `parseCSV`, `validate`, `convert`, `toXML`, `toSummaryCSV`, `templateCSV`, `sampleCSV`, `escapeXML` |
| `src/app.html` | Page template; `build.py` inlines `ecpr.js` at the `/*__ECPR_JS__*/` marker |
| `dist/ecpr_converter.html` | Built, self-contained page (open it directly from disk) |
| `tests/` | `node --test` suites (CommonJS) + `fixtures/` (official DIR sample, blank file and XSD; sample CSV) |

## Use

1. Open `dist/ecpr_converter.html` in any modern browser (no server needed).
2. Download the blank template (or load the example), fill one row per employee per classification per week.
   For an employee with two classifications, add a second row with the same SSN/ITIN; the employee's
   name/address/pay/deduction columns can be repeated or left blank on the second row.
   Blank hours/fringe/deductions mean 0. Blank `dayN_date`, `tot_hrs_*`, `total_rate_*` and `total_deductions` are
   calculated; if filled in they are checked.
3. Paste (CSV, or cells copied straight from a spreadsheet) or open the file, then **Validate and convert**.
4. Fix errors; review warnings; download the XML and upload it in DIR's eCPR system (use DIR's draft review).

## Build and test

```
cd software/ecpr_converter
python3 build.py              # writes dist/ecpr_converter.html
npm test                      # = python3 build.py && node --test tests/*.test.js
```

`package.json` sets `"type": "commonjs"` because a parent `package.json` declares ES modules.
The XSD and well-formedness checks use `xmllint` when installed; the browser test uses Playwright
(`require('playwright')`, headless Chromium) when installed. Both are skipped otherwise.

Last run: 40 tests, 40 passed, 0 failed, 0 skipped (Node 22, xmllint and Playwright present).
Key results: the CSV equivalent of DIR's official sample converts to XML that is **byte-identical** to
`V2-eCPR-Sample-Schema.xml`; generated files (sample, ITIN/apprentice case, special-character case, non-performance)
validate against DIR's published `eCPR-v2.xsd`; the browser test loads the built page from disk, converts, downloads
the XML, and sees no console errors and no network requests besides the page itself.

## Spec version and sources

* DIR, *eCPR XML Guidelines, XML Schema Version 2.0* (November 2026), `eCPR-XML-Guidelines-V2.pdf`
* DIR, *eCPR XML Submission FAQ* (V2), `eCPR-XML-Submission-V2-FAQ.pdf`
* DIR, `V2-eCPR-Sample-Schema.xml` and `V2-Blank-XML-Schema.xml`
* DIR, XSD `https://www.dir.ca.gov/Public-Works/CPR/eCPR-v2.xsd` (also the XML namespace; copied to `tests/fixtures/`)
* Landing page: https://dir.ca.gov/Public-Works/Certified-Payroll-Reporting.html ; files under
  https://www.dir.ca.gov/Public-Works/CPR/
* FAQ: V1 XML uploads remain accepted until January 13, 2027, after which V2 is required.

## Spec ambiguities and how they are handled

1. **Official sample breaks its own rules.** `totalHrlyPayRate*` should be base rate + fringe, but the sample has
   12.0 + 6.0 fringe = 15.0 (and 32.10 + 39.43 = 30.0); `netWagePaidWeek` 1245.0 equals gross 1245.0 although
   deductions are 36.0. DIR says it stores these "source of truth" fields as entered and does not recalculate them.
   The tool therefore passes provided values through and raises **warnings**, not errors, and calculates them only when
   left blank. `totHrs*` and `totalDeductions`, which the guide says "must equal" the sums, are **errors** on mismatch.
2. **Week definition.** The guide says the week is "Monday through Sunday", but the earliest allowed week ending
   (2010-01-07) is a Thursday. The tool accepts any day and warns when the week ending is not a Sunday.
3. **`hrlyPayRateStraightTime`:** the guide table says "greater than 0" and "set to 0.0 if none"; the XSD allows >= 0.
   The tool follows the XSD (>= 0) and warns when a rate is 0 but there are hours at that rate.
4. **Optional-but-present elements.** `awardingBody`, `middleName`, `notes`, `itin`, `apprenticeLevel` are emitted as
   empty elements when blank (as in the sample and blank template). `payrollNum`/`amendmentNum` are omitted
   (guide: leave empty or omit). For a non-performance week the `employees` element is omitted (allowed by the guide and XSD).
5. **XSD comments mention `classificationOther`, `craftOther`, `totalFringeRate`** that are not defined in the schema
   or the guide; they are not emitted.
6. **Craft length:** the guide gives no limit; the XSD sets 100 characters, enforced here.
7. **Number formatting** follows the sample: entered values are kept as typed (e.g. `3.00`, `32.10`); integers get `.0`;
   calculated values use the shortest form with at least one decimal (`40.0`, `6.5`, `71.53`).
8. **FAQ says "Every xml file must include a version element set to 1.0 and 2.0"**; the guide and XSD require `2.x`.
   The tool writes `2.0`.

## Known limitations

* Not checked against prevailing wage determinations, valid classification/craft names (DIR publishes no list;
  unknown names become "Other"), apprenticeship ratios, or whether DIR has your PWCR/project linked.
* Does not read Gusto/QuickBooks exports directly; users map columns into the template.
* Gross pay is not recomputed from hours x rates (fringe may be paid in cash, other projects affect gross),
  so wage arithmetic beyond hour and deduction totals is the user's responsibility.
* No V1 output, no amendments (`amendmentNum` is system-assigned), no XML import/editing.
* The summary CSV is a convenience layout, not an official WH-347 or DIR form.
* Not affiliated with DIR; not legal or payroll advice; users must verify in DIR's eCPR system.

## Validation experiment (E02)

Goal: measure organic demand for a free eCPR XML converter before building a paid tier (saved employees, direct
Gusto/QuickBooks mapping, rate checks).

* Publish `dist/ecpr_converter.html` as a static page targeting searches such as "eCPR XML", "California certified
  payroll XML", "DIR eCPR V2 XML", "Gusto certified payroll California". (Not done; requires a decision.)
* Measurement must not break the "no network requests" promise inside the tool. Options: count page views with
  server-side access logs of the hosting page, or add an explicit, disclosed, privacy-preserving counter in the
  hosted version only (never sending payroll data), and turn the email placeholder into a real, disclosed sign-up form.
* **Success:** >= 30 tool uses per week from organic search **and** >= 10 email sign-ups within 60 days of publishing.
* **Failure:** fewer than 10 uses per week after 60 days. Anything in between: iterate on SEO/content once, re-measure 30 days.
