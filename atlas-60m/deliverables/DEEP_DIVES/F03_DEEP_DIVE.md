# F03: Illinois P&C producer licence -> niche small-commercial production -> own agency via aggregator -> retiring-owner book acquisitions -> agency roll-up

_Compiled by the coordinator from the deep-dive analyst's structured output (deep_dive.json) because analysts could not write prose files in this environment. Grades: A primary, B association/research, C press/company, D forum/listing, E estimate, U unknown. Source ids refer to research/deep_dives/F03/sources.jsonl and deliverable 14._

## Analyst's summary (verbatim hand-back)

## F03 deep dive: Illinois P&C licence → small-commercial niche → own agency via aggregator → book acquisitions → roll-up

**Verdict vs team: unchanged.** I re-checked against live primary sources the five facts the teams had graded weakest, and all five hold up or improved. The licence is open at 18. Start-up carrier access exists. SBA lending for agency acquisitions is friendlier than the teams said. Small books really do sell far below platform multiples.

Three findings cut the other way, and together they keep near-term cash weak:
- **Networks want experience.** Renaissance Launch requires prior P&C experience. SIAA says start-ups succeed when the principal has 2+ years licensed.
- **Orphaned retiring books are scarcer than implied.** Big I's 2026 Agency Universe Study says 87% of agencies already have a perpetuation plan, and 57% name market access as their top concern.
- **The ramp benchmark flatters a part-time student.** The Reagan study the teams relied on dates from 2009 and covers full-time survivors at agencies with a median $23M of revenue. Hires under 24 took 24.1 months to validate. A premed working about 15 h/week will ramp several times slower.

The long-term thesis is intact. Near-term income is a wage, not an enterprise, and the path only works if he chooses insurance over medicine.

### Files written to `/home/user/sandbox/atlas-60m/research/deep_dives/F03/`
- **`deep_dive.json`:** every schema key is filled, including all 28 answers, 14 verified-vs-team numbers, the $1k plan and the launch kit.
- **`model_spec.json`:** all required parameters with p/b/o values, grades and sources, plus the capital ladder and milestone notes. It builds cleanly with `tools/build_model.py`.
- **`sources.jsonl`:** 47 sources, F03-S001 to S047.
  - 41 were fetched this session.
  - S016 and S042–S046 are team sources I reused and flagged as not re-fetched; S047 records the failed listing-site fetches (403).
- **`prospects.csv`:** 34 real organisations.
  - 12 local agencies and potential employers (Prairieland, Rector, Sticklen, Dimond Bros, Gallagher Champaign and others).
  - 4 aggregators/networks.
  - 5 others: a carrier, an association, a university insurance school, a course provider and a lender.
  - 13 niche prospects: PT clinics, med spas and contractors.

