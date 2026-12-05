# F06: Used / refurbished laboratory equipment recommerce (consign-first, then buy-test-recertify-resell) from Champaign-Urbana

_Compiled by the coordinator from the deep-dive analyst's structured output (deep_dive.json) because analysts could not write prose files in this environment. Grades: A primary, B association/research, C press/company, D forum/listing, E estimate, U unknown. Source ids refer to research/deep_dives/F06/sources.jsonl and deliverable 14._

## Analyst's summary (verbatim hand-back)

## F06 deep dive: used and refurbished lab-equipment recommerce. Verdict: WEAKENED compared with the teams' view

The output files are in `/home/user/sandbox/atlas-60m/research/deep_dives/F06/`:
- `deep_dive.json`: all schema keys, all 28 questions answered, 10 verified-number rows.
- `model_spec.json`: all required parameters with p/b/o values, the capital ladder and the milestones. I ran it through the `tools/build_model.py` simulator.
- `sources.jsonl`: 39 sources, F06-S001 to S039.
- `prospects.csv`: 39 real organisations (supply sources and buyers), public business information only.

I could not create the narrative `.md` file in this environment, as the addendum warned, so the narrative below is the summary.

### Verdict
The core idea checks out. Untested surplus lab gear changes hands for tens of dollars, and dealers sell tested gear for thousands.

But the claims that decide the base case could not be confirmed, and supply looks thinner than the teams assumed. For a premed student working about 15 hours a week, the honest base case is a skilled part-time trade earning about **$15–30k a year in owner earnings**. That is below the blind combined estimate of $40–50k and well below the teams' $70k. After charging a market wage for his time, it is roughly break-even.

It is still the cheapest real-demand test on the list. It also builds a useful network among lab managers and knowledge of instruments.

### What I verified or changed

1. **eBay fees are unchanged (A, S001).** eBay charges 13.6% of the sale up to $7,500, 2.35% above that, and $0.40 per order. The first 250 listings a month are free. Lab equipment does not qualify for the 3% heavy-equipment rate.

2. **LabX takes no commission (C, S027).** This corrects T05's assumed ~10% marketplace fee. A single listing costs $30 for 90 days, or plans run $45–$150 a month. LabX claims 240,000+ listings and 1.2M visitors a year (grade D for those traffic claims). Most used listings on LabX say "Please Inquire" instead of showing a price; for example, every used balance on the first page did.

3. **Resale price anchors are now better, but they are still asking prices (C/D).** Marshall Scientific's recertified prices:
   - Eppendorf 5424: $1,980.99
   - Eppendorf 5415R: $3,840
   - Eppendorf 5804R: $5,995
   - Nikon TMS microscope: $2,325
   - Ohaus EX124 balance: $2,425

   Untested used lots on LabX work out to about $1,000–$1,250 per centrifuge (e.g., two 5804R units for $2,500). Other LabX asking prices: biosafety cabinets $700–$3,500; −80 °C freezers $2,000–$6,499; refurbished HPLC stacks $12,999–$19,999.

   **eBay sold prices returned a 403 error**, so no actual transaction prices could be observed (U).

4. **The buying spread appears wide but is unproven (C, S036/S037).**
   - Current bids on public-agency lots run $1–$150. Examples: a Thermo Legend XF centrifuge at $20 and a Beckman GPR at $25.
   - Lots are sold "AS IS, WHERE IS", in unknown working condition, pickup only.
   - The high bidder on one lab lot was an experienced repeat buyer with 15–49 paid auctions.
   - Final hammer prices are unknown.

5. **Supply is the binding constraint, which is new.**
   - Public Surplus had only 9 centrifuge, 5 incubator and 4 microscope lots active nationwide. It had zero −80 freezer, biosafety cabinet, HPLC or analytical-balance lots.
   - GovDeals was not accessible.
   - UIUC is not a Public Surplus seller. The UI System policy site is behind Cloudflare, `ilga.gov` (for the state property statute) was unreachable, and `surplus.illinois.edu` does not resolve.
   - **How UIUC sells its lab surplus remains unverified (U).** The founder has to find out in person in week 1.
   - Verified public routes do exist at UW-Madison SWAP (it has a Lab/Medical auction category), IU Surplus (a store open to the public plus GovDeals) and Ohio State (public sale plus GovDeals).

6. **Competitors:**
   - Marshall gives a 6-month parts-and-labour warranty but charges a **35% restocking fee** and the buyer pays return freight.
   - Copia also gives a 6-month warranty and focuses on automation equipment.
   - **BioSurplus relaunched on 2026-08-03 and says it is "actively rebuilding our inventory"**, which signals a gap in the market.
   - Liquidity Services is unchanged: GMV $1.6B, revenue $477.9M, 6.5M registered buyers (A).

7. **Market counts (A, BLS 2024 establishment data; the Census API now requires a key).**

   | Area | Biotech R&D | Other R&D | Testing labs |
   |---|---|---|---|
   | Illinois | 638 | 675 | 433 |
   | Champaign County | 7 | 30 | 10 |
   | Chicago metro | 219 | 260 | 268 |

   UIUC's NIH awards were $77.1M in FY2024, $90.1M in FY2025 and $86.0M in FY2026 (A).

### The five numbers that matter most
1. **Average selling price is about $1,100 per tested benchtop unit (D/E).** It sits between untested LabX lots at roughly $1,000+ per unit and Marshall's recertified $2,000–$7,700.
2. **Variable costs are about 56% of revenue (E).** Buying the unit is about 25%, fees about 9%, freight, pickup and parts about 14%, returns about 5%. That leaves roughly $460 contribution per unit.
3. **Each unit takes 7–8 founder hours (E).** At 15 hours a week that caps him at about 4–8 units a month, or roughly $60 an hour in the base case and $25–35 an hour in the pessimistic case.
4. **Supply is about 9 centrifuge lots nationally on Public Surplus (C).** UIUC access is unknown.
5. **Model results (E).**

   | Scenario | Year-3 owner earnings | Year-3 earnings after market wage | Revenue |
   |---|---|---|---|
   | Base | ~$26k | ~$4k | ~$86k |
   | Pessimistic | about −$4k/yr (loses money) | — | — |
   | Optimistic | ~$200k | — | — |

   The optimistic case requires going full-time, a $1,600 average price and hires. The base case needs about $8k of working capital in year 1.

### The $1,000 test
- **Spend plan:**
  - $0 Illinois sales-tax registration (REG-1, gives a resale number)
  - $160 test kit (tachometer, temperature logger, multimeter, check weights)
  - $40 protective gear and disinfectant
  - $60 packaging
  - $560 for 4–6 units, each bought at no more than 30% of its median sold price
  - $90 LabX plan
  - $90 reserve
