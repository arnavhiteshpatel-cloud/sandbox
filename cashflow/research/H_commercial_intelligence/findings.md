# Team H: Commercial intelligence as a service. Findings (2026-12-05)

Scope: information that helps a specific buyer win revenue, cut cost or avoid an expensive mistake at a named purchasing decision. Generic lead lists, permit alerts, trucking feeds, new-business lists and real-estate distress lists were already excluded.

Budget used: about 22 web searches/fetches. The shared WebSearch budget ran out partway through, so some competitor prices could not be checked; those gaps are marked `UNKNOWN`. We also ran 4 Upwork read-only searches and about 12 direct queries against the USAC Socrata open-data API (public domain). The API results are reproducible and labelled `VERIFIED`.

## 1. Survey and quick kills (21 mechanisms)

| ID | Mechanism | Verdict | One-line reason |
|---|---|---|---|
| H-01 | **E-rate "expiring contract + price-to-beat" brief for small ISPs/MSPs** | **VALIDATE WITH A LOW-COST EXPERIMENT** | Public-domain data names each district's incumbent, monthly price, bid count and contract end date. Buyer emails are published in the same dataset. Bid season peaks Dec–Feb. See the deep dive. |
| H-02 | Prop 65 60-day-notice category digest for small supplement and consumer-goods brands | PROMISING BUT REQUIRES ADDITIONAL EVIDENCE | High notice volume against small Amazon brands, and an incumbent charges $1,150–1,800/yr. But buyer emails are not in the data, so acquisition is weak. |
| H-03 | E-rate Category 2 (Wi-Fi/LAN) integrator variant of H-01 | PROMISING (fold into H-01) | Same data and buyers. Test only if H-01 gets replies. |
| H-04 | State DOT / municipal bid-tab unit-price digest for a trade | REJECT | Bid Express already sells Core at $1,080/yr and Competitive Analysis at $648/yr, and it shows past apparent bids free (OBSERVED). DOTs publish bid tabs free. Municipal bid tabs are scattered PDFs that need manual or LLM extraction. |
| H-05 | Federal recompete / expiring-contract alerts by NAICS | REJECT | Prior idea D-04 (HigherGov $500–2,500/yr, GovTribe, GovWin). No new evidence. |
| H-06 | Tariff/HTS change alerts for small importers | REJECT | Crowded since 2025. TariffsChart "Pro Monitor" is $29/mo, and HTS Watch (tariffsapi) and GingerControl Compliance Radar compete. CBP CSMS is free. |
| H-07 | FDA import-alert / recall supplier monitoring | REJECT | Registrar Corp sells it as one product among many and FDA data is free. We would bring no edge and carry advice liability. |
| H-08 | Trademark watch / opposition-window alerts | REJECT | Cheap incumbents: LegalZoom $175/yr, Trademark Factory $19/mark/mo, Corsearch around $375/mark/yr. Cold-emailing trademark owners looks like the known fake-solicitation pattern (not re-verified this session). |
| H-09 | OIG/SAM exclusion screening for small health employers | REJECT | This is compliance software, not intelligence. There are many vendors and OIG search is free. Vendor prices were not found. |
| H-10 | Utility price-to-compare / rate-case alerts for energy brokers | REJECT | PTC is published free on state shopping sites and in the news. Generic page monitors (PageCrawl) cover tariff pages. We found no paying incumbent. |
| H-11 | Commodity price alerts (scrap, lumber, resin) for small buyers | REJECT | Benchmark prices (Fastmarkets/Random Lengths, resin indices) are licensed and cannot be redistributed. Free scrap prices are everywhere. We cannot produce prices of our own. |
| H-12 | Liquor-licence transfers for distributors | REJECT | It is a lead list by nature, which the mandate excludes. |
| H-13 | Insurance carrier exits / appetite for agents | REJECT | The valuable data (carrier appetite by zip code) is not public. Exits are covered free by the trade press and state DOIs. |
| H-14 | FCC licence expirations | REJECT | It is a lead list for radio dealers, ULS is free and the buyer set is tiny. |
| H-15 | Medicare/Medicaid fee-schedule change alerts | REJECT | Free from CMS and the states, billing software updates automatically, and associations alert members free. |
| H-16 | Municipal solid-waste collection contract-expiry database for independent haulers | PROMISING BUT REQUIRES ADDITIONAL EVIDENCE | One search found no incumbent. Contract terms are public in council documents. There is no demand evidence, and building it means extracting from PDFs by hand or with an LLM. |
| H-17 | Timber stumpage/sale-price digest | REJECT | Free extension stumpage reports in several states, and Timber Mart-South already sells the detail. |
| H-18 | Plain E-rate Form 470 alerts | REJECT as standalone | USAC's free Form 470 Download Tool and Funds For Learning's alerts cover it. The value is only in the H-01 enrichment. |
| H-19 | Daily government bid-sourcing digest replacing a VA for small contractors | REJECT | Repeats the prior RFP-digest rejection. Upwork buyers budget a bid-research VA at $5–12/hr (OBSERVED), which caps willingness to pay. |
| H-20 | Prop 65 notice leads sold to defense lawyers or labs | REJECT | It is a lead list, and the AG register is free and searchable. |
| H-21 | AD/CVD petition alerts for importers | REJECT | Federal Register and ITC email alerts are free, and trade-law firms send free alerts. Not researched further. |

