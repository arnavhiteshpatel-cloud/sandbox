# R03: Managed AI-assisted back-office service desk for independent P&C agencies (T17-001 merged with T04-018), evaluated standalone and as a stepping-stone to F03

_Compiled by the coordinator from the deep-dive analyst's structured output (deep_dive.json) because analysts could not write prose files in this environment. Grades: A primary, B association/research, C press/company, D forum/listing, E estimate, U unknown. Source ids refer to research/deep_dives/R03/sources.jsonl and deliverable 14._

## Analyst's summary (verbatim hand-back)

## R03 deep dive: managed back-office service for independent P&C agencies (T17-001 merged with T04-018)

**Verdict: weakened compared with both teams.** This is a real, legal, recurring business that can be tested for under $1,000. But the teams priced it too high and overstated how much it feeds F03. It is worth doing as a small, capped side-business or apprenticeship for 5–10 agencies. It should not be a finalist, and it should not be treated as F03's source of acquisition deals.

All four files are in `/home/user/sandbox/atlas-60m/research/deep_dives/R03/`:
- `deep_dive.json` has the full schema, including `launch_kit` and answers q01–q28.
- `model_spec.json` has every key in `build_model.PARAMS`. I built and recalculated the workbook with LibreOffice: 96 checks, 0 mismatches, 0 formula errors.
- `sources.jsonl` has 39 sources, R03-S001 to S039.
- `prospects.csv` has 38 real independent agencies in central Illinois, retrieved from Progressive's public agent directory pages across 13 towns. HUB, Gallagher and the bank-owned First Mid are flagged as not fitting the target customer.

### Base-case owner earnings (SDE)
I followed the red-team conventions: `fractional_staffing` = 1, `founder_delivery_fte_at_capacity` = 0.15, `founder_eff_y1` = 0.20 and `founder_eff_y2p` = 0.25.

| | Year 1 | Year 3 | Year 10 |
|---|---|---|---|
| Base SDE | **$2.9k** | **$27.8k** (~7 clients) | **$127.5k** (~34 clients) |
| Pessimistic SDE | −$5.5k | −$7.3k | −$19k (he would stop at day 90) |
| Optimistic SDE | $28k | $304k | $2.0M |

- **Year 4 dips to −$18.8k** because the base hires one seller that year and pays for the ramp.
- **Without any hire**, base SDE levels off at about $50k a year with about 10 clients.
- **Against the teams:** they had $100k (T17) and $60k (T04) in year 3. My base is about 0.53× the blind estimate, close to the red team's 0.58× pattern. That figure came out of the evidence; I did not aim for it.
- **Funding need:** the lowest cumulative cash in the base case is −$4.7k.
- **Value:** base year-10 EBITDA after paying the founder a market wage is about $104k. At about 3× that is roughly $300k.

### The five numbers that matter most
1. **Price is about $1,000 a month, not $2,000 (estimate anchored to grade-C vendor prices).**
   - Insurance-trained offshore assistants sell a full-time dedicated person for $1,730–2,349 a month. Agency VA lists $2,349 a month, or $3,449 for a trained team (R03-S011). InsuranceVAs charges $10–12 an hour (R03-S012).
   - A 4–12 person agency will not pay the teams' $2,000 for a part-time service.
   - Price is the biggest swing factor. At $700 the business never makes money. At $1,500, year-3 SDE is about $59k.
2. **Staff hours per client: about 27 a month (estimate, unmeasured).** With student staff at about $2,900 per full-time-equivalent, that leaves about $367 a month per client (37%), not the teams' 65%. At 40 hours a client, the base goes negative once a seller is hired.
3. **Churn: about 3% a month, or 31% a year (estimate).** Competitors sell with "no contracts or minimums". ReSource Pro's claim that 96% of clients stay a decade is unaudited marketing about large clients.
4. **Founder selling time: 0.20–0.25 of a full-time seller, giving about 3–4 new clients a year.** This is the binding constraint. If he left premed and sold at 0.6, year-3 SDE would be about $61k.
5. **The local market is thin (grade A, Census County Business Patterns 2023).**
   - The 12 core counties around Champaign have 320 agency establishments, but only 62 have 5 or more employees, and that count includes captive agents. State Farm and Country Financial are headquartered in Bloomington.
   - Champaign County has 91 establishments, 22 of them with 5 or more employees.
   - Illinois has 5,679 establishments, 1,510 with 5 or more employees. I estimate 500–750 of those are independent agencies of a viable size.
   - The work can be delivered remotely, so there are enough prospects for 20–40 clients. But trust is built in person, so selling slows outside driving range.

### Primary-source findings that change the picture
- **Licensing (grade A, FindLaw reproduction; ilga.gov returned 503 and a TLS error):**
  - Pure clerical work is not selling, soliciting or negotiating under 500-10 and 500-15(a), so it needs no licence.
  - However, **500-15(b) bars anyone without a licence from offering, for a fee, any "advice, counsel, opinion, or service with respect to the benefits, advantages, or disadvantages under any policy."** Policy checking, coverage comparisons in renewal packets, and answering certificate holders' coverage questions sit close to that line.
  - The 500-20 clerical exception covers **employees** of insurers and producers, not outside vendors.
  - **So the P&C licence (F03 step 1, about $700, open at 18) is genuinely useful for this business.**
  - Fees must be flat or per task, never tied to premium (500-80).
  - Whether the service firm itself needs a business-entity licence is unknown.
- **Data security (grade A):**
  - Illinois has adopted NAIC model #668 as the Insurance Data Security Law, 215 ILCS 215 (NAIC lists it as 2024; the effective date is unknown).
  - Its vendor-oversight section (Section 10) **does not apply to licensees with fewer than 50 employees**, which is almost every target client. That lowers the legal burden, but buyers still worry: 48% of agencies not using AI cite security and privacy.
  - The rule on investigating a security incident (Section 15) still reaches incidents inside a vendor's systems.
  - Illinois' insurance privacy rule (50 Ill. Adm. Code 4002, NAIC model 672) mirrors federal Reg P (12 CFR 1016.11). A service provider may use client data only to perform the service. Reg P's own example says it "could not… use that information for your own marketing purposes." I read the federal rule, not the Illinois text.
- **Software absorbing the work:**
  - Vertafore AMS360 now ships live AI agents for reconciliation and policy checking, claiming 90% time saved (vendor claim, R03-S018).
  - Certificial gives agents certificate-of-insurance tools for $0.
  - Two of the named tasks (commission/download reconciliation and policy checking) are turning into features of the agencies' own software.
- **Market data:** Big I says about 37,000 independent agencies and 87% with a perpetuation plan. Its own pages disagree on AI use (54% on the summary page, 46% in the technology report).

### Fatal risks
1. The price ceiling set by full-time offshore assistants meets premed selling capacity: if pilots convert only at $700–800, there is no business.
2. Agency software vendors absorb reconciliation, policy checking and certificates.
3. A wrong certificate (for example, additional-insured wording) causes an errors-and-omissions claim, or a client's data leaks through shared logins.
4. Conflict of interest: a licensed producer who is also a vendor to competing local agencies. Many principals will refuse, which shrinks exactly the central-Illinois market where his trust is built.