- **Day 1:** register on MyTax Illinois. Build a sheet of 100+ eBay sold prices across 15 models. Write a do-not-buy list covering radioactive-source devices (from UIUC's Division of Research Safety list), clinical prescription devices, mercury and unlabelled biohazard items. Set saved searches on the auction sites.
- **Week 1:** visit UIUC surplus in person. Ask 5 labs he knows to consign idle equipment on a 70/30 split. Visit Parkland College's science department. Bid only on lots that qualify.
- **Month 1:** test, film and list 2–4 units. Send a stock list to 20 local prospects.
- **Day 90:** at least 6 units sold, $3,000+ revenue, at least 1 signed consignment and at least 1 direct local buyer.
- **Continue if** at least 6 units sold, contribution of 40% or more, $35+ per founder-hour, returns of 10% or less, and at least 8 qualifying buying opportunities a month within 250 miles.
- **Pivot if** contribution is 25–40% or supply is short. Move to consignment-only or lab-cleanout service with no inventory risk, or to biosafety-cabinet certification or calibration service.
- **Kill if** fewer than 3 units sell in 90 days, contribution is under 25%, he earns under $20 per hour, returns exceed 20%, or there is no supply he can reach.

### Regulatory picture
Nothing blocks a 19-year-old.
- **Sales tax:**
  - Register with Illinois (REG-1, free).
  - A resale number lets him buy inventory tax-free.
  - eBay collects Illinois tax on eBay sales as the marketplace facilitator.
- **Decontamination:** OSHA 29 CFR 1910.1030(d)(2)(xiv) requires equipment that may carry blood or infectious material to be examined and decontaminated before shipping, and labelled. He should demand a signed decon statement from every seller.
- **Refrigerant:** under 40 CFR 82.161 he needs no certificate to resell an intact freezer. He needs Type I certification only to repair a refrigerant circuit.
- **Never acquire** radioactive-source devices such as GC electron-capture detectors, liquid scintillation counters or XRF units (10 CFR 31.5; UIUC's list).
- **Avoid** prescription medical devices (21 CFR 801.109) and anything that would need hazmat shipping.
- **Unverified (E):** the hazmat rules (49 CFR), export controls and LLC fees were not fetched.

### Capital ladder
- **$10–50k accelerates**, but only once at least 20 sales show measured margins and supply exceeds his capacity. It would fund inventory float, whole lab-cleanout lots, storage and a van.
- **$100k subsidises.** At a $1,100 average price, a hired sourcer brings in about $3.6k a month of contribution against about $4k of cost.
- **$500k and above is not useful yet.** That would need an analytical-instrument service engineer and evidence that the business works.
- **Smallest credible proof for the uncle:** 12 months of books showing 60+ units sold, 40%+ contribution, inventory turning 4x a year, and a backlog of supply he cannot keep up with.

### Biggest risk
He may not get regular access to low-cost, sellable supply near Champaign. Lab lots on public platforms are scarce and spread across the country, professional bidders already compete for them, and UIUC's own channel is unknown. Behind that sit sold prices that could not be checked and the time squeeze of premed coursework.

### What would make this wrong
- **Better than expected:**
  - UIUC or nearby universities give a reseller cheap, regular access to lab surplus.
  - Local labs sign consignment agreements readily, removing inventory risk.
  - He learns to repair analytical instruments, lifting the average price to $5–15k.
- **Worse than expected:**
  - eBay sold prices show tested units selling for 2x landed cost or less.
  - Professional bidders push auction prices up close to resale value, closing the spread.

### Pathway to something larger
The lab network leads more naturally into lab decommissioning, recurring biosafety-cabinet certification and calibration (UIUC requires annual BSC certification), or multi-vendor instrument service than into scaling resale itself.

### Limits of this research
- **Blocked sites:** eBay sold listings, GovDeals, EquipNet, Federal Equipment, BizBuySell, Trustpilot, `ilga.gov` and the UI Business & Finance policy site.
- **Census:** the API now needs a key, so I used BLS QCEW establishment counts instead.
- **Exit multiples:** no transaction for a lab-equipment reseller was found. The only comparable is Empire Flippers at 2.2–3.2x net profit (D). Exit value in the base case is low because the business depends on the founder.

No one was contacted, no account was created, and nothing was bought, bid on or submitted.

## Verdict vs team view

weakened

## Why

The resale price spread is real. Untested public-surplus lots carry current bids of $1-$150 (C, F06-S036), while Marshall Scientific asks $975-$7,715 for recertified centrifuges (C, F06-S021) and untested used lots on LabX ask ~$1,000-$1,250 per centrifuge (D, F06-S003). Every claim that decides the base case could not be verified, though. SOLD prices are unobservable here (eBay 403, F06-S002). How UIUC disposes of surplus is unverified (F06-S035). Public Surplus had only 9 centrifuge, 5 incubator, 4 microscope and 0 ULT-freezer/BSC/HPLC/balance lots active nationwide (C, F06-S036). Pro buyers already compete at these auctions (F06-S037). With ~15 h/week the business is capped at ~4-6 units/month. Base year-3 owner earnings are ~$26k (E): half the blind $40-50k and well under the teams' $70k. After a market wage, the base case barely breaks even. It is still the cheapest real-demand test available and builds useful skills, but it is a skilled part-time trade, not a scalable business, unless it moves up-market into analytical instruments or recurring service.

## Business model

Register with the Illinois Department of Revenue (REG-1, free, 1-2 days) to get a resale number. Each week, scan public surplus channels within ~250 miles: UW-Madison SWAP, IU Surplus, Ohio State, State of Illinois Surplus and community colleges on Public Surplus/GovDeals, plus Champaign-Urbana lab close-outs. Bid only on benchtop instruments with >=3 eBay SOLD comparables, and cap the bid at <=30% of the median sold price minus freight. Never buy anything with a radioactive source, visible biohazard residue without a decontamination statement, or refrigerant-circuit damage. Pick up yourself. Clean and disinfect, then function-test against a written checklist (speed with a tachometer, temperature with a logger, calibration with check weights, optics) and record a test video. Grade the condition honestly. List on eBay (13.6% fee) and LabX ($30 per 90-day listing) with a 30-day DOA warranty, priced at ~40-65% of the recertified-dealer price for the same model. Email the stock list monthly to local startups, community-college science departments and small labs, and deliver locally for free. In parallel, offer local labs consignment (they keep title; you list, test and ship for 30% of the sale price) so stock costs no capital. Re-invest profits in inventory and move up to higher-value instruments only after 20+ benchtop sales show the realised margin.

## Ideal customer profiles

| name | firmographics | pain | budget_evidence | source_ids |
|---|---|---|---|---|
| Early-stage wet-lab startups (Research Park / EnterpriseWorks, Chicago incubators) | 1-15 employees, seed or grant funded (SBIR/STTR), renting benches at EnterpriseWorks (120+ companies, 'Wet Labs & Offices') or Chicago incubators; ~11 BioTech-tagged and ~26 AgTech-tagged tenants at UIUC Research Park; 7 biotech R&D establishments in Champaign County, 219 in the Chicago MSA (QCEW 2024) | Must equip a bench on runway money; new benchtop centrifuges cost $1,500-$25,000 (LabX editorial) and refrigerated micro-centrifuges ~$7,800 new (Ohaus FC5515R on LabX); need gear fast and close by | Recertified dealers sell the same gear at $2,000-$6,000 (Marshall) and 79% of LabX users claim an approved budget (LabX marketing, D); actual startup equipment budgets U | ["F06-S032", "F06-S029", "F06-S003", "F06-S021", "F06-S027"] |
| Community-college and small-college teaching labs | 48 Illinois community colleges (ICCB); 8 within ~90 miles of Champaign (Parkland, Danville, Heartland, Richland, Lake Land, Kankakee, Lincoln Land, Illinois Central); buy many identical units (balances, microscopes, mini-centrifuges) for teaching | Small capital budgets and multiple identical units needed; OEM pricing is high | U: departmental equipment budgets not found. Public buyers may require quotes and vendor registration | ["F06-S031"] |
| National long-tail buyers via eBay/LabX (academic PIs, contract and testing labs, hobby/education buyers) | US private establishments (QCEW 2024): 22,330 biotech R&D, 27,254 other R&D, 11,529 testing labs, 21,784 medical labs; Illinois has 638 / 675 / 433 / 466 | Want a specific model at below-dealer price, with honest test evidence | LabX claims 240,000+ listings and 1.2M+ visitors/yr (D); eBay sold volumes U (blocked) | ["F06-S029", "F06-S027", "F06-S001"] |

## Initial offer

Tested-and-documented benchtop lab instruments. Each listing includes a test video and test sheet, a decontamination statement, a 30-day dead-on-arrival warranty (60-90 days on units over $1,500) and free delivery within 100 miles of Champaign. Prices run 40-65% of recertified-dealer prices. For labs with surplus, a no-cost consignment or cleanout service: they keep title until sale, we test, list, sell and ship, and they receive 70% of the sale price.

## Pricing

**Our price:** Benchtop units ~$300-$2,500, average ~$1,100 (E). Example targets: Eppendorf 5424 $1,000-$1,250 (Marshall recertified $1,980.99); Nikon TMS inverted microscope $1,000-$1,300 (Marshall $2,325; LabX used ~$1,000/unit); Ohaus Explorer EX124 ~$1,200 (Marshall $2,425); Eppendorf 5804R ~$2,000-$3,000 (Marshall $5,995; LabX untested lot ~$1,250/unit). Consignment: 30% commission with a $75 minimum per unit.

**Rationale:** Sit between 'as-is, unknown condition, pickup only' auctions (F06-S037) and recertified dealers with 6-month warranties and 35% restocking fees (F06-S023). Buyers pay for verified function and convenience, not a full recertification. All prices are asking-price anchors. SOLD comps must be pulled on day 1 because eBay sold data was blocked here.

### Competitor prices

| competitor | price | source_id | grade |
|---|---|---|---|
| Marshall Scientific (recertified, 6-mo warranty) | Eppendorf 5424 $1,980.99; 5415R $3,840; 5804R $5,995; 5810R $7,715; Nikon TMS $2,325; Ohaus EX124 $2,425 | F06-S021 | C |
| Marshall Scientific (microscopes/balances/freezers) | Olympus CK2 $2,220; Nikon TS100 $2,797.75; Ohaus PX224E $1,715; Revco ULT430A (-30C) $1,995 | F06-S022 | C |
| LabX used sellers (asking) | Lot of 2 Eppendorf 5804R $2,500; lot of 3 micro centrifuges $300; NuAire Class II A2 BSC $2,000; Baker SG403TX BSC $700; Nikon TMS x2 $2,000 | F06-S003 | D |
| LabX refurbishers (asking) | Refurb Thermo -86C ULT $6,499; used Stirling SU780UE ULT $2,000; refurb Agilent 1200/1260 HPLC stack $12,999-$19,999 | F06-S005 | D |
| Conquer Scientific | Agilent 6890A GC $3,500 tested/warrantied; Agilent 6410B LC-MS $39,999 | F06-S025 | C |
| Public agency auctions (current bids, not hammer) | Thermo Legend XF centrifuge $20; Beckman GPR $25; incubators $5-$40; microscopes $30-$100 | F06-S036 | C |


## Market evidence

### Counts

| geo | metric | value | source_id | grade |
|---|---|---|---|---|
| US | Private establishments NAICS 541714 biotech R&D (2024 annual avg) | 22330 | F06-S029 | A |
| US | Private establishments NAICS 541715 R&D phys/eng/life sci (excl. biotech) | 27254 | F06-S029 | A |
| US | Private establishments NAICS 541380 testing labs | 11529 | F06-S029 | A |
| Illinois | NAICS 541714 / 541715 / 541380 / 621511 establishments | 638 / 675 / 433 / 466 | F06-S029 | A |
| Champaign County IL | NAICS 541714 / 541715 / 541380 / 621511 establishments | 7 / 30 / 10 / 3 | F06-S029 | A |
| Chicago MSA | NAICS 541714 / 541715 / 541380 / 621511 establishments | 219 / 260 / 268 / 268 | F06-S029 | A |
| UIUC | NIH award dollars FY2024 / FY2025 / FY2026 | $77.1M / $90.1M / $86.0M | F06-S030 | A |
| UIUC Research Park | Companies / startups nurtured / employees | 100+ / 350+ / 2,000+ | F06-S032 | C |
| Illinois | Community colleges | 48 | F06-S031 | A |
| US (Public Surplus, all agencies) | Active lots: centrifuge / incubator / microscope / ULT freezer / BSC / HPLC / balance | 9 / 5 / 4 / 0 / 0 / 0 / 0 | F06-S036 | C |
| Global | Liquidity Services GMV FY2026 (all categories) | $1.6B | F06-S028 | A |
| Global | LabX listings / unique visitors per year | 240,000+ / 1.2M+ | F06-S027 | D |

**Notes:** The total size of the US used-lab-equipment market was not found (U). Demand is national through eBay/LabX, so local counts matter mainly for direct sales and free delivery. SUPPLY, not demand, is the binding constraint: public-agency lab lots are thin and spread across the country, GovDeals volume is unobservable here, and UIUC's own disposal channel is unverified. The Census CBP API needed a key (Missing Key), so BLS QCEW 2024 was used.


## Competitors

| name | pricing | positioning | weakness | source_id |
|---|---|---|---|---|
| Marshall Scientific | Recertified centrifuges $902-$7,715; microscopes $1,095-$2,830; balances $1,069-$29,965 | 'Professionally inspected, tested, and recertified by our in-house engineers'; 6-month parts & labor warranty; 12,100+ labs served; 7x Inc 5000 | Price premium of ~1.5-2.5x over used-tested; 35% restocking fee, buyer pays return freight; thin in some categories (only 7 balances and 3 freezers listed) | F06-S023 |
| BioSurplus | Request-a-quote; auctions at bid.biosurplus.com | Buys, sells and auctions life-science surplus; relaunched Aug 2026 in San Diego | 'Actively rebuilding our inventory'; showroom 'coming soon'; West-coast; brand gap after a pause = opening for small sellers | F06-S024 |
| Copia Scientific | Quote-only | Certified pre-owned lab automation + multi-vendor service, 6-month warranty, financing | Focus on automation/high-end; does not serve the $300-$2,000 benchtop buyer | F06-S010 |
| Conquer Scientific | GC $3,500; LC-MS $39,999-$44,999 | Refurbished analytical instruments since 2003, San Diego, multi-vendor service | Analytical niche, far from Midwest buyers; not a benchtop competitor | F06-S025 |
| EquipNet / Federal Equipment Co. / Agilent Certified Pre-Owned / ALT / Cambridge Scientific (LabX resellers) | Mostly quote-based ('Please Inquire' dominates LabX) | Asset-management contracts with large pharma/biotech (EquipNet 'exclusive contracts'), process equipment (Federal, '60 years'), OEM refurb (Agilent) | Opaque pricing; focus on large clients and big-ticket gear; slow for small one-off buyers | F06-S026 |
| Professional auction buyers / eBay dealers | Bid at public auctions; eBay resale | Experienced repeat bidders (e.g., high bidder with 15-49 paid auctions on a lab lot) | Many sell 'as-is/untested'; little test evidence or support - the founder's differentiator | F06-S037 |

## Customer acquisition

### Channels ranked

| channel | why | cost_per_month | expected_conversion | grade |
|---|---|---|---|---|
| eBay (Business & Industrial > lab equipment), Buy It Now with Best Offer | Largest buyer pool with sold-price transparency; 250 free listings/month; 13.6% fee up to $7,500 (A) | $0 fixed; 13.6% + $0.40 per sale; optional promoted listings 2-5% (E) | U: sell-through per listing not observable here; target >=50% of listings sold within 60 days | E |
| LabX listings | Specialist lab buyers; flat $30 per 90-day listing or $85/mo for 10, no commission (C) | $45-$85 | U; good for $1,000+ items and quote requests | E |
| Direct email/phone to local startups, community-college science chairs and small labs, with a monthly stock list | No fees, free local delivery is a real edge, repeat buyers; also surfaces consignment supply | $0-$20 (email tool) | ~20 touches/week -> 10% reply -> 30% quote request -> 30% close = ~0.2 sales/week (E) | E |
| Facebook Marketplace / local classifieds for heavy items (fume hoods, -80s, incubators) | Avoids LTL freight on heavy units; local pickup | $0 | U | E |
| LabX 'Wanted Ads' leads | Pre-qualified demand for specific models; buy only when a matching unit is in supply | Pay per lead (e.g., $200 for a $10-19k request) | U | C |

### Funnel

**Touches per week:** 20

**Reply or connect rate:** 0.1

**Meeting rate:** 0.3

**Close rate:** 0.3

**Cycle days:** 1-14 days marketplace; 14-45 days for institutional POs (vendor registration)

**Grade:** E

**Notes:** The direct funnel is mostly for consignment supply and repeat buyers. Marketplace listings carry most volume. Measure listing-level sell-through and days-to-sell from week 2.



## Regulatory assessment

| requirement | authority_or_statute | founder_can_do_at_19 | cost_usd | source_id |
|---|---|---|---|---|
| Illinois business registration (Form REG-1) for Retailers' Occupation Tax; file sales tax returns on direct Illinois sales | Illinois Department of Revenue; 35 ILCS 120 (ROT Act) | yes | 0 | F06-S020 |
| Resale certificate (active IL registration/resale number) to buy inventory tax-free; verify buyers' resale/exemption numbers (universities hold exemption numbers) | Illinois Department of Revenue, sale-for-resale rules | yes | 0 | F06-S019 |
| Marketplace facilitator collects/remits IL tax on eBay sales; founder still reports direct sales | Illinois Department of Revenue marketplace facilitator rules | yes | 0 | F06-S019 |
| Decontamination: equipment possibly contaminated with blood/OPIM must be examined and decontaminated before servicing or shipping, with a label stating contaminated portions. Require a signed decon statement from every seller and refuse unlabelled bio equipment | 29 CFR 1910.1030(d)(2)(xiv) (OSHA); UIUC DRS close-out rules | yes | 40 | F06-S015 |
| Refrigerant: no certification to resell an intact sealed freezer; Type I certification required to repair small appliances' refrigerant circuits; Type II for larger systems; scrapping requires refrigerant recovery or a signed statement | 40 CFR 82.161, 82.155 (EPA Section 608) | yes | Type I exam fee U (not verified, E ~$25-$50) | F06-S016 |
| Radioactive-source devices (GC electron-capture detectors, liquid scintillation counters, XRF, static eliminators): transfer is restricted to licensees and must be reported - NEVER acquire | 10 CFR 31.5 (NRC general licence); IEMA (Illinois Agreement State) rules not fetched | no | n/a - avoid | F06-S018 |
| Prescription/clinical medical devices: Rx devices may be sold only to or on the order of practitioners. Restrict to research-use lab instruments | 21 CFR 801.109 (FDA) | needs partner | n/a - avoid | F06-S039 |
| Hazmat shipping: do not ship items containing mercury, residual chemicals, lithium batteries or pressurised gas without DOT hazmat training; drain and clean everything | 49 CFR Parts 171-180 (DOT PHMSA) - not fetched this session (E) - unverified in this session; source_id null | needs partner | avoid; carrier/packer if needed |  |
| Export controls: sell domestic-only at first; some biological-manufacturing equipment (e.g., large fermenters, Class III cabinets) is controlled; all LQDT buyers are screened against restricted-party lists | 15 CFR 730-774 (EAR) - ECCN details not fetched (E); restricted-party screening practice per LQDT 10-K | yes | 0 | F06-S028 |
| Honest condition grading and warranty terms in listings | FTC Act s.5 / Illinois Consumer Fraud Act (815 ILCS 505) - not fetched (E); eBay policies | yes | 0 | F06-S001 |
| General liability + product liability insurance; optional Illinois LLC; county assumed-name filing if trading under a brand | Market practice; IL Secretary of State / county clerk (fees not verified, U) | yes | E $500-$1,500/yr insurance; LLC filing fee U | F06-S020 |
| Biological safety cabinets need field certification at installation and whenever moved (buyer's cost) - disclose this; do not claim 'certified' | UIUC DRS policy (institutional), NSF/ANSI 49 practice | yes | 0 | F06-S033 |

## Operations and fulfilment

### Steps

| step | who | hours_per_unit | tools |
|---|---|---|---|
| Daily/weekly scan of surplus channels (SWAP, IU, OSU, Public Surplus, GovDeals, local close-outs); check SOLD comps; set max bid = 30% of median sold minus freight | Founder | 1.0 | Spreadsheet, eBay sold search (manual), saved searches |
| Inspect (where allowed), bid, pay, schedule pickup | Founder | 0.5 | Card; auction accounts (later) |
| Pickup trip (batch 3-6 units per trip; rent van/trailer when needed) | Founder | 1.5 | Car/rented cargo van, straps, dolly |
| Receive: check decon statement, quarantine, clean and disinfect (70% IPA / 10% bleach as appropriate), photograph as-received | Founder | 0.75 | PPE, disinfectants |
| Function test to checklist: power/electrical safety, rpm (tachometer), temperature hold (logger), balance linearity with check weights, optics; record video | Founder (later technician) | 1.5 | Photo tachometer, thermocouple logger, multimeter, check weights |
| Minor repair/parts (fuses, lids, rotors, seals); scrap units that fail | Founder | 0.5 | Hand tools, OEM manuals |
| List on eBay + LabX with test evidence; send stock list to local buyers | Founder | 0.75 | eBay, LabX, email |
| Buyer questions, quotes, university vendor forms (W-9, supplier registration) | Founder | 0.5 | Email, phone |
| Pack/crate and ship (parcel <70 lb; LTL for heavy) or local delivery | Founder | 1.0 | Boxes, foam, scale, carrier accounts |
| After-sale: warranty claims, returns, bookkeeping, sales-tax filing | Founder | 0.25 | Spreadsheet/accounting app |

### Tools

| tool | price | purpose |
|---|---|---|
| eBay seller account | $0 + 13.6% FVF + $0.40/order | Primary sales channel (F06-S001) |
| LabX single listing / Ad Plan 5 / Ad Plan 10 | $30 per 90 days / $45/mo / $85/mo | Specialist channel (F06-S027) |
| Photo tachometer, thermocouple thermometer/logger, multimeter | ~$80-$120 total (E) | Function testing |
| Check weights set | ~$40-$150 (E, class dependent) | Balance verification |
| Storage (10x10 unit or garage) | ~$100-$200/mo (E) | Inventory space |
| Google Sheets | $0 | Comp database, inventory, P&L |


## Unit economics

**Price per unit:** 1100

**Variable cost per unit:** 616

**Gross margin pct:** 44

**Cac:** 25

**Ltv:** ~$600 contribution per buyer (E: ~1.3 purchases x ~$460); mostly one-off buyers

**Payback months:** ~1-3 (inventory days 50-150)

**Grade:** E

**Notes:** Base per-unit costs (E): acquisition $275 (25% of ASP; hammer prices U), fees $99 (blended eBay 13.6% on ~60% of sales, LabX/direct on the rest), unrecovered outbound freight $66, inbound pickup $44, parts $44, packaging $22, returns/warranty reserve $55, dead stock $11. This gives ~$485 contribution before labour, or ~$460 after CAC. At ~7-8 founder-hours per unit that is ~$60-$65/hour in the base case, ~$25-$35/hour in the pessimistic case (ASP $700, acquisition 35%, 8% returns) and ~$100+/hour in the optimistic case. Volume needed for monthly owner profit (fixed ~$400-$1,000/mo): $5k = ~13 units; $10k = ~26 units or a higher-ASP mix; $25k = ~$100k/mo revenue (analytical gear plus staff); $50k = ~$200k+/mo revenue. Every number depends on SOLD prices, which were not observable here.


## Decision-critical numbers re-verified

| claim | team_value | verified_value | changed | source_id | grade |
|---|---|---|---|---|---|
| eBay final value fee for lab equipment | 13.6% up to $7,500 + 2.35% above + $0.40/order (T11-S010) | Same: 13.6% / 2.35% / $0.40; first 250 listings free then $0.35 | False | F06-S001 | A |
| Marketplace fees ~10% (T05 estimate) | ~10% (E) | eBay 13.6%; LabX is NOT a commission - $30 per 90-day listing or $45-$150/month plans. Blended ~9% if 40% of sales move off eBay | True | F06-S027 | C |
| Used centrifuge resale prices (T11 worked example: $1,300 sale) | LabX asking $975-$4,125 (D) | LabX used asking now ~$1,000-$1,250/unit (lots); Marshall recertified $902-$7,715. A tested, non-recertified 5415R/5424-class unit ~$1,000-$1,500 is plausible; SOLD prices unobservable | True | F06-S021 | C |
| Acquisition cost at surplus = 10-30% of resale (T11 E) / sourcing below 40% (T05) | E, unverified | Current bids on public lots $1-$150 vs $1,000+ resale support a wide spread, but hammer prices, competition (repeat pro bidders) and the share of dead units are U | False | F06-S036 | C |
| Supply availability (team assumed steady university/biotech surplus) | 'UIUC Research Park generates surplus locally' (E) | Public Surplus: only 9 centrifuge, 5 incubator, 4 microscope and 0 ULT/BSC/HPLC/balance lots nationally; UIUC disposal channel unverified (not on Public Surplus; policy site blocked) | True | F06-S036 | C |
| Competitor warranty standard | 6-month at one seller (T05-S025, D) | Marshall 6-month parts & labor + 35% restocking fee; Copia 6-month; one LabX refurbisher 60-day parts | False | F06-S023 | C |
| Liquidity Services GMV/revenue FY2026 | GMV $1.6B, revenue $477.9M (T11-S022) | Same; consignment 82.8% of GMV; 6.5M registered buyers | False | F06-S028 | A |
| UIUC Research Park scale | 100+ companies, 2,000+ employees, 350+ startups (T27-S021) | Same; ~11 BioTech- and ~26 AgTech-tagged tenants across the 10-page directory (E tally) | False | F06-S032 | C |
| BioSurplus as an established competitor | Active marketplace + auctions (T27-S015) | Relaunched 2026-08-03 ('BioSurplus Returns!'); 'actively rebuilding our inventory' | True | F06-S024 | C |
| Year-3 owner income | T11/T05/T27 base $70k; blind combined $40-50k | ~$26k SDE base (model), ~$4k after a market wage for the founder's 0.5 FTE; optimistic ~$200k only if full-time with higher-ASP mix and hires | True | F06-S038 | E |

## The 28 research questions

**1. What is sold.** What is sold: tested, cleaned, documented used benchtop lab instruments (centrifuges, microscopes, balances, incubators, shakers, small freezers, hotplates/stirrers, pipettes), each with a 30-90 day DOA warranty. Also consignment/cleanout services for labs with surplus.

**2. Who pays.** Who pays: small wet-lab startups, academic PIs buying outside contract catalogs, community-college teaching labs, testing/QC labs, and long-tail national buyers on eBay/LabX. Consignors pay a 30% commission out of proceeds.

**3. Why they pay.** Why: new benchtop gear is expensive (LabX: new centrifuges $1,500-$25,000; Ohaus FC5515R refrigerated micro $7,812 new). Recertified dealers charge ~$2k-$7.7k for common centrifuges (Marshall), while as-is auctions are pickup-only, untested and no-warranty (F06-S037). A tested unit at ~40-65% of the dealer price fills the gap.

**4. Problem solved.** Problem solved: equipping a lab cheaply and fast with low risk. For sellers, it recovers value from surplus and handles removal.

**5. Purchase frequency.** Frequency: per transaction. Labs re-equip a few times a year (E). Consignors are episodic (lab moves/closures).

**6. Competitors.** Competitors: Marshall Scientific, BioSurplus (relaunched 2026-08), Copia Scientific, Conquer Scientific, EquipNet, Federal Equipment, Agilent Certified Pre-Owned, ALT, Cambridge Scientific, GMI, many eBay dealers and professional auction buyers (F06-S021-S026, S037).

**7. How successful companies acquire customers.** How incumbents acquire customers: marketplace listings (LabX, eBay, Machinio), SEO-driven own sites with large catalogs (Marshall: 96 centrifuges listed), financing offers, email lists, and asset-management contracts with large biotechs on the supply side (EquipNet 'exclusive contracts').

**8. Actual market prices.** Market prices: recertified Eppendorf 5424 $1,980.99, 5415R $3,840, 5804R $5,995, Nikon TMS $2,325, Ohaus EX124 $2,425 (C). LabX used asking: 5804R ~$1,250/unit in a lot, Nikon TMS ~$1,000/unit, BSCs $700-$3,500, -80 freezers $2,000-$6,499, HPLC stacks $12,999-$19,999 (D). Auction current bids $1-$150 (C). SOLD prices U.

**9. Gross and net margins.** Margins (E): base gross ~44% after acquisition, fees, freight, parts, returns; ~$460 contribution per $1,100 unit after CAC. Net after the founder's labour at a $45k market wage is ~breakeven to slightly positive at 6 units/month. Pessimistic loses money.

**10. Sales cycle.** Sales cycle: days on eBay Buy It Now; 2-6 weeks for quote/PO buyers. First-time university buyers need supplier registration (T05-S019/S020).

**11. Licences/insurance.** Licences/insurance: IL REG-1 and resale number (free). No licence to resell general lab equipment. EPA Type I only if repairing refrigeration circuits. NRC/IEMA licence needed for radioactive-source devices (avoid). GL/product insurance ~$500-$1,500/yr (E). All doable at 19 except radioactive/clinical/hazmat categories, which are avoided.

**12. Difficulty of establishing credibility.** Credibility difficulty: moderate. Marketplace buyers judge listings, not age, but feedback starts at zero, so the first 10 sales should be low-ticket. Universities may need a W-9 and vendor setup. Consignors need trust: start with professors/labs he knows through coursework and research.

**13. Initial capital.** Initial capital: $1,000 validates. Base model shows cumulative cash dipping ~-$8k in year 1 as inventory builds (E), so either grow slower or reinvest every dollar.

**14. Capital to scale.** Capital to scale: ~$10-50k for inventory float, storage and a van to reach ~15-25 units/month. Beyond that, $100k+ only makes sense with an analytical-instrument or service line and a qualified engineer.

**15. What $1,000 validates.** What $1,000 validates: (a) whether he can source units at <=30% of sold comps within ~250 miles; (b) realised sell-through, days-to-sell and margin on 4-8 units; (c) whether local labs sign consignment agreements; (d) whether any local buyer pays directly. It cannot validate scale economics or analytical-instrument repair.

**16. What invalidates.** What invalidates it: <3 units sold in 90 days; realised contribution <25% of revenue or <$20/founder-hour; >20% DOA/returns; <8 qualified buy opportunities per month within 250 miles; or UIUC/local sources closed to resellers with nothing else nearby.

**17. Founder hours.** Founder hours: ~7-8 h per unit all-in, so 15 h/week supports ~4-8 units/month. Pickup trips are the lumpy part.

**18. Can employees do it.** Can employees do it: testing/packing yes (technician at ~$20-24/h, E); sourcing judgement and valuation are hard to delegate early. At ~$1,100 ASP a hired associate barely covers their cost (model base keeps reps at 0).

**19. Recurring?.** Recurring: no (partial at best via repeat buyers). A recurring add-on would be BSC certification (annually required by UIUC policy, F06-S033) or calibration/service, which needs accreditation/skills (U).

**20. What stops replication.** What stops replication: little. Barriers are know-how (testing, valuation), comps data, local relationships with labs/surplus offices and seller feedback history. Defensibility is low.

**21. Operational risks.** Operational risks: buying dead units; shipping damage on heavy items; contamination exposure; injury moving heavy equipment; storage space; account suspension on eBay.

**22. Likely bottleneck.** Bottleneck: SUPPLY of good units at low cost within driving range (Public Surplus thin; GovDeals/UIUC U), then founder hours.

**23. What extra capital unlocks.** Extra capital unlocks: inventory float and whole lab-cleanout lots ($10k-$50k) - predictable only after measured turns. More capital beyond that mostly subsidises labour unless ASP rises.

**24. Recession performance.** Recession: supply rises (closures; BioSurplus relaunch cites 'surplus'); buyers trade down to used; but grant/VC cuts shrink budgets. UIUC NIH awards were roughly flat at $77-90M across FY2024-26 (A). Net effect is mixed to mildly positive (E).

**25. Failure modes.** Failure modes: dead inventory of niche gear; underpriced freight; returns/warranty costs; buying contaminated or radioactive items; time crunch with premed coursework/MCAT; supply dries up after a few lucky lots.

**26. Exit.** Exit: sale of inventory plus customer list/eBay store to a dealer, or small-business sale at ~1.5-3x SDE (E; no lab-reseller transaction found). Founder-dependent, so realistic exit value is low (<$100k in base).

**27. Skills built even if it fails.** Skills built even if it fails: instrument function knowledge, valuation, negotiation, logistics, marketplace operations, B2B selling to labs, contacts with lab managers. Useful for med-tech/life-science ventures.

**28. Can it generate capital for a larger venture.** Capital for a larger venture: modest, ~$15-30k/yr in base case. Its larger value is network and market knowledge for a services business (lab decommissioning, BSC certification, multi-vendor service) or a lab-tools venture.

## The $1,000 validation challenge

### Spend items

| item | usd | why |
|---|---|---|
| IL REG-1 registration / resale number | 0 | Buy tax-free for resale; legal direct sales |
| Test kit: photo tachometer, K-type thermocouple logger, multimeter | 100 | Objective function tests and test videos = the product differentiator |
| Check weights (100 g/200 g, F-class or similar) | 60 | Verify balances |
| PPE and disinfectants (nitrile gloves, 70% IPA, bleach, wipes) | 40 | Safe decontamination |
| Packaging (double-wall boxes, foam) | 60 | Parcel shipping without damage claims |
| Inventory: 4-6 benchtop units bought at <=30% of median sold comp | 560 | Real buy-test-sell cycle; spend only when a qualifying lot appears |
| LabX Ad Plan 5 x 2 months | 90 | Specialist channel test vs eBay |
| Reserve for one return/warranty or van rental | 90 | Do not spend unless needed |

### Day1

- Register on MyTax Illinois (REG-1)
- Build a sold-comps sheet: 100+ eBay SOLD results across 15 models (Eppendorf 5415/5424/5804, Sorvall Legend, Nikon TMS, Olympus CK2, Ohaus Explorer/Pioneer, VWR incubators, shakers, stir plates)
- Write the do-not-buy list (radioactive sources per DRS PDF, clinical Rx devices, mercury, unlabelled bio equipment, damaged refrigerant lines)
- Set saved searches on Public Surplus, GovDeals, UW SWAP, IU/OSU

### Week1

- Visit UIUC surplus/F&S in person to learn whether and how the public/resellers can buy lab surplus (biggest open question)
- Ask 5 professors/lab managers he knows whether they have idle equipment to consign (70/30 split) - a written agreement is the evidence
- Visit Parkland College science department to learn what they buy and how
- Bid only on qualifying lots; cap = 30% of median sold minus freight

### Month1

- Acquire 2-4 units, test, video, list on eBay + LabX
- Send a stock list to 20 local prospects (Research Park startups, CC chairs)
- Track hours per unit, landed cost, listing views/watchers

### Day90

- Target >=6 units sold, >=$3,000 revenue, >=1 signed consignment, >=1 direct (non-marketplace) local buyer
- Compute realised contribution % and $/hour; median days-to-sell; return rate; qualified buy opportunities per month

**Continue if:** >=6 units sold in 90 days AND realised contribution >=40% of revenue AND >=$35 per founder-hour AND returns <=10% AND >=8 qualified buy opportunities/month within 250 miles at <=30% of sold comp

**Pivot if:** Contribution 25-40% OR supply <8 qualified opportunities/month -> pivot to consignment-only/lab-cleanout service (no inventory risk) or to the highest-margin single category found; if labs ask for service rather than gear, test BSC/calibration service partnering

**Kill if:** <3 units sold in 90 days OR contribution <25% OR <$20 per founder-hour OR >20% DOA/returns OR no accessible supply within 250 miles

**Why this tests real demand:** Arms-length buyers paying full price for a specific tested unit, plus signed consignment agreements and repeat/direct local purchases, are revealed demand. No website, logo or LLC is needed. The test also measures the real constraint (supply at a discount) with actual bids.


## Proving backing-worthiness

**Smallest credible demonstration:** 12 months of books showing >=60 units sold, realised contribution >=40% after all costs, inventory turns >=4x/yr, return rate <=10%, and a backlog of qualified supply (consignment agreements or lab cleanouts) that exceeds his capacity. That proves $10-50k of inventory/warehouse capital would turn predictably.

**Accelerate vs subsidise:** $10k-$50k for inventory float, storage and a van ACCELERATES once supply exceeds capacity and margins are measured. Hiring sourcers/technicians at ~$1,100 ASP SUBSIDISES labour (marginal contribution of ~$3.6k/month vs ~$4k cost). Capital becomes accelerative again only with higher-ASP instruments or recurring service revenue, which require skills not yet shown. $500k+ is not useful yet.


## Recession behaviour

Counter-cyclical supply (lab closures, biotech downsizing; BioSurplus relaunched citing surplus) and some trade-down demand, offset by grant/VC budget cuts. UIUC NIH funding was roughly flat FY2024-26 ($77M/$90M/$86M, A). Expect lower prices but cheaper inventory; mixed overall (E).

## Failure modes

- Supply too thin or captured by professional bidders and asset-management contracts
- Dead/unsellable inventory and freight losses on heavy units
- Warranty returns and damage claims eroding the thin per-unit margin
- Contamination or radioactive-source incident (legal and safety)
- Founder time collapse during premed coursework/MCAT, leaving inventory unsold
- eBay account limits or feedback problems early on

## Exit path

**Path:** Sell the inventory, eBay/LabX store and buyer list to a regional dealer, or fold into a service business. A standalone exit at 1.5-3x SDE is plausible only with a non-founder-dependent team (E).

### Comps

| deal_or_benchmark | multiple | source_id | grade |
|---|---|---|---|
| Empire Flippers marketplace stated averages (online businesses) | 2.2x typical, 2.4x premium, 3.2x >$1M profit (net profit) | T11-S021 | D |
| Liquidity Services acquisition of Auction Software (Jan 2025) | U (price disclosed but profit not found) | F06-S028 | U |
| BizBuySell Insight Report | U (403 - not accessible) |  | U |


## Realistic ceiling

Part-time student: ~$15-35k/yr SDE. Full-time owner-operator with a technician and an up-market mix: ~$150-400k SDE (optimistic model $200k by year 3). Beyond ~$0.5-1M EBITDA requires asset-recovery contracts, an analytical service team or acquisitions (Marshall/EquipNet scale). No evidence supports that path for this founder within 5-10 years.

## Pathway C (capital engine -> larger enterprise)

The lab-market network (lab managers, surplus offices, startups) and instrument knowledge feed: (1) lab decommissioning/cleanout services for closures and moves; (2) recurring BSC certification and calibration services (UIUC requires annual BSC certification, F06-S033; accreditation U); (3) multi-vendor instrument service like Copia/Conquer; (4) a distribution/rep business for new lab consumables. Each has more recurring revenue and defensibility than pure resale.

## What would make this recommendation wrong

- eBay SOLD comps show tested benchtop units actually sell at <=2x landed cost, or sell-through <30% in 60 days
- UIUC and nearby universities give a reseller regular, cheap access to lab surplus (would raise volume and margin above base)
- Local labs sign consignment readily, removing inventory risk (would strengthen it)
- Founder can learn analytical-instrument repair quickly, lifting ASP to $5-15k
- Professional auction buyers bid lab lots up close to resale value, collapsing the spread

## Launch kit

**Cold call script:** Hi, this is [Name]. I'm a UIUC chemistry student and I run a small business that tests and resells used lab equipment locally. I'm not selling anything today. I'm calling to ask two quick things: does your lab ever have idle equipment you'd like gone, like centrifuges, incubators or balances? And when you buy benchtop gear, do you ever consider tested used units? If it's useful I can send a one-page stock list and our consignment terms. You keep ownership until it sells, and I handle the testing, listing and shipping for 30% of the sale price.

### Cold emails

- Subject: Tested used lab equipment, delivered free around Champaign

Hi [Name], I'm a UIUC chemistry student. I test, decontaminate and resell used benchtop lab instruments, with a test video and a 30-day warranty on every unit, at roughly half of recertified-dealer prices. Attached is this month's stock list (e.g., [model] tested at [rpm/temp] - $[price]). Delivery is free within 100 miles. If you have idle equipment, I also take items on consignment and you keep 70% of the sale. Would either be useful? [Name, phone]. Reply 'no thanks' and I won't email again.
- Subject: Re: tested lab equipment

Hi [Name], just following up once. We just tested a [model] that may suit [their work]. Video: [link]. Happy to hold it for 48 hours if useful. [Name]
- Subject: Last note - surplus equipment

Hi [Name], last note from me. If your lab is moving or clearing out equipment this year, I can remove, test and sell it on consignment so it doesn't go to scrap. A decontamination statement is required. Thanks, [Name]. (Reply 'stop' to opt out.)

**Linkedin message:** Hi [Name], I'm a UIUC chem student running a small used-lab-equipment business (tested units with a video and warranty, free local delivery, and consignment for idle gear). Could I send you our monthly stock list?

**Voicemail:** Hi [Name], this is [Name], a UIUC student who tests and resells used lab equipment locally. I take idle equipment on consignment and sell tested units at about half dealer prices. My number is [phone]. Again, [phone]. Thanks.

### Discovery questions

- What equipment do you expect to buy in the next 6 months, and what is your budget per item?
- Do you have to buy through iBuy/contract vendors, or can you buy from a small vendor with a W-9?
- What would make you trust a used unit: test video, warranty length, an on-site demo?
- Do you have idle or retired equipment? Who approves its disposal?
- How do you handle decontamination when equipment leaves your lab?
- Who else in your building buys equipment?

### Objections

| objection | response |
|---|---|
| We have to buy from contracted vendors | Understood. Many labs can buy small items with a P-card or a one-time vendor setup. I can provide a W-9 and a written quote, and for consignment there's nothing to buy. |
| Used equipment is risky | Every unit comes with a test video and data, plus a 30-day warranty (longer on larger items). If it fails, I replace or refund. |
| You're a student | Yes, which is why I'm cheaper and local. You can see and test the unit before paying. |
| We just throw old stuff in surplus | Surplus typically sells as-is for very little. Consignment usually returns more, with no work for you. |

**Proposal outline:** 1) Items and model numbers; 2) test results and video links; 3) price, warranty, delivery date; 4) decontamination statement; 5) payment terms (card, PO net 30); 6) consignment terms if relevant (70/30, 90-day listing, return or donate if unsold).

