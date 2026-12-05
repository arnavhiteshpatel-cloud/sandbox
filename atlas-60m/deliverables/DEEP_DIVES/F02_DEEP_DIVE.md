# F02: Portable fire-extinguisher inspection & service route, Champaign-Urbana IL (Class A distributor), later kitchen suppression / emergency lighting / route roll-up

_Compiled by the coordinator from the deep-dive analyst's structured output (deep_dive.json) because analysts could not write prose files in this environment. Grades: A primary, B association/research, C press/company, D forum/listing, E estimate, U unknown. Source ids refer to research/deep_dives/F02/sources.jsonl and deliverable 14._

## Analyst's summary (verbatim hand-back)

## F02 deep dive: fire-extinguisher inspection route in Champaign-Urbana

**Verdict: weakened compared with Team T21.** Getting licensed is easier and cheaper than the team said. The business, though, is a small, crowded local market where organic growth mostly pays the founder's own wage. It becomes a real capital engine only by buying retiring owners' routes, which needs operating proof first and then outside money.

All four files are written to `/home/user/sandbox/atlas-60m/research/deep_dives/F02/`:
- `deep_dive.json`: every schema key filled, all 28 answers, the launch kit.
- `model_spec.json`: all required parameters with p/b/o values, the capital ladder and milestone notes. It builds cleanly with `tools/build_model.py`.
- `sources.jsonl`: 42 sources.
- `prospects.csv`: 35 real organisations, each checked against its own website or the state licensee list.

No one was contacted. WebSearch was not used.

### The 5 numbers that matter most
1. **Licensing cost and barrier.**
   - Fees: Class A distributor licence $900 and Class 1 employee licence $300, each for 3 years. Minimum age 18 (A, 41 Ill. Adm. Code 251.230/251.250).
   - The required ICC/NAFED exam is open-book: 100 questions, 2 hours, online proctored, no experience required (B, NAFED).
   - The distributor also needs $1M liability insurance, proof of workers' comp, and a written statement from a federally registered (DOT RIN) hydrostatic-test provider (A).
   - Correction to the brief: the statute is **225 ILCS 217**, not 225 ILCS 218.
2. **Size of the local market.**
   - Champaign County has 4,237 employer establishments, including 439 restaurants and 62 bars (A, Census CBP 2023). A ring of 11 nearby counties has 14,932.
   - My estimate of the whole county's extinguisher and kitchen-system service spend is **$0.5–1.5M a year (E)**. Winning 10–20% of it means only about $50–300k of revenue.
