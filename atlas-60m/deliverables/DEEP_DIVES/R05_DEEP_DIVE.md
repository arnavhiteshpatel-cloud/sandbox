# R05: T05-004 Obsolete / hard-to-find industrial automation & MRO parts sourcing, PO-first (central Illinois plants)

_Compiled by the coordinator from the deep-dive analyst's structured output (deep_dive.json) because analysts could not write prose files in this environment. Grades: A primary, B association/research, C press/company, D forum/listing, E estimate, U unknown. Source ids refer to research/deep_dives/R05/sources.jsonl and deliverable 14._

## Analyst's summary (verbatim hand-back)

## R05 = T05-004: obsolete / hard-to-find automation and MRO parts sourcing, PO-first, for central Illinois plants

**Verdict vs team: WEAKENED.** The team parked it with a $50k year-3 base. My base is about $10k SDE in year 3, and earnings after a market wage stay negative for all 10 years. It is a cheap way to test demand, but it is not a wealth path. **For this founder it is worse than equipment-financing brokerage.**

All four files are written and validated in `/home/user/sandbox/atlas-60m/research/deep_dives/R05/`:
- `deep_dive.json`: full schema, q01–q28, the launch kit, plus two extra keys: `middleman_vs_equipment_finance` and `model_results`.
- `model_spec.json`: every PARAMS key, with p/b/o values, grade and source. It runs in `build_model.simulate`, and a test build produced a workbook.
- `sources.jsonl`: R05-S001 to S034.
- `prospects.csv`: 76 real plants. 69 come from the EPA Toxics Release Inventory (TRI): each filed a report in 2022–24, which means at least 10 full-time employees. The other 7 come from the Decatur and Vermilion economic-development lists and the Champaign County EDC.

### Base-case SDE (`build_model.simulate`)
| | Year 1 | Year 3 | Year 5 | Year 10 |
|---|---|---|---|---|
| Pessimistic | −$4.4k | −$4.6k | −$5.4k | −$9.1k |
| **Base** | **−$0.2k** | **$10.3k** | $12.2k | **$12.7k** |
| Optimistic | $17.9k | $64.7k | $280k | $854k |

- **Base, after a market wage:** −$11.7k in year 3 and −$9.3k in year 10.
- **Base active accounts:** 12.6 at month 36, 16.6 at month 120.
- **Base minimum cumulative cash:** about −$4.0k. The $1,000 budget does not cover the working capital.
- **Hired sellers:** the base has none. I tested base plus one rep from year 3: year-3 SDE falls to about −$43k, so reps destroy value at base economics.
- **Optimistic case:** assumes 25% gross margin, $1,200 of monthly revenue per account, 2.5% monthly churn, plus 1 rep in years 3–5 and 2 from year 6. It is the only case where this becomes a real business.
- **Red-team conventions followed:** fractional_staffing = 1, founder delivery FTE = 0.15, founder selling effort 0.20 in year 1 and 0.25 from year 2 (base). Close rate, order frequency and churn are all graded E.

**How the model maps the business:** a "customer" is an active plant account that sends repeat requests for quotes (RFQs). Monthly revenue per account is RFQs × win rate × average order value:
- **Base:** $650 a month at 82% variable cost, so **$117 of monthly gross profit per account**.
- **Pessimistic:** $46. **Optimistic:** $300.

### The five numbers that matter most
1. **Realized gross margin of about 18%, range 12–25% (E).** The team assumed 25–50%. A broker without stock buys at other dealers' public prices:
   - Artisan Technology Group, in Champaign, lists four used Allen-Bradley 1747-L542 processors at $385–$605, and says it supplies resellers (C).
   - Industrial Automation Co, Classic Automation and MRO Electric all advertise 2-year warranties and same-day quotes (C).
   - For calibration: Grainger's low-touch online segment, which holds its own supply, makes 29.9%; full-service distributors make 39–45% (A, 10-K and SEC XBRL data).
2. **About $117 of gross profit per active account per month (E)**, so it takes about 43 accounts to earn $5k a month. The founder can personally serve only about 10.
3. **About 3.5 founder hours per won order, counting lost quotes (E).** That is roughly **$35–45 of gross profit per hour**, which is a wage, not a business.
4. **Plants pay in 41–69 days (A).** That is the receivables range of Grainger, MSC, Fastenal, Applied and DXP. Flex-N-Gate in Urbana defaults to net 45 after receipt (C). Dealers sell on card or prepay unless he has approved credit. Card float is limited for him: federal rules (Reg Z 12 CFR 1026.51, A) bar issuers from opening a consumer card for anyone under 21 without independent income or a cosigner. So he must fund parts, about $4–6k by around 10 accounts.
5. **The reachable market is small (A, Census County Business Patterns 2023).**
   - 588 manufacturing establishments and about 32.8k employees across Champaign, Vermilion, Macon, McLean, Piatt, Douglas, Coles and Sangamon counties. About 195 of them have 20+ employees.
   - Another 582 establishments sit in a 60–120-minute ring (Peoria, Tazewell, Kankakee and others).
   - Big corporates (ADM, Caterpillar) are reachable only through their own procurement systems. At ADM, only an internal ADM user can start a new-supplier request, which then needs a W-9 and bank-payment (ACH) forms (C).