### Decision-critical numbers re-verified
| Claim | Team value | Verified value | Grade |
|---|---|---|---|
| Licence minimum age | 18 (T04); "believed 18" (T22) | **18**. Statute 500-30 and NIPR both say so (S002/S003) | A |
| Prelicensing | 20 h per line, 7.5 h live | Same. P&C needs **two lines (Fire + Casualty), so 40 h** | A |
| Exam fees | Unknown | **$92 per General+State pair** if ordered together (Pearson VUE handbook rev 09/2026); P&C ≈ **$184**; pass mark 70; both exams within 90 days | A |
| Course cost | Unknown, ~$150–300 | **Kaplan IL P&C $279–349** | C |
| All-in licensing cost | $400–700 | **About $690–760** ($215 licence plus a small NIPR fee that isn't published) | A/C |
| Commission rates | 10–20%; 14% new / 12% renewal | Confirmed in Goosehead's FY2025 10-K | A |
| Retention | 85% clients / 90% premium; ~15-year account life | Confirmed in Goosehead's 10-K; Brown & Brown's 10-K says purchased accounts last "approximately 15 years" (14 for 2025 deals) | A |
| Start-up network split | Unknown, assumed 70–90% | **Smart Choice Smart Start: agent keeps 70%, no fees, no premium-volume minimum, agent owns the book, can leave after a year** | C |
| Producer ramp | ~50% fail; 22 months to validate; $334k book in year 3, $648k in year 5; splits 39/29 | Confirmed: year-1 book $80.7k, year-2 $192k, 39.1% new / 29.0% renewal. Caveats: 2009 data, full-time survivors only, under-24 hires 24.1 months | B |
| Valuations | 11.50x average / 14.34x platforms; small books 1.0–2.5x commissions | Confirmed (MarshBerry Q4 2025; Ad Astra page updated 2026-06-12). MarshBerry adds that tuck-in multiples are "already under pressure" | B/C |
| SBA lending | 10–15% equity (T04, D); 10%, DSC 1.25 (T22) | SOP 50 10 8.1: life insurance *companies* are ineligible "but not independent agents"; customer lists and goodwill can be financed, max 10 years. A buyer with 2+ fiscal years in the same industry group qualifies as "Business Expansion": DSC 1.15, and the lender may waive the 10% equity | A |
| Agency E&O cost | $1.5–3k/yr (estimate) | Insureon average $65/month (~$780/yr); $1–3k still plausible for a commercial start-up | C |
| Retiring owners without a plan | Implied by owner age ~51 | **87% have a perpetuation tool or plan**; 57% say market access is their top concern | B |
| Local density | Not quantified | Census CBP 2022: **91 agency establishments in Champaign County, 390 in a 9-county central-IL area, 5,855 in Illinois** (4,414 with fewer than 5 employees), 135,100 in the US | A |

**Other new facts:**
- **Non-competes and non-solicits (820 ILCS 90/10, Illinois Freedom to Work Act; A):** a non-compete is void at earnings of $75k or less ($80k from 2027), and a non-solicit at $45k or less ($47.5k from 2027). Even so, the employer agency normally owns the book, so he should get book-vesting terms in writing rather than plan to take clients.
- **Broker bond (IDOI; A):** placing business with an insurer he has no agent contract with requires a bond of $2,500 or 5% of brokered premium.
- **Continuing education (A):** 24 h per renewal cycle, including 3 h of ethics.
- **Champaign pay benchmark (BLS; A):** median wage for insurance sales agents in the Champaign-Urbana area is $53,050 (May 2025).
- **Account size (Insureon; C):** micro-business premiums are small (business owner's policy $83/month, workers' comp $54/month, contractors' workers' comp $179/month). So account size is the swing factor.

### The 5 numbers that matter most
1. **Commission retained per account: about $900/yr (E, built on A/C inputs).** That is an $8.5k premium × 14% × 70% network share. Micro accounts give only $200–400, while 10–20-employee contractors give $2–8k. Targeting the larger accounts is the key economic choice.
2. **Retention: 85–90% (A).** That implies roughly a 6.7-year account life and a lifetime value of about $3.7k discounted (about $5.7k undiscounted).
3. **Producer ramp: about 50% of new producers fail; survivors take 22–24 months to cover their own pay (B).** A part-time student will be slower.
4. **Valuation gap: books at 1.0–2.5x commissions (C) versus 11.5x EBITDA average / 14.3x for platforms (B).** This gap is the wealth engine.
5. **SBA: 10% equity, DSC 1.25, or 1.15 with waivable equity under Business Expansion; 10-year terms on intangibles (A).** Acquisitions only become financeable after 2 fiscal years of his own agency.

### Model results (base / pessimistic / optimistic)
"Owner earnings" below means annual profit before paying the founder (SDE).
- **Base** (0.25 FTE in year 1, 0.6 FTE blended from year 2, 5 new accounts per full-time month, $75/month per account, 85% retention):
  - Owner earnings: about −$2k in year 1, $16k in year 2, $42k in year 3, $85k in year 5.
  - He first clears $1k/month profit around month 17 and $5k/month around month 40.
  - The base case hires 1–2 salaried producers from year 6, which pushes year-10 owner earnings down to about $24k. Without those hires, organic owner earnings are about $118k in year 7 and $106k in year 10 on about $200k of revenue.
- **Pessimistic** (he stays premed): the book stalls around 50 accounts, about $29k of revenue by year 10, and roughly breakeven or losing money.
- **Optimistic:** owner earnings of $181k in year 3, $281k in year 5 and about $1.4M in year 10.
- **What the model shows:** organic production is a wage-like capital generator, and acquisitions are the enterprise lever. Acquisitions are not in the driver model; they sit in the capital ladder.

### $1,000 validation test
- **Budget:** course $279, exams $184, licence $215, NIPR fee about $20 (unknown, placeholder), mileage $120, printing $40, reserve $142 kept for a possible retake.
- **Day 1:** enrol in the course; list 30 agencies and 150 contractors and practices. No soliciting before he is licensed.
- **Week 1:** about 20 h of coursework; book both exam pairs; apply to 10–15 local agencies for a licensed part-time CSR or producer-trainee role with hourly pay, a split and written book-vesting.
- **Month 1:**
  - Pass the exams and apply on NIPR.
  - Get one written producer or aggregator agreement.
  - Licensed outreach: 100 touches, about 15 renewal dates and 5 policy reviews.
- **Day 90:**
  - Pipeline: 300+ touches, 40+ renewal dates, 15+ policy reviews, 8+ quotes.
  - Results: 2–3 bound accounts or signed broker-of-record letters, plus a signed agreement.

| Decision (by day 120 unless stated) | Condition |
|---|---|
| Continue | Licensed **and** signed agency or aggregator agreement with a written split **and** 3+ bound accounts worth ≥$1,500 of first-year agency commission **and** 40+ renewal dates **and** quote-to-bind ≥20% **and** ≤12 h/week without hurting his studies |
| Pivot | Prospects engage but no agency will sign him: open his own agency through Smart Start. Quote-to-bind below 10%: switch niche. All micro accounts: move up to 10–50-employee firms |
| Kill | Fails an exam pair twice; **or** by day 150 no agreement **and** fewer than 8 policy reviews from 300 touches; **or** premed can't coexist with 10 h/week (park it; the licence stays valid with CE) |

This tests real demand: bound policies are premiums actually paid, and broker-of-record letters and split agreements are signed contracts.

### Recommended sequencing (near-term cash vs roll-up)
1. **Winter break:** get licensed.
2. **Spring 2027:**
   - Take a paid licensed CSR or producer-trainee job at a Champaign independent (Prairieland fits contractors best). This is the only near-term cash: hourly pay.
   - Negotiate book-vesting in writing.
3. **Summer:** produce full-time in one niche, contractors first; healthcare practices are where his premed background helps.
4. **After 6–12 months of proven binds:** form his own agency entity through Smart Start (70%, owns the book).
5. **After graduation:** if he chooses insurance, buy seller-financed micro-books at no more than 1.75x commissions.
6. **Once his agency has 2 fiscal years:** SBA Business-Expansion acquisitions of whole agencies.

### Backing-worthiness
The smallest credible proof, within 24–30 months, has three parts:
- At least $75–100k of commissions in his own agency, built organically.
- At least 88% retention over 12 months.
- One seller-financed micro-book still keeping at least 90% of its premium 12 months after the purchase.

**What outside capital does at each level:**
| Amount | What it does |
|---|---|
| $10k | Not useful yet |
| $50–100k | Accelerates growth through micro-book purchases, once carrier access and servicing are proven |
| $500k | Accelerates: SBA equity for a ~$2–3M agency with about $400–500k EBITDA, before roughly $280–330k a year of debt service |
| $1M | 2–3 agency deals |
| $5M+ | A regional platform, only after a $1M+ EBITDA base exists |

Salaried producer hires subsidise rather than accelerate for the first 2–3 years. The uncle's money belongs only at the acquisition stage, as equity or a gift (SBA counts unborrowed gifts as equity), and never to cover losses.

### Ceiling and exit
- **Organic, full-time:** about $300–500k of commissions and $120–250k of owner earnings by years 8–10.
- **With acquisitions:** $1–3M EBITDA by years 12–15, worth $8–36M at 8–12x (E).
- **$60M net worth** would need a $5–7M EBITDA platform sold at 10–12x. Possible, but low probability.
- **Exit routes:** a local buyer at 1–2.5x revenue, or a PE platform at 11–14x with rollover equity and 12–24-month earn-outs.

### Biggest risk
The premed conflict. Every positive scenario assumes he works it near full-time from year 2. If he stays on the medical track, this is a licence plus a summer job with a ~50-account book (the pessimistic case). The second risk is that aggregators or agencies decline a 19-year-old principal with no experience: Renaissance requires P&C experience and SIAA prefers 2+ years.

### What I could not verify (marked U)
- **Illinois statutes on ilga.gov:** the site returned 503 or was unreachable, so I used FindLaw copies current to 2025-01-01. Whether Article XXXI's flagged 1 Jan 2027 repeal date has been extended remains unknown.
- **Licence and exam fees:**
  - the business-entity licence fee (IDOI and NIPR pages returned 404);
  - the NIPR transaction fee.
- **Live Illinois listings:** BizBuySell, BusinessesForSale and DealStream all returned 403, so I have no live asking prices for agencies or books.
- **Network and carrier terms:**
  - Smart Choice eligibility for a brand-new principal and whether Smart Start is open in Illinois;
  - SIAA and Renaissance splits;
  - carrier appointment criteria (Pekin and Erie publish none).
- **Remaining gaps:**
  - agency-management software prices;
  - review data on competitors;
  - typical premiums for small healthcare practices;
  - whether an asset-only book purchase counts as an SBA "Business Expansion".
- **Network limits:** the Census API now needs a key, so I used the CBP flat files instead; the BLS daily API quota ran out after the Champaign figures. The WebSearch budget was already exhausted.

## Verdict vs team view

unchanged

## Why

Live primary checks confirm the parts the teams were unsure about: the licence is open at 18 (A). Total cost is ~$690-760, slightly above the teams' $400-700 (exams $92 per General+State pair, A). Commission rates of 10-20% (14% new / 12% renewal) and 85% client retention are confirmed (A). Start-up carrier access exists with no volume minimum: Smart Choice Smart Start pays 70% to the agent (C). SBA rules are friendly to agency acquisitions: independent insurance agents are eligible, customer lists can be financed, and a Business-Expansion buyer with 2+ fiscal years can get 1.15x DSC and lender-waivable equity (A). Three findings cut the other way. (1) Two of the four networks say they want prior P&C experience: Renaissance requires it; SIAA says start-ups succeed with 2+ years licensed. (2) Big I's 2026 Agency Universe Study says 87% of agencies already have a perpetuation plan and 57% name market access as their top concern, so 'orphaned' retiring books are scarcer than the teams implied (B). (3) The Reagan benchmark the teams leaned on is a 2009 study of full-time survivors at agencies with a median $23M of revenue. Under-24 hires took 24.1 months to validate. A ~15 h/week premed will ramp several times slower. Net: the long-term roll-up thesis holds (B/C multiples verified: fold-ins at 1.0-2.5x commissions vs 11.5x average agency EBITDA). Near-term cash stays weak: base ~$2-4k in year 1 and ~$20-25k of own-agency commissions in year 2, and only if he works it near full-time from year 2. It is a 5-15-year path that only works if he chooses insurance over the medical track.

## Business model

Over the 2026-27 winter break, complete the 40-hour Illinois Fire + Casualty prelicensing course (Kaplan live-online $279-349) and pass the two Pearson VUE General+State exam pairs ($92 per pair). Then apply on NIPR for the $215 Illinois producer licence (age 18+). In spring 2027, take a licensed part-time role (CSR/producer-trainee, hourly plus a new-business split) at a Champaign-Urbana independent commercial agency such as Prairieland, Rector or Dimond Bros to learn quoting, coverage and servicing on their carrier appointments and E&O. Get a written clause that accounts he originates vest to him or can be bought by him at a set multiple. Pick one niche where he can become the local specialist: trades contractors first (1,067 specialty-trade establishments in the 9-county area; high WC/GL premiums), and healthcare practices (dental, PT, chiro, med spa) second. Build an X-date (renewal-date) list by walk-ins and phone calls to published business lines, collect declarations pages, and quote 60-90 days before each renewal. After 6-12 months of verified production, form an Illinois agency entity with a business-entity licence and join an aggregator (Smart Choice Smart Start: no fee, no volume minimum, 70% of commission to the agency, agency owns the book) so new accounts land in his own book. Service them himself, adding a CSR at ~150-250 accounts. Once his agency has 2 full fiscal years of history and a proven retention record, buy small books from retiring owners at ~1.0-2.0x commissions with seller notes and retention-based payments. Then use SBA 7(a) Business-Expansion loans (10-year amortisation of customer lists, DSC 1.15) to buy whole small agencies at ~5-7x EBITDA, consolidate them onto one system and carrier panel, and eventually sell to or recapitalise with a PE-backed platform paying ~11-14x.

## Ideal customer profiles

| name | firmographics | pain | budget_evidence | source_ids |
|---|---|---|---|---|
| Owner-operated trades contractor (roofing, HVAC/plumbing, electrical, remodel, GC) in Champaign/McLean/Sangamon/Macon counties | 5-50 employees, $1-10M revenue, owner 40-65; 1,067 specialty-trade + 453 building contractors in the 9-county area (Census CBP 2022) | Large, payroll-driven WC and GL premiums; certificate requests from general contractors; audits; auto/equipment; bonds; generalist agents remarket poorly and service certificates slowly | Insureon: contractors' WC median $179/month vs $54 all small businesses; NAIC selling expense 14.3% WC, 19.1% other liability. A 10-20-employee contractor commonly carries $20-60k total premium (E), i.e. $2-8k of commission (E) | ["F03-S011", "F03-S025", "F03-S044"] |
| Independent healthcare practice (dental, PT/chiro, med spa/aesthetics, small physician group) | 3-30 staff, owner-clinician; 270 dentists, 358 other health practitioners and 352 physician offices in the 9-county area; Champaign County: 56 dental, 22 chiropractic, 19 PT/OT establishments | Professional liability (med-spa markets are hard and wholesale-driven), cyber/HIPAA breach exposure, property/equipment, WC, EPLI; owners want a broker who understands clinical operations | Illinois med-prof-liability selling expense 13.1% (national, NAIC); package premiums $5-20k for small practices (E, unverified) | ["F03-S011", "F03-S044", "F03-S033"] |
| Retiring independent agency owner (acquisition target, phase 2) | Illinois has 5,855 insurance-agency establishments, of which 4,414 have <5 employees; Champaign County 91; typical seller book $100k-1M commissions | No internal successor (only 13% of agencies lack a perpetuation plan per Big I 2026, but many 'plans' are informal); wants a local buyer who will keep staff and clients | Fold-ins <$1M revenue trade at 1.0-2.5x commissions; 5-8x EBITDA for $2-10M EV agencies (Ad Astra 2026, C) | ["F03-S012", "F03-S015", "F03-S027"] |

## Initial offer

Phase 1 (licensed producer): a free 'renewal review' for contractors and practices. He collects declarations pages 60-90 days before the X-date, gives a written coverage-gap summary (WC class codes, GL exclusions, additional-insured and waiver needs, cyber, EPLI), and markets the account to multiple carriers. He commits to same-day certificates and a mid-term check-in. Phase 2 (agency owner): the same service under his own agency brand, with niche programmes. Phase 3 (acquirer): a perpetuation offer to retiring owners: cash plus a seller note, the seller consults up to 24 months, and the founder keeps their staff and local name.

## Pricing

**Our price:** No fee to the client. Revenue is carrier commission of ~10-20% of premium (14% new / 12% renewal average at Goosehead 2025). Under Smart Start the agency keeps 70%. As an employee-producer, a validated producer's split averages 39.1% new / 29.0% renewal of agency commission. Broker/service fees are not planned (Illinois rules on fees not verified, U).

**Rationale:** Small commercial insureds compare on premium and service, not on a broker fee; commission is the market norm, and charging fees would put a new entrant at a disadvantage.

### Competitor prices

| competitor | price | source_id | grade |
|---|---|---|---|
| Goosehead (franchise model) | Carrier commission 14% new / 12% renewal; franchisor takes 20% of new and 50% of renewal commissions | F03-S006 | A |
| Smart Choice Smart Start (aggregator route) | Agent keeps 70% of commission; no fees, no volume minimum | F03-S008 | C |
| Insureon (digital agency for micro businesses) | Median BOP $83/month; WC $54/month ($179 for contractors); E&O for insurance agencies $65/month | F03-S024 | C |
| Employer agency producer comp (validated) | 39.1% new / 29.0% renewal of agency commission | F03-S010 | B |
| Carrier acquisition cost ceiling by line (NAIC 2024) | CMP 21.7%, other liability 19.1%, commercial auto 16.1%, WC 14.3%, med prof 13.1% of premium (includes non-commission acquisition costs) | F03-S044 | A |


## Market evidence

### Counts

| geo | metric | value | source_id | grade |
|---|---|---|---|---|
| Champaign County IL | Employer establishments, all industries (2022) | 4256 | F03-S011 | A |
| Champaign County IL | Insurance agencies & brokerages NAICS 524210 (establishments; 381 employees) | 91 | F03-S011 | A |
| Champaign County IL | Specialty trade contractors NAICS 238 | 218 | F03-S011 | A |
| Champaign County IL | Building construction NAICS 236 | 106 | F03-S011 | A |
| Champaign County IL | Dentist offices NAICS 6212 | 56 | F03-S011 | A |
| Champaign County IL | Other health practitioner offices NAICS 6213 (chiro 22, PT/OT 19) | 94 | F03-S011 | A |
| 9-county central IL (Champaign, McLean, Sangamon, Macon, Vermilion, Coles, Douglas, Ford, Piatt) | Employer establishments | 18483 | F03-S011 | A |
| 9-county central IL | Insurance agency establishments (competitors / acquisition targets) | 390 | F03-S011 | A |
| 9-county central IL | Specialty trade + building contractors | 1520 | F03-S011 | A |
| 9-county central IL | Physician + dentist + other health practitioner offices | 980 | F03-S011 | A |
| Illinois | Insurance agency establishments (4,414 with <5 employees; 950 with 5-9) | 5855 | F03-S012 | A |
| Illinois | Specialty trade contractor establishments | 18790 | F03-S012 | A |
| US | Insurance agency establishments (99,079 with <5 employees) | 135100 | F03-S012 | A |
| US | Independent P&C agencies (Big I 2026) | 37000 | F03-S027 | B |
| US | Insurance brokerage M&A deals 2025 | 854 | F03-S042 | B |
| Champaign-Urbana MSA | Insurance sales agent median wage 2025 (employees: 100) | 53050 | F03-S013 | A |

**Notes:** Reachable organic market: 1,520 contractors and 980 healthcare offices within ~1 hour. A part-time producer needs only 20-40 new accounts a year, so demand is not the constraint; credibility, X-date timing and selling hours are. Captives are dense locally: page 1-2 of YellowPages Champaign insurance listings are dominated by COUNTRY Financial (Bloomington-based), State Farm (Bloomington HQ), American Family, Allstate, Shelter and Farmers. For phase 2, the 390 central-IL agency establishments include captives and life/health shops, so true independent P&C acquisition targets are perhaps 100-200 (E). Illinois direct premium was $37.8B in 2024 (team T04-S017, A, not re-fetched).


## Competitors

| name | pricing | positioning | weakness | source_id |
|---|---|---|---|---|
| Captive agents (COUNTRY Financial, State Farm, American Family, Allstate, Shelter, Farmers, Erie agents) - dozens of Champaign/Urbana listings | Carrier-set premiums; one carrier per agent | Local brand, personal lines + small commercial bundles; COUNTRY and State Farm are headquartered in Bloomington | Single-carrier: cannot remarket a contractor or med spa that one carrier declines or overprices; weak in specialty/contractor WC (E). Review data not gathered (U) | F03-S031 |
| Local independents (Prairieland Insurance Group, Rector, Sticklen, Dimond Bros/Heartland, Brya, GTPS, Insurance Providers Group, Dixon, Mitev) | Commission-based; carrier panels of ~15 carriers (Prairieland) | Generalist local service; Prairieland lists contractor and alarm-contractor niches | Generalist positioning, ageing producer base (Big I: producers 46-55 write ~half of new business in the smallest agency band); limited digital outreach (E) | F03-S036 |
| Gallagher (Champaign office, 301 N Neil St) and other nationals (Hub, Brown & Brown retail) | Commission + fees on mid-market | Mid-market/specialty, benefits consulting | Small accounts (<$5k commission) are low priority for national brokers (E) | F03-S038 |
| Digital agencies (Insureon, Next, Hiscox direct) | Insureon median BOP $83/mo, WC $54/mo | Online quote for micro businesses (<5 employees) | No local claims/advocacy or audit help; weaker for 10-50-employee contractors and specialty healthcare | F03-S024 |
| PE-backed acquirers (Brown & Brown 43 acquisitions 2025; 854 US deals 2025; Acrisure, Hub, BroadStreet, Inszone) | Platforms pay 14.34x EBITDA upfront for platforms, 11.50x average (Q4 2025) | Compete for the same retiring-owner books in phase 2 | Tuck-in multiples 'already under pressure - may soften further'; they underweight sub-$500k books, leaving room for a local buyer at 1-2x commissions (E) | F03-S014 |

## Customer acquisition

### Channels ranked

| channel | why | cost_per_month | expected_conversion | grade |
|---|---|---|---|---|
| Walk-ins + manual phone calls to published business main lines of contractors and practices to collect X-dates and dec pages (licensed only for solicitation) | Cheapest, works without a network, builds a renewal-date pipeline; contractors are reachable early morning/late afternoon | 60 | ~20-25% of conversations give an X-date; ~15-25% of quoted X-dates bind (E) | E |
| Employer agency's leads and renewals (as licensed CSR/producer-trainee) | Fastest route to first commissions, mentorship and carrier access; Reagan: 41% of leading firms pay salary + commission to unvalidated producers | 0 | Agency-dependent (U) | B/E |
| Centres of influence: CPAs, commercial lenders, contractor suppliers, dental/PT equipment vendors, practice consultants | Industry-standard source of commercial referrals; no referral fees to unlicensed people allowed (215 ILCS 5/500-80) - reciprocal referrals only | 40 | 1-2 referrals per active COI per year (E) | E |
| Niche associations/trade events (Home Builders Association of East Central Illinois, Illinois State Dental Society component, AmSpa) | Credibility through specialisation; associations are how niche brokers acquire | 50 | U | E |
| Cold email/LinkedIn to practice managers and contractor owners (CAN-SPAM compliant) | Supplements calls; low cost | 0 | 1-3% meeting rate (E) | E |

### Funnel

**Touches per week:** 40

**Reply or connect rate:** 0.25

**Meeting rate:** 0.2

**Close rate:** 0.2

**Cycle days:** 120

**Grade:** E

**Notes:** 40 touches/week (8-10 h) -> ~10 conversations -> ~2 dec-page reviews -> ~1 quote/week -> ~0.2-0.3 binds/week once X-dates mature. Cycle depends on the renewal date: 30-365 days, median ~120 (E). Expected ~1-1.5 new small-commercial accounts/month part-time in year 1 after the first 3-4 months of pipeline-building. Unverified; this is exactly what the $1k test measures.



## Regulatory assessment

| requirement | authority_or_statute | founder_can_do_at_19 | cost_usd | source_id |
|---|---|---|---|---|
| Illinois resident insurance producer licence, Property + Casualty lines (age >=18; 20 h prelicensing per line with 7.5 h classroom/webinar; pass General + State exams for each line within 90 days; apply via NIPR >=5 days after passing) | 215 ILCS 5/500-30; Illinois Department of Insurance; Pearson VUE | yes | 215 | F03-S002 |
| Exams: General + State for Property and for Casualty ($92 per line pair if ordered together; $92 each if separate) | Pearson VUE Illinois handbook rev 09/2026 | yes | 184 | F03-S004 |
| Prelicensing education (approved provider) | 215 ILCS 5/500-30; IDOI | yes | 279 | F03-S005 |
| No selling, soliciting or negotiating for commission before licensed; no commissions to/from unlicensed persons; renewal commissions only if licensed at time of sale | 215 ILCS 5/500-20, 5/500-80 | yes | 0 | F03-S030 |
| Continuing education: 24 h per renewal cycle incl. 3 h ethics (classroom/webinar); licence expires end of birth month ~2 years after issue | IDOI; 50 Ill. Adm. Code 3119 | yes | 100 | F03-S019 |
| Business-entity producer licence for his own agency, with a designated responsible licensed producer | 215 ILCS 5/500 (Article XXXI); NIPR | yes |  | F03-S003 |
| Producer (broker) bond $2,500 or 5% of premiums brokered (max $50,000) when placing business with insurers he has no agent contract with | IDOI producer requirements | yes |  | F03-S001 |
| Carrier appointments (direct) - carriers appoint only agencies with volume/experience; start-up access via aggregator sub-codes | Contractual (carriers/aggregators) | needs partner | 0 | F03-S021 |
| Agency E&O insurance (required by aggregators/carriers in practice) | Contractual | yes | 780 | F03-S026 |
| Employment covenants: non-compete void unless earnings >$75k ($80k from 2027); non-solicit void unless >$45k ($47.5k from 2027) | 820 ILCS 90/10 (Illinois Freedom to Work Act) | yes | 0 | F03-S018 |
| Telemarketing: TCPA/national DNC (no autodialers/prerecorded calls to cell phones without consent); Illinois telephone-solicitation rules; CAN-SPAM for email | 47 U.S.C. 227 / 47 CFR 64.1200; 15 U.S.C. 7701 et seq. (not re-fetched this session) | yes | 0 |  |
| Anti-rebating/inducement and fiduciary handling of premium funds; surplus-lines placements through a licensed wholesaler (own surplus lines licence $400 optional) | 215 ILCS 5/151; Article XXXI; NIPR fee schedule (team-verified, T04-S001) | yes | 0 | F03-S003 |
| SBA 7(a) for acquisitions: independent agents eligible; 10% equity; DSC 1.25 (Initial) / 1.15 (Business Expansion); intangibles max 10 years; >=20% owners personal guarantee; all owners US citizens/nationals | SBA SOP 50 10 8.1 (eff. 2026-10-01); 13 CFR 120.110(d) | needs partner |  | F03-S017 |
| Optional later: Life & Health licence for small-group benefits (20 h each line + exams) | 215 ILCS 5/500-30 | yes | 400 | F03-S002 |

## Operations and fulfilment

### Steps

| step | who | hours_per_unit | tools |
|---|---|---|---|
| Prospect list build (niche, X-date field, published main line, address) | Founder | 0.05 | Census CBP counts, YellowPages/association directories, Google Sheets |
| Walk-in / phone conversation -> X-date + permission to review dec pages | Founder (licensed) | 0.25 | Phone, printed one-pager |
| Coverage review of dec pages; gap memo | Founder; mentor at employer agency in phase 1 | 1.5 | ACORD apps, carrier appetite guides |
| Submission/marketing to carriers (via employer agency or Smart Start online submission; ~24 h carrier response) | Founder | 2.0 | Smart Choice platform / agency rater |
| Proposal + bind + certificates | Founder | 1.5 | E-signature, carrier portals |
| Annual servicing (endorsements, certificates, audits, claims advocacy, renewal remarket) | Founder until ~150 accounts, then CSR | 4.0 | Agency management system (pricing U), carrier service centres |
| Book purchase (phase 2): sourcing, valuation, carrier book-transfer, seller introduction letters, retention tracking | Founder + lender + attorney | 120 | Live Oak/other SBA lender, M&A counsel |

### Tools

| tool | price | purpose |
|---|---|---|
| Kaplan Illinois P&C prelicensing (live-online) | $279-349 | Licence education |
| Pearson VUE exams (Property + Casualty, General+State pairs) | $184 | Licence exams |
| Illinois producer licence via NIPR | $215 + NIPR transaction fee (U) | Licence |
| Smart Choice Smart Start | $0 fees; 30% commission share | Carrier access without direct appointments |
| Agency E&O | ~$65/month average (Insureon) to $1-3k/yr (E) | Professional liability |
| Agency management system / comparative rater (e.g., EZLynx, HawkSoft) | U (not published/verified) | Policy records, servicing |
| Google Sheets/CRM | $0 | X-date pipeline |


## Unit economics

**Price per unit:** Base small-commercial account ~$8,500 annual premium (E) x ~14% commission = ~$1,190 to the agency; ~$833 after a 30% aggregator share (~$900 with 3% annual premium growth, used in model as $75/month)

**Variable cost per unit:** ~5% of commission for tools/fees (~$45/yr), plus ~4 h/yr of servicing time (founder or CSR at ~250 accounts per CSR)

**Gross margin pct:** 0.95

**Cac:** $50 cash (mileage/printing) + ~10-15 founder hours per bound account (E) = ~$300-400 if time is costed at $25-30/h

**Ltv:** 85% annual retention -> ~6.7-year expected life -> ~$5,700 undiscounted / ~$3,700 at a 10% discount rate of agency-retained commission (E)

**Payback months:** 4

**Grade:** C/E

**Notes:** Commission rate (A: Goosehead 10-K), aggregator share (C: Smart Choice), retention (A: Goosehead 85% client / 90% premium; Brown & Brown ~15-yr account life). Account size is the swing factor: Insureon micro-accounts (BOP $83/mo + WC $54/mo) give only ~$200-400 of commission a year, while a 10-20-employee contractor gives $2-8k (E). Targeting larger niche accounts is the single most important economic choice. As an employee-producer he earns only his split (29-39% of agency commission) and does not own the book. Monthly owner profit targets (agency-owned book, base $900/account/yr, ~95% margin before fixed costs and staff): $5k/month needs ~80 accounts with no staff (~$72k commissions); $10k/month ~150 accounts; $25k/month ~400-450 accounts with 1-2 CSRs (~$400k commissions); $50k/month ~$900k-1M commissions, realistic only with acquisitions.


## Decision-critical numbers re-verified

| claim | team_value | verified_value | changed | source_id | grade |
|---|---|---|---|---|---|
| Minimum age for Illinois producer licence | 18 (T04, A); 'believed 18, unverified' (T22) | 18 ('at least 18 years of age'; NIPR: 'at least eighteen (18) years old') | False | F03-S002 | A |
| Prelicensing hours | 20 h per line, 7.5 h classroom/webinar | Same; P&C needs Fire + Casualty = 40 h | False | F03-S001 | A |
| Exam fees | U ('~$100-200') | $92 per exam; General+State pair for one line $92 if ordered together; P&C = two lines -> ~$184; passing score 70; pass both within 90 days | True | F03-S004 | A |
| Prelicensing course price | U ('~$150-300') | Kaplan Illinois P&C $279-349 | True | F03-S005 | C |
| All-in licensing cost | $400-700 (E) | ~$690-760 ($279-349 course + $184 exams + $215 licence + small NIPR fee) | True | F03-S003 | A/C |
| Commission rates | 10-20%; Goosehead 14% new / 12% renewal | Confirmed verbatim in Goosehead FY2025 10-K | False | F03-S006 | A |
| Retention | 85% client / 90% premium; ~15-yr account life | Confirmed (Goosehead 10-K; Brown & Brown 10-K 'generally average approximately 15 years', 2025 deals 14 yrs) | False | F03-S007 | A |
| Aggregator split for a start-up | U (assumed 70-90% to agency) | Smart Choice Smart Start: agent receives 70%, no fees, no premium volume requirement; own book; free to leave after a year | True | F03-S008 | C |
| Young producer ramp | ~50% fail; validate ~22 months; book $334k yr3, $648k yr5; splits 39%/29% | Confirmed. Caveats: study is 2009, full-time survivors at median-$23M agencies; under-24 hires 24.1 months; yr1 book $80.7k, yr2 $192k | False | F03-S010 | B |
| Agency valuation multiples | 11.50x upfront, platforms 14.34x; fold-ins 1.0-2.5x commissions | Confirmed (MarshBerry Q4 2025; Ad Astra page updated 2026-06-12); MarshBerry adds tuck-in multiples 'under pressure' | False | F03-S014 | B/C |
| SBA financing of book/agency acquisitions | 10-15% equity (D, T04); 10% non-waivable, DSC 1.25 (A, T22) | 10%; 'Life Insurance Companies (but not independent agents)' ineligible, i.e. agents eligible; customer lists/goodwill financeable up to 10 years; Business Expansion (2+ fiscal years, same 4-digit NAICS) DSC 1.15 with lender-waivable equity | True | F03-S017 | A |
| Agency E&O cost | $1.5-3k/yr (E) | Insureon average $65/month (~$780/yr) for insurance agencies; $1-3k plausible for commercial-lines start-up (E) | True | F03-S026 | C |
| Retiring owners without succession | Industry owner age ~51; perpetuation need implied | Big I 2026: 87% of agencies have a perpetuation tool or plan; 57% cite market access as top concern | True | F03-S027 | B |
| Local competitive density | not quantified | Champaign County 91 insurance-agency establishments; 9-county 390; Illinois 5,855; US 135,100 | True | F03-S011 | A |

## The 28 research questions

**1. What is sold.** Placement and service of commercial P&C insurance (GL, property/BOP, WC, commercial auto, umbrella, cyber, professional liability) for small contractors and healthcare practices. Later, ownership of the renewal-commission book, then acquired books.

**2. Who pays.** Carriers pay commission out of the premium paid by the business. Under an aggregator, the aggregator remits the agency's 70% (C). As an employee he is paid by the agency (salary and/or split).

**3. Why they pay.** Businesses must buy WC (statutory), plus GL and auto required by contracts, landlords and lenders. Carriers outsource distribution to agents and pay 10-20% of premium (A).

**4. Problem solved.** Correct coverage at a competitive price, fast certificates, audit/claims advocacy, and annual remarketing across several carriers, which captives cannot do.

**5. Purchase frequency.** Annual renewal; commission recurs every year the account stays (85% client / 90% premium retention at Goosehead, A).

**6. Competitors.** Captives (COUNTRY, State Farm, AmFam, Allstate, Shelter, Farmers, Erie agents); local independents (Prairieland, Rector, Sticklen, Dimond Bros, Brya, GTPS, IPG); Gallagher Champaign; digital (Insureon, Next, Hiscox); for acquisitions, PE platforms (Brown & Brown 43 deals in 2025; 854 US deals).

**7. How successful companies acquire customers.** Producer prospecting by X-date (cold calls, walk-ins), centres of influence (CPAs, lenders, suppliers), niche associations, cross-selling, and acquisitions. Best Practices agencies invest 1.5-2.0% of revenue in new producers (B).

**8. Actual market prices.** Commission 14% new / 12% renewal average, 10-20% range (A). Selling expense by line: CMP 21.7%, OL 19.1%, comm auto 16.1%, WC 14.3%, med prof 13.1% (A, includes other acquisition cost). Micro-business premiums: BOP $83/mo, WC $54/mo, contractors' WC $179/mo (C). Book fold-ins 1.0-2.5x commissions; agencies 5-8x EBITDA (C); average agency deal 11.5x, platforms 14.34x (B).

**9. Gross and net margins.** Gross margin on own-agency commission ~95% before people; agency EBITDA margins 23-31% by size band, top-quartile small agencies 42.5% (B). For the founder in years 1-3, profit is essentially his own wage.

**10. Sales cycle.** Quote 1-4 weeks, but binding waits for the renewal date: 30-365 days (median ~120, E). Book purchase 3-9 months; SBA agency acquisition 6-12 months.

**11. Licences/insurance.** P&C producer licence (18+, ~$690-760 all-in, A/C); CE 24 h/2 yrs; entity licence for own agency; E&O (~$780-3,000/yr); producer bond if brokering without an agent contract; carrier appointments or aggregator. A 19-year-old can hold all of these.

**12. Difficulty of establishing credibility.** Hard. Owners hesitate to hand $20-60k premiums to a 19-year-old. Mitigants: work under an established agency brand; niche specialisation; his science/medical fluency with practices; fast service. Renaissance requires prior P&C experience; SIAA says start-ups succeed with 2+ years licensed (C).

**13. Initial capital.** ~$700-900 to get licensed and start as an employee/sub-producer. ~$2-4k to open his own aggregator-backed agency (entity licence, E&O, system) (E).

**14. Capital to scale.** Organic: <$25k. Roll-up: $50-100k for the first micro-books (seller-financed); $150-500k equity for SBA agency acquisitions; $1-5M+ for a regional platform (E, anchored to SBA 10% equity and 5-8x EBITDA prices).

**15. What $1,000 validates.** Whether he can (1) pass the exams, (2) obtain a written producer/aggregator agreement as a 19-year-old student, and (3) turn ~300 touches into X-dates, dec-page reviews and 2-3 bound accounts (real paid premiums) in 90-120 days.

**16. What invalidates.** Exam failure twice. No agency or aggregator will contract with him. <8 dec-page reviews from 300 touches. Quote-to-bind <10% on 10+ quotes. Or he cannot sustain ~10 h/week without hurting premed grades.

**17. Founder hours.** Year 1: 10-15 h/week in term plus ~40 h/week in summer. Validation takes ~22-24 months full-time for successful young producers (B); part-time, expect 4-6 years to a $100k book unless he goes full-time.

**18. Can employees do it.** Yes. Servicing by CSRs (~250 accounts each, E); new-unvalidated producers can be hired, but ~50% fail and take ~22-40 months to validate (B). Acquisitions bring staff with them.

**19. Recurring?.** Yes: annual renewals, ~85-90% retention.

**20. What stops replication.** Little stops entry: licensing is cheap and there are 135,100 agency establishments in the US. Defensibility comes from client relationships, niche expertise, carrier appointments/volume and the owned book, which can be sold at 1-2.5x revenue.

**21. Operational risks.** E&O claims from coverage gaps; aggregator/carrier terminating access; contractor clients failing in a construction downturn; servicing overload during the school term; book ownership disputes with an employer.

**22. Likely bottleneck.** Founder selling hours (premed conflict), then credibility/carrier access, then acquisition financing (SBA needs historical cash flow and a US-citizen guarantor).

**23. What extra capital unlocks.** Book purchases convert capital into renewal cash flow at ~1-2x commissions (payback 2-4 years before integration savings). SBA acquisitions; CSR hires to free founder selling time. Producer hires are slow and ~50% fail.

**24. Recession performance.** Resilient, but not immune. Insurance is mandatory/contractual. Payroll- and sales-rated premiums (WC, GL) shrink in recessions and contractor failures raise attrition. Hard markets raise premiums and commissions. Credit for acquisitions tightens.

**25. Failure modes.** Never validates (the ~50% producer failure rate); stays part-time and the book stalls under 50 accounts; writes only micro-accounts ($200-400 commission each); leaves an employer with nothing because the book is agency-owned; overpays for a book whose clients leave with the retiring owner.

**26. Exit.** Sell the book to a local agency or aggregator member at 1.0-2.5x commissions. Sell an agency at 5-8x EBITDA (C), or 11-14x at platform scale (B). Most PE buyers want sellers to roll equity and accept 12-24-month earn-outs.

**27. Skills built even if it fails.** Licensed B2B selling, risk/coverage analysis, small-business finance, cold prospecting, negotiation, M&A/SBA financing. The client base doubles as a map of local owner-operated businesses for later non-insurance acquisitions.

**28. Can it generate capital for a larger venture.** Yes, slowly. A $1M commission agency at ~30% margin yields ~$300k/yr of cash that can service acquisition debt. The book is a saleable asset (~$1-2.5M) usable as equity for a larger venture, but not within 3-5 years unless he works full-time.

## The $1,000 validation challenge

### Spend items

| item | usd | why |
|---|---|---|
| Kaplan Illinois P&C prelicensing (live-online package) | 279 | Required 40 h (Fire + Casualty) incl. 7.5 h live per line; cheapest verified price |
| Pearson VUE exams: Property General+State and Casualty General+State (order each pair together) | 184 | Required; $92 per pair |
| Illinois producer licence via NIPR | 215 | Required; without it he cannot solicit or be paid commission |
| NIPR transaction fee (amount not published on page) | 20 | Budget placeholder (U) |
| Mileage for ~60 in-person contractor/practice visits in Champaign-Urbana-Savoy-Rantoul | 120 | Walk-ins are the main channel |
| Printed one-pagers/leave-behinds (after licensing, with agency branding) | 40 | Credibility at walk-ins |
| Unspent reserve (exam retake $92 if needed) | 142 | Do not spend unless an exam must be retaken |

### Day1

- Enrol in the Kaplan IL P&C live-online package and block 40 h across winter break
- Build a sheet of 30 local agencies (prospects.csv rows) with a column for whether each writes commercial lines and contractor/healthcare niches
- Build a list of 150 contractors and healthcare practices (prospects.csv + directories) with an X-date column. No solicitation before licensing.
- Read Smart Choice Smart Start/FAQ, SIAA and Renaissance Launch requirements; write down the questions to ask about splits, book ownership, E&O and eligibility for a 19-year-old

### Week1

- Finish ~20 h of coursework
- Book both exam pairs (General+State ordered together for each line) for weeks 2-3
- Send applications or letters to 10-15 agencies for a licensed part-time CSR/producer-trainee role for spring 2027 (hourly + new-business split + written book-vesting clause)
- Ask the ISU Katie School and the Independent Insurance Agents of Illinois about young-agent/intern postings (public info only)

### Month1

- Pass both exam pairs; apply on NIPR 5+ days later
- Get at least 1 written offer: an agency producer/CSR agreement with split terms, or Smart Start acceptance terms in writing
- Once licensed: 100 touches to contractors/practices, 25 conversations, 15 X-dates, 5 dec-page reviews

### Day90

- 300+ touches, 60+ conversations, 40+ X-dates, 15+ dec-page reviews, 8+ quotes
- 2-3 bound accounts or signed broker-of-record letters (real premium paid by clients)
- A signed agency or aggregator agreement with written split and book terms
- Log hours per stage to compute accounts per 10 h

**Continue if:** By day 120: licensed AND a signed agency/aggregator agreement with written split AND >=3 bound accounts (or 2 bound + 2 BOR letters) worth >=$1,500 of first-year agency commission AND >=40 X-dates AND quote-to-bind >=20% AND study commitments intact at <=12 h/week.

**Pivot if:** Contractors/practices engage (>=15 dec-page reviews) but no agency offers terms -> open own entity via Smart Start. An agency offer exists but quote-to-bind <10% on >=10 quotes -> switch niche (contractors <-> healthcare) or take the salaried CSR wage path for 12 months to learn. Accounts are all micro (<$300 commission) -> retarget 10-50-employee firms.

**Kill if:** Fails an exam pair twice; OR by day 150 no agency/aggregator agreement AND <8 dec-page reviews from >=300 touches; OR the premed GPA/MCAT plan cannot coexist with 10 h/week (then park until graduation; the licence stays valid with 24 h CE).

**Why this tests real demand:** Bound policies mean the client paid a real premium and the carrier pays a real commission; broker-of-record letters are signed agreements. A written producer/aggregator contract is a signed commercial agreement with price terms (split). None of these can be faked with a website or LLC.


## Proving backing-worthiness

**Smallest credible demonstration:** Within ~24-30 months, show audited carrier/aggregator commission statements proving: (a) an own-agency book of >=$75-100k annual commissions built organically; (b) >=88% account retention over 12+ months; (c) one seller-financed micro-book purchase ($25-50k of commissions, bought at <=1.75x) still retaining >=90% of premium 12 months after close. Only (c) proves that more capital makes more profit; (a) and (b) prove he can sell and keep clients.

**Accelerate vs subsidise:** Capital accelerates only when it buys existing renewal streams: books or agencies at 1-2.5x commissions / 5-7x EBITDA, with measurable retention and SBA/seller financing. It subsidises when it pays for salaried producers (~50% failure, 22-40 months to validate) or marketing before the founder has proven his own close rate. $10k: not useful yet. $50-100k: accelerates (micro-book purchase), once carrier access and servicing are proven. $500k: accelerates as SBA equity for a ~$2-3M agency (~$400-500k EBITDA before ~$280-330k/yr debt service), after 2 fiscal years of agency history. $1M: 2-3 deals. $5M+: a regional platform, only after a $1M+ EBITDA base exists. Uncle money must enter as equity or gift at the acquisition stage, never to fund losses.


## Recession behaviour

Revenue is relatively defensive. Coverage is legally or contractually required, and renewals continue at ~85-90%. But exposure-rated premiums (WC payroll, GL sales/receipts) fall, contractor failures rise in construction downturns, and med-spa demand is cyclical. In a 2008-type downturn expect organic book shrinkage of perhaps 5-15% (E) rather than collapse. Hard insurance markets raise premiums and commissions. Acquisition credit tightens and broker multiples compress: MarshBerry's broker index fell 21% from its March 2025 peak (B), and on 9 Feb 2026 broker stocks sold off on AI-disintermediation fears (B).

## Failure modes

- Premed schedule leaves <8 h/week of selling, and the book stalls below ~50 accounts (most likely failure; pessimistic scenario)
- Never validates: ~50% of producer hires fail (Reagan, B)
- Writes only micro-accounts (Insureon-type BOP $83/mo), so commission per account is $200-400 and the book never covers his time
- Book owned by the employer agency; he leaves with nothing. The non-solicit is void below $45k earnings, but taking an employer's clients would burn local reputation and future acquisition relationships
- Aggregator changes terms or terminates access; carriers decline the niche (med-spa professional liability is a hard market)
- E&O claim from a coverage gap (e.g., missing additional-insured or WC class error)
- Overpays for a book whose clients follow the retiring owner; retention <80% makes the book worth only 1.0-1.5x
- SBA debt service in a soft market or broker-multiple compression; personal guarantee exposure
- AI/embedded-insurance distribution compresses small-commercial commissions over 10-20 years (U)

## Exit path

**Path:** Sell the book or agency to a local agency, aggregator member or PE-backed consolidator. At ~$1M+ EBITDA, recapitalise with a PE platform with rollover equity, or keep it as a cash-yielding holding.

### Comps

| deal_or_benchmark | multiple | source_id | grade |
|---|---|---|---|
| Small book fold-ins <~$1M revenue | 1.0-2.5x commissions | F03-S015 | C |
| $2-10M EV agencies | 5-8x adjusted EBITDA (personal 5-7x; commercial 7-10x; specialty/benefits 9-12x) | F03-S015 | C |
| MarshBerry Q4 2025 average agency deal | 11.50x EBITDA upfront; 15.48x with max earnout | F03-S014 | B |
| MarshBerry Q4 2025 platform deals | 14.34x upfront; 18.41x max | F03-S014 | B |
| Brown & Brown purchased customer accounts | Amortised over ~15 years (implied durable retention) | F03-S007 | A |
| BizBuySell small-business deals <$1M (all industries) | 2.30x SDE | F03-S046 | B |
| Live Illinois agency/book listings | U - listing sites returned 403 | F03-S047 | U |


## Realistic ceiling

Organic only, owner-operated after going full-time: ~$300-500k of commissions and ~$120-250k owner SDE by years 8-10 in the base/optimistic band. Base case reaches only ~$300k of revenue by year 10 if part-time years and producer-hire losses are included. With acquisitions: $1-3M EBITDA by year 12-15 is plausible for a competent full-time operator (E). At 8-12x that is $8-36M of enterprise value. $60M of founder net worth would need a ~$5-7M EBITDA platform sold at 10-12x with most of the equity retained: possible, but a low-probability outcome (E).

## Pathway C (capital engine -> larger enterprise)

1) Licence and producer apprenticeship, building skills, a track record and X-date data. 2) An owned aggregator-backed niche agency (capital generator, $5-15k/month owner earnings when full-time). 3) Seller-financed micro-books, then SBA Business-Expansion acquisitions of whole agencies (this is where outside capital, including conditional uncle equity, becomes rational). 4) A regional commercial platform (contractors + healthcare niches) that either sells at 11-14x or keeps compounding. A healthcare niche can later become a program/MGA, where delegated-authority firms trade at 13.9x upfront / 19.4x max (team source T04-S024/S037, B, not re-fetched). 5) The client base of hundreds of local owner-operated businesses becomes proprietary deal flow for non-insurance acquisitions (T22 holding-company path).

