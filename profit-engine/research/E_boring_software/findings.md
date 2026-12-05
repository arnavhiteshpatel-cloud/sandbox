# Team E: Boring, profitable vertical software (findings)
Retrieved: 2026-12-05. Labels follow EVIDENCE_STANDARD.md. "observed" = we fetched the primary page ourselves. "third_party" = a vendor, aggregator or press claim, or a page seen only through search results. Capterra, G2, GetApp and Upwork returned HTTP 403 to our fetcher, so no review text from those sites is quoted. Search returned no Reddit threads for any niche, so there is **no first-hand forum complaint evidence** except one old PlumbingZone thread.
(Saved by the coordinator from Team E's hand-back; Team E's own file write was blocked.)

## Bottom line
15 niches kept alive by recurring regulation were screened. **None reaches BUILD AND LAUNCH**: 2 VALIDATE, 3 MORE EVIDENCE, 10 REJECT. Most niches have the opposite problem from "zero paid products": new, cheap indie tools appeared in nearly every compliance niche during 2025–26 (refrigerant, backflow, certified payroll, COI, pool, septic), many marketed as "one-click compliance". A solo founder's edge has to be distribution (SEO on exact regulatory terms) plus one hard data integration the incumbents skip. A form-filling app alone is not an edge.

| ID | Niche | Paid incumbents found | Verdict |
|---|---|---|---|
| E01 | AIM Act refrigerant leak-rate log (HVAC/R contractors) | 4+ and free state templates | VALIDATE |
| E02 | Gusto/QBO → WH-347 + CA eCPR XML bridge | 10+ | VALIDATE |
| E03 | Texas aerobic septic maintenance + county filing | 2 focused, plus field-service suites | MORE EVIDENCE |
| E04 | Backflow tester "file once" portal autofill | 10+ (report side) | MORE EVIDENCE |
| E14 | NYC/NYS cooling-tower Legionella records | 0 priced found (warning) | MORE EVIDENCE |
| E05 | COI tracking | 15+ | REJECT |
| E06 | FFL eBound book | 3+ ($9/mo floor, plus a free option) | REJECT |
| E07 | Small-cemetery records | 8+ (free tier) | REJECT |
| E08 | DOT DQ files / IFTA | 10+ | REJECT |
| E09 | Vet DEA controlled-substance log | 3+ | REJECT (Cat A) |
| E10 | Fire extinguisher/sprinkler reports | 7+ | REJECT |
| E11 | HACCP logs | 7+ | REJECT |
| E12 | Notary e-journal | 5+ | REJECT |
| E13 | Lien waivers | free from incumbent | REJECT |
| E15 | Pool chemical logs | 7+ | REJECT |

Briefly looked at, dropped without detailed sourcing (saturated or high liability), not in the JSONL: OSHA 300, 1099, sales tax, cannabis seed-to-sale, childcare licensing, pharmacy compounding.