3. **Local competition (A, from the state's own licensee list dated 3 Dec 2026).**
   - Statewide there are 185 active distributor licences and about 850 technician licences.
   - Firms based in Urbana, Champaign and Paxton hold about 13 technician licences. The largest local firm, Illini Fire Equipment, has 7.
   - Also serving the county: D I Fire & Safety (Danville; advertises "no trip charges"; authorised by Ansul, the main kitchen-system maker), Getz (has a Champaign branch), Cintas and Koorsen.
   - Pye-Barker has no central-Illinois branch. Champaign County's own facilities department holds its own licence and does its own servicing.
4. **Price per extinguisher: still unverified (U).**
   - No private Illinois price could be found in any public source.
   - Anchors I did find:
     - Federal contracts imply about $45–112 per unit per year, but that includes monthly checks (A/E).
     - Federal GSA hourly rates for this work run $37.65–88.21 (A).
     - A 5-lb extinguisher retails for $46.99–54.49 and a kitchen (Class K) unit for $209.99–266.49 (C).
   - My working assumption is about $180 per site per year (E).
5. **Year-3 owner earnings (E).**
   - My model gives about $1–2k in the base case, about $12k by year 5 and about $30k by year 10. The base case burns about $29k cumulatively before it funds itself.
   - Optimistic is about $64k in year 3. Pessimistic loses money every year.
   - The team's base was $80k, and the blind estimate was $30–60k.

### What changed from the team's view
**Confirmed:**
- The fees, the age-18 minimum, the $1M insurance and workers' comp rules, and the hydro-test provider requirement.
- Kitchen systems need a separate Class B licence ($1,500) plus a kitchen certification (Class 2K, $300).

**Added:**
- Trainees cannot tag equipment and must work under a licensed technician at a licensed firm. So the founder must pass the exam and license his own firm, or work for an incumbent.
- Hydro-test intervals are 12 years for dry-chemical units but **5 years for CO2, water and kitchen units**.
- The tag colour for each year is set by the state (2026 green, 2027 blue). Anyone can read a competitor's colour and punched month to see when a site is due.
- Fines run up to $100, $500 or $1,000 per violation, and a licence is suspended automatically if insurance lapses.
- Sprinkler inspectors must be **21 or older**, and alarm contractors need prior experience. Sprinkler and alarm work stays with partners for years.

**Changed:**
- Startup cost is $5–9k (team: $6k). Licences are $1,200 (A); the insurance cost is unknown.
- First revenue arrives in about 5 months (team: 4).
- The state does not publish how long it takes to process an application.
- I found no small-route sale multiples. Business-for-sale sites were blocked.

**Big-company benchmarks (A):**
- APi paid $3.1B for Chubb: about 14.6x adjusted EBITDA before synergies, 13.3x including synergies.
- APi bought 14 businesses for $233M in 2025.
- Cintas's segment that is mostly fire protection had $1.25B revenue, 47.6% gross margin and 15.3% operating margin in FY2026.
- Pye-Barker (C) made 22 acquisitions in the first half of 2026 and over 100 in two years, including an extinguisher firm founded in 2016.

### Economics in plain terms
- **Per site, founder doing the work:** about $180 a year in revenue, about 70% contribution, about $9.75 a month after admin costs.
- **Break-even:** about $950 a month of fixed costs (insurance, licences, vehicle, software) needs roughly 100 sites.
- **Founder's capacity:** about 400 sites at around 8 field hours a week during term.
- **With a hired technician:** one technician plus van costs about $6,300 a month for about 1,000 sites, which leaves only about $4.20 a month per site.
- **Hiring a salesperson doesn't pay:** a $4.5k-a-month seller adding about 7 sites a month worth $180 a year each never pays back in the model.
- **Sites needed for monthly owner profit:**

| Owner profit per month | Sites needed | Technicians |
|---|---|---|
| $1k | ~200 | 0 |
| $5k | ~890 | 1 |
| $10k | ~2,100 | 2 |
| $25k | ~5,600 | 6 |
| $50k | 11,000+ | many |

Anything above about $10k a month needs kitchen-system revenue, routes in several counties, or acquisitions.

### Can a student run it?
Yes, at small scale. The schedule is two field afternoons plus Saturday canvassing during term, with surges in summer. The limits are hours in exam weeks, the cost and availability of insurance for a brand-new 19-year-old contractor, and being the only licensed technician.

### $1,000 test
**Spend about $460 and hold $540 back.** Unlicensed servicing, and even advertising as a distributor, is illegal, so the test cannot sell actual service yet.
- **What it buys:**
  - The exam, about $250 (fee estimated).
  - $70 of printing for a one-page site check with a conditional service agreement on the back.
  - $120 of fuel and $20 of supplies.
  - Nothing else until the gate is passed.
- **Week 1:** walk 40–50 doors. Record each site's tag colour, due month, current vendor and number of units. Ask to see last year's invoice. Get 3–5 signed conditional agreements that state a price and only take effect once he is licensed.
- **Month 1:** 150 doors, at least 30 real price points, 20+ signed agreements, pass the exam, get insurance quotes. Ask three licensed firms about the hydro-test provider statement or a commission arrangement. Whether a commissioned sales agent is legal needs confirming with the State Fire Marshal (U).
- **Continue if:** at least 25 signed agreements from 150 doors or fewer, covering 150+ extinguishers at $10 a unit or more (or $120 a site a year or more). Also: the typical current invoice is at least $10 a unit, the exam is passed, insurance comes in at $6k a year or less, and a hydro-test provider will sign. Then, within 90 days of licensing, at least 15 paying sites and $2,500 collected.
- **Pivot if:** 10–24 agreements, or prices of $8–10 a unit, or insurance of $6–8k. The pivot is to property-manager portfolios only, or to working as a licensed technician or agent for an incumbent while gathering acquisition targets.
- **Kill if:** fewer than 10 agreements per 100 doors, or a typical invoice under $8 a unit with no trip charge, or insurance over $8k or unobtainable, or no hydro-test provider, or the exam failed twice.

### What backing would need to see
- **Proof first:** 12 months licensed, at least 250 paying sites, at least 85% renewing at their first anniversary, at least $180 per site per year, at least 60% contribution margin, no more than 1 field hour per site visit. Plus one acquisition target from the state's licensee list, with the seller's financials and a non-binding letter of intent.
- **Pool of targets:** 63 of the 122 Illinois-addressed licensed firms have 2 or fewer licensed technicians, and 43 Illinois-addressed firms are outside the Chicago area (A).
- **What capital does at each level:**
  - **$10k:** speeds up licensing once demand is proven.
  - **$50k:** mostly props the business up, because a van and technician before about 1,000 sites lose money.
  - **$100k–1M:** speeds growth only when it buys an existing route whose licensed technicians stay.
  - **$5M+:** not useful yet.

### Recession, exit, ceiling
- **Recession:** defensive, because inspection is legally required and APi calls it "less cyclical." Expect a 5–15% dip from restaurant closures (E).
- **Exit:** sale to Pye-Barker, APi, Cintas, or a regional firm (Getz, DI Fire, Illini). Micro-route multiple about 2–4x owner earnings (E, unverified).
- **Realistic ceiling:**
  - Run by the founder alone: $30–80k owner earnings by years 4–6.
  - Built by acquisitions across central Illinois: $1–3M revenue and $0.2–0.6M EBITDA.
  - A $3M+ EBITDA regional firm only by buying and combining many firms, competing with private-equity-backed buyers.

**Its value for a larger venture** is mainly a repeatable playbook for buying and integrating small firms in regulated, recurring services, not organic cash.

### Biggest risk
The local market is small and already served. The founder's term-time hours and the extinguisher-only revenue per site, which is unverified and possibly near $150–200 a year, leave organic earnings close to an hourly wage. Insurance cost or availability for a 19-year-old new contractor is the second unknown that could stop it.

### This recommendation is wrong if
- Real invoices turn out to be $20+ a unit plus trip charges.
- Property managers sign portfolio accounts quickly.
- A retiring owner seller-finances a route to him by year 2.
- Kitchen-system manufacturers authorise him easily.
- He goes full-time.
- Insurance costs under $2k a year.

### Gaps (U)
- Illinois private prices.
- ICC exam fee.
- Insurance quotes.
- How a no-employee sole proprietor shows workers' comp compliance.
- Whether kitchen-system makers will authorise a tiny distributor.
- Small-route sale multiples.
- State processing time.
- Whether a commissioned sales agent is legal.
- Competitor reviews (BBB, Yelp and Google blocked).
- The full statute text on ilga.gov timed out.

The licensing rules came via Cornell's legal site and the State Fire Marshal's own forms and pages.

## Verdict vs team view

weakened

## Why

Licensing is confirmed easy and cheap: age 18, an open-book online exam, $900 + $300 per 3 years, $1M liability insurance, and no experience requirement (A). The economics are weaker than the team assumed. Champaign County has only 4,237 employer establishments (CBP 2023, A). The whole local extinguisher and kitchen-system service market is roughly $0.5-1.5M a year (E), and 5+ licensed local and regional firms already serve it: Illini Fire Equipment (7 licensed techs), D I Fire (no trip charges), Getz (Champaign branch), Twin Lakes, Shambaugh, plus Cintas and Koorsen (A/C). A typical small site pays about $120-290 a year (E, private prices unverified). Organic growth at 15 h/week therefore gives year-3 owner earnings of about $0-10k in the base case and about $64k in the optimistic case, mostly the founder's own wage. That is below the team's $80k base and the blind $30-60k estimate. The business has real value as a licensed-trade apprenticeship and as a platform for buying retiring owners' routes: 63 of the 122 Illinois-addressed licensed distributors have 2 or fewer licensed employees (A), and Pye-Barker made 22 acquisitions in H1 2026 (C). That path needs operating proof plus outside capital, so it is a weak $1k-to-cash-flow engine.

## Business model

Register an Illinois assumed name or LLC. Pass the open-book ICC/NAFED Portable Fire Extinguisher (FE) exam online. Bind $1M general liability plus workers' comp evidence, and get a written affirmative statement from a DOT-PHMSA RIN holder who will do hydrostatic tests for you. Then file the OSFM Class A distributor ($900) and Class 1 employee ($300) applications together. Once licensed, canvass small commercial sites in Champaign-Urbana-Savoy: restaurants, bars, shops, offices, churches, apartment common areas, and light industrial units. The visible state-mandated tag colour and punched month show when each site's annual service is due (Green = 2026, Blue = 2027). Offer annual NFPA 10 inspection and tagging at a flat per-unit price with no trip charge inside the route. Pull through 6-year maintenance, recharges, replacement units, signage and emergency-light checks. Subcontract hydro and recharge to the RIN holder until volume justifies a bench. Bill on site by card or net-15, and put every site on an anniversary-month route so each month's visits cluster geographically. After 12 months, add Class B / 2K kitchen-system service (semiannual) if a manufacturer will authorise you. Refer sprinkler and alarm work to licensed partners: sprinkler inspectors must be 21+, and alarm contractors need years of experience. Then use the operating record to buy small retiring-owner routes from the OSFM licensee list.

## Ideal customer profiles

| name | firmographics | pain | budget_evidence | source_ids |
|---|---|---|---|---|
| Independent restaurants and bars (downtown Champaign, Urbana, Campustown) | NAICS 7225/7224; Champaign County has 439 restaurants (188 full-service, 199 limited-service, 51 snack bars) + 62 bars (CBP 2023); 5-25 employees; owner-operator or GM decides; 3-8 extinguishers (ABC + Class K); ~50-60% likely have a hood suppression system (E) | Health/fire inspections and insurers check tags; Class K and hood systems add cost; owners want no-hassle, on-time, no-surprise invoices; small sites dislike trip charges | Mandatory annual maintenance (29 CFR 1910.157; NFPA 10 via 41 IAC 251.25). Typical spend $100-300/yr extinguishers + $300-600/yr if hood system serviced (E, unverified) | ["F02-S018", "F02-S017", "F02-S008", "F02-S022"] |
| Student-housing and apartment property managers | NAICS 5313; Champaign County has 46 property-manager establishments (531311 residential: 37; 531312 nonresidential: 9) and 234 real-estate establishments overall (CBP 2023). Firms such as Bankier, JSM, Royse+Brinkmeyer, Ramshaw, Green Street and MHM manage many buildings near UIUC, so one buyer controls 20-200 extinguishers (E). | Hallway/common-area extinguishers get discharged/stolen; must be tagged for city rental inspections and insurers; summer turnover window; want consolidated invoices and digital records per building | Recurring annual line item across portfolio; multi-site accounts lower CAC per unit (E). No price data verified | ["F02-S018", "F02-S035", "F02-S042"] |
| Small commercial/light-industrial and nonprofit sites (shops, auto repair, churches, daycares, breweries, warehouses) | Champaign County: 562 retail, 477 other-services (incl. 150 religious, 82 auto repair), 125 manufacturing, 342 construction establishments (CBP 2023); 2,075 of 4,237 establishments have <5 employees | Compliance with OSHA/fire code at lowest cost; often forget until fire inspector cites; want reminders | OSHA requires annual maintenance and records (A); spend small ($60-200/yr, E) | ["F02-S018", "F02-S017"] |

## Initial offer

'Champaign-Urbana Tag Day' annual service. Flat per-unit inspection and tag with no trip charge for 3+ units inside the C-U-Savoy route. Includes a free code-placement check, a photo report and an anniversary reminder. Six-year maintenance and recharges are fixed-price. Replacement units are priced against a printed retail benchmark. The customer signs a 12-month agreement with auto-renewal and can cancel anytime with 30 days' notice. Every account stays with the same technician.

## Pricing

**Our price:** Proposed (E, to be validated against collected invoices): $12/extinguisher annual inspection & tag; $0 trip charge for >=3 units in route, $35 below that; 6-year maintenance $35/unit; 5-lb ABC recharge $35; new 5-lb ABC installed $79; 6-L Class K installed $289; emergency/exit light annual 90-min test $8/fixture; hood system (after Class B) $195/semiannual inspection + links at cost+.

**Rationale:** No verified private Illinois per-unit price exists in public sources. Retail unit prices cap product markup ($46.99-$54.49 for 5-lb ABC; $209.99-$266.49 for 6-L Class K). D I Fire advertises 'no hidden fees (trip charges)', which makes trip charges a weak point for small sites. GSA ceiling labour rates are $37.65-$88.21 per hour. The founder must price at or below the incumbent invoice the prospect shows him.

### Competitor prices

| competitor | price | source_id | grade |
|---|---|---|---|
| D I Fire & Safety | 'No hidden fees (trip charges)' (no list prices published) | F02-S022 | C |
| Federal awardees (Access Fire Protection; Umpqua Valley Fire) | ~$45/unit/yr (monthly+annual, 1,281 units) and ~$112/unit/yr (monthly only, 300 units) - derived | F02-S039 | A/E |
| GSA MAS vendors, 'Fire Extinguisher Repairer' | $37.65-$88.21 per hour ceiling (19 contracts) | F02-S020 | A |
| Federal awards in Illinois (Danville VA, Marion VAMC, Lovell FHCC) | $21,675 for 5 yrs (Danville extinguishers + fixed systems); $23,646/yr (Marion); $69,600-$129,700/yr (Lovell) - unit counts undisclosed | F02-S021 | A |
| WebstaurantStore (retail substitute for replacement units) | 5-lb ABC $46.99-$112.49; 10-lb ABC $74.49-$92.99; 6-L Class K $209.99-$266.49 | F02-S034 | C |
| Team T21 working assumption (all incumbents) | $8-20/unit + $25-60 trip; recharge $25-60; new 5-lb $60-120 | F02-S041 | E |


## Market evidence

### Counts

| geo | metric | value | source_id | grade |
|---|---|---|---|---|
| Champaign County IL | Employer establishments (all industries) | 4237 | F02-S018 | A |
| Champaign County IL | Establishments with <5 employees | 2075 | F02-S018 | A |
| Champaign County IL | Restaurants & other eating places (NAICS 7225) | 439 | F02-S018 | A |
| Champaign County IL | Drinking places (NAICS 722410) | 62 | F02-S018 | A |
| Champaign County IL | Retail trade establishments (NAICS 44-45) | 562 | F02-S018 | A |
| Champaign County IL | Health care & social assistance establishments | 431 | F02-S018 | A |
| Champaign County IL | Religious organisations (NAICS 8131) | 150 | F02-S018 | A |
| Champaign County IL | Real estate establishments (NAICS 53) | 234 | F02-S018 | A |
| Champaign, Vermilion, Piatt, Ford, Douglas counties | Employer establishments | 6794 | F02-S018 | A |
| 11-county ring (core 5 + McLean, Macon, Coles, DeWitt, Moultrie, Iroquois) | Employer establishments | 14932 | F02-S018 | A |
| Sangamon County (Springfield) | Employer establishments | 4925 | F02-S018 | A |
| Peoria County | Employer establishments | 4168 | F02-S018 | A |
| Illinois | Active fire equipment distributor licences (OSFM, 12/3/2026) | 185 | F02-S013 | A |
| Illinois | Active fire equipment employee licences (approx.) | 850 | F02-S013 | A |
| Illinois-addressed licensed distributors | Firms with <=2 licensed employees (of ~122) | 63 | F02-S013 | A |
| Champaign County | Estimated annual extinguisher + kitchen-system service market ($) | 500,000-1,500,000 | F02-S018 | E |
| Cintas 'All Other' (mostly Fire Protection Services), US | FY2026 revenue ($M) | 1251 | F02-S032 | A |

**Notes:** Market estimate logic (E): about 2,500-3,400 Champaign County sites need annual extinguisher service (60-80% of employer establishments, plus public and nonprofit sites not counted in CBP). At $150-300 per site per year plus about 260 hood systems at $400-600 a year, the county is worth about $0.5-1.5M a year. A second cross-check gives a similar answer: about 15-20k extinguishers in the county at about $25 per unit per year all-in. Capturing 10-20% of the county is about $50-300k of revenue. Several sources of demand are captive: UIUC, the County (Champaign County Physical Plant holds its own Class A licence) and large chains on national contracts. Supply is ample. Firms addressed in Urbana, Champaign and Paxton hold about 13 licensed employee licences (including the County's in-house tech), plus 5 at D I Fire's Danville licence, and DI Fire, Getz, Cintas and Koorsen all serve the area.


## Competitors

| name | pricing | positioning | weakness | source_id |
|---|---|---|---|---|
| Illini Fire Equipment Co. (Urbana) | Not published (U) | Local incumbent; OSFM Class A/B; 7 licensed employees (largest C-U-based extinguisher firm on list) | No website found by this analyst (weak digital presence, E); reviews not accessible (U) | F02-S013 |
| D I Fire & Safety (Danville; Bloomington; Kankakee) - affiliated with Depke Gases & Welding Supplies | 'No hidden fees (trip charges)'; no list prices | Since 1989; Ansul Authorized Distributor; extinguishers, kitchen systems, exit/emergency lighting, training; service area explicitly includes Champaign County | Based ~35 miles away; small-account responsiveness unknown (U) | F02-S022 |
| Getz Fire Equipment Co. (Peoria HQ; Champaign branch on Hundman) | Not published; 2%/month late interest in 2026 T&Cs | Since 1957; full-service (extinguishers, restaurant systems, alarm, sprinkler, special hazards, hood cleaning); 16 licensed employees on OSFM list | Broad portfolio may underweight tiny accounts (E); T&Cs heavily disclaim liability | F02-S023 |
| Cintas Fire Protection (licences in Lombard, Carbondale, Cape Girardeau MO, Hazelwood MO) | Not published | Bundled with uniform/first-aid routes; >95% of Cintas revenue is route servicing; fire-heavy 'All Other' segment op margin 15.3% | National account processes; bundling sales push (E); review data inaccessible (U) | F02-S032 |
| Twin Lakes Fire Service (Urbana) | Not published | Union sprinkler/fire-protection installer & inspector; A/B licence, 2 employees | Sprinkler focus - potential referral partner rather than extinguisher rival | F02-S025 |
| Shambaugh & Son (Champaign branch) | Not published | Mechanical/fire-protection contractor with A/B/C licence, 2 licensed employees in Champaign | Project/engineered-system focus (E) | F02-S013 |
| Koorsen Fire & Security (Indianapolis licence; nearest branches Lafayette/Terre Haute IN) | Not published | Large Midwest family-owned fire & security firm; 11 licensed employees on IL list | No Illinois branch - travel time to C-U (E) | F02-S033 |
| Pye-Barker Fire & Safety (PE-backed consolidator) | Not published | ~248 locations, 9,000+ staff, 22 acquisitions in H1 2026; IL branches only Frankfort & Monee | No central-IL branch today - but it is the likely buyer of local routes (exit) and could enter by acquiring Illini/DI/Getz | F02-S028 |
| APi Group / Johnson Controls (East Peoria licences) | Not published | Inspection-first strategy; large/national accounts | Not focused on 3-extinguisher sites (E) | F02-S030 |
| Champaign County Physical Plant (in-house Class A licence) | n/a | Public owner self-performs | Removes County buildings from the addressable market | F02-S013 |

## Customer acquisition

### Channels ranked

| channel | why | cost_per_month | expected_conversion | grade |
|---|---|---|---|---|
| Walk-in canvass of clustered streets (downtown Champaign, Campustown, downtown Urbana, N Prospect, Savoy), reading tag colour/month and vendor in public areas, 5-question discovery, leave a one-page 'free compliance check' sheet | Incumbents' tags show exactly when service is due; small owners decide on the spot; costs only time | 60 | 5-8% of doors to signed account within 60 days (E); 20-30% agree to show last invoice (E) | E |
| Property-manager outreach (email + visit to leasing office) for portfolio accounts | One decision-maker = 20-200 units; summer turnover fits student calendar | 20 | 1 in 8 managers agrees to a pilot building within 90 days (E) | E |
| Referral partners: hood cleaners, HVAC/kitchen-equipment techs, insurance agents, sprinkler firms (Twin Lakes) needing an extinguisher sub | Insurance and fire-inspection deficiency lists drive urgent work; partners see needs first | 0 | 1-3 referred sites/month after 6 months (E) | E |
| Public quotes (park districts, Village of Savoy, forest preserve) - small-purchase quotes | Price discovery + credibility reference; public bids are transparent | 0 | Low early (<10%); bid tabs reveal incumbent prices (E) | E |
| Google Business Profile + simple website + 'tag due this month' postcards | Inbound for 'fire extinguisher inspection Champaign' searches; cheap | 40 | 1-2 leads/month after 6 months (E) | E |
| Chamber of Commerce membership/events | Local trust signal for a 19-year-old | 40 | Unknown (U) | U |

### Funnel

**Touches per week:** 25-40 door visits in term (7 h); 80-120 in summer

**Reply or connect rate:** 60-70% of doors reach someone; 30-40% reach the decision-maker (E)

**Meeting rate:** 15-25% of decision-maker contacts give a 5-minute discovery incl. tag/vendor/price (E)

**Close rate:** 25-35% of discoveries when tag is due within 60 days and price beats invoice (E)

**Cycle days:** 0-30 for small sites (due-month driven); 30-120 for property managers/public

**Grade:** E

**Notes:** No local conversion data exists in public sources. Incumbents acquire customers through walk-in/route sales, quote requests, bundling (Cintas), inspection-first cross-sell (APi), and buying routes (Pye-Barker: >100 acquisitions in 2 years). Canvassing 100 doors in the $1k test calibrates every number above.



## Regulatory assessment

| requirement | authority_or_statute | founder_can_do_at_19 | cost_usd | source_id |
|---|---|---|---|---|
| Fire equipment distributor licence (Class A) - required for any person/business that services, inspects, recharges, installs or tags extinguishers; separate licence per business location; no advertising as a distributor before licensed | 225 ILCS 217 (Fire Equipment Distributor and Employee Regulation Act of 2011); 41 Ill. Adm. Code 251.220 | yes | 900 | F02-S002 |
| Fire equipment employee licence (Class 1), age >=18, application filed by the distributor, photo, ID card carried on the job | 41 Ill. Adm. Code 251.230; OSFM employee application | yes | 300 | F02-S003 |
| ICC/NAFED Certified Portable Fire Extinguisher Technician (FE) certificate: open-book, 100 Q, 2 h, online proctored; renew every 3 yrs with 100 EECs | 41 Ill. Adm. Code 251.230(f)(3)(D); NAFED/ICC | yes | 250 | F02-S015 |
| $1,000,000 financial responsibility (general liability incl. completed operations recommended) | 41 Ill. Adm. Code 251.220(e)(1)(D) | yes | 4000 | F02-S002 |
| Evidence of compliance with Illinois Workers' Compensation Act (how a no-employee sole proprietor satisfies OSFM is unverified - U) | 820 ILCS 305; 41 Ill. Adm. Code 251.220(e)(1)(E) | needs partner | 800 | F02-S011 |
| USDOT PHMSA Requalifier Identification Number (RIN) for hydrostatic testing/visual cylinder requalification, OR affirmative statement from a RIN holder who will do it for you | 41 Ill. Adm. Code 251.220(e)(1)(F); 49 CFR Part 180 | needs partner | 0 | F02-S002 |
| Tagging rules: state-specified tag size, wording, punched month/year, annual colour (2027 = Blue), licensed employee only; trainees cannot tag | 41 Ill. Adm. Code 251.40, 251.50, 251.30 | yes | 150 | F02-S006 |
| Service per NFPA 10 (2022 edition incorporated; 2026 edition on exam): annual maintenance, 6-year maintenance (stored-pressure dry chem), 12-year hydro (dry chem), 5-year hydro (CO2, water, wet chemical); OSHA monthly visual by employer | 41 Ill. Adm. Code 251.25, 251.90; 29 CFR 1910.157 | yes | 0 | F02-S017 |
| Kitchen (pre-engineered) suppression: Class B distributor + Class 2K employee + ICC/NAFED FK cert; manufacturer training/authorisation probably needed for parts and manuals (unverified) | 41 Ill. Adm. Code 251.100, 251.210, 251.250 | yes | 1800 | F02-S007 |
| Fire sprinkler inspection/testing: licensed sprinkler contractor ($3,000) employing a licensed inspector ($500) aged >=21 | 225 ILCS 317; 41 Ill. Adm. Code 109.40, 109.45, 109.150 | no | 3500 | F02-S036 |
| Fire/security alarm contracting: IDFPR private alarm contractor licence requires prior qualifying experience, exam, $1M GL | 225 ILCS 447; 68 Ill. Adm. Code 1240.100 | needs partner |  | F02-S037 |
| Sales/service occupation tax registration for extinguisher and parts sales | 35 ILCS 120, 35 ILCS 115 (IDOR) | yes | 0 | F02-S038 |
| Business registration: Illinois LLC or assumed-name certificate (County Clerk) - OSFM accepts either | 805 ILCS 405; 41 Ill. Adm. Code 251.220(e)(1)(B) | yes | 150 | F02-S011 |
| Hazmat transport of charged cylinders in a personal vehicle (materials-of-trade exception likely; not verified) | 49 CFR 173.6 (not fetched) | yes | 0 | F02-S015 |
| Penalties: up to $100 per technical, $500 per administrative, $1,000 per safety violation (e.g., unlicensed work, expired insurance) | 41 Ill. Adm. Code 251.300-251.310 | yes | 0 | F02-S009 |

## Operations and fulfilment

### Steps

| step | who | hours_per_unit | tools |
|---|---|---|---|
| Route planning: group sites by anniversary month and street cluster; book visits 2-3 weeks ahead | Founder (later office admin) | 0.1 | Inspection/route software or spreadsheet + Google Maps |
| Annual inspection & maintenance per NFPA 10 (weigh/gauge, pin & seal, hose/nozzle, mounting, signage, placement/travel distance), punch & hang Illinois tag, photo record | Licensed Class 1 technician (founder) | 0.1 | Scale, tag punch, seals/pins, O-rings, collar tags, phone app |
| Site visit overhead (drive, check-in, walk building, paperwork, payment) | Technician | 0.5 | Vehicle, card reader |
| Swap units due for 6-yr maintenance/hydro/recharge with loaners; take to RIN-holder subcontractor; return | Technician + RIN partner | 0.4 | Loaner pool (8-15 units), cylinder transport rack |
| Sell & install replacement units/signage/cabinets | Technician | 0.25 | Small stock of 5-lb/10-lb ABC, Class K, brackets |
| Invoice, collect, reminders, records retention (OSHA record for 1 yr) | Founder | 0.1 | Invoicing software |
| Canvass/sell new sites | Founder | 3.0 | Leave-behind sheet, intent/agreement form, CRM |
| Licence/insurance/cert maintenance (3-yr renewals; 100 EECs; insurance certificates to OSFM before expiry) | Founder | 0.0 | Calendar |

### Tools

| tool | price | purpose |
|---|---|---|
| ICC/NAFED FE exam | ~$200-260 (E; ICC fee page not readable) | Required Class 1 credential |
| NAFED NFPA 10 prep course (optional) | $350 non-member | Exam prep + EECs |
| OSFM Class A + Class 1 licences | $900 + $300 per 3 yrs | Legal to inspect/tag |
| $1M GL + workers' comp evidence | ~$3,000-8,000/yr (E; no quotes obtained) | Licence condition |
| Illinois-format certification tags & hydro/6-yr labels | ~$100-200 per 500 (E) | Tagging |
| Hand tools, platform scale, tag punch, seals, O-rings, valve stem tools | ~$600-1,200 (E) | Inspection & minor maintenance |
| Loaner/replacement extinguishers | $47-$112 each for 5-lb ABC retail (C); wholesale lower (U) | Swap-outs and sales |
| Vehicle (founder's own car/SUV initially; used cargo van later) | $0 initial; van $15-30k used (E) | Transport |
| Inspection/route software | $0-150/month (E, unverified) | Scheduling, digital reports, reminders |
| Recharge & 6-yr maintenance bench (later) | $5-15k (E) | Bring recharge in-house when volume justifies |


## Unit economics

**Price per unit:** Per site per year (base): ~$180 recurring (5 units x ~$12 + pull-through) + ~$60 first-visit catch-up (E)

**Variable cost per unit:** ~30% of revenue (~$54/site/yr): tags, seals, subcontracted hydro/recharge, product COGS, fuel, card fees (E)

**Gross margin pct:** 70

**Cac:** ~$35 cash + ~3-5 founder hours per won site (E)

**Ltv:** ~$126/yr contribution x ~7.4-yr expected life at 1.2%/month churn ~ $930 undiscounted contribution (E); falls to ~$300 if a $6.3k/month tech+van does the work

**Payback months:** Cash CAC ~3 months; including founder time at $20/h ~9-12 months (E)

**Grade:** E

**Notes:** Founder-delivered sites contribute about $9.75 per site per month after variable costs and 5% admin. A $950 per month fixed base (insurance, licences, vehicle, software) needs about 100 sites just to break even. Sites served by a hired tech plus van ($6,300 per month for about 1,000 sites) contribute only about $4.20 per site per month at $180 per site per year. Extinguisher-only routes are thin unless revenue per site rises through kitchen systems, emergency lights and product sales; Cintas's fire-heavy segment earns 47.6% gross margin including labour. Monthly owner profit (SDE) of $1k / $5k / $10k / $25k / $50k needs roughly 200 / 890 (1 tech) / 2,100 (2 techs) / 5,600 (6 techs) / 11,000+ sites at base pricing. Champaign County probably has only 2,500-3,400 serviceable sites (E), so anything above about $10k a month requires kitchen-system revenue, multi-county routes or acquisitions.


## Decision-critical numbers re-verified

| claim | team_value | verified_value | changed | source_id | grade |
|---|---|---|---|---|---|
| Governing statute | 225 ILCS 218 (task brief) | 225 ILCS 217 Fire Equipment Distributor and Employee Regulation Act of 2011; rules 41 IAC 251 | True | F02-S010 | A |
| Employee licence age and fee | Age >=18, $300/3 yrs | Confirmed: age >=18; $300 per class per 3 yrs; filed by employing distributor | False | F02-S003 | A |
| Distributor licence conditions and fee | Class A $900/3 yrs, $1M liability, workers' comp, RIN or RIN-holder statement | Confirmed; plus Illinois entity or assumed-name compliance, separate licence per location, automatic suspension if conditions lapse, new licence on >=51% equity transfer | False | F02-S002 | A |
| Certification difficulty | ICC or NAFED portable certification (details unverified) | Open-book, 100 Q, 2 h, online proctored via ICC PRONTO, pass 75 scaled; no experience prerequisite; 3-yr validity, 100 EECs to renew; prep course $250/$350 | True | F02-S015 | B |
| Can a trainee/founder learn on the job before licence | Not addressed | Trainees allowed only under a licensed employee of a licensed distributor, max 1 yr, cannot tag - so founder must pass exam and license his own firm or work for an incumbent | True | F02-S005 | A |
| Hydrostatic intervals | 12-year hydro | 12 yr for dry chemical (mild steel/aluminium) and Halon; 5 yr for CO2, water, wet chemical/stainless (Class K); 6-yr maintenance for stored-pressure dry chem | True | F02-S017 | A |
| Private per-unit price | $8-20/unit + $25-60 trip (E) | Still unverified (U). New anchors: GSA ceiling $37.65-88.21/h (A); retail units $46.99+ (C); DI Fire 'no trip charges' (C) | False | F02-S020 | U |
| Startup capital | $6,000 | $5-9k (licences $1,200 A; exam ~$250 E; insurance U; tools/stock E) | True | F02-S004 | E |
| Local competition | 'hundreds of local distributors' statewide (no local count) | 185 active distributor licences statewide; ~13 licensed employees at firms in Urbana/Champaign/Paxton + DI Fire (Danville, 5) + Getz Champaign branch + Cintas/Koorsen; Pye-Barker has no central-IL branch | True | F02-S013 | A |
| Pye-Barker scale | ~248 locations, >100 acquisitions | ~248 locations, >100 acquisitions in last 2 years, 22 in H1 2026, 9,000+ staff | True | F02-S028 | C |
| Year-3 owner income (base) | $80,000 | Base model ~$1-2k SDE in year 3 (~$12k in year 5); optimistic ~$64k; pessimistic negative | True | F02-S018 | E |
| Time to first revenue | 4 months | 5 months base (exam + OSFM review/invoice + insurance); OSFM processing time unpublished (U) | True | F02-S011 | E |
| Exit multiple | 0.7-1.2x revenue / 3-5x SDE (E) | Small-route multiples still unverified (U); large comp Chubb 14.6x pre-synergy / 13.3x incl. synergies adj. EBITDA, 1.4x revenue (A) | False | F02-S031 | A/U |
| Kitchen-system add-on | Class B $1,500 + 2K; manufacturer authorisation unverified | Confirmed Class B $1,500, 2K $300, ICC/NAFED FK exam (80 Q); manufacturer authorisation still unverified; DI Fire is Ansul-authorised | False | F02-S007 | A |
| Sprinkler/alarm expansion via founder | 'via partners' | Sprinkler inspector licence requires age >=21; alarm contractor requires prior experience - partners only for years | True | F02-S036 | A |

## The 28 research questions

**1. What is sold.** What is sold: state-licensed annual NFPA 10 inspection and tagging of portable extinguishers, plus 6-year maintenance, recharge, hydro-test (via a RIN holder), replacement units, signage and emergency-light checks. Kitchen-suppression semiannual service comes later. Sprinkler and alarm work is referred to licensed partners.

**2. Who pays.** Who pays: owners and operators of commercial sites. Main groups are restaurants and bars (439 restaurants + 62 bars in Champaign County), property managers, retailers, churches, daycares, light industry and small public agencies (CBP 2023, A).

**3. Why they pay.** Why they pay: OSHA 29 CFR 1910.157 requires an annual maintenance check, 6-year maintenance and hydro tests (A). Illinois requires a licensed distributor and a state tag for any servicing (41 IAC 251, A). Champaign has adopted the 2021 IFC (A), fire inspectors check tags, and insurers require compliance.

**4. Problem solved.** Problem solved: compliance without hassle. Equipment works when needed, citations and insurance problems are avoided, and records are kept.

**5. Purchase frequency.** Purchase frequency: annual for each extinguisher. Kitchen systems are semiannual. Recharge, 6-year and hydro work is periodic, and replacement units are sold as needed.

**6. Competitors.** Competitors: Illini Fire Equipment (Urbana, 7 licensed techs), D I Fire & Safety (Danville/Bloomington, Ansul-authorised), Getz Fire Equipment (Champaign branch), Twin Lakes Fire Service, Shambaugh & Son, Cintas Fire Protection, Koorsen (Indiana), Johnson Controls/APi (East Peoria), and Pye-Barker (Chicago suburbs, active acquirer). Large public owners self-perform, e.g. Champaign County Physical Plant (A/C).

**7. How successful companies acquire customers.** How successful companies acquire customers: route sales and walk-ins that read competitor tags (E), quote requests, bundling (Cintas cross-sells to uniform and first-aid route customers, A), an inspection-first strategy that pulls through repair and installation work (APi 10-K, A), and buying routes (Pye-Barker: >100 acquisitions in 2 years, 22 in H1 2026, C).

**8. Actual market prices.** Actual market prices: no Illinois private per-unit price could be verified from public pages (U). Benchmarks found: GSA ceiling labour $37.65-$88.21 per hour (A); federal awards derive to ~$45-112 per unit per year including monthly checks (A/E); retail 5-lb ABC $46.99-$54.49 and 6-L Class K $209.99-$266.49 (C); DI Fire advertises no trip charges (C). The working assumption is $10-15 per unit plus $0-35 trip, giving ~$120-290 per site per year (E).

**9. Gross and net margins.** Margins: founder-delivered gross margin is ~60-78% (E). With a hired tech and van, gross margin is ~28-45% at base pricing (E), against Cintas's fire-heavy segment at 47.6% gross and 15.3% operating (A). Net SDE margin for a small owner-operated route is ~15-35% once it is past ~300 sites (E).

**10. Sales cycle.** Sales cycle: 0-30 days when a tag is due. Otherwise the sale waits for the anniversary month, so most wins land months later. Property managers and public agencies take 1-4 months (E).

**11. Licences/insurance.** Licences and insurance: OSFM Class A distributor ($900/3 yrs) and Class 1 employee ($300/3 yrs), age 18+, ICC/NAFED FE certification (open-book online exam), $1M liability, workers' comp evidence, and a RIN-holder statement (A). Kitchen work adds Class B ($1,500) plus 2K ($300) and FK certification. Sprinkler inspection is for ages 21+ only; alarm work requires experience (A).

**12. Difficulty of establishing credibility.** Difficulty of credibility: moderate. The state licence and tag are the main credential and the founder can hold them at 19. His youth and lack of references matter to property managers and public buyers. Small owners mainly care about price, reliability and showing up.

**13. Initial capital.** Initial capital: ~$5-9k to operate legally. Licences $1,200, exam ~$250 (E), first insurance down payment or premium $1-8k (U), tools and loaner stock ~$1.5-2.5k, tags and printing ~$300. The founder's own vehicle is assumed.

**14. Capital to scale.** Capital to scale: organically ~$40-80k (van, bench, first tech's runway, Class B). Through acquisitions, $100k-$1.5M per route depending on size; small-route multiples are unverified (U).

**15. What $1,000 validates.** What $1,000 validates: real local prices (collected invoices), tag-due distribution, switching intent at a stated price (signed conditional agreements), FE certification, insurance quotes, and whether a licensed distributor or RIN holder will partner or sub-license. It cannot validate paid service before licensure, because unlicensed work and advertising as a distributor are prohibited.

**16. What invalidates.** What invalidates it: <10 signed conditional agreements per 100 doors; incumbent invoices averaging <$8 per unit with no trip charge; insurance >$8k per year; no RIN holder willing to sign a statement; or the founder unable to sustain ~8 field hours a week during term.

**17. Founder hours.** Founder hours: ~7 h/week selling plus ~8 h/week delivering during term. That supports ~400 sites before a tech is needed, and summers allow surges.

**18. Can employees do it.** Can employees do it: yes. Any 18+ hire with the ICC/NAFED FE certificate can be licensed; trainees can work for up to 1 year under supervision but cannot tag (A). Champaign-Urbana maintenance wages average ~$26-30/h (BLS, A).

**19. Recurring?.** Recurring: yes. Annual mandated inspections, and APi says inspection revenue recurs on 'consistent renewal rates' (A). Churn comes from business closures and price switching (~10-20% a year, E).

**20. What stops replication.** What stops replication: very little. The licence is cheap and ~14-23 new distributor licences start each year (includes ownership changes, A). Defensibility comes only from route density, relationships and service quality.

**21. Operational risks.** Operational risks: liability if a serviced extinguisher fails; licence suspension if insurance or employee licence lapses (automatic suspension, A); hazmat handling; vehicle accidents; dependence on the founder as the only licensed tech.

**22. Likely bottleneck.** Likely bottleneck: founder hours in term-time for both selling and delivery, and the small local market (~$0.5-1.5M a year, E) shared with 5+ incumbents.

**23. What extra capital unlocks.** What extra capital unlocks: a van, recharge bench, Class B kitchen capability and a first tech (helps but mostly subsidises until ~1,000 sites). Above all it buys existing routes from retiring owners, where capital converts to EBITDA predictably IF licensed techs stay.

**24. Recession performance.** Recession performance: defensive. Inspections are legally required, and APi says inspection revenue is 'less cyclical' (A). Restaurant and retail closures raise churn and customers defer product purchases (E).

**25. Failure modes.** Failure modes: too few sites per hour of travel; underpricing to win; the founder's academic load; insurance cost or availability for a 19-year-old new contractor; incumbent retaliation on price; a kitchen-system manufacturer refusing authorisation; lapsed licence or insurance.

**26. Exit.** Exit: sale to a strategic or local buyer (Pye-Barker, APi, Cintas, Getz, DI Fire, Illini). Large-cap comp: APi paid ~13.3x LTM adjusted EBITDA incl. synergies (14.6x pre-synergy) for Chubb (A). APi did 14 deals for $233M in 2025 (A). Pye-Barker bought a 2016-founded extinguisher firm (C). Small-route multiples are unverified; 2-4x SDE is an estimate (E).

**27. Skills built even if it fails.** Skills built even if it fails: licensed-trade operations, NFPA code literacy, route-density economics, B2B field selling, pricing, insurance and compliance management, and a map of acquisition targets.

**28. Can it generate capital for a larger venture.** Can it generate capital for a larger venture: only modestly in organic form (base year-3 SDE ~$0-10k, optimistic ~$64k). It can become a capital engine only as an acquisition-led regional fire & life-safety platform, which needs outside capital and operating proof.

## The $1,000 validation challenge

### Spend items

| item | usd | why |
|---|---|---|
| ICC/NAFED Certified Portable Fire Extinguisher Technician (FE) exam (online proctored, open-book) | 250 | Mandatory credential. Passing it proves he can master NFPA 10, and it is reusable if he works for an incumbent instead. Fee is estimated (E); confirm on the ICC catalog before buying |
| NFPA 10 study: free read-only NFPA access plus the 49 CFR sections NAFED lists; no paid course unless a practice test is failed | 0 | Spend nothing unless needed; the NAFED prep course ($350) is a fallback |
| Printing: 200 one-page 'site compliance check' sheets with a conditional service agreement on the back, plus 100 leave-behinds | 70 | Instrument for collecting signed, priced commitments |
| Mileage/fuel for ~150 door visits and 3 trips to candidate RIN/partner firms | 120 | Field time is the real cost |
| Clipboard, tag-colour reference card, notebook | 20 | Record tag colour, punched month, vendor and unit counts |
| Unspent reserve held for OSFM licence fees if 'continue' triggers | 540 | Do not spend because budget exists; the $900 + $300 licences come only after demand is proven |

### Day1

- Read 41 IAC 251 and 29 CFR 1910.157 end to end, and book the FE exam about 4-5 weeks out.
- Build a 150-site walk list from prospects.csv plus the downtown Champaign, Campustown, downtown Urbana and N Prospect clusters (restaurants, bars, shops, apartment lobbies, churches).
- Draft the discovery sheet. It records: tag colour/year, punched month, vendor name on the tag, number and type of units, whether a hood system is present, the decision-maker, last invoice amount if shown, and satisfaction 1-5.
- Draft a conditional service agreement: 'Effective only once [Name] holds OSFM Class A/Class 1 licences; no service before then; price $X per unit, no trip charge for 3+ units; cancel anytime before first visit.' It must not claim to be a licensed distributor (41 IAC 251.220(a)).
- Set up a CRM sheet with columns for each field and a pipeline stage.

### Week1

- Walk 40-50 doors over 2 afternoons plus Saturday. Record only what is visible in public areas.
- Hold at least 12 decision-maker conversations and ask to see the last extinguisher invoice.
- Get 3-5 signed conditional agreements.
- Request 2-3 written GL/workers' comp quotes for a new fire-equipment contractor (future action, outside this read-only research).
- Identify 3 RIN-holding firms from the OSFM list (e.g., 51 Fire & Safety, C C Fire, Capital City) to ask later about a hydro/RIN statement or subcontract.

### Month1

- Visit 150 doors and hold 50+ decision-maker conversations.
- Collect at least 30 price points or invoices, to compute median $/unit and $/site and trip-charge prevalence.
- Get 20+ signed conditional agreements.
- Pass the FE exam.
- Obtain insurance quotes.
- Ask 3 licensed distributors whether they would (a) sign a RIN-holder statement or (b) pay a commission for referred accounts. This tests real paid demand before licensure; the legality of agent arrangements must be confirmed with OSFM (U).
- Make the decision gate.

### Day90

- If continue: form the LLC or assumed name, bind insurance, and file the OSFM distributor and employee applications together.
- On licensure, convert signed agreements into first paid visits; target at least 15 paid sites and $2,500+ collected.
- Track hours per site, revenue per site and pull-through.
- If pivot: either sign on as a licensed employee or trainee with an incumbent for the summer, or sell portfolio accounts as a commissioned agent for a licensed firm.
- If kill: stop. The FE certificate and price data remain useful.

**Continue if:** Day 30-45: >=25 signed conditional agreements from <=150 doors, covering >=150 extinguishers, at >=$10/unit or >=$120/site/yr. Median incumbent invoice >=$10/unit (or >=$110/site/yr including trip). FE exam passed. Insurance quote <=$6,000/yr. At least one RIN holder willing to sign. Then, within 90 days of licensure: >=15 paid sites and >=$2,500 collected.

**Pivot if:** 10-24 agreements per 150 doors, OR median incumbent price $8-10/unit, OR insurance $6-8k/yr. Pivot to property-manager portfolios only, or to a commissioned-agent or employee role with a licensed firm while gathering acquisition targets.

**Kill if:** <10 signed agreements per 100 doors; OR median incumbent invoice <$8/unit with no trip charge; OR insurance >$8,000/yr or unobtainable for a new 19-year-old contractor; OR no RIN holder or subcontractor available within 90 miles; OR FE exam failed twice.

**Why this tests real demand:** Before licensure he cannot legally perform or advertise service, so the test collects three things: (1) signed, priced, conditional service agreements tied to each site's tag-due month; (2) real incumbent invoices showing what customers pay today; (3) where OSFM permits it, actual paid orders routed through a licensed partner. A website, logo or LLC is never counted as evidence. Signed agreements must convert to paid first visits within 90 days of licensure, or the result is treated as failure.


## Proving backing-worthiness

**Smallest credible demonstration:** 12 months of licensed operation with: >=250 paying sites; >=85% renewal of first-anniversary sites; average >=$180/site/yr with pull-through; contribution margin >=60%; <=1.0 founder-hour per site-visit; clean OSFM record and insurance; cash-positive after his own costs. Plus a documented acquisition target from the OSFM licensee list, with seller financials and a non-binding LOI including seller financing.

**Accelerate vs subsidise:** $10k accelerates only the licensing step after validation. $50k mostly subsidises: a van and tech hired before ~1,000 sites lose money (model base: one tech at $6.3k/month serving 1,000 sites at $180/yr). From $100k, capital accelerates when it buys an existing tag book with retained licensed techs and verified renewals; acquisition is the proven industry playbook (Pye-Barker, APi). Capital should not fund organic canvassing hires: a $4.5k/month seller adding ~7 sites/month worth ~$180/yr each does not pay back.


## Recession behaviour

Defensive. Inspections are legally required (OSHA; 41 IAC 251), and APi describes inspection, service and monitoring revenue as 'less cyclical and reasonably recurring' (A). Downside comes from restaurant and retail closures (higher churn), deferral of replacement purchases and harder price shopping. Public and nonprofit customers pay slowly in budget crises. Expect a 5-15% revenue dip versus 20-40% for discretionary services (E).

## Failure modes

- Thin route density: too few units per stop and too much driving per $
- Underpricing to win accounts that incumbents then re-win with a discount
- Founder time collapses in exam weeks, organic chemistry and MCAT prep; service dates slip and accounts churn
- Insurance unavailable or >$8k/yr for a new 19-year-old contractor
- Licence auto-suspension if insurance or the employee licence lapses (41 IAC 251.220(g)); fines up to $1,000 per safety violation
- Liability event: a serviced extinguisher fails in a fire
- Kitchen-system manufacturers refuse to authorise a micro distributor, capping revenue per site
- First tech hire before density, causing a cash-flow cliff
- Consolidator (Pye-Barker/APi) buys a local incumbent and prices aggressively
- Acquisition stage: seller's licensed techs leave, customers churn after the owner exits, or the founder overpays

## Exit path

**Path:** Sell the tag book or company to a strategic buyer: Pye-Barker (22 acquisitions in H1 2026, bought a 2016-founded extinguisher firm), APi, Cintas, or a regional firm (Getz, DI Fire, Illini). Alternatively, use it as the base of a central-Illinois roll-up and exit later at a higher platform multiple.

### Comps

| deal_or_benchmark | multiple | source_id | grade |
|---|---|---|---|
| APi acquisition of Chubb fire & security (2021): EV $3.1B, TTM revenue ~$2.2B, adj. EBITDA ~$213M | 14.6x adj. EBITDA pre-synergy; ~13.3x incl. synergies (APi); 1.4x revenue | F02-S031 | A |
| APi 2025 bolt-ons: 14 acquisitions, $233M total consideration (~$16.6M average) | Not disclosed | F02-S030 | A |
| Pye-Barker: >100 acquisitions in 2 years incl. tiny extinguisher firms | Not disclosed | F02-S028 | C |
| Micro route (<$500k revenue) sale to strategic | 2-4x SDE / 0.5-1.0x revenue (E, unverified; business-for-sale sites blocked) | F02-S041 | E |


## Realistic ceiling

Organic, founder-run in Champaign-Urbana: ~$100-250k revenue and $30-80k SDE by years 4-6, mostly the founder's wage. Acquisition-led central-Illinois firm (5-15 techs, kitchen systems, emergency lighting): $1-3M revenue and $0.2-0.6M EBITDA. A $3M+ EBITDA regional platform only via buy-and-build with sprinkler/alarm licensed managers, competing with PE-backed consolidators for sellers.

## Pathway C (capital engine -> larger enterprise)

Phase 1 (years 0-2): a licensed micro route proves he can sell, deliver and retain at measured unit economics. Phase 2 (years 2-5): with backing, buy 1-3 retiring-owner routes. Candidates come from the OSFM list: 63 IL firms have <=2 licensed employees and 43 are downstate. Add kitchen systems and emergency lighting, and hire licensed managers for sprinkler (21+) and alarm. Phase 3: either sell to Pye-Barker/APi at a platform multiple or keep it as a cash-yielding services holding company. Its main value for a larger enterprise is a repeatable acquisition-and-integration playbook in regulated, recurring services, not organic cash.

## What would make this recommendation wrong

- Collected local invoices show $20+/unit plus trip charges ($300+/site/yr). Then organic economics roughly double.
- Property managers sign portfolio accounts (100+ units each) quickly. Then sites per sales hour jump 5-10x.
- An incumbent owner near retirement sells a route on mostly seller-financed terms to a 20-year-old with a 12-month track record. Then the acquisition path starts by year 2.
- Kitchen-system manufacturers authorise him easily. Then revenue per restaurant rises to $500+/yr.
- The founder leaves premed and works full-time. Then founder FTE rises from 0.3-0.5 to 1.0 and the optimistic case (~$64k SDE in year 3) becomes the base.
- Insurance for a new fire-equipment contractor is much cheaper than assumed (<$2k/yr).

## Launch kit

**Cold call script:** (In person, pre-licence version) 'Hi, I'm [Name], a UIUC student starting a local fire-extinguisher service. I'm getting my State Fire Marshal licence now and I'm not offering service yet, just learning what local businesses pay and need. Can I ask four quick questions? 1) Who services your extinguishers now? 2) When are they due? [check tag month and colour] 3) Roughly what did last year's visit cost, and is there a trip charge? 4) What would make you switch? If it helps, here is a no-obligation agreement: once I'm licensed, I'd do your annual service at $X per unit with no trip charge, and you can cancel anytime before the visit.' (Post-licence version) '...I'm the licensed technician; I can inspect and tag your units before they're due in [month] at $X each, no trip charge, with a photo report.'

### Cold emails

- Subject: Your extinguisher tags are due in [month]. Hi [Name], I run [Business], a locally licensed fire-extinguisher service in Champaign-Urbana (OSFM licence #[ ]). For buildings like [Property], I do the annual NFPA 10 inspection and Illinois tag at $[X]/unit with no trip charge, plus a photo report for each building. Could I quote your [N] buildings before the [month] due date? [Signature, physical address, opt-out line]
- Follow-up 1 (4 business days later): Hi [Name], a quick follow-up. If you can share last year's invoice, I'll show a line-by-line comparison, and if I can't beat it I'll tell you. [opt-out line]
- Follow-up 2 (10 days later): Hi [Name], last note from me. I'm scheduling the [area] route for [month]; units added by [date] get the in-route rate. Reply 'no' and I won't email again. [opt-out line]

**Linkedin message:** Hi [Name], I'm a UIUC student and OSFM-licensed fire-extinguisher technician building a service route in C-U. I'd value 10 minutes to learn how [Company] handles extinguisher and emergency-light compliance across its buildings. Happy to send a no-obligation comparison against your current invoice.

**Voicemail:** Hi, this is [Name] with [Business], the local licensed fire-extinguisher service. I'm routing [street/area] in [month] and can inspect and tag your units with no trip charge. Call or text [business number]. Again, [Name], [number].

### Discovery questions

- Who services your extinguishers today, and how long have you used them?
- When are your tags due? (check colour and punched month)
- How many units of each type, and do you have a hood suppression system?
- What did you pay last time, and was there a trip charge?
- Have you ever been cited by a fire inspector or insurer?
- Who else needs to approve a vendor change?
- What would make you switch: price, reliability, reporting, response time?
- Do you own or manage other locations?

### Objections

| objection | response |
|---|---|
| We've used the same company for years. | Totally fair. I only ask to see the invoice. If I can't save you money or improve something, I'll leave you alone, and you can try me for one year and cancel anytime. |
| You're a student. Are you even licensed? | Yes. Here is my State Fire Marshal ID card and distributor licence number, and every tag carries my licence numbers. I also carry $1M liability insurance; here's the certificate. |
| It's only $50, why bother switching? | No reason to switch for nothing. I'd do it at no trip charge, send a photo report and remind you a month ahead. If that isn't worth it, keep your vendor. |
| Cintas does it with our uniforms. | Makes sense to bundle. I can price just the extinguishers against your Cintas line item, and you keep everything else the same. |
| Send me something in writing. | Here's a one-page quote with per-unit pricing, what's included and cancellation terms. I'll check back the week before your due date. |

**Proposal outline:** 1) Site list and unit inventory (type, size, location, due month). 2) Scope per NFPA 10: annual inspection, tagging and labels, 6-year/hydro schedule. 3) Prices per unit, add-ons and replacement unit prices. 4) Schedule (anniversary month) and reporting (photo report, deficiency list). 5) Licences and insurance (OSFM numbers, COI). 6) Terms: 12-month auto-renew, 30-day cancellation, payment net-15 or card on site, liability language modelled on industry T&Cs. 7) Signature.

