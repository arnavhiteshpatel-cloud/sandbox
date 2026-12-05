# F05: Flat-fee Google Local Services Ads + Google Ads management for home-service contractors (central Illinois first, then Midwest mid-size metros)

_Compiled by the coordinator from the deep-dive analyst's structured output (deep_dive.json) because analysts could not write prose files in this environment. Grades: A primary, B association/research, C press/company, D forum/listing, E estimate, U unknown. Source ids refer to research/deep_dives/F05/sources.jsonl and deliverable 14._

## Analyst's summary (verbatim hand-back)

## F05 deep dive: flat-fee Google Local Services Ads + Google Ads management for home-service contractors

**Verdict vs team: weakened.** It is still the fastest, cheapest route to paid, recurring revenue for this founder. Nothing needs a licence, clients pay Google directly, owners decide alone, and a pilot can be sold within weeks. But several of the team's supports did not hold up when checked against live sources:
- the market is smaller than assumed;
- local incumbents are already present;
- Google has automated away part of what a manager used to do;
- small-business clients churn at about 5% a month.

Base year-3 owner earnings (SDE, which still includes the founder's own labour) come out around **$40k**. The team said $90k; the blind estimate was ~$60k.

All four files are written:
- `/home/user/sandbox/atlas-60m/research/deep_dives/F05/deep_dive.json` (every schema key, all 28 answers, launch kit)
- `/home/user/sandbox/atlas-60m/research/deep_dives/F05/model_spec.json` (all required parameters with p/b/o values, capital ladder, milestones)
- `/home/user/sandbox/atlas-60m/research/deep_dives/F05/sources.jsonl` (33 sources, 17 grade A)
- `/home/user/sandbox/atlas-60m/research/deep_dives/F05/prospects.csv` (48 real contractors; every website fetched and confirmed live)

### Business model in one paragraph
- **Customer:** owner-operated residential HVAC, plumbing/drain, electrical and roofing firms with 3–40 staff in Champaign-Urbana, Danville, Bloomington, Peoria, Decatur and Springfield.
- **Pilot:** 60 days at $400/month.
- **After the pilot:** $750–900/month for Local Services Ads plus Search, or $400/month for Local Services Ads only. Month-to-month, no setup fee, client owns every account and pays Google directly.
- **What's included:**
  - getting the firm through Google's screening (Google says 3–4 weeks);
  - setting budget, bid mode, job types and service area;
  - a small Search campaign for high-value jobs;
  - Google Business Profile and review routine;
  - call tracking;
  - a monthly report of booked jobs and cost per booked job, not clicks.
- **How it's sold:** manual cold calls plus walk-ins offering a free 15-minute "how you show up on Google" audit.
- **Who delivers:** the founder up to ~9 clients, then one salaried account manager per ~20 clients.

### What changed after re-checking (the decision-critical numbers)
1. **Lead disputes are gone (A).** Google ended manual disputes in July–August 2024. It now credits invalid leads automatically, usually within 30 days. Wrong-job and wrong-area leads are no longer credited at all (Google help page; Blue Corona post, 2024-07-24). The team listed "owners lack time to manage disputes" as a reason clients pay; that work no longer exists. The value now sits in setup (job types, service area, hours), speed of answering calls, and reviews.
2. **Badges were simplified (A/C).** One "Google Verified" badge replaced Guaranteed, Screened and License-Verified (October 2025 per Hook Agency). Google's money-back guarantee ended for services booked from Dec 7, 2025. Since Sept 2024 there is a Target cost-per-lead bid option. Google publishes no per-lead prices; it says they vary by location, job type, lead type and bid mode.
3. **The local market is small (A, Census County Business Patterns 2023 flat file).** The Census API needed a key, so I used the official flat file. Employer establishments in plumbing/HVAC, roofing and electrical combined:

| Area | Establishments |
|---|---|
| Champaign County | 97 (53 plumbing/HVAC, 22 of them under 5 staff) |
| McLean (Bloomington) | 85 |
| Peoria + Tazewell | 182 |
| Sangamon (Springfield) | 114 |
| Macon (Decatur) | 51 |
| Vermilion (Danville) | 25 |
| **Seven central-IL counties** | **554** |
| Illinois | 7,688 |
| United States | 217,414 |
| Eight other Midwest mid-size anchor counties | ~2,070 |
| Chicago collar counties | 2,583 |

   Many of these are commercial contractors. Roughly 300–350 residential-facing buyers exist in central Illinois (E), which caps the local book at about 30–35 clients before he has to sell remotely.
4. **The market is not unserved (C).** I read the homepage code of the 48 prospect sites:
   - 4 credit or load RYNO/Blue Corona (Bash, Bratcher, Dogtown, Glesco);
   - 9 reference Thryv and 5 reference hibu (small-business marketing vendors);
   - 4 already carry Google Ads tags (Morse, Freedom Roofing, Covenant, Rainforcing);
   - 3 run ServiceTitan.

   The team's "downstate is under-served" claim does not hold. Contractors already paying vendors are switch targets, though, not dead ends.
5. **Small-business churn is about 5% a month (A).** LocaliQ (USA TODAY Co. 10-K for 2025) reports "budget retention averaging 95%". Its core customer count fell from 14.3k to 13.3k (−7%), at an average of $2,794/month per customer including resold media. Thryv's 10-K says it is exiting its Marketing Services business by 2028. Agency surveys confirm budget cuts (42%) as the top churn reason and referrals (85%) as the main source of new business (AgencyAnalytics 2026, B).
6. **Competitor prices (C), unchanged from the team:**
   - Hook Agency: Google Ads + LSA from $2,000/month; most clients spend $5–8k/month total.
   - WebFX: $750, or $975 / 15% of spend, or $4,500 / 12%.
   - SearchKings: month-to-month, $0 setup, flat fee not published; claims to be the "largest manager of Local Services Ads accounts".
   - Scorpion: no published prices; Trustpilot complaints about lock-in contracts and websites taken down after leaving (D).
7. **Cost per lead (C).** LocaliQ's 2025 search ads data: home services average $90.92, HVAC $127.74, plumbing $129.02, electricians $93.69, roofing $228.15. Its average rose 10.5% year on year. LocaliQ cites a historical LSA average of about $60 per lead, with no date or sample given. I could not verify LSA prices by trade or metro (U).
8. **Google Partner badge (A)** needs $10,000 of ad spend per 90 days across managed accounts, a 70% optimization score and 50% of strategists certified. That is reachable at roughly 5–8 clients.
9. **Exit multiples (C, FE International, Oct 2026):** under $500k EBITDA sells for 2.5–4x (usually 2.5–3.5x SDE); SDE multiples run 2–4x. Buyers usually need seller financing or an earn-out. Unchanged.
10. **AI changes (A):** Google's AI Max for Search expands matching beyond chosen keywords and rewrites ad text. Ads in AI Mode follow-up queries are launching in the US (Google blog, Oct 2026). This is more automation pressure on what a manager adds.

### Unit economics (E unless noted)
- **Price:** $750 per client per month, base.
- **Variable cost:** about 10% (call tracking $40–100 per client per month from WhatConverts' published list, C; plus payment fees).
- **Gross margin:** ~90% while he delivers himself; ~57% once account managers are hired at about $5k/month loaded for 20 clients each.
- **Cost to win a client:** about $250 cash plus 10–15 founder hours.
- **Lifetime value:** about $7.6–12k at 5.5% monthly churn.
- **Payback:** under 2 months.
- **Monthly owner profit and clients needed:**

| Monthly owner profit | Clients needed |
|---|---|
| $5k | 8–9, delivered himself |
| $10k | ~20, with 1 account manager |
| $25k | ~50–55, with 3 account managers + 1 rep |
| $50k | 100+, across many metros |

### Driver model check (build_model.simulate on model_spec.json)

| Scenario | Year 1 SDE | Year 3 SDE | Year 5 SDE | Year 10 SDE | Notes |
|---|---|---|---|---|---|
| Base | ~$20k (6 clients) | ~$40k (15 clients) | ~$61k (35 clients) | ~$241k (83 clients) | Founder still part-time; first rep hired in year 4 |
| Pessimistic | ~$0 | ~$10k | — | turns negative | Side gig at ~4 clients; EBITDA after a market wage is negative throughout |
| Optimistic | — | ~$347k (69 clients) | ~$0.8M (119 clients) | — | Requires going full-time and selling across Midwest metros. Treat as an upper bound. |

### The $1,000 validation test
- **Spend (~$610, rest held back):**

| Item | Cost |
|---|---|
| Domain and email | $60 |
| Mileage for in-person visits | $250 |
| Printed audits | $60 |
| Call tracking, bought only after a paid signature | $240 |
| Held in reserve | $390 |

  No LLC, website or ad spend; clients pay Google directly.
- **Day 1:**
  - Pass the free Google Ads Search certification.
  - Build a list of 150 firms, starting from prospects.csv.
  - Audit 20 firms by searching Google publicly (are they in the Verified box, rating, review count, ad tag on site).
- **Week 1:** 60 dials plus 15 walk-ins, which should yield about 15 owner conversations and 4 audits.
- **Month 1:** at least 200 touches, 50 owner conversations, 12 audits, and 3 pilots paid in advance with verification submitted.
- **Day 90:** at least 45 days of booked-job data per pilot.
- **Continue if:** 3 or more paying clients by day 60, AND 2 or more renew at $700+/month by day 90, AND audits close at 15% or better, AND delivery takes 6 hours or less per client per month, AND at least one referral.
- **Pivot if:** 10+ audits produce fewer than 2 closes at $400. Options: one-time setup/verification at $300–500, another vertical, or pay-per-booked-job pricing.
- **Kill if:** fewer than 2 paid pilots after 150 owner conversations, OR no pilot renews at $600+, OR most pilots' cost per booked job is worse than their previous channel.
- **Why this is real demand:** every metric is a third party paying, signing or renewing.

### What capital buys
- **$10k:** a part-time appointment setter or coordinator. Speeds things up once there are 8+ clients and churn is 6% or lower.
- **$50k:** the first account manager, hired before the revenue that covers them.
- **$100k:** an account manager plus a rep in a second metro. Only after the founder's own sales are proven and a playbook exists.
- **$500k:** buying small agency client books at 2.5–3.5x SDE.
- **$1M:** mostly buys churn-prone revenue unless one acquisition has already been integrated with 80%+ client retention.
- **$5M+:** not useful yet.

The smallest credible proof for the uncle: 12 months of books showing 15+ paying clients averaging $700+, churn of 5%/month or less over six months, a measured close rate, and one hired account manager delivering 8+ clients to a written procedure.

### Regulation
- No licence is needed to manage advertising. I could not confirm via the statutes because ilga.gov returned 503 (U).
- The contractor, not the founder, must meet Google's screening: background checks, business registration, general liability insurance and state licences.
- The founder must:
  - follow Google's third-party partner policy: be transparent about costs, use one account per client, never verify a client's account as his own, never imply he is Google;
  - cold-call manually only. Business-to-business calls are exempt from most of the Telemarketing Sales Rule (16 CFR 310.6(b)(7)), but its misrepresentation rules still apply, and the TCPA bans autodialed or prerecorded calls and texts to cell phones without consent;
  - follow CAN-SPAM for cold email: there is no business-to-business exception, it needs a physical address and opt-outs within 10 business days, and penalties reach $53,088 per email.
- **Unverified:** the Illinois LLC fee (the Secretary of State site was unreachable; ~$150 is commonly cited, E) and Illinois sales tax on these services (U). All of this is doable at 19.

### Recession, exit, ceiling, Pathway C
- **Recession:** emergency HVAC, plumbing and drain demand holds up; owners cut marketing first. Expect churn to rise above 8%/month in a downturn (E).
- **Exit:** sell the client book at about 2–3.5x SDE with an earn-out.
- **Ceiling:** about $150–400k SDE with 80–150 clients and the founder full-time. Above $1M EBITDA only through acquisitions.
- **Pathway C (speculative):** use the agency as a cash and credibility bridge and a window into well-run trades firms. Later, acquire or partner in an HVAC/plumbing service company (licensed partner needed), where a marketing edge lifts EBITDA. Or turn the booked-job reporting into software.

### Five numbers that matter most
1. **Monthly churn ~5%:** LocaliQ 95% budget retention, customer count −7% (A). Model range 4–8%.
2. **Reachable local market ~300–350 residential firms:** 554 establishments in seven central-IL counties; 97 in Champaign (A for the counts, E for the residential share).
3. **Achievable price ~$750/month:** WebFX floor $750, Hook $2,000+, SearchKings no-setup month-to-month (C).
4. **Close rate per owner conversation ~2–4%:** unknown until the $1k test measures it (E).
5. **Founder delivery capacity ~9 clients in term:** 4–6 hours per client per month (E).

### Biggest risk
Google keeps automating Local Services Ads: auto-credits, Maximize-leads bidding, AI Max and AI Mode ads. Combined with a small local market and national low-price managers like SearchKings, a 19-year-old's flat-fee service could become a low-defensibility, high-churn job rather than a business. The test must show that owners renew at full price because of booked-job results, not because the pilot was cheap.

### Gaps
- LSA per-lead prices by trade and metro (U).
- Account manager pay: BLS returned 403 and its API hit the daily limit, so pay is an estimate (E).
- Illinois statutes and Secretary of State fees (unreachable).
- SearchKings and Scorpion fee levels (not published).
- Close rates for a 19-year-old seller (unknown).

Overpass/OpenStreetMap failed, so prospects came from YellowPages listings, with each website then fetched to confirm it is live.

## Verdict vs team view

weakened

## Why

Still the cheapest, fastest route to paid recurring revenue for this founder: no licence, client pays Google directly, owner decides alone, and a pilot can be sold within weeks. Several of the team's supports are weaker on re-checking. (1) Google removed manual LSA lead disputes in July-Aug 2024 and replaced them with automatic credits. It also merged the Guaranteed/Screened badges into one 'Google Verified' badge in Oct 2025 and ended the Google Guarantee for services booked from Dec 7, 2025 (A). These changes remove some of the manual work a manager used to justify a fee. (2) The local market is small. Champaign County has only 97 employer establishments across plumbing/HVAC, roofing and electrical (CBP 2023, A), many of them commercial; seven central-IL counties total 554. (3) The market is not unserved. Of 48 live central-IL contractor sites, 4 credit RYNO/Blue Corona, 9 reference Thryv, 5 reference hibu, and 4 already carry Google Ads tags (C). (4) SearchKings sells LSA management month-to-month with no setup fee and calls itself the largest LSA manager. (5) SMB churn is about 5%/month: LocaliQ reports 95% budget retention, and its customer count fell 7% in 2025 (A). Base year-3 SDE is about $40k (the model gives $40k; owner earnings including his own labour ~$40-60k), well below the team's $90k and close to the blind ~$60k.

## Business model

Sell owner-operated residential HVAC, plumbing, drain/sewer, electrical and roofing contractors (3-40 staff, roughly $0.5-10M revenue) a month-to-month, flat-fee 'Google lead engine' service. It covers: getting the firm through Google Local Services Ads screening and verification (documents, licence and insurance upload, background-check coordination; Google says 3-4 weeks); setting and adjusting the LSA weekly budget, bid mode (Maximize leads / Target CPL / Max per lead), job types, service area and hours; building and running a small Google Search campaign for high-value jobs LSA misses (installs, replacements, roofing); cleaning up the Google Business Profile and running a review-request routine, since reviews and responsiveness drive LSA ranking; call tracking; and a monthly one-page report of leads, booked jobs and cost per booked job. The client owns all ad accounts and pays Google directly by card. The agency invoices $400/month for LSA-only or $750-900/month for LSA + Search, by card/ACH, billed in advance, with no setup fee or a small optional one, cancellable with 30 days' notice. Sales are by phone and in-person walk-ins to owners, using a free 15-minute 'how you show up on Google' audit. Delivery is by the founder until ~9 clients, then by a salaried account manager per ~20 clients.

## Ideal customer profiles

| name | firmographics | pain | budget_evidence | source_ids |
|---|---|---|---|---|
| ICP1: Owner-operated residential HVAC/plumbing service shop | 3-25 employees, $0.5-5M revenue, 1-3 trucks to 15 trucks, Champaign/McLean/Peoria/Sangamon/Macon/Vermilion counties; NAICS 238220 (CBP 2023: Champaign Co. 53 establishments, 22 with <5 employees). Website built by Thryv/hibu or a local designer, no Google Ads tag visible | Seasonal call volume; owner answers phones and runs jobs; pays a directory/SMB vendor with unclear results; not on LSA or LSA paused/unverified | Already pays SMB vendors (Thryv/hibu references on 14 of 48 sites, F05-S030); LocaliQ's SMB core-platform ARPU is $2,794/month incl. media (F05-S017); search CPL for HVAC ~$128 and plumbing ~$129 (F05-S016) | ["F05-S001", "F05-S016", "F05-S017", "F05-S030"] |
| ICP2: Growth-minded multi-trade firm already buying Google Ads | 15-60 staff, $3-15M revenue, uses ServiceTitan/CallRail/Podium; Google Ads tag on site (e.g. Morse Mechanical, Covenant Plumbing, Freedom Roofing, Rainforcing Roofing) | Paying a local or national agency $1-4k/month with click-based reporting; wants booked-job reporting and lower cost per booked job | Hook Agency clients typically invest $5-8k/month total, Google Ads + LSA from $2,000/month (F05-S012); WebFX $975 or 15% of spend (F05-S013) | ["F05-S012", "F05-S013", "F05-S030"] |
| ICP3: Small roofing/exterior contractor (storm-season) | 2-15 staff, NAICS 238160 (Champaign Co. 13 establishments; Winnebago 43), residential re-roof/repair | Highest search CPL of any home-service trade ($228, F05-S016); lead sellers resell the same lead to several roofers; wants exclusive calls | Roofing jobs are high-ticket; Freedom Roofing and Rainforcing Roofing already run Google Ads tags (F05-S030) | ["F05-S001", "F05-S016", "F05-S030"] |

## Initial offer

'Google Lead Engine' pilot: 60 days at $400/month, client pays Google directly. Covers LSA verification and launch, budget/bid management, GBP clean-up, a review-request routine, call tracking, and a weekly lead log of booked vs unbooked calls. The promise is booked-job reporting, not clicks. After 60 days the client continues at $750/month (LSA + Search) or $400/month (LSA-only), month-to-month with 30 days' notice. The client keeps ownership of all accounts and data.

## Pricing

**Our price:** Pilot $400/mo for 60 days; then LSA-only $400/mo or LSA + Search $750-900/mo; optional $0-250 setup; month-to-month

**Rationale:** Under Hook ($2,000+) and close to the WebFX entry floor ($750) and SearchKings' no-setup, month-to-month model, which signals that low-price, low-commitment offers are already normal. A 19-year-old with no case studies cannot charge Hook prices. Booked-job reporting and in-person service are the differentiators. Fee is flat, not a % of spend, so there is no incentive to raise client spend.

### Competitor prices

| competitor | price | source_id | grade |
|---|---|---|---|
| Hook Agency (Google Ads + LSA) | from $2,000/mo; most clients $5-8k/mo across services | F05-S012 | C |
| WebFX PPC (incl. LSA on upper plans) | $750/mo; $975 or 15% of spend; $4,500 or 12%; first-month fees up to $5,800 | F05-S013 | C |
| SearchKings (LSA + Google Ads) | flat monthly fee (undisclosed), $0 setup, month-to-month, $500 Google credit offer | F05-S014 | C |
| LocaliQ (Gannett/USA TODAY Co.) | core platform ARPU $2,794/mo (includes resold media) | F05-S017 | A |
| Scorpion | not published; reviewer reports no set prices and lock-in contracts | F05-S031 | D |
| RYNO Strategic Solutions / Blue Corona | not published (present on 4 central-IL contractor sites) | F05-S021 | U |
| Google (self-serve LSA) | $0 management; pay per lead; ~10 leads/week recommended budget | F05-S005 | A |


## Market evidence

### Counts

| geo | metric | value | source_id | grade |
|---|---|---|---|---|
| Champaign County, IL | Employer establishments NAICS 238220+238160+238210 (2023) | 97 | F05-S001 | A |
| Champaign County, IL | NAICS 238220 plumbing/HVAC establishments (22 with <5 employees) | 53 | F05-S001 | A |
| McLean County, IL (Bloomington-Normal) | Establishments, 3 NAICS | 85 | F05-S001 | A |
| Peoria + Tazewell Counties, IL | Establishments, 3 NAICS | 182 | F05-S001 | A |
| Sangamon County, IL (Springfield) | Establishments, 3 NAICS | 114 | F05-S001 | A |
| Macon County, IL (Decatur) | Establishments, 3 NAICS | 51 | F05-S001 | A |
| Vermilion County, IL (Danville) | Establishments, 3 NAICS | 25 | F05-S001 | A |
| 7 central-IL counties above | Establishments, 3 NAICS | 554 | F05-S001 | A |
| Winnebago County, IL (Rockford) | Establishments, 3 NAICS | 176 | F05-S001 | A |
| Chicago collar counties (DuPage, Kane, Lake, Will, McHenry) | Establishments, 3 NAICS | 2583 | F05-S001 | A |
| Illinois (sum of counties) | Establishments: 238220 4,042; 238160 983; 238210 2,663 | 7688 | F05-S001 | A |
| Midwest mid-size metro anchor counties: Allen IN 272, Polk IA 318, Dane WI 305, Kent MI 380, Lancaster NE 268, Greene MO 205, Lucas OH 184, Linn IA 141 | Establishments, 3 NAICS | 2,073 (8 counties) | F05-S001 | A |
| United States | Establishments: 238220 110,542; 238160 24,373; 238210 82,499 | 217414 | F05-S001 | A |
| Champaign-Urbana area | Residential-facing firms with live websites identified from YP and verified | 48 | F05-S029 | C |
| Central IL (48 sites) | Sites crediting RYNO/Blue Corona / referencing Thryv / hibu / with Google Ads tag | 4 / 9 / 5 / 4 | F05-S030 | C |

**Notes:** CBP counts are employer establishments only. They include commercial/industrial mechanical and electrical contractors that do not buy consumer search ads, and exclude nonemployer sole proprietors. Assume ~50-65% of employer establishments are residential-facing and plausible buyers (E). That gives roughly 50-60 in Champaign County and ~300-350 across seven central-IL counties. At a 10% eventual share the local ceiling is ~30-35 clients ($25-30k MRR). Beyond that the business must sell remotely to other Midwest metros (the 8 anchor counties listed hold ~2,070 establishments) or to Chicago's collar counties (2,583), which have more agencies. Census API (api.census.gov) required a key, so the official 2023 CBP flat file was used instead.


## Competitors

| name | pricing | positioning | weakness | source_id |
|---|---|---|---|---|
| Hook Agency (Minneapolis) | Google Ads + LSA from $2,000/mo; Local SEO $3,750/mo; Meta from $3,000/mo | Premium home-services specialist; reports booked jobs; content/podcast-led acquisition | Price excludes small shops (most clients spend $5-8k/mo total) | F05-S012 |
| SearchKings | Flat monthly fee (undisclosed), no setup, month-to-month, $500 Google credit | Claims largest LSA account manager worldwide; 5,000+ customers; AI 'Call Intelligence' | Remote, high-volume account management; no local presence; fee opaque | F05-S014 |
| Scorpion | Not published | Large multi-vertical (home services, legal, medical) tech+ads+marketing; claims 20k+ businesses | Trustpilot complaints: lock-in contracts, websites removed after leaving, charges for irrelevant leads (D) | F05-S031 |
| RYNO Strategic Solutions (merged with Blue Corona) | Not published | Home-services agency; Premier Partner; already on Bash, Bratcher, Dogtown, Glesco sites in C-U | Larger-firm focus and long reporting stack; small shops may be below minimums (U) | F05-S021 |
| WebFX | $750/mo; $975 or 15%; $4,500 or 12%; setup up to $5,800 | Large generalist agency with published pricing | Generalist; % of spend pricing grows with spend | F05-S013 |
| LocaliQ (USA TODAY Co.) | ARPU $2,794/mo incl. media | Newspaper-backed SMB digital marketing | Customer count down 7% in 2025 (13.3k vs 14.3k) | F05-S017 |
| Thryv / hibu | Not verified | SMB directory/website/marketing vendors; present on many small central-IL contractor sites | Thryv is exiting Marketing Services by 2028 to focus on SaaS -> its clients may be displaced | F05-S018 |
| Google self-serve + Google reps | $0 management fee | Automatic lead credits, Maximize leads bidding, AI Max for Search | Owners lack time; Google's goal is more spend, not booked jobs | F05-S003 |
| Local designers/agencies (e.g. Sourceline Media, Neon Moth, Surface 51 seen in site footers) | Unknown | Websites + some ads for local firms | Often web-first, not LSA specialists (U) | F05-S030 |

## Customer acquisition

### Channels ranked

| channel | why | cost_per_month | expected_conversion | grade |
|---|---|---|---|---|
| Manual cold calls to business main lines + same-week walk-in with printed audit | Owners decide alone; B2B calls exempt from most TSR rules (16 CFR 310.6(b)(7)); in-person offsets age/credibility | $50-150 (phone, printouts, local mileage) | ~25% reach an owner/decision-maker; ~20% of owner conversations accept a free audit; ~20-25% of audits buy a pilot -> ~1-1.5% of dials (E) | E |
| Referrals from first clients, supply houses and adjacent trades (e.g. plumbing <-> HVAC <-> electrical) | Referrals drive 85% of agency new business (B) | $0-100 | Higher close (30-50%) but low volume until ~10 clients (E) | B/E |
| Low-volume, CAN-SPAM-compliant cold email to info@ addresses with a personalised audit screenshot | Cheap follow-up to calls; no B2B exemption so physical address + opt-out required | $0-30 | 1-3% reply (E) | E |
| Trade association / supply-house counter days, local home shows (summer) | Meet many owners at once | $0-300 when used | U | U |
| Own Google Ads/LSA for the agency | Not recommended at start: agency keywords are expensive and the founder has no proof | n/a | n/a | E |

### Funnel

**Touches per week:** 60 dials + 15 walk-ins in term (~6-7 h)

**Reply or connect rate:** ~25% reach an owner (E)

**Meeting rate:** ~20% of owner conversations -> audit (E)

**Close rate:** ~20-25% of audits -> paid pilot; ~60% of pilots renew at full price (E)

**Cycle days:** 7-21 days to pilot; +60 days to full price

**Grade:** E

**Notes:** No verified close-rate data for a 19-year-old seller. The $1k test exists to measure these rates. Agency surveys show cold outreach often has negative ROI for established agencies, and 33% use outbound at all (F05-S019).



## Regulatory assessment

| requirement | authority_or_statute | founder_can_do_at_19 | cost_usd | source_id |
|---|---|---|---|---|
| No occupational licence for managing advertising | No licensing statute identified (Illinois statutes site ilga.gov returned 503; unverified) | yes | 0 | U |
| Operate as sole proprietor in own name, or register an assumed business name / LLC | Illinois Assumed Business Name Act (805 ILCS 405) / Illinois LLC Act via Secretary of State (fees not verified: ilsos.gov unreachable; commonly cited $150 LLC filing, E) | yes | 150 | U |
| Google Ads Third-party partner policy: transparency on costs and expected results, separate account per advertiser, no false claims, never verify a client account as your own | Google Ads Third-party partner policy | yes | 0 | F05-S025 |
| LSA advertiser screening (client side): business + owner background checks, business registration, general liability insurance, state/local trade licences; electricians get extra background checks | Google LSA screening and verification requirements | needs partner | 0 | F05-S009 |
| Google Partner badge (optional credibility) | Google Partners program: 70% optimization score, $10,000 ad spend per 90 days across managed accounts, 50% of strategists certified | yes | 0 | F05-S010 |
| Cold calling: manual live calls only; no autodialer/prerecorded calls or texts to cell phones without consent | TCPA 47 U.S.C. 227; TSR B2B exemption 16 CFR 310.6(b)(7) (misrepresentation rules still apply) | yes | 0 | F05-S027 |
| Cold email: accurate headers, non-deceptive subject, ad disclosure, physical postal address, opt-out honoured within 10 business days; no B2B exception | CAN-SPAM Act (FTC) | yes | 0 | F05-S028 |
| Do not imply affiliation with Google (e.g. 'calling from Google') or guarantee placements | Google third-party policy; FTC Act s.5 (deception); TSR 310.3(a)(2) | yes | 0 | F05-S025 |
| Professional liability / E&O insurance (advisable, not legally required) | Contractual/commercial practice | yes | 600 | E |
| Written month-to-month services agreement (scope, fee, client owns accounts, no performance guarantee, 30-day cancellation) | Contract law; age of majority 18 so he can contract at 19 (E) | yes | 0 | E |
| Sales tax on advertising-management services | Illinois Dept. of Revenue: services generally not subject to Retailers' Occupation Tax (not verified this session) | yes | 0 | U |
| Income and self-employment tax; issue invoices; keep records | IRS / Illinois Dept. of Revenue | yes | 0 | E |

## Operations and fulfilment

### Steps

| step | who | hours_per_unit | tools |
|---|---|---|---|
| Prospect list + public-search audit (search 'plumber near me' etc. for the client's town; screenshot LSA pack, GBP rating/review count, site speed, ad tag presence) | Founder | 0.5 | Browser, Google Sheets |
| Audit meeting (in person or phone) and pilot agreement | Founder | 1.5 | Printed one-page audit, e-sign agreement |
| Onboarding: client grants access to Google Ads/LSA and GBP as manager; client creates its own billing | Founder + client | 1.5 | Google Ads manager account (MCC) |
| LSA profile and verification: job types, service area, hours, licence/insurance upload, background-check invites; chase documents (Google says ~3-4 weeks) | Founder + client | 4 | LSA dashboard |
| Search campaign for high-value jobs; negative keywords; call/lead conversion tracking | Founder | 4 | Google Ads, call tracking (WhatConverts $40+/mo) |
| GBP clean-up + review-request routine (text/email template the client's office sends) | Founder | 2 | GBP |
| Weekly: review LSA leads, mark booked, give lead feedback (can earn credits), adjust budget/bids, check spam calls | Founder/AM | 0.75 | LSA app, call tracking |
| Monthly: one-page report (leads, booked jobs, cost per booked job, reviews) + 20-min call with owner | Founder/AM | 1.5 | Looker Studio (free) or reporting tool |
| Ongoing total per client after setup | Founder/AM | 5 | per month (E) |

### Tools

| tool | price | purpose |
|---|---|---|
| Google Ads manager account + LSA + Skillshop certifications | $0 | Manage client accounts; certifications for credibility |
| WhatConverts call tracking | $40-100/client/mo or $500/mo unlimited accounts | Track calls/forms to booked jobs |
| Google Workspace + domain | ~$10-20/mo (E, not verified) | Professional email |
| Looker Studio | $0 | Client reports |
| E-sign + invoicing (e.g. Stripe invoicing/ACH) | ~3% card / lower ACH (E) | Billing in advance |


## Unit economics

**Price per unit:** $750/client/month base (pilot $400; LSA-only $400)

**Variable cost per unit:** ~$75/month (call tracking ~$40-60, payment fees ~3%); +$250/month AM cost per client once delivery is staffed (AM $5k/mo loaded / 20 clients)

**Gross margin pct:** ~90% founder-delivered; ~57% with account managers (E)

**Cac:** ~$250 cash + ~10-15 founder hours per closed client (~$500-650 if time is costed at $25/h) (E)

**Ltv:** At 5.5%/month churn (~18-month life): ~$12k contribution founder-delivered, ~$7.6k with AM delivery (E)

**Payback months:** <1 month cash; ~1-2 months including founder time

**Grade:** E

**Notes:** Monthly owner profit targets at $750 ARPU: $5k ~ 8-9 clients founder-delivered; $10k ~ 20 clients with 1 AM; $25k ~ 50-55 clients with 3 AMs + 1 rep; $50k ~ 100+ clients. Churn is the decisive variable: at 8%/month the founder must replace roughly a third of the book every 5 months.


## Decision-critical numbers re-verified

| claim | team_value | verified_value | changed | source_id | grade |
|---|---|---|---|---|---|
| Hook Agency Google Ads + LSA starting price | $2,000/mo; clients spend $5-8k/mo total | $2,000/mo starting, 'scales based on service scope & ad spend'; most clients $5,000-8,000/mo | False | F05-S012 | C |
| WebFX PPC management pricing | $750/mo flat <$5k spend; market 10-20% or $1-3k | $750/mo; $975 or 15%; $4,500 or 12%; LSA included on upper tiers; first-month fees up to $5,800 | False | F05-S013 | C |
| Home-improvement Google search CPL | $90.92 | $90.92 home services avg (2025 data); HVAC $127.74, heating $129.02, plumbing $129.02, electricians $93.69, roofing $228.15. This is search CPL, not LSA; LSA historical avg ~$60 (C) | False | F05-S016 | C |
| LSA lead disputes as a manager's value-add | 'owners lack time to manage LSA disputes' | Manual disputes deprecated July-Aug 2024; Google auto-credits invalid leads (usually within 30 days); no credits for wrong job type or wrong geography | True | F05-S003 | A |
| LSA verification badge | Google Verified badge requires proprietary screening | Single Google Verified badge replaced Guaranteed/Screened/License-verified (Oct 2025 per Hook, C); Google Guarantee reimbursement ended for services booked from Dec 7, 2025 (A) | True | F05-S008 | A |
| Size of local market | not quantified; 'Champaign and downstate IL markets are under-served' | Champaign Co. 97 employer establishments in 238220/238160/238210; 7 central-IL counties 554; incumbents RYNO, Thryv, hibu and local agencies visible on 48 sampled sites | True | F05-S001 | A |
| Agency client churn | Lifetimes: 14% <1 yr, 43% 2-5 yrs; budget cuts 42% top reason | Confirmed (B); plus LocaliQ SMB 'budget retention ~95%' and customer count -7% in 2025 (A), implying ~5%/month SMB attrition | True | F05-S017 | A |
| Exit multiples for small agencies | 2.5-3.5x SDE | <$500k EBITDA: 2.5-4x (usually 2.5-3.5x SDE); SDE 2-4x; buyers need seller financing/earn-out | False | F05-S020 | C |
| Year-3 owner income (base) | $90,000 | ~$40k SDE in base driver model (includes founder's own labour); ~$15k above a $25k part-time-equivalent wage | True | E | E |
| Google Partners requirements | 'Google Ads certifications free' | Partner badge needs $10,000 spend per 90 days across managed accounts, 70% optimization score, 50% strategists certified | True | F05-S010 | A |

## The 28 research questions

**1. What is sold.** Month-to-month management of a contractor's Google lead channels: LSA verification and budget/bid management, a small Search campaign, GBP and review routine, call tracking, and a monthly booked-job report. Ad spend is paid by the client directly to Google.

**2. Who pays.** The contractor owner, usually the owner-operator of a 3-40 person residential service firm, who decides alone.

**3. Why they pay.** Phone calls are revenue. LSA is pay-per-lead at the top of local results. Owners lack time to get verified, tune budgets/job types, answer fast and collect reviews. Many distrust long-contract agencies (Scorpion reviews, D) or pay directory vendors without booked-job proof.

**4. Problem solved.** Turns Google search demand into booked jobs at a known cost per booked job, without the owner learning Google Ads. Fixes unverified or paused LSA profiles, wasted spend on out-of-area or wrong-job leads (these are no longer credited since 2024, F05-S003), and weak review counts.

**5. Purchase frequency.** Monthly recurring retainer; pilot 60 days, then month-to-month.

**6. Competitors.** Hook Agency ($2,000+/mo), SearchKings (flat fee, no setup), Scorpion, RYNO/Blue Corona (already on 4 central-IL sites), WebFX ($750+), LocaliQ, Thryv, hibu, local designers (Sourceline Media, Neon Moth, Surface 51), Google self-serve. Substitutes: Angi/HomeAdvisor, Yelp, Thumbtack, lead sellers.

**7. How successful companies acquire customers.** Referrals and word of mouth (85%/72% of agencies, B). Content, podcasts and trade-show presence for specialists like Hook. Outbound phone and field sales for SMB vendors (LocaliQ, Thryv). Partner channels (SearchKings franchise/partner programmes, Google Premier Partner status).

**8. Actual market prices.** Hook from $2,000/mo; WebFX $750, $975 or 15%, $4,500 or 12%; industry norm 10-20% of spend or $1-3k/mo (F05-S013); LocaliQ ARPU $2,794 incl. media. LSA lead prices are not published. Google says they vary by location, job type, lead type and bid mode. LocaliQ cites a historical LSA average of ~$60/lead versus a 2025 search CPL of $128-129 for HVAC/plumbing and $228 for roofing (C).

**9. Gross and net margins.** Gross margin ~90% founder-delivered, ~55-60% with salaried AMs. Net/SDE margin for small agencies ~13-30% once staffed (Promethean via team, B). Base-model SDE margin ~30% in year 3 (E).

**10. Sales cycle.** 1-3 weeks to a pilot (owner decides alone); plus 3-4 weeks for LSA verification before leads flow.

**11. Licences/insurance.** No licence for the founder. The client needs trade licences, general liability insurance and background checks for LSA. Founder: optional LLC/assumed name, optional E&O insurance (~$400-900/yr, E), and compliance with Google third-party policy, TCPA, TSR and CAN-SPAM.

**12. Difficulty of establishing credibility.** Moderate-to-hard. A 19-year-old with no case studies sells to 40-60-year-old tradesmen who already get agency calls. Mitigants: in-person visits, free audit with screenshots of their actual Google presence, low-risk 60-day pilot, month-to-month, client owns accounts, Google Ads certifications.

**13. Initial capital.** $300-600 cash (domain/email, mileage, printing, first call-tracking seat once a client signs). No ad spend: clients pay Google.

**14. Capital to scale.** ~$50-100k to reach ~50 clients with 2-3 AMs hired slightly ahead of revenue. More only for acquisitions of agency books.

**15. What $1,000 validates.** Whether owners in central Illinois will pay a 19-year-old $400/month for a pilot and $750/month after 60 days, measured as paid invoices, signed agreements and renewals. Also measures close rate per 100 owner conversations, hours per client, and LSA cost per booked job for pilot clients.

**16. What invalidates.** <2 paid pilots after ~150 owner conversations; <50% of pilots renewing at >=$600; pilot clients' cost per booked job no better than their prior channel; delivery >8 h/client/month.

**17. Founder hours.** In term ~15 h/week: ~8-9 h selling, ~5-6 h delivery, ~1 h admin. That supports ~6-9 clients. Summers and breaks 40+ h.

**18. Can employees do it.** Yes. Account management is teachable (Google Skillshop + SOPs). Local outside sales can be hired once a playbook and close rate exist. Founder-led sales is the hardest role to replace (FE International notes founder-run sales depresses valuation).

**19. Recurring?.** Yes, monthly retainer. Real-world SMB churn is ~5%/month (LocaliQ 95% budget retention).

**20. What stops replication.** Little. No licence, IP or switching cost; clients own their accounts (best practice and required for trust). Defensibility comes only from local relationships, reviews/case studies, response speed and booked-job data.

**21. Operational risks.** Google policy or product changes (auto-bidding, auto-credits, AI Mode ads); client answers calls poorly, which kills LSA ranking and results; seasonality (HVAC shoulder months); account suspensions for client verification issues; founder exam weeks.

**22. Likely bottleneck.** Founder selling hours while in premed, then local market size (~300-350 residential-facing employer firms in seven central-IL counties) and churn replacement.

**23. What extra capital unlocks.** AM hires ahead of revenue (frees founder to sell), a commissioned rep in a second metro cluster, and later purchase of small agency client books at 2.5-3.5x SDE. Capital does not create demand by itself. The binding constraint is proven sales capacity.

**24. Recession performance.** Mixed. Emergency HVAC/plumbing/drain demand is resilient, but owners cut marketing first in slowdowns; budget cuts are the #1 agency churn reason (42%, B). Roofing/remodelling budgets cut harder. LSA's pay-per-lead model lets clients scale down rather than cancel, which helps retention.

**25. Failure modes.** Wins pilots on price, then loses them at 3-6 months when lead volume dips. Founder becomes the delivery bottleneck and stops selling. Clients don't answer phones, so results fail. Google automates LSA further and owners self-serve. An incumbent (RYNO, SearchKings) undercuts. Exam schedule breaks weekly cadence.

**26. Exit.** Sale of the client book to a larger home-services agency, local agency or individual buyer at ~2-3.5x SDE (FE International bands, C), usually with an earn-out or seller note. Tiny books (<$100k SDE) often sell at 1-2x or not at all (E).

**27. Skills built even if it fails.** Owner-direct B2B selling and objection handling; Google Ads/LSA operation; call tracking and attribution; hiring/managing account managers; deep knowledge of how trades businesses make money. This is useful for later acquiring a services business.

**28. Can it generate capital for a larger venture.** Yes, modestly. Base ~$20-60k/yr SDE in years 1-5 while a student, and a proof-of-competence story (paid clients, retention, unit economics). It will not by itself fund a large venture. Its best use is as a credibility and cash bridge to Pathway C.

## The $1,000 validation challenge

### Spend items

| item | usd | why |
|---|---|---|
| Domain + Google Workspace email for 3 months | 60 | Professional contact; needed for agreements and Google manager account |
| Mileage/fuel for in-person visits (Champaign-Urbana, then Danville, Bloomington, Decatur) | 250 | In-person audits offset age/credibility gap |
| Printed one-page audit leave-behinds (~150) | 60 | Something concrete to leave with owners |
| Call tracking seats for signed pilot clients only (WhatConverts $40/mo x up to 3 clients x 2 months) | 240 | Booked-job measurement is the product; bought only after a paid signature |
| Simple services agreement template review / e-sign (free tools first) | 0 | Avoid spending until a client signs |
| Reserve (unspent unless needed: assumed-name filing or E&O insurance after 2nd client) | 390 | Do not spend just because budget exists |

### Day1

- Pass Google Ads Search certification on Skillshop (free) and read LSA help pages on bidding, leads, credits and verification
- Load prospects.csv (48 firms) into a sheet; add 100 more from YP/GBP in Champaign, Vermilion, McLean, Macon counties
- For 20 firms, run public searches ('furnace repair Champaign', 'plumber near me Urbana') and record whether each appears in LSA, its rating/review count and whether a Google Ads tag is on its site
- Write the 60-second call script and a one-page audit template; set up a tracker (dials, owner conversations, audits, pilots, $)

### Week1

- 60 manual dials + 15 walk-ins (Tue/Thu afternoons, Fri) to owners only; offer a free 15-minute audit
- Target: 15 owner conversations, 4 audits booked
- Deliver audits within 48 h with screenshots and a written 60-day pilot offer at $400/mo
- Log every objection verbatim

### Month1

- >=200 touches, >=50 owner conversations, >=12 audits
- >=3 signed pilots with the first month paid in advance (card/ACH)
- LSA verification submitted for each pilot; Search campaigns live where already eligible
- Measure hours spent per pilot

### Day90

- >=45 days of live LSA data for each pilot: leads, booked jobs, cost per booked job vs the client's prior channel
- >=2 pilots converted to >=$700/mo month-to-month
- >=1 referral or introduction from a client
- Decide continue/pivot/kill on the numbers below

**Continue if:** >=3 paying clients by day 60 AND >=2 renewing at >=$700/mo by day 90 AND close rate >=15% of audits AND delivery <=6 h/client/month AND >=1 referral

**Pivot if:** >=10 audits but <2 closes at $400, or renewals only at <$500: pivot to one-time LSA setup/verification at $300-500 per firm, or to a different vertical (pest control, cleaning, landscaping), or to a pay-per-booked-job model for owners who refuse retainers

**Kill if:** <2 paid pilots after 150 owner conversations, OR 0 of the pilots renew at >=$600/mo, OR a majority of pilots see cost per booked job worse than their prior channel

**Why this tests real demand:** Every success metric is money from a third party: prepaid pilot invoices, signed month-to-month agreements and renewals at full price. No ad spend is bought by the founder. Site, logo and LLC are deliberately excluded.


## Proving backing-worthiness

**Smallest credible demonstration:** 12 months of books showing >=15 paying clients at >=$700 average, monthly logo churn <=5% over the last 6 months, documented close rate per 100 owner conversations, and one hired part-time AM delivering >=8 clients to SOP without quality loss. That shows capital spent on AMs or reps converts into retained MRR.

**Accelerate vs subsidise:** Capital accelerates only after founder-sold demand and retention are proven. Before that it subsidises an unproven sales process. The first useful dollars ($10-50k) buy delivery capacity so the founder can sell. Acquisition money ($500k+) is useful only once there is an integration playbook. Platform dependence and low defensibility cap how much capital can be deployed productively.


## Recession behaviour

Mixed. Emergency HVAC, plumbing and drain demand persists, but owners cut marketing first (budget cuts are the #1 churn reason at 42%, B). Remodel/roofing is more cyclical. Pay-per-lead lets clients shrink budgets rather than cancel. Expect churn to rise from ~5% to 8%+/month in a downturn (E).

## Failure modes

- Pilots churn at 3-6 months when seasonal lead volume drops (HVAC shoulder seasons)
- Founder becomes delivery bottleneck; selling stops; book shrinks with ~5%/mo churn
- Clients miss calls -> LSA ranking and booked jobs fall -> agency blamed
- Google further automates LSA (auto-credits, Maximize leads, AI Max) so owners self-serve or accept Google rep help
- National specialist (SearchKings, RYNO, Hook) undercuts or out-credentials locally
- Small local market saturates at ~30-35 clients; remote selling to other metros fails without in-person edge
- Premed workload (MCAT, exams) breaks weekly cadence; clients notice
- Policy breach (e.g. misrepresenting Google affiliation, autodialed texts) -> account bans or TCPA exposure

## Exit path

**Path:** Sell client book/agency to a larger home-services agency, a regional agency, or an individual/search-fund buyer, usually with earn-out/seller note; or merge into a local web/marketing firm. Value depends on retainer share, churn and removing the founder from sales.

### Comps

| deal_or_benchmark | multiple | source_id | grade |
|---|---|---|---|
| FE International 2026 bands: <$500k EBITDA | 2.5-4x EBITDA (usually 2.5-3.5x SDE) | F05-S020 | C |
| FE International: agency SDE multiples | 2-4x SDE; 0.4-1.0x trailing net revenue | F05-S020 | C |
| Blue Corona + RYNO merger (home-services agencies) | undisclosed (U) | F05-S004 | U |
| Team-cited BizQuest asking prices for small agencies (not re-verified) | ~3.0-3.5x SDE asking | team T13-S007 | D |


## Realistic ceiling

As an owner-operated agency: ~$150-400k SDE with 80-150 clients across several Midwest metros, a founder full-time, 4-7 AMs and 2-3 reps (E). Above ~$1M EBITDA only via acquisitions of other agency books, with platform risk capping multiples.

## Pathway C (capital engine -> larger enterprise)

Use the agency as (1) a cash and credibility engine and (2) privileged insight into which contractors are well-run and how demand converts. Path: build a 20-40 client book and booked-job data, then acquire or partner in a residential HVAC/plumbing service company (SBA-financed acquisitions of trades firms are a known model; licensed operators/partners are required), where a marketing edge lifts EBITDA and multiples are higher. Alternative: productise booked-job reporting/call scoring into software for contractors. Both are speculative (E).

## What would make this recommendation wrong

- Measured close rates are much higher than estimated (e.g. >40% of audits) because local owners strongly prefer a local, in-person manager over remote agencies
- Churn for booked-job-reported, month-to-month clients is <3%/month (lifetimes >3 years)
- Google re-introduces manual levers or new LSA formats that require expert management and raise willingness to pay
- The founder goes full-time early and can sell remotely across Midwest metros at 3+ clients/month
- Conversely, wrong in the other direction if Google's AI Mode/LSA automation makes third-party LSA management largely redundant within 2-3 years

## Launch kit

**Cold call script:** [Ask for the owner by role, not name: 'Is the owner in today?'] 'Hi, this is [Name]. I run a small Champaign-based service that manages Google Local Services Ads, the "Google Verified" listings at the very top of search, for local HVAC and plumbing companies. I'm not with Google. I searched "furnace repair [town]" this morning, and [Company] [wasn't in the Google Verified box / was #3 with 41 reviews vs 300 for the top shop]. Can I bring you a one-page printout of what I found? It takes 15 minutes, there's no charge, and you keep it either way. Would Tuesday or Thursday afternoon be better?' [If yes, book it. If 'we already have someone': 'Great. Do they report booked jobs and cost per booked job, or calls and clicks? I'll leave the audit anyway so you can compare.']

### Cold emails

- Subject: [Company] on Google for 'furnace repair [town]'

Hi,
I searched 'furnace repair [town]' today. [Company] [does not appear in the Google Verified (Local Services) box / appears 3rd]. The top listing is [Competitor] with [N] reviews. Screenshot attached.

I manage Google Local Services Ads and Google Ads for local trades. Month-to-month, you pay Google directly, and I report booked jobs, not clicks. A 60-day pilot is $400/month.

Worth a 15-minute look at the full audit this week?

[Name], [Business], [physical postal address]
Reply 'no thanks' and I won't email again.
- Subject: Re: [Company] on Google

Quick follow-up. LSA charges per lead, and since 2024 Google no longer lets you dispute wrong-area or wrong-job leads, so your service area and job-type settings matter more than they used to. I can check yours in 15 minutes, free.

[Name], [address]. Reply 'stop' to opt out.
- Subject: closing the loop

I'll stop here. If you'd like the one-page Google audit for [Company] later, just reply 'audit' and I'll drop it off.

[Name], [address]. Reply 'stop' to opt out.

**Linkedin message:** Hi [Name], I help central-Illinois HVAC and plumbing shops run Google Local Services Ads month-to-month, reporting booked jobs rather than clicks. I put together a short Google-visibility snapshot for [Company]. Happy to send it if useful, no pitch attached.

**Voicemail:** Hi, this is [Name], [phone]. I run a small Champaign service that manages Google Local Services Ads for local trades. I'm not Google. I have a free one-page printout showing where [Company] shows up for '[service] [town]'. I'll swing by Thursday afternoon, or call me at [phone]. Thanks.

### Discovery questions

- Where do your best jobs come from today, and roughly what share is Google?
- Are you on Local Services Ads now? Verified? What weekly budget and bid mode?
- Who answers the phone during the day and after hours? What happens to missed calls?
- What does a typical service call, install and replacement job bring in?
- What are you paying any marketing vendor now, on what contract term, and what do they report?
- How many booked jobs a week would make this clearly worth it?
- Busy and slow months? Can you take more work in [month]?
- Do you use ServiceTitan, Housecall Pro, Jobber or another job system we could pull booked jobs from?
- Who else needs to agree before you try something?

### Objections

| objection | response |
|---|---|
| You're a college kid. | Fair. That's why it's month-to-month, you pay Google directly, you own every account, and the first 60 days are $400. If I don't show booked jobs, you cancel and keep everything I set up. |
| I already have an agency. | Keep them if they report booked jobs and cost per booked job. If they report clicks and impressions, compare my one-page audit with their report and decide. |
| Google leads are junk/spam. | Google now auto-credits many invalid leads, but not wrong-area or wrong-job ones, so we tighten service area, job types and hours, rate every lead, and answer fast. That's most of the job. |
| I'm too busy for more work. | Then we run LSA only in slow months or only for higher-margin job types, like replacements, and pause anytime. |
| Too expensive. | One furnace replacement covers years of the fee. If the report doesn't show at least [X] booked jobs a month by day 60, cancel. |
| I tried LSA, it didn't work. | Let's look at why: verification status, reviews, budget, bid mode, call answering. The audit shows which one held it back. |

**Proposal outline:** 1) What we saw: screenshots of their Google presence vs top 3 local competitors. 2) Goal: booked jobs per week and target cost per booked job. 3) Scope: LSA verification/launch, budgets/bids/job types, Search campaign for high-value jobs, GBP and reviews routine, call tracking, weekly lead log, monthly 20-min review. 4) Client responsibilities: answer calls, mark jobs booked, provide licences/insurance docs, pay Google directly. 5) Price: $400/mo pilot for 60 days, then $750/mo or $400 LSA-only, month-to-month, 30 days' notice, no setup. 6) Ownership: client owns all ad accounts and data. 7) No guarantee of results or rankings; no affiliation with Google. 8) Signature and first-month payment.

### Suppliers or partners

| name | role | source_id |
|---|---|---|
| Google Skillshop (Google Ads certifications) | Free credibility/training | F05-S010 |
| WhatConverts | Call tracking | F05-S033 |
| Google Local Services Ads | Ad platform (client-paid) | F05-S002 |
| Local supply houses / trade associations (unverified) | Referral sources | U |

### Software stack

| tool | price | purpose |
|---|---|---|
| Google Ads manager account + LSA | $0 | Client account management |
| WhatConverts | $40/mo per client (single) or $500/mo unlimited | Call/form tracking |
| Looker Studio | $0 | Monthly reports |
| Google Workspace | ~$10-20/mo (E) | Email, docs, calendar |
| Google Sheets CRM | $0 | Pipeline tracking |

**Student weekly schedule:** Tue 2-5pm and Thu 2-5pm: dials + walk-ins in Champaign-Urbana (6 h). Fri 1-3pm: audits/meetings (2 h). Sat 9-12: client delivery (LSA lead review, bids, reports) (3 h). Sun 2-4pm: delivery + weekly client updates (2 h). Weeknight 2x30 min: admin, follow-up emails, tracker (1 h). Exam weeks: delivery only (5 h); breaks/summer: 30-40 h incl. Bloomington/Peoria/Danville trips.

### Weekly metrics

| metric | target |
|---|---|
| Dials + walk-ins | 75 |
| Owner conversations | 15 |
| Audits delivered | 3-4 |
| Paid pilots signed | 0.75 (3/month) |
| Active paying clients | +1 net/month |
| Client booked jobs reported | tracked weekly for 100% of clients |
| Delivery hours per client | <=1.5/week |
| Logo churn | <=5%/month |

### First 10 actions

- Pass Google Ads Search certification (Skillshop, free)
- Read LSA help pages on bidding, leads, credits, verification and the Verified badge; write a 1-page internal SOP
- Build a 150-firm prospect sheet starting from prospects.csv
- Run public-search audits for the first 20 firms (LSA presence, rating, reviews, ad tag)
- Write the call script, the one-page audit template and the month-to-month agreement
- Make 60 dials + 15 walk-ins in week 1; log everything
- Deliver 4 audits with a written $400 pilot offer
- Take payment in advance for each signed pilot; get manager access; client keeps billing
- Submit LSA verification and set up call tracking for each pilot within 72 h
- Set day-90 decision meeting with yourself; compare against continue/pivot/kill numbers

