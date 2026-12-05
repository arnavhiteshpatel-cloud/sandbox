# F05 deep-dive analyst summary

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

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
