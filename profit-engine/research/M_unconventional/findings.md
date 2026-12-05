# Team M — Unconventional revenue mechanisms (retrieved 2026-12-05)

Method: 48 candidates generated from five lenses (newly automatable work, fragmented information, fragmented suppliers, high transaction costs, 2024–26 forced-demand rules). Each was triaged quickly. The 12 most credible were checked against primary sources: official rules, registries, fee schedules and pricing pages. 8 survive and 4 are notable rejects, all in `opportunities.jsonl`. Labels follow EVIDENCE_STANDARD. Kill reasons marked † come from background knowledge and were **not re-verified this session**.

## Top survivors (ranked)

### 1. M01 — DROP + multi-state data-broker compliance operations for small brokers (Cat A) — VALIDATE
- **Forced demand:** Since 2026-08-01, every CA-registered data broker must pull the DROP deletion list at least every 45 days, match it, delete, report status and keep a suppression list. The penalty is $200 per request per day (`observed`, privacy.ca.gov). The annual registration fee is $6,000 (`observed`). Vermont's H.211 (2026) raised its fee to $900, added a $20k bond and set $200–$1,000/day fines (`third_party`). Texas charges $300 (`third_party`).
- **Built-in lead list:** We downloaded the official 2026 registry CSV. It has **625 brokers, every row with a contact email** (`observed`). The median broker received **81** CCPA deletion requests in the prior year, and **318 of 624 received ≤100** (`observed`, our computation). These are small operators with no privacy engineering team, but they already pay $6k a year to the state.
- **Competition:** DataGrail sells a DROP module and calls in-house builds "a major engineering project". It publishes no price and sells to enterprises (`observed`). We found no self-serve product for small brokers (`unknown`, not exhaustively searched).
- **Mechanism:** A local CLI or agent does hashed matching on the broker's own systems, plus a hosted scheduler, an audit log and a 4-state registration calendar. Price: $149–399/mo.
- **Key risk:** The DROP API is optional and manual CSV download is allowed. Many tiny brokers may just do it by hand. Security liability is also a risk.

### 2. M02 — Building-benchmarking "non-compliance rescue" from published lists (Cat A) — VALIDATE
- **Forced demand:** Seattle publishes its non-compliant buildings by name and address. The 9/11/2026 list has **444 entries (176 "Not Submitted", 268 "Pending Revisions")** (`observed`, we parsed the PDF). Philadelphia fines $300, then $100/day (`third_party`, city page). Washington Clean Buildings Tier 2 covers 20k–50k sq ft buildings plus multifamily over 20k. Owners must benchmark in Portfolio Manager and submit an O&M program and an energy management plan by **2027-07-01**, with penalties up to $0.30/sq ft (`observed`, commerce.wa.gov).
- **Willingness to pay:** Elevate (a nonprofit) and eenovators each charge **$800/building** (`third_party`, vendor pages).
- **Automation:** EPA Portfolio Manager has a REST web-services API, and some utilities push data directly (`observed`, energystar.gov).
- **Key risks:** The work is seasonal, and getting utility-data authorization per building takes time. Some cities (e.g. Chicago) require credentialed verification, so target cities without it.

### 3. M03 — FCC annual-filing autopilot for micro VoIP providers and ISPs (Cat A) — MORE EVIDENCE
- **Forced demand:** RMD annual recertification has been due March 1 since 2026. Missing it means removal and having your traffic blocked, there is a $10k base forfeiture, and filers who missed the deadline cannot recertify through the portal (`third_party`, law-firm alerts citing FCC DA-26-72). CPNI certification has no small-company exemption (`observed`, FCC). Form 499-A is due April 1, and BDC filings are due twice a year.
- **Pain:** A FreePBX forum post from 2025-09-02 reads "time to shutdown my little business". A reply puts STIR/SHAKEN costs at about $1k/yr, and a competitor offered "white-label regulatory work" (`observed`).
- **Gaps:** No competitor price was found and the number of filers is `unknown`. The next step is to count RMD filers in the FCC's public RMD export.

### 4. M04 — Contractor-paid compliance-report portal for an unserved inspection stream (Cat B) — ATLAS
BRYCER's Compliance Engine is free to cities and paid for by contractors per report: **$15/report in Charleston SC, $30 per system/building/period in Austin, $25 per system in Tacoma** (`observed` in search-result excerpts of the AHJ pages; full pages not opened). This is a classic toll-booth spread. The replicable play is the same model for a stream with no incumbent, which needs a mapping study. Sales cycles with cities are slow, so this fits the Category B $100k budget, not Category A.

