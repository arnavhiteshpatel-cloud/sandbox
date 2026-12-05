# F01: Trades-focused bookkeeping + payroll-admin + tax firm for owner-operated contractors and home-service businesses, East-Central Illinois (founder: PTIN now, Enrolled Agent later)

_Compiled by the coordinator from the deep-dive analyst's structured output (deep_dive.json) because analysts could not write prose files in this environment. Grades: A primary, B association/research, C press/company, D forum/listing, E estimate, U unknown. Source ids refer to research/deep_dives/F01/sources.jsonl and deliverable 14._

## Analyst's summary (verbatim hand-back)

## F01 deep dive: trades-focused bookkeeping, payroll-admin and tax firm (T23-001)

**Verdict versus the team: WEAKENED.** The business is legal, cheap to test and recurring, but the team's year-3 owner income was overstated. The blind scorers' estimate of about $60–70k is right.

**Files written** to `/home/user/sandbox/atlas-60m/research/deep_dives/F01/`:
- `deep_dive.json`: all schema keys and all 28 answers. It renders through `tools/render_deep_dive.py` to about 7,700 words; the test render is at `/tmp/claude-0/s/532916807590/scratchpad/F01_render_test.md`.
- `model_spec.json`: all required parameters with pessimistic/base/optimistic values. It builds cleanly with `tools/build_model.py`.
- `sources.jsonl`: 38 sources, ids F01-S001 to F01-S038.
- `prospects.csv`: 46 real organisations. That is 43 trades and home-service firms in Champaign County and Bloomington-Normal, plus 3 supply houses as referral channels. All came from OpenStreetMap, and websites were spot-checked on 2026-12-05.

### Why it is weakened
1. **Year-3 owner income.**
   - The team's $140k base implies about 115 clients by year 3. A 15-hour-a-week premed student cannot sell or supervise that many.
   - My model uses an explicit funnel: founder at 0.3 of a full-time seller in year 1 and 0.5 after that, 2.5 new clients per full-time seller per month, 1.5% monthly churn, $500 blended price, and half-time bookkeepers at $2,500 a month each serving about 11 clients.
   - Result: about **31 active clients, $178k revenue and ~$65k SDE in year 3**. After charging a market wage for his part-time role, that is about $35k. Most of the "profit" is his own wage.
   - Year 5 is about $125k SDE on 77 clients; year 10 about $527k on 195, and that assumes he eventually goes full-time.
   - In the pessimistic case it loses money every year and should be killed.
2. **AI is pushing prices down at the low end.**
   - Pilot Essentials is $99 a month, with AI doing the categorising, reconciling and monthly close (C).
   - 1-800Accountant says AI automates 25% of a return (C).
   - Plain bookkeeping is becoming a commodity. Only the trade-specific bundle (job costing, payroll and tax) holds a $400–700 monthly price.
3. **Tax season clashes with premed.** January to April is the best selling window and the busiest delivery period. It is also exam and MCAT season, and the Enrolled Agent exam cannot be taken in March or April.

### What was confirmed or strengthened
- **Regulation is easy:**
  - Bookkeeping and tax preparation are open to non-CPAs in Illinois. Only audit-type work is reserved, and he must never use the "CPA" or "public accountant" titles (A). I could not re-fetch the Illinois statute (ilga.gov was down; FindLaw and Justia returned 403), so this rests on the team's citation.
  - The IRS preparer number (PTIN) needs age 18 and costs $18.75 (A, re-verified).
  - The Enrolled Agent exam is $317 per part plus a $140 enrolment fee, with no stated age requirement (A).
  - Tax and accounting firms must have a written data-security plan under the FTC Safeguards Rule, "regardless of size" (A, IRS Pub 5708).
  - Payroll liability stays with the employer. The design is to run payroll on the client's own account so the firm never holds client money; this avoids personal liability for unpaid payroll taxes (A, IRS; 26 USC 6672).
- **Competitor prices re-verified:**
  - Bench: $199 / $399 / $649 (with tax) / $699 / $999+ per month.
  - Bookkeeper360: bookkeeping from $400 a month, payroll from $200, business returns from $1,200.
  - 1-800Accountant: $209 / $299 / $469 per month, billed annually.
  - Hiline: from $499 a month.
  - A contractor-bookkeeping lead-generation site quotes $400–1,500 a month for small contractors (D).
- **Bench's collapse confirmed:**
  - It shut down without notice on 2024-12-27, defaulted on more than $65M of debt and filed for bankruptcy in Canada in January 2025.
  - It resumed under Employer.com in January 2025.
  - Trustpilot shows 14% one-star reviews. Recent complaints cover tax errors and billing after cancellation; one is from an HVAC company (D).
  - This gives a local, accountable firm a real selling point.

### The 5 numbers that matter most
1. **Local market:** Champaign County has 218 specialty-trade establishments (NAICS 238), 99 of them with 5+ employees. Across trades and home-service sectors there are about 212 firms with 5–49 employees, and about 700 across 10 surrounding counties (A, Census 2023). Locally this caps revenue at roughly $0.4M a year; growth needs the region, remote selling or acquisitions.
2. **Price:** $450–650 a month for bookkeeping plus payroll, a $500–1,500 catch-up project, and $1,500–2,500 for the annual return. The model uses a $500 monthly blend (C/E).
3. **Contribution per client:** about $193 a month (roughly 39%) after bookkeeper labour, tools and overhead. About 30 clients give $5k a month owner profit and 55–60 give $10k (E).
4. **Exit value:** small practices sell for about 1x annual gross revenue by rule of thumb (C, Poe Group). Buyers often use 10–25% down with SBA or 2–5 year seller notes (C, Accounting Practice Sales). PE platforms are said to pay 3–5x EBITDA for firms under $5M revenue (D, snippet only).
5. **Client failure:** only about 56% of new construction establishments survive 5 years (A, BLS). That drives churn, modelled at 1.5% a month in the base case.

Other inputs: professional liability insurance averages $83 a month in Illinois (C), lower than the team's $1–3k a year. The bookkeeper median wage of $24.36 an hour (BLS) could not be re-fetched because BLS blocked access and the API limit was hit, so it is kept with a flag.

### The $1,000 test
Spend about $874 and keep $126 in reserve:

| Item | Cost |
|---|---|
| PTIN | $18.75 |
| Liability insurance, first 3 months (bought only once a first engagement letter is signed) | $250 |
| Domain and email | $55 |
| Contract EA/CPA reviewer, about 3 hours | $300 |
| 150 printed one-page offers / mailers | $150 |
| Mileage and coffee for visits | $100 |

No LLC, logo or website until someone has paid.

- **Plan:** pick residential HVAC, plumbing and electrical firms with 3–30 employees. Use `prospects.csv` as the starting list. Each week: 40 calls, 15 shop visits and 3 early mornings at supply-house counters. Within the first month, ask 5 local accounting firms whether they turn away monthly bookkeeping clients (a referral test).
- **Month 1 target:** 150 real conversations, 10 discovery meetings and 2 paid catch-ups with deposits.
- **Continue at day 90 only if all hold:** at least 5 retainers at $350+ a month, at least $2,500 cash collected, no more than 6 hours of work per client per month, and zero missed deadlines.
- **Pivot** (catch-up projects only, subcontract bookkeeping for CPA firms, or one trade sold remotely statewide) if he gets 2–4 retainers, $250–350 prices, or 6–10 hours per client.
- **Kill** if he has at most 1 paying client after 150 conversations, prices below $250, more than 10 hours per client, or misses a client deadline because of coursework.