### Effect on the F03 path
- **Operating know-how: yes, and it is the real benefit.** He would learn AMS systems, carrier downloads, commission accounting, ACORD forms and endorsements. A cheap servicing desk is also the margin lever when he buys small books. I estimate it saves about $15–25k a year in servicing cost per book of roughly $200k commissions. RT3 found small books pencil out at 1.5–1.75× commissions.
- **Credibility: modest but real** with 10–30 principals.
- **"Proprietary deal flow": mostly illusory, for three reasons.**
  - **Size mismatch.** Agencies that can afford a $1,000-a-month retainer (5–20 staff, $1–5M revenue) are worth more than he can finance; RT3 says whole agencies need at least $112k cash and a price of 5× EBITDA or less. The micro-books he could buy cannot afford the service.
  - **Data rules.** Client data cannot legally or ethically be used to find or price deals.
  - **Arithmetic.** About 2.3% of agencies change hands each year, so 30 clients produce about 0.7 sales a year, mostly to private-equity-backed buyers with earnouts. That means about 0.1–0.3 qualified conversations a year for him (estimate).
- **Better sourcing for F03:** buy the Illinois Department of Insurance's licensee lists ($150–300 by zip code or the downstate region) and write to producers aged 60 and over. That gives more deal flow with no conflict.
- **Net:** F03 is unchanged and remains the main path. R03 is an optional apprenticeship and servicing engine. If he runs it, serve agencies outside the territory where he will produce, and sign contracts that forbid using client data or soliciting clients.

### $1,000 test
- **Spend:** about $220 mileage, $180 materials and agreements, $120 tools, $250 E&O/cyber (bound only when the first pilot signs), $230 reserve.
- **Day 90 thresholds:**
  - **Continue** if there are at least 3 paid $400 pilots from no more than 60 principal conversations, at least 2 retainers at $900 a month or more, 30 staff-hours or fewer per client a month, and zero errors that reach a client or certificate holder.
  - **Pivot** if retainers clear only at $500–800 or delivery takes more than 30 hours per client. The pivot is one-off data clean-up projects, or the same service for MSPs or accounting firms.
  - **Kill** if there are fewer than 2 pilots after 50 conversations, no retainer at $800 or more by day 120, any data incident, or most prospects say their software or offshore assistant already does it.

### What would make me wrong
- Agencies treat it as a replacement for a US CSR and pay $1,500 or more.
- AI cuts delivery to 18 hours or less per client, lifting the margin to 55–60%.
- Churn turns out at 1.5% a month or less because the service becomes embedded.
- He leaves premed by about 21 and sells full-time.
- Client principals really do invite him into deals at 5× EBITDA or less, or small books at 1.75× commissions or less.
- Agencies want humans to run the software vendors' new AI agents, which would turn this into a higher-value "AI-agent operator" service.

### Not verified
- Prices for ReSource Pro, Patra and Cover Desk (none published).
- Big I's "Guide to Service Provider Contracts" (members only), so vendor-contract norms are unknown.
- Any Illinois Department of Insurance guidance on outsourced agency vendors (none found).
- Whether Illinois has a certificate-of-insurance statute (the CIAB page returned 429).
- Wages for the Champaign metro area (the BLS API hit its daily limit).
- Hours per task, and churn, have no primary data. Both are estimates, and the pilot time study is the first real measurement.

## Verdict vs team view

weakened

## Why

It is a real, recurring, legal and cheap-to-test business, but the teams over-priced it and over-stated the F03 synergy. (1) Price: insurance-specialised offshore VAs sell a full-time dedicated person for $1,730-2,349/month (R03-S011, R03-S012), so a 4-12 person agency will not pay the teams' $2,000/month for a fractional service; the defensible base is ~$1,000/month, and contribution after US student labour is ~37%, not 65%. (2) Absorption: Vertafore now ships live AI agents for commission/download reconciliation and policy checking inside AMS360 (claims 90% time saved), and Certificial gives agents free COI tooling (R03-S018, R03-S019); two of the named tasks are becoming AMS features. (3) Base year-3 SDE is ~$28k (team $100k T17 / $60k T04), about 0.53x the blind estimate, with ~7 clients, because a premed founder sells at 0.20-0.25 FTE and churn is ~3%/month. (4) F03 feed: the operating know-how and credibility are real and valuable for servicing acquired books, but 'proprietary deal flow' is mostly illusory. The agencies that can afford the service (5-20 staff, $1-5M revenue) are too big for him to buy, and the micro-books he can afford cannot afford the service. Using client data to source deals is barred by GLBA reuse limits (50 Ill. Adm. Code 4002, mirroring 12 CFR 1016.11) and by any sane vendor contract. And being a licensed producer and a vendor to competing local agencies at the same time is a conflict many principals will refuse. Keep it as an optional, small, capped side-business or apprenticeship (5-10 clients, preferably outside the territory where he produces), not as a finalist or as the F03 sourcing engine.

## Business model

Sell a flat monthly retainer (base $1,000/month, plus a $400 paid 30-day pilot) to 4-15 person independent P&C agencies in Illinois and nearby states. In return, a small US-based team does the agency's repetitive back-office work inside the agency's own AMS (HawkSoft, EZLynx, AMS360, Applied Epic, QQCatalyst, NowCerts) under the agency's written procedures, with a same-business-day turnaround SLA. The work: ACORD 25/27/28 certificates issued from agency templates and holder lists, endorsement/policy-change processing from producer instructions, carrier download and commission-statement reconciliation, AMS data hygiene (duplicates, missing effective dates, mis-filed documents), renewal-remarketing data packets (exposures, loss runs, prior apps assembled for the producer), and quoting data entry into carrier raters. Delivery: an intake mailbox per agency, LLM/document-AI extraction and pre-fill, a human doer (part-time UIUC student at $16.50-18/h) and a QA check by the founder or a senior student before anything leaves. The agency's licensed staff keep all client conversations about coverage, binding and advice. Pricing is per agency per month, never tied to premium or sales (215 ILCS 5/500-80). Compliance: a written information-security programme, MFA and least-privilege AMS logins issued by the agency, no NPI on personal devices, a data-processing and confidentiality agreement that bars any use of client data except to perform the service, E&O and cyber cover. Customer acquisition: in-person visits and calls to principals within 1.5 hours of Champaign, state-association events, and referrals from satisfied principals. Ideally the founder holds a P&C producer licence, which removes the 215 ILCS 5/500-15(b) grey zone around fee-based 'service' on policy benefits.

## Ideal customer profiles

