# Team F: paid data transformation (findings)

_Saved by the coordinator from Team F's final report; the team's own file write was refused by the environment. Records: `opportunities.jsonl` (23). Raw: `upwork_jobs_observed.csv`._

## Bottom line
No data-transformation business clears the owner's gates. SEO-led tools miss 30-day first revenue; marketplace services exceed 5 h/week; seasonal format changes don't sustain $250/month.

## Top candidates
1. **F-08 IRS FIRE → IRIS converter** (legacy Pub 1220 files to IRIS portal CSVs). PROMISING BUT REQUIRES ADDITIONAL EVIDENCE, low confidence.
   - Why now: the IRS retires FIRE in late 2026 and Pub 1220 files can't go to IRIS unconverted (THIRD-PARTY; IRS pages seen only via search summaries).
   - Against it: incumbents (Sovos, 1099Pro) already absorb the conversion; demand UNKNOWN; seasonal.
   - Base case about $0–60/month averaged over a year, 1 h/week (ESTIMATED). Can't reach $250 alone.
   - Cheapest experiment: browser-only converter, about $12, published by 2026-12-20. Pass = ≥ 50 conversions and 5 paid seasonal licences by 2027-03-31.
2. **F-01 statement-PDF → CSV/QBO converter.** REJECT as a new build, despite the strongest recurring-payment evidence:
   - BankConv $942 MRR, Stripe-verified, founded Sept 2024 (OBSERVED, TrustMRR).
   - ProperSoft $24.99/month, copyright 2008–2026 (OBSERVED).
   - Bank Statement Converter about $12.5k MRR (THIRD-PARTY).
   - Reason: buyers arrive via slow organic search, AI-assistant citations and word of mouth; ads and cold email failed for these sellers (THIRD-PARTY: 1,000+ emails → 1 subscriber). Base case about $120/month at 12 months; fails the 30-day gate.
3. **Marketplace demand:** Upwork buyers pay for conversions, e.g. QuickBooks Desktop → Online at $250–650 (OBSERVED), but each job draws 10–50+ proposals and needs manual work: fails the hours gate.

## eCPR verdict: preserve as is, no further development
- **Free routes already exist.** DIR offers a free online CPR form (THIRD-PARTY). Its V2 FAQ (OBSERVED, dated 2026-10-15) expects files "exported from your payroll system" and keeps V1 until 2027-01-13 so vendors can update. Trimble Spectrum already exports eCPR XML.
- **The planned paid scope is already sold:** WageFile from $39/month, PaidReady $49/month, LCPcertified, eBacon and Lumber at $200–400/month (THIRD-PARTY).
- **The only observed willingness to pay is for done-for-you labour.** An Upwork post dated 2026-11-30, "Convert Payroll Data to DIR Forms", from a California contractor on QuickBooks payroll, $12–20/h, 50+ proposals (OBSERVED). A title search for "certified payroll" returned 0 open jobs (OBSERVED).
- **No credible hooks.** DIR publishes no list of valid classification names; the window to license a V2 generator to vendors closes in about 5 weeks with no buyer evidence; multi-state formats are covered by incumbents.
- If the free tool is published, keep E02's 60-day thresholds as the only trigger to reconsider.

## Kill list
| ID | Idea | Reason |
|---|---|---|
| F-02 | Fiverr/Upwork statement-conversion gigs | 17+ gigs; overlaps prior #36 |
| F-03 | QuickBooks import apps | SaasAnt has 234–318 G2 reviews; 0 Upwork "IIF" jobs |
| F-04 | QuickBooks migration/extraction service | Manual; 10–50+ bids per job |
| F-05 | Xero/QBO practice conversions | Partner-gated |
| F-06 | EDI for small suppliers | Needs VAN/AS2 and retailer certification |
| F-07 | Amazon/Shopify settlement reconciliation | A2X from $29/month, claims 10,000+ users |
| F-09 | 1099 e-filing | Crowded; IRIS portal is free |
| F-10 | NACHA ACH files | Tools at $19.95–80/month; payment-file liability; 0 Upwork jobs |
| F-11 | Positive pay files | Not researched |
| F-12 | UK CT600 | 5+ entrants plus HMRC recognition (HMRC's free service closed 2026-03-31; replacements from £20/yr) |
| F-13 | PDF accessibility remediation | DOJ moved ADA Title II deadlines to April 2027/2028 on 2026-04-20 |
| F-14–F-19, F-21, F-23 | GEDCOM, medical claim files, property-management migrations, NCOA, Excel auditing, payroll exports, QIF, EU e-invoicing | Weak or unresearched |
| F-20 | MCA statement analysis | Incumbents charge $0.50/statement; useful to Atlas at most |

## New evidence against earlier work
- DOJ's 2026-04-20 extension of ADA Title II deadlines weakens Profit Engine M08's timing.

## Limits
Shared web-search budget ran out; Fiverr returned 403 (no order counts).