### Other primary findings
- **PLCCenter is no longer independent.** plccenter.com now permanently redirects to radwell.com, so the channel has consolidated.
- **Some competitor pages were unreadable.** Radwell, DO Supply, PDF Supply, Galco, Zoro, eBay and euautomation.com all returned 403, so their prices are unknown (U). The old eu-automation.com domain now redirects to an unrelated German site.
- **Counterfeits are real for obsolete parts.** In a 2012 GAO report, all 12 obsolete or rare parts that went to lab testing were "suspect counterfeit," sourced from 396 online vendor responses (A, though it covers military electronics).
- **Vendor setup:**
  - Flex-N-Gate's terms require insurance naming the buyer as additional insured, covering general, product, recall, auto and workers' comp. They also allow the buyer to withhold payment and offset amounts owed.
  - General liability insurance has a median cost of about $45 a month (Insureon, C).
  - No licence or age bar applies, and he can sign contracts at 19. A one-person vendor is still a hard sell to plants, and the large plants route MRO through incumbent distributors.
- **A 19-year-old on approved-vendor lists:** realistic at small and mid-size plants (W-9, ACH form, insurance certificate). Hard at the large corporates.

### Middleman vs equipment-financing brokerage
**Worse, on every axis that matters for him.** The finance-side figures are my estimates (E): I was not allowed to read the other deep dives, so I did not re-verify them.
- **Per deal:** about $120–150 of gross profit per parts order, versus finance commissions usually in the thousands per funded deal.
- **Per hour:** a fraction of what finance referrals likely earn.
- **Working capital:** the parts broker carries 45–60 days of receivables; a finance broker is paid by the lender when the deal funds.
- **Liability:** the parts broker carries warranty, dead-on-arrival and counterfeit exposure.
- **Defensibility:** the supply is public, so a plant can go straight to the dealer he quoted.

The parts model's only advantages are faster first revenue and credibility on the plant floor. It is best used as a door-opener: the same plants buy equipment, so a parts desk could feed finance referrals.

### Fatal risks
1. **Disintermediation.** Every source he uses (Artisan, IAC and others) sells directly and is visible on Google; Artisan is about 10 minutes from campus.
2. **Margin and time.** About 18% gross margin and about $40 per hour can never pay for staff, so it cannot scale beyond the founder.
3. **Working capital** for a cardless 19-year-old against 45–60-day payment terms.
4. **One counterfeit or dead-on-arrival part** on a line-down order ends the account and his reputation.
5. **Premed time competition.** The base case assumes 0.20–0.25 FTE of selling forever, which caps it near 17 accounts.

### $1,000 test, in brief
- **Spend:** $200 mileage, $40 line cards, $45 phone, $150 insurance only if a plant requires it, $565 working capital for the first orders.
- **Day 1 (free desk test):** price 30 real obsolete part numbers across 4–6 dealers to measure the actual spread.
- **Then:** 60 plant contacts over 90 days.
- **Continue if:** at least 15 RFQs from 8+ plants, 4+ won POs, realized gross margin ≥20%, 3+ plants send a second RFQ, ≤3.5 hours per won order, no bad debt.
- **Kill if:** fewer than 8 RFQs, fewer than 2 POs, gross margin under 12%, more than 5 hours per order, or any unresolved counterfeit or DOA incident.
- **Pivot if:** RFQs come in but the win rate or margin is low. Options: a stocking test on repeat SKUs, a referral deal with a dealer, or equipment-finance referrals to the same plants.

### What would make me wrong
- Plants pay a premium above 30% for a local 24-hour sourcing desk and do not go to the dealer directly.
- Dealer discounts for resellers of 15–25% exist. Artisan advertises reseller sales but publishes no discount (U).
- The typical order is above $2,000 (drives and HMIs) rather than about $800, which doubles gross profit per hour.
- Radwell's prices, which I could not see, sit far above the smaller dealers', creating a visible arbitrage.
- Win rates above 40%, with accounts sending RFQs weekly.
- The founder goes full-time much sooner than a premed path implies.
- The RFQ log shows repeat SKUs that justify stocking. That route (buy surplus lots cheaply, sell at 40–60% gross margin) is the only real ceiling-raiser, but it is a different, capital- and skill-heavy business that competes with an established surplus dealer in Champaign.

**Ceiling:** a solo broker part-time earns about $10–25k a year in SDE. Full-time with staff at optimistic economics, about $100–300k. Only a stocking surplus or repair house could reach $0.5–2M EBITDA, and that needs inventory capital plus testing and repair skills he doesn't have.

**Evidence gaps (U):** I could not see Radwell or EU Automation prices, dealer reseller discounts, or any sale prices for a broker like this. The Census API now requires a key, so I used the CBP flat file. I did not re-verify the Illinois LLC fee or the resale and manufacturing-exemption forms (the pages returned 404).

## Verdict vs team view

weakened

## Why

The team's PARK was generous. Re-checked primary evidence: (1) the spread is thin and visible. A stockless broker buys at other dealers' public prices; a Champaign surplus dealer (Artisan TG) lists used SLC 5/04 1747-L542 at $385-$605, sells to resellers and to anyone with Google, and national houses (IAC, Classic Automation, MRO Electric) offer 2-year warranties and same-day quotes. Realistic broker GM is 15-25%, not 25-50%. (2) Plants pay slowly: MRO distributor DSO is 41-69 days (SEC XBRL) and Flex-N-Gate's default is net 45, so a 19-year-old must fund parts. Under-21 card rules limit his float. (3) Per order he earns about $120-150 gross for about 3.5 hours of work including lost quotes, so roughly $35-45/hour. Base SDE is about -$0.2k in year 1, $10k in year 3 and $13k in year 10. That is below a market wage, and hiring sellers loses money at base economics. Useful as a cheap demand probe and a feeder into a stocking surplus business; not a $60M path, and worse than equipment-finance brokerage for this founder.

## Business model