### 5. M05 — Small-importer IEEPA refund aggregation and advance funding (Cat B) — MORE EVIDENCE, time-boxed
- **Market:** SCOTUS struck down the IEEPA tariffs on 2026-02-20. CBP's CAPE system went live on 2026-04-20 (`third_party`, multiple law firms). About $166B was collected. Roughly 7% (~$11B) sits in "finally liquidated" entries that the government says need a trade-court suit, and about 4,000 suits had been filed by June (`third_party`, Bloomberg Law 2026-06-29). Refund buyers pay 20–60¢ on the dollar, and loan lenders want claims of at least $20M (`third_party`).
- **Gap:** Small importers are priced out.
- **Mechanism:** Pool sub-$1M claims and pair them with contingency counsel plus non-recourse advances.
- **Blockers:** The Anti-Assignment Act (Orrick), customs-broker licensing, and lawyer fee-sharing rules. The government's appeal could moot the claims, and the two-year statute of limitations starts running out in early 2027.

### 6–8 (brief)
- **M06 — B2B class-settlement claims filing (ATLAS):** Filers take 15–40% (`third_party`). Courts actively police them: the payment-card MDL has a third-party-filer order and monthly reports on "stranded" merchants (`observed`). Reputational drag is high.
- **M07 — No Surprises Act IDR filing for small physician groups (ATLAS):** Federal IDR disputes reached **2,559,375 in 2025**, against about 17,000 a year forecast (`third_party`, citing CMS). Incumbents such as HaloMD face RICO suits from Blue plans (`observed`, Georgetown tracker). The opportunity is large, but it is litigious and needs healthcare relationships.
- **M08 — Title II document remediation for small governments and special districts (Cat A, MORE EVIDENCE):** The DOJ interim final rule moved deadlines to **2027-04-26 (population ≥50k) and 2028-04-26 (smaller entities and special districts)** (`observed`, govinfo FR 2026-07663). Remediation sells for $1–25/page (`third_party`). LLM-assisted tagging is new, but the market is crowded and the rule may be weakened again.

## Notable rejects (in jsonl)
- **M09 — Washington pay-transparency posting monitor:** SB 5408 added a 5-business-day cure period until 2027-07-27 (`third_party`), which removes the urgency.
- **M10 — IPv4 brokerage:** Prices are about $20/IP and broker commissions 5–15% (`third_party`). Brokers are mature and trust-gated.
- **M11 — Refrigerant leak tracking and reclaim brokerage:** EPA is reconsidering the 2024 emissions reduction and reclaim (ER&R) rule (`third_party`, Holland & Knight 2026-05).
- **M12 — B2B unclaimed-property recovery:** Fee caps of 5–15% and a private-detective license in Illinois (`observed`, state codes).

## Full triage table (48)