| name | firmographics | pain | budget_evidence | source_ids |
|---|---|---|---|---|
| Owner-run independent agency with a service-capacity gap | 4-15 employees; ~$0.6-3M revenue (at Best Practices ~$228k revenue/employee, T04-S020); commercial + personal mix; single or 2-3 offices in central Illinois (core 12 counties hold 62 NAICS 524210 establishments with 5+ employees, including captives; R03-S025); principal typically 50+; HawkSoft/EZLynx/AMS360/Epic user | A CSR vacancy, retirement or leave; COI and endorsement backlogs; bad AMS data; finding and screening talent is a top stated challenge (R03-S027) | A CSR in agencies costs a median $46,710/yr and a policy-processing clerk $49,900 before benefits (R03-S031); a full-time offshore insurance VA costs $1,730-2,349/mo (R03-S011/S012). $1,000/mo is about 25% of a US CSR's loaded cost. | ["R03-S025", "R03-S027", "R03-S031", "R03-S011", "R03-S012"] |
| Agency burned by, or too small for, a full-time offshore VA | 3-8 employees; workload too lumpy for a dedicated 40 h/week VA (vendors sell full-time only: MyOutDesk 'every placement as full-time and dedicated', R03-S017; InsuranceVAs 40 h/week, R03-S012); owner uneasy about offshore NPI handling | Supervision burden, time-zone lag, data-security worries (48% of non-AI agencies cite security/privacy, R03-S028) | Already paying or quoted ~$1,700-2,300/mo for a full-time VA; part-time generic VA $1,000-1,800/mo (R03-S016) | ["R03-S012", "R03-S016", "R03-S017", "R03-S028"] |
| Project buyer: AMS clean-up / migration / pre-perpetuation tidy-up | Any size 3-30 staff; changing AMS, merging books, or preparing for a sale or perpetuation (87% have a perpetuation tool or plan, R03-S027) | Duplicate records, blank effective dates, missing policy numbers (Big I guide, R03-S029), which hurt carrier downloads, AI tools and valuation diligence | U: no published prices for AMS data-cleanup projects; estimated $1,500-5,000 per project (E) | ["R03-S029", "R03-S027"] |

## Initial offer

'Your back office, handled by end of day': a flat monthly fee covering certificates, policy changes, download and commission reconciliation, AMS clean-up and renewal prep. Every item is human-checked, done inside your AMS under your procedures, with US-based staff and no long contract. It starts with a $400 30-day pilot that includes a before/after time study; if measured staff hours saved are below the agreed baseline, the second month is free. Tiers: Starter $800/mo (up to ~60 transactions), Standard $1,000-1,200/mo (up to ~120), Plus $1,500/mo (up to ~200 plus monthly reconciliation). Overage $6 per transaction. Optional AMS data-hygiene sprint $1,500-3,000.

## Pricing

**Our price:** $1,000/month base retainer (range $700-1,500); $400 paid pilot; $6 per-transaction overage; $1,500-3,000 data-hygiene sprints

**Rationale:** It must sit clearly below a full-time insurance VA ($1,730-2,349/mo) because it buys fewer hours, while the SLA, US data handling, QA and no supervision justify a higher effective hourly rate (~$35-40 per delivered hour, versus $10-15/h offshore and ~$31/h loaded for a US policy clerk). At $700/mo the model never makes money (base SDE peaks ~$9k); at $1,500/mo year-3 SDE roughly doubles. Price discovery in the pilot is the single most important test.

### Competitor prices

| competitor | price | source_id | grade |
|---|---|---|---|
| Agency VA - dedicated insurance VA | $2,349/month | R03-S011 | C |
| Agency VA - Trained Service Team (certificates, renewals, quoting) | $3,449/month | R03-S011 | C |
| InsuranceVAs - dedicated VA 40 h/week | $12/hour (~$2,080/mo, E); $10/hour for 3+ FTE | R03-S012 | C |
| Cyberbacker (generic VA) | Part-time (<=20 h/wk) $1,000-1,800/mo; full-time $1,500-3,500/mo | R03-S016 | C |
| MyOutDesk (generic VA) | from $1,988/mo full-time only | R03-S017 | C |
| Cover Desk, Patra, ReSource Pro | Not published (quote/call required) | R03-S013 | U |
| Certificial (COI platform for agents) | $0 Agent & Broker plan | R03-S019 | C |
| Instafill.ai (form autofill) | $99/mo for 50 docs (self-serve) | R03-S020 | C |
| Vertafore AMS360 AI agents (Reconciliation, Policy Check) | Not published (U); bundled/add-on to AMS | R03-S018 | U |
| In-house US CSR / policy clerk (substitute) | $46,710-49,900 median wage (~$4,900-5,400/mo loaded, E) | R03-S031 | A |


## Market evidence

### Counts

| geo | metric | value | source_id | grade |
|---|---|---|---|---|
| United States | Independent P&C agencies (Big I Agency Universe Study 2026) | about 37,000 | R03-S027 | B |
| United States | NAICS 524210 establishments (all agencies/brokerages incl. captives), CBP 2023 | 133,728 establishments; 818,561 employees | R03-S026 | A |
| Illinois | NAICS 524210 establishments, CBP 2023 | 5,679 (4,169 <5 employees; 990 5-9; 299 10-19; 132 20-49; 87 50+) | R03-S026 | A |
| Core 12 counties around Champaign (Champaign, Vermilion, Piatt, Douglas, Ford, McLean, Macon, Coles, DeWitt, Moultrie, Edgar, Iroquois) | NAICS 524210 establishments, CBP 2023 | 320 total; 242 <5 employees; 43 5-9; 16 10-19; 3 20-49 | R03-S025 | A |
| Champaign County | NAICS 524210 establishments | 91 (67 <5; 14 5-9; 8 10-19); 419 employees | R03-S025 | A |
| Ring 2 (Sangamon, Peoria, Tazewell, Kankakee, Livingston, Woodford, Logan, Morgan, Shelby, Cumberland, Christian) | NAICS 524210 establishments | 399 (293 <5; 67 5-9; 13 10-19; 6 20+) | R03-S025 | A |
| Core 12 counties | Estimated independent agencies with 5+ employees (ICP-1 pool) | ~25-35 (E: 62 establishments with 5+ employees x ~40-55% independent share; captives such as State Farm and Country Financial are headquartered in Bloomington) | R03-S025 | E |
| Illinois | Estimated independent agencies with 5+ employees | ~500-750 (E: 1,510 x 35-50%) | R03-S026 | E |
| Central Illinois (13 towns) | Named independent agencies retrieved from Progressive directory | 38 listings (prospects.csv) | R03-S033 | C |
| Illinois downstate | Licensed business-entity producers list purchasable from IDOI | $300 per downstate list (zips 60845-62999) | R03-S032 | A |

**Notes:** The local pool is thinner than the team implied. Most central-Illinois agency establishments have fewer than 5 employees, and those cannot fund a $1,000/month retainer. A fair share of the rest are captive offices or branches of national brokers (HUB, Gallagher and bank-owned First Mid appear in the directory) that have in-house or offshore operations. Delivery is remote, so the addressable market is really Illinois plus the Midwest (several hundred to low thousands of ICP agencies). That is ample for 20-40 clients, but selling outside driving range is slower for a 19-year-old because trust is built in person. Census API now requires a key; counts come from the CBP 2023 flat files.


## Competitors