## 2. Deep dive: H-01, the E-rate "expiring contract + price-to-beat" brief

**The decision.** Every winter, US school districts and libraries post FCC Form 470 to re-bid E-rate internet and WAN contracts. Bids then run for 28 days or more. For a small regional fiber ISP, wireless ISP or MSP, one won district is often worth $1k–$50k a month in recurring revenue. The provider needs to know which districts in its footprint must re-bid this season, who holds the contract now, at what monthly price and bandwidth, and how many bids the district got last time. It also helps to know this before the 470 is posted, so the provider can introduce itself while marketing contact is still unrestricted.

**Data. We ran these queries ourselves (`VERIFIED`, USAC Open Data, licence "Public Domain").**
- FY2026 Form 471 FRN Status (`qdmp-ygft`): 110,381 FRNs, of which 65,434 are "Data Transmission and/or Internet Access".
- We filtered for current versions, contract type "Contract", not cancelled, **contract expiration ≤ 2027-06-30 and no remaining voluntary extensions**. That leaves **5,265 FRNs, $162.9M a year pre-discount, 4,199 applicants and 892 incumbent providers**. Top states: CA 455, IL 338, NJ 333, NY 329, MI 324, TX 322 (`erate_fy2026_expiring_internet_contracts_by_state.csv`).
- Fields include incumbent (`spin_name`), `total_monthly_recurring_cost`, `bid_count`, `award_date`, `contract_expiration_date`, `remaining_extension_count`, a bandwidth/scope narrative and the applicant contact email. Example (IL): Rockford SD 205, Unite Private Networks, 10Gb WAN to 42 sites, $53,065/mo, 5 bids, expires 2027-06-30.
- Bid counts for FY2026 internet FRNs: 13,177 got exactly 1 bid, 17,144 got 2 and 14,351 got 3. Thin competition is the opportunity small providers are looking for.
- **Lead time is real.** As of today, **3,044 of the 4,199 applicants** with expiring contracts have **not yet posted** a FY2027 Category 1 Form 470 (Form 470 data `jt8s-3q52`).
- **Seasonality:** FY2026 470 certifications by month were Oct 2,184, Nov 2,526, Dec 4,077, Jan 5,864, Feb 6,145, Mar 1,877, then near zero from April to July. FY2027 so far: Oct 1,328, Nov 2,512. **The buying window is now through February.**