### Suppliers or partners

| name | role | source_id |
|---|---|---|
| ICC/NAFED (FE certification) | Exam and credential | F02-S015 |
| Illinois Office of the State Fire Marshal | Licensing, tag rules, licensee list | F02-S010 |
| 51 Fire & Safety Corp. (Paxton) | Candidate RIN-holder/hydro subcontractor or route-acquisition target (not contacted) | F02-S013 |
| C C Fire Equipment Co. (Decatur) | Candidate subcontractor or acquisition target (not contacted) | F02-S013 |
| Capital City Fire Extinguisher Svc Co. (Springfield) | Candidate acquisition target (not contacted) | F02-S013 |
| Twin Lakes Fire Service (Urbana) | Sprinkler/inspection referral partner | F02-S025 |
| WebstaurantStore (retail price benchmark for units) | Price ceiling reference; wholesale distributors not verified (U) | F02-S034 |
| Champaign County Chamber of Commerce | Local credibility/networking | F02-S040 |

### Software stack

| tool | price | purpose |
|---|---|---|
| Google Sheets CRM + route sheet | $0 | Pipeline, due-month calendar |
| Field-service/inspection app (e.g., a fire-inspection SaaS or general FSM tool) | $0-150/month (E, unverified) | Digital reports, scheduling, invoices |
| Card reader + invoicing | ~2.6-3% per transaction (E) | Collect on site |
| Google Business Profile | $0 | Inbound search |