## What would make this recommendation wrong

- Smart Choice or other aggregators will not contract with a 19-year-old student with no experience (Renaissance requires P&C experience; SIAA prefers 2+ years)
- No Champaign-Urbana agency will hire a part-time licensed student with any book-ownership path, and Smart Start's 70% is restricted for new principals
- Real small-commercial accounts he can win average <$400 commission (micro-business mix), making the organic phase a sub-minimum-wage job
- He remains on the premed track: selling time stays <8 h/week and the model's base (0.6 FTE from year 2) never happens
- Retiring owners overwhelmingly sell to PE platforms at prices above 2.5x revenue, closing the 'small local buyer' arbitrage (87% have perpetuation plans per Big I)
- AI/embedded distribution or carrier direct channels materially cut small-commercial commissions within 10 years
- SBA tightens further or rates rise so DSC fails at 5-7x EBITDA prices

## Launch kit

**Cold call script:** [Only after licensing; manual dial to the published business main line; no autodialer] 'Hi, this is [Name] with [Agency], an independent insurance agency here in Champaign. I specialise in [contractors / dental and therapy practices]. I'm not calling to quote today. Two quick questions: when does your workers' comp and general liability renew, and are you happy with how fast you get certificates? [Listen.] Many [contractors] I talk to are paying for the wrong WC class codes or missing additional-insured wording their GCs require. If I took a look at your declarations pages about 60 days before your [month] renewal, I could tell you in writing whether anything's missing and shop it with several carriers. No cost and no obligation. Would it make sense to drop by for 15 minutes the week of [date]?'