### Is it worth backing?
- **Smallest credible demonstration:** about 12 months with 25+ retainers averaging $450+, churn under 1.5% a month, delivery done by hired bookkeepers rather than the founder, at least 30% of new clients from referrals, and at least $4k a month SDE.
- **What capital does at each level:**
  - $10k (bookkeeper hired ahead of demand, plus Enrolled Agent fees): accelerates, about +$12k EBITDA a year, once he has at least 10 clients.
  - $50–100k (buying a small retiring practice at about 1x revenue): accelerates, about +$18k to +$35k a year, once he is an Enrolled Agent with 30–50+ clients.
  - $500k, $1M and $5M+: not useful yet; that needs a full-time founder and one acquisition already integrated.
- Money put in before the demonstration only subsidises idle bookkeepers. It does not fix the real bottleneck, which is the founder's selling time.

### Ceiling and route to a larger enterprise
- **Organic ceiling:** 150–250 clients, $1–1.5M revenue and $350–550k SDE by about year 8–10, and only if he goes full-time.
- **With acquisitions:** a buy-and-build of retiring practices could reach $5–10M revenue and $1–2M EBITDA, worth roughly $5–15M. That is still not $60M.
- **The more plausible $60M route:** use the firm as training ground and deal flow, then buy and roll up one of the trades businesses it serves (search-fund style, with SBA and seller debt). Many of these owner-operators lack successors, and the bookkeeping relationship gives unusual financial visibility.

### Biggest risk
He cannot sell enough in 15 hours a week and stalls at 5–10 clients. The January–April crunch makes this worse. Close behind: a 19-year-old asking for bank and payroll access at a 20-person firm faces a trust barrier, and $99–300 AI or offshore offers keep eroding plain bookkeeping prices.

### What would make this wrong
- **Better than modelled** if trades owners sign $500+ retainers at more than 10% of meetings, if he leaves premed by year 2 (base then moves toward optimistic, about 100 clients by year 3), or if local CPA firms hand over bookkeeping clients in bulk.
- **Worse than modelled** if owners will not grant a student payroll and bank access, or if AI tiers become "good enough" for contractors with 3–30 employees.

### Gaps (labelled U or E in the files)
- Local CPA firm prices: none are published.
- Gusto and QuickBooks Payroll prices, H&R Block / Block Advisors pages and tax software prices: pages blocked or not checked.
- Illinois LLC fee: ilsos.gov unreachable.
- Statute text not re-fetched: the Illinois statute and 26 USC 7216 (rules on using tax-return information).
- Enrolled Agent exam pass rates.
- Real client churn and hours per client: modelled estimates, to be replaced with data from the $1k test.
- The census API needed a key, so I used the bulk Census files instead (no gap).

## Verdict vs team view

weakened

## Why

The legal path and the price points hold up: bookkeeping and tax prep are unlicensed in Illinois, PTIN at 18, no age rule for the EA exam, and Bench/Bookkeeper360/1-800Accountant/Pilot prices were re-verified. Three things weaken the team's economics. (1) Year-3 owner income: the team's $140k base comes from ~115 clients by year 3, which a 15 h/week premed student cannot sell or supervise. A driver model with an honest funnel gives about 31 active clients and ~$65k SDE in year 3. That matches the blind scorers' $60-70k, and roughly half of it is the founder's own wage. (2) AI and offshore pricing are compressing the low end: Pilot Essentials is $99/mo with AI closing the books, and 1-800Accountant says AI automates 25% of a return. Plain bookkeeping is becoming a commodity; only the trade-specific job-costing, payroll and tax bundle keeps a $400-700/mo price. (3) The Jan-Apr tax season collides with premed coursework and the MCAT, and the EA exam cannot be taken in March-April. It is still a good capital-generation and skills business with low regulatory risk. It is not a credible path to $60M by itself; that needs a later buy-and-build of retiring practices at ~1x revenue.

## Business model

Sell a fixed monthly fee to owner-operated trades firms (HVAC, plumbing, electrical, roofing, remodeling, landscaping, cleaning; 3-40 employees) in Champaign County and the surrounding 10 counties. The fee covers: monthly bookkeeping in the client's own QuickBooks Online with job/department costing; payroll administration run on the client's own Gusto or QuickBooks Payroll account (the firm never holds or moves client money; the client's EFTPS PIN stays with the client); 1099s; quarterly estimate calculations; and an annual business return plus owner 1040. Start every client with a paid catch-up/clean-up project ($500-1,500), then a 12-month retainer ($350-700/mo by size). The founder sells in person and by phone. He delivers the first ~4 clients himself, then hires half-time remote bookkeepers at ~$25-30/h, each serving ~11 clients. He prepares returns under his own PTIN, with a contract EA/CPA reviewing them until he passes the 3-part EA exam. The firm is an Illinois LLC that never uses 'CPA' or 'public accountant' and refers any audit, review or attest work to local CPA firms. Growth comes from referrals by clients, supply houses, insurance agents and bankers; later from buying retiring local tax/bookkeeping practices at ~1x revenue and cross-selling bookkeeping and payroll.

## Ideal customer profiles

| name | firmographics | pain | budget_evidence | source_ids |
|---|---|---|---|---|
| ICP-A: Residential HVAC / plumbing / electrical service contractor | NAICS 238220/238210; 5-30 employees; ~$0.8-5M revenue; owner-operator with an office manager or spouse doing the books in QuickBooks; uses ServiceTitan/Housecall Pro/Jobber-type field software (U). Champaign County: 53 plumbing/HVAC + 31 electrical employer establishments, about half with 5+ employees; Illinois: 4,070 + 2,689 | Books months behind; cannot see margin by job or by service vs install; payroll for technicians with overtime and on-call pay; owner's CPA only shows up at tax time; spouse/office manager overloaded | Contractor-specific bookkeeping marketed at $400-$1,500/mo (D, F01-S017); 1-800Accountant bundle with payroll $469/mo (C, S015); a Bench 1-star review from an HVAC business (Atlanta Air Conditioning) shows trades firms already pay online providers (D, S012) | ["F01-S001", "F01-S002", "F01-S015", "F01-S017", "F01-S012"] |
| ICP-B: Project-based specialty contractor (roofing, remodeling, concrete, painting, solar) | NAICS 2381/2383/238990/236118; 3-25 employees; deposits, progress billing, insurance-claim receivables, seasonal crews. Champaign County NAICS 238 = 218 employer establishments (99 with 5+ employees); 236 = 109 | Deposits booked as income; under-billing and unbilled change orders; lenders/bonding companies ask for WIP and accrual statements the owner cannot produce | Same contractor price band (D, S017); Bookkeeper360 catch-up from $1,000 (C, S014) | ["F01-S001", "F01-S014", "F01-S017"] |
| ICP-C: Payroll-heavy home/commercial services (landscaping, janitorial, restoration, pest) | NAICS 561730/561720/5617; 5-40 mostly hourly employees; seasonal swings. Champaign County 5617 = 124 establishments (49 with 5-49 employees); region 413 | High payroll volume, hourly and seasonal staff, workers' comp audits, cash-flow troughs in winter | Payroll admin from $200/mo (Bookkeeper360, C, S014); Bench $399-$699/mo by transaction volume (C, S008) | ["F01-S001", "F01-S003", "F01-S008", "F01-S014"] |

## Initial offer

'Contractor Books & Payroll': (1) a fixed-price Books Health Check and Catch-up project ($500-1,500, paid 50% up front), producing reconciled books, a job/department P&L and a written list of issues; then (2) a monthly retainer of $450 (up to 10 employees, 1 entity) or $650 (11-30 employees) covering bookkeeping by the 10th business day, biweekly payroll runs on the client's own Gusto/QBO Payroll, 1099s, quarterly estimate calcs and a 30-minute monthly numbers call; (3) annual 1120-S/1065 + owner 1040 for $1,500-2,500 (prepared under the founder's PTIN, reviewed by a contract EA/CPA). Guarantee: books closed by the 10th or that month's fee is waived. Month-to-month after a 3-month minimum, with no long contract. That answers the Bench and 1-800Accountant billing complaints.

