# F10: Employee-to-owner (apprenticeship-to-acquisition) of a central-Illinois pest-control route business via SBA 7(a) Owner Buyout, then tuck-in roll-up

_Compiled by the coordinator from the deep-dive analyst's structured output (deep_dive.json) because analysts could not write prose files in this environment. Grades: A primary, B association/research, C press/company, D forum/listing, E estimate, U unknown. Source ids refer to research/deep_dives/F10/sources.jsonl and deliverable 14._

## Analyst's summary (verbatim hand-back)

## F10 deep dive: employee-to-owner pest-control buyout, then roll-up

**Verdict: weakened compared with the team's view.** The SBA rules the team relied on are real, and the insider route is in some ways better than they said. But three findings from primary sources make this a 5–10 year career path rather than a source of capital in the next 3 years:
- **The local pool of targets is tiny.**
- **Big consolidators pay about twice what SBA loan maths allows a young buyer to pay.**
- **The 24-month employment clock clashes directly with premed.**

It is still the most credible way for this founder to end up owning a route-based platform.

All four files are in `/home/user/sandbox/atlas-60m/research/deep_dives/F10/`:
- `deep_dive.json` (all schema keys and all 28 answers)
- `model_spec.json` (all 43 parameters; it builds cleanly with `tools/build_model.py`)
- `sources.jsonl` (39 sources)
- `prospects.csv` (40 organisations)

### What I re-checked against live primary sources

**1. SBA SOP 50 10 8.1 (effective 2026-10-01), read in the downloaded document (A, F10-S001).**
- **First-time purchase ("Initial Acquisition"):** the buyer must put in 10% of total project cost, and this "cannot be reduced or eliminated." A seller note counts towards that 10% only if it receives no payments for the whole life of the SBA loan, and then for at most half of it.
- **Earnouts:** banned.
- **Seller after the sale:** in an Initial Acquisition or Business Expansion the seller may only consult, for up to 24 months.
- **"Owner Buyout" by an employee:** confirmed. A single owner may sell 100% to "an individual who has been employed for at least 24 months preceding the application." The SOP elsewhere says "actively participating … for at least the last 24 consecutive months."
- **New details the team missed on Owner Buyout:**
  - The 10% equity is based on the purchase price, not total project cost.
  - The lender may reduce or waive it, but only if the business has enough liquidity and did not have negative net worth at its last year-end.
  - No quality-of-earnings report is required.
  - Debt-service coverage must still be 1.25x.
  - The seller-departure rule is written only for Initial Acquisition and Business Expansion, so the seller can stay on as an employee.
  - Someone with less than 24 months' employment can buy less than 50% only. Otherwise Initial Acquisition rules apply.
- **Where the equity can come from:**
  - Unborrowed cash, including a gift, counts without limit. So the uncle's gift is the clean route.
  - A minority investor below 20% gets no distributions except for taxes until the loan is repaid.
  - Anyone lending on full standby cannot also take equity.
- **Guarantees and eligibility:**
  - Every owner of 20% or more gives an unlimited personal guarantee.
  - All owners must be US citizens or nationals; green-card holders are not eligible.
  - No minimum years of experience are stated. The lender must simply describe the buyer's "industry experience and management team."
- **Rates and fees:**
  - Maximum rate is prime plus 3% for loans over $350k, which is 10.00% today; plus 4.5% for $250–350k; plus 6% for $50–250k.
  - The upfront guaranty fee is about $23k on an $876k loan.
- **Prime rate:** 7.00% on the Federal Reserve H.15 release for Nov 27 – Dec 3, 2026 (A).

**2. Illinois licensing, from IDPH pages and forms (A).**
- **Technician exam and certification:**
  - The exam costs $75 and needs 70% to pass. Certification renews every 3 years with 9 credit hours.
  - The owner does not need to be certified, but the business must employ at least one certified technician.
- **Working uncertified:** allowed under supervised on-the-job training, with the company's certified technician reviewing the service records. So he can be paid from his first job.
- **Business licence:** $250 per location per year, and it is not transferable when ownership changes; the buyer needs a new licence before operating. Operating unlicensed carries a $1,000 initial fine.
- **Insurance minimums:** $100k per person / $300k per occurrence bodily injury plus $50k property damage, or a $350k combined limit.
- **Scale:** about 750 licensed business locations and about 2,600 certified people in Illinois.
- **Minimum age is still unknown.** The form asks for age and a high-school diploma or GED but states no minimum. The statute site (ilga.gov) returned 503 errors and the Cornell mirror was blocked, so I could not read the Act itself (logged as F10-S039).

**3. How big the local market really is (Census, A).**
- **2022 Economic Census, pest control:**
  - US: 13,928 firms with $19.9B in receipts.
  - Illinois: 335 firms, 404 establishments, $540M in receipts.
  - Champaign-Urbana metro area: only 5 establishments with employees, $7.67M combined receipts and 66 employees — and several of those are Orkin, Terminix or Rentokil branches.
  - Bloomington $8.7M, Decatur $3.0M, Springfield $11.4M, Peoria $24.1M.
- **2023 County Business Patterns:**
  - Illinois has 395 pest establishments; only 55 have 20 or more employees.
  - Champaign County has 5.
- **2023 Nonemployer Statistics:** Illinois has at least 267 one-person pest firms averaging about $41k in receipts.

**4. Owner age (Census Annual Business Survey 2023, A).**
- 51.3% of US employer-firm owners are 55 or older; in Illinois it is 53.5%.
- In US building services (the closest published category to pest control) it is 44.9%.
- This upgrades the team's grade-C advocacy-group figure to grade A.

**5. What strategic buyers actually pay (company filings, A; the multiples are my derivation, grade E).**
- **Rentokil:**
  - 2024: 36 businesses for $232M against about $158M of annualised revenue, roughly 1.5x revenue.
  - 2025: 36 businesses for $115M against about $64M, roughly 1.8x revenue.
  - I estimated annualised revenue as pro-forma revenue minus reported revenue plus the in-year contribution.
- **Rollins:**
  - Bought Saela for $207.2M.
  - Paid $130.1M for 25 other businesses in 2025.
  - Confirmed: revenue $3.76B, 6.9% organic growth, 52.8% gross margin, 22.7% adjusted EBITDA margin, about 75% recurring revenue.
- **Why this matters:** for small-company margins, 1.5x revenue is roughly 6–9x EBITDA, against the team's assumed 3–4x. If a young SBA buyer matched 1.5x revenue on a $1.2M-revenue firm, debt-service coverage would be about 0.70x, well short of the 1.25x required. He only wins sellers who accept about half the strategic price because they value legacy, their staff or continuity.

**6. Other checks.**
- **BizBuySell Q3 2026 multiples:** confirmed at 2.30x cash flow for deals under $1M and 3.73x over $1M (B).
- **Technician pay (BLS, May 2025):** Illinois pest-control workers average $22.84 an hour ($47,510 a year); Champaign-Urbana $22.14 an hour (A).
- **Search-fund outcomes:** the Yale finding that solo searchers without an MBA had a 0% median return is confirmed, but it rests on only 14 cases (B).