Register a sole proprietorship/LLC with the Illinois Department of Revenue. Build a list of central-Illinois plants (EPA TRI and EDC lists in prospects.csv). Visit or call their maintenance supervisors and buyers with one offer: 'send me the obsolete or hard-to-find part numbers your usual distributor can't get; I'll quote within 24 hours with a tested unit and a 1-2 year warranty.' For each RFQ, search 3-6 surplus/refurb dealers (Artisan Technology Group in Champaign, Industrial Automation Co, Classic Automation, MRO Electric, Radwell/PLCCenter) and pick the best tested unit with a warranty. Quote 15-30% above landed cost. Win the PO, then pay the dealer by card or prepay and have it drop-shipped. Pass through the dealer's warranty, invoice through the plant's portal or by email (net 30-60), and collect. Never buy from unknown marketplace sellers (counterfeit risk). Never claim to be an authorized distributor. Keep no inventory.

## Ideal customer profiles

| name | firmographics | pain | budget_evidence | source_ids |
|---|---|---|---|---|
| Independent or mid-size plant with legacy automation (20-250 employees) | NAICS 311/326/332/333/336 plants in Champaign, Vermilion, Macon, Douglas, Coles, McLean counties; e.g. Clifford-Jacobs Forging, Wirco, Advanced Filtration Systems, Danville Metal Stamping, Carstin Brands, C.H.I. Overhead Doors, Anamet Electrical, Justrite; 1 maintenance supervisor + 1 buyer, no integrated-supply contract | An obsolete SLC-500/PLC-5/older drive fails; line down; OEM has discontinued the part; the buyer has no time to search 6 surplus sites | Unplanned-downtime parts are bought on PO or p-card in the $150-$4,000 range (dealer price points R05-S011, R05-S015); local manufacturing is ~588 establishments / ~32.8k employees in 8 counties (R05-S001) | ["R05-S001", "R05-S011", "R05-S015", "R05-S023"] |
| Food/ag processing plant of a large corporate (secondary) | ADM, Primient, Kraft Heinz Champaign, Mars Petcare Mattoon, Tillamook Decatur, Viscofan Danville; 100-4,000 employees; Coupa/Ariba procurement | Large legacy installed base; MRO normally through Grainger/Applied/Motion or integrated supply; one-offs for obsolete parts still occur | ADM Decatur 4,000 employees; Primient 600 (R05-S021); onboarding via Coupa requires an internal ADM requester, W-9 and ACH (R05-S019) | ["R05-S019", "R05-S021", "R05-S023"] |
| Machine builders / integrators / repair shops (reseller channel) | Small panel shops and integrators in Peoria/Decatur/Champaign that service plant equipment | Need a fast hunter for discontinued parts during retrofits | U - no public evidence retrieved | [] |

## Initial offer

'Obsolete-parts hunting desk': 24-hour quote on any discontinued automation/MRO part number; tested units only from named, warrantied dealers; 1-2 year warranty passed through; no minimums; net 30 for approved plants; he handles the search, the vendor vetting and the return if the part is dead on arrival.

## Pricing

**Our price:** Landed dealer cost + 15-30% (target ~20% realized gross margin after card fees, freight and returns); no fee on unfilled RFQs

**Rationale:** Must stay at or below what the buyer would find with 10 minutes of Google, since the same dealers sell directly. The broker's margin pays for search time, vetting and one point of contact, not for scarcity.

### Competitor prices

| competitor | price | source_id | grade |
|---|---|---|---|
| Artisan Technology Group (Champaign) | Allen-Bradley 1747-L542 used $385/$385/$395/$605; 1746-NI8 used $325-$345; 1756-ENBT/A used $550; 1756-L61S used $595; 1756-IB16I/D used $145 | R05-S011 | C |
| Industrial Automation Co | Mitsubishi MR-J2S-200A $1,258; Siemens 6AV2124-0MC01-0AX0 $4,174; Spectrum 1746SC-NI8U $1,767 | R05-S015 | C |
| Radwell / PLCCenter | U - pages returned 403; plccenter.com redirects to radwell.com | R05-S017 | U |
| Grainger (benchmark GM) | High-Touch GM 41.7%, Endless Assortment (Zoro) GM 29.9% FY2025 | R05-S032 | A |


## Market evidence

### Counts

| geo | metric | value | source_id | grade |
|---|---|---|---|---|
| Champaign, Vermilion, Macon, McLean, Piatt, Douglas, Coles, Sangamon counties | Manufacturing (NAICS 31-33) establishments, 2023 | 588 | R05-S001 | A |
| Same 8 counties | Manufacturing employment, 2023 | ~32,800 | R05-S001 | A |
| Same 8 counties | Manufacturing establishments with 20+ employees (derived) | ~195 | R05-S001 | A |
| Champaign County | Mfg establishments / employment | 125 / 6,716 | R05-S001 | A |
| Macon County (Decatur) | Mfg establishments / employment | 87 / 6,680 | R05-S001 | A |
| Extended ring (Peoria, Tazewell, Kankakee, Woodford, Moultrie, etc.; 60-120 min) | Mfg establishments | 582 | R05-S002 | A |
| Illinois | Mfg establishments / employment | 12,465 / 544,438 | R05-S003 | A |
| 10 central-IL counties | Active EPA TRI reporting facilities (2022-2024), mostly plants | 81 | R05-S023 | A |

**Notes:** Reachable market for a part-time broker is perhaps 150-300 plants with automation and no integrated-supply lock-in (E). Even if every one of 200 plants spent $5k/yr through him at 20% GM, that is $200k gross profit: the local ceiling is small. Scaling means national phone/SEO selling, where Radwell, IAC and others already own the part-number search results. api.census.gov now needs a key (302), so the CBP flat file was used.