## Pricing

**Our price:** Catch-up $500-1,500 one-time; retainer $450/mo (<=10 employees) or $650/mo (11-30); business+owner return $1,500-2,500/yr; modelled blended recurring $500/client-month

**Rationale:** Price just under contractor-specialist quotes ($400-1,500, D) and at or under Bench Bookkeeping+Tax ($649) and Bookkeeper360 ($400 + $200 payroll + $1,200 return). It is well above AI-only books ($99 Pilot Essentials) because it adds payroll, job costing, a local face and tax. Being 19 with no track record forces discounting for the first 10 clients (E).

### Competitor prices

| competitor | price | source_id | grade |
|---|---|---|---|
| Bench (Employer.com) | $199/mo Light (<= $250k revenue); $399/mo Bookkeeping; $649/mo Bookkeeping+Tax; QBO tiers $399/$699/$999+; tax-only $300/mo or $2,880/yr | F01-S008 | C |
| Pilot | Essentials $99/mo (AI bookkeeping, up to $100k monthly expenses); tax SMLLC from $1,000/yr, S-corp/partnership from $2,000/yr | F01-S013 | C |
| Bookkeeper360 | Bookkeeping from $400/mo; payroll from $200; catch-up from $1,000; business return from $1,200, individual from $550 | F01-S014 | C |
| 1-800Accountant | $209 / $299 / $469 per month billed annually (Business Complete includes bookkeeping from 75 txns + payroll + estimates) | F01-S015 | C |
| Contractor Bookkeepers (lead-gen for one construction bookkeeping firm) | From $250/mo; says the market runs $400-$1,500/mo for small contractors | F01-S017 | D |
| Hiline | Foundations from $499/mo; Financial Ops from $999/mo; CFO from $2,499/mo | F01-S019 | C |
| AccountingDepartment.com | Up to $1,500/mo for $1-3M revenue firms; $1,500-$7,500+/mo upper tiers | F01-S020 | C |
| Local Champaign firms (Accounting Plus Tax Solutions, MH CPA, West & Company, Feller & Kuester, D'Amico, Katsaros) | Not published (U) | F01-S032 | U |


## Market evidence

### Counts

| geo | metric | value | source_id | grade |
|---|---|---|---|---|
| Champaign County IL | Employer establishments NAICS 238 specialty trade contractors (2023) | 218 (119 <5 emp; 35 5-9; 28 10-19; 27 20-49; 9 50+) | F01-S001 | A |
| Champaign County IL | NAICS 238220 plumbing/HVAC; 238210 electrical | 53; 31 | F01-S001 | A |
| Champaign County IL | NAICS 236 building construction; 5617 services to buildings (561730 landscaping 69); 811 repair & maintenance | 109; 124; 105 | F01-S001 | A |
| Champaign County IL | Employer firms with 5-49 employees across 238+236+5617+811 (core ICP) | ~212 | F01-S001 | A |
| Champaign County IL | Nonemployer NAICS 238 firms (too small for ICP) | 600 (avg receipts ~$62k) | F01-S004 | A |
| Champaign County IL | Accounting/tax/bookkeeping employer establishments (NAICS 5412) | 41 | F01-S001 | A |
| 10-county East-Central Illinois | NAICS 238 / 236 / 5617 / 811 establishments (5-49 employees, lower bound) | 863 (303) / 376 (91) / 413 (120) / 459 (185); ~700 ICP-size firms | F01-S003 | A |
| Illinois | NAICS 238 establishments; with 5-49 employees | 18,685; 5,232 | F01-S002 | A |
| United States | NAICS 238 establishments; with 5-49 employees | 521,315; 173,787 | F01-S002 | A |
| Champaign County serviceable revenue (E) | 212 ICP firms x 30% outsourcing-willing x $6,000/yr | ~$0.4M/yr locally; ~$1.3M/yr across 10 counties (E) | F01-S003 | E |

**Notes:** The local market is small. 212 ICP-size firms in Champaign County, and maybe a third of them would switch from an in-house bookkeeper or a CPA's bookkeeping to an outsider (E), cap local revenue at roughly $0.4M/yr. Getting to 100+ clients needs the 10-county region (~700 ICP firms, incl. Bloomington-Normal), remote selling to the same vertical statewide or nationally (5,232 Illinois and 173,787 US trade establishments with 5-49 employees), or acquisitions. CBP counts establishments, not firms, and has no data on who already outsources.


## Competitors

| name | pricing | positioning | weakness | source_id |
|---|---|---|---|---|
| Bench (now Employer.com) | $199-$999+/mo; Bookkeeping+Tax $649/mo | National online bookkeeping with in-house bookkeepers on its own software or QBO | Shut down without notice 2024-12-27 and defaulted on >$65M debt, then resumed under new owner (S010, S011); Trustpilot 14% 1-star, with recent complaints about tax errors, falling quality and billing after cancellation (one from an HVAC firm) (D, S012). Trades owners now have a reason to want a local, accountable provider | F01-S008 |
| Pilot | $99/mo AI Essentials; quote-based Core | Startup/VC-backed companies; AI-first bookkeeping | Built for startups, not job-costed trades; self-serve AI tier gives no payroll or tax depth | F01-S013 |
| Bookkeeper360 | From $400/mo + payroll from $200 + returns from $1,200 | Remote full-stack bookkeeping/payroll/tax/CFO | 'From' pricing climbs with add-ons; remote only; not trade-specific | F01-S014 |
| 1-800Accountant | $209-$469/mo billed annually | Mass-market virtual accounting with annual prepay and heavy sales calls | Complaints about high-pressure sales, unexpected fees and billing (D, S016); annual prepay; 75-transaction bookkeeping floor | F01-S015 |
| Contractor-specialist remote bookkeepers (e.g. firm behind contractorbookkeepers.com; Serrano Bookkeeping) | From $250/mo; $400-1,500 typical | Construction job costing, WIP and payroll, any state | No local presence; lead-gen sites route to one firm; quality unknown (D) | F01-S017 |
| Local CPA / accounting firms (MH CPA PLLC with a Construction industry page; Accounting Plus Tax Solutions offering accounting, tax and payroll; West & Company; Feller & Kuester; others) | Not published (U) | Trusted local relationships, tax and attest work, existing contractor clients | Capacity-constrained by the CPA pipeline shortage (team T23-S001, B); many prefer tax/advisory over monthly bookkeeping. They are also a potential referral and overflow channel | F01-S032 |
| H&R Block / Block Advisors, Jackson Hewitt (7 offices in C-U) | Block Advisors pages blocked this session (U) | Retail tax plus small-business bookkeeping/payroll packages | Retail, seasonal staff; not trade-specific (E) | F01-S032 |
| DIY software + office manager (QuickBooks Online $38-$340/mo; AI features) | Software only | Status quo for most ICP firms | Owner or spouse time; errors surface at tax time | F01-S021 |

## Customer acquisition

### Channels ranked

| channel | why | cost_per_month | expected_conversion | grade |
|---|---|---|---|---|
| In-person visits to shops plus early-morning supply-house counters (Johnstone Supply, Crossroads Contractor Supply, Illini Contractors Supply etc.) with a one-page offer and a free 20-minute books check | Trades owners answer in person more than by email; supply houses concentrate the ICP every morning; a 19-year-old's energy and responsiveness show best face to face | 75 | ~30 owner conversations/month at 9 h/week -> 3-4 meetings -> ~1 signed client/month (E) | E |
| Cold calls to the business main line (owner or office manager) using a list built from prospects.csv and public listings | Cheap, fast feedback on the message; B2B calls to business lines; keep a do-not-call list | 20 | 100 dials -> ~25 conversations -> ~3 meetings -> ~0.5 client (E) | E |
| Referral partners: local CPA firms wanting to hand off monthly bookkeeping/payroll; insurance agents (workers' comp audits); community bank lenders; supply-house counter staff | Every successful bookkeeping firm cites referrals; CPA capacity is short (team T23-S001) | 50 | Slow first 6 months; from year 2, plausibly 30-50% of new clients (E) | E |
| Client referrals with a one-month-free credit | Trades owners know each other; costs only margin | 0 | ~1 referral per 10 clients per year (E) | E |
| Google Business Profile + a single trade-specific landing page + QuickBooks ProAdvisor directory listing | Inbound from 'bookkeeper Champaign' searches; low cost | 20 | 0-2 inbound leads/month in year 1 (E) | E |
| Direct-mail postcard to the 212 Champaign County ICP firms | Tests the message at scale; follow up by phone | 150 | ~1-2% response (E) | E |

### Funnel

**Touches per week:** 60

**Reply or connect rate:** 0.25

**Meeting rate:** 0.12

**Close rate:** 0.25

**Cycle days:** 21

**Grade:** E

**Notes:** About 60 touches a week (visits, dials, follow-ups) give ~15 real owner/office-manager conversations, ~2 discovery meetings and ~0.5 signed client a week at best, i.e. 1-2 clients a month part-time. Those rates are guesses to be replaced with real data in the $1k test. Jan-Apr is the best demand window (tax panic, catch-up) and the worst for the founder's time.



## Regulatory assessment

| requirement | authority_or_statute | founder_can_do_at_19 | cost_usd | source_id |
|---|---|---|---|---|
| Bookkeeping, tax preparation, compilations and taxpayer representation are not restricted to CPAs in Illinois; attest/assurance reports are | 225 ILCS 450/8.05 (Illinois Public Accounting Act) | yes | 0 | F01-S030 |
| Never hold out as a CPA, use 'certified public accountant' or 'public accountant', or a misleading equivalent; civil penalty up to $10,000 per offense. Plain 'bookkeeping' or 'accounting services' wording is safest | 225 ILCS 450/9 | yes | 0 | F01-S030 |
| Audits, reviews and other attest engagements (sometimes asked for by bonding companies or lenders) | 225 ILCS 450/8.05 and /14.4 (CPA firm majority CPA-owned) | needs partner | 0 | F01-S030 |
| PTIN to prepare any federal return for pay; minimum age 18; renew annually | IRS PTIN rules; penalties under IRC 6695 | yes | 18.75 | F01-S005 |
| Enrolled Agent: pass SEE Parts 1-3 ($317 each) within 3 years; Form 23 ($140); suitability (tax compliance, criminal); 72 h CE per 3 years; testing only May/July-Feb (none Mar-Apr). No age or education requirement stated | IRS Office of Enrollment; 31 CFR Part 10 (Circular 230) | yes | 1091 | F01-S007 |
| Optional Annual Filing Season Program for limited representation before becoming an EA | IRS AFSP | yes |  | F01-S035 |
| Written Information Security Plan; tax and accounting firms are 'financial institutions regardless of size' under the FTC Safeguards Rule | GLBA; 16 CFR Part 314; IRS Pub 5708 | yes | 0 | F01-S024 |
| Client consent before using or disclosing tax return information for anything beyond preparing the return (e.g. cross-selling) | 26 U.S.C. 7216 and Treas. Reg. 301.7216 (text NOT verified this session; Cornell page rendered without statute text) | yes | 0 |  |
| Payroll: the employer stays liable for deposits; design the service so the client's own payroll provider debits the client's account and the client keeps EFTPS access. Never take custody of payroll or tax funds (avoids trust-fund 'responsible person' exposure under IRC 6672 and money-transmission questions) | IRS 'Outsourcing payroll duties'; 26 U.S.C. 6672 | yes | 0 | F01-S022 |
| Professional liability (E&O) insurance; not legally required but needed in engagement letters and to survive one bad payroll/tax error | Contractual/prudential | yes | 1000 | F01-S025 |
| Contingent fees generally barred for IRS matters once practising under Circular 230 | 31 CFR 10.27 | yes | 0 | F01-S038 |
| Business entity (Illinois LLC) and assumed-name filings; contracts enforceable at 18 (age of majority) | Illinois Secretary of State / county clerk; fee not verified this session (ilga.gov/ilsos.gov unreachable) - U | yes |  |  |
| Cold email must follow CAN-SPAM (accurate headers, physical address, opt-out); keep an internal do-not-call list for calls | 15 U.S.C. 7701 et seq. (not fetched this session) | yes | 0 |  |

## Operations and fulfilment

### Steps

| step | who | hours_per_unit | tools |
|---|---|---|---|
| Discovery call/visit: employees, entities, software, how far behind, payroll frequency | Founder | 1.0 | Phone, one-page checklist |
| Engagement letter (scope, no CPA wording, client keeps money control, 7216 consent), 50% deposit by ACH | Founder | 0.5 | E-signature + practice-management tool |
| Access setup: accountant user in client QBO, payroll admin role in Gusto/QBO Payroll, bank feeds, secure portal | Founder/bookkeeper | 1.5 | QBO Accountant (free), Gusto partner access |
| Catch-up project: reconcile backlog, rebuild chart of accounts with job/department classes, fix payroll liabilities | Bookkeeper, founder review | 8 | QBO, receipt-capture app, AI categorisation |
| Monthly close: categorise, reconcile, job-cost tagging, AP/AR ageing, P&L by job/department by the 10th | Half-time bookkeeper | 4 | QBO + AI categorisation + close checklist |
| Payroll admin: 2 biweekly runs/month, new hires, time import, quarterly 941/IL-941 and IDES checks (filed by the payroll provider) | Bookkeeper | 1.5 | Gusto or QBO Payroll (client pays) |
| Monthly 30-minute numbers call with the owner | Founder | 0.5 | Video/phone |
| Annual business return + owner 1040 | Founder (PTIN) prepares; contract EA/CPA reviews until founder is an EA | 6 | Professional tax software (price not verified, U) |

### Tools

| tool | price | purpose |
|---|---|---|
| QuickBooks Online (client-paid) | $38-$340/mo list (S021) | Client ledger |
| QuickBooks Online Accountant / ProAdvisor | Free (E, not verified this session) | Multi-client access, directory listing |
| Gusto or QuickBooks Payroll (client-paid) | Not verified (pricing pages blocked) - U | Payroll processing and tax filing on client's account |
| Practice management / client portal | ~$30-60 per user per month (E) | Workflow, recurring tasks, secure document exchange |
| Professional tax software | U (vendor pages not checked) | 1120-S/1065/1040 preparation |
| E&O insurance | ~$83/mo Illinois average (C, S025) | Liability |
| Google Workspace + domain | ~$15-20/mo (E) | Email, docs |


## Unit economics

**Price per unit:** $500 per client-month blended (base); plus ~$800 one-time catch-up

**Variable cost per unit:** ~$50 tools/review/ACH (10%) + ~$227 delivery labour (half-time bookkeeper $2,500/mo / 11 clients) + ~$30 G&A (6%) = ~$307

**Gross margin pct:** ~45% after delivery labour and tools; ~39% after variable G&A

**Cac:** $250 cash (E); about $2,000-2,500 fully loaded once founder selling time is valued at a $60k wage

**Ltv:** ~$12,900 contribution ($193/mo / 1.5% monthly churn) (E)

**Payback months:** ~1.3 months on cash CAC; ~12 months fully loaded

**Grade:** E

**Notes:** Clients needed for owner profit, before founder wage, with fixed costs ~$500-1,000/mo: about 30 for $5k/mo, 55-60 for $10k/mo, 135-150 for $25k/mo (needs a manager), ~280-300 for $50k/mo (needs acquisitions). Labour is the dominant cost. AI categorisation cuts hours per client, but competitors pass those savings into price (Pilot $99).


## Decision-critical numbers re-verified

| claim | team_value | verified_value | changed | source_id | grade |
|---|---|---|---|---|---|
| Bench bookkeeping price range | $199-$999/mo; +Tax $649/mo | $199 Light / $399 / $649 Bookkeeping+Tax / QBO $399-$999+; tax-only $300/mo | False | F01-S008 | C |
| Bench collapse | Shut down 2024-12-27; ~$65M debt default; 12,000-35,000 customers | Confirmed; resumed Jan 2025 under Employer.com and still trading; Trustpilot 4.1 with 14% 1-star and recent tax-error/billing complaints | False | F01-S010 | C |
| Pilot bookkeeping entry price | Essentials $99/mo | $99/mo, explicitly AI-run ('AI categorizes transactions, reconciles accounts, and closes books monthly'), which is evidence of AI compression at the low end | False | F01-S013 | C |
| Bookkeeper360 / 1-800Accountant prices | From $400/mo; payroll from $200; $209-$469/mo bundles | Same; 1-800Accountant says AI automates 25% of a return | False | F01-S014 | C |
| PTIN age and fee | 18+, $18.75 | 18+, $18.75; 2027 PTINs now issuing | False | F01-S005 | A |
| EA exam | $317/part, no age/education requirement | $317/part + $140 enrollment fee; 72 h CE/3 yrs; no testing Mar-Apr (window 2026-07-01 to 2027-02-28); no age requirement stated | True | F01-S007 | A |
| E&O insurance cost | ~$1-3k/yr (E) | Illinois average professional liability $83/mo (~$1,000/yr) across Insureon small-business policyholders | True | F01-S025 | C |
| Small-practice sale multiple | ~0.8-1.2x revenue (E, unverified) | 'Industry rule-of-thumb is one times annual gross revenue' (Poe Group); financing 10-25% down, 2-5 yr seller notes (APS) | True | F01-S026 | C |
| Reachable local market | Not quantified | Champaign County: 218 NAICS 238 employer estabs (99 with 5+ employees); ~212 ICP-size firms across 238/236/5617/811; ~700 in 10 counties | True | F01-S001 | A |
| Year-3 owner income (base) | $140,000 | ~$65,000 SDE (~$35k after charging a market wage for the founder's part-time role); 31 active clients | True | F01-S001 | E |
| Clients needed for $10k/mo owner profit | 53 | ~55-60 at $500 blended and $193 contribution (consistent) | False | F01-S014 | E |
| Bookkeeper wage | $24.36/h median (BLS) | Not re-fetched (BLS blocked, API limit reached); retained with flag | False | F01-S029 | A |
| Illinois non-CPA permitted activities | Only attest restricted (225 ILCS 450/8.05) | Could not re-fetch (ilga.gov 503/unreachable; FindLaw/Justia 403); retained from team with flag | False | F01-S030 | A |

## The 28 research questions

**1. What is sold.** What is sold: fixed-fee monthly bookkeeping with job/department costing, payroll administration on the client's own payroll platform, 1099s and estimate calcs, plus an annual business + owner tax return. Every client starts with a paid catch-up/clean-up project.

**2. Who pays.** Who pays: the owner of a 3-40 employee trades or home-service firm (HVAC, plumbing, electrical, roofing, remodeling, landscaping, janitorial) with roughly $0.5-5M revenue. Champaign County has ~212 such employer firms and the 10-county region ~700 (A, F01-S001/S003).

**3. Why they pay.** Why they pay: books are behind, the owner cannot see profit by job, payroll is error-prone and stressful, the CPA only appears at tax time or has dropped bookkeeping, and online providers have failed them (Bench shutdown, D/C-grade complaints). Lenders, bonding companies and tax deadlines force clean books.

**4. Problem solved.** Problem solved: monthly accrual-ish books that tell the owner which jobs and crews make money; payroll done right without the firm holding money; no tax-season surprises.

**5. Purchase frequency.** Purchase frequency: a monthly retainer plus an annual tax return, with a one-off catch-up at the start. Retainers churn ~1-2.5%/month (E); construction establishments have ~56% 5-year survival (A, S028).

**6. Competitors.** Competitors: Bench/Employer.com ($199-$999), Pilot ($99 AI tier), Bookkeeper360 (from $400 + $200 payroll), 1-800Accountant ($209-$469), Hiline ($499+), contractor-specialist remote firms ($250-$1,500), local CPA firms (MH CPA, Accounting Plus Tax Solutions, West & Co., Feller & Kuester etc.; prices not published), H&R Block/Jackson Hewitt retail, and DIY QuickBooks with an office manager.

**7. How successful companies acquire customers.** How successful firms acquire customers: referrals from clients, CPAs, bankers and insurance agents; Google local search and the QuickBooks ProAdvisor directory; paid search and phone sales for national brands (1-800Accountant); vertical lead-gen sites (contractorbookkeepers.com). Local firms grow mostly by referral and by buying retiring practices (C/E).

**8. Actual market prices.** Actual market prices: bookkeeping $99 (AI-only) to $999+/mo; mainstream $399-$649 (Bench, C); contractor-specific $400-$1,500 (D); payroll admin from $200/mo (C); business returns $1,000-$2,450 (Pilot, Bookkeeper360, C); catch-up from $1,000 (C).

**9. Gross and net margins.** Margins: gross margin after bookkeeper labour and tools ~45% at $500/client-month (E). SDE margin in the base model is ~36% in year 3 and ~35% in year 10, before charging the founder's wage. At year-3 scale (31 clients), EBITDA after a market wage for the founder's part-time role is ~$35k (E).

**10. Sales cycle.** Sales cycle: 1-4 weeks from first conversation to a paid catch-up; Jan-Apr is the fastest window (E).

**11. Licences/insurance.** Licences and insurance: no Illinois licence for bookkeeping or tax prep (225 ILCS 450/8.05, A; not re-fetched this session). PTIN at 18 for $18.75 (A). EA via 3 x $317 exams + $140 enrollment, no stated age limit (A). No CPA or 'public accountant' titles (A). FTC Safeguards Rule WISP required (A, Pub 5708). E&O ~$1,000/yr (C). Attest work needs a CPA firm partner.

**12. Difficulty of establishing credibility.** Credibility: hard. A 19-year-old asking for the bank and payroll keys of a 20-person HVAC company faces a real trust barrier. Mitigations: a narrow vertical; a named contract EA/CPA reviewer; E&O certificate; written WISP; month-to-month terms with a deadline guarantee; starting with smaller (3-10 employee) firms; passing EA Part 2 (Businesses) early.

**13. Initial capital.** Initial capital: ~$1,000 covers PTIN, insurance for the first months, domain/email, a contract reviewer and mailers. Realistic minimum to operate safely is ~$2,000-3,000 in year 1 (adds EA exam fees $951 + $140 and tax software) (E).

**14. Capital to scale.** Capital to scale: organically, very little. Bookkeepers are hired as revenue arrives and fees are collected monthly in advance, so working capital is negligible. ~$10-25k smooths hiring ahead of demand. Scaling past ~150 clients is cheapest by acquiring practices at ~1x revenue (C, Poe), usually SBA/seller-financed with 10-25% down (C, APS).

**15. What $1,000 validates.** What $1,000 validates: whether trades owners in C-U will pay a 19-year-old for (a) a $500-1,500 catch-up and (b) a $350+/mo retainer. It also measures real hours per client-month and the conversation-to-close funnel over 90 days.

**16. What invalidates.** What invalidates: <=1 paid client after 150 qualified owner conversations; realised retainer price <$300/mo; measured >10 h per client-month at <$500/mo; or the founder cannot keep both tax season and coursework going (missed deadlines).

**17. Founder hours.** Founder hours: 15 h/week in term (~9 selling, ~4 delivery/review, ~2 admin/learning); 40+ h/week in summers; EA study ~150-250 h over a year (E).

**18. Can employees do it.** Can employees do it: yes. Bookkeeping and payroll admin are standard skills (1.5M US bookkeeping clerks, BLS) and remote half-time bookkeepers are available. Tax review needs an EA/CPA. Selling to trades owners is the hard part to delegate.

**19. Recurring?.** Recurring: yes. Monthly retainers with annual tax renewals.

**20. What stops replication.** What stops replication: little. Defensibility is local relationships, switching costs (once a firm runs your close and payroll, switching is painful), vertical know-how (job costing, WIP, workers' comp audits) and the EA credential. The barriers are low; anyone can copy the offer.

**21. Operational risks.** Operational risks: a payroll or tax error (penalties land on the client; E&O claims follow); data breach (Safeguards Rule); key-bookkeeper dependency; scope creep on messy clients; tax-season overload clashing with exams.

**22. Likely bottleneck.** Likely bottleneck: founder selling time while a premed student, then quality control/review capacity once there are 3+ bookkeepers.

**23. What extra capital unlocks.** What extra capital unlocks: hiring delivery capacity ahead of sales (modest acceleration); later, buying retiring practices at ~1x revenue with seller/SBA financing, which is the real compounding lever. Capital does not fix the founder-selling bottleneck.

**24. Recession performance.** Recession performance: resilient revenue base (compliance work is non-discretionary) but trades clients fail (construction 5-yr survival ~56%, A) and fee pressure rises; expect churn up 1-2 points/year and slower new sales (E).

**25. Failure modes.** Failure modes: never getting past 10 clients because selling time is too thin; underpricing plus scope creep; founder stuck doing books; a payroll/tax error with a key client; premed workload forcing a shutdown; competing on price with AI tiers.

**26. Exit.** Exit: sell the client book to a local CPA firm, a regional consolidator or a PE-backed platform. Small practices trade at about 1x annual gross revenue (C, Poe; wide variation). PE platforms quote ~3-5x EBITDA for <$5M revenue firms (D). A 200-client, $1.5M revenue firm might fetch ~$1.2-1.8M (E).

**27. Skills built even if it fails.** Skills built: selling to blue-collar SMB owners face to face; reading and fixing small-business financials; payroll and tax law (EA); hiring and managing remote staff; QA systems. These carry over to private-equity, search-fund or acquisition entrepreneurship and to any SMB-services business.

**28. Can it generate capital for a larger venture.** Can it generate capital for a larger venture: modestly. Base cumulative cash is ~$54k by year 3 and ~$150k by year 5 (model). More importantly, it builds a track record, a cash-flowing entity that can carry SBA debt for practice acquisitions, and a trusted relationship with ~100+ local business owners. That makes it a credible platform for a buy-and-build or for adjacent SMB services.

## The $1,000 validation challenge

### Spend items

| item | usd | why |
|---|---|---|
| PTIN | 18.75 | Legal requirement to prepare any return for pay; signals seriousness |
| Professional liability insurance, first ~3 months (monthly billing) | 250 | Bought only when the first engagement letter is signed; needed to touch client books/payroll responsibly (IL avg ~$83/mo) |
| Domain + business email for 3 months | 55 | Credible sender identity and engagement-letter address |
| Contract EA/CPA reviewer (~3 hours) for first catch-up deliverables and engagement-letter scope check | 300 | Quality backstop and credibility ('reviewed by an Enrolled Agent/CPA') |
| 150 printed one-page offers/postcards for visits and a mailer to ICP firms | 150 | Leave-behind for in-person visits; message test |
| Mileage/coffee for ~40 in-person visits and supply-house mornings | 100 | Face-to-face is the main channel |
| Unallocated reserve | 126.25 | Do not spend unless a signed client requires it (e.g. receipt-capture app) |

### Day1

- Get PTIN ($18.75)
- Pick one vertical: residential HVAC/plumbing/electrical with 3-30 employees
- Load the 46 organisations in prospects.csv into a spreadsheet CRM; add Bloomington firms
- Write the one-page offer: $750 Books Health Check & Catch-up; then $450/$650 monthly; 'books closed by the 10th or the month is free'; month-to-month after 3 months
- Draft engagement letter and WISP from IRS Pub 5708 (free)

### Week1

- 40 cold calls to business main lines + 15 in-person shop visits + 3 supply-house early mornings
- Ask 5 local accounting firms whether they turn away monthly bookkeeping/payroll clients (referral test, no selling to their clients)
- Line up the contract EA/CPA reviewer at an agreed hourly rate (no payment until needed)
- Log every conversation: owner/office manager, size, software, how far behind, current provider and price

### Month1

- 150 qualified owner/office-manager conversations
- 10 discovery meetings
- Target 2 paid catch-up projects (>= $500, 50% deposit collected)
- Buy E&O only when the first engagement letter is signed
- Time every hour of delivery per client

### Day90

- Target >= 5 signed monthly retainers at >= $350/mo, each with a paid catch-up
- Measured delivery <= 6 h/client-month
- At least 1 referral-sourced lead
- Decide on the EA exam (schedule Part 2 Businesses for summer) and on forming an LLC (only if continuing)

**Continue if:** >= 5 retainers at >= $350/mo (>= $1,750 MRR) AND >= $2,500 cash collected within 90 days AND measured <= 6 h per client-month AND zero missed payroll/close deadlines

**Pivot if:** 2-4 retainers, or realised price $250-350/mo, or 6-10 h/client-month: narrow to catch-up/tax-season projects only, or become a subcontract bookkeeper for local CPA firms, or sell remotely to one trade statewide

**Kill if:** <= 1 paying client after 150 qualified conversations, or realised retainer price < $250/mo, or > 10 h per client-month, or the founder misses a client deadline because of coursework

**Why this tests real demand:** Every success metric is money from a stranger: a deposit on a catch-up project and a signed monthly retainer at a stated price, plus measured delivery hours. A website, LLC or logo is not bought until a client has paid.


## Proving backing-worthiness

**Smallest credible demonstration:** About 12 months of operating data with 25+ paying retainers at >= $450/mo average, < 1.5%/mo churn, <= 6 h/client-month delivered by hired half-time bookkeepers (not the founder), >= 30% of new clients from referrals, and monthly SDE >= $4k with clean accrual books for his own firm. Then show that one $10-25k increment (an extra bookkeeper hired ahead of demand) was filled within 3 months.

**Accelerate vs subsidise:** Capital before the demonstration subsidises: it would pay bookkeepers to wait for clients a part-time founder cannot sell. After it, small amounts ($10-50k) accelerate modestly by freeing founder selling time. The large, predictable use is buying retiring practices at ~1x revenue with seller/SBA financing, whose returns come from cross-selling bookkeeping/payroll and retaining clients. That only makes sense once the founder is full-time and has integrated one small acquisition. $500k+ is 'not useful yet' for at least 3-4 years.


## Recession behaviour

Compliance revenue (payroll, tax, books for lenders) is sticky, but trades clients are cyclical: new construction and remodeling fall with rates and housing. Expect higher client failure (construction 5-yr establishment survival is ~56% in good years, A), more price shopping toward $99-$300 AI/offshore tiers, and some catch-up demand from distressed firms. Net: revenue flat to -15% in a recession year, slower new sales (E).

## Failure modes

- Founder cannot sell enough in 15 h/week and the firm stalls at 5-10 clients (most likely)
- Tax season (Jan-Apr) collides with organic chemistry/MCAT; missed deadlines destroy referrals
- Underpricing plus scope creep: messy clients consume 10-15 h/month at $400
- A payroll or tax error creates client penalties, an E&O claim and lost trust
- AI and offshore pricing ($99 tiers) erode the bookkeeping-only price; only payroll+tax+job-costing bundles keep margin
- Dependence on one or two bookkeepers; quality slips as they leave
- Founder chooses medical school; business must be sold or wound down at ~1x revenue

## Exit path

**Path:** Sell the client book (or the LLC) to a local CPA firm, a regional bookkeeping/tax consolidator or a PE-backed accounting platform. Price is usually set against trailing revenue, with deal terms (cash at close vs retention-based) driving real value. A medical-school exit would most likely be an asset sale to a local firm in year 3-5 at ~0.8-1.2x revenue (E based on C).

### Comps

| deal_or_benchmark | multiple | source_id | grade |
|---|---|---|---|
| Small accounting practice rule of thumb (Poe Group Advisors) | ~1.0x annual gross revenue (wide variation) | F01-S026 | C |
| Accounting firm EBITDA multiples by size (MY-CPE/CPA Trendlines snippet) | ~3-5x EBITDA <$5M revenue; 5-7x $5-15M; 8-10x $15-30M | F01-S037 | D |
| Record 194 accounting-firm deals in 2025, 54.8% by financial buyers | n/a (deal count) | F01-S036 | C |
| Bench: >$100M VC raised, ~12,000 customers at shutdown, sold in distress to Employer.com for undisclosed price | n/a (distressed) | F01-S010 | C |


## Realistic ceiling

Organic, founder-led, central Illinois: 150-250 clients and $1-1.5M revenue with $350-550k SDE by year ~8-10 in the base model, which assumes he eventually goes full-time. Year 3 is ~$65k SDE. Beyond that only via acquisitions: a buy-and-build of retiring tax/bookkeeping practices could reach $5-10M revenue and $1-2M EBITDA, worth ~$5-15M at 3-8x (D-grade multiples). Even that is not $60M, so on its own this is a capital-generation business.

## Pathway C (capital engine -> larger enterprise)

Use the firm as (1) a cash-flowing, bankable entity with audited-quality own books, (2) a trust network of 100+ trades owners and their lenders, insurers and CPAs, and (3) proof of competence for the uncle. Two larger paths follow. (a) An accounting/bookkeeping buy-and-build: acquire retiring Illinois practices at ~1x revenue, standardise delivery with AI tooling, and sell to a PE platform at higher EBITDA multiples. (b) Acquire one of the trades businesses he serves (search-fund style; many owner-operators lack successors), using the financial visibility the bookkeeping relationship gives him. Path (b), buying a $1-3M EBITDA HVAC/plumbing firm with SBA and seller debt and rolling up, is the more plausible $60M route. The bookkeeping firm is the training ground and deal-flow engine, not the destination.

## What would make this recommendation wrong

- Trades owners in C-U readily sign $500+/mo retainers with a 19-year-old (a >10% meeting-to-close rate). Then the team's faster ramp is plausible
- The founder leaves premed and works full-time from year 2. Then base becomes close to optimistic (~100 clients by year 3)
- AI tools cut delivery to <= 2 h/client-month without price falling as fast, lifting margins well above 45%
- Local CPA firms hand over bookkeeping/payroll clients in bulk, or a retiring practice can be bought cheaply early
- Conversely, it is worse than stated if trades owners will not hand payroll/bank access to a student, or if $99-$300 AI/offshore offers become 'good enough' for 3-30 employee contractors

## Launch kit

**Cold call script:** Hi, is this the owner? My name is [Name]. I run a small bookkeeping and payroll service in Champaign that only works with trades companies: HVAC, plumbing, electrical. Quick question, and then I'll let you go: when you finish a month, can you see which jobs made money, or do you find out at tax time? [Listen.] Most shops your size tell me the books are a few months behind and payroll eats somebody's Friday. What we do: we catch the books up for a flat fee, then close them by the 10th every month, with profit by job, and run your payroll on your own Gusto or QuickBooks account. You keep control of the money. If we miss the 10th, that month is free. Could I come by for 20 minutes this week and look at where the books stand? No charge for the look. I'm a registered tax preparer with the IRS, and our work is reviewed by an Enrolled Agent.

### Cold emails

- Subject: profit by job at [Company]?

Hi [First name],

I run a Champaign bookkeeping and payroll service that only works with trades contractors. Most 5-30 person shops we talk to know revenue but not which jobs or crews actually made money, and the books are usually months behind.

Offer: a flat-fee catch-up, then books closed by the 10th every month with profit by job, and payroll run on your own Gusto/QuickBooks account (you keep control of the money). Miss the 10th and that month is free. Month to month after 3 months.

Worth a 20-minute look at your books this week? No charge.

[Name], IRS-registered tax preparer (PTIN)
[Firm], [physical address] | Reply 'no thanks' and I won't email again.
- Subject: re: profit by job

Hi [First name], following up once. Two things I usually find in a 20-minute look at a contractor's QuickBooks: customer deposits booked as income, and payroll taxes sitting in the wrong account. Both distort what you think you earned. Happy to check yours, free, either at your shop or by screen share. Does Tuesday or Thursday morning work?

[Name] | [Firm], [address] | Reply 'stop' to opt out.
- Subject: closing the loop

Hi [First name], I'll stop here. If tax season gets busy and the books are behind, our catch-up is a fixed price quoted after a free look, and we work with your existing CPA if you have one. Number's below.

[Name] | [Firm], [address], [phone] | Reply 'stop' to opt out.

**Linkedin message:** Hi [Name], I run a small Champaign bookkeeping and payroll service just for trades contractors (job costing, payroll on your own Gusto/QBO, books closed by the 10th). Not selling anything here. I'd value 10 minutes of your view on what your office struggles with most at month-end.

**Voicemail:** Hi, this is [Name] with [Firm] in Champaign. We do bookkeeping and payroll just for trades contractors: books closed by the 10th with profit by job, payroll on your own account. I'd like to take a free 20-minute look at where your books stand. My number is [phone]. Again, [Name], [phone]. Thanks.

### Discovery questions

- How many people on payroll, how often do you run it, and who runs it today?
- What software: QuickBooks Online or Desktop, field-service software, payroll provider?
- How far behind are the books right now? When did you last see a P&L you trusted?
- Can you see profit by job or by service vs install? How do you price jobs today?
- Do you take deposits, progress bill, or hold retainage?
- Who does your taxes, and what do they charge? Do they also do your bookkeeping?
- Has a lender, bonding company or insurer asked for financials recently?
- What would have to be true for you to hand this off next month?
- What do you pay now in total (bookkeeper wages/hours, CPA, software)?

### Objections

| objection | response |
|---|---|
| You're a college kid. | Fair. That's why you keep control of the money: payroll runs on your own account, and every return and close is reviewed by an Enrolled Agent/CPA we contract. We're insured, we have a written data-security plan, it's month to month, and if we miss the 10th you don't pay. Try the catch-up first and judge the work. |
| My CPA does this. | Great, we work alongside them. Most CPAs would rather receive clean books than build them. We close monthly so they can focus on tax planning. Want me to send them a sample month-end package? |
| My wife/office manager does the books. | Then we're backup and cleanup: she keeps entering, we reconcile, job-cost and close. That's usually 2-4 fewer hours a week for her. |
| Too expensive / Bench is $399. | Bench's $399 doesn't run your payroll or job-cost your work. Bookkeeper360 starts at $400 plus $200 for payroll. We're $450 for both, local, with a deadline guarantee. |
| I don't want anyone in my bank account. | We use read-only bank feeds and never hold or move your money. Your payroll provider debits your account under your login and you keep your IRS EFTPS access. |
| Call me after tax season. | Understood. Can I do the free 20-minute look now so you know what the catch-up would cost before your CPA asks for the books? |

**Proposal outline:** 1) What we found (books status, specific issues from the free look); 2) Catch-up scope, fixed price, deliverables and date; 3) Monthly service: what's included, the 10th-of-month close guarantee, payroll on the client's own account, monthly 30-minute call; 4) Tax return scope and price; 5) What we don't do (audits/reviews/attest; we never hold funds; we are not CPAs); 6) Price table and terms (3-month minimum, then month-to-month, ACH in advance); 7) Security and insurance (WISP, E&O); 8) Signature + deposit.