## Deep dives
### E01: Refrigerant leak-rate records under 40 CFR 84 Subpart C (VALIDATE, low confidence)
- **Who/what:** 1–10-truck commercial HVAC/R contractors serving restaurants, small grocery and rooftop units. Since 2026-01-01 leak-repair rules apply to appliances holding ≥15 lb of HFC. EPA still lists the 2024 ER&R rule in force; its only 2026 action is a May 2026 proposal to exempt road and intermodal TRUs ([EPA](https://www.epa.gov/hfcs/regulatory-actions-managing-hfc-use-and-reuse), observed).
- **Requirement:** leak-rate thresholds 10/20/30%; records kept 3 years federally, 5 in NY and CA; Washington sets lower thresholds. Owners have paid about $100M in EPA penalties ([ACHR News](https://www.achrnews.com/articles/166298-leak-rules-tighten-as-threshold-drops-to-15-pounds), third_party; author is FMHero's COO, biased).
- **Willingness to pay:** Ref LeakLog $29/$59/$89 per month; launched 2026 with **2 Product Hunt points and no reviews** ([PH](https://www.producthunt.com/products/ref-leaklog), observed). FMHero free app + Team tier ([Contracting Business](https://contractingbusiness.com/technology/news/55247695/fmhero-launches-hvacr-compliance-suite), third_party). CoolTracker365 and Trakref serve enterprise.
- **Free substitute:** Hawaii DOH free leak-rate calculator + record templates ([HI DOH](https://health.hawaii.gov/cab/?p=5315), observed).
- **Angle:** legal duty sits with owners, so sell contractors a branded compliance portal bundled into maintenance agreements; acquisition via SEO on regulatory terms + free calculators.
- **Risks:** rollback, fast entry by field-service suites, owners decline to pay. Build ~20 days; support low.

### E02: Certified-payroll bridge for small prevailing-wage subs (VALIDATE, low confidence)
- **Requirement:** CA DIR requires certified payroll by online entry or XML upload, schema V2 ([DIR](https://dir.ca.gov/Public-Works/Certified-Payroll-Reporting.html), observed).
- **Gap:** "Gusto does not generate Form WH-347 or any certified payroll reports" ([OfficeConsumer](https://officeconsumer.com/can-gusto-do-certified-payroll-w-examples-faqs/), third_party). One search of Gusto's directory found no prevailing-wage app (not conclusive).
- **Willingness to pay** ([Guideflow roundup](https://www.guideflow.com/blog/prevailing-wage-software), third_party): PaidReady $49/mo; "Certified Payroll WH-347" $79/mo; LCPcertified from $150/mo; EG Certified Payroll $199 one-time; eBacon ~$200–400/mo. Upwork sellers fill WH-347s by hand (third_party; 403).
- **Crowding:** PrevailComply (pre-launch, free WH-347 generator), Buildalytic (prime-side) ([PrevailComply](https://prevailcomply.com/blog/prevailing-wage-guide-first-time-subcontractor), [Buildalytic](https://www.buildalytic.com/blog/certified-payroll-for-subcontractors), observed).
- **Angle:** Gusto/QBO export → WH-347 PDF + DIR V2 XML + LCPtracker Excel; SEO on "Gusto certified payroll", "eCPR XML".
- **Risks:** fringe/classification errors → liability and support load; Gusto partner API gated; per-state formats.

### E03: Texas aerobic (ATU) septic maintenance providers (MORE EVIDENCE)
- ATUs inspected ~3x/year, reports to county; formats differ. Fort Bend requires a fixed 30+ field CSV layout; company name must match county records ([Fort Bend PDF](https://fortbendcountytx.gov/sites/default/files/document-central/Maintenance-Provider-Inspection-Bulk-Upload-Instructions-04-04-25.pdf), observed).
- Wedge taken: Fieldbase On-Site $50/mo + $0.50/active contract, claims 50K+ inspections and one-click county filing ([Fieldbase](https://www.fieldbaseos.com/), observed); SepticMind $149–$499/mo ([SepticMind](https://septicmind.com/septic-service-software-texas), observed).
- Missing: count of active TX maintenance providers (TCEQ license search).

### E04: Backflow testers' double entry (MORE EVIDENCE)
- Utilities pick the portal (BSI Online, SwiftComply, Tokay, VEPO, Syncta); testers pay $12.95–$40 per report ([Broomfield](https://broomfield.org/DocumentCenter/View/50283) and others, third_party).
- Vendor blog: no portal offers testers upload/API; ~5 min re-typing per test ([Pavado](https://www.pavadotech.com/blog/backflow-test-management-software), observed, vendor-authored).
- Report-side tools crowded/cheap: R2 Utility $25–$300/mo ([R2](https://r2utility.com/subscriptions/service-subscription/), observed), The Backflow Assistant $9.99/mo, BackflowGo free–$49/mo, Syncta, QuoteIQ.
- Texas: 6,155 licensed testers ([TCEQ summary](https://www.tceq.texas.gov/downloads/drinking-water/consumer-committee/2024/cccsummary_20241205.pdf/@@download/file/CCCSummary_20241205.pdf), third_party).
- Only unclaimed wedge: browser autofill into portals — depends on portal ToS; portals earn per-report fees and may block it.

### Notable rejects
- **COI (E05):** bcs free up to 25 vendors, then $0.95/vendor/mo ([bcs](https://getbcs.com/pricing), observed); 15+ products.
- **FFL bound book (E06):** FastBound $9/mo + free alternative ([Gun University](https://gununiversity.com/fastbound-ffl-review/), third_party).
- **Vet DEA logs (E09):** Vet S8 $125–$249/mo ([SourceForge](https://sourceforge.net/software/product/Vet-S8/), third_party) but needs PIMS integrations + DEA-audit liability → Category B at most.
- **Lien waivers (E13):** Levelset free tier ([Levelset](https://levelset.com/pricing), third_party).
- **Cemetery (E07), pool logs (E15):** free or ~$10/mo anchors.

## Cross-cutting assessment
| | E01 Refrigerant | E02 Cert. payroll | E04 Backflow autofill |
|---|---|---|---|
| Acquisition without cold calls | SEO, free calculators, wholesaler newsletters | SEO, free XML/WH-347 validator, payroll marketplaces | SEO on portal + city, Chrome Web Store |
| Support burden | Low–medium | **High** | Medium–high |
| Integrations | None needed | Gusto/QBO, DIR XML, LCPtracker | Portal page structure (fragile) |
| Retention | Regulation-driven; 3-yr records lock-in | Project-based, seasonal churn | Annual cycle |
| Build (days, estimated) | ~20 | ~30 | ~25 |
| Defensibility | Low | Medium | Low |
| Monthly net, base (estimated) | ~$800 (20 × ~$45) | ~$1,200 (20 × ~$69) | ~$500 (30 × $19) |

Base-case assumptions: 12 months after launch, SEO-led, 4–5% monthly churn (details in JSONL).

## Most important negative findings
1. "Regulation creates the need" no longer means an empty market: every new-rule niche checked already had ≥1 product within months, and the 2026 refrigerant entrant shows almost no public traction.
2. Free tiers from funded incumbents make the $25–$50/mo small-customer segment hard.
3. In portal-mediated compliance the portal operator collects the fees and controls access.
4. Evidence gap: no Reddit/review quotes (403s, empty searches). A human should read r/HVAC, r/Plumbing, r/Construction before any build.

## Recommended next steps
1. E01: free leak-rate + repair-deadline calculator page; proceed only with ≥30 qualified contractor signups in 60 days.
2. E02: free browser-only Gusto CSV → WH-347 PDF + DIR V2 XML tool; measure weekly repeat use.
3. E03: count TCEQ maintenance providers, map county filing methods; drop unless >1,000 providers and clear Fieldbase gaps.