### Cold emails

- Subject: Your [month] renewal - quick coverage check for [Company]

Hi [Name], I'm a licensed independent agent in Champaign working with [contractors/practices] in Champaign County. Independent means I can quote several carriers, unlike a single-company agent. About 60 days before your renewal I do a free written review of your current policies: WC class codes, additional-insured and waiver wording, cyber and EPLI gaps. Then I tell you whether shopping makes sense. Would a 15-minute review before your [month] renewal be useful? [Name], [Agency], [licence #], [physical address]. Reply 'no' and I won't email again.
- Subject: Re: [month] renewal

Hi [Name], following up once. The most common issue I find in [trade] policies is [e.g., subcontractor payroll picked up at WC audit]. A short review now can prevent a surprise audit bill. Want me to stop by [day]? [signature + opt-out]
- Subject: Closing the loop

Hi [Name], I'll assume the timing isn't right. If it helps, I've put your renewal month on my calendar and will check in 60 days before it. If you ever need a certificate turned around same-day, I'm at [phone]. [signature + opt-out]

**Linkedin message:** Hi [Name], I'm a licensed independent insurance agent in Champaign focusing on [dental/therapy practices / contractors]. I'm building relationships with local [practice managers/owners], not pitching. Would you be open to a 10-minute call about what you wish your current agent did better?