### Suppliers or partners

| name | role | source_id |
|---|---|---|
| Contract Enrolled Agent or CPA reviewer (local or remote; to be identified, U) | Review returns and catch-ups until founder is an EA | F01-S007 |
| Johnstone Supply (Urbana), Crossroads Contractor Supply, Illini Contractors Supply | Counter referrals/sponsorship to reach trades owners | F01-S031 |
| Local accounting firms (e.g. Accounting Plus Tax Solutions, West & Company, Feller & Kuester, MH CPA PLLC) | Potential overflow/referral partners for monthly bookkeeping (also competitors) | F01-S032 |
| Intuit QuickBooks Online / ProAdvisor program | Ledger platform and directory listing | F01-S021 |
| Professional liability broker (e.g. Insureon marketplace) | E&O policy | F01-S025 |

### Software stack

| tool | price | purpose |
|---|---|---|
| QuickBooks Online (client-paid) + QBO Accountant | $38-$340/mo client; accountant access free (E) | Ledgers |
| Gusto or QuickBooks Payroll (client-paid) | U | Payroll on client's account |
| Practice management/portal | ~$30-60/user/mo (E) | Workflow, secure document exchange |
| Professional tax software | U | Returns |
| Google Workspace | ~$15/user/mo (E) | Email/docs |
| Spreadsheet CRM | $0 | Pipeline tracking |