**Student weekly schedule:** Term (15 h): Tue and Thu 1-5 pm field visits or canvassing (8 h); Sat 9 am-12 pm canvass the next due-month cluster (3 h); Sun 1 h route planning and invoicing; 3 h across weekday evenings for quotes, property-manager emails and records. Exam weeks: service only, no canvassing. Summer: 30-40 h/week for property-manager turnovers and catch-up.

### Weekly metrics

| metric | target |
|---|---|
| Doors visited | 30 (term) / 90 (summer) |
| Decision-maker conversations | 10 |
| Invoices or price points collected (validation phase) | 5 |
| Signed agreements or new sites | 2-3 |
| Site-visits completed (post-licence) | 8-12 |
| Average revenue per site | >=$180/yr |
| Field hours per site-visit | <=1.0 |
| Receivables >30 days | <10% of AR |
| First-anniversary renewal rate | >=85% |

### First 10 actions

- Read 41 IAC 251, the OSFM application forms and the 29 CFR 1910.157 hydro table.
- Book the ICC/NAFED FE exam and study NFPA 10 (2026) open-book.
- Build the 150-door walk list and discovery sheet.
- Draft the conditional agreement with careful 'not yet licensed' wording.
- Walk 50 doors in week 1 and log tags, vendors and prices.
- Get 3 insurance quotes for a new Illinois fire-equipment distributor (GL $1M + WC).
- Identify a RIN holder and ask for an affirmative statement (after the read-only phase).
- Ask OSFM whether a commissioned sales agent for a licensed distributor is permitted.
- Hold the day-30/45 decision gate against the numeric thresholds.
- If continue: register the business, bind insurance, and file distributor and employee applications together.

