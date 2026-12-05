# F06 deep-dive analyst summary

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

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