## Competitors

| name | pricing | positioning | weakness | source_id |
|---|---|---|---|---|
| Radwell International (incl. PLCCenter) | U (site blocks automated reads) | Largest US surplus/repair house; plccenter.com 301-redirects to radwell.com, i.e. consolidated | Pricing not transparent to us; large-company service; U | R05-S017 |
| Industrial Automation Co (IAC) | Published online prices; e.g. $1,258 servo amp, $4,174 HMI | 2-year warranty on most products, same-day quote, same-day shipping, 65,000+ customers | Remote; can't walk the plant floor | R05-S015 |
| Classic Automation | 'Transparent pricing available online' | Surplus & repair; ~1M parts in stock; 2-year warranty; 2-4 week repair | Remote | R05-S014 |
| MRO Electric and Supply (with DO Supply / PDF Supply) | Email quote in minutes, free shipping | 2-year warranty, same-day ship; Raleigh NC | Remote | R05-S016 |
| Artisan Technology Group (Champaign, IL) | Used AB modules $145-$605 listed | Local surplus dealer; sells to resellers AND end users; 1-year warranty, 30-day returns; PLC repair | None relevant: it is 10 minutes from the founder and already local to his customers - it is both his best supplier and his most direct competitor | R05-S010 |
| EU Automation | U (403; eu-automation.com now redirects to an unrelated German site) | Obsolete-parts specialist (team claim, not re-verified) | U | R05-S018 |
| Grainger / MSC / Fastenal / Applied / Motion | GM 30-45% (A) | Incumbent MRO suppliers with branches, VMI, integrated supply and credit terms; mostly current-catalog items | Don't chase obsolete one-offs (team claim, E) - this is the gap the broker would fill | R05-S004 |

## Customer acquisition

### Channels ranked

| channel | why | cost_per_month | expected_conversion | grade |
|---|---|---|---|---|
| In-person plant visits (maintenance office / purchasing) within 60 min | Only edge a local 19-year-old has over national houses is a face and a 24-hour promise | 120 | ~1 in 8 plants visited sends an RFQ within 60 days (E) | E |
| Cold calls to maintenance supervisors / buyers | Cheap, scalable within 15 h/week | 20 | ~10% connect, ~30% of connects send a test RFQ (E) | E |
| Referrals from Artisan-type dealers (overflow / out-of-stock) | Dealers sometimes can't fill; partnership possible | 0 | U | U |
| Part-number SEO / Google Ads | How Radwell/IAC acquire | 0 | Not viable without inventory and a catalog; saturated | E |

### Funnel

**Touches per week:** 40

**Reply or connect rate:** 10%

**Meeting rate:** 30% of connects send an RFQ

**Close rate:** 25-30% of RFQs won; ~40% of RFQ senders become repeat accounts

**Cycle days:** RFQ->PO 2-14 days; first RFQ to vendor setup 30-90 days

**Grade:** E

**Notes:** No public conversion data exists for this niche; all values are estimates to be measured in the $1k test.



## Regulatory assessment

| requirement | authority_or_statute | founder_can_do_at_19 | cost_usd | source_id |
|---|---|---|---|---|
| Illinois business registration (REG-1) for sales/use tax; collect tax or accept resale/manufacturing exemption certificates | Illinois Department of Revenue | yes | 0 | R05-S031 |
| Entity (LLC) optional at start; sole proprietorship acceptable for validation | Illinois Secretary of State (fee not re-verified) | yes | 150 |  |
| General/product liability insurance; certificate naming plant as additional insured on request | Plant purchase terms (e.g. Flex-N-Gate T&Cs s.22) | yes | 540 | R05-S026 |
| Vendor onboarding: W-9, ACH form, supplier portal (Coupa/Ariba), code of conduct, sanctions clause | Plant procurement (ADM Coupa; Flex-N-Gate supplier resources) | yes | 0 | R05-S019 |
| Honest condition and authorization claims (no 'authorized distributor', no OEM-warranty claims on surplus); trademark use only to identify genuine goods | Lanham Act / FTC Act s.5 (general); dealers' own disclaimers | yes | 0 | R05-S015 |
| Counterfeit-avoidance: buy only from established dealers with warranties; never from anonymous marketplace sellers | Commercial warranty liability under seller T&Cs (FNG s.10) | yes | 0 | R05-S029 |
| Business credit card to float supplier payments | 12 CFR 1026.51(b) (under-21 ability-to-pay rule for consumer cards) | needs partner | 0 | R05-S030 |

## Operations and fulfilment

### Steps

| step | who | hours_per_unit | tools |
|---|---|---|---|
| Receive RFQ (email/phone/visit), confirm exact part number, series/revision, firmware, condition acceptable | Founder | 0.25 | Email, phone |
| Search 3-6 dealers; check condition, warranty, stock, lead time | Founder | 0.6 | Dealer sites, phone |
| Quote the plant (price, condition, warranty, ship date) | Founder | 0.2 | Quote template |
| Follow up; ~70-75% of quotes are lost (the cost of lost quotes is ~1.8 h per won order) | Founder | 1.8 | CRM sheet |
| Receive PO; buy from dealer by card/prepay; drop-ship to plant | Founder | 0.3 | Card |
| Track delivery, handle DOA/return via dealer warranty | Founder | 0.15 | Email |
| Invoice in plant portal; collect net 30-60; reconcile | Founder | 0.25 | QuickBooks, Coupa/Ariba supplier portals |

