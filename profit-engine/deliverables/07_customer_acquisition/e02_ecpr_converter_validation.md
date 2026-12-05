# E02 certified-payroll converter: validation package (DRAFTS, nothing published)

## Asset and test
**Asset (built, tested, offline):** `software/ecpr_converter/dist/ecpr_converter.html`.
- Converts a simple CSV into California DIR eCPR XML (schema V2). The output passes DIR's XSD, and converting DIR's own sample gives byte-identical XML.
- Also writes a WH-347-style summary CSV.
- Makes no network requests.

**What it tests:** whether small prevailing-wage subcontractors will use a free converter, and then ask for a paid version. The paid version would add a direct Gusto/QBO import, WH-347 PDF, LCPtracker export and storage.

**Timing hook (observed, DIR FAQ):** V1 XML uploads are accepted only until **2027-01-13**; V2 is required after that. Anyone using an old tool or a hand-built V1 file must switch.

## Success criteria
Measure for 60 days after publishing. Proceed to the paid build only if all three are met:

| Metric | Threshold |
|---|---|
| Completed conversions (downloads of XML) | ≥ 30 |
| Return users (2+ weeks with conversions) | ≥ 10 |
| Waitlist sign-ups for a paid version at $49–69/mo | ≥ 10 |

Below that, stop. The competitor field is crowded ($49–400/mo tools exist), so a weak free-tool signal means no paid business.

## What publishing requires (owner decisions; none taken)
1. **Hosting.** A static page on a domain the owner controls, or GitHub Pages. Cost: about $0–12/yr.
2. **Measurement.** The tool deliberately has no analytics. Pick one and disclose it on the page:
   - a privacy-friendly counter that sends a download-count beacon only, never payroll data;
   - or simply count waitlist emails.
3. **Waitlist.** The disabled placeholder in the page would need a form provider (e.g. a simple form service). It must carry a privacy notice. Collect email only; never payroll data.
4. **Disclaimer** (already in the page). Not affiliated with DIR. The user is responsible for accuracy. It does not check prevailing-wage rates.

## Landing copy (draft)
**Title:** Free CSV → California eCPR XML converter (DIR schema V2)
**Meta description:** Convert your certified payroll spreadsheet into the XML file California DIR's eCPR system accepts. Free and private: runs in your browser, and your payroll never leaves your computer. Ready for the January 2027 V2 deadline.

**Body:**
> Payroll in Gusto, QuickBooks, ADP or a spreadsheet? None of them produce California's eCPR XML. Fill in our template (one row per worker per classification per week), paste it in, and download a validated V2 XML file to upload to DIR. The converter checks hours, totals, SSN/ITIN format and project IDs, and tells you exactly which row to fix.
>
> - Works offline; nothing is uploaded anywhere
> - Matches DIR's published V2 schema
> - Also produces a weekly summary for your records
>
> *Want it to read your Gusto or QuickBooks export directly and produce the WH-347 PDF too? [Join the waitlist]*

## Search terms to target
Observed problem phrases; volumes unknown:
- "eCPR XML"
- "DIR certified payroll XML"
- "eCPR V2 schema"
- "Gusto certified payroll" ("Gusto does not generate WH-347", third_party)
- "QuickBooks certified payroll California"
- "WH-347 from spreadsheet"
- "certified payroll CSV to XML"

## Distribution
Each channel needs owner authorization. Do not misrepresent who is posting.
- Answer existing questions on contractor and payroll forums where self-promotion rules allow it, and disclose that you built it.
- Submit to free tool directories.
- **Do not** cold-email contractors from DIR or awarding-body lists.

## If it passes: paid version scope
About 30 build days (Team E estimate).
- **Inputs:** Gusto CSV export (the Gusto partner API is gated); QBO payroll report.
- **Outputs:** WH-347 PDF; LCPtracker Excel; saved employee and classification profiles.
- **Price:** $49–69/mo, or per project.
- **Main risk:** support load from wage and classification questions. Mitigate with clear scope ("we format, you certify").