**Buyers and reachability. `VERIFIED`.**
- 1,916 distinct providers hold FY2026 internet FRNs. **1,329 have 1–5 FRNs and 363 have 6–20.** This ~1,700 small and mid providers is the target, not Charter or Comcast.
- 1,604 of those 1,692 match by name to an active record in USAC's Service Provider Information dataset (`xcy2-bdid`) that carries a published general contact email. 16,541 active providers have a contact email in total.
- So the exact buyer list, with email addresses and a personalised sample (their state's expiring contracts), can be generated deterministically. That makes email the evidenced channel here, not a hope.

**Who pays today.**
- Funds For Learning sells "E-rate Manager for Service Providers". It emails matching 470s, filtered by category, keywords, geography and customer size, and supports competitor monitoring with "multi-state, multi-year E-rate funding information" (OBSERVED, fundsforlearning.com/service-providers). **Its price and customer count are not published (`UNKNOWN`).**
- Upwork, OBSERVED 2026-10-27: a US small IT provider/MSP serving K-12 posted for E-rate regulatory VA help at $30–100/hr, part-time, for more than 6 months, with 20–50 proposals. This is a buyer request with a budget, from exactly this segment. It is evidence the segment spends on E-rate help, not on this specific product.
- Analogue: Bid Express (highway bids) charges $648/yr for its "Competitive Analysis Suite (Bid Tab Analysis + Competitor Insights)" add-on and $3,770/yr for Advanced. That shows bid-price intelligence is a priced product category. It is a price page, so it does not count as demand evidence.
- **Gap:** we have no completed transactions or subscriber counts for E-rate intelligence. The web-search budget ran out before other E-rate vendors could be priced.

**What is free.** USAC's own 470 Download Tool and FRN Status Tool expose all of this. A provider with time and Socrata skills can do it themselves. Our value is the join (expiring contracts + incumbent price + whether a 470 is posted), filtered to the provider's footprint and delivered weekly. That is convenience, not exclusive data, so the price must stay small.

**Offer (suggested).** A weekly email per state with: (a) new FY2027 Category 1 470s, each enriched with the incumbent, current $/month, scope narrative, last bid count and award date; (b) districts whose contract expires 2027-06-30 that have **not yet** posted a 470; (c) after FCDL waves, which providers won what, at what price.
- Price: $79/mo per state, or a $199 "FY2027 bid-season pass" for one state (Dec–Mar).
- Delivery: cron + SoQL + an HTML email template. It runs without Claude (deterministic).

**Unit economics. ESTIMATED.**
- Costs: domain about $12/yr; transactional email on a free tier or under $15/mo; Stripe 2.9% + $0.30; compute on the owner's Mac or a $5 VPS. Gross margin is about 90%.
- Base case: 300 personalised emails to small providers in 3–5 states over 3 weeks, at 1% paid, gives 3 subscribers × $79 = $237/mo, about $220 net. After March, churn is likely to be 30–60% because the value is seasonal.
- Conservative case: $0, because providers already use the free USAC tools or FFL.
- Optimistic case: 6–8 subscribers plus a few season passes, $450–600/mo during the season.

**Owner hours.** About 15–20 h to build the queries, template and payment link. Steady state about 1–2 h/week: weekly outreach batches of 30–50 semi-automated personalised emails plus replies.

**Gates.**
- Start-up ≤ $50: pass.
- Hours: pass.
- Runs without Claude: pass.
- First revenue ≤ 30 days: plausible only if launched by early January.
- Net ≥ $250/mo: not shown. The base case is just under, so treat it as one stream in a portfolio.

**Legal and risk.**
- Data is public domain per the USAC metadata. USAC portal terms of use were not reviewed (`UNKNOWN`).
- Cold email must comply with CAN-SPAM: real sender, physical address, opt-out, low volume.
- Do not resell applicant contact emails as a list. The product is the contract and price intelligence.
- FCC competitive-bidding rules govern providers' conduct, not ours. The brief should state it is not E-rate consulting.

**Smallest experiment (owner runs it later; we did nothing outward).**
1. Spend about 4 h generating 40 personalised one-page samples. Each is the provider's state, its 5–10 largest expiring contracts with incumbent/$/bids, and whether a 470 is posted.
2. Email them to 40 small providers (1–20 FRNs) in IL, MI, WI, OH and TX, linking a $199 season pass via Stripe Payment Link.
3. Pass: at least 2 paid, or at least 6 "send me more" replies, within 21 days.
4. Kill: 0 paid and fewer than 2 positive replies after 80 emails.
5. Cost: under $15.

## 3. Deep dive: H-02, Prop 65 notice digest by product category

**Volume.**
- The CA AG register had reached AG number 2026-05614 by 2026-12-03 (OBSERVED), so roughly 5,600 notices in 2026, about 110 a week.
- The 10 most recent notices (OBSERVED, 12/03/2026) mostly target small supplement and food brands *together with Amazon.com Services LLC*: lead in protein powder, maca, saffron and hyaluronic-acid supplements, and chocolate. Others target DEHP in consumer goods.
- The register shows date, noticing party, alleged violators, chemical, source/product and complaint/settlement counts, with CSV export of up to 1,000 records (OBSERVED). Collection can be automated.

**Who pays.** Prop 65 Clearinghouse sells Premier at $1,800/yr with email alerts and Basic at $1,150/yr (OBSERVED, /subscribe). An Apify notice-feed actor also exists (seen in search results; one actor page returned 404). No subscriber counts were found.

**Decision value.** A brand selling the same product into California can test, reformulate or add a warning before being noticed. Settlement amounts were not retrieved (`UNKNOWN`).

**Weakness.** The buyers (small consumer-goods and supplement brands, often Amazon sellers) are **not email-addressable from the data**. Finding contacts means manual website searches, which breaks the hours gate. Possible resellers (Amazon compliance agencies, testing labs) were not evidenced.

**Verdict.** PROMISING BUT REQUIRES ADDITIONAL EVIDENCE. Do not build.

## 4. Ranked recommendations
1. **H-01 E-rate expiring-contract / price-to-beat brief.** Run the $15 experiment in December–January, or skip it until next October, because the value is seasonal. This is the only lead where the buyer list, the email channel and the decision data come from one reproducible public-domain source.
2. **H-02 Prop 65 category digest.** Park it until a reseller channel is identified.
3. **H-16 waste-contract expiry.** Park it. There is no demand evidence.

All other ideas are rejected (17).

## 5. Reproducing the USAC numbers
SoQL against `https://opendata.usac.org/resource/qdmp-ygft.json` with `funding_year='2026' AND form_version='Current' AND form_471_service_type_name='Data Transmission and/or Internet Access' AND contract_expiration_date <= '2027-06-30T00:00:00' AND (remaining_extension_count='0' OR remaining_extension_count IS NULL) AND form_471_frn_status_name != 'Cancelled' AND contract_type_name='Contract'`.
- Form 470s: `jt8s-3q52`. Providers: `xcy2-bdid`.
- Licence: `https://opendata.usac.org/api/views/qdmp-ygft.json` → "Public Domain", attribution USAC.
- Caveats: consortium and state-master-contract applicants may re-bid through a consortium. Matching providers by name is approximate.