### The five numbers that matter most
1. **Champaign-Urbana's whole employer pest market is $7.67M across 5 establishments** (A). The founder will probably have to target Peoria, Springfield or Bloomington, or work for a second employer.
2. **Strategic buyers pay about 1.5–1.8x revenue for add-on businesses** (E, derived from A). The SBA price ceiling is about 0.75–0.85x revenue (3.0–3.5x SDE, i.e. cash flow before the owner's pay).
3. **Owner Buyout needs at least 24 months of employment first**, but the lender can then waive the 10% equity (A). Whether part-time student work counts is not defined; ask lenders.
4. **Deal maths for a likely local platform** (E from A inputs):
   - $1.2M revenue and $300k SDE, bought at 3.0x SDE: $900k price, $876k loan at 10.0%, about $139k a year in debt service.
   - Cash flow after a $110k general-manager salary is $190k, so coverage is 1.37x and passes.
   - At 3.5x SDE coverage is 1.18x and fails.
5. **The founder's pay while he serves the 24 months is about $22.84 an hour** (A). The apprenticeship is self-funding, but it is a wage, not profit.

### Model (`model_spec.json`)
- **What a "customer" is:** a $100k-a-year block of route revenue.
- **The employment years** are a revenue-free launch lag of 84 / 54 / 36 months (pessimistic / base / optimistic), with his wage kept outside the model.
- **Workarounds for the template:**
  - Acquisition debt service sits in the capital-spending percentage (12% of revenue in the base case).
  - Business overheads sit in the admin percentage, because the template would otherwise charge fixed costs during the employment years.
  - The buyer's cash equity sits in startup spending: $90k / $45k / $0.
- **Caveat:** the template adds acquired revenue as a steady monthly flow, so the first two years after the purchase are understated. I included a separate calculation of the actual purchase in the model notes.
- **Results:**
  - **Base:** revenue about $4.5M, SDE about $0.93M and EBITDA after a market manager's wage about $0.84M by year 10 (founder about 29). Owner earnings reach $1M a year at about month 119. Enterprise value is about $4.2M at 5x before roughly $2M of acquisition debt.
  - **Pessimistic:** never reaches $25k a month of SDE within 10 years, and cash stays negative.
  - **Optimistic:** about $3.4M EBITDA by year 10, needing outside equity.

### $1,000 test
- **Spend:**
  - $75 IDPH exam and $15 photos.
  - About $560 mileage for in-person visits to 30 central-Illinois owners.
  - $300 for one attorney hour to review a non-binding right-of-first-offer letter, spent only once an owner agrees in principle.
  - $50 held in reserve.
- **What it tests (real commitments, not a website):**
  - A paid trainee job offer.
  - A passed certification exam.
  - At least 8 of 30 owners aged 55+ open to a succession conversation.
  - A written, non-binding succession-intent letter with a right of first offer from his employer.
- **Continue** if he has a paid role at an independent within 60 days, passes the exam within 90 days, at least 8 of 30 owners are open, and his employer signs the intent letter.
- **Pivot** if:
  - his employer has a successor or is talking to a strategic buyer: move to a second independent within 12 months;
  - only 3–7 of 30 owners are open: widen to other metro areas or to fire and life-safety;
  - only chains hire him: take the job for training, knowing chain tenure does not count towards buying an independent.
- **Kill** if:
  - he has no paid role within 90 days;
  - fewer than 3 of 30 owners are open;
  - every owner anchors on strategic prices (4x SDE or more, or 1.2x revenue or more);
  - he will not commit to at least 24 months of substantial work at one independent before about age 23.

### Backing
- **Smallest credible demonstration:**
  - 24 months or more at one firm, at least 12 of them running routes and pricing;
  - a signed letter of intent at 3.3x normalised SDE or less, with a full-standby seller note;
  - a lender term sheet showing historical coverage of 1.25x or better after a market manager's salary;
  - tax returns reconciled by an independent accountant.
- **When the uncle's money helps:**
  - A $45–100k gift then accelerates the purchase. It must never be used to make an under-covered deal bankable; that would be subsidy, and the personal guarantee puts the risk on the founder.
  - $0.5–1M helps only after two full fiscal years of results post-purchase.
  - $5M or more is "not useful yet."

### Biggest risk
He spends 2–4 years as an employee and then the owner sells to Rollins or Rentokil at about twice the SBA-financeable price, or hands the business to family. The premed conflict and the unlimited personal guarantee at about 24 are close behind.

### Gaps (labelled E or U in the files)
- Not retrieved:
  - Illinois statute and admin code: ilga.gov returned 503.
  - IDPH business lookup: blocked by a firewall.
  - PCT magazine: blocked by bot protection.
  - BizBuySell and BizQuest: 403.
  - SBA loan-level data: 404.
  - Census API: now needs a key, so I used the static data files instead.
- Not found anywhere: small-firm customer churn, a pest-specific SDE multiple, Illinois non-compete law (820 ILCS 90, unverified) and fire/life-safety licensing.
- `prospects.csv` holds public business information only, and no owner is labelled as retiring. Chain branches are included but marked as competitors or likely bidders, not targets.

## Verdict vs team view

weakened

## Why

The SBA mechanics the team relied on hold up, and on two points they are better than the team said. SOP 50 10 8.1 lets a lender reduce or waive the 10% equity in an Owner Buyout by an employee with 24+ months' tenure, and Owner Buyouts need no QoE (A, F10-S001). Three new primary-source findings weaken the case as the founder's route to capital. (1) The local target pool is tiny. The 2022 Economic Census shows Champaign-Urbana MSA has only 5 employer pest-control establishments with $7.67M combined receipts and 66 employees; Champaign County CBP 2023 also shows 5 establishments. Several of those are Orkin/Terminix/Rentokil branches. All of central Illinois (C-U, Bloomington, Decatur, Springfield, Peoria) has about 43 employer establishments and ~$55M receipts (A, F10-S014/S012). (2) Strategic buyers pay roughly twice what SBA math supports. Rentokil paid $232M for tuck-ins with ~$158M annualised revenue in 2024 (~1.5x) and $115M for ~$64M in 2025 (~1.8x) (E derived from A, F10-S018). A $1.2M-revenue / $300k-SDE firm bought at 1.5x revenue gives an SBA DSCR of ~0.7x, versus 1.37x at 3.0x SDE. The young buyer therefore wins only sellers who accept about half the strategic price. (3) The 24-month employment clock, and realistically full-time work, conflicts directly with premed. Base case: buyout at ~24, ~$0.84M EBITDA after market wage by ~29 (model). It remains the best credibility-building path into a roll-up, but it is a 5-10 year career path, not a capital generator in the next 3 years.

## Business model

Phase 1 (now to ~month 54): get IDPH technician certification ($75 exam, 70% pass mark). Work for pay as a technician at an independent central-Illinois pest-control company whose owner has said in conversation that they have no successor: part-time (~10 h/week) during term, full-time in summers and after graduation. Within 6-12 months, ask for responsibility for a route, then scheduling, pricing and commercial accounts. Openly propose a staged succession and secure a non-binding letter of intent with a right of first offer. Phase 2 (after >=24 consecutive months of employment): buy 100% from the single owner under SBA 7(a) 'Owner Buyout' (A, F10-S001). Terms: price ~2.5-3.5x SDE; 10% equity of purchase price, which the lender may reduce or waive, with up to half on a full-standby seller note; historical DSC >=1.25x; 10-year amortisation; an unlimited personal guarantee. Get a new IDPH business licence at change of ownership, because the licence is not transferable (A, F10-S009). Phase 3 (from ~2 full fiscal years after close): buy 1-3-truck owner-operators in the same 4-digit NAICS within the same routes under SBA 'Business Expansion' (DSC 1.15x, equity waivable) or with seller notes. Route density raises margin. Add mosquito, wildlife and termite lines and hire 1-3 sales reps. If the employer instead sells to a strategic, has a family successor, or will not discuss succession, switch employer within 12 months. The skills (licensing, routing, pricing, commercial compliance) transfer.

## Ideal customer profiles

| name | firmographics | pain | budget_evidence | source_ids |
|---|---|---|---|---|
| ICP-1 Platform target / employer: independent central-IL pest-control company | NAICS 561710; $0.8-3M revenue; 8-25 employees; residential + commercial recurring book; one owner aged 55+ with no named successor (to be learned in conversation, never assumed); located in C-U, Bloomington, Decatur, Springfield or Peoria MSAs. Pool: Illinois CBP 2023 has 53 establishments with 10-19 employees and 49 with 20-49, including chain branches. C-U MSA has 5 employer establishments with $7.67M receipts (2022). | Succession with no family buyer; selling to a strategic means the brand disappears and staff are integrated or cut; technician hiring; the owner is still running routes at 60+. | The 'purchase' is the business itself. Sellers expect 2.30x SDE (<$1M deals) to 3.73x (>$1M deals) in broker-sold transactions (B, F10-S019). Strategics paid ~1.5-1.8x revenue (E from A, F10-S018). They already pay technician wages: Illinois mean $22.84/h (A, F10-S016). | ["F10-S012", "F10-S014", "F10-S015", "F10-S016", "F10-S018", "F10-S019"] |
| ICP-2 Tuck-in: owner-operator or 1-3-truck pest route | Illinois has 219 pest establishments with <5 employees (CBP 2023) and >=267 nonemployer pest firms averaging ~$41k receipts (2023). Example: Moultrie County Pest Control, where the owner is the technician (C, F10-S031). | Too small for Rollins/Rentokil; the owner's labour is the profit; no exit except closing. | Sub-$1M deals sell at 2.30x SDE median, at 93.6% of ask (B, F10-S019). For a route with SDE mostly equal to owner wage, the realistic price is closer to a multiple of recurring revenue (U; no primary source). | ["F10-S012", "F10-S013", "F10-S019", "F10-S031"] |
| ICP-3 Alternative vertical: fire & life-safety inspection / alarm monitoring | Recurring annual inspection/monitoring route businesses: Getz Fire Equipment (since 1957), George Alarm (since 1957), Illini Fire Equipment. Illinois has 187 security-systems-services establishments (NAICS 561621, CBP 2023). | Same succession problem; code-mandated inspections give recurring demand. | Not verified this run (U). Licensing for fire sprinkler/alarm work in Illinois (Office of the State Fire Marshal) was not researched. | ["F10-S012", "F10-S035", "F10-S036"] |

## Initial offer

To the employer-owner, stated openly: 'I will work for you as a technician now, learn every route, earn certification, and take work off you. If after two years we both want it, I would like the chance to buy the company at a fair price, financed by an SBA loan and a seller note, so you get paid, your name stays, your people keep their jobs, and you can stay on as long as we agree.' To end customers after close: recurring general pest service at $37-50/month or bi-monthly/quarterly plans, plus termite, mosquito and wildlife add-ons.

## Pricing

**Our price:** Customer side: keep the acquired firm's price list; benchmarks $37/month (Plunkett's starting price) to $50/month (Gef monthly), $60 bi-monthly, $150 initial. Acquisition side: offer 2.5-3.2x normalised SDE (about 0.6-0.8x revenue), with 5% of price on full-standby seller note and an optional consulting agreement for the seller (an Owner Buyout seller may stay as an employee; the 24-month consulting cap applies to Initial Acquisition/Business Expansion).