| name | pricing | positioning | weakness | source_id |
|---|---|---|---|---|
| Agency VA | $2,349/mo dedicated VA; $3,449/mo trained service team; $299/mo EOR | Insurance-trained offshore VAs and teams; renewals to binding, certificates, servicing; no contracts or minimums | Full-time seats; agency must manage the person; offshore NPI handling; month-to-month cuts both ways | R03-S011 |
| InsuranceVAs | $12/h (1 FTE), $10/h (3+ FTE), 40 h/week | Personal and commercial lines VAs: COIs, endorsements, renewals, quoting | Full-time only; supervision; time-zone and quality variance | R03-S012 |
| Cover Desk | Not published | Insurance VA staffing for agencies, MGAs, carriers; dedicated and on-demand | Same staffing model; price opaque | R03-S013 |
| Patra | Not published | AI-powered managed services (policy checking, COI processing), licensed small-account management, VAs; 25M+ transactions/yr | Built for larger brokers; minimum volumes likely (U) | R03-S014 |
| ReSource Pro | Not published | Full insurance operations outsourcing, compliance, technology; 3,600+ organisations | Enterprise focus; small agencies not core (E) | R03-S015 |
| Vertafore AMS360 AI agents | Not published | In-AMS Reconciliation Agent and Policy Check Agent (claims 90% time saved), certificates workflow | Only for Vertafore users; agencies still need someone to run exceptions | R03-S018 |
| Certificial | $0 for agents/brokers | Smart COIs, client self-service | Needs adoption by holders; set-up work, which a service could do | R03-S019 |
| Coverflow / Indemn / Instafill and similar AI startups | Mostly unpublished; Instafill $99/mo self-serve | AI agents for COIs, policy checks, intake, proposals | Software, not done-for-you; small agencies lack time to implement | R03-S021 |
| Generic VA firms (Cyberbacker, MyOutDesk) | $1,000-3,500/mo | Cheap general admin labour | No insurance training | R03-S016 |

## Customer acquisition

### Channels ranked

| channel | why | cost_per_month | expected_conversion | grade |
|---|---|---|---|---|
| In-person drop-in plus a follow-up call to principals within 1.5 h (Champaign, Bloomington-Normal, Decatur, Danville, Mattoon) | Conservative 50+ principals buy from people they have met; a 19-year-old's credibility comes from showing up with a working demo on public ACORD forms | $80-150 mileage | ~1 pilot per 12-20 principal conversations (E) | E |
| Referrals from pilot clients and their peer groups/clusters | Agency owners talk in clusters and association committees | $0-100 | Unknown until 3+ satisfied clients (U) | U |
| State association events (IIAI, PIA of Illinois) - attend as a guest or student, not as an exhibitor at first | Where principals gather; vendor halls are the incumbent channel (team T17) | $0-300 per event | Mostly meetings, not closes (E) | E |
| Phone and email to agency main lines from public websites | Cheap volume; low reply rate | $0-30 (email tool) | 2-5% reply-to-meeting (E) | E |
| LinkedIn to principals and operations managers | Works for younger operations managers | $0 | Low (E) | E |

### Funnel

**Touches per week:** 25

**Reply or connect rate:** ~25% of touches reach a decision-maker (E)

**Meeting rate:** ~30% of connects give a 20-minute discovery (E)

**Close rate:** ~20-25% of discoveries buy a $400 pilot; ~50% of pilots convert to a retainer (E)

**Cycle days:** 30-75 days from first visit to retainer (E)

**Grade:** E

**Notes:** At 0.2 selling FTE (~6-7 h/week) this gives ~0.25-0.35 new retainers per month, i.e. 3-4 a year: the binding constraint. The team assumed 3 pilots from 60 conversations within a month; I think that is the optimistic edge.



## Regulatory assessment