| # | Candidate | Lens | Verdict | One-line reason |
|---|---|---|---|---|
|1|DROP/data-broker compliance ops (M01)|reg 2026|SURVIVE|625 emailable brokers, $200/day/request fines, no self-serve competitor seen|
|2|Benchmarking non-compliance rescue (M02)|reg + public lists|SURVIVE|Public named non-compliant lists; $800/bldg comps; WA Tier 2 2027|
|3|FCC filings autopilot (M03)|reg 2025–26|SURVIVE*|Hard deadlines plus traffic blocking; pricing/market size unverified|
|4|Contractor-paid AHJ report portal (M04)|toll-booth spread|ATLAS|$15–30/report proven; city sales cycle too slow for Cat A|
|5|IEEPA small-claim pooling/advance (M05)|reg 2026, financing|SURVIVE*|Real gap below $20M claims; heavy legal structuring; window closing|
|6|B2B settlement claims filing (M06)|fragmented info|ATLAS|15–40% fees, but courts hostile to filers|
|7|NSA IDR filing for small groups (M07)|volume explosion|ATLAS|2.56M disputes; litigious incumbents|
|8|Title II doc remediation, special districts (M08)|reg 2027–28|SURVIVE*|Deadlines real; crowded; rule may soften|
|9|WA pay-transparency monitor (M09)|reg|REJECT|Cure period to 2027 removes urgency|
|10|IPv4 brokerage/leasing (M10)|spread|REJECT|Mature, trust-gated, ~$20/IP|
|11|Refrigerant ER&R tracking SaaS (M11)|reg|REJECT|EPA reconsidering ER&R|
|12|Recovered-refrigerant reclaim brokerage|spread|REJECT|Physical logistics; reclaimers run their own buybacks†|
|13|B2B unclaimed property (M12)|info|REJECT|Fee caps plus licensing|
|14|FinCEN BOI filing|reg|REJECT|Domestic companies exempted, Mar 2025†|
|15|1099-K threshold help|reg|REJECT|Threshold reverted to $20k/200†|
|16|TSCA PFAS 8(a)(7) article data|reg|REJECT|Repeatedly delayed/narrowed; consultant/enterprise sale†|
|17|CA SB 253/261 disclosure|reg|REJECT|Large-company buyers; Big-4/SaaS crowded; SB 261 litigation†|
|18|EU GPSR responsible person|reg|REJECT|Needs EU establishment; crowded|
|19|EU packaging EPR registration|reg|REJECT|Crowded EU providers†|
|20|EUDR geolocation data|reg|REJECT|Repeated postponements†|
|21|CBAM data for US steel exporters|reg|REJECT|Few small buyers; EU-side tools dominate†|
|22|Battery EPR|reg|REJECT|Programs not yet live in most states†|
|23|Right-to-repair parts aggregator|supply|REJECT|OEMs control supply†|
|24|FSMA 204 traceability|reg|REJECT|Compliance date pushed to 2028†|
|25|MoCRA indie-cosmetics listing|reg|REJECT|Small-business exemption; incumbents†|
|26|CMMC L1 self-assessment kit|reg|REJECT|Saturated with consultants/templates†|
|27|DOT Clearinghouse query service|reg|REJECT|C/TPAs commoditized†|
|28|Carrier-fraud vetting data|info|REJECT|Funded incumbents (Highway etc.)†|
|29|IFTA/UCR/BOC-3 filing|reg|REJECT|Commodity, scam-adjacent price war†|
|30|Hospital/TiC price-file aggregation|info|REJECT|Turquoise/Serif; data costs†|
|31|Tax-foreclosure surplus recovery|spread|REJECT|Real-estate-adjacent; fee caps†|
|32|Transferable tax-credit brokerage|spread|REJECT|VC marketplaces; relationship sale†|
|33|Commercial energy brokerage|spread|REJECT|Mature, compressed commissions†|
|34|Telecom/cloud agent residuals|distribution|REJECT|Mature master-agent channel†|
|35|Duty drawback for small importers|reg|REJECT|Licensed broker plus multi-year data†|
|36|HTS classification after de minimis|reg|REJECT|Zonos/Avalara/brokers; liability†|
|37|Apostille courier intermediary|spread|REJECT|Physical, state-bound, >5 h/wk|
|38|Civic-minutes sales intelligence|info|REJECT|Funded incumbents; generic SaaS†|
|39|Building-permit lead data|info|REJECT|Shovels/BuildZoom†|
|40|Mechanic's-lien deadline service|reg|REJECT|Levelset/Procore†|
|41|Utility rebate capture|info|REJECT|3,000 utilities; contractor channel owns it†|
|42|Parcel late-delivery refunds|transaction|REJECT|Guarantees suspended; crowded†|
|43|Lead service line inventories|reg|REJECT|Engineering firms/PE stamps†|
|44|FCC BDC filing for small ISPs|reg|MERGED→M03|GIS/engineer certification heavy|
|45|Hemp/THC compliance|reg|REJECT|Federal hemp redefinition shrinks market†|
|46|Liquor quota-license brokerage|spread|REJECT|State-specific, relationship-driven†|
|47|COI tracking for small landlords|info|REJECT|Crowded SaaS†|
|48|CPSC recall check for liquidators|reg|REJECT|Low willingness to pay; free CPSC data†|

## Sources (all retrieved 2026-12-05)
privacy.ca.gov/drop-for-data-brokers/ · cppa.ca.gov/data_broker_registry/registry.csv · datagrail.io/solutions/drop-compliance/ · seattle.gov/documents/Departments/OSE/Benchmark/BenchmarkingNonCompliantBuildings20260911.pdf · commerce.wa.gov/cbps/tier-2-compliance/ · elevatenp.org/energy-efficiency/chicago-benchmarking-compliance-services/ · shop.eenovators.com/products/benchmarking-data-verification · energystar.gov (PM web services) · nelsonmullins.com RMD recertification alert · community.freepbx.org/t/107314 · charleston-sc.gov/DocumentCenter/View/29992 · austintexas.gov contractor notification · tacoma.gov fire & life safety compliance program · news.bloomberglaw.com (small businesses shun tariff suits) · orrick.com (Anti-Assignment Act) · troutman.com (phase-one refunds) · govinfo.gov FR-2026-04-20 2026-07663 · paymentcardsettlement.com TPF orders/reports · hsph.harvard.edu / healthaffairs.org (IDR volume) · litigationtracker.law.georgetown.edu · hklaw.com (EPA TT/ER&R 2026-05) · ilga.gov / sco.ca.gov (finder caps) · ipv4center/circleid (IPv4 prices).