**Rationale:** SBA DSC 1.25x on historical cash flow, after a market GM salary, caps the price at ~3.3-3.5x SDE at a 10% rate. Above that the loan does not work. The insider's edge is trust and continuity, not price.

### Competitor prices

| competitor | price | source_id | grade |
|---|---|---|---|
| Plunkett's Pest Control (Champaign/Decatur/Springfield) | Year-round residential from $37/month incl. free call-backs | F10-S022 | C |
| Gef Pest Control (Urbana) | $50/month monthly; $60 every other month; $150 initial; $150 one-time; bed bugs $100/room | F10-S023 | C |
| Rollins (all brands, national) | Revenue $3.76B over >2M customers implies < ~$1,900/customer/yr blended residential + commercial | F10-S017 | A |
| Orkin / Terminix / Fox Champaign branches | Not published online (U) | F10-S024 | D |
| Strategic acquirers (price paid for businesses) | Rentokil ~1.5x (2024) and ~1.8x (2025) annualised acquired revenue; Rollins 25 tuck-ins $130.1M total consideration in 2025 (multiples undisclosed) | F10-S018 | E |


## Market evidence

### Counts

| geo | metric | value | source_id | grade |
|---|---|---|---|---|
| US | Employer pest-control firms / establishments / receipts / employees (NAICS 561710, 2022) | 13,928 firms; 16,402 establishments; $19.90B receipts; 147,561 employees; payroll 36% of receipts | F10-S014 | A |
| Illinois | Employer pest-control firms / establishments / receipts (2022) | 335 firms; 404 establishments; $540.1M receipts; 3,784 employees | F10-S014 | A |
| Illinois | Pest-control establishments by size (CBP 2023) | 395 total: 219 <5 emp, 67 5-9, 53 10-19, 49 20-49, 6 50-99 | F10-S012 | A |
| Illinois | Licensed structural pest control business locations / certified individuals (IDPH) | ~750 licensed locations (+60 non-commercial); ~2,600 certified individuals | F10-S004 | A |
| Illinois | Nonemployer pest-control firms (2023) | >=267 with $11.1M receipts (~$41k average) | F10-S013 | A |
| Champaign-Urbana MSA | Employer pest-control establishments / receipts / employees (2022) | 5 establishments; $7.67M receipts; 66 employees (CBP 2023 Champaign County: 5 establishments, 66 employees) | F10-S014 | A |
| Central IL MSAs | Employer pest establishments and receipts (2022) | Bloomington 6 / $8.67M; Decatur 6 / $3.04M; Springfield 9 / $11.42M; Peoria 17 / $24.12M; C-U-Danville CSA receipts $11.32M | F10-S014 | A |
| Illinois | Owners of employer firms aged 55+ (ABS 2023) | 53.5% all sectors (US 51.3%); IL sector 56: 50.5%; US NAICS 5617 building services: 44.9% | F10-S015 | A |
| Illinois / C-U MSA | Pest control workers employed and mean wage (BLS OEWS May 2025) | IL 2,470 at $22.84/h ($47,510/yr); C-U MSA 30 at $22.14/h; US 102,620 | F10-S016 | A |
| Illinois | Other route trades, establishments (CBP 2023) | Landscaping 5,034; plumbing/HVAC contractors 4,070; security systems services 187 | F10-S012 | A |

**Notes:** The serviceable acquisition market for an insider buyer is the handful of independents he can work for. Assume ~45 central-IL employer establishments, of which perhaps 15-25 are independents with $0.8M+ revenue (E: total MSA receipts / establishment count, after removing chain branches). With ~50% of owners aged 55+ (ABS) and maybe 5-10% of those transitioning in a given year (E), the founder can realistically pursue 1-3 genuine succession situations over 2-4 years. End-customer demand is not the constraint. Rollins grew organically 6.9% in 2025 (residential +5.0%, commercial +7.6%), and ~75% of its revenue is recurring (A, F10-S017). IDPH counts ~750 licensed locations against CBP's 395 employer establishments. The gap is consistent with many micro and nonemployer licensees (E).


## Competitors