| requirement | authority_or_statute | founder_can_do_at_19 | cost_usd | source_id |
|---|---|---|---|---|
| Do not sell, solicit or negotiate insurance (no coverage conversations with insureds, no binding, no recommending carriers) unless licensed | 215 ILCS 5/500-15(a); definitions 5/500-10 | yes | 0 | R03-S001 |
| Fee-based 'advice, counsel, opinion, or service with respect to the benefits, advantages, or disadvantages under any policy' needs a producer licence (or another listed status). Policy checking, coverage comparisons in remarketing packets and answering certificate-holder coverage questions sit near this line; pure clerical work (data entry, issuing COIs exactly per agency instruction, reconciliation, AMS hygiene) does not. Mitigation: founder obtains the P&C licence (age 18+) and staff never discuss coverage with insureds. | 215 ILCS 5/500-15(b) | yes | 700 | R03-S001 |
| The clerical licensing exception covers EMPLOYEES of insurers/producers, not outside vendors; an outside vendor relies instead on not doing licensable acts. No DOI guidance on outsourced agency vendors was found (U). | 215 ILCS 5/500-20(b)(1)(A) | yes | 0 | R03-S003 |
| No pay tied to premium or sales: flat or per-task fees only | 215 ILCS 5/500-80 | yes | 0 | R03-S004 |
| Client agencies' information-security duties: Illinois Insurance Data Security Law (NAIC #668 adoption, 2024). Section 10 requires licensees to vet and contractually bind third-party service providers, BUT licensees with fewer than 50 employees are exempt from Section 10. Event investigation (Sec. 15) still applies and reaches events in a vendor's systems. | 215 ILCS 215/10, 215/15, 215/35 | yes | 500 | R03-S005 |
| GLBA privacy: a service provider receiving client NPI may use it only to perform the service; it may not use it for its own marketing (the federal Reg P rule; Illinois' insurance equivalent is 50 Ill. Adm. Code 4002, NAIC Model 672) | 50 Ill. Adm. Code 4002 (state); 12 CFR 1016.11 (federal analogue) | yes | 0 | R03-S010 |
| Data-processing/confidentiality agreement with each agency (use limitation, breach notice within 24-72 h, return/destroy data, no offshore transfer without consent, non-solicitation of the agency's clients and staff) | Contract (Big I 'Guide to Service Provider Contracts' is member-only, U) | yes | 300 | R03-S030 |
| Professional E&O plus cyber liability for the service firm | Market practice / client requirement (E) | yes | 2000 | R03-S039 |
| Employer obligations for student staff (Illinois minimum wage $15.00/h, payroll, workers' comp) | Illinois Minimum Wage Law | yes | 600 | R03-S038 |
| If the firm itself provides licensed 'service' under 500-15(b), it may need an Illinois business-entity producer licence with a designated licensed producer (U, not verified) | 215 ILCS 5/500 (business entity provisions, not read) | needs partner |  | R03-S001 |

## Operations and fulfilment

### Steps

| step | who | hours_per_unit | tools |
|---|---|---|---|
| Discovery + 2-week baseline time study (agency logs transactions and minutes per type) | Founder | 4 | Shared spreadsheet, Calendly-free scheduling by email |
| Onboarding: agency-issued AMS logins (least privilege, MFA), procedure capture for each task type, signed DPA, intake mailbox certs@ / service@ forwarding | Founder | 6 | Microsoft 365 Business Premium or Google Workspace, password manager |
| Daily intake triage and AI pre-fill (extract holder, additional insured wording request, policy numbers; draft ACORD 25 or endorsement request) | Student staff | 0.1 | LLM API (pennies/doc), Parseur/Instafill-type extraction, AMS certificate module |
| Human completion inside AMS per agency rules; any coverage question is escalated to the agency's licensed CSR/producer | Student staff | 0.15 | Agency AMS |
| QA check of every outgoing certificate and endorsement against the policy and agency instructions; log errors | Founder / senior student | 0.05 | QA checklist, error log |
| Monthly download/commission reconciliation and exception list | Student staff + founder review | 6 | AMS reports, spreadsheets (or the AMS's own reconciliation agent where licensed) |
| Monthly client report: volumes, turnaround, errors, hours saved vs baseline | Founder | 1 | Spreadsheet |

### Tools

| tool | price | purpose |
|---|---|---|
| Microsoft 365 Business Premium or Google Workspace Business | ~$22/user/mo (E, not re-verified) | MFA, device management, secure mail |
| Password manager (business) | ~$4-8/user/mo (E) | Vault for agency credentials |
| LLM API | <$0.01-0.05 per document (T17-S031) | Extraction and drafting |
| Parseur / Instafill | $49-129/mo Parseur (T17-S032); $99/mo Instafill (R03-S020) | Document extraction / form fill |
| Certificial | $0 for agents (R03-S019) | Client self-service COIs where the agency adopts it |
| E&O + cyber | ~$1,500-3,000/yr (E; Insureon small-business E&O avg $1,051/yr, R03-S039) | Liability |


## Unit economics

**Price per unit:** $1,000 per agency per month (+$400 pilot)

**Variable cost per unit:** ~$100 tools/fees (10%) + ~$483 staff labour (~27 h at $18/h loaded, $2,900 per 160 h FTE / 6 clients) + $50 G&A = ~$633

**Gross margin pct:** ~37% contribution after staff labour (team: 65%)

**Cac:** $300 cash + ~15-20 founder hours per won client

**Ltv:** ~$12,200 contribution at 3%/month churn ($367/month / 0.03)

**Payback months:** ~1 month on cash CAC; ~3-4 months if founder time is charged at $25/h

**Grade:** E

**Notes:** Hours per client and churn are unmeasured (E). Break-even sensitivities from the model: at $700/month the business does not earn its keep; at 40 staff-hours per client per month (4 clients/FTE) base SDE goes negative once a seller is hired. The pilot's time study decides everything.


## Decision-critical numbers re-verified

| claim | team_value | verified_value | changed | source_id | grade |
|---|---|---|---|---|---|
| Number of US independent P&C agencies | ~37,000 (T17-S038) | about 37,000 (Agency Universe Study 2026) | False | R03-S027 | B |
| Price an agency will pay per month | $1,500-3,000, base $2,000 (E) | Full-time insurance VA $1,730-2,349/mo; trained team $3,449/mo; so a fractional service is ~$700-1,500, base $1,000 (E anchored to C) | True | R03-S011 | C |
| Contribution margin | ~65% ($1,300 of $2,000) | ~37% at $1,000 with US student labour (E) | True | R03-S038 | E |
| Offshore substitute cost | PH staff ~$1,800-2,200/mo (D) | Insurance-specialised: $10-12/h, $2,349/mo (C) | False | R03-S012 | C |
| US clerical wage benchmark | $24.36/h bookkeeping clerk proxy (A) | Insurance claims & policy processing clerks in NAICS 524210 median $49,900/yr (~$24/h); CSRs $46,710 (May 2025) | False | R03-S031 | A |
| Licence needed for clerical outsourcing | No producer licence expected (E/U) | Pure clerical: no. But 500-15(b) bars unlicensed fee-based 'service' on policy benefits (grey for policy checking/coverage comparison), and the 500-20 clerical exception covers employees only | True | R03-S001 | A |
| Vendor data-security obligations | GLBA-type vendor-oversight rules (E/U) | Illinois enacted NAIC #668 (215 ILCS 215, 2024); vendor-oversight Sec. 10 does NOT apply to licensees with <50 employees; GLBA reuse limits (50 IAC 4002) restrict using client data | True | R03-S006 | A |
| Year-3 owner income (base) | $100k (T17-001); $60k (T04-018) | $27.8k base model (p: -$7k; o: $304k) | True | R03-S011 | E |
| Share of agencies using AI | 54% (T17-S038) | 54% on AUS summary page vs 46% in the ACT report from the same study (up from 15% in 2024) | True | R03-S028 | B |
| AMS vendors may absorb the tasks | Risk, unverified (U) | Confirmed: Vertafore AMS360 live Reconciliation Agent and Policy Check Agent (claims 90% time saved), certificate workflows; Certificial free for agents | True | R03-S018 | C |
| Local market density | 'Champaign/Chicago has dense agency population' | Core 12 counties: 320 establishments, only 62 with 5+ employees (incl. captives); Champaign County 91 (22 with 5+) | True | R03-S025 | A |
| Agencies with perpetuation plans (supply of deals) | n/a (RT3: 87%) | 87% have some perpetuation tool or plan (85% in 2024) | False | R03-S027 | B |

## The 28 research questions

**1. What is sold.** What is sold: a flat-fee monthly managed back-office service for independent P&C agencies. It covers COI issuance per agency instruction, endorsement/policy-change processing, download and commission reconciliation, AMS data hygiene, renewal-remarketing data packets and quoting data entry, all done inside the agency's AMS, human-checked, with a same-day SLA. Plus paid pilots and one-off data-hygiene sprints.

**2. Who pays.** Who pays: the agency principal/owner (or operations manager) of 4-15 person independent agencies, from operating expense that would otherwise fund a CSR or an offshore VA.

**3. Why they pay.** Why: staff scarcity ('finding and screening talent' is a key challenge, R03-S027); a CSR costs $46.7k median wage (R03-S031); backlogs of certificates and changes cost accounts; dirty AMS data blocks downloads and AI tools (R03-S029). They want a result without hiring or supervising.

**4. Problem solved.** Problem solved: service-capacity shortfall and slow turnaround on repetitive, rules-based servicing; inconsistent AMS data; unreconciled commissions.

**5. Purchase frequency.** Purchase frequency: monthly retainer (month-to-month, 30-day notice; competitors also sell with no contracts, R03-S011), plus occasional projects.

**6. Competitors.** Competitors: insurance VA staffing (Agency VA $2,349/mo, InsuranceVAs $10-12/h, Cover Desk), insurance BPOs (Patra, ReSource Pro), AMS-native AI (Vertafore Reconciliation and Policy Check agents; HawkSoft self-service certificates), free or cheap COI/AI tools (Certificial $0, Instafill $99/mo, Coverflow, Indemn), and in-house hires.

**7. How successful companies acquire customers.** How incumbents acquire: association and carrier events, agency networks/clusters, vendor certification programmes (e.g., 'Applied Certified Vendor', R03-S023), content/SEO with 'book a call' funnels (every VA site reviewed), LinkedIn outbound, referrals.

**8. Actual market prices.** Actual market prices: dedicated insurance VA $1,730-2,349/mo; trained team $3,449/mo; generic part-time VA $1,000-1,800/mo; COI software $0-99/mo; BPO prices unpublished (U). Our base: $1,000/mo.

**9. Gross and net margins.** Margins: contribution ~37% after US student labour, tools and G&A at $1,000/mo (E); team's 65% assumed $2,000 pricing. Base SDE margin ~37% in year 3 (SDE $27.8k on $75.8k revenue) and ~24% in year 10 ($127k on $535k) after a seller and growing overhead. Offshore delivery could push contribution to ~55-60% but undermines the 'US data handling' pitch.

**10. Sales cycle.** Sales cycle: 30-75 days from first visit to retainer (E); pilot 30 days.

**11. Licences/insurance.** Licences/insurance: none strictly required for pure clerical work (215 ILCS 5/500-15(a), 500-10). The 500-15(b) fee-for-'service'-on-policy-benefits clause makes policy checking and coverage comparison grey for an unlicensed vendor, so get the Illinois P&C producer licence (18+, ~$700 all-in per RT3; A). Also: E&O + cyber (~$1.5-3k/yr E), a written security programme, and DPAs with each agency. A 19-year-old can do all of it.

**12. Difficulty of establishing credibility.** Credibility difficulty: high-moderate. Principals are 50+, conservative and anxious about giving NPI to a student. Offsets: in-person visits, a working demo on public ACORD samples, a P&C licence, a paid pilot with a money-back clause, references after client #2.

**13. Initial capital.** Initial capital: ~$700-1,000 (licence optional ~$700; E&O/cyber binds only on the first signed client, roughly $150-250 down).

**14. Capital to scale.** Capital to scale to 20-40 clients: ~$30-60k cumulative (a hired seller's ramp plus a part-time ops lead), self-fundable in base only slowly; base model trough -$4.7k.

**15. What $1,000 validates.** $1,000 validates: whether 4-15 person agencies will pay $400 for a pilot and then $900+/month, measured hours per client-month, error rate, and whether the principal renews after month 2. It does NOT validate churn beyond 6 months or scalability beyond his own selling.

**16. What invalidates.** Invalidating results: fewer than 2 paid pilots after 50 principal conversations; pilots that won't convert at >=$800/mo; measured staff time >40 h per client-month; any QA escape that reaches a certificate holder; most prospects saying their AMS or a full-time VA already covers it.

**17. Founder hours.** Founder hours: ~15 h/week in term: ~6-7 selling, ~3-4 delivery/QA (~0.15 FTE), ~2-3 staff supervision, ~1-2 admin. A same-day SLA requires at least one student staffer on shift from client #2.

**18. Can employees do it.** Can employees do it: yes. The tasks are procedural and trained UIUC students can do them, but quality control and client trust stay founder-dependent until an ops lead exists.

**19. Recurring?.** Recurring: yes, monthly, but on soft month-to-month terms with an estimated ~3%/month churn (E). Switching costs are moderate: procedure capture, logins and habit, offset by low contractual lock-in and absorption of tasks by AMS AI agents.

**20. What stops replication.** What stops replication: little. Any VA firm, AMS vendor or local CSR can copy it. Defensibility comes only from local trust, documented procedures per agency, a QA track record and responsiveness. Defensibility 3/10.

**21. Operational risks.** Operational risks: a wrong certificate (e.g., additional-insured wording) creating E&O exposure for the agency and a claim against the vendor; a data breach through credential misuse; student staff turnover each semester; exam weeks breaking SLAs; scope creep into unpriced work.

**22. Likely bottleneck.** Likely bottleneck: founder selling time while premed (0.20-0.25 FTE). Second: price ceiling set by offshore full-time VAs.

**23. What extra capital unlocks.** What extra capital unlocks: a hired seller (only once churn and close rates are measured on 15+ clients), SOC 2 to move up-market, staff hired ahead of revenue. Capital does not create demand; below ~15 clients it mostly subsidises.

**24. Recession performance.** Recession performance: mixed-defensive. P&C is mandatory and commissions track premiums, but small agencies cut discretionary vendors first and may cut a $1,000/mo service before laying off a long-time CSR. Hard markets raise remarketing workload, which helps.

**25. Failure modes.** Failure modes: endless free or cheap pilots; becoming a custom CSR for one agency; pricing down to offshore rates; the AMS vendor shipping the task; a QA escape; a semester gap in staffing; the founder dropping it for MCAT.

**26. Exit.** Exit: sale of a client book to an insurance VA/BPO firm or local MSP at ~1.5-4x EBITDA after market wage (small IT-services comps 3-4x for <$1-2M revenue, T17-S008, B). A founder-dependent, month-to-month book sits at the low end. Base y10 EBITDA after market wage ~$104k -> EV ~$300k.

**27. Skills built even if it fails.** Skills built even if it fails: agency operations (AMS, downloads, ACORD forms, endorsements, carrier portals, commission accounting), selling to agency principals, managing part-time staff, information-security discipline, and a working network of 20-60 central-Illinois principals. These are directly reusable as a producer and as an acquirer integrating books (F03).

**28. Can it generate capital for a larger venture.** Capital for a larger venture: modest. Base cumulative retained cash ~$290k by year 10, but only ~$25-60k by years 3-5, about one SBA 10% equity injection for a small book (RT3: $15-25k equity for F03 book deals). Its larger value to F03 is a low-cost servicing desk that improves the margin on acquired books (E: ~$15-25k/yr saved per ~$200k-commission book), not deal flow or cash.

## The $1,000 validation challenge

### Spend items

| item | usd | why |
|---|---|---|
| Mileage for ~40 agency visits (Champaign, Urbana, Danville, Bloomington-Normal, Decatur, Mattoon) | 220 | In-person trust is the channel |
| Printed one-pagers, sample QA checklist, pilot agreement and DPA templates (self-drafted; ~1 h of legal review only after first LOI) | 180 | Professionalism and data-handling credibility |
| Tools for demo/pilots (LLM API credits, extraction tool month, business password manager, secure mailbox) | 120 | Working demo on public ACORD 25 samples; pilot delivery |
| E&O/cyber first instalment - only when the first pilot is signed | 250 | Clients will ask; do not bind earlier |
| Reserve (IDOI downstate business-entity list $300 only if the Progressive/website list is exhausted; association event guest fee) | 230 | Do not spend unless needed |

### Day1

- Draft the one-page offer and the pilot agreement (scope, $400, time-study clause, month-2-free guarantee, DPA terms).
- Build a prospect list from prospects.csv (38 named agencies) and agency websites; tag 5+ staff signals.
- Read 215 ILCS 5/500-10, 500-15 and 500-20; write a one-paragraph 'what we do / never do' compliance line for the one-pager.
- Decide on the P&C prelicensing course (shared with F03 step 1).

### Week1

- Build the demo: email request -> extraction -> pre-filled ACORD 25 -> QA checklist -> PDF, using public sample forms only (no real NPI).
- Visit 10 agencies and call 15; ask for a 20-minute discovery with the principal or ops manager.
- In each discovery capture monthly COI/endorsement volumes, minutes per task, AMS used, current VA/outsourcing and price, CSR vacancies.
- Get two E&O/cyber indications (quotes only).

### Month1

- 40+ principal conversations, 12+ discoveries.
- Goal: 3 paid pilots at $400 each, each with a signed DPA and agency-issued least-privilege AMS login.
- Run a 2-week baseline time study at each pilot before delivering.
- Recruit and train 1-2 UIUC students (paid hourly only when work exists).

### Day90

- Pilots complete with measured staff hours per client-month, turnaround and error log.
- Ask each pilot for a retainer at $900-1,200/mo; record price objections verbatim.
- Target: 2+ retainers, 1 written reference, 0 QA escapes.
- Decide on continue/pivot/kill; report to the coordinator and the uncle with the numbers.

**Continue if:** >=3 paid pilots from <=60 principal conversations AND >=2 retainers at >=$900/month by day 90 AND measured delivery <=30 staff-hours per client-month AND zero QA escapes

**Pivot if:** Pilots happen but retainers only clear at $500-800/month or delivery >30 h/client-month: pivot to project-only data-hygiene sprints ($1.5-3k) and treat the business purely as F03 operating apprenticeship; or pivot the same service to the MSP/CPA verticals (T17-019/005)

**Kill if:** <2 paid pilots after 50 principal conversations, OR 0 retainers at >=$800/month by day 120, OR any data incident, OR >50% of prospects say their AMS/VA already does it

**Why this tests real demand:** It requires cash payment ($400 pilots), signed data-processing agreements, real AMS access and a month-2 retainer decision at a stated price. Each is costly for a principal to fake. The time study produces the hours-per-client number the economics hinge on.


## Proving backing-worthiness

**Smallest credible demonstration:** Five agencies paying >=$900/month for 6+ consecutive months, with measured churn, <=30 staff-hours per client-month, zero QA escapes, and a documented close rate (pilots per 10 discoveries). At that point $50k for a seller has a measurable expected return (~0.8 new clients/month x ~$370 contribution x ~33-month life).

**Accelerate vs subsidise:** Below ~15 clients, capital subsidises: demand is limited by founder selling time and trust, not money. After 15+ clients with measured churn <=3%/month, capital for one seller accelerates (base: rep pays back in ~2-3 years). Large sums ($500k+) are not useful here; they belong in F03 book purchases, where this desk can be the servicing engine.


## Recession behaviour

Mixed-defensive. Agencies' revenue is commission on mandatory P&C premium, which holds up in recessions and rises in hard markets, and remarketing work increases. But a month-to-month $1,000 vendor is cut before a long-tenured CSR, and small agencies get more price-sensitive and more likely to switch to a $10-12/h offshore VA. Expect churn to rise from ~3% to ~4-5%/month in a downturn (E).

## Failure modes

- Selling time too thin while premed, so fewer than 5 clients ever (base plateau without a hire is ~10 clients, ~$50k SDE)
- Price compression to offshore-VA levels ($700/month means no profit)
- AMS AI agents (Vertafore Reconciliation/Policy Check, certificate automation) remove the highest-volume tasks
- QA escape on a certificate (additional insured / waiver wording) leading to an E&O claim and lost trust
- Data incident through shared credentials or a student's device
- Student staff turnover every semester; SLA breaks during exams
- Conflict of interest once he becomes a producer competing with client agencies, leading to client loss
- Scope creep: becoming an unpaid CSR for 1-2 large clients

## Exit path

**Path:** Sell the client book and procedures to an insurance VA/BPO firm, a regional MSP or an agency network; or fold it into his own agency platform (F03) as an internal servicing desk, where it is worth more as a cost centre than as a sale.

### Comps

| deal_or_benchmark | multiple | source_id | grade |
|---|---|---|---|
| MSP/IT services, revenue <$1-2M | 3-4x EBITDA | T17-S008 (Aventis Advisors, team source, not re-fetched) | B |
| MSP median, all deals | 8.9x EBITDA (larger firms; not applicable) | T17-S008 | B |
| Insurance agency books (for contrast - this is NOT an agency) | 1.0-2.5x commissions | T04-S028 (team source) | C |


## Realistic ceiling

As an owner-operated service: ~$100-150k SDE with 30-40 agencies and 1 seller by year 8-10 (base). With full-time commitment, offshore blending and 2-3 sellers: $0.5-2M EBITDA (optimistic, comparable to the team's $0.5-2M). Beyond that it must become software or be absorbed into an agency platform.

## Pathway C (capital engine -> larger enterprise)

Best use: an operating apprenticeship and servicing engine for F03, not a deal-sourcing machine. Sequence: (1) Get the P&C licence (F03 step 1, also cleans up the 500-15(b) posture). (2) Run the desk for 5-10 agencies, preferably outside the territory where he will produce, under contracts that bar using client data and soliciting their clients. (3) When he starts buying small books (F03; RT3: <=1.75x commissions pencil), the desk services the acquired books at student/offshore cost, which is the margin lever in book deals. (4) Any acquisition conversation with a client principal must be initiated by the principal, disclosed and walled off from service data. Expected acquisition flow from 30 clients (E): M&A ~2.3%/yr per agency means ~0.7 client agencies sell per year, mostly to PE-backed buyers with earnouts and at prices he cannot finance. Realistically 0.1-0.3 qualified conversations a year and a few percent chance per year of a closed deal. Sourcing small books directly (IDOI producer lists by zip $150-300, letters to producers 60+) gives more deal flow with no conflict.

## What would make this recommendation wrong

- Pilots convert at >=$1,500/month and agencies treat it as a CSR replacement, not a VA alternative: year-3 SDE roughly doubles (~$59k)
- Measured delivery is <=18 h per client-month thanks to AI, which lifts contribution toward 55-60%
- Churn proves <=1.5%/month (ReSource Pro-like stickiness) because procedures and access become embedded
- The founder leaves the premed track by ~21 and sells full-time (founder_eff 0.6 lifts base year-3 SDE to ~$61k)
- Client principals do in fact invite him into perpetuation deals at <=5x EBITDA or small producer books at <=1.75x commissions, i.e. the deal-flow synergy is real
- Illinois DOI or courts treat policy checking/COI work by an unlicensed vendor as licensable 'service' under 500-15(b), which would make the licence mandatory rather than optional (strengthens the F03 link, weakens the unlicensed standalone)
- AMS vendors' AI agents prove poor in practice and agencies want humans to run them, so the service becomes 'AI-agent operator' with more value, not less

## Launch kit

**Cold call script:** Hi, is this [Principal]? My name is [Founder]. I run a small back-office service in Champaign for independent agencies. Thirty seconds on why I'm calling: agencies around here tell me certificates, policy changes and download clean-up eat their CSRs' afternoons. My team handles that inside your own management system, every item checked before it goes out, same business day, and we never talk coverage with your clients. That stays with your licensed people. I'm not asking you to buy anything today. Could I come by for 20 minutes this week, show you a certificate workflow on sample forms, and ask how many of these you handle a month? [If yes: book a time. If 'we have a VA': That's helpful to know. Some agencies use us for the overflow or for the work they'd rather not send offshore. Would a comparison be useful?]

### Cold emails

- Subject: Certificates and policy changes off your CSRs' plate

Hi [Name],

I run a small Champaign-based back-office service for independent agencies. We issue certificates to your rules, process endorsements, reconcile downloads and commissions, and clean up AMS data. The work is done inside your system and checked by a person before it leaves, with same-day turnaround. Your licensed staff keep every coverage conversation.

We start with a 30-day $400 pilot and a time study. If we don't save the hours we agree on, month two is free.

Could I stop by for 20 minutes next week?

[Founder] | [phone] | [city]
(Reply 'no thanks' and I won't follow up.)
- Subject: Re: certificates and policy changes

Hi [Name], a quick follow-up. The question I'd ask in 20 minutes is: how many certificates and change requests did your team handle last month, and how long does each take? Most agencies don't know, and the answer usually decides whether outsourcing is worth it. Happy to bring a one-page time-study sheet you can keep either way.
- Subject: Closing the loop

Hi [Name], I won't keep emailing. If certificate or download backlogs ever spike (renewal season, a CSR leaving), I'm at [phone]. Pilots are 30 days, $400, and come with a data-handling agreement your E&O carrier will be comfortable with.

**Linkedin message:** Hi [Name], I run a small back-office service for independent agencies in central Illinois (certificates, endorsements, download/commission reconciliation, AMS clean-up). The work is done in your AMS, human-checked, same day, and no coverage conversations. I'd value 20 minutes to learn how your team handles this today, even if it's not a fit.

**Voicemail:** Hi [Name], this is [Founder] from [Company] in Champaign, at [phone]. We take certificates, policy changes and download clean-up off agency CSRs' plates, inside your own system and checked before anything goes out. I'd like 20 minutes to show you a sample workflow. Again, [phone]. Thanks.

### Discovery questions

- How many certificates, endorsement/change requests and loss-run requests did you handle last month? Is that seasonal?
- Who does them today, and roughly how many minutes each?
- Which AMS do you use, and do you use its certificate self-service or download/reconciliation features?
- Have you used offshore VAs or an outsourcing firm? What worked, what didn't, and what did it cost?
- Any open CSR roles or upcoming retirements?
- How do you reconcile carrier commission statements today, and how far behind are you?
- What would make you uncomfortable about an outside firm touching client data? What does your E&O carrier require?
- If this worked, what would you expect to pay monthly, and what would you need to see after 30 days to continue?
- Who besides you would need to agree?

### Objections

| objection | response |
|---|---|
| A Philippine VA costs me $12 an hour for a full-time person. | True, and if you can keep a full-time person busy and want to manage them, that's a good deal. We fit when the work is lumpy, you don't want to supervise anyone, or you'd rather keep client data with a US team under a written agreement. Run the pilot and compare cost per finished item, not per hour. |
| You're 19 / a student. | Fair. That's why every item is checked before it leaves, you keep all coverage conversations, it's a 30-day pilot with a money-back month, and I'll give you references from the agencies we serve. [Once licensed:] I also hold an Illinois P&C producer licence, so I know where the lines are. |
| Our AMS does certificates already. | Great, then we'd run it. Self-service and AI features still need someone to set up holders, handle exceptions and clean the data underneath. If the AMS covers it fully, we'll tell you in the time study and you won't need us. |
| I can't give an outsider access to client data. | You shouldn't without controls. We work only through logins you issue and can revoke, with MFA. A signed agreement says we use the data only to do your work: no other use, no marketing, no contact with your clients. We carry E&O and cyber insurance. |
| Too expensive. | Compare it with the hours your CSR spends. If the time study doesn't show savings worth more than the fee, you shouldn't continue, and month two is on us. |
| Are you going to poach my clients once you're licensed? | No. The contract bars us from soliciting your clients or using your data for anything but your work, and I don't sell in your market. [Only say this if true: restrict producing territory or client base accordingly.] |

**Proposal outline:** 1) What we heard (volumes, minutes, pain). 2) Scope: task types in and out (no coverage advice, no binding, no client coverage conversations). 3) SLA: same business day for requests received by 2pm; QA on 100% of outgoing items. 4) Security: agency-issued least-privilege logins with MFA, no local storage, breach notice within 24 h, data return/destruction, use limitation, no offshore transfer without consent. 5) Pilot: 30 days, $400, baseline time study, success metric, month-2-free guarantee. 6) Retainer tiers and overage. 7) Term: month-to-month, 30-day notice. 8) Insurance certificates (E&O, cyber). 9) Non-solicitation of the agency's clients and staff. 10) Signatures.