### Tools

| tool | price | purpose |
|---|---|---|
| Spreadsheet CRM + Gmail | $0 | Prospects, RFQ log, win/loss |
| Accounting software (QuickBooks-type) | ~$20-40/mo (E, not verified) | Invoices, AR aging |
| Business phone number (VoIP) | ~$10-20/mo (E) | Separate line |
| General liability incl. products | ~$45/mo median (C) | COIs for plants |


## Unit economics

**Price per unit:** ~$800 average won order (E; range $150-$4,000)

**Variable cost per unit:** ~$656 (part at dealer price + card fee + absorbed freight + returns reserve)

**Gross margin pct:** ~18% base (12-25%)

**Cac:** ~$150 cash + founder time per new active account (E)

**Ltv:** ~$2,600 gross profit per account (base $117/month / 4.5% monthly churn)

**Payback months:** ~1.3 on cash CAC; founder time is the real cost (~3.5 h per won order => ~$35-45 per hour)

**Grade:** E

**Notes:** The base has no hired sellers because they lose money at $117 GP/account/month. Working capital: at $10k/month revenue and DSO 50 with 20-day card float, ~$5-6k is tied up. The model's base minimum cash is about -$4k, so the $1,000 budget is not enough beyond the first few POs.


## Decision-critical numbers re-verified

| claim | team_value | verified_value | changed | source_id | grade |
|---|---|---|---|---|---|
| Fastenal gross margin FY2025 | 45.0% | 45.0%; operating margin 20.2% | False | R05-S007 | A |
| Grainger High-Touch / Endless Assortment GM | 41.7% / 29.9% | 41.7% / 29.9% (10-K FY2025); total 39.1%, OpM 13.9% | False | R05-S032 | A |
| MSC gross margin | ~40.8% (B, FY2025) | 40.9% FY2026, 40.8% FY2025; OpM 8.0% | True | R05-S005 | A |
| Broker gross margin | 25-50% (E) | ~12-25%, base 18% (E anchored on public dealer prices, 2-year dealer warranties and Grainger EA 29.9% for a low-touch online model with its own supply) | True | R05-S011 | E |
| Customer payment terms | net-30 (credit risk) | MRO distributor DSO 41-69 days; Flex-N-Gate default net 45 after receipt | True | R05-S027 | A |
| Card float 30-55 days funds parts | assumed available | Under-21 consumer card issuance needs independent income or cosigner (Reg Z 1026.51); dealer terms only with approved credit | True | R05-S030 | A |
| Owner income y3 base | $50k | ~$10k SDE (model base); EBITDA after market wage negative | True | R05-S033 | E |
| Startup capital | $1,000 | $1,000 to start; ~$4-6k working capital by ~10 accounts | True | R05-S004 | E |
| Competitors include PLCCenter as independent | PLCCenter listed separately | plccenter.com redirects (301) to radwell.com | True | R05-S017 | C |
| Local market size | not quantified | 588 mfg establishments / ~32.8k employees in 8 counties; ~195 with 20+ employees | True | R05-S001 | A |
| Local supply | not identified | Artisan Technology Group (Champaign) explicitly supplies resellers and also sells direct | True | R05-S010 | C |

## The 28 research questions

**1. What is sold.** Sourcing of discontinued or hard-to-find automation and MRO parts (PLC modules, drives, HMIs, sensors, pneumatics) for plants. He sells search, vetting and a single point of contact. The parts are drop-shipped from surplus or refurb dealers, with their 1-2 year warranty passed through.

**2. Who pays.** Plant maintenance departments, through purchasing (PO or p-card). Targets are mid-size independent plants in central Illinois. Large corporates (ADM, Caterpillar) are reachable only through internal requesters and procurement portals.

**3. Why they pay.** A line is down and the OEM no longer sells the part. Downtime costs far more than the part. The buyer lacks the time or knowledge to search several surplus sites.

**4. Problem solved.** It saves the buyer search time and lowers the risk of a dead-on-arrival or counterfeit part. It does nothing about scarcity, because the stock sits with dealers who also sell directly.

**5. Purchase frequency.** Per transaction. A good account might send RFQs weekly, but most plants have an obsolete-part emergency only a few times a month or less (E).

**6. Competitors.** Radwell/PLCCenter (consolidated), Industrial Automation Co, Classic Automation, MRO Electric/DO Supply/PDF Supply, EU Automation, and Artisan Technology Group in Champaign. Also Grainger, MSC, Fastenal, Applied and Motion for current-catalog MRO, and eBay.

**7. How successful companies acquire customers.** SEO on millions of part-number pages, same-day quotes, 2-year warranties, large inventory (IAC, Classic, MRO Electric pages), and repair services. Field reps and vending/VMI for the broadline distributors.

**8. Actual market prices.** Used Allen-Bradley SLC/ControlLogix modules list at $145-$605 at Artisan. Servo amplifiers and HMIs list at $1,258-$4,174 at IAC (C). Radwell prices could not be retrieved (U). Broadline MRO gross margins are 30-45% (A).

**9. Gross and net margins.** Estimated broker gross margin is about 18% (12-25%) after card fees, freight and returns (E). Net margin after founder time is about zero: SDE is about $10k on about $98k revenue in year 3 base. For context, public distributors earn 8-20% operating margin with full stock and branches (A).

**10. Sales cycle.** An RFQ turns into a PO in 2-14 days. The first RFQ from a new plant takes 1-3 months, including vendor setup.

