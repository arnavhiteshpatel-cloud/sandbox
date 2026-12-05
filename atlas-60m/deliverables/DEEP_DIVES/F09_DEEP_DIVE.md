# F09: Small-commercial janitorial in Champaign-Urbana (offices, dental/medical/vet, small retail, churches) with storefront window/pressure-wash add-ons (T06-001 + T06-003)

_Compiled by the coordinator from the deep-dive analyst's structured output (deep_dive.json) because analysts could not write prose files in this environment. Grades: A primary, B association/research, C press/company, D forum/listing, E estimate, U unknown. Source ids refer to research/deep_dives/F09/sources.jsonl and deliverable 14._

## Analyst's summary (verbatim hand-back)

**F09 — Small-commercial janitorial in Champaign-Urbana (T06-001 + T06-003): Stage-4 deep dive**

**Verdict: WEAKENED compared with the team's view.** It is still a cheap, fast, real-demand test, and local demand and prices hold up better than the team showed. But the team's model (subcontract, then W-2), its view of the competition, and its year-3 income do not survive checking. Think of it as a $5–20k-a-year operating apprenticeship in years 1–3 while he is premed. The blind estimate of $45–50k a year only arrives around years 5–6 in the base case. It is not a $60M vehicle on its own.

**Files written to /home/user/sandbox/atlas-60m/research/deep_dives/F09/**
- `deep_dive.json`: every schema key filled, including all 28 answers, 13 verified-number rows and the full launch kit.
- `model_spec.json`: all 43 required parameters with p/b/o, the capital ladder and milestones. I ran it through tools/build_model.py and it builds.
- `sources.jsonl`: 39 sources (F09-S001…S039). Failed fetches are logged as grade U.
- `prospects.csv`: 37 real C-U organisations from public directory data. Each website was fetched and its title checked on 2026-12-05. I dropped hijacked or unreachable domains.

**Method and limits.** The Census CBP API now needs a key, so I used the CBP and Nonemployer flat files instead.
- **Worked:** USAspending API (federal janitorial awards in Champaign County), IDES, IDOL and City of Champaign pages, eCFR, SEC EDGAR (ABM 10-K and XBRL data), Thumbtack, YP directories, Insureon, competitor websites.
- **Blocked or failed:** state FDD databases (MN CARDS 403, WI DFI 403, CA DFPI 502), so no franchise Item 19s. Also ILGA statutes (503), BLS OEWS metro data (403, API quota used up), BizBuySell/BizQuest, chamber/BBB/Manta, Urbana's city site, the Champaign County site, OSM Overpass, the HHS HIPAA FAQ, and Illinois SOS fees.
- I contacted no one, bought nothing and submitted no forms.

**What changed versus the team (the decision-critical numbers)**
1. **Local price: now grade A, not estimates.** Federal awards for small Champaign-Urbana sites:
   - Army recruiting station, Urbana: $11,850 a year (about $988/month) for 2025–26, with 14 bids. The winner is based in Miami, FL.
   - Same site, 2021–25: about $1,209/month.
   - USDA Champaign County office: $650/month in 2015–16 (Upkeep Maintenance).
   - FAA control tower at Champaign airport (Savoy): $2,750/month (McGuire Janitorial).
   - USGS, Urbana: about $3,300/month.
   - Thumbtack's Champaign pages show $25–$90/hour and about $200 per office visit (grade C).
   - Base case: $700/month per account (D/E). The team's $450–1,200 range is confirmed.
2. **Misclassification is a bigger problem than the team found.** IDES applies the A-B-C test to all work, not just construction. Penalties include 24% interest on unpaid contributions, and knowingly failing to carry workers' comp is a Class 4 felony (A). The team's plan to use individual "subcontractor" cleaners first and convert to W-2 later is fragile. The business should be W-2 from day one, with only genuine multi-client firms as subcontractors.
3. **A licence the team missed.** Champaign has no general business licence (A). But its commercial-solicitor definition covers selling "from building to building… for services to be furnished in the future": $25 application + $200 a year + a $1,000 bond (A). Whether that covers B2B walk-ins is unclear; ask the City Clerk or buy the licence. Urbana's rules could not be read (U).
4. **Competitors.** Of the four franchisors the team named, only Coverall claims Champaign coverage (C). Jan-Pro and Jani-King show Chicago-area regions only; Vanguard's nearest are Chicago and Indianapolis. Anago's location list was not parsed (U). The real incumbent is RamClean: W-2 crews, GPS-tracked inspections, backup crews, an office at 2513 W Springfield. Others include Precision Maintenance (since 1978), ServiceMaster CU, Illini Janitorial, McGuire, Upkeep and ESS Clean. Census counts for Champaign County (A):
   - 40 janitorial firms with employees (779 employees; payroll works out to $32.1k per employee), 2023.
   - 372 one-person janitorial businesses, averaging about $18k in receipts, 2022.
5. **Owner income.** Charging the premed schedule honestly (0.3 of a full-time seller in year 1, 0.45 later), the base model gives:

| Year | Revenue | Owner earnings (SDE) | Accounts at year end |
|---|---|---|---|
| 1 | $28k | $5k | 7 |
| 2 | $109k | $20k | 17 |
| 3 | $189k | $9k | 24 |
| 5 | $509k | $40k | 62 |
| 10 | $1.6M | $188k | 150 |

   Year 3 dips because a salaried ops lead is hired at 15 accounts, and year 4 turns negative when the first sales rep is added. The team had $70k in year 3. The base case needs about $80k of outside working capital at its trough.

**Confirmed unchanged:** Illinois minimum wage is $15 (A). Insureon's medians (updated 2026-10-12, C) are general liability $59/month, janitorial bond $9/month and workers' comp $114/month; workers' comp grows with payroll. ABM's gross margin is 12.3%, labour is 68% of revenue, and its contracts are cancellable on 30–90 days' notice with "high retention" (A).

**New figures:**
- 2026 unemployment-insurance tax for a new employer in this industry: 3.45% on the first $14,250 per employee (A).
- Illinois paid leave: 1 hour per 40 worked, up to 40 hours a year (A).
- OSHA bloodborne-pathogens rules apply to clinic cleaning: an exposure plan and offering the hepatitis B vaccine (A).
- Recession: ABM revenue fell 3.9% from FY2008 to FY2009, and 13.6% from Q1 to Q3 of FY2020 (A).

**The 5 numbers that matter most**
1. Price: about $700/month per account, about $38–42 per labour-hour billed. Local federal sites run $650–$1,209/month (A); private small-office prices are unverified (E).
2. Gross margin with W-2 staff: about 40%. Cleaner at $16.50/hour plus about 17% payroll costs (Social Security/Medicare, unemployment tax at 3.45%, paid leave about 2.5%, workers' comp estimated at 3–5%) is about $19.30/hour loaded, plus travel and supplies (E, built from A-grade inputs). Subcontracted: about 25–27% (E).
3. Monthly churn: 2.5% base. No verified small-janitorial figure exists (E/U); ABM only says "high retention".
4. Selling rate: about 2.5 new accounts per full-time-seller month. At his 0.3 of full time, that is about 0.75 a month in year 1 (E). This is the binding constraint.
5. Market: 1,910 Champaign County establishments with 5–49 employees, including 62 dentists, 28 vets, 97 other health practitioners and 150 churches (A). My estimate is about 250–350 small accounts already buying cleaning from a vendor, worth about $2–2.5M a year (E).

**Unit economics.** A 2,500 sq ft dental office cleaned 3 times a week (about 19.5 labour hours a month) at $750/month costs about $470 in variable cost. That leaves about $280/month after admin. At 2.5% churn, each account is worth about $11k of contribution over its life. Cash acquisition cost is about $200 plus 8–10 founder hours.

Accounts needed for monthly owner profit:

| Monthly owner profit | Accounts needed |
|---|---|
| $1k | 5–6 |
| $5k | about 38–40 (one ops lead) |
| $10k | about 60–65 |
| $25k | about 140 (more than the realistic Champaign-Urbana share) |
| $50k | about 270 (needs more than one city) |

**$1,000 validation test (about $1,000 if every conditional item is needed; nothing spent before a demand signal)**
- **Spend:**
  - General liability, first month: $100 (bind only when the first walkthrough is booked).
  - Janitorial bond: $60.
  - Solicitor licence plus bond premium: $300, only if the City Clerk says walk-ins need it.
  - Printing: $80.
  - Supplies kit: $250, only after the first signature; he cleans account #1 himself to learn true hours.
  - Assumed name or LLC: $150, only after the first signature (fee not verified).
  - Mileage: $60.
- **Funnel per week (E):** 60 touches (40 calls, 20 appointment visits), about 15 conversations with decision-makers, 1.5 walkthroughs, about 0.45 signed. Start from the 37 prospects in prospects.csv.
- **Continue at day 90:** at least 3 signed recurring agreements, at least $1,500 monthly recurring revenue, at least 2 invoices paid on time, at least 35% realised gross margin with W-2 labour, at least 25% walkthrough-to-close, and actual hours within 20% of the quote.
- **Pivot:** 1–2 agreements, or $500–1,499 a month, or only under $35 per labour-hour accepted. Options: the storefront window and pressure-wash route (T06-003), property-manager common areas and move-outs, or local subcontracting for out-of-state federal contract winners.
- **Kill:** any of the following:
  - no agreement after at least 250 decision-maker contacts and at least 10 walkthroughs;
  - accepted prices that imply under 25% gross margin;
  - no W-2 cleaner hireable at $18/hour or less within 3 weeks of a signature;
  - call-out coverage that breaks his coursework.

**Backing.** The smallest credible demonstration is 12 months with at least 20 accounts and at least $14k monthly revenue, all W-2 staffed. It also needs at least 38% gross margin, churn of 2.5%/month or less measured over at least 6 months, receivables collected within 35 days, and the founder no longer cleaning.

| Amount | What it buys | Verdict |
|---|---|---|
| $10k | Payroll float | Accelerates (+~$6k EBITDA a year) |
| $50k | An ops lead hired early so he can sell | Accelerates (+~$20k a year), only after churn and close rate are measured |
| $100k | A retiring owner's book of accounts at 1.5–2.5x SDE, with a seller note and retention earn-out | Accelerates (+~$40k a year) |
| $500k–$1M | A Central Illinois roll-up | Accelerates (+$150–300k a year), only after one integration has kept at least 85% of accounts |
| $5M+ | — | Not useful yet |

Hired sellers or advertising before a proven close rate would subsidise, not accelerate.

**Exit and ceiling.** The only comparables are asking prices on BusinessBroker.net (D): about 0.26–0.83x revenue, roughly 1.3–3x the seller's cash flow. No closed-deal multiples could be reached. The realistic ceiling as an owner-run Champaign-Urbana firm is $0.5–1.2M revenue and $50–180k owner earnings. The optimistic case (founder full-time, multi-city, acquisitions) reaches $5–7M revenue and $1–1.9M owner earnings by years 7–10. $3M EBITDA is not credible from this start. The path to something larger is an acquisition platform for Central Illinois facility services, or a proven track record that earns the uncle's capital.

**Biggest risk:** founder time. A premed schedule (exams, MCAT) cannot reliably cover cleaner call-outs and keep up 60 touches a week. Close behind is the legal temptation to use individual "subs" to protect margin, which the Illinois A-B-C test punishes. Labour turnover and low barriers to entry cap pricing power.

**Still unverified (U):** franchise Item 19 economics, small-account churn, private (non-federal) Champaign-Urbana price points, review and complaint data on local competitors, Champaign MSA wage data (BLS blocked), Urbana licensing, the Illinois LLC and assumed-name fees, HHS's position on janitors as HIPAA business associates, and closed-deal acquisition multiples.

## Verdict vs team view

weakened

## Why

Demand and local price levels hold up better than the team showed. Federal awards for small Champaign-Urbana sites price at $650-$1,209 a month (grade A), and 1,910 county establishments have 5-49 employees. But four things weaken the team's case. (1) Illinois' ABC test (IDES, A) makes the planned 'subcontract to individual cleaners' phase legally fragile, so the business must be W-2 from day one (or use genuine multi-client firms). (2) Champaign's commercial-solicitor licence plausibly covers cold walk-ins ($225/yr + $1,000 bond, A), which the team missed. (3) Only Coverall of the four named franchisors claims Champaign coverage; the real incumbent is RamClean (W-2 crews, GPS inspections, backup crews), so 'unreliable incumbents' is not a given. (4) With the founder selling about 0.3 FTE in term, base-case owner earnings are about $5-20k a year in years 1-3, not $45-70k. It stays a cheap, fast, real-demand test and a management-skills engine. Its ceiling is low.

## Business model

Register an assumed name or LLC, buy $1M/$2M general liability and a janitorial bond (~$70/month), and register with IDES as an employer before the first hire. Sell month-to-month (30-day cancellable) evening cleaning agreements to owner-run offices of 1,000-6,000 sq ft in Champaign, Urbana and Savoy: dental, veterinary, optometry, chiropractic/PT, CPA/law/insurance offices, and churches. Price per site from a walkthrough. Estimate labour hours with production rates of about 1,500-2,500 sq ft per hour, then quote about $38-42 per labour-hour as a flat monthly fee (typically $450-$1,200). Bill an initial deep clean separately. Deliver with part-time W-2 cleaners (UIUC/Parkland students and local adults at $16-17.50/h), scheduled in 1.5-3 h evening shifts. The founder cleans the first account himself and inspects every site weekly with a written checklist and photo log. Use genuinely independent, insured, multi-client cleaning companies only for overflow or specialty work (floor strip/wax, carpet extraction, windows), and always under a written subcontract with COIs. Add storefront window cleaning and quarterly pressure washing as upsells to the same managers. Collect by ACH/card autopay. Hire a salaried ops lead at about 15 accounts.

## Ideal customer profiles

| name | firmographics | pain | budget_evidence | source_ids |
|---|---|---|---|---|
| Owner-run dental / veterinary / eye-care practice | Champaign County 2023: 62 dental offices, 28 veterinary, 9 optometry, 97 other health practitioners (CBP); typically 5-19 employees, 1,500-5,000 sq ft, single site, owner-dentist/DVM/OD decides with office manager. | Needs nightly or 3-5x/week cleaning of clinical-adjacent areas; patient-facing appearance; unreliable solo cleaners; wants documented checklists and staff who can handle sharps/biohazard boundaries (OSHA BBP). | Thumbtack Champaign: office clean average $200/visit; <=1,000 sq ft $120/visit (C). Local federal small sites $650-$1,209/month (A). Ambulatory health care payroll in county $689M/yr (CBP), so cleaning is a trivial share of costs. | ["F09-S001", "F09-S011", "F09-S014", "F09-S016", "F09-S018"] |
| Small professional office (CPA, law, insurance agency, financial adviser) | Champaign County 2023: 41 accounting, 61 law, 91 insurance agencies, 54 securities, 86 bank/credit-union branches; mostly <10 employees; 1,000-4,000 sq ft; office manager or partner decides. | 1-3x/week cleaning; tax-season peaks; often in multi-tenant buildings where the landlord may or may not provide janitorial (qualify first). | USDA Champaign County office paid $7,800/yr ($650/month) in 2015-16 (A); Army recruiting station Urbana $988/month in 2025-26 (A). | ["F09-S001", "F09-S016", "F09-S018"] |
| Churches and small property managers/landlords | 150 religious organisations in Champaign County (CBP 2023); 37 residential and 9 nonresidential property managers, 77 lessors of real estate. | Churches: weekly post-service clean on weekends, volunteer fatigue. Property managers: lobbies/hallways, vacant-suite turns, office space; one relationship can cover several sites. | No local price observed (U); buy on price, so expect lower $/hour (E). | ["F09-S001", "F09-S034"] |

## Initial offer

'Night-clean with proof.' A fixed monthly price for 1-5 visits per week, a written scope checklist per room, and a photo-verified visit log sent weekly. Also: a named supervisor who inspects weekly, a 24-hour make-good on any missed item, and a COI naming the client as additional insured. Month-to-month (30-day cancel), first month's deep clean at cost, and an optional storefront-glass and entrance pressure-wash add-on.

## Pricing

**Our price:** Quote $38-42 per estimated labour-hour, packaged as a monthly flat fee. Example: 2,500 sq ft dental office, 3x/week, ~1.5 h/visit = ~19.5 h/month -> $750/month. Small 1x/week office: $250-400/month. Initial deep clean $150-350. Storefront glass $25-60/visit as add-on (E).

**Rationale:** Loaded W-2 labour is ~$19.3/h ($16.50 + ~17% burden). At $38-42/h billed, gross margin is ~40% before supervision, inside the band the local federal awards imply, and below Thumbtack's one-off $35-90/h. Do not compete for 14-bidder federal RFQs on price; compete with owner-run clinics on reliability and proof.

### Competitor prices

| competitor | price | source_id | grade |
|---|---|---|---|
| Reliance Contractors Inc (Miami FL) - Army recruiting station IL073 Urbana, 12-month custodial | $11,850/yr (~$988/month), 14 offers received, 2025-26 | F09-S016 | A |
| Sanford Federal Inc - same site, 2021-2025 | $53,182 over ~44 months (~$1,209/month), 2 offers | F09-S017 | A |
| Upkeep Maintenance Service Inc (Urbana) - USDA Champaign County office | $7,800/yr (~$650/month), 2015-16 | F09-S018 | A |
| McGuire Janitorial (Champaign) - FAA CMI tower Savoy | $33,000/yr (~$2,750/month), 2016-17 | F09-S019 | A |
| Ada S. McKinley Community Services - USGS Urbana | ~$3,300/month (2020-25, AbilityOne-type) | F09-S020 | A |
| Thumbtack Champaign commercial cleaners (marketplace) | $25-$90/hour; office clean avg $200/visit; <=1,000 sq ft $120 | F09-S014 | C |
| Thumbtack national commercial cleaning | $161-$402 per clean; 2-3k sq ft $435, 4-5k sq ft $834 per one-off clean | F09-S013 | C |
| RamClean, Precision Maintenance, Coverall, ServiceMaster CU | not published (U) | F09-S023 | U |


## Market evidence

### Counts

| geo | metric | value | source_id | grade |
|---|---|---|---|---|
| Champaign County IL | All employer establishments 2023 | 4237 | F09-S001 | A |
| Champaign County IL | Establishments with 5-49 employees 2023 (823+628+459) | 1910 | F09-S001 | A |
| Champaign County IL | Offices of dentists (621210) 2023 | 62 | F09-S001 | A |
| Champaign County IL | Offices of physicians exc. mental health (621111) 2023 | 44 | F09-S001 | A |
| Champaign County IL | Offices of other health practitioners (6213) 2023 | 97 | F09-S001 | A |
| Champaign County IL | Veterinary services (541940) 2023 | 28 | F09-S001 | A |
| Champaign County IL | Professional, scientific & technical services (54) 2023 | 399 | F09-S001 | A |
| Champaign County IL | Finance & insurance (52) 2023 | 277 | F09-S001 | A |
| Champaign County IL | Religious organisations (813110) 2023 | 150 | F09-S001 | A |
| Champaign County IL | Retail trade (44-45) establishments 2023 | 562 | F09-S001 | A |
| Champaign County IL | Janitorial services employer establishments (561720) 2023 / employees | 40 / 779 (payroll $24.98M = $32.1k per employee) | F09-S001 | A |
| Champaign County IL | Janitorial nonemployer firms (56172) 2022 / receipts | 372 / $6.73M (avg ~$18k) | F09-S003 | A |
| Champaign County IL | Federal janitorial/custodial awards placed in county since 2012 | ~25 awards; small sites $650-$3,300/month | F09-S038 | A |
| USA | Janitors and building cleaners employed 2025 / openings per year | 2,432,600 / 321,800 | F09-S033 | A |

**Notes:** Reachable market estimate (E): about 600-900 county establishments fit the office/clinic/church ICP. Assume ~40% outsource cleaning to a vendor (the rest are in-house, landlord-provided or DIY) and a ~$600/month average. That gives roughly 250-350 vendor-served accounts worth ~$2-2.5M/year, already served by 40 employer janitorial firms and 372 nonemployers. Total local janitorial-employer payroll is ~$25M, but that includes large institutional work. A 10% share of the small-account segment is ~30 accounts, about $250k/year of revenue. Growth beyond ~60-80 accounts requires larger buildings, a second metro (Bloomington-Normal, Decatur, Danville) or acquisitions. Note: UIUC and Carle/Christie/OSF operate their own large facilities and are not the target.


## Competitors

| name | pricing | positioning | weakness | source_id |
|---|---|---|---|---|
| RamClean (Champaign office, 2513 W Springfield Ave) | not published (U) | Regional commercial janitorial; 'trained, uniformed, and bonded W2 employees', GPS-based management with scheduled inspections, mobile backup crews, ISSA-certified; also floor care, carpet, construction clean; serves C-U, Decatur, Danville, Mattoon. | Targets larger sites (malls, industrial). A 1x/week 1,500 sq ft clinic may be below their priority. Reviews not retrievable this session (U). | F09-S024 |
| Coverall of Illinois (franchise) | not published (U); FDD Item 19 not retrieved (state databases blocked) | Claims service in Champaign via franchise business owners; Core 4 process; health-focused. | Franchise model history: Awuah v. Coverall franchisee paid >$14k and typically grossed <$1,300/month; misclassification rulings. Quality depends on individual franchisee. | F09-S026 |
| Precision Maintenance (since 1978) | not published (U) | 2nd-generation family firm: residential windows + commercial janitorial across C-U. | Small family capacity; window-led. Possible acquisition target rather than threat (E). | F09-S025 |
| ServiceMaster Facility Services CU (franchise, 3611 N Staley Rd) | not published (U) | National brand, commercial janitorial. | Website not readable (JS); no data. | F09-S023 |
| Local owner-operators: Illini Janitorial, McGuire Janitorial, Upkeep Maintenance Service, ESS Clean, Simply Spotless, Magical Cleaning Services, Harris Janitorial & Pest | Upkeep: $650/month USDA office (2015-16); McGuire: $2,750/month FAA tower (2016) | Long-tenured local firms (YP shows 16-78 years in business for some); win federal small sites. | Little web presence and no proof-of-service reporting visible (E). Owner-age/succession risk is a possible acquisition source (U). | F09-S023 |
| 372 nonemployer cleaners in Champaign County | $25-$90/h on Thumbtack (C) | Solo cleaners, cash-priced, mostly residential. | No backup when sick; often no COI/bond. This is the team's 'unreliable incumbent' thesis (plausible, E). | F09-S003 |
| Out-of-state federal primes (Reliance Contractors, Sanford Federal, Bailey's Premier) | $988-$1,209/month for the Urbana recruiting station | Bid federal small-site RFQs nationwide, then subcontract locally (inferred, E). | Need a local sub. That is a channel for him, not just a competitor. | F09-S016 |
| Window Genie of Champaign; Excel Eco Clean; Clean Cut Painting & More (for T06-003 add-ons) | not published (U); Thumbtack Champaign window cleaning avg $165-180/job (C) | Franchise window/pressure-wash; soft-wash exterior for commercial/government buildings. | Residential-led; storefront maintenance routes are low-ticket for them (E). | F09-S036 |
| Jan-Pro, Jani-King, Vanguard, Anago | FDD fees not published on sites | No Central Illinois region pages found: Jan-Pro and Jani-King list Chicago-area regions only, Vanguard's nearest are Chicago and Indianapolis (S027-S029). Anago's location list was not parsed (U). | Not a present local force in C-U on available evidence. The team overstated them. | F09-S029 |

## Customer acquisition

### Channels ranked

| channel | why | cost_per_month | expected_conversion | grade |
|---|---|---|---|---|
| In-person visits to owner-run clinics/offices in clusters (S Neil St, Village Office Pl/Galen Dr, Windsor Rd, Philo Rd, downtown Urbana): leave a one-page scope + sample checklist and ask for a 15-minute walkthrough appointment | Decision-makers are on site; the trust gap of a 19-year-old shrinks face to face; incumbents historically sell this way (team T06-001). Clear with the City Clerk whether the commercial-solicitor licence applies (F09-S009). | 60 | ~1 walkthrough per 15-25 visits; 25-35% of walkthroughs close (E) | E |
| Phone calls to main business lines (office manager) to book walkthroughs, then a follow-up email with the checklist | Zero cost and avoids the solicitor-licence question; 37 verified prospects in prospects.csv to start. | 0 | 20-30% reach a decision-maker; ~10% of those book a walkthrough (E) | E |
| Property managers / office landlords (RDI Properties, CU Property Management, etc.) | One relationship gives several common areas, vacant-suite turns and tenant referrals. | 0 | slow, 1-3 months; trial jobs first (E) | E |
| Federal small-site work: subcontracting to out-of-state primes that win Champaign RFQs, later direct bids via SAM.gov | Public award data prove recurring demand and price (Urbana recruiting station $988/month, 14 offers; winner in Miami FL needs a local crew). | 0 | Low per bid (1/14 baseline); subcontract approaches to primes better (E) | A |
| Google Business Profile + reviews from first clients; referral credit (one month free cleaning of one visit) | Inbound over 6-12 months; cheap. | 0 | 0-1 lead/month in year 1 (E) | E |
| Storefront glass/pressure-wash add-on route (T06-003) as a door-opener to retail and restaurant managers | Same-day decisions, low ticket; builds relationships to sell janitorial. | 50 | 10-20% of storefront managers take a $25-60 trial (E) | E |
| Lead marketplaces (Thumbtack/Angi) | Mostly one-off and residential jobs; paid leads. | 0 | low for recurring commercial (E) | D |

### Funnel

**Touches per week:** 60

**Reply or connect rate:** 0.25

**Meeting rate:** 0.1

**Close rate:** 0.3

**Cycle days:** 21

**Grade:** E

**Notes:** Per term week: 60 touches (40 calls + 20 walk-ins), ~15 decision-maker conversations, ~1.5 walkthroughs, ~0.45 signed accounts. That is ~1.5-2 accounts/month during focused outreach and ~0.75/month as a year-1 average once supervision eats time. No verified close-rate benchmark exists for small janitorial; replace these numbers with his own data after 4 weeks.



## Regulatory assessment

| requirement | authority_or_statute | founder_can_do_at_19 | cost_usd | source_id |
|---|---|---|---|---|
| General business licence - City of Champaign | City of Champaign Business Portal: 'does NOT require a business license for most business types' | yes | 0 | F09-S008 |
| Commercial solicitor licence if canvassing door-to-door/building-to-building without invitation (applicability to B2B walk-ins ambiguous: ask the City Clerk in writing, or buy it) | City of Champaign Commercial Solicitor License ($25 application + $200/yr per solicitor + $1,000 bond) | yes | 300 | F09-S009 |
| City of Urbana licensing | City of Urbana (site moved to urbanail.gov; not readable) | yes |  | F09-S039 |
| Assumed business name filing (if operating under a trade name as sole proprietor) or LLC formation | Champaign County Clerk (Assumed Business Name Act) / Illinois Secretary of State (LLC Act); fees not verified this session | yes |  | F09-S039 |
| Register with IDES as employer (REG-UI-1) and pay UI contributions: 3.45% new-employer rate (admin support & waste mgmt) on first $14,250 per employee in 2026 | Illinois Unemployment Insurance Act (820 ILCS 405); IDES rate chart | yes | 492 | F09-S005 |
| Worker classification: IL ABC test - individuals are employees unless free from control, outside usual course/places of business, AND independently established. Subcontract only to genuine multi-client cleaning businesses with own insurance; otherwise W-2. Penalties: 24% interest on unpaid contributions; uninsured WC can be a Class 4 felony | 820 ILCS 405/212 via IDES Employee Misclassification page; FLSA economic-reality test 29 CFR 795.105 | yes | 0 | F09-S004 |
| Workers' compensation insurance before first employee | Illinois Workers' Compensation Act (820 ILCS 305), summarised on IDES misclassification page; premium median $114/month for small cleaning firms (Insureon), scales with payroll | yes | 1364 | F09-S012 |
| Minimum wage $15/h (18+), overtime after 40 h | Illinois Minimum Wage Law (IDOL) | yes | 0 | F09-S006 |
| Paid leave: 1 h per 40 h worked up to 40 h/yr, usable after 90 days, includes part-timers | Paid Leave for All Workers Act (IDOL), effective 2024-01-01 | yes | 0 | F09-S007 |
| OSHA Bloodborne Pathogens for cleaners with occupational exposure (dental/medical/vet sharps, regulated waste): exposure control plan, training, offer hepatitis B vaccine series; better to exclude sharps/regulated-waste handling in the scope | 29 CFR 1910.1030 | yes | 150 | F09-S011 |
| HIPAA: confidentiality of incidental PHI in medical/dental offices (whether a BAA is needed is unverified; HHS FAQ unreachable) | 45 CFR Parts 160/164 (not fetched) | yes | 0 | F09-S039 |
| General liability ($1M/$2M) + janitorial (fidelity) bond - contractual requirement of most clients, not statutory | Client contracts; Insureon medians GL $59/month, bond $9/month | yes | 816 | F09-S012 |
| Federal/IL payroll registration (EIN, FICA/FUTA, IL withholding) via payroll provider | IRS / Illinois Department of Revenue (not re-verified this session) | yes | 0 |  |
| Pressure washing (T06-003): no wash water with detergent/grease to storm drains; recover or divert to sanitary with permission | City of Champaign MS4 / IEPA NPDES Phase II stormwater permit and ordinance (ordinance text not read) | yes | 400 | F09-S037 |
| SAM.gov registration for federal bids/subcontracts (free) | FAR Part 4 (not fetched); evidence of local federal awards | yes | 0 | F09-S038 |
| Non-solicit clause in any subcontract (protect accounts); employee non-compete/non-solicit limits under the Illinois Freedom to Work Act for low-wage staff (not verified) | 820 ILCS 90 (not fetched) | yes | 0 |  |

## Operations and fulfilment

### Steps

| step | who | hours_per_unit | tools |
|---|---|---|---|
| Prospect list, call/visit, book walkthrough | Founder | ~8-10 h per won account (E) | prospects.csv, Google Sheets CRM, phone |
| Walkthrough: measure sq ft, count restrooms/operatories, note floor types, agree on frequency, photo baseline | Founder | 0.75 h | laser measure (~$30), checklist template |
| Estimate hours (sq ft / production rate 1,500-2,500 sq ft/h; restrooms +10 min each), price at $38-42/labour-hour, send 1-page proposal + scope checklist + COI within 24 h | Founder | 1 h | Google Sheets estimator, Google Docs |
| Sign 30-day-cancellable service agreement; set ACH/card autopay; collect key/alarm codes with key log | Founder | 0.5 h | PDF e-sign (free tier), Stripe/Square invoicing (~2.9% card or ~0.8% ACH, prices not verified) |
| Staffing: recruit part-time W-2 cleaner(s) at $16-17.50/h; background check; train on checklist, chemicals (SDS), BBP boundaries; I-9/W-4 via payroll provider | Founder | 3-4 h per hire | Indeed/Handshake postings (not priced), Gusto-type payroll (price not verified), WC policy |
| Deliver visits (1.5-3 h each, evenings); photo log on completion | W-2 cleaner (founder for account #1) | ~1.5 h/visit for 2,500 sq ft clinic; ~19.5 h/month at 3x/week | backpack HEPA vacuum, microfiber, colour-coded cloths, EPA-registered disinfectant, caddy; supplies from CDC Paper & Janitor Supply |
| Weekly inspection with scored checklist; monthly client check-in; fix complaints within 24 h | Founder, later ops lead | 0.5 h/account/week | phone checklist app (free tier) or Google Forms |
| Invoice monthly in advance; payroll bi-weekly; quarterly IDES filing | Founder | 2 h/month total early | accounting software (price not verified), payroll provider |
| Upsell: quarterly carpet/floor work (subcontract to an insured specialist), storefront glass, pressure washing | Founder sells; specialist or W-2 tech delivers | varies | squeegee/pole kit, rented pressure washer with water recovery |

### Tools

| tool | price | purpose |
|---|---|---|
| General liability $1M/$2M + janitorial bond | ~$59 + $9 per month (Insureon medians, C) | COI for clients; theft coverage |
| Workers' compensation | ~$114/month median at small payroll (C); scales with payroll | Statutory before first employee |
| Backpack vacuum + starter chemicals/microfiber kit | ~$400-600 (E) | Delivery |
| Payroll service | not verified (E ~$50-80/month) | Withholding, IDES, W-2s |
| Google Workspace or free Gmail + Sheets | $0-$7/month (E) | CRM, estimator, logs |
| Invoicing/ACH (Stripe/Square/QuickBooks) | transaction fees; not verified (E) | Autopay collections |
| Laser distance measure | ~$30 (E) | Walkthrough sq ft |


## Unit economics

**Price per unit:** $750/month for a 2,500 sq ft clinic cleaned 3x/week (~19.5 labour h/month); portfolio average ~$700/month (E)

**Variable cost per unit:** W-2: labour 19.5 h x $16.50 = $322 + ~17% burden (FICA 7.65%, IL SUI 3.45% on first $14,250, FUTA, PLAWA ~2.5%, WC est. 3-5%) = ~$377; paid travel ~$38; supplies ~$30; admin/payment fees ~$26 -> ~$470 (63%). Subcontracted: ~$546 to a firm at ~$28/h -> ~$575 (77%).

**Gross margin pct:** ~40% W-2 before supervision (base model uses 40% after supplies/travel); ~25-27% subcontracted; ABM large-account benchmark 12.3% (A)

**Cac:** Cash ~$200 per account (printing, mileage, licence amortisation) + ~8-10 founder hours (E)

**Ltv:** At 2.5%/month churn (~40-month life) x ~$280 contribution/month = ~$11,000 contribution per account (E; churn unverified)

**Payback months:** <1 month on cash CAC; ~2-3 months if founder time is charged at $25/h (E)

**Grade:** E

**Notes:** Monthly owner profit vs accounts (W-2 model, $700 average, ~$255 contribution after admin): $1k/month ~ 5-6 accounts; $5k ~ 38-40 (one salaried ops lead); $10k ~ 60-65; $25k ~ 140 (more than the realistic C-U small-account share); $50k ~ 270 (multi-city). Working capital: the client pays monthly in advance or net-30 while cleaners are paid bi-weekly, so float is ~0.5-1 month of payroll (~$300-400 per account).


## Decision-critical numbers re-verified

| claim | team_value | verified_value | changed | source_id | grade |
|---|---|---|---|---|---|
| Illinois minimum wage | $15/h (A) | $15.00/h for 18+; OT after 40 h | False | F09-S006 | A |
| Insurance costs | GL $705/yr, bond ~$108/yr, WC ~$1,368/yr (C) | GL $59/month ($705/yr), bond $9/month, WC $114/month ($1,364/yr); Insureon page updated 2026-10-12. WC scales with payroll. | False | F09-S012 | C |
| Local account price | $450-$1,200/month modelled (E) | Local federal small sites $650-$1,209/month (A); Champaign marketplace $25-$90/h, office clean ~$200/visit (C). Base $700/month. | True | F09-S016 | A |
| Worker misclassification risk | Only construction Employee Classification Act verified; UI ABC test not fetched | IDES applies the 3-prong ABC test to all services; 24% interest on unpaid contributions; uninsured-WC felony exposure. The 'subcontract to individual cleaners' phase is high-risk; W-2 from day one. | True | F09-S004 | A |
| City licensing | No general Champaign business licence (A) | Confirmed, BUT the commercial-solicitor licence definition covers 'building to building' canvassing for future services ($25 + $200/yr + $1,000 bond). Urbana unverified. | True | F09-S009 | A |
| Franchise competitors present | Jan-Pro, Coverall, Anago, Vanguard | Only Coverall claims Champaign coverage; Jan-Pro and Jani-King show Chicago-area regions only, Vanguard Chicago/Indianapolis. Key incumbent is RamClean (W-2, inspections, backup crews). | True | F09-S026 | C |
| Number of local competitors | 'dozens of local owner-operators' | 40 employer janitorial establishments (779 employees) in Champaign County 2023 + 372 nonemployer janitorial firms (2022). | True | F09-S001 | A |
| W-2 gross margin | 40-50% (E) | ~40% at $38-42/labour-hour after burden 17% (SUI 3.45% on $14,250, PLAWA 2.5%, FICA, WC est.), travel and supplies; 35% if billed $35/h. | True | F09-S005 | E |
| Year-3 owner income (base) | $70k (team); blind $45-50k | ~$5-20k/yr SDE in years 1-3 with founder selling 0.3-0.45 FTE as a student (model base); $40-50k only by ~year 5-6. | True | F09-S001 | E |
| Large-account margin benchmark | ABM 12.3% gross, labour 68% | Confirmed; contracts cancellable on 30-90 days' notice; 'high rate of client retention'. | False | F09-S021 | A |
| Exit multiples | 1.3-3x SDE (D listings) | Still asking prices only (BusinessBroker.net); price/revenue on current listings ~0.26-0.83x. No closed-deal data accessible (BizBuySell blocked). | False | F09-S032 | D |
| Recession behaviour | moderately defensive (E) | ABM revenue -3.9% FY2008->FY2009; -13.6% Q1->Q3 FY2020 (COVID). | True | F09-S022 | A |
| Franchisee economics (FDD Item 19) | not covered; Awuah <$1,300/month (2014) | Item 19s NOT retrieved: MN CARDS/WI DFI 403, CA DFPI 502. Awuah figure re-confirmed (ABA Journal). | False | F09-S030 | U |

## The 28 research questions

**1. What is sold.** Recurring evening cleaning of small commercial premises (offices, dental/vet/eye/chiro clinics, churches, small retail) for a fixed monthly fee, plus one-off deep cleans and storefront glass/pressure-wash add-ons.

**2. Who pays.** Practice owners, office managers, church administrators and small landlords/property managers; occasionally federal agencies (directly or via out-of-state primes).

**3. Why they pay.** Patient- and client-facing cleanliness, staff time and hassle, and the reliability of a vendor with backup staff and proof of service. Solo cleaners no-show, and in-house staff are costly.

**4. Problem solved.** It turns an unreliable, unmanaged chore into an accountable, insured, inspected service with one contact.

**5. Purchase frequency.** Monthly invoice under a 30-day-cancellable agreement; visits 1-5x per week. Deep cleans are quarterly or annual.

**6. Competitors.** RamClean (W-2, Champaign office), Coverall of Illinois (franchise, claims Champaign), ServiceMaster Facility Services CU, Precision Maintenance, Illini Janitorial, McGuire Janitorial, Upkeep Maintenance, ESS Clean, Simply Spotless, Magical Cleaning; 372 nonemployer cleaners; out-of-state federal primes. Jan-Pro, Jani-King and Vanguard showed no Central Illinois region on their sites.

**7. How successful companies acquire customers.** Face-to-face and phone prospecting of office managers, bids/RFQs (federal awards show 2-14 offers per small site), property-manager relationships, franchisor-supplied accounts (Coverall), and long-tenure referrals. No local review or complaint data could be retrieved.

**8. Actual market prices.** Local A-grade: $650/month (USDA county office, 2015-16), $988/month (Army recruiting station Urbana, 2025-26, 14 bids), ~$1,209/month (same site 2021-25), $2,750/month (FAA tower 2016), ~$3,300/month (USGS Urbana 2020-25). Marketplace C-grade: Champaign $25-$90/h, office clean ~$200/visit; national $161-$402 per clean.

**9. Gross and net margins.** Gross ~40% with W-2 staff at $38-42 billed per labour-hour (E); 25-27% subcontracted (E); ABM 12.3% (A). Net/SDE: about 0-15% while sub-scale (salaried ops lead from ~15 accounts). Mature small firms run ~12-20% (model calibration; listings D).

**10. Sales cycle.** 1-6 weeks (walkthrough, proposal, owner sign-off, start). Federal RFQs take 30-90 days.

**11. Licences/insurance.** No state janitorial licence found and no general Champaign business licence (A). Possibly a Champaign commercial-solicitor licence ($225/yr + $1,000 bond, A). IDES employer registration and UI tax (3.45% on $14,250), workers' comp, $15 minimum wage, PLAWA paid leave, and OSHA BBP for clinical accounts are required. GL + bond are contractual. All are obtainable at 19.

**12. Difficulty of establishing credibility.** Moderate. Age and no references are the main hurdle with clinic owners. Offset with a COI, written scope checklist, photo-log reporting, a free first deep clean or 30-day cancel, and doing account #1 himself to get a reference.

**13. Initial capital.** About $700-1,000 to start (insurance first month, supplies kit, printing, possible solicitor licence). Fits the $1,000 budget.

**14. Capital to scale.** Organic to ~60 accounts: ~$50-80k cumulative (payroll float, ops lead ahead of revenue, equipment); base model trough ~-$80k by year 7 with a rep and leads. Acquisitions: $100k-$1M at ~1.5-3x SDE (D).

**15. What $1,000 validates.** Whether owner-run C-U clinics/offices will sign recurring agreements at >=$35-40/labour-hour with a 19-year-old operator. Whether he can staff W-2 cleaners at $16-17.50/h within weeks. Actual labour hours vs quote. Early churn/complaints.

**16. What invalidates.** 0 signed accounts after ~250 decision-maker contacts and >=10 walkthroughs; prices accepted only at <$30/labour-hour (gross margin <25%); cannot hire/keep a cleaner; >1 account lost per 3 won to quality in the first 6 months.

**17. Founder hours.** Year 1: ~15 h/week in term (6-9 selling, 3-4 supervising/inspecting, 2 admin/hiring), plus cleaning account #1 himself (~4-5 h/week) until a hire. Rises with call-out cover during exams, which is the main schedule risk.

**18. Can employees do it.** Yes. Cleaning, inspections and eventually sales can all be done by employees; the founder's irreplaceable early role is selling and quality control.

**19. Recurring?.** Yes, monthly recurring, but cancellable on 30 days' notice (ABM too: 30-90 days).

**20. What stops replication.** Very little: no licence barrier, low capital. Mild switching costs (keys/alarm codes, trained crew, trust), density, a documented QA system and owner relationships.

**21. Operational risks.** Cleaner no-shows/turnover (BLS ~321,800 openings/yr nationally); theft/damage claims; key/alarm mistakes; chemical/BBP injuries; exam-week coverage; payroll float; misclassification if using individual 'subs'.

**22. Likely bottleneck.** Founder selling time while a premed student; then labour reliability and a trustworthy ops lead.

**23. What extra capital unlocks.** Payroll float and an ops lead ahead of revenue (accelerate only after retention is proven); acquisitions of retiring owner-operators' books (most predictable use); not hired sellers before a proven close rate.

**24. Recession performance.** Moderately defensive. ABM revenue fell only 3.9% FY2008->FY2009 and ~14% peak-to-trough in the 2020 COVID quarters (A). Small offices cut frequency (5x to 3x) and re-bid on price; clinics are stickier than general offices.

**25. Failure modes.** Undercut by solo cleaners; quality failures during exams; a theft accusation; growth outrunning supervision; subcontractor or employee poaching clients; misclassification claim; founder abandons it for medical school.

**26. Exit.** Sale of the book of accounts to a local competitor (RamClean, ServiceMaster, Precision) or an individual buyer at ~1-3x SDE (asking-price evidence D); tuck-in to a regional roll-up if it reaches $1M+ revenue.

**27. Skills built even if it fails.** B2B selling to owners, estimating/pricing, hiring and managing hourly staff, payroll/compliance (IDES, WC, PLAWA, OSHA), QA systems, cash-flow management, and small-business acquisition diligence.

**28. Can it generate capital for a larger venture.** Modestly. Realistically $20-150k/yr of owner cash by years 3-6 if run seriously, plus a track record that can support an SBA-financed acquisition. It will not fund a large venture on its own; its value is proof of operating competence for the uncle.

## The $1,000 validation challenge

### Spend items

| item | usd | why |
|---|---|---|
| General liability $1M/$2M first month (monthly-pay policy), bound only once the first walkthrough is booked | 100 | Clients ask for a COI before signing; median $59/month (Insureon). |
| Janitorial bond (monthly or annual) | 60 | Theft coverage; median $9/month. |
| Champaign commercial-solicitor licence + bond premium (only if the City Clerk says B2B walk-ins need it) | 300 | Legal compliance for door-to-door canvassing; $25 + $200 + bond premium (E). |
| Printing: 300 one-page offers + sample checklist + cards | 80 | Leave-behind for walk-ins. |
| Supplies kit (backpack vacuum, microfiber, disinfectant, caddy) - bought only after first signature | 250 | He cleans account #1 himself to learn true hours and earn a reference. |
| Assumed-name filing or LLC (only after first signed agreement; fees unverified) | 150 | Contracting entity and bank account. |
| Mileage/gas | 60 | Walk-ins and walkthroughs. |

### Day1

- Read the Champaign commercial-solicitor ordinance and email the City Clerk to ask whether B2B walk-ins into commercial offices require it (reading/asking only). Until answered, use phone calls and appointment-only visits.
- Build the estimator sheet: sq ft / production rate, restrooms, frequency, $38-42/labour-hour.
- Load prospects.csv (37 verified C-U organisations) into a Google Sheet CRM; add 60 more from the same YP categories.
- Write the 1-page offer and room-by-room checklist; get insurance quotes (no purchase until a walkthrough is booked).

### Week1

- 60 touches: 40 calls to main lines + 20 appointment requests; target 15 decision-maker conversations and 2 walkthroughs booked.
- Line up W-2 labour before the first signature: identify 3 students/local adults willing to work 2-3 evenings a week at $16-17.50/h, and price payroll and workers' comp.
- Identify 2-3 genuine multi-client insured cleaning firms (e.g., from the YP janitorial list) as overflow partners for floor/carpet/window work.

### Month1

- ~240 touches, ~60 conversations, 6-8 walkthroughs, 2 signed service agreements with price and start date.
- First account cleaned by the founder: log actual hours per visit versus estimate.
- Hire the first W-2 cleaner via payroll provider; WC bound; IDES registration filed.

### Day90

- Target: >=3 signed recurring agreements, >=2 paid invoices, MRR >=$1,500, accepted price >=$35/labour-hour, actual hours within 20% of quote, 0 accounts lost.
- Collect 2 written references; ask each client for one referral.
- Decide continue/pivot/kill using the numeric thresholds below.

**Continue if:** >=3 signed recurring agreements AND MRR >=$1,500 AND >=2 invoices paid on time AND realised gross margin >=35% with W-2 labour AND walkthrough-to-close >=25% AND <=1 quality complaint per account-month.

**Pivot if:** 1-2 agreements or MRR $500-$1,499, OR clients accept only <$35/labour-hour (gross margin 25-35%). Pivot to: (a) storefront glass/pressure-wash route (T06-003) for faster same-day closes; (b) property-manager common-area and move-out cleaning; (c) local subcontractor for out-of-state federal primes.

**Kill if:** 0 signed agreements after >=250 decision-maker contacts and >=10 walkthroughs by day 90, OR accepted prices imply gross margin <25% with W-2 labour, OR no W-2 cleaner can be hired at <=$18/h within 3 weeks of a signature, OR the founder cannot reliably cover call-outs without missing coursework.

**Why this tests real demand:** Success is measured by signed agreements with a price, paid invoices and repeat monthly billing from unrelated businesses, plus measured labour hours that show the margin is real. Nothing is spent on a website, logo or LLC until a customer has signed.


## Proving backing-worthiness

**Smallest credible demonstration:** 12 months of operation with >=20 active accounts and >=$14k MRR. All W-2 staffed, gross margin >=38%, monthly logo churn <=2.5% measured over >=6 months, AR <35 days, CAC payback <2 months, a written QA system, and the founder no longer cleaning. Show monthly P&L and payroll records.

**Accelerate vs subsidise:** Capital accelerates only (1) payroll float and equipment for already-signed accounts, (2) an ops lead hired slightly ahead of the 15-account trigger once churn and close rate are measured, and (3) acquisitions of retiring owner-operators' books at <=2.5x SDE with seller notes and retention earn-outs. It subsidises if spent on hired sellers, advertising or office space before a proven close rate, or on bidding federal RFQs below cost. $5M+ is not useful at any foreseeable stage.


## Recession behaviour

Defensive in revenue, weaker in price. ABM's revenue fell only 3.9% from FY2008 to FY2009 and ~14% from Q1 to Q3 of FY2020 (A). Small accounts are more fragile: office closures, frequency cuts from 5x to 3x a week, re-bids on price, and a solo cleaner offering $20/h. Medical/dental/vet accounts are the stickiest. Labour becomes easier to hire in recessions, which partly offsets price pressure.

## Failure modes

- Founder's premed workload (MCAT, exams) breaks call-out coverage and quality, and accounts churn.
- Using individual 'subcontractors' who fail the IL ABC test leads to back UI contributions, 24% interest, WC exposure, and personal liability.
- Undercut by nonemployer cleaners; price war compresses margin below 25%.
- Theft or damage accusation at a clinic; key/alarm mistakes; reputation loss in a small town.
- Growth outruns supervision; hires a weak ops lead; quality falls.
- Cleaner turnover (industry ~321,800 openings/yr nationally) and no-shows.
- Payroll float squeezes cash when several accounts start at once.
- Accounts below the solicitor-licence radar are fine, but canvassing without a needed licence draws a citation (low-probability, A-grade rule).

## Exit path

**Path:** Owner-operated book sold to a local competitor or individual buyer once it has 30+ accounts and an ops lead; or used as the platform for tuck-in acquisitions and later sold to a regional facility-services consolidator (multiples for that path unverified).

### Comps

| deal_or_benchmark | multiple | source_id | grade |
|---|---|---|---|
| Sioux Falls commercial cleaning listing: ask $199,000, revenue $344,000 | 0.58x revenue (asking); team reported cash flow $148,600 -> 1.34x SDE | F09-S032 | D |
| Seattle commercial cleaning (grease filters) listing: ask $545,000, revenue $671,704 | 0.81x revenue (asking); ~2.95x reported cash flow per team | F09-S032 | D |
| Scottsdale residential+commercial cleaning listing: ask $299,900, revenue $1,145,090 | 0.26x revenue (asking) | F09-S032 | D |
| Cincinnati carpet/floor cleaning listing: ask $199,000, revenue $239,791 | 0.83x revenue (asking) | F09-S032 | D |
| ABM Industries (public consolidator) - large-account benchmark | 12.3% gross margin; EV multiple not retrieved (U) | F09-S021 | A |


## Realistic ceiling

As a C-U owner-operated firm: ~60-150 accounts, $0.5-1.2M revenue, $50-180k SDE (base model year 8-10: $1.2-1.6M revenue, $100-190k SDE with 2 reps and 3 ops leads across more than one city). Upside (optimistic, founder full-time): $5-7M revenue and $1-1.9M SDE by year 7-10 across Central Illinois. That needs acquisitions and much better churn than verified data supports. $3M EBITDA is not credible from this start.

## Pathway C (capital engine -> larger enterprise)

Use the janitorial firm as (1) proof of operating competence (hiring, payroll compliance, QA, B2B sales) and (2) a platform to buy retiring local owner-operators' books with seller financing. That leads to a Central Illinois facility-services roll-up (janitorial + window + floor care + day porter), where capital from the uncle would accelerate predictable acquisition returns. Alternatively, the cash and skills fund a different, higher-ceiling venture. The janitorial business itself is not the $60M vehicle.

## What would make this recommendation wrong

- Small owner-run clinics in C-U already have satisfied vendors and churn is <1%/yr, so walkthrough-to-close is <10% (the 'unreliable incumbent' thesis fails).
- Local W-2 cleaners cannot be hired below ~$18-20/h, which pushes gross margin under 30% at market prices.
- Coverall/RamClean undercut on price for small accounts, or offer the same proof-of-service for less.
- The founder goes all-in on the business (drops premed): the base case is then too pessimistic and the optimistic scenario becomes plausible.
- Federal and franchise data turn out to be poor proxies, and private small-office prices in C-U are materially lower than $650-$1,000/month.
- The City of Champaign/Urbana regulates B2B canvassing more strictly than assumed.

## Launch kit

**Cold call script:** Hi, this is [Name] with [Company], a local commercial cleaning service here in Champaign. Who handles the cleaning for your office? ... I'll be quick. We clean small clinics and offices in the evenings, and every visit comes with a photo log and a room-by-room checklist, so you never have to wonder whether it got done. Are you happy with how cleaning is going right now, or is there anything you'd change? [listen] Would it be worth 15 minutes for me to walk through after hours this week and give you a fixed monthly price? There's no contract; it's 30 days' notice either way. Is Tuesday or Thursday better?

### Cold emails

- Subject: Evening cleaning for [Practice] - fixed monthly price, photo-verified

Hi [Name],
I run [Company], a Champaign-based cleaning service for small clinics and offices. We clean after hours, follow a written room-by-room checklist, and send you a photo log every week. If anything is missed, we fix it within 24 hours. We are insured and bonded; certificate on request. Month-to-month, 30-day cancel.
Could I do a 15-minute walkthrough this week and send you a fixed monthly quote within 24 hours?
[Name], [phone]
[Company], [physical mailing address] - reply 'no thanks' and I won't email again.
- Subject: Re: Evening cleaning for [Practice]

Hi [Name], following up in case this got buried. Most practices our size need 2-3 evening visits a week, which typically runs $450-$900 a month depending on square footage and restrooms. I attached the checklist we'd use for your rooms. Is a quick walkthrough Tuesday or Thursday after 5 possible?
[Name] - reply 'no thanks' to opt out.
- Subject: Last note - cleaning quote

Hi [Name], I'll close the loop here. If your cleaning ever becomes a headache (no-shows, missed rooms, turnover), I'm 10 minutes away and can usually start within a week. I'll leave my number: [phone].
[Name], [Company], [address]. Reply 'no thanks' to opt out.

**Linkedin message:** Hi [Name], I run a small Champaign cleaning service focused on clinics and professional offices: evening visits, written checklists, weekly photo logs. If you ever want a second quote for [Practice], I'd be glad to do a 15-minute walkthrough. No pressure either way.

**Voicemail:** Hi [Name], this is [Name] from [Company], a local evening cleaning service for small offices and clinics in Champaign-Urbana. I'd like to give you a fixed monthly quote after a 15-minute walkthrough. My number is [phone]. Again, [Name], [phone]. Thanks.

### Discovery questions

- Who cleans now, how often, and what do you pay per month?
- What is the one thing that annoys you about the current cleaning?
- Which rooms matter most (operatories, exam rooms, restrooms, waiting room, break room)?
- Any sharps, regulated waste or lab areas we must NOT touch?
- Hard floors vs carpet; when were floors last scrubbed or extracted?
- Preferred days/times; alarm and key procedures?
- Who signs off on a vendor change, and what notice does your current vendor require?
- Do you supply paper goods/liners, or should we include them?
- How do you want proof of service: weekly photo report, sign-off sheet, or both?
- Do you have other locations or know other practice owners who might want a quote?

### Objections

| objection | response |
|---|---|
| You're a student - what if you disappear during exams? | Fair question. Each site has a trained cleaner and a backup cleaner, and I inspect weekly. It's month-to-month with 30 days' notice, so if we slip, you can leave without penalty. Here's my COI and the checklist we'll follow. |
| We already have someone. | Great. Keep them if they're reliable. Many offices keep a second quote on file in case of no-shows. Can I do a 15-minute walkthrough so you have a backup price? |
| Too expensive / my cleaner charges $20 an hour. | A solo cleaner at $20/h often has no insurance, bond, backup or payroll taxes. Our price includes a W-2 employee, workers' comp, liability insurance, a bond and inspections. We can also reduce the frequency to fit the budget. |
| Are you insured? | Yes. $1M/$2M general liability and a janitorial bond. I'll name your practice as certificate holder or additional insured. (Only say this once the policy is bound.) |
| HIPAA / patient privacy? | Our cleaners sign a confidentiality agreement, never open charts, files or screens, and leave paper exactly where it is. We can sign your confidentiality or business-associate paperwork if your compliance officer requires it. |
| Send me something. | Will do. Can I put a 15-minute walkthrough on the calendar now, so the quote is accurate rather than a guess? |

**Proposal outline:** 1) Site summary (sq ft, rooms, restrooms, floors). 2) Scope by room and frequency (checklist attached). 3) Exclusions (sharps/regulated waste, high windows, floor strip/wax unless quoted). 4) Schedule and access/key procedures. 5) Quality assurance (weekly inspection, photo log, 24-hour make-good). 6) Staffing (W-2 employees, background-checked, trained in OSHA BBP boundaries). 7) Insurance and bond (COI attached). 8) Price: fixed monthly fee, initial deep clean, optional add-ons (glass, carpet, pressure wash). 9) Terms: billed monthly in advance by ACH/card, 30-day cancellation, annual price review. 10) Signature block.

### Suppliers or partners

| name | role | source_id |
|---|---|---|
| CDC Paper & Janitor Supply (Champaign) | Local janitorial chemicals/paper/equipment supplier | F09-S035 |
| Insureon (or a local independent agent, e.g., agencies in prospects.csv) | GL, janitorial bond, workers' comp | F09-S012 |
| Local multi-client cleaning firms (e.g., Precision Maintenance for windows; carpet/floor specialists such as Steam Tech or Ability Steam Cleaning listed on YP) | Overflow/specialty subcontractors (genuine independent businesses only) | F09-S023 |
| Out-of-state federal primes holding Champaign sites (e.g., Reliance Contractors) | Potential subcontract customer | F09-S016 |

### Software stack

| tool | price | purpose |
|---|---|---|
| Google Sheets/Forms (CRM, estimator, inspection checklist) | $0 (E) | Pipeline, quotes, QA |
| Payroll provider (e.g., Gusto/ADP - price not verified) | ~$50-80/month (E) | W-2 payroll, IDES and tax filings |
| Invoicing with ACH autopay (QuickBooks/Square/Stripe - fees not verified) | transaction fees (E) | Collections |
| Phone photo log (shared album or free checklist app) | $0 (E) | Proof of service |
| Scheduling (Google Calendar; later janitorial software, price not verified) | $0 (E) | Shifts and backup coverage |

**Student weekly schedule:** Mon 4-6pm: 30 calls + follow-up emails. Tue 3-6pm: walk-ins/appointment visits on one corridor (e.g., S Neil St) + 1 walkthrough. Wed 6-7pm: site inspections (2-3 sites). Thu 3-6pm: calls + walkthroughs + proposals. Fri 1 h: payroll, invoicing, CRM update. Sat 2 h: hiring/training or covering one shift. Total ~15 h. Until the first cleaner is hired, he cleans account #1 himself (~4.5 h/week), which displaces selling time. During exam weeks, outreach pauses but inspections and backup coverage continue.

### Weekly metrics

| metric | target |
|---|---|
| Touches (calls + visits + emails) | 60 |
| Decision-maker conversations | 15 |
| Walkthroughs completed | 1.5-2 |
| Proposals sent within 24 h | 100% of walkthroughs |
| Signed agreements (rolling 4 weeks) | >=2 |
| Actual vs quoted labour hours | within +/-15% |
| Missed visits / complaints per account-month | 0 / <=0.25 |
| Realised gross margin (W-2) | >=38% |
| AR days | <30 |

### First 10 actions

- Read the Champaign commercial-solicitor rules; ask the City Clerk whether B2B walk-ins need the licence; check Urbana's equivalent.
- Build the estimator and room-by-room checklist (dental/vet/office variants), with sharps/regulated-waste exclusions.
- Load the 37 prospects in prospects.csv into a CRM and add 60 more from the same categories.
- Get GL + bond + WC quotes; bind GL/bond only when the first walkthrough is booked.
- Write the one-page offer and the three emails (CAN-SPAM opt-out line and physical address).
- Make 40 calls and 20 appointment requests in week 1.
- Line up 3 potential part-time W-2 cleaners and a payroll provider; prepare the IDES REG-UI-1 information.
- Do the first 2 walkthroughs and send proposals within 24 h.
- Clean account #1 personally and log real hours versus estimate.
- At day 30, compare against thresholds (2 signed, >=$35/labour-hour accepted) and decide whether to push, pivot to the T06-003 storefront route, or stop.