**Voicemail:** Hi [Name], [Name] with [Agency] in Champaign. I work with local [contractors/practices] on workers' comp and liability renewals. I'd like to know your renewal month so I can offer a free coverage review beforehand. [Phone], again [phone]. Thanks.

### Discovery questions

- When do your policies renew (WC, GL, auto, property, professional)?
- Who is your current agent and carrier, and how long have you been with them?
- How quickly do you get certificates of insurance when a GC/landlord asks?
- Have you had a WC or GL audit bill you didn't expect?
- Any claims in the last 3 years, and how was claims help?
- Headcount and payroll by role; subcontractor use (contractors)
- Procedures offered and licensing/medical-director arrangements (med spas); do you store patient data electronically (cyber)?
- What would make you switch agents, apart from price?

### Objections

| objection | response |
|---|---|
| You're too young / I've had my agent 20 years | Totally fair. I'm not asking you to switch, just to let me check the policy against what your contracts require. If your agent has it right, I'll tell you so in writing. |
| Just send me a quote | I can, but carriers price better with your dec pages and loss runs, and I need to make sure we're comparing the same coverage. Can I pick up copies? |
| My brother-in-law does my insurance | Understood. Keep him. If you ever need a second opinion on the WC class codes before an audit, I'm happy to look. |
| Price is all I care about | Then the review is still worth it: wrong class codes and missing subcontractor certificates are the most common causes of overpaying at audit. |
| I'm locked in until renewal | No problem. I'll note your renewal month and reach out 60-90 days before it. |