**11. Licences/insurance.** Illinois Department of Revenue registration, an optional LLC, and general/product liability insurance (median about $540/yr). Plants may require certificates of insurance naming them as additional insured. No licence is needed and nothing is age-restricted. Card credit is limited for under-21s.

**12. Difficulty of establishing credibility.** High. A 19-year-old premed student with no industrial background must convince maintenance supervisors that he can identify the right series and revision and vet parts. National houses offer 2-year warranties and in-house testing that he cannot match.

**13. Initial capital.** $1,000 to start. About $4-6k of working capital is needed once he has around 8-10 active accounts, because of net 45-60 AR (model minimum cash about -$4k).

**14. Capital to scale.** As a stockless broker, more capital does not scale profit. Scaling means becoming a stocking surplus/repair house: $100k-$500k+ of inventory plus test benches and technicians.

**15. What $1,000 validates.** Whether plants will send RFQs to him at all, his win rate against dealers' public prices, his realized gross margin, hours per won order and actual DSO. These are measured from real POs.

**16. What invalidates.** Fewer than 8 RFQs from 60 plant contacts, fewer than 2 won POs in 90 days, realized gross margin under 12%, more than 5 hours per won order, or plants buying direct from the dealers he quoted.

**17. Founder hours.** About 15 h/week in term: about 7 h selling, about 4-6 h quoting and fulfilment, and 1-2 h admin. Delivery is capped at about 0.15 FTE, roughly 10 accounts.

**18. Can employees do it.** Partly. A purchasing/quote coordinator can do the search and quote work. At base economics ($117 gross profit per account per month) a coordinator costing about $4.5k/month needs about 40+ accounts just to break even.

**19. Recurring?.** Partial. Accounts repeat, but each order is won separately against alternatives. There are no contracts.

**20. What stops replication.** Nothing does. The supply is public and the buyer can Google the same dealers. The only defence is service speed and relationships.

**21. Operational risks.** Counterfeit, mislabeled or dead-on-arrival parts; a wrong series or firmware revision; dealer warranty disputes; plant payment delays and setoffs; card limits; returns he has to absorb.

**22. Likely bottleneck.** Founder hours (about 3.5 h per won order at roughly $35-45/hour gross) and a reachable local market of a few hundred plants.

**23. What extra capital unlocks.** Inventory, which turns the business into a surplus dealer whose real margin comes from buying stock cheaply at liquidations. That is a different, capital- and skill-intensive business, and the $1k test does not prove it.

**24. Recession performance.** Mixed. Plants repair rather than replace in downturns, which raises obsolete-parts demand. But plant closures, tighter payment terms and price-shopping hurt a thin-margin broker (E). Grainger's 10-K notes slowdowns cause customers to idle facilities and pressure terms (A).

**25. Failure modes.** Plants go direct to the dealer after the first quote. Win rates stay low against established houses. A counterfeit or DOA part ruins his reputation. Working capital gets squeezed. He drifts back to premed coursework.

**26. Exit.** Essentially none as a stockless broker; it is a job. A stocking surplus/repair shop with inventory and a customer list might sell for 2-4x SDE (E, no comps retrieved).

**27. Skills built even if it fails.** Industrial B2B selling, plant procurement processes, AR management, automation-hardware literacy, and supplier vetting. These are moderately transferable.

**28. Can it generate capital for a larger venture.** No, not meaningfully. Base cumulative retained cash is about $63k over 10 years. It could identify demand for a stocking or repair business or for equipment-finance referrals.

## The $1,000 validation challenge

### Spend items

| item | usd | why |
|---|---|---|
| Illinois Department of Revenue registration (sole proprietorship) | 0 | Must collect tax or take exemption certificates |
| Mileage for ~25 plant visits within 60 min | 200 | In-person is his only edge |
| Simple printed line card / business cards | 40 | Leave-behind at maintenance offices |
| VoIP number (3 months) | 45 | Separate business line |
| General liability with products (only when a plant requires a certificate of insurance) | 150 | Vendor setup requirement |
| Working-capital reserve to prepay the first 1-2 dealer orders | 565 | Plants pay net 45-60; dealers want card or prepay |

### Day1

- Pick 30 real obsolete part numbers (SLC-500, PLC-5, PanelView, older PowerFlex/Siemens S5/S7-300, Mitsubishi MR-J2S). Record asking price, condition and warranty at 4-6 dealers to measure price dispersion. This is a desk test of the achievable spread.
- Register with IDOR; set up the RFQ log spreadsheet
- Shortlist 60 plants from prospects.csv within 60 min

### Week1

- Visit 8-10 plants (maintenance office or purchasing), cold-call 30, ask for their 'can't find' list
- Read each plant's supplier onboarding requirements (W-9, ACH, COI)
- Ask Artisan Technology Group's reseller desk about dealer terms through its published wantlist channel only if a live RFQ exists. Do not request quotes speculatively.

### Month1

- 60 plant contacts; target 8+ RFQs from 5+ plants
- Quote every RFQ within 24 h; log win/loss reason (price vs. speed vs. trust)
- First 1-2 POs; measure hours per order, realized gross margin, days to payment

### Day90

- Decision on: RFQs, won POs, realized gross margin, repeat RFQs, hours per won order, DSO, any DOA/counterfeit incidents

**Continue if:** >=15 RFQs from >=8 plants AND >=4 won POs AND realized GM >=20% AND >=3 plants sent a second RFQ AND <=3.5 h per won order AND $0 bad debt

**Pivot if:** RFQs plentiful (>=15) but win rate <15% or GM <15%: pivot to (a) referral/finder arrangement with a dealer, (b) a stocking test on 3-5 repeat SKUs, or (c) equipment-finance referrals to the same plants