### Suppliers or partners

| name | role | source_id |
|---|---|---|
| Certificial (free agent plan) - optional client self-service COIs | Tool to set up for clients | R03-S019 |
| Instafill.ai / Parseur-type extraction | Document extraction and form fill | R03-S020 |
| Illinois Department of Insurance public data sales | Licensee lists for prospecting ($150-300) if needed | R03-S032 |
| E&O/cyber via an online small-business broker (e.g., Insureon) - quotes only | Liability cover | R03-S039 |
| UIUC student workers (hourly) | Delivery staff at >=$15/h | R03-S038 |

### Software stack

| tool | price | purpose |
|---|---|---|
| Microsoft 365 Business Premium or Google Workspace Business | ~$12-22/user/mo (E) | Mail, MFA, device policies |
| Business password manager | ~$4-8/user/mo (E) | Agency credential vault |
| LLM API | cents per document (T17-S031) | Extraction/drafting |
| Parseur or Instafill | $49-129/mo or $99/mo | Structured extraction / ACORD fill |
| Spreadsheet-based QA log and time study | $0 | Evidence for pricing and retention |

**Student weekly schedule:** 15 h/week in term. Mon/Wed 1-4pm: agency visits in Champaign-Urbana and Danville or Bloomington (6 h incl. driving). Tue/Thu 7-8am and evenings: follow-up calls/emails and proposals (2 h). Daily 30 min: QA queue review between classes (3.5 h). Fri 1 h: staff check-in and procedure updates. Sat 2 h: reconciliation reviews, client reports, admin. Students cover intake shifts 9am-5pm on rotation once there are 2+ clients. During exam weeks: no new pilots; pre-schedule student coverage.

