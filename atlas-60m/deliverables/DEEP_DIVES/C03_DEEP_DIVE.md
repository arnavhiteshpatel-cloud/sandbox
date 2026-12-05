# C03: Benchmark C03 - 'Real e-commerce': pH/EC calibration brand (T12-001) vs mini-Pattern reseller (T11-002) vs recurring HVAC-filter + turn-consumables delivery for property managers (T11-003, selected and modelled)

_Compiled by the coordinator from the deep-dive analyst's structured output (deep_dive.json) because analysts could not write prose files in this environment. Grades: A primary, B association/research, C press/company, D forum/listing, E estimate, U unknown. Source ids refer to research/deep_dives/C03/sources.jsonl and deliverable 14._

## Analyst's summary (verbatim hand-back)

## C03 benchmark: "real e-commerce". Verdict: weakened compared with the team's view

I picked the HVAC-filter and turn-consumables delivery programme for property managers (T11-003) as the best of the three for this founder and modelled it. On one driver model with checked inputs, base year-3 owner earnings (SDE, profit before paying the founder) are:

| Model | Team's year-3 base | My year-3 base | Notes |
|---|---|---|---|
| T11-003 filter delivery | $55k | ~$21k | Peaks ~$37k in year 5 |
| T12-001 pH/EC calibration solutions | $45k | ~$14k | |
| T11-002 mini-Pattern reseller | $60k | ~$9k | Needs about $40k of cash he cannot finance |

All files are in /home/user/sandbox/atlas-60m/research/deep_dives/C03/:
- **deep_dive.json**: all schema keys, plus the extra `head_to_head` key.
- **model_spec.json**: every required parameter with pessimistic/base/optimistic values; it builds a workbook with tools/build_model.py without errors.
- **sources.jsonl**: 39 sources.
- **prospects.csv**: 15 rows (11 Champaign-Urbana property managers or housing bodies, plus 4 suppliers).

**Were the blind scorers fair?** Mostly yes.
- **T11-003 at rank 32:** fair. $20–30k is about right, and about $15–18k of my $21k is effectively the founder's own wage.
- **T12-001 at rank 34:** fair to slightly generous on income. The chemistry fit is real, but the market is tiny and the hydroponics retail channel is shrinking.
- **T11-002 at rank 60:** fair, arguably generous. It is the worst fit: no capital, no network, thin margins, and brands can walk away.

## Why the filter programme wins, and why it is still modest
- **How it sells:**
  - Local cold calls and office visits; the buyer is the maintenance supervisor.
  - A standing order invoiced net-30.
  - About $250 a month per account, about $105 a month contribution, about 2% monthly churn (E).
- **It needs no marketplace fees, no ad spend and no inventory financing.**
- **The ceiling is set by local demand.**
  - Champaign County has only 37 residential and 9 non-residential property-manager businesses (Census County Business Patterns 2023, A).
  - At about 1 new account a month while he is a student, the base case levels off around 45–50 accounts.
- **Delivery-only pricing has to be lower than the team assumed.**
  - Filterbuy sells MERV 8 filters at $5.09 each in a 12-pack with free shipping (C).
  - Its business arm claims prices "up to 40%" below distributors (C).
  - So the team's $7.50 per filter is not credible; I used $6.00–6.50 (E).
  - Our wholesale filter cost is unknown publicly; I assumed $2.80–3.50 (E/U).
- **Model results (base):** year 1 SDE about −$0.4k, year 3 $21k on $66k revenue, year 5 $37k.
  - Pessimistic loses money; the 90-day kill rule is designed to stop it.
  - Optimistic reaches $103k in year 3 and $219k in year 5, but only with a full-time founder, one sales rep and several cities.

## The 5–10 numbers that matter, re-checked
1. **Amazon referral fee:**
   - Business, Industrial & Scientific is 12%; Lawn & Garden, Pet, Home & Kitchen and Everything Else are 15%; Professional plan $39.99 a month (A, sell.amazon.com).
   - The T12 team had quoted the Beauty/Health rate (8%/15%). **Changed.**