**Proposal outline:** 1) Current program summary (carrier, limits, premium). 2) Gaps found, with contract/lease requirements cited. 3) Market results: 2-4 carrier options side by side (premium, limits, deductibles, key exclusions). 4) Recommendation and why. 5) Service commitments (same-day certificates, audit prep, claims advocacy, mid-term check-in). 6) Next steps: application signatures, binding date, BOR letter if needed. 7) Licence # and agency disclosures.

### Suppliers or partners

| name | role | source_id |
|---|---|---|
| Smart Choice Agents (Smart Start) | Carrier access without appointments, 70% split | F03-S008 |
| SIAA (Agency FOUNDATION) | Alternative start-up network | F03-S020 |
| Renaissance Alliance (Launch) | Chicago-based network for experienced start-ups (phase 2) | F03-S022 |
| Ironpeak | Profit-sharing alliance once direct appointments exist | F03-S023 |
| Kaplan Financial Education | Prelicensing | F03-S005 |
| Pearson VUE | Exams | F03-S004 |
| Live Oak Bank | Book/agency acquisition lender | F03-S028 |
| Prairieland Insurance Group / Rector / Sticklen / Dimond Bros / Gallagher Champaign | Potential employer-mentor agencies | F03-S031 |
| ISU Katie School of Insurance | Industry network/internship route | F03-S039 |