### Suppliers or partners

| name | role | source_id |
|---|---|---|
| UW-Madison SWAP | Public surplus auctions incl. Lab/Medical | F06-S013 |
| IU Surplus | Public surplus store + GovDeals | F06-S011 |
| Ohio State Surplus | Public sale/auction + GovDeals | F06-S012 |
| Public Surplus (State of Illinois Surplus, community colleges) | Agency auctions | F06-S014 |
| BioSurplus logistics vendor directory (Pak Mail/Navis crating) | Crating/LTL partners for heavy items | F06-S024 |
| LabX | Sales channel + wanted ads | F06-S027 |

### Software stack

| tool | price | purpose |
|---|---|---|
| eBay | 13.6% FVF + $0.40/order | Sales |
| LabX | $30/listing or $45-$85/mo | Specialist sales |
| Google Sheets | $0 | Comps, inventory, P&L |
| Free email (opt-out compliant) | $0 | Stock-list outreach (CAN-SPAM opt-out) |

**Student weekly schedule:** ~15 h/week: Mon 1 h scan auctions/comps; Tue 2 h outreach + quotes; Wed 3 h test/clean bench session; Thu 2 h listings/photos; Fri 1 h ship/pack; Saturday 5 h pickup trip (every 2-3 weeks) or extra bench time; Sun 1 h bookkeeping/metrics. Pause buying during exam weeks; sell from stock only.

### Weekly metrics

| metric | target |
|---|---|
| Qualified buy opportunities found (<=30% of sold comp) | >=2/week |
| Units acquired | 1-2/week |
| Units listed | 1-2/week |
| Units sold | >=1/week by month 2 |
| Realised contribution per unit | >=$400 or >=40% |
| Founder hours per unit | <=8 |
| Outreach touches | 20/week |
| Consignment agreements | >=1 by day 60 |

### First 10 actions

- Register REG-1 on MyTax Illinois
- Build the 100-comp SOLD price sheet
- Write the testing checklist and do-not-buy list
- Buy test tools (~$160)
- Walk into UIUC surplus/F&S and ask how public/reseller sales work
- Ask 5 known labs about consignment
- Set saved searches on SWAP, Public Surplus, GovDeals, IU, OSU
- Buy first 2 qualifying units (<=$300 total)
- Test, video, list on eBay + LabX
- Send the stock list to 20 local prospects from prospects.csv