**Kill if:** <8 RFQs from 60 contacts, or <2 won POs in 90 days, or realized GM <12%, or >5 h per won order, or any unresolved counterfeit/DOA incident

**Why this tests real demand:** Only signed plant POs, paid invoices and repeat RFQs count. A website or LLC proves nothing. The day-1 price-dispersion desk test measures the spread before any customer is contacted.


## Proving backing-worthiness

**Smallest credible demonstration:** Twelve months with >=15 active accounts, >=$15k/month revenue at >=20% realized GM, DSO <55, zero unresolved quality incidents, and RFQ logs showing repeat SKUs that could justify stocking.

**Accelerate vs subsidise:** Up to ~$10k of working capital accelerates (it lets him take bigger POs). Beyond that, capital in a stockless broker only subsidises salaries. Capital only accelerates if the business becomes a stocking surplus/repair dealer, which this test does not prove.


## Recession behaviour

Mixed (E): repair-not-replace raises obsolete-part demand, but plants delay payments and price-shop. Grainger 10-K warns slowdowns lead customers to idle facilities and pressure terms (A, R05-S032).

## Failure modes

- Plant buys direct from the dealer after seeing his quote
- Low win rate vs Radwell/IAC/Artisan
- Counterfeit or DOA part; wrong series/firmware
- Working-capital squeeze from net 45-60 AR with no card credit
- Founder time conflicts with premed/MCAT
- Large plants refuse a one-person vendor or require integrated-supply channels

## Exit path

**Path:** No real exit as a stockless broker (owner-dependent). A stocking surplus/repair dealer could sell to a regional distributor or a surplus house.

### Comps

| deal_or_benchmark | multiple | source_id | grade |
|---|---|---|---|
| Comparable transaction for a one-person obsolete-parts broker | U - none found |  | U |
| Team estimate for MRO distributor sale | 3-5x EBITDA (E) | R05-S033 | E |
| Public MRO distributors' operating margins (context, not multiple) | OpM 8-20% (MSC 8.0%, DXP 8.8%, Applied 11.1%, Grainger 13.9%, Fastenal 20.2%) | R05-S004 | A |


## Realistic ceiling

As a stockless part-time broker: ~$10-25k/yr SDE. Full-time with a coordinator and 1-2 reps at optimistic economics: ~$100-300k SDE by year 5+. A stocking surplus/repair dealer (a different business) might reach $0.5-2M EBITDA, as the team said, but that needs inventory capital, testing skill and national SEO.

## Pathway C (capital engine -> larger enterprise)

The RFQ log is the asset. If it shows repeat obsolete SKUs, he can buy surplus lots at liquidations, test them and sell at 40-60% GM like the dealers he currently buys from. He could later acquire a small repair/surplus shop. This is plausible but slow, and it competes with an established surplus dealer in his own town.

## What would make this recommendation wrong

- Plants pay a meaningful premium (>30%) for a local 24-hour sourcing desk and do not go direct to dealers
- Dealer reseller discounts of 15-25% exist (unverified; Artisan advertises reseller sales but no discount)
- Typical won order is >$2,000 (drives/HMIs) rather than ~$800, doubling GP per hour
- Win rate >40% and accounts send several RFQs a week
- Founder becomes full-time sooner than premed path implies
- Radwell/IAC prices (unverified) are much higher than the smaller dealers', creating a visible arbitrage

## Launch kit

**Cold call script:** Hi, this is [name] with [business], a parts-sourcing desk based in Champaign. I won't take long. I help plants around here find discontinued automation parts, like SLC-500 cards, old PanelViews and older drives, when the usual distributor says it's obsolete. I quote within 24 hours, I only source tested units from established dealers, and they come with a 1-2 year warranty. Who handles those 'can't find it' parts for you? ... Is there a part number on your list right now I could try to find for you today?

### Cold emails

- Subject: Obsolete parts list - 24-hour quotes

Hi [Name], I run a small sourcing desk in Champaign for discontinued automation and MRO parts (SLC-500/PLC-5, PanelView, older PowerFlex/Siemens/Mitsubishi drives). Send me any part numbers your regular supplier can't get. You'll have a quote within 24 hours: tested units from established dealers, 1-2 year warranty, no minimums. If it's useful, reply with one part number and I'll show you what I can do. [Name], [phone]
- Subject: Re: Obsolete parts list

Following up in case a part is holding up a line or a spares shelf. Even one part number is a fine test. I'll tell you honestly if I can't beat what you can find.
- Subject: Last note - spares for legacy controls

I'll stop here. If you ever have a discontinued part on a work order, I'm 60 minutes away and quote within a day. Happy to stop by with a line card.

**Linkedin message:** Hi [Name], I run a small obsolete-automation-parts sourcing desk out of Champaign serving central-Illinois plants. If your team ever hits a discontinued PLC/drive/HMI part, I'd be glad to quote within 24 hours. Would you be open to sending one part number as a test?

**Voicemail:** Hi [Name], [name] from [business] in Champaign. We find discontinued automation and MRO parts for plants here in central Illinois, with 24-hour quotes and warrantied, tested units. If you've got a part number you can't source, call or text me at [number]. Thanks.

### Discovery questions

- Which legacy control platforms are still running here (SLC-500, PLC-5, older drives/HMIs)?
- When a part is obsolete, who finds it today and how long does it take?
- Who do you buy surplus from now (Radwell, eBay, local)? What do you like or dislike?
- What does your vendor setup require (W-9, COI limits, portal)?
- Payment terms for new vendors? P-card allowed under a dollar limit?
- What warranty do you expect on used/surplus parts?
- Can I see your 'can't find' or critical-spares list?