| name | pricing | positioning | weakness | source_id |
|---|---|---|---|---|
| Rollins (Orkin; Fox Pest Control, which has a Champaign location; Northwest, HomeTeam, Saela, etc.) | Not published locally; ~$1,900/customer/yr blended (A-derived) | Largest US consolidator; 26 acquisitions in 2025, 94 in 3 years; 22.7% adj. EBITDA margin | Buys 'high quality, profitable businesses with strong leadership'. Small owner-operators below its threshold are left to individual buyers. Weakness for customers not verified (no review data retrieved). | F10-S017 |
| Rentokil Initial (Terminix Urbana branch; Presto-X commercial, Champaign) | Pays ~1.5-1.8x annualised revenue for tuck-ins, partly contingent on revenue/profit targets | Second global consolidator; 36 acquisitions per year in 2024 and 2025 | $358M termite damage claim provision at end-2025, showing legacy warranty liabilities; contingent consideration shifts risk to sellers. That gives an honest local buyer something to pitch. | F10-S018 |
| PE-backed platforms and Anticimex | U | Compete with strategics 'for high-quality, founder-led businesses' (sell-side advisor's description) | Advisor-run auctions favour the highest bidder. An employee insider avoids auctions only if the owner chooses not to run one. | F10-S020 |
| Plunkett's Pest Control (regional, family-owned 100+ years) | From $37/month residential | Large independent with Champaign, Decatur and Springfield offices | Low price anchor. A competitor and likely acquirer of local independents; succession intentions unknown (U). | F10-S022 |
| Small local independents (Gef, Patton, M&S, Illini, Integrated Pest Management) | $50/month (Gef) | Low-cost local service | Patton's founders left a larger firm after 7 years to start their own. Ex-employees who start up are also a churn threat to whoever owns the platform. | F10-S038 |
| Other would-be buyers: family successors, other employees, searchers | 2.30-3.73x SDE market (B) | Same SBA route | Searchers lack insider trust. Yale data show non-MBA solo searchers' median IRR is 0%, a warning that applies to the founder too. | F10-S030 |

## Customer acquisition

### Channels ranked

| channel | why | cost_per_month | expected_conversion | grade |
|---|---|---|---|---|
| In-person visits plus phone calls to independent pest-control owners in C-U and central IL, asking for a paid technician-trainee job (and, once employed, an explicit succession conversation) | Small owners hire through word of mouth and walk-ins. The insider path needs an employer first, and only owners can make the succession commitment. | $60-150 mileage (E) | Of 30 owners reached in 6 weeks: 8-12 real conversations, 1-3 paid-role offers (E) | E |
| Applying to posted technician jobs at independents and chains (Orkin, Terminix, Fox, Plunkett's) | Fastest route to certification, routes and pay. Chains are a fallback to build experience, but a chain will not sell its branch, so chain tenure does not count toward an Owner Buyout of an independent. | $0 | Unknown (U); technician demand is evident from 2,470 IL pest workers and constant hiring (E) | E |
| After certification: introductions from IDPH-approved CE seminars and local trade events (the Illinois Pest Control Association domain is parked, so association status is U) | Owners attend recertification training (9 credit hours per 3-year cycle, F10-S005) | $0-100 | U | E |
| Bankers, CPAs and brokers who know retiring owners (post-graduation, once he has 12+ months of industry tenure) | Owners consult their CPA first. A credible employee-buyer with SBA pre-qualification is a rare thing for a CPA to be able to offer a client. | $0 | U | E |
| Sell-side advisors / BizBuySell listings | Lowest priority: listed deals are auctioned to strategics and PE (Potomac claims >3/4 of advisor-led pest deals); the insider's edge disappears | $0 | Low (E) | C |

### Funnel

**Touches per week:** 20-25 owner calls/visits during the first 6 weeks; then 5/week

**Reply or connect rate:** 30-40% reach the owner/decision-maker (E)

**Meeting rate:** 30-40% of connects give a 10+ minute conversation (E)

**Close rate:** 10-15% of conversations lead to a paid trainee role offer. Separately, 20-30% of owners aged 55+ say they are open to a succession discussion in 2-5 years (E; the team's kill threshold was <5 of 100).

**Cycle days:** 14-45 days to a job; 24-36 months to a buyout application

**Grade:** E

**Notes:** No primary data exist on conversion for this approach. All figures are hypotheses to test with the $1k plan. Calling business main lines is legal; any email outreach must follow CAN-SPAM (identification, physical address, opt-out).



## Regulatory assessment

| requirement | authority_or_statute | founder_can_do_at_19 | cost_usd | source_id |
|---|---|---|---|---|
| IDPH Structural Pest Control Technician certification: General Standards exam (70% pass) plus restricted-use subcategory exams as needed; renew every 3 years with 9 credit hours | Structural Pest Control Act 225 ILCS 235; 77 Ill. Adm. Code 830; IDPH (statute text not retrievable, ilga.gov 503) | yes | 75 per exam application (non-refundable) | F10-S006 |
| Minimum age for certification: UNKNOWN (U). The IDPH application asks age, date of birth and HS/GED, but no minimum is stated on the form or pages read; the statute could not be retrieved. At 19 with a HS diploma he is very likely eligible, but this must be confirmed with IDPH. | 225 ILCS 235 / 77 IAC 830 (not read) | yes | 0 | F10-S006 |
| Working as an uncertified technician under on-the-job training (two supervised jobs of each type before working solo); the company's Certified Technician must review service records of uncertified technicians | 77 IAC 830.270, 830.820 (IDPH OJT record; 2015 Code amendments) | yes | 0 (employer) | F10-S010 |
| Commercial Structural Pest Control Business Licence per location; must employ at least one Certified Technician; renew annually by Dec 1; operating unlicensed = $1,000 initial fine | 225 ILCS 235; 77 IAC 830.710; IDPH form IL 482-0156 | needs partner | 250 per location per year | F10-S007 |
| Licence is NOT transferable on change of ownership; the new owner must obtain a new licence before operating | IDPH Change of Ownership form IL 482-0159 | yes | 250 | F10-S009 |
| Liability insurance minimums: $100k/person and $300k/occurrence bodily injury, $50k property damage, or $350k combined single limit; IDPH notified of cancellations | 225 ILCS 235 s.9; 77 IAC 830.250/260 | yes | Premium U (Rollins insurance & claims = 2.9% of revenue across COGS + SG&A) | F10-S008 |
| SBA 7(a) Owner Buyout: buyer employed >=24 months before application ('actively participating ... last 24 consecutive months'); otherwise Initial Acquisition rules apply (10% non-reducible equity, seller may not stay, QoE >= $3M) | SBA SOP 50 10 8.1 Appendix 15 (eff. 2026-10-01) | no | 0 | F10-S001 |
| SBA personal guarantee by every >=20% owner (unlimited); 100% of owners/guarantors must be US citizens or nationals with US principal residence (green-card holders ineligible) | SOP 50 10 8.1 Sec A Ch.1 Para F; Ch.5; 13 CFR 120.160 | yes | 0 | F10-S001 |
| SBA upfront guaranty fee 3% of guaranteed portion ($150k-700k loans), 3.5%/3.75% above $700k; max variable rate prime + 3% for loans >$350k (10.00% at prime 7.00%) | SOP 50 10 8.1; 13 CFR 120.214, 120.220; Fed H.15 | yes | ~$23.0k on an $876k loan (3.5% of the $657k guaranteed portion at the 75% guarantee; maximum fee, E) | F10-S001 |
| Restricted-use pesticides: federal FIFRA and the Illinois Pesticide Act (415 ILCS 60); pesticide storage near wells needs IEPA notice | FIFRA 7 USC 136; 415 ILCS 60; 415 ILCS 5/14.2 (from IDPH form) | yes | U | F10-S007 |
| Employee restrictive covenants: an employer may ask him to sign a non-compete or non-solicit. The Illinois Freedom to Work Act (820 ILCS 90) reportedly voids non-competes below an earnings threshold. NOT VERIFIED this run (ilga.gov down). | 820 ILCS 90 (unverified) | yes | 0 | F10-S039 |
| Termite warranty / damage-claim liabilities transfer with a stock purchase (Owner Buyout is typically a stock purchase or redemption). Needs diligence on retreat warranties and claims history. | Contract law; see Rentokil $358M termite claims provision | needs partner | Legal/accounting diligence ~$10-25k at deal time (E) | F10-S018 |

## Operations and fulfilment

### Steps

| step | who | hours_per_unit | tools |
|---|---|---|---|
| Study the IDPH General Standards manual (free) and sit the General Use exam | Founder | 25-40 h study (E) | IDPH manual, practice exam, fact sheets |
| Paid trainee technician: supervised OJT (2 jobs per site type), then a solo residential route | Founder as employee | ~10 h/week in term; 40 h/week in summers | Employer's truck, sprayers, routing software |
| Months 6-18: take over scheduling, pricing, commercial accounts (food handling, healthcare, schools); add subcategory exams | Founder | part of employment | Employer CRM; IDPH subcategory study texts |
| Months 12-24: succession proposal. Owner shares 3 years of tax returns; founder builds a normalised SDE; meet 2-3 SBA preferred lenders; draft LOI with ROFO | Founder + owner + owner's CPA | 40-60 h | Spreadsheet; attorney (~$300/h E) |
| Month 24+: Owner Buyout application. Business valuation by a qualified source if price > $350k; tax transcript verification; new IDPH licence; insurance certificate | Founder, lender, valuation firm, attorney | 80-120 h over 60-120 days (E) | SBA forms via lender; IDPH change-of-ownership form |
| Post-close: keep technicians and customers (retention calls to top commercial accounts, seller introduction letters), route-density mapping, price review | Founder as owner/GM | full-time | Routing/CRM software (price U) |
| Tuck-ins: identify 1-3-truck operators inside existing routes; asset purchase of customer lists, retain owner-technician where possible | Founder | 100-200 h per deal (E) | Seller note templates; SBA Business Expansion |

### Tools

| tool | price | purpose |
|---|---|---|
| IDPH General Standards Manual and practice exam | $0 | Certification |
| Truman's Scientific Guide to Pest Control Operations (IDPH recommended text for subcategory A) | ~$100 (E, not verified) | Subcategory exam |
| Spreadsheet CRM (Google Sheets) | $0 | Owner pipeline tracking |
| Pest-control field-service software (e.g. PestPac, FieldRoutes, GorillaDesk) | U (not verified) | Post-close routing/billing |


## Unit economics

**Price per unit:** Residential account: $37-50/month list ($444-600/yr) (C, F10-S022/S023). Model block = $100k annual recurring revenue (~170-230 accounts).

**Variable cost per unit:** ~50% of revenue (technician labour, chemicals, fleet, field insurance). Rollins 47.2% (A); US small-firm payroll is 36% of receipts (A, F10-S014).

**Gross margin pct:** ~50% (Rollins 52.8%, A)

**Cac:** Acquired account: price paid ~0.75x annual revenue at 3.0x SDE, i.e. ~$330-450 per residential account; strategics pay ~1.5-1.8x revenue (~$700-1,000/account). Organic CAC: U.

**Ltv:** ~$1,500-2,100 gross margin per account over a 6-8 year average life (E; churn not verified)

**Payback months:** ~18 months on gross margin at the SBA buyer's price; ~36 months on SDE (3x SDE multiple); ~43 months at strategic prices (E)

**Grade:** E

**Notes:** SDE (before owner pay) ~20-25% of revenue for a well-run independent; EBITDA after a market GM salary ~15-20% (E; Rollins adj. EBITDA 22.7%, A). Monthly owner profit targets need these platform sizes (SDE before debt service, E): $5k/month = ~$0.3M revenue route (mostly owner wage); $10k/month = ~$0.6M; $25k/month = ~$1.2-1.5M; $50k/month = ~$2.5-3M (platform + 3-5 tuck-ins). Deal check (E from A inputs): $1.2M revenue / $300k SDE at 3.0x = $900k price, SBA loan ~$876k at 10.0% for 10 years = ~$139k/yr; EBITDA after $110k GM salary $190k; DSCR 1.37. At 3.5x SDE the DSCR is ~1.18 for this smaller firm, failing 1.25x. At 1.5x revenue (strategic price) the DSCR is 0.70.


## Decision-critical numbers re-verified

| claim | team_value | verified_value | changed | source_id | grade |
|---|---|---|---|---|---|
| SBA Initial Acquisition minimum equity | 10% of total project, cannot be waived; seller note <= half, full standby | Confirmed: 10%, 'cannot be reduced or eliminated'; seller debt counts only if no P&I for the term of the 7(a) loan, limited to half | False | F10-S001 | A |
| Owner Buyout path for an employee | Employee with >=24 months buying 100% from a single owner; lender may reduce/eliminate 10% equity; seller may stay on | Confirmed, with nuances. Equity is 10% of PURCHASE PRICE (not project cost), reducible or waivable only if the borrower has sufficient liquidity and no negative net worth at the last FYE, and no dedicated working capital in any 7(a) loan for 90 days. DSC 1.25x (same as Initial Acquisition). No QoE required. A non-24-month buyer may only take <50%. The seller-departure rule is written for Initial Acquisition/Business Expansion, so an Owner Buyout seller may stay as an employee. | True | F10-S001 | A |
| SBA interest rate | Prime 7.00% + 2.75% = 9.75% (E) | Prime 7.00% confirmed (H.15, Nov 27-Dec 3 2026). Maximum variable spreads: +3% (>$350k loan, 10.00%), +4.5% ($250-350k, 11.5%), +6% ($50-250k, 13.0%), +6.5% (<=$50k). Small tuck-in loans cost 11.5-13%. | True | F10-S002 | A |
| Small-business sale multiples | <$1M deals 2.30x SDE, >$1M 3.73x (B) | Confirmed: 2.30x (median CF $123k) and 3.73x (median CF $559k); service median CF $157,378; 78% of buyers expect SBA financing | False | F10-S019 | B |
| Price strategics pay for pest tuck-ins | Add-ons ~3-4x EBITDA (E) | Rentokil: $232M for ~$158M annualised acquired revenue (2024, ~1.5x revenue) and $115M for ~$64M (2025, ~1.8x). Annualised revenue = pro-forma minus reported plus in-year contribution. At 20-25% margins that is ~6-9x EBITDA, roughly 2x what an SBA buyer can pay. | True | F10-S018 | E |
| Rollins economics | Revenue $3.76B; organic 6.9% + acquisitions 4.1%; GM 52.8%; adj. EBITDA 22.7%; 75% recurring; 26 deals | Confirmed. Also: cost of services 47.2% (employee 31.0%); SG&A 30.1% (selling & marketing 12.9%); Saela $207.2M; 25 other 2025 deals $130.1M total; 21,946 employees (~$171k revenue/employee) | False | F10-S017 | A |
| Owner-age supply | 'over half of employer firms have owners over 55' (C, Project Equity) | Census ABS 2023: 51.3% of US employer-firm owners are 55+, 53.5% in Illinois; IL sector 56 50.5%; US NAICS 5617 (building services) 44.9% (16.5% aged 65+) | True | F10-S015 | A |
| Size of the local target pool | Not quantified ('fragmented') | C-U MSA: 5 employer pest establishments, $7.67M receipts, 66 employees (2022); IL: 404 establishments / 335 firms / $540M; only 55 IL establishments have 20+ employees (CBP 2023) | True | F10-S014 | A |
| Illinois licensing | Business must employ >=1 certified technician, carry insurance, annual licence; age minimum U | Confirmed. Exam $75; business licence $250 per location; insurance minimums $100k/$300k BI + $50k PD or $350k CSL; licence non-transferable at change of ownership; uncertified employees may work under OJT plus CT record review; ~750 licensed locations, ~2,600 certified individuals. Age minimum still U (statute site down). | True | F10-S004 | A |
| Technician pay during the apprenticeship | Not given | BLS May 2025: Illinois pest control workers mean $22.84/h ($47,510/yr); C-U MSA $22.14/h with 30 employed | True | F10-S016 | A |
| Platform deal DSCR | SDE $400k @3.0x: DSC 1.52 at 9.75% | At 10.0%: $400k SDE @3.0x is DSCR ~1.57 (at the 1.25x+ standard); a more realistic local platform of $300k SDE @3.0x is 1.37; @3.5x 1.18 (fails) | True | F10-S001 | E |

## The 28 research questions

**1. What is sold.** What is sold: first his labour (technician wages), then the purchase of an existing pest-control company. After close, the company sells recurring general-pest, termite, mosquito, wildlife and commercial IPM services.

**2. Who pays.** Who pays: during employment, the employer pays his wage. At buyout, the SBA lender (~85-90%), the seller (standby note) and the founder or a family gift (equity) fund the price. After close, homeowners, landlords, restaurants, food plants, healthcare and schools pay for service.

**3. Why they pay.** Why: owners need a succession buyer who preserves their name and staff. Customers need pest control for health, code and inspection compliance; it is mostly recurring (Rollins 75%, A).

**4. Problem solved.** Problem solved: an owner exit without an auction to a consolidator, and continuity for employees and customers. For customers: pests, termite protection, and commercial compliance records (77 IAC 830 recordkeeping).

**5. Purchase frequency.** Purchase frequency: the acquisition is one-off; service is monthly, bi-monthly or quarterly recurring, plus annual termite renewals.

**6. Competitors.** Competitors: for deals, Rollins (26 deals in 2025), Rentokil-Terminix (36), Anticimex, PE platforms, family successors and other employees. For customers in C-U: Orkin, Terminix, Fox, Presto-X, Plunkett's, TLC, Weldon, American Pest Control, Gef, Patton, Mosquito Hero.

**7. How successful companies acquire customers.** How incumbents acquire: customers through door-to-door (Fox/Saela-style), search ads and referrals; Rollins spends 12.9% of revenue on selling & marketing. Consolidators acquire customers by buying firms: Rollins acquisitions added 4.1% of revenue growth in 2025.

**8. Actual market prices.** Market prices: residential $37/month (Plunkett's starting) to $50/month (Gef); $150 initial (C). Businesses: 2.30x SDE (<$1M deals) and 3.73x (>$1M) (B, all industries); Rentokil paid ~1.5-1.8x revenue (E from A).

**9. Gross and net margins.** Margins: gross ~50% (Rollins 52.8%, A); SDE ~20-25% and EBITDA after GM wage ~15-20% for a small independent (E); Rollins adj. EBITDA 22.7% (A). After acquisition debt service (~10% of revenue at 0.75x revenue and 10% interest), free cash flow is ~5-10% of revenue until the loans amortise.

**10. Sales cycle.** Sales cycle: 2-6 weeks to a job; 24-36 months to a buyout application; 60-120 days from LOI to SBA close (E).

**11. Licences/insurance.** Licences and insurance: IDPH technician certificate ($75 exam), which he can get as an employee (minimum age U). Business licence $250 per location; requires a certified technician; not transferable on sale. Insurance minimums $100k/$300k BI, $50k PD or $350k CSL. SBA: 24-month tenure, US citizenship, unlimited personal guarantee.

**12. Difficulty of establishing credibility.** Credibility: very hard as a 19-year-old outsider buyer and moderate as an employee. Being the person who has run the routes for 2+ years is the credibility. Lenders must document 'industry experience and management team' (no minimum stated).

**13. Initial capital.** Initial capital: ~$100-900 for the validation phase. At buyout, $0-90k cash equity for a ~$0.9-1.0M deal (lender may waive equity in an Owner Buyout), plus ~$10-25k diligence (E).

**14. Capital to scale.** Capital to scale: SBA loans up to $5M per borrower. Tuck-ins at 0.6-0.8x revenue need ~10% equity unless waived. Reaching ~$4.5M revenue (base year 10) means acquiring ~$3M+ of revenue for ~$2.2M+ of mostly debt-financed purchases (E).

**15. What $1,000 validates.** What $1,000 validates: (a) whether a paid trainee role at an independent can be won in <=60 days, (b) whether he passes the General Standards exam, (c) whether >=8 of 30 owners aged 55+ will discuss succession, (d) whether his employer will sign a non-binding ROFO / succession-intent letter within 12 months.

**16. What invalidates.** What invalidates: no paid role in 90 days; <3 of 30 owners open to succession talk; employer has a family successor or is in a sale process; he will not commit to full-time work by ~22; target SDE <$200k (cannot carry an SBA loan plus a manager); seller expects strategic pricing (>4x SDE).

**17. Founder hours.** Founder hours: 15 h/week in term (10 paid work, 5 outreach/study); 40-50 in summers; full-time from graduation. After close: 55-65 h/week (E).

**18. Can employees do it.** Can employees do it: yes. Technicians and CSRs run delivery. The founder must become GM and integrator; a hired GM is needed before a second platform.

**19. Recurring?.** Recurring: yes (Rollins ~75% recurring, 10% ancillary, 15% one-time).

**20. What stops replication.** What stops replication: little. Rollins itself says the market has 'low barriers to entry', and technicians like Patton's founders start rival firms. Moats are route density, commercial contracts, the licensed workforce and the relationship with the seller. The insider position itself cannot be copied by outsiders.

**21. Operational risks.** Operational risks: technician turnover; pesticide misuse incidents and claims; termite warranty liabilities; vehicle accidents; seasonality (Rollins Q1 revenue 18% below Q3); customer attrition after the founder-owner leaves.

**22. Likely bottleneck.** Likely bottleneck: a seller who will sell to him at an SBA-financeable price before a strategic gets in, and then his own management bandwidth during integration.

**23. What extra capital unlocks.** What extra capital unlocks: before 24 months of employment, nothing. At buyout, $45-100k of gifted equity makes the deal close. After 2 years post-close, $0.5-1M accelerates tuck-ins. More than that only after a $1M EBITDA record.

**24. Recession performance.** Recession: pest control is a necessity with recurring contracts (Rollins 75% recurring). Residential one-time, termite and mosquito add-ons are more discretionary. Historical small-firm recession data not verified (U).

**25. Failure modes.** Failure modes: no seller; seller sells to a strategic; overpaying; attrition after close; key-technician departures; debt-service squeeze in a bad season; personal guarantee exposure; founder burnout or premed conflict.

**26. Exit.** Exit: sell to Rollins, Rentokil, Anticimex or PE at ~1.5-1.8x revenue for quality books (E from A), or 3.73x SDE in broker deals >$1M (B). Or keep as a cash-flowing holding company.

**27. Skills built even if it fails.** Skills built even if it fails: field operations, licensing and pesticide compliance, route economics, pricing, commercial sales, hiring and managing technicians, SBA underwriting and M&A diligence. Chemistry knowledge transfers directly.

**28. Can it generate capital for a larger venture.** Can it generate capital for a larger venture: slowly. Base case ~$0.84M EBITDA after market wage by ~age 29, but most free cash goes to debt service for ~10 years. The equity value (~$4M EV at 5x, less ~$2M debt, E) is the capital, realisable by a sale to a strategic.

## The $1,000 validation challenge

### Spend items

| item | usd | why |
|---|---|---|
| IDPH General Use technician exam application | 75 | Certification is the entry ticket and a credibility signal to owners |
| 2x2 photographs on photographic paper for the application | 15 | Required by IDPH form |
| Mileage for in-person visits to ~30 central-IL pest firms (about 800 miles at ~$0.70/mile, E) | 560 | Owners hire and talk succession face to face; tests the real 'demand' (job offers, succession openness) |
| One hour with a small-business attorney to review a one-page non-binding ROFO / succession-intent letter, ONLY after an owner agrees in principle | 300 | Converts a verbal intent into a written agreement, the strongest evidence obtainable in 90 days |
| Reserve (do not spend unless needed) | 50 | Exam retake or photos; IDPH study materials are free online |

### Day1

- Download the IDPH General Standards Manual, practice exam and exam calendar; choose an exam date >=15 days out
- Build a sheet from prospects.csv of 30 independent firms (exclude chain branches as buyout targets, keep them as fallback employers)
- Write a 60-second phone introduction and a one-paragraph 'who I am' note (UIUC chemistry/econ, wants to learn the trade, available ~10 h/week in term and full-time in summer)
- Call 5 firms during business hours to ask whether they hire part-time technician trainees

### Week1

- 20-25 calls/visits to owners; log owner reachability, hiring need and willingness to talk
- Mail the IDPH exam application with $75
- Apply to posted technician jobs (independents first, chains as fallback)
- Study the General Standards manual 5 h

### Month1

- Sit the General Standards exam (target >=70%)
- Hold >=10 owner conversations; ask the discovery questions on succession
- Accept a paid part-time role, preferably at an independent whose owner says they have no named successor (ask; never assume)
- Start OJT: complete supervised jobs per the IDPH training record

### Day90

- >=120 paid hours worked; >=1 IDPH certificate; OJT sign-offs for residential work
- 30 owner conversations logged: count how many owners aged 55+ are open to a succession discussion within 2-5 years
- An explicit succession conversation with his own employer; written non-binding letter (intent to discuss sale to employee after >=24 months, ROFO) if the owner agrees
- One informational meeting with an SBA preferred lender to learn their Owner Buyout criteria (no application)
- Decide: commit to full-time work after graduation (or earlier) or stop

**Continue if:** Paid role at an independent within 60 days AND certification passed within 90 days AND >=8 of 30 owners (55+) open to a succession conversation AND own employer agrees in writing (non-binding) to discuss a sale to him after >=24 months.

**Pivot if:** Paid role obtained but the employer has a family successor, is talking to a strategic, or will not discuss succession: keep working (skills plus certificate) and move to a second independent within 12 months. OR 3-7 of 30 owners open: widen to Peoria/Springfield/Bloomington or fire/life-safety. OR only chains hire him: take the chain job for training, but the Owner Buyout clock only runs at the target business.

**Kill if:** No paid role within 90 days; OR <3 of 30 owners open to any succession conversation; OR he will not commit to >=24 months of substantial employment at one independent before ~age 23 (e.g. stays on the premed/medical-school track); OR every serious owner anchors on strategic pricing (>=4x SDE or >=1.2x revenue).

**Why this tests real demand:** The 'customers' of this path are the employer (who must pay him) and the seller (who must commit to sell to him). A paid job offer and a signed succession-intent/ROFO letter are real commitments with economic cost to the counterparty. A website, LLC or logo would prove nothing, and he cannot buy a business with $1,000.


## Proving backing-worthiness

**Smallest credible demonstration:** Four things together: (1) 24+ consecutive months of employment at one independent, including >=12 months running routes, scheduling and pricing; (2) a signed LOI to buy that company at <=3.3x normalised SDE with a full-standby seller note; (3) a lender term sheet showing historical DSCR >=1.25x after a market GM salary; (4) the owner's 3 years of tax returns reconciled by an independent accountant. Only at that point does the uncle's $45-100k gift or minority investment accelerate a deal that already works.

**Accelerate vs subsidise:** Before the 24-month mark, capital cannot buy anything; the SBA clock and the seller's trust are the constraints. At buyout, an equity gift accelerates closing but must never be used to make an under-covered deal (DSCR <1.25x) bankable. That would be subsidy, and the personal guarantee makes it the founder's risk. After 2 full fiscal years of post-close performance, $0.5-1M for tuck-ins accelerates. Large capital ($5M+) is 'not useful yet' and would push him into bidding against Rollins and Rentokil at ~1.5x revenue.


## Recession behaviour

Defensive. Commercial pest control is driven by health codes and inspections. Residential recurring plans are low-ticket ($37-50/month) and ~75% of Rollins revenue is recurring (A). One-time treatments, termite work and mosquito add-ons are more discretionary (E). The bigger recession risk is financial: an SBA-levered buyer with DSCR ~1.3x has little cushion if revenue falls 10% and technician wages rise. Small-firm recession performance data were not retrieved (U). The team's claim that Rollins grew through 2008-09 was not re-verified.

## Failure modes

- The employer never sells, sells to a strategic at ~1.5x revenue, or hands the firm to a family member after the founder has invested 2-4 years. Mitigation: ask early, get a written ROFO, switch employers within 12 months if the signals are negative.
- Premed conflict: the 24-month employment clock never starts, or he works only token hours that a lender will not accept as 'actively participating'.
- Overpaying: buying at >3.5x SDE breaches the 1.25x DSC and leaves nothing for the founder after debt service.
- Revenue attrition after the owner leaves; key technicians leave to start rivals (low barriers to entry; Patton example).
- Termite warranty and damage-claim liabilities inherited in a stock purchase.
- Unlimited personal guarantee on a ~$0.9-1.0M SBA loan at age ~24: a failed integration is personally ruinous.
- Local pool too small: C-U has 5 employer establishments; he may need to relocate to Peoria, Springfield or Bloomington.
- Licence gap: IDPH licence is not transferable; a closing without a new licence and a certified technician on staff halts operations ($1,000 fine per violation).

## Exit path

**Path:** (a) Hold as a cash-generating platform and keep compounding with tuck-ins; (b) sell to Rollins, Rentokil-Terminix, Anticimex or a PE-backed platform once EBITDA >= $1M and the book is dense and well documented; (c) recapitalise with PE as a regional platform CEO.

### Comps

| deal_or_benchmark | multiple | source_id | grade |
|---|---|---|---|
| Rentokil 2024: 36 businesses, $232M consideration for ~$158M annualised revenue | ~1.5x revenue | F10-S018 | E |
| Rentokil 2025: 36 businesses, $115M (incl. $25M deferred/contingent) for ~$64M annualised revenue | ~1.8x revenue | F10-S018 | E |
| Rollins/Saela 2025-04-01: $207.2M; $54.9M revenue contributed Apr-Dec (peak season) | ~2.8-3.8x revenue if annual revenue is $55-73M (annualisation uncertain) | F10-S017 | E |
| BizBuySell Q3 2026 closed deals >$1M (all industries) | 3.73x SDE | F10-S019 | B |
| BizBuySell Q3 2026 closed deals <$1M (all industries) | 2.30x SDE | F10-S019 | B |


## Realistic ceiling

Base: buyout at ~24-25 of a ~$1.2M revenue / $300k SDE firm, growing to ~$4.5M revenue, ~$0.93M SDE and ~$0.84M EBITDA after market wage by ~29 (model base). EV ~$4.2M at 5x before ~$2M of acquisition debt (E). Optimistic: ~$3.4M EBITDA by ~29-30, requiring ~1-1.5 blocks/month of acquisitions, 4 reps and outside equity. Pessimistic: buyout at ~26 or never; <$0.25M SDE by year 10. Central-Illinois receipts (~$55M across 5 MSAs) cap a pure local platform at about $5-8M revenue (E). Beyond that requires Chicago-area or multi-state expansion and PE-scale capital.

## Pathway C (capital engine -> larger enterprise)

The platform is a training ground and an equity asset. Pathway C runs in three steps. First, grow to $1M+ EBITDA in central IL. Second, either sell to a strategic at ~1.5x revenue (perhaps $6-7M on ~$4.5M revenue) and redeploy the after-tax proceeds and the operating record into a larger, PE- or family-office-backed home-services platform (pest + lawn + mosquito + fire/life-safety inspections), or keep it as a permanent holding company. Third, compound through acquisitions. The uncle's capital fits best after step one, as a lender or co-investor in a non-SBA structure. Reaching $60M by 50 requires ~25-28% after-tax compounding from mid-20s equity (team model), which only the optimistic acquisition pace plus a later institutional platform makes plausible.

## What would make this recommendation wrong

- IDPH or the statute sets a minimum age or experience requirement that delays certification beyond 2027 (U).
- Lenders treat part-time student employment as not 'actively participating', so the 24-month clock effectively starts only at graduation (U; ask lenders).
- Central-IL independents prove to be mostly family-succession cases or already in strategic sale processes (the 30-owner test will show this).
- Sellers routinely accept ~1.5x revenue strategic offers with earnouts, leaving no SBA-priced deals. If instead owners commonly prefer an insider at ~3x SDE, the verdict improves.
- Residential attrition after an owner exit is much higher than ~7%/yr net, which would break DSCR.
- The founder stays on the medical track. Then this path is irrelevant and should be dropped, not half-done.

## Launch kit

**Cold call script:** Hi, is this the owner? My name is [Name]. I'm a chemistry and economics student at the University of Illinois, and I'm calling local pest-control companies directly, not a franchise. I want to learn this trade properly. I'm sitting the IDPH General Standards exam on [date] and I'm looking for paid part-time work as a technician trainee: about 10 hours a week in term and full-time in summer. I'll do whatever the route needs. Are you hiring, or would you have 10 minutes this week for me to come by and ask how you'd recommend someone gets started? [If yes:] Thank you. Would [day/time] at your shop work? [If no:] Understood. Is there another independent owner you respect whom I should talk to?

### Cold emails

- Subject: Part-time technician trainee - UIUC student, sitting IDPH exam [date]

Hello [Owner name],
I'm a UIUC chemistry/economics student who wants to learn structural pest control from an independent operator, not a franchise. I'm sitting the IDPH General Standards exam on [date] and can work about 10 hours a week in term and full-time from May. I'm reliable, comfortable with chemistry and recordkeeping, and happy to start with the least glamorous jobs. Could I stop by for 10 minutes this week?
[Name], [phone]
[Mailing address] - reply 'no thanks' and I won't write again.
- Subject: Re: Part-time technician trainee

Hello [Owner name], following up on my note last week. I've been studying the General Standards manual and the IDPH fact sheets. If you have a busy season coming up, I can cover call-backs, bait-station checks or paperwork. Is there a good time to call?
[Name]
- Subject: Last note - and a question

Hello [Owner name], I won't keep writing. One question if you have a moment: how did you get started in the business, and what would you tell a 19-year-old who wants to own a pest-control company one day? Any advice is appreciated.
[Name]

**Linkedin message:** Hi [Name], I'm a UIUC student learning structural pest control (sitting the IDPH exam in [month]). I'm looking for part-time technician-trainee work with an independent central-Illinois company and would value 10 minutes of advice on how to get started. Thank you.

**Voicemail:** Hi, this is [Name], a UIUC student. I'm looking for part-time technician-trainee work with a local pest-control company and I'm sitting the IDPH exam on [date]. I'd appreciate a call back at [number]. Again, [Name], [number]. Thanks.

### Discovery questions

- How did you get into the business and how long have you owned it?
- What does a typical week look like for you now? How much of it is still on routes?
- What is hardest about hiring and keeping technicians?
- Roughly how is your book split between residential, commercial and termite?
- Have you thought about what happens to the company when you want to step back? Is there a family member or employee in line?
- Have Rollins, Rentokil or others approached you? How did you feel about it?
- If a trusted employee wanted to buy the business over time, what would that person need to prove to you?
- What would you want protected in any transition (name, staff, customers, your role)?
- Would you be open to revisiting this conversation in a year if I've been a good employee?

### Objections

| objection | response |
|---|---|
| You're 19 and a premed - you'll leave. | That's a fair concern. I'm asking for a trial: judge me on hours and reliability over the next 6 months. If I decide to go full-time in this trade I'll tell you by [date], and I'll give you plenty of notice either way. |
| I'll just sell to Orkin/Terminix when I'm done. | That is your right, and they pay well. Some owners prefer a local buyer who keeps the name and the people, with the option to stay involved. If that ever matters to you, I'd like to be in a position to be that buyer, financed by an SBA lender at a fair, appraised price. |
| You don't have the money to buy a business. | Not today. SBA Owner Buyout loans are designed for employees of at least 24 months, and part of the price can be a seller note. I would have to earn the operating record first, and the bank would decide. |
| I don't need part-time help. | Understood. Would a summer full-time trainee be useful in your busy season? If not, is there an owner you'd recommend I talk to? |
| My son/daughter is taking over. | That's great to hear. I'd still value learning from you, and I'll keep looking for a company where an outside successor is needed. |

**Proposal outline:** Only after 9-18 months of employment, and only if the owner raises or welcomes it: a one-page non-binding 'Succession Intent' letter. (1) Both parties intend to discuss a sale of 100% of the company to the employee after >=24 months of continuous employment. (2) Right of first offer: the owner tells the employee before marketing the company and allows 60 days to make an offer. (3) Valuation basis: an independent business valuation; price expected to be financed by an SBA 7(a) Owner Buyout plus a seller standby note. (4) Owner's continued role and title for an agreed period. (5) Confidentiality. (6) Non-binding except confidentiality and ROFO; attorney-reviewed.

### Suppliers or partners

| name | role | source_id |
|---|---|---|
| Illinois Department of Public Health - Structural Pest Control Program | Certification exams, business licence, change of ownership | F10-S004 |
| SBA 7(a) preferred lenders (local banks; specific lenders not verified) | Owner Buyout financing; informational meeting only during validation | F10-S003 |
| PCO Bookkeepers & M&A Specialists (pest-industry accountants) | Possible buy-side diligence/valuation at deal time (fees U) | F10-S021 |
| The Potomac Company (sell-side pest M&A advisor) | Represents SELLERS; useful for understanding strategic pricing, not a partner for him | F10-S020 |

### Software stack

| tool | price | purpose |
|---|---|---|
| Google Sheets | $0 | Owner pipeline / call log |
| Google Calendar | $0 | Exam dates, visit schedule |
| Phone with business-hours calling | existing | Owner calls |
| Field-service/routing software (post-close; e.g. PestPac, FieldRoutes, GorillaDesk) | U (not verified) | Routing, billing, compliance records |

**Student weekly schedule:** Term (15 h/week): Saturday 6-8 h paid route work plus one weekday afternoon 3-4 h paid (~10 paid h/week); 3 h owner outreach (calls Tue/Thu at midday, one in-person visit); 1-2 h exam/subcategory study and log updates. Summer and winter break: 40 h/week paid technician work plus 3 h outreach. After graduation: full-time employment, ideally at the target firm, to run the 24-consecutive-month clock.

### Weekly metrics

| metric | target |
|---|---|
| Owner calls/visits made | 20-25/week during weeks 1-6, then 5/week |
| Owner conversations >=10 minutes | >=3/week in weeks 1-6 |
| Paid hours worked | >=10/week in term, >=35 in summer |
| Exam/OJT milestones | General Standards passed by day 60; residential OJT sign-off by day 90 |
| Owners 55+ open to succession talk (cumulative) | >=8 of 30 by day 90 |
| Written succession-intent / ROFO letters | >=1 by month 12 |

### First 10 actions

- Read the IDPH Structural Pest Control page, FAQ and General Standards manual; pick an exam date
- Mail the $75 General Use application at least 15 days before the date
- Build a 30-firm call sheet from prospects.csv, independents first
- Script and rehearse the 60-second call; call 5 owners on day 1
- Visit 3 shops in person in week 1
- Apply to 2-3 posted technician jobs as a fallback
- Take the first paid trainee role offered by an independent with no named successor (ask; never assume)
- Complete OJT records and pass the exam within 90 days
- Have the explicit succession conversation with the employer by month 3-6
- Meet one SBA preferred lender for Owner Buyout criteria and decide, by the end of the next semester, whether to commit to this path over premed