### Weekly metrics

| metric | target |
|---|---|
| Principal conversations (live) | >=10 |
| Discovery meetings held | >=3 |
| Paid pilots started (cumulative by day 90) | >=3 |
| Staff-hours per client per month (time-study) | <=30 (kill >40) |
| Items delivered / on-time % | >=95% same-day |
| QA escapes reaching a client or holder | 0 |
| Retainer MRR | >=$1,800 by day 90 |

### First 10 actions

- Read 215 ILCS 5/500-10, 500-15, 500-20 and 500-80 and write the 'we never do' line (no coverage advice, no binding, no premium-based pay).
- Enrol in the P&C prelicensing course (shared with F03).
- Draft the pilot agreement and DPA (use limitation, non-solicit, breach notice, data return).
- Build the ACORD 25 demo on public sample forms only.
- Turn prospects.csv into a visit route (Champaign/Urbana/Savoy/St Joseph first, then Danville, Bloomington-Normal, Decatur, Mattoon).
- Visit or call 25 agencies in week 1; log every conversation.
- Get two E&O/cyber indications; bind only on the first signed pilot.
- Recruit 2 trusted UIUC students as on-call hourly staff; set up a password manager and MFA.
- Run baseline time studies before delivering any pilot work.
- At day 90, compute pilots, retainers, hours per client and errors; apply the continue/pivot/kill thresholds and report.