**Student weekly schedule:** Term (15 h): Mon/Wed/Fri 7:00-9:00 supply-house mornings + shop visits (6 h); Tue/Thu 12:00-13:30 call block to business lines (3 h); Sat 3 h delivery/review of client closes; Sun 2 h admin, pipeline review, follow-up emails, EA study log; plus 1 h of slack. Jan-Apr: drop new prospecting to ~4 h and protect delivery and exams. Summer: 40 h (20 selling, 10 delivery, 10 EA study).

### Weekly metrics

| metric | target |
|---|---|
| Owner/office-manager conversations | 15/week in term |
| Discovery meetings or free books-looks | 2/week |
| Signed catch-ups / retainers | 1 every 2-3 weeks |
| MRR | >= $1,750 by day 90; >= $5,000 by month 12 |
| Delivery hours per client-month | <= 6 |
| Closes delivered by the 10th | 100% |
| Monthly logo churn | < 1.5% |
| Referral-sourced leads | >= 1/month from month 4 |

### First 10 actions

- Get PTIN online ($18.75)
- Choose the HVAC/plumbing/electrical vertical and write the one-page offer with a deadline guarantee
- Build the CRM from prospects.csv (46 orgs) + Bloomington additions
- Draft WISP from IRS Pub 5708 and an engagement letter that excludes CPA wording and fund custody
- Identify 2-3 contract EA/CPA reviewers and agree hourly terms (no payment until needed)
- Week 1: 40 calls, 15 visits, 3 supply-house mornings
- Ask 5 local accounting firms if they turn away monthly bookkeeping/payroll (referral test)
- Run the first free 20-minute books-looks; quote catch-ups at fixed prices
- Buy E&O only upon first signed engagement; collect 50% deposits by ACH
- Time-track every delivery hour; review continue/pivot/kill at day 90