### Objections

| objection | response |
|---|---|
| We just buy from Radwell / Google it ourselves | Fair. Use me when it isn't in stock there or you don't have time. I search several dealers, check condition and warranty, and you get one quote within a day. If I can't beat it, I'll say so. |
| You're a student, how do we know the part is real? | I only buy tested units from established dealers that publish 1-2 year warranties, and I pass the warranty through. If it's DOA, I handle the return. Try me on one non-critical part first. |
| We can't add new vendors | Understood. Is there a p-card limit I could work under for urgent one-offs? Or I can quote, and if the price works you can buy through an existing channel. |
| Your price is higher than the website | Then buy it there. My fee covers searching, vetting and handling returns. For parts you can't find, that's where I earn it. |

**Proposal outline:** One page: scope (obsolete/hard-to-find parts, RFQ within 24 h), sourcing standards (named dealers only, tested, 1-2 yr warranty pass-through, no anonymous marketplace sellers), pricing (quoted per part, no fees on unfilled RFQs), terms (net 30 requested, p-card accepted), insurance certificate, W-9, contact.

### Suppliers or partners

| name | role | source_id |
|---|---|---|
| Artisan Technology Group (Champaign) | Local surplus supplier with explicit reseller desk; also a direct competitor | R05-S010 |
| Industrial Automation Co | National surplus/refurb supplier, 2-yr warranty | R05-S015 |
| Classic Automation | Surplus & repair supplier, 2-yr warranty, repair 2-4 weeks | R05-S014 |
| MRO Electric and Supply | Surplus supplier, 2-yr warranty, same-day ship | R05-S016 |
| Radwell / PLCCenter | Largest surplus/repair house (pages not retrievable) | R05-S017 |
| ERAI | Counterfeit/high-risk supplier database (membership) | R05-S025 |

### Software stack

| tool | price | purpose |
|---|---|---|
| Google Sheets CRM/RFQ log | $0 | Pipeline and win/loss |
| Gmail/Google Workspace | $0-$14/mo (E) | Email |
| QuickBooks-type accounting | ~$20-40/mo (E) | Invoicing, AR aging |
| VoIP number | ~$15/mo (E) | Business line |

**Student weekly schedule:** Tue/Thu afternoons (6 h): plant visits within 60 min, 4-5 plants per trip. Mon/Wed/Fri 7:30-8:30am (3 h): cold calls to maintenance offices (they start early). Evenings (4-5 h): RFQ searches, quotes, PO handling, portal invoicing. Sunday (1 h): metrics review and next week's call list.

### Weekly metrics

| metric | target |
|---|---|
| Plant touches (visits+calls+emails) | 40 |
| New RFQs received | 3 |
| Quotes sent within 24 h | 100% |
| Won POs | 1 |
| Realized gross margin | >=20% |
| Hours per won order | <=3.5 |
| AR over 60 days | $0 |

### First 10 actions

- Run the 30-part-number price-dispersion desk test across 4-6 dealers
- Register with IDOR
- Build the 60-plant shortlist from prospects.csv (Champaign, Danville, Decatur, Tuscola/Arcola, Mattoon)
- Write the line card and quote template
- Visit 5 plants in Champaign/Urbana/Rantoul
- Call 30 maintenance offices in Decatur/Danville
- Log every RFQ and its outcome
- Quote within 24 h using named dealers only
- Complete vendor setup at the first plant that issues a PO
- At day 30, compare realized GM and hours/order to the kill thresholds


## middleman_vs_equipment_finance

**Answer:** WORSE than equipment-financing brokerage for this founder (E)

### Why

- Gross profit per transaction: ~$120-150 per won parts order vs equipment-finance broker commissions typically in the low thousands per funded deal (E; not re-verified in this deep dive, as other Atlas deep dives were off-limits)
- Gross profit per founder hour: ~$35-45 for parts (3.5 h per won order incl. lost quotes) vs likely several times that for finance referrals (E)
- Working capital: parts broker must fund parts while plants pay net 45-60 (DSO 41-69 days, A) and a 19-year-old has limited card credit (Reg Z 1026.51, A); a finance broker is paid by the lender at funding and carries no receivables
- Product risk: parts broker carries warranty, DOA and counterfeit exposure (GAO-12-375); a finance broker carries none (but carries disclosure/compliance obligations)
- Defensibility: both are weak, but in parts the supply is public and the buyer can go direct to the same dealer; in finance the broker controls the lender match and paperwork
- Overlap: the same plants buy equipment, so a parts desk could generate finance referrals - the parts business is better seen as a door-opener than as the main engine

**Caveat:** Parts sourcing reaches first revenue faster (one PO within 30-60 days is plausible) and builds plant-floor credibility; if equipment-finance lenders will not onboard a 19-year-old broker (U), the comparison narrows.


## model_results

### Base sde

**Y1:** -195

**Y2:** 6454

**Y3:** 10271

**Y5:** 12174

**Y10:** 12663


### Pessimistic sde

**Y1:** -4425

**Y3:** -4576

**Y10:** -9058


### Optimistic sde

**Y1:** 17910

**Y3:** 64706

**Y5:** 279630

**Y10:** 853809


### Base ebitda after market wage

**Y3:** -11729

**Y10:** -9337


**Base min cumulative cash:** -4004

### Base active accounts

**M36:** 12.6

**M120:** 16.6


**Notes:** From tools/build_model.simulate on model_spec.json. Base+1 rep from y3 tested: y3 SDE about -$43k (reps destroy value at base economics).