2. **FBA fees, 2026 (C, AMZ Prep transcription of the rate card; Amazon's own page needs a login):**
   - A pack of three 4 oz bottles is "large standard": $4.60 (12–16 oz) or $5.04 (1–1.25 lb), plus the 3.5% surcharge since 2026-04-17.
   - Storage is $0.78 per cubic foot (Jan–Sep) and $2.40 (Oct–Dec).
   - The low-inventory fee is $0.32–2.09 per unit; the team had $0.32–1.11. **Changed.**
   - Returns processing is $3.39–4.66.
   - Amazon's own page confirms fees rose about $0.08 per unit from 2026-01-15 (A).
3. **Walmart (A):** referral 12% for Industrial & Scientific, 15% for home/garden and pet. Fulfilment $3.45 (up to 1 lb), +$1 if the price is under $10; storage $0.75, $2.25 at peak. **Confirmed.**
4. **Ad costs:**
   - Fees plus ads equal 96.6% of Amazon's own retail sales in Q3 2026 (B, Marketplace Pulse).
   - 49% of sellers name fees and 46% name ads as their main margin worry (B).
   - No measured 2026 ad-cost benchmark (ACoS) could be fetched; several pages returned 404. Jungle Scout plans on a 25% ACoS target and 10% conversion (D). I used 15% of sales (E).
5. **Competing calibration-solution prices (C):**

   | Brand | Product | Price |
   |---|---|---|
   | Atlas Scientific | pH 4/7/10 bottle | $12.99 each |
   | Atlas Scientific | 4/7/10 set | $23.99 |
   | Atlas Scientific | 3 pouches | $9.99 |
   | Bluelab | pH 4/7 or 2.77 EC, 250 mL | $14 |
   | Bluelab | same, 500 mL | $23 |
   | Hanna | pH 4 buffer | $18.99–124.99 across sizes |
   | Hanna | GroLine pH 7.01, 25 sachets | $49.99 |
   | Hanna | EC 12880, 500 mL | $21.99 |

   Apera, General Hydroponics and Amazon/Walmart listings could not be fetched (U).
6. **Calibration-solution costs (C/E):**
   - A 4 oz bottle with cap costs $0.58, falling to $0.38 at volume.
   - Lab-grade potassium chloride works out to about $0.30 per litre of EC standard.
   - A 3-pack costs about $3.69 before labour and leaves about $5.45 (27%) on Amazon at $19.99.
   - A wholesale case to shops makes about 53%, but only about $40 a month per shop.
7. **Hydroponics channel (A):** GrowGeneration's 2025 sales fell 14.4% to $161.7M with a $24.0M loss, and it closed 27 stores in 2024–25. This is new evidence against T12-001's wholesale channel.
8. **Pattern 10-K (A):** 93% of revenue comes from Amazon and inventory turns 5.0x. New point: "a substantial portion" of its brand agreements can be terminated "for convenience upon 60 days' notice". That is a structural risk for T11-002.
9. **Inventory financing (C):**
   - 8fig needs more than $100k in trailing-12-month sales, at least $8k in each of 6 months, and more than $12k average over the last 3 months.
   - Kickfurther needs $400k a year (or $200–400k with major-retailer orders).
   - Neither is available to this founder.
10. **Thrasio (C):**
    - Raised a $1B Series D in October 2021.
    - Went through Chapter 11 and emerged in June 2024 with "$90 million in fresh capital".
    - Its site now says it "is no longer operating".
    - The court site returned 403, so docket figures are unverified.

## Regulation
- **Filter programme:**
  - Illinois business registration (REG-1) and sales-tax collection, since property managers are end users (A).
  - Marketplaces collect Illinois tax on marketplace sales (A).
  - General liability insurance with a certificate for vendor onboarding (E: about $500–1,200 a year).
  - Business auto cover; insurance for an under-25 driver is unknown and costly.
  - Entering occupied units for filter swaps is only possible through the property manager's notice to tenants.
- **T12-001 only:**
  - OSHA hazard labels and safety data sheets are required only for formulations classed as hazardous (A). Avoid borate for pH 10.
  - Dilute buffers are generally not DOT hazardous materials (E).
  - California Prop 65: the warning duty is split between maker and retailer (A). The exemption for businesses under 10 employees could not be fetched (E, verify).
  - Amazon's dangerous-goods paperwork rules sit behind a login (U).
- **FDA:** not applicable to any of the three.

## head_to_head: filter programme vs a generic recurring B2B service
I ran both through the same model with the same founder time. The service assumes $2k a month retainers, 90% annual retention, 25% variable cost, and one $5k-a-month staff hire per 8 clients.

| | Filter programme (base) | B2B service (base) |
|---|---|---|
| **Year-3 SDE** | $21k | $119k |
| **Year-5 SDE** | $37k | $232k |
| **Contribution per closed sale** | ~$105/month | ~$1,500/month (~14x) |
| **Annual retention** | ~78%, commodity | 85–95% (premise) |
| **Does extra capital help?** | Little: demand-capped, a rep doesn't pay back in 24 months | Yes once retention is proven: each hire supports ~$12k/month contribution |
| **Year-5 exit value** | ~$58k (EBITDA after a $45k wage × 3); $75–150k on an SDE basis | ~$0.86M (EBITDA after wage × 4, E) |

- **Caveat:** the service's pessimistic case loses money (year-3 SDE −$32k). Whether a 19-year-old with no network can close $1–3k monthly retainers is unproven.
- **Conclusion:** the service wins on income, durability, use of capital and exit value. The filter programme wins only on how easy the first sale is and on recession volume.

## $1,000 validation (filter programme)
- **Planned spend: about $610, with $390 held back unspent.**
  - $160 liability insurance, bought only when a property manager asks for a certificate.
  - $250 of filters, bought only against signed pilot orders.
  - $40 printing, $100 mileage, $60 hand truck and labels.
- **Day 1:** build a 60-target list and make 10 calls.
- **Week 1:** 40 calls or office visits and 6–8 free filter audits.
- **Month 1:** 3 signed pilot orders with price and quantity, one delivery timed, one invoice paid.
- **Continue (day 90):** 6 or more paying accounts, at least $1,500 a quarter of standing orders, at least 80% of pilots reordering, at least $2.50 contribution per filter.
- **Pivot:** 3–5 accounts, or price forced below $5.50 a filter. Move to change-out labour or turn kits and retest for 60 days.
- **Kill:** fewer than 3 paying accounts after 80+ decision-maker contacts, under 50% reordering, delivered cost above $5 a filter, or losses above $700.

**Capital ladder:**
- $10k of pallet inventory accelerates profit, adding about $4k a year, but only once there are about 15 accounts.
- $50k for a van and driver subsidises until Champaign is saturated.
- $100k for a sales rep subsidises.
- $500k and up only makes sense as an acquisition of a facility-supply distributor, which is not useful yet.

## Biggest risks and what could make this wrong
- **Main risk:** property managers treat filters as a commodity and leave over about $0.50 a filter, with Filterbuy, Second Nature (2,500+ property-management clients) and Amazon Business one click away. The founder also caps out at about 40 accounts during term.
- **This would be wrong if:**
  - Property managers pay $7 or more per filter, or $5 or more for change-out labour (an account worth more than $400 a month makes reps pay back).
  - Pallet filter cost turns out below $2.50.
  - Churn is under 10% a year.
  - For T12-001: a new listing sells 500+ units a month at under 15% ad cost (Amazon data unknown).
  - For T11-002: a brand gives 55–60% off retail with consignment terms.

## Could not verify
- Amazon's own rate card, dangerous-goods page and search listings (login or 503).
- Hanna's per-size prices; Apera and General Hydroponics pages.
- The Census API (it now needs a key), so I used the County Business Patterns 2023 download files instead.
- BizBuySell exit multiples (403).
- Thrasio court filings (403).
- Prop 65 statute text (403).
- City of Champaign rental-registration counts (403).
- Distributor filter prices (quote-only).
- Some Champaign websites would not resolve (unit4schools.org, campuspm.com, hunsingerapartments.com) and were skipped.

I used only public pages. I contacted no one and did not sign up, buy or submit any form.

## Verdict vs team view

weakened

## Why

All three team owner-income estimates were too high. On one driver model with checked fee, price and cost inputs, base year-3 owner earnings (SDE) come out at: filter programme ~$21k (team $55k), pH/EC brand ~$14k (team $45k), mini-Pattern ~$9k (team $60k) - and mini-Pattern also needs a ~$40k cash trough he cannot finance. The blind scorers' $20-30k credible year-3 income is fair for the filter programme (our pick), slightly generous for the pH/EC brand, and generous for mini-Pattern. Their ranks (32, 34, 60 of 76) are fair in order and placement. None of the three beats a recurring B2B retainer service on income, durability, use of capital or exit value (see head_to_head).

## Business model

Run a standing-order HVAC-filter and 'unit-turn consumables' programme for property managers (PMs), HOAs and small commercial facilities in Champaign-Urbana. (1) Visit or call the maintenance supervisor and record every unit's filter size and change interval in a shared sheet: the free 'filter audit'. (2) Quote a fixed delivered price per filter. MERV 8 1-inch is $6.00-6.50, MERV 11/13 and 2-inch are $9-12. Offer an optional change-out add-on of $4-6 per filter and a turn kit (bulbs, smoke-alarm and 9V batteries, outlet covers) at list prices. (3) Buy filters by the case or pallet from a factory-direct supplier or distributor (Filterbuy Business, Glasfloss via a distributor). Store them in a rented 10x10 unit. (4) Each quarter (or in the August turnover), kit the filters by building and unit, deliver them to the maintenance shop or door, and email a delivery log. If change-out was bought, swap the filters with PM-provided access and photograph each one. (5) Invoice net-30 by ACH or card, and collect Illinois sales tax: PMs are end users. (6) Reorder automatically next cycle. The sale is a standing order with a price that is fixed for 12 months; nothing is sold through a marketplace.

## Ideal customer profiles

| name | firmographics | pain | budget_evidence | source_ids |
|---|---|---|---|---|
| Campus-area student-housing managers | Champaign-Urbana PMs with 200-1,600+ units, in-house maintenance teams and an August mass turnover (e.g. Smile Student Living >1,600 apartments; JSM Living >2,800 residents/yr) | Hundreds of filters in mixed sizes must be on hand for the August turnover and quarterly; maintenance techs waste time on store runs and wrong sizes | Currently buying retail or online at ~$5-7.50/filter (Filterbuy 12-pack $5.09; AIRx 12-pack $7.50; C03-S029/S031) | ["C03-S034", "C03-S028", "C03-S029", "C03-S031"] |
| Scattered-site residential managers (single-family homes, duplexes, small buildings) | Champaign/Urbana/Savoy PMs with 50-400 doors across many addresses (e.g. Ramshaw, Weiner Companies); 37 residential PM establishments in Champaign County (CBP 2023) | Tenants skip filter changes, causing HVAC calls; every truck roll to change a filter is costly | Second Nature sells filter delivery through a resident-paid benefits package to 2,500+ PM companies (C03-S032), so PMs and residents already pay for this | ["C03-S028", "C03-S032", "C03-S034"] |
| Small commercial and institutional facilities | Housing authority, private dorms (Armory House), offices, churches, small schools in Champaign County; 9 nonresidential PM establishments locally | Facilities staff need on-schedule replacement and COI/W-9 compliant vendors | Purchases through procurement pages (HACC) at distributor prices (U) | ["C03-S034", "C03-S028"] |

## Initial offer

Free filter audit, then a 'Filter Programme' standing order: fixed delivered price per filter for 12 months, kitted by unit, delivered on schedule with a log, and net-30 invoicing. Add-ons: change-out labour ($4-6 per filter, E) and turn kits. Pilot: one quarter, no contract, cancel anytime.

## Pricing

**Our price:** $6.00-6.50 per MERV 8 1-inch filter delivered; $9-12 for MERV 11/13 or 2-inch; +$4-6 per filter for change-out; turn kits at cost +35%

**Rationale:** The price must sit close to Filterbuy's free-shipped 12-pack ($5.09) because PMs can buy it in two clicks. The premium of about $1-1.40 per filter pays for kitting by unit, scheduled delivery, local substitution of wrong sizes and the delivery log. Team T11's $7.50 assumption is too high for delivery-only (E).

### Competitor prices

| competitor | price | source_id | grade |
|---|---|---|---|
| Filterbuy (DTC, 16x25x1 MERV 8) | $5.09/filter in a 12-pack; $6.23 in a 6-pack; 5% auto-delivery discount; free shipping | C03-S029 | C |
| Filterbuy Business | Quote-only; claims 'up to 40% over buying from distributors' | C03-S030 | C |
| DiscountFilters (AIRx MERV 8 / 11 / 13) | $7.50 / $8.33 / $10.41 per filter in 12-packs; fiberglass $5.41 | C03-S031 | C |
| Second Nature (Resident Benefits Package filter delivery) | Not published; bundled into a resident-paid package | C03-S032 | C |
| Grainger / Zoro / Home Depot / Amazon Business | Not retrievable (403); Grainger Endless Assortment runs at 29.9% gross margin | C03-S037 | U |


## Market evidence

### Counts

| geo | metric | value | source_id | grade |
|---|---|---|---|---|
| Champaign County, IL | Residential property manager establishments (NAICS 531311), 2023 | 37 (503 employees) | C03-S028 | A |
| Champaign County, IL | Nonresidential property managers (531312) | 9 | C03-S028 | A |
| Illinois | Residential property manager establishments | 1,464 (Cook County 849) | C03-S028 | A |
| US | Residential property manager establishments | 60,818 | C03-S028 | A |
| Champaign County, IL | HVAC equipment wholesalers (423730), i.e. local supply competitors | 6 | C03-S028 | A |
| Illinois / Champaign / Cook | Nursery and garden centres (444220), the channel for T12-001 | 301 / 5 / 41 | C03-S028 | A |
| Illinois / Champaign / Cook | Pet and pet-supply stores (453910), the aquarium channel for T12-001 | 367 / 4 / 142 | C03-S028 | A |
| US | Largest hydroponics retailer (GrowGeneration) net sales 2025 | $161.7M, -14.4% YoY; 27 stores closed 2024-25 | C03-S023 | A |

**Notes:** Reachable market for the filter programme within about 60 miles of Champaign: roughly 300-500 accounts (E). This counts the 46 PM establishments plus nonemployer landlords, HOAs, offices, churches and schools. Bloomington-Normal, Decatur and Danville add more. At ~$250/month per account, the whole Champaign County PM universe is worth under $150k/yr revenue even at 100% share (E), which explains the low ceiling. The pH/EC calibration market has no reliable size figure (U). Its physical channels are small (5 garden centres and 4 pet stores in Champaign County) and the hydroponics channel is shrinking (GrowGeneration).


## Competitors

| name | pricing | positioning | weakness | source_id |
|---|---|---|---|---|
| Filterbuy | $5.09-6.23/filter DTC, free shipping; business quotes | US factory-direct, 9 factory-DCs, 100k filters/day | Ships boxes, with no kitting by unit or on-site service; Trustpilot complaints about crushed boxes, sizing errors and porch drops (3.8/5, 9% 1-star) | C03-S039 |
| Second Nature | Bundled into the Resident Benefits Package (not published) | National PM software/benefits platform, 2,500+ PM companies | Resident-facing; Trustpilot 1.8/5 with residents saying filters were 'never received' or the wrong size; PMs must adopt the whole package | C03-S038 |
| Amazon Business / Grainger / Zoro / Home Depot Pro | Online list prices (not retrievable) | Everything-store convenience, net terms | Staff must track sizes, order and carry; no unit-level kitting or local service | C03-S037 |
| Local HVAC wholesalers (6 in Champaign County) | Counter/contractor pricing (U) | Serve HVAC contractors | Counter pickup; not focused on PMs' scheduled consumables | C03-S028 |

## Customer acquisition

### Channels ranked

| channel | why | cost_per_month | expected_conversion | grade |
|---|---|---|---|---|
| In-person visits to leasing/maintenance offices in Champaign-Urbana (walkable from campus) with a printed one-page offer and sizing sheet | PM offices are clustered on Green, Neil, Wright and Springfield; the maintenance supervisor is the buyer | $40 (printing, mileage) | 10-15% of offices visited agree to a free audit; 30-50% of audits become a paid pilot (E) | E |
| Cold calls to published main office lines | Cheap, fits gaps between classes | $0-15 (Google Voice/phone) | ~5% of dials reach the decision-maker and book an audit (E) | E |
| Referrals and local landlord associations / HOA boards | Small-landlord trust network | $0-50 | U | U |
| Public procurement (Housing Authority of Champaign County, schools) | Published procurement pages | $0 | Slow, 3-6 month cycles (E) | E |
| Paid search ('air filter delivery Champaign') | Low intent volume locally | $0 (not recommended) | U | U |

### Funnel

**Touches per week:** 25-40 (visits + calls) in term

**Reply or connect rate:** 20-30% of touches reach the maintenance decision-maker (E)

**Meeting rate:** 30-40% of those agree to an audit (E)

**Close rate:** 35-50% of audits become a paid pilot; 70-80% of pilots reorder (E)

**Cycle days:** 14-60

**Grade:** E

**Notes:** About 1 new account a month at 0.3 FTE is the base driver. It must be proven in the 90-day test; no published benchmark for this niche was found.



## Regulatory assessment

| requirement | authority_or_statute | founder_can_do_at_19 | cost_usd | source_id |
|---|---|---|---|---|
| Illinois business registration (REG-1) and Retailers' Occupation Tax collection on direct sales to PMs, who are end users; destination-based rates since 2025 | 35 ILCS 120; P.A. 103-983; IDOR | yes | 0 (registration); tax passed through | C03-S024 |
| Marketplace facilitator rule: Amazon/Walmart collect IL tax on marketplace sales (relevant to T12-001/T11-002); direct Shopify/wholesale sales are the seller's own duty | IDOR marketplace facilitator guidance | yes | 0 | C03-S024 |
| General liability insurance (PM vendors usually must provide a COI; $1M/$2M typical) | Contractual (vendor onboarding) | yes | ~$500-1,200/yr (E) | C03-S034 |
| Business-use auto coverage if delivering in own or borrowed car; commercial auto for a van later | Insurer policy terms / 625 ILCS 5/7-601 mandatory liability | yes | U (under-25 driver premium is high) | C03-S034 |
| Entry into occupied units for change-outs only with landlord-arranged notice under the lease and local ordinance | Lease / City of Champaign and Urbana codes (not fetched; 403) | needs partner | 0 | C03-S034 |
| Employer registration (IDES), IL minimum wage and workers' comp when the first driver-installer is hired | 820 ILCS 105; 820 ILCS 305 (not fetched this session) | yes | Workers' comp ~$500-1,500/yr (E) | C03-S024 |
| T12-001 only: HazCom labels and SDS for any formulation classified hazardous; avoid borate pH 10 (use carbonate) | 29 CFR 1910.1200 | yes | 0-300 (SDS authoring, E) | C03-S025 |
| T12-001 only: DOT hazmat applies only if the material is a designated hazardous material; dilute aqueous buffers generally are not (E) | 49 CFR 171.8 / 172.101 | yes | 0 | C03-S026 |
| T12-001 only: Prop 65 warnings for products sold into California if a listed chemical is present; the manufacturer gives the warning or notifies the retailer. Exemption for businesses with fewer than 10 employees (H&S 25249.11(b)) could not be fetched; verify | Cal. H&S Code 25249.6; 27 CCR 25600.2 | yes | 0 | C03-S027 |
| T12-001: Amazon dangerous-goods review may require an SDS or exemption sheet for liquids/chemicals (Seller Central page behind login; U) | Amazon policy | yes | 0 | C03-S004 |
| T11-002 only: sell only brand-authorised goods; unilateral MAP lawful under Leegin rule of reason; brand agreements may be terminable on 60 days' notice (Pattern) | FTC antitrust guidance; Pattern 10-K | yes | Product liability $1-3k/yr (E, team) | C03-S035 |

## Operations and fulfilment

### Steps

| step | who | hours_per_unit | tools |
|---|---|---|---|
| Filter audit: walk the maintenance shop and sample units; build a unit-by-size sheet | Founder | 1.5-3 h per account (one-off) | Tape measure, Google Sheets, phone camera |
| Quote and pilot PO | Founder | 0.5 h | Google Docs template, QuickBooks estimate |
| Purchase by case/pallet; receive into storage unit | Founder | ~0.02 h per filter | Supplier portal, 10x10 storage unit |
| Kit by building/unit, label | Founder (later driver-installer) | ~0.5 min per filter (E) | Label printer, marker |
| Deliver to maintenance shop or doors and email a delivery log | Founder (later driver-installer) | ~0.5-1 h per account per cycle (E) | Car/hand truck, Google Forms log |
| Optional change-out with PM access, photo per unit | Driver-installer | 6-10 min per filter in multifamily; 20-30 min in scattered homes incl. driving (E) | Step stool, photo app |
| Invoice net-30, collect sales tax, reorder schedule | Founder | 0.2 h per account per cycle | QuickBooks Simple Start, ACH |

### Tools

| tool | price | purpose |
|---|---|---|
| QuickBooks Online Simple Start | ~$35/mo (E; pricing page not fetched) | Invoicing, sales tax, AR |
| Google Workspace or free Gmail + Sheets | $0-7/mo | Audit sheets, logs |
| Self-storage 10x10 in Champaign | ~$100-150/mo (E) | Inventory |
| Thermal label printer | ~$100-150 one-off (E) | Kitting labels |
| General liability policy | ~$40-100/mo (E) | COI for vendor onboarding |


## Unit economics

**Price per unit:** $6.50 per MERV 8 1-inch filter delivered; ~$250/month per account blended (filters + add-ons)

**Variable cost per unit:** ~$3.40/filter (landed filter $2.80-3.50 E/U + mileage/payment $0.40)

**Gross margin pct:** ~45% blended (filters ~48%, MRO ~30%); ~42% after variable G&A

**Cac:** $100 cash + ~6 founder hours per account (E)

**Ltv:** ~$105/month contribution / 2% monthly churn = ~$5,250 undiscounted (E)

**Payback months:** ~1 month on cash CAC; ~2-2.5 months including founder time at $20/h

**Grade:** E

**Notes:** Volume needed for owner profit (SDE). $5k/month needs ~85-90 accounts plus one driver-installer. $10k/month needs ~170 accounts across several cities. $25k/month needs ~420 accounts, which is not reachable organically. For comparison: T12-001 3-pack on Amazon at $19.99 leaves ~$5.45 contribution before labour (27%): referral 12-15%, FBA large-standard $4.60-5.04 +3.5%, 15% TACoS (E), COGS ~$3.69. On a $10 wholesale 3-pack in a 12-case it is ~53%. T11-002 authorised wholesale: ~8-18% contribution (team worked example), at 5x turns at best (Pattern).


## Decision-critical numbers re-verified

| claim | team_value | verified_value | changed | source_id | grade |
|---|---|---|---|---|---|
| Amazon referral fee for a calibration-solution listing | T12: 8% <=$10 / 15% >$10 (Beauty/HPC rate quoted) | 12% if in Business, Industrial & Scientific Supplies; 15% if in Lawn & Garden or Pet; min $0.30; Pro plan $39.99/mo | True | C03-S001 | A |
| FBA fulfilment fee for a 3 x 4 oz liquid 3-pack | T11: large standard 1-1.25 lb $5.04 | A 3-bottle pack exceeds small-standard 0.75-inch depth, so it is large standard: 12-16 oz $4.60, 1-1.25 lb $5.04, plus 3.5% fuel/logistics surcharge = ~$4.76-5.22 | False | C03-S003 | C |
| Storage and low-inventory-level fees | $0.78/$2.40 per cu ft; low-inventory fee $0.32-1.11 | $0.78 Jan-Sep / $2.40 Oct-Dec per cu ft; low-inventory-level fee $0.32-2.09/unit below 28 days of supply; returns $3.39-4.66 (large standard) | True | C03-S003 | C |
| Walmart Marketplace fees | Industrial & Scientific 12%; WFS $3.45 <=1 lb | Confirmed: I&S 12%, Home/Garden 15%, Pet 15%; WFS $3.45 (<=1 lb), $4.95 (2 lb), +$1 if price <$10; storage $0.75, peak $2.25 | False | C03-S014 | A |
| Amazon fees+ads vs 1P sales | 96.6% (Q3 2026) | Confirmed 96.6% ($66.1B vs $68.5B); 49% of sellers name fees and 46% ads as primary margin concern | False | C03-S015 | B |
| ACoS / ad-cost benchmark | T11 assumed 12% of sales | No measured 2026 ACoS benchmark retrievable (several benchmark pages 404). Jungle Scout's planning assumptions are 25% target ACoS and 10% click-to-sale conversion (D). This dive uses 15% TACoS for a new niche listing (E) | True | C03-S017 | D |
| Competing calibration-solution prices | Atlas Scientific $12.99/125 mL; set $23.99 | Atlas confirmed ($12.99; set $23.99; 3 pouches $9.99). Bluelab pH 4/7 and 2.77 EC: 250 mL $14, 500 mL $23. Hanna pH 4: $18.99-124.99 range; GroLine pH 7.01 sachets 25x20 mL $49.99; HI7030L EC 500 mL $21.99. Apera, General Hydroponics and Amazon/Walmart listings: could not fetch (403/404/503), U | True | C03-S005 | C |
| Packaging and reagent COGS for T12-001 | Bottle $0.38-0.58; chemicals <$0.40 per 125 mL | Bottle prices confirmed (closure included). ACS KCl 'as low as $87.59' (~500 g) gives ~$0.30/L for a 2.77 mS/cm standard (E), so the chemical cost claim is plausible. Fully loaded 3-pack COGS ~$3.69 before labour (E) | False | C03-S012 | C |
| Hydroponic retail channel health (T12-001 wholesale channel) | Not assessed | GrowGeneration 2025 sales $161.7M (-14.4%), net loss $24.0M, 27 stores closed 2024-25; 'significant and prolonged industry downturn' | True | C03-S023 | A |
| Filter retail benchmark price | Filterbuy MERV 8 $5.09-6.23 | Confirmed; plus AIRx 12-pack $7.50 (MERV 8), $10.41 (MERV 13) | False | C03-S029 | C |
| B2B delivered price per filter (T11-003) | $7.50 (E) | $6.00-6.50 (E). Filterbuy ships 12-packs free at $5.09 and its business arm claims up to 40% below distributors, so $7.50 delivery-only is not credible | True | C03-S030 | E |
| Filter landed cost | $2.60 (E) | U: no public distributor price; $2.80-3.50 assumed (E) | True | C03-S030 | U |
| Year-3 base owner income (SDE) | T11-003 $55k; T12-001 $45k; T11-002 $60k | Same driver model: T11-003 ~$21k; T12-001 ~$14k; T11-002 ~$9k with a ~$40k cash trough. The scorers' $20-30k is fair for T11-003 only | True | C03-S028 | E |
| Pattern economics (mini-Pattern benchmark) | 93% revenue from Amazon; 5.0x turns; >200 brands | Confirmed. Also: 'a substantial portion of our brand partner agreements provide termination for convenience upon 60 days' notice'; two brands each 17% of purchases | True | C03-S035 | A |
| Inventory financing availability | 8fig >$100k TTM; Kickfurther $400k TTM | Confirmed. 8fig also needs >=6 months at >=$8k and >$12k average over the last 3 months; Kickfurther $200-400k TTM if major-retailer POs. Neither is available to a pre-revenue founder | False | C03-S021 | C |
| Thrasio failure | Site says 'no longer operating' (C) | Confirmed. Also raised a $1B Series D (Oct 2021) and went through Chapter 11, emerging June 2024 with '$90 million in fresh capital' and 'reduced debt', before ceasing operations. Court filing details: U (Kroll site 403) | True | C03-S019 | C |
| Local market size for T11-003 | Not quantified | Champaign County 37 residential + 9 nonresidential PM establishments; IL 1,464 residential; Cook 849 (CBP 2023) | True | C03-S028 | A |
| Illinois sales tax / marketplace facilitator | Sales-tax registration needed | Confirmed. Marketplace facilitators collect on marketplace sales at the destination rate; remote-seller threshold $100k or 200 transactions; destination-based ROT since 2025 | False | C03-S024 | A |
| Second Nature scale (T11-003 competitor) | Named only | 2,500+ PM companies; filter delivery inside a resident-paid package; residents rate it 1.8/5 on Trustpilot (1,106 reviews) | True | C03-S032 | C |

## The 28 research questions

**1. What is sold.** What is sold: scheduled, unit-kitted HVAC filters (MERV 8-13, 1-inch and 2-inch) and turn consumables, with optional change-out labour, on a standing order. (T12-001 sells pH/EC calibration solutions; T11-002 sells branded goods it buys as an authorised reseller.)

**2. Who pays.** Who pays: the PM company, HOA or facility (the maintenance budget). Sometimes it is recharged to residents through a benefits package, as Second Nature does.

**3. Why they pay.** Why: fewer HVAC service calls and tenant complaints, fewer tech store runs and wrong sizes, and records proving filters were changed. Second Nature claims a 38% cut in HVAC work orders (C, its own marketing).

**4. Problem solved.** Problem solved: filter changes keep slipping because nobody owns the sizes or the schedule. The programme makes changes happen on time without staff effort.

**5. Purchase frequency.** Frequency: quarterly or twice a year, plus the August turnover spike in student housing. It is a recurring standing order.

**6. Competitors.** Competitors: Filterbuy (incl. Business), Second Nature, Amazon Business, Grainger/Zoro, Home Depot Pro, 6 local HVAC wholesalers in Champaign County. Also in-house buying at Menards or Lowe's.

**7. How successful companies acquire customers.** How incumbents win customers: Filterbuy through national DTC and B2B quote pages; Second Nature through PM-software partnerships and associations (2,500+ PM firms). Local distributors rely on counter relationships. None does local door-to-door audits in C-U (E).

**8. Actual market prices.** Market prices: Filterbuy MERV 8 $5.09 (12-pack) to $6.23 (6-pack) per filter, free shipping. AIRx MERV 8/11/13 12-packs $7.50/$8.33/$10.41 per filter. Our price is $6.00-6.50 delivered.

**9. Gross and net margins.** Margins: filter gross margin ~45-48% (E; landed cost $2.80-3.50 is U). After G&A ~42%, i.e. ~$105/account/month. Base net (SDE) margin ~32% in year 3 ($21k on $66k revenue), and ~5% after charging the founder a $45k market wage.

**10. Sales cycle.** Sales cycle: 2-8 weeks from visit to pilot PO; 3-6 months for public bodies.

**11. Licences/insurance.** Licences and insurance: IL REG-1 and sales-tax collection, GL insurance with COI, business auto coverage. No trade licence for delivery. Change-outs inside units need the PM's access under the lease. All doable at 19, though insurance for an under-25 driver is costly (U).

**12. Difficulty of establishing credibility.** Credibility: moderate. A 19-year-old is fine for a $500 pilot order if he is reliable. A COI, a written price sheet and a free audit offset his age.

**13. Initial capital.** Initial capital: ~$500-1,000 (insurance, first cases bought after a PO, printing, mileage).

**14. Capital to scale.** Capital to scale to the realistic ceiling (~$150-250k revenue): ~$30-50k (van, storage bay, inventory, one driver). Beyond that, growth needs acquisitions.

**15. What $1,000 validates.** What $1,000 validates: whether C-U PMs will place paid, repeat standing orders at $6-6.50 delivered against Filterbuy at $5.09, and the real time per account. Test: 80+ decision-maker contacts, 6 paid accounts, at least 80% second-cycle reorders.

**16. What invalidates.** What invalidates: fewer than 3 paid accounts after 80+ contacts; PMs only buy below $5.50; delivered cost above $5/filter; under 50% reorder.

**17. Founder hours.** Founder hours: in term ~12-15 h/week (6-7 selling, 4-6 kitting/delivery, 1-2 admin) for up to ~40 accounts. The August turnover spike needs 30-40 h/week for 2-3 weeks.

**18. Can employees do it.** Can employees do it: yes. Kitting, delivery and change-outs suit an $18-19/h driver-installer. Selling stays with the founder in base because a rep does not pay back.

**19. Recurring?.** Recurring: yes (standing orders), but commodity churn is likely ~15-35%/yr (E), versus 5-15% for embedded B2B services.

**20. What stops replication.** What stops copying: very little. Local relationships, unit-level size data and reliability create mild switching costs. Filterbuy or Second Nature could undercut on price but not on presence.

**21. Operational risks.** Operational risks: wrong-size kits; vehicle and insurance cost for a young driver; August peak capacity; slow-paying PMs (AR 35-50 days); storage space for bulky filters.

**22. Likely bottleneck.** Likely bottleneck: demand density. Champaign County has only ~46 PM establishments, and the founder's term-time selling capacity is ~1 account a month.

**23. What extra capital unlocks.** What extra capital unlocks: $10k of pallet inventory improves margin once ~15 accounts exist. A van or driver accelerates only after Champaign saturates. Reps and acquisitions are not useful yet (see capital ladder).

**24. Recession performance.** Recession: defensive. Filters are maintenance-critical and rentals keep running. Price pressure rises as PMs cut costs and switch to Amazon.

**25. Failure modes.** Failure modes: PMs treat it as a commodity and leave over $0.50/filter; the founder stays the only deliverer and caps out at ~40 accounts; one bad August (late or wrong kits) loses the anchor accounts; under-25 auto insurance eats the margin.

**26. Exit.** Exit: sale to a local HVAC-supply, janitorial or MRO distributor, or to a PM-services firm, at ~2-4x SDE (E; no verified small-route comps). Base year-5 SDE ~$37k implies ~$75-150k enterprise value.

**27. Skills built even if it fails.** Skills built even if it fails: B2B field selling, quoting, purchasing, inventory and route logistics, AR and sales tax, and hiring a first employee. All transfer to any B2B services or distribution business.

**28. Can it generate capital for a larger venture.** Can it fund a larger venture: only marginally (~$20-40k/yr). Its real value is a track record: proven paid repeat B2B accounts. That is the precondition the uncle needs before backing a larger, acquisition-led facility-supply or B2B-services platform.

## The $1,000 validation challenge

### Spend items

| item | usd | why |
|---|---|---|
| General liability policy, first 2 months (only once a PM asks for a COI) | 160 | Vendor onboarding requirement; do not buy before a pilot is agreed |
| First filter cases, bought only against signed pilot POs (e.g. 4 x 12-packs) | 250 | Fulfil pilots; never stock ahead of orders |
| Printing: one-page offer, sizing sheets, delivery-log cards | 40 | Leave-behind for office visits |
| Mileage/fuel or a car-share for deliveries | 100 | First deliveries |
| Hand truck / label tape | 60 | Kitting |
| Reserve (unspent unless needed) | 390 | Do not spend just because the budget exists |

### Day1

- List 60 targets: the Champaign PM firms in prospects.csv plus others found on public PM directories, HOAs, the housing authority and private dorms
- Write the 60-second call script and one-page offer
- Make 10 calls to main office lines asking who buys filters

### Week1

- 40 touches (calls plus walk-ins during office hours)
- Book 6-8 free filter audits
- Ask each PM for current price, source, sizes and change interval; record objections
- Get Filterbuy Business and one distributor quote by email or phone (read-only research until a pilot is signed)

### Month1

- 3 signed pilot POs with price and quantity
- First delivery done; time per account and per filter measured
- Register REG-1 / sales tax before the first taxable sale
- Get the first invoice paid

### Day90

- 6+ paying accounts
- At least $1,500/quarter of recurring standing orders booked
- Second-cycle reorders from at least 80% of pilot accounts
- Contribution at least $2.50/filter after mileage; founder time at most 1.5 h per account per cycle

**Continue if:** By day 90: 6 or more paying accounts, $1,500 or more per quarter in recurring standing orders, 80% or more of pilots reordering, contribution of $2.50 or more per filter.

**Pivot if:** 3-5 paying accounts, or price forced below $5.50/filter. Pivot to change-out labour for scattered-site landlords and HOAs ($4-6/filter labour) or to turn kits, and retest for 60 days.

**Kill if:** Fewer than 3 paying accounts after 80+ decision-maker contacts, under 50% reorder at the second cycle, delivered cost above $5/filter, or cumulative losses above $700.

**Why this tests real demand:** Success requires paid invoices and repeat standing orders at a stated price from organisations that can already buy cheaper online. A website, LLC or logo is not required and does not count.


## Proving backing-worthiness

**Smallest credible demonstration:** 12 months of records showing 25+ accounts that each paid at least 3 consecutive cycles, monthly churn of 2% or less, and contribution of $100 or more per account per month. Add a second city with 5+ accounts won by a hired part-timer. Only then does $10-50k of inventory or van capital accelerate profit.

**Accelerate vs subsidise:** Capital accelerates only where the product is already sold and the constraint is margin or delivery capacity: pallet inventory (~$4k/yr gain on $10k), or a van and driver once Champaign is saturated. Capital for reps or marketing subsidises. A rep adding ~$105/account/month of contribution at ~1.75 accounts/month does not cover $4.2k/month within 24 months. Acquisitions ($500k+) are a different business and are not useful until the founder is full-time with a track record.


## Recession behaviour

Defensive on volume, since filters are maintenance-critical and rental occupancy is sticky, especially student housing. Price pressure rises: PMs push vendor prices down and some go back to Amazon or Filterbuy. Second Nature-type resident-paid bundles may gain. For comparison, T12-001 hobby demand (hydroponics, aquarium) is cyclical, and the hydroponics channel is already in a multi-year downturn. T11-002 depends on discretionary consumer goods and Amazon ad inflation.

## Failure modes

- Pilots convert but do not reorder because the product is a commodity and PMs switch for $0.50 a filter
- The founder is the only deliverer, so the business caps at ~40 accounts during term
- August turnover peak missed (wrong or late kits), losing an anchor account
- Under-25 auto and commercial insurance costs erase the margin
- AR stretches to 60+ days with small PMs and cash runs out
- Second Nature or Filterbuy undercut locally with scheduled shipping
- (T12-001) Amazon PPC plus fees eat the DTC margin; shop reorders are too small (~$40/month contribution per shop)
- (T11-002) The brand terminates on 60 days' notice after the founder builds the listing; inventory he cannot finance; IP complaints suspend the account

## Exit path

**Path:** Sell the customer list and routes to a local HVAC-supply, janitorial or MRO distributor or a PM-services company, or fold it into a larger B2B services business he builds. Realistic value is $75-150k at base year-5 SDE (~$37k) x 2-4.

### Comps

| deal_or_benchmark | multiple | source_id | grade |
|---|---|---|---|
| Empire Flippers marketplace averages (online businesses incl. FBA) | 2.2x net profit typical; 2.4x premium; 3.2x premium >$1M; sells at ~86% of list | C03-S022 | D |
| Empire Flippers FBA listings | 2.4-4.0x annual net profit (asking) | C03-S022 | D |
| Small local distribution / route businesses | 2-4x SDE (no verified comps fetched; BizBuySell 403) | C03-S022 | E |
| Thrasio (Amazon aggregator): $1B Series D 2021, then Chapter 11, then 'no longer operating' | Shows marketplace-brand multiples compress and can fail | C03-S019 | C |


## Realistic ceiling

Owner-operated in central Illinois: ~$150-250k revenue and $30-60k SDE (base peak ~$37k in year 5). Optimistic: $0.7M revenue and ~$220k SDE by year 5, needing a full-time founder, 1 rep, multi-city routes and ARPU above $250. Comparators on the same engine: T12-001 ~$14k year-3 base SDE (ceiling ~$100-300k EBITDA only with a broad lab/grow consumables line); T11-002 ~$9k year-3 base, with a ceiling set by inventory capital and Amazon fees.

## Pathway C (capital engine -> larger enterprise)

The filter programme is a proving ground, not the vehicle. The path: (1) prove paid repeat B2B accounts and operations at small scale; (2) use the track record and cash to move into a higher-ARPU recurring B2B service, or into an SBA-financed acquisition of a facility-supply or MRO distributor at 3-4x SDE where the programme becomes a cross-sell; (3) only then bring in the uncle's conditional capital for a buy-and-build. Reaching $3M EBITDA through MRO distribution implies ~$30M revenue at Grainger-Zoro-like ~9.5% operating margins, i.e. acquisitions.

## What would make this recommendation wrong

- Large C-U PMs will pay $7+/filter for kitting and delivery, or $5+ for change-out labour at scale (ARPU above $400/month would make reps pay back)
- Filter landed cost is under $2.50 (pallet pricing from a manufacturer), lifting contribution above 55%
- PMs churn under 10%/yr because unit-level size data and scheduled change-outs become embedded
- T12-001: a new calibration listing can sell 500+ units/month on Amazon at under 15% TACoS, or lab/brewery B2B accounts buy $200+/month (Amazon sales data U)
- T11-002: a brand gives exclusive terms at 55-60% off retail with consignment or net-60 inventory, removing the capital constraint

## Head-to-head vs a recurring B2B service

**Framing:** Best e-commerce model (T11-003 filter programme) vs a generic recurring B2B service: $1-3k/month retainers, 85-95% annual retention. Both are run through the same driver engine (tools/build_model.py) with the same founder capacity (0.3 FTE selling in year 1, 0.4 after). Service inputs: $2k/month base retainer, 25% variable cost, 1.2 new clients per FTE-month, one delivery hire per 8 clients at $5k/month. All values are E unless noted.

### Owner income

**Filter programme base:** Y1 SDE -$0.4k; Y3 $21k on $66k revenue (23 accounts); Y5 $37k on $109k revenue (34 accounts)

**Filter programme optimistic:** Y3 $103k; Y5 $219k

**B2b service base:** Y1 SDE $24k; Y3 $119k on $284k revenue (13 clients); Y5 $232k on $526k revenue (21 clients)

**B2b service pessimistic:** Loses money: Y3 -$32k at $1k retainers, 85% retention, 0.8 closes/FTE-month

**Per sale value:** Filter account ~$105/month contribution; retainer client ~$1,500/month contribution, about 14x more per closed sale


### Durability

**Filter programme:** ~78% annual retention base (2%/month); a commodity with price-transparent substitutes (Filterbuy $5.09, Amazon); recession volume is defensive but price is squeezed

**B2b service:** 85-95% annual retention by premise (0.4-1.3%/month churn); switching costs come from workflow embedding; recession risk depends on whether the service is cost-saving or discretionary


### Capital usefulness

**Filter programme:** Low. Demand is capped by ~46 PM establishments in Champaign County and ~4 new accounts/month; a rep does not pay back within 24 months; $10k of inventory adds ~$4k/yr

**B2b service:** Higher once retention is proven. A delivery hire costing $5k/month supports ~8 clients x $2k x 75% = $12k/month contribution; a rep closing ~0.84 clients/month adds ~$7.5k/month contribution after 6 months against ~$4.2k cost, so capital accelerates


### Exit value

**Filter programme:** Y5 base EBITDA after a $45k founder wage ~$19k x 3 = ~$58k; on an SDE basis $37k x 2-4 = $75-150k

**B2b service:** Y5 base EBITDA after wage ~$214k x 4 = ~$0.86M (generic small B2B service multiples 3-5x EBITDA, E; no comps fetched)


**Verdict:** The recurring B2B service wins on all four dimensions by roughly 5-10x on income and exit value. The filter programme wins only on ease of first sale (a $500 pilot rather than a $2k/month retainer) and on recession volume. The service's advantage holds only if a 19-year-old with no network can actually close $1-3k/month retainers, which is unproven; its pessimistic case loses money. Use the filter programme (or any $1k test) as a cheap proof of selling and operating, not as the long-term vehicle.


## Launch kit

**Cold call script:** Hi, this is [Name]. I run a small local filter service here in Champaign. Who handles furnace filters for your units? ... We do a free filter audit: we record every unit's size, then drop the right filters, kitted by unit, at your shop every quarter, with a log. MERV 8 is $6.25 delivered, net-30, and there's no contract. Could I come by Tuesday or Thursday to do the audit for one building?

### Cold emails

- Subject: Filters kitted by unit, delivered quarterly. A free audit gets you a unit-by-unit size sheet; MERV 8 is $6.25 delivered, net-30, one-quarter pilot with no contract. Reply with a building and I'll do the audit this week.
- Follow-up 1: Ahead of the August turnover, most C-U managers I talk to buy filters in a rush. I can have yours kitted by unit by July 15. Want me to audit one property?
- Follow-up 2: Closing the loop. If filters aren't a headache, no worries. If they are, the audit is free and you keep the size sheet either way.

**Linkedin message:** Hi [Name], I run a local filter programme for C-U property managers: free unit-by-unit size audit, quarterly kitted delivery, net-30. Open to a pilot on one building?

**Voicemail:** Hi, this is [Name] with a local Champaign filter delivery programme. We audit your units' filter sizes for free and drop kitted filters each quarter at $6.25 delivered. My number is [number]. Thanks.

### Discovery questions

- Who changes filters today, and how often?
- Where do you buy them and at what price?
- How many sizes do you stock, and how often are they wrong?
- What happens during the August turnover?
- Do you need a COI or W-9 from vendors?
- Would change-out labour be useful for scattered homes?
- Who approves a new vendor and what are the payment terms?

### Objections

| objection | response |
|---|---|
| We just order on Amazon or Filterbuy. | Keep doing that if it works. We cost about $1 a filter more because the filters arrive sorted by unit, on schedule, with wrong sizes swapped the same day. Try one building for one quarter. |
| Our maintenance guys handle it. | Great. We free up their store runs and sorting time; they just install. The audit sheet is yours to keep. |
| You're a student. | Yes, and that's why I'm local and quick. I carry $1M liability insurance, invoice net-30, and you can cancel after any quarter. |

**Proposal outline:** 1-page: audit summary (sizes x units), schedule, price per filter by type, optional change-out and turn kit, net-30 terms, COI attached, cancel anytime.

### Suppliers or partners

| name | role | source_id |
|---|---|---|
| Filterbuy Business | Factory-direct filter supply | C03-S030 |
| Glasfloss Industries (via distributor) | Filter manufacturer | C03-S033 |

### Software stack

| tool | price | purpose |
|---|---|---|
| QuickBooks Online Simple Start | ~$35/mo (E) | Invoices, sales tax |
| Google Sheets/Forms | $0 | Audits, delivery logs |
| Google Voice | $0 | Business line |

**Student weekly schedule:** Mon/Wed 2 h office walk-ins between classes; Tue/Thu 1.5 h calls 9-10:30am; Fri 3 h kitting/delivery in cycle weeks; Sat 2 h audits; Sun 1 h invoicing and metrics. About 12-15 h total, with August turnover blocked for 30-40 h/week.

### Weekly metrics

| metric | target |
|---|---|
| Decision-maker conversations | 10 |
| Audits booked | 2 |
| Pilot POs signed | 0.5-1 |
| Reorder rate (rolling) | >=80% |
| Contribution per filter | >=$2.50 |
| Founder hours per account per cycle | <=1.5 |

### First 10 actions

- Build target list from prospects.csv plus public PM directories
- Draft call script and one-pager
- 10 calls on day 1
- Walk Green St/Wright St offices on day 2
- Book 6 audits
- Get supplier quotes (Filterbuy Business, a distributor)
- Register REG-1 before the first sale
- Bind GL insurance only when a COI is requested
- Deliver the first pilot and time it
- Review day-30 metrics against the thresholds