### Software stack

| tool | price | purpose |
|---|---|---|
| Google Sheets (X-date CRM) | $0 | Pipeline by renewal month |
| Smart Choice platform (if own agency) | $0 fees; 30% commission share | Commercial submissions, binding |
| Employer agency's management system/rater (phase 1) | $0 to him | Quoting/servicing |
| Own agency management system (phase 2, e.g. EZLynx/HawkSoft) | U - not verified | Records, servicing, compliance |
| E&O policy (phase 2) | ~$780-3,000/yr (C/E) | Professional liability |

**Student weekly schedule:** ~15 h/week in term. Tue + Thu 6:45-8:45 am: contractor calls and shop walk-ins (owners are in the office before job sites), 4 h. Fri 1-4 pm: healthcare practice walk-ins/calls (avoid patient-heavy mornings), 3 h. Mon + Wed 8-9:30 pm: dec-page reviews, carrier submissions and proposals, 3 h. Sat 9 am-12 pm: list-building, follow-up emails, CRM update, 3 h. Sun 1 h: weekly metrics and next week's X-date targets. 1 h buffer for servicing and certificates. If employed by an agency, swap the Saturday and evening blocks for 6-8 h of paid CSR shifts. During exam weeks drop to 5 h of servicing only. Summer: 35-40 h/week of full production.

### Weekly metrics

| metric | target |
|---|---|
| Touches (calls + walk-ins + emails) | 40 |
| Conversations with decision-makers | 10 |
| New X-dates captured | 5 |
| Dec-page reviews done | 2 |
| Quotes/proposals delivered | 1 |
| Accounts bound (rolling 4-week) | 1 per month in term, 3-4 per month in summer |
| First-year agency commission written (rolling 4-week) | >=$800 in term |
| Hours worked vs study plan | <=15 h; GPA plan intact |

### First 10 actions

- Decide honestly whether insurance is a 5-10-year commitment or a summer experiment, because it changes everything below
- Enrol in the Kaplan IL P&C live-online course ($279) during winter break
- Schedule the Property and Casualty General+State exam pairs (order each pair together: $92 each)
- Apply on NIPR for the $215 licence 5+ days after passing
- Shortlist 10 local agencies (Prairieland, Rector, Sticklen, Dimond Bros, Gallagher Champaign, etc.) and apply for licensed part-time CSR/producer-trainee roles
- Negotiate in writing: hourly pay, new/renewal split on accounts he originates, vesting/buy-back of his book, and no non-solicit (void under $45k anyway)
- Pick one niche (contractors first) and build a 150-business X-date list from Census-sized directories
- Start 40 touches/week once licensed; log every stage
- After 6-12 months, request Smart Start terms in writing and compare them with staying employed
- Track the day-120 continue/pivot/kill numbers and report them with commission statements as the first proof for any backer

