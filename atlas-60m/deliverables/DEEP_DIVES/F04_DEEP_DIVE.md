# F04: Pay-per-held-meeting B2B appointment setting / outsourced SDR - recommended niche: lab, scientific-instrument and lab-software vendors selling to industrial and biopharma labs

_Compiled by the coordinator from the deep-dive analyst's structured output (deep_dive.json) because analysts could not write prose files in this environment. Grades: A primary, B association/research, C press/company, D forum/listing, E estimate, U unknown. Source ids refer to research/deep_dives/F04/sources.jsonl and deliverable 14._

## Analyst's summary (verbatim hand-back)

## F04 deep dive: pay-per-held-meeting appointment setting / outsourced SDR

**Verdict vs the teams: weakened.** The cheap, fast demand test holds up. The idea that this becomes more than a founder wage does not. The year-3 owner income of about $50k in the blind scorers' estimate is about right.

**Files written** (all in `/home/user/sandbox/atlas-60m/research/deep_dives/F04/`):
- `deep_dive.json`: every schema key filled, plus an extra `niche_decision` block.
- `model_spec.json`: all required parameters. I checked it with `tools/build_model.py`; it builds and nothing is missing.
- `sources.jsonl`: 43 sources (F04-S001 to S043), 15 of them grade A.
- `prospects.csv`: 43 real lab-market vendors with public business information only. I checked each website live; where a city or state isn't on the site it says "not verified".

### 1. Which niche, and why
**Pick lab and scientific-instrument vendors, plus lab-software and lab-service vendors (the T13-004 niche).** Limit it to vendors that sell into industrial QC, testing, biopharma and CRO labs, and avoid those that depend on academic buyers.

Evidence for it:
- **Founder edge.** His chemistry and research-lab background lets him hold a technical first conversation (gas chromatography, thermal analysis, dissolution testing, electrochemistry). The main competitors are generalists: CIENCE, SalesHive, Leadium, Martal and Sopro. CIENCE's Trustpilot score is 1.6/5 on 21 reviews, with complaints about leads "well outside our described ICPs" (D).
- **Value per meeting.** Instrument and LIMS deals plausibly run $5k–250k (E). Sopro's average cost per lead is $391 in manufacturing versus $227 in construction (C).
- **Natural outsourcing buyers.** Small instrument makers and US arms of foreign makers (Linseis Inc, GOW-MAC, SRI, Pine Research, Harrick) look likely to have thin US sales teams. This is an estimate; I did not verify team sizes.
- **Network for later.** It builds contacts in a market next to his science and medical future.

Evidence against it:
- **Academic demand shock (A).** Bruker's FY2025 10-K says 2025 US academic funding cuts "had a material adverse effect", with academic customers "reduced or delayed their purchases".
- **Long sales cycles.** Instrument deals take months, so a 30–90 day pilot can't show closed revenue. That raises churn risk.
- **Small client pool.** There are about 652 US analytical-instrument establishments and 2,392 professional-equipment wholesalers, but only 19 and 102 in Illinois (Census CBP 2023, A). So there is no local, in-person advantage.

**Runner-up: independent commercial P&C insurance agencies (T14-002).**
- The local market is the biggest: 91 agencies in Champaign County (67 with fewer than 5 staff) and 5,679 in Illinois (A).
- But licensing is a grey area. The NAIC model law defines "solicit" as "asking or urging a person to apply for a particular kind of insurance from a particular company" (A), and unlicensed people can't be paid for soliciting. I couldn't read the Illinois statute text (U).
- Agents' willingness to pay per appointment is unknown (U), and he has no edge here.
- Use it only as a pivot, after a licensing review or after he gets an Illinois P&C licence (20 hours of pre-licensing per line plus Pearson VUE exams, A; the age rule is U).

**Rejected: MSP/IT (T14-001).** It has the biggest universe (58,113 US and 2,200 Illinois establishments in NAICS 541512, A) and a high cost per lead ($501, C). But he has no edge, and MSPs sell commodity services to small businesses. My judgement that the space is crowded is an estimate.

### 2. The five numbers that matter most
1. **What the market actually charges** (C). It prices SDR seats, not meetings:
   - CIENCE: $2,000 team + $499 platform + $1,750 (offshore) or $3,500 (US) per SDR. One seat all-in is $4,249 offshore or $5,999 US.
   - SalesRoads: $11,950 per 4 weeks for one dedicated SDR.
   - Leadium: budgets start at $2,500/month. Sopro: from about £3k/month.
   - Per-meeting prices aren't published by any named firm. Two vendor blogs contradict each other ($15–100 vs $50–500, both D). SalesHive explicitly says "No per-meeting pricing" because per-booking pay "runs toward volume over qualification" (C).
2. **Margin when staff deliver: about 24–35% contribution** (E, from grade-A wages).
   - Illinois minimum wage is $15/h, and the Illinois telemarketer median is also $15.00/h.
   - The Champaign-Urbana median for service sales reps is $61,840 (BLS OEWS 2025 via O\*NET, A).
   - At about $2,800 per client per month, with one $4,500 SDR serving 2.5 clients and tools at $300–400 per client, each client contributes roughly $700–950 after management.
   - Founder-delivered, gross margin is 85–88%, but that just means he earns about $85–100 an hour.
3. **Client churn: about 8% a month** (E/C).
   - Contracts across the market are month-to-month (CIENCE, Leadium, SalesRoads); Martal uses 3–4 month pilots.
   - In an agency survey of 494 respondents (B), 14% report client lifetimes under a year. The top churn reasons are budget cuts (42%) and lack of perceived value (32%).
4. **SDR ramp and turnover.** Ramp is 3–6 months (C). Turnover is about 34% a year with 1.8-year tenure, from a 2021 Bridge Group figure quoted second-hand (D). Hiring part-time student SDRs means turnover every semester.
5. **Exit value: usually 2.5–3.5x SDE** for agencies under $500k EBITDA (FE International, 19 Oct 2026, C).
   - Founder-run sales push buyers to price on SDE and use longer earn-outs.
   - Only 21% of potential earn-out dollars actually get paid.

### 3. Numbers I re-checked against the teams' claims
| Claim | Team said | What I found |
|---|---|---|
| CIENCE pricing | $2,000 + $499 + $1,750/$3,500 | Unchanged |
| Sopro cost per lead | $501 IT/MSP, $424 insurance | Unchanged, but "lead" is undefined and there's no life-science line |
| CAN-SPAM penalty | $53,088/email, no B2B exemption | Unchanged |
| Agency exit multiples | 2.5–3.5x SDE | Unchanged |
| Clay entry price | $167/month | **Changed:** entry tiers start at $54–60/month |
| Apollo price | not shown | **New:** $49 Basic / $99 Professional per user |
| Gmail spam limit | under 0.3% | **Changed:** keep below 0.10%; never reach 0.30%; bulk means over 5,000/day to Gmail. Yahoo also requires unsubscribes honoured within 2 days. |
| Founder-run margin | 85–95% | **Changed:** only true if his time is free |
| Price per held meeting | $200–500 (estimate) | **Changed:** no published evidence; treat as unverified |
| Telemarketing Sales Rule | covers B2B misrepresentation | Confirmed: B2B calls are exempt except the false-statement provisions, 16 CFR 310.6(b)(7) as amended in 2024 (A) |
| Year-3 owner income | T14 $90k, T13 $80k | **Lower:** my base model gives about $51k SDE, and only about $20k after charging his selling time at the market wage |

### 4. Model results (`model_spec.json`)
Here a "customer" is one retained vendor client at about $2,800/month. The founder delivers about 2 clients during term; each SDR serves 2.5.

**Base case:**
- SDE (owner earnings before paying himself) by year: $16k, $41k, $51k, $78k.
- From year 5, adding account executives and SDRs grows revenue to about $1.5M but leaves SDE between –$4k and +$92k a year.
- Monthly owner earnings first reach $5k around month 22 and never hold at $10k within 10 years.

**Pessimistic:** stalls at about 2 clients, peaks around $16k a year, then fades.

**Optimistic** (top decile: founder full-time after year 1, closers hired from year 2): about $625k SDE in year 3 and $2.9M in year 10. Its margins are above agency benchmarks (13% average, about 30% for narrowed specialists).

**Main finding:** paying people to sell or deliver at these price points barely adds profit. Scaling only works if prices reach $3,500+/month, churn is 6%/month or lower, or offshore SDRs can hold quality.

### 5. The $1,000 test (plan to spend $571; keep $429)
**Spend:**
- 2 domains: $25
- Google Workspace inboxes: about $100 (Google's price page didn't render, so this is an estimate)
- Instantly for 3 months: $141
- Apollo Basic for 2 months: $98
- Quo phone for 3 months: $57
- Clay for 1 month, only after a pilot is signed: $60
- One Illinois day trip to Moline, Vernon Hills and Lake Bluff, only if phone contacts say yes: $90

**The offer:** a $500 upfront setup fee, refunded if fewer than 3 qualified meetings are held within 30 days. Then $300 per held meeting, capped at 8. After the pilot, $1,500/month plus $250–300 per meeting.

**Schedule:**
- **Day 1:** choose the niche, extend `prospects.csv` to 150 vendors, write the offer and qualification checklist, set up domains with SPF/DKIM/DMARC, start warm-up.
- **Week 1:** 150 dials and 100 personal emails to vendor sales leaders, aiming for 10 conversations and 4 discovery calls. Book 2 free "proof" meetings for one vendor.
- **Month 1:** sign 2 paid pilots, deliver 3+ held meetings each, measure show rate.
- **Day 90:** decide using the thresholds below.

**Continue if, by day 90:** 2 or more clients paying at least $1,500/month, at least $4,000 cash collected, show rate of 75%+, at least 20% of meetings judged opportunities by clients, and Gmail spam rate under 0.1%.

**Pivot if:** at least 8 discovery calls but at most 1 paying client. Switch to lab-software and testing-service vendors, or to local P&C agencies after a licensing review. If fewer than 15% of meetings become opportunities, narrow to industrial and QC labs only.

**Kill if, by day 60:** no paid pilots after at least 600 vendor touches and 15 decision-maker conversations; or fewer than 4 held meetings per pilot after about 1,500 prospect touches; or spam complaints above 0.3%.

### 6. Is it worth backing?
**The smallest credible proof:** six straight months with at least 5 retained clients, $12k+ monthly recurring revenue, churn of 6%/month or lower, and 2 or more part-time SDRs delivering at a 75%+ show rate. The SDR-delivered accounts also need to show at least 25% contribution after wages.

**What money does:**
- $10k–50k speeds things up only when signed demand already exceeds his delivery capacity.
- $100k for a hired account executive mostly subsidises the business in the base case.
- $500k, $1M and $5M+ are "not useful yet". The constraints are demand and churn, not capital.

**Path to something bigger (Pathway C):** the agency maps the lab-equipment market for him. That could lead to acting as a commission rep or distributor for foreign instrument makers entering the US, or later buying a small lab distributor or service company. Neither has been researched, so both are U.

### 7. Biggest risk
The business fails quietly. Meetings get held, but long instrument sales cycles and the academic funding shock mean they don't turn into deals inside a pilot. Clients leave after 2–4 months. Meanwhile the founder is the only one who can deliver quality, while carrying a premed course load.

Next in line: deliverability burn, commoditisation (vendors can run Apollo plus Instantly themselves for about $100–300/month), and SDR turnover.

**Regulatory risk is low** if he dials business lines manually, never texts, follows CAN-SPAM and the Gmail/Yahoo rules, and never misrepresents. The exception is the P&C niche.

### 8. What I couldn't verify
- **Illinois statutes:** ilga.gov returned 503, so I couldn't check the Telephone Solicitations Act, the Automatic Telephone Dialers Act, or the insurance code text (U).
- **Wage data:** BLS blocked direct access, so I used O\*NET's republication of OEWS data.
- **Census:** the API now needs a key, so I used the CBP 2023 flat files.
- **Blocked sites:** Clutch, BizBuySell, BizQuest and Fiverr returned 403, so I have no marketplace listings or closed-deal comps beyond one Flippa asking price (D).
- **Pricing gaps:** I found no per-meeting prices from any named firm, and AI-SDR tool prices (Artisan) didn't render.
- **Benchmarks:** no show-rate benchmark was found, so 75% is an estimate. Bridge Group's 2025 SDR metrics are gated.
- **Illinois fees:** the LLC fee and Google Workspace pricing weren't retrieved.
- I did not contact anyone, sign up for anything, or use the Upwork connector.

## Verdict vs team view

weakened

## Why

Demand-test economics hold up: tools cost $150-400/month, no licence is needed, and first revenue in 1-2 months is plausible. But the scaling thesis is weaker than the teams said. (1) Per-held-meeting prices are not publicly evidenced. No named firm publishes them, the two vendor blogs found contradict each other ($15-100 vs $50-500, grade D), and SalesHive explicitly refuses per-meeting pricing because it drives disputes. The real market prices SDR seats: CIENCE $4,249-5,999/month all-in for one SDR, SalesRoads $11,950 per 4 weeks, Leadium budgets from $2,500/month. (2) When staff deliver instead of the founder, contribution falls to roughly 20-35% (staff wages graded A, the margin itself E). That makes the business a founder wage, not an enterprise: the base case gives about $41-78k a year of owner earnings in years 2-4, and hiring sellers lowers profit. (3) The best niche for this founder is lab and scientific-instrument vendors, chosen for his edge and the high value per meeting. But the largest instrument maker found (Bruker, 10-K) reports a material hit from 2025 US academic funding cuts. So targeting must be limited to vendors selling into industrial, QC and biopharma labs. The year-3 owner income of about $50k in the blind scorers' estimate is confirmed.

## Business model

Sign small and mid-sized vendors (roughly $2-50M revenue) that sell lab instruments, lab software (LIMS) or lab services into industrial QC, testing, biopharma and CRO labs. Offer them a 30-day paid pilot: a $500 setup fee, refundable if fewer than 3 qualified meetings are held, then $300 per qualified held meeting. A qualified meeting has a named buyer-side role agreed in writing: a lab manager, QA/QC head, R&D director or procurement lead at a target-list company, with an active or 12-month project. The prospect must attend for at least 15 minutes. After the pilot, move each client to a hybrid: $1,500/month plus $250-300 per held meeting, month to month with 30 days' notice. Deliver with a client-approved account list (Apollo/Clay), 3-step plain-text email sequences from 2-3 separate authenticated domains (under 30 emails per inbox per day, Gmail spam rate under 0.1%), manual dialing of company main lines and published direct lines, and manual LinkedIn messages. Booked meetings get calendar invites and 24-hour and 1-hour reminders. A held meeting is verified by the client's calendar plus a one-question client form within 48 hours, and invoiced weekly by card. The founder sells and delivers the first 2 clients. Part-time UIUC student SDRs, paid hourly under a written script and QA, deliver the rest. Never quote, advise or misrepresent, and honour every opt-out within 2 days.

## Ideal customer profiles

| name | firmographics | pain | budget_evidence | source_ids |
|---|---|---|---|---|
| ICP-1 (primary): small analytical/benchtop instrument makers and US subsidiaries of foreign instrument makers | NAICS 334516/333/423490; ~10-200 staff; US sales team of 0-5 field reps; product ticket $5k-$250k; buyers in industrial QC, materials, environmental, food and biopharma labs (examples: GOW-MAC, SRI Instruments, Linseis Inc, Rudolph Research Analytical, Pine Research, Harrick Plasma, Brookhaven) | A few field reps cover the whole US and spend their time on demos, not prospecting. Trade shows are expensive and seasonal. Generic SDR shops cannot hold a credible first conversation about GC, thermal analysis or electrochemistry. | Outsourced SDR market prices: CIENCE $4,249-5,999/month per seat (F04-S010); SalesRoads $11,950 per 4 weeks (F04-S013); Sopro from about GBP3k/month (F04-S015). Manufacturing B2B CPL averages $391 (F04-S027). No vendor-specific budget data was found (U). | ["F04-S001", "F04-S010", "F04-S013", "F04-S015", "F04-S027", "F04-S033"] |
| ICP-2: lab-software and lab-service vendors (LIMS, lab automation, calibration and testing services) | SaaS or service firms with $1-30M ARR selling to testing labs (food, cannabis, environmental, clinical) and small biotechs; 30-120 day sales cycles (examples: QBench, CloudLIMS, Opentrons, FORMULATRIX, Scientific Bioprocessing) | They need a high volume of first demos with lab managers, a hard-to-reach persona, and their cycles are short enough to show ROI within a 90-day pilot. | Software B2B CPL averages $595 (team source T14-S032, i.e. Sopro); Leadium budget bands start at $2,500/month (F04-S012). | ["F04-S012", "F04-S027"] |
| ICP-3 (fallback, local): independent commercial P&C agencies in Champaign/central Illinois | NAICS 524210: 91 establishments in Champaign County, 67 of them with fewer than 5 employees; 5,679 in Illinois (F04-S002/S003); commercial lines producers | Producers hate prospecting, and commercial accounts renew annually. | Business insurance B2B CPL $424 (F04-S027). Agency willingness to pay per appointment is U. The licensing boundary on 'solicit' is unclear (F04-S009). Use only after a licensing review. | ["F04-S002", "F04-S003", "F04-S009", "F04-S027", "F04-S035"] |

## Initial offer

'Lab-market pipeline pilot': within 30 days, 3-8 qualified first meetings with lab decision-makers at accounts the client approves, booked by a chemistry-trained setter. $500 setup (refunded if fewer than 3 meetings are held) plus $300 per held qualified meeting, capped at 8. No-shows are free and rebooked. Disputed meetings are decided by the written qualification checklist. After the pilot, $1,500/month plus $275 per held meeting, month to month.

## Pricing

**Our price:** Pilot: $500 setup + $300/held meeting (cap 8). Ongoing: $1,500/month + $250-300/held meeting (~$2,800/month blended at ~5 meetings). Later target $3,500+/month once case studies exist.

**Rationale:** Undercuts US-staffed firms (CIENCE $5,999 for one US SDR seat; SalesRoads $11,950) while charging more than the poorly evidenced generic per-meeting range of $15-500. The hybrid fee funds list-building and deliverability work whether or not meetings happen, which removes the main per-meeting dispute incentive that SalesHive describes.

### Competitor prices

| competitor | price | source_id | grade |
|---|---|---|---|
| CIENCE | $2,000/mo campaign team + $499/mo platform + SDR $1,750/mo offshore or $3,500/mo US; bonus vs held-meeting target | F04-S010 | C |
| SalesRoads | $11,950 per 4 weeks for 1 dedicated SDR; $16,750 for 2; $43,150 for 6 | F04-S013 | C |
| Leadium | Not published; budget bands start at $2,500-3,500/month; month-to-month | F04-S012 | C |
| Sopro | From ~GBP3,000/month; no minimum contract | F04-S015 | C |
| SalesHive | Custom quote; explicitly 'No per-meeting pricing' | F04-S025 | C |
| Belkins | Not published; packages by appointments/year (30+/100+/200+); its blog cites basic retainers ~$2,000/mo and per-appointment $50-500 | F04-S011 | C/D |
| Martal Group | Flat monthly fee (+commission on higher tiers); 3-4 month pilot; no public dollar figure | F04-S014 | C |
| Generic market (vendor blog) | $15-100 per meeting; $25-50/hour | F04-S029 | D |


## Market evidence

### Counts

| geo | metric | value | source_id | grade |
|---|---|---|---|---|
| US | Analytical laboratory instrument manufacturing establishments (NAICS 334516), 2023 | 652 (50,576 employees; 184 with <5 emp, 101 with 20-49) | F04-S001 | A |
| US | Other professional equipment merchant wholesalers (NAICS 423490, includes lab equipment distributors), 2023 | 2,392 | F04-S001 | A |
| US | R&D in biotechnology (541714) / other physical & life sciences R&D (541715) establishments, 2023 (potential buyers and lab-service vendors) | 5,670 / 12,929 | F04-S001 | A |
| Illinois | NAICS 334516 / 423490 establishments | 19 / 102 | F04-S002 | A |
| US | Insurance agencies & brokerages (524210) | 133,728 (96,709 with <5 employees) | F04-S001 | A |
| Illinois | Insurance agencies & brokerages (524210) | 5,679 (4,169 <5 emp; 990 5-9; 299 10-19; 132 20-49) | F04-S002 | A |
| Champaign County, IL | Insurance agencies & brokerages (524210) | 91 (67 <5 emp) | F04-S003 | A |
| US | Computer systems design & related services (5415; MSPs sit mainly in 541512/541513/541519) | 145,813 (541512: 58,113) | F04-S001 | A |
| Illinois | 5415 / 541512 establishments | 6,023 / 2,200 (1,653 of 541512 have <5 emp) | F04-S002 | A |
| Champaign County, IL | 5415 / 541512 establishments | 57 / 15 | F04-S003 | A |
| Champaign-Urbana | UIUC Research Park | 100+ companies present, 350+ startups nurtured, 2,000+ employees | F04-S034 | C |

**Notes:** The reachable client universe for the lab niche is national, not local: about 650 instrument-maker establishments plus about 2,400 professional-equipment wholesalers plus lab-software and lab-service firms. Perhaps 1,000-2,000 are plausible clients after excluding large firms with in-house SDR teams (E). At about 12-month client lives and 2-6 new clients a month, a single-niche firm needs about 25-70 new logos a year, which is 2-5% of that universe a year (E). That is feasible, but the market ceiling binds before 100 clients. The P&C niche has the largest local count (91 in Champaign County), and the MSP universe is the largest nationally. Neither gives this founder a skill edge. Census API calls now require a key, so CBP 2023 flat files were used instead.


## Competitors

| name | pricing | positioning | weakness | source_id |
|---|---|---|---|---|
| CIENCE | $2,000 + $499 + $1,750 (offshore) or $3,500 (US) per SDR per month | Scaled multi-channel SDR-as-a-service with own data platform; month-to-month | Trustpilot 1.6/5 on 21 reviews, 95% 1-star: off-ICP or 'fabricated' leads, no refund after 6 months of zero results (D) | F04-S031 |
| SalesRoads | $11,950 per 4 weeks for one dedicated US SDR | Premium US-based cold-calling SDR teams, cancel anytime | Price; out of reach for $2-20M instrument makers | F04-S013 |
| Belkins | Retainer packages by yearly appointment volume; no public prices | Multi-channel appointment setting; acquires many clients via Clutch (~$140 per lead, 3% lead-to-deal) | No guarantee; at least one review cites useless leads and sign-up pressure (D) | F04-S011 |
| SalesHive | Custom quotes; 12-month or month-to-month; no per-meeting pricing | US SDR teams sold on activity volume (100-500+ touches/day) | Does not guarantee meeting counts | F04-S025 |
| Leadium | Budgets from $2,500/month | Outsourced appointment setting; month-to-month; 7-10 day launch | No outcome guarantees | F04-S012 |
| Martal Group | Flat fee + optional commission; 3-4 month pilot | Tech/B2B outbound with SDR + AE options | Pilot lock-in of 3-4 months; generalist | F04-S014 |
| Sopro | From ~GBP3k/month | UK-based managed prospecting at volume | Generalist; UK-centric | F04-S015 |
| AI-SDR tools and do-it-yourself stacks (Instantly, Smartlead, Apollo, Clay) | $39-$205/month per tool | Vendors can run cold email themselves for a few hundred dollars | Needs someone who knows the buyer and handles calls and replies well, which is the founder's opening | F04-S018 |

## Customer acquisition

### Channels ranked

| channel | why | cost_per_month | expected_conversion | grade |
|---|---|---|---|---|
| Direct cold calls to vendor main lines asking for the sales leader, plus a short personalised email from the founder's own domain | Small instrument makers have few reps and an owner or VP who takes calls. The founder's chemistry fluency shows within 30 seconds. Dogfooding is how incumbents sell too. | $66-115 (Apollo Basic + Quo) | 75-150 dials/week -> 8-15 conversations -> 2-4 discovery calls -> 15-25% close (E) | E |
| LinkedIn manual messages to VP Sales / US country managers of foreign instrument makers | US subsidiaries (e.g., Linseis Inc) have tiny US teams | $0 (free account; no automation tools, U on LinkedIn ToS) | 10-20% acceptance, 2-5% to call (E) | E |
| Proof-first offer: book 2 real meetings for a vendor at no charge, then ask for a paid pilot | Converts scepticism about a 19-year-old into evidence. Use sparingly, as it is not a demand test on its own. | founder time only | 50% to paid pilot if meetings are good (E) | E |
| Trade shows as a visitor (e.g., Pittcon, SLAS), walking exhibitor booths | Hundreds of target vendors in one hall; the founder can attend cheaply | Event fees and travel U (not retrieved) | U | U |
| Clutch/agency directories and SEO | Belkins reports ~$140 per lead and 3% lead-to-deal from Clutch | Bid-based, U | 3% lead-to-deal (Belkins, D) | D |
| Referrals from satisfied clients | 85% of agencies win business by referral and 71% report very high referral ROI | $0 | Only after month 4-6 | B/C |

### Funnel

**Touches per week:** Selling to vendors: ~300 emails + 75-150 dials + 30 LinkedIn messages. Delivering per client: ~250 emails + 60-100 dials.

**Reply or connect rate:** Vendor outreach 2-5% positive reply; phone connects to a decision-maker 8-12% of dials (E)

**Meeting rate:** Delivery: about 5-15 meetings per client per month at Martal-scale volume (Martal reports 5-15 'flipped' leads from 9-12k emails and 250-450 calls, C). A lighter founder-run programme: 3-6 held per month (E).

**Close rate:** 15-25% of vendor discovery calls to a paid pilot; 50-60% of pilots to a retained client (E)

**Cycle days:** 14-30 days to pilot; 30 days of pilot; client decides about day 45-60

**Grade:** E

**Notes:** Agencies report cold outreach as a weak channel: 18% report negative ROI (F04-S041) and outbound produces new business for only 33% of agencies (F04-S040). The founder's own outbound is the only channel that tests the offer quickly.



## Regulatory assessment

| requirement | authority_or_statute | founder_can_do_at_19 | cost_usd | source_id |
|---|---|---|---|---|
| CAN-SPAM: no deceptive headers or subjects, physical postal address, working opt-out honoured within 10 business days; applies to B2B; client and sender both liable | 15 USC 7701 et seq.; FTC compliance guide (penalty up to $53,088 per email) | yes | 0 | F04-S006 |
| Gmail/Yahoo sender rules: SPF/DKIM (bulk: plus DMARC with alignment), one-click unsubscribe for bulk, spam rate <0.10% (never 0.30%), Yahoo unsubscribes within 2 days | Google Workspace Admin Help 81126; Yahoo Sender Hub | yes | 0 | F04-S004 |
| TCPA: no autodialer or prerecorded/artificial voice calls to cell numbers without prior express consent; telephone solicitations to residential subscribers only 8am-9pm and not to DNC-registered numbers. Hence manual dialing of business lines only, no texting prospects, and screen sole-proprietor mobiles. | 47 USC 227; 47 CFR 64.1200(a)(1)(iii), (c), (e) | yes | 0 | F04-S008 |
| Telemarketing Sales Rule: B2B calls exempt except the misrepresentation and false-statement provisions (310.3(a)(2),(4)) and sales of nondurable office/cleaning supplies | 16 CFR 310.6(b)(7) (amended 2024) | yes | 0 | F04-S007 |
| Illinois Telephone Solicitations Act (815 ILCS 413) and Automatic Telephone Dialers Act (815 ILCS 305): disclosure and hours rules | ilga.gov returned HTTP 503 on 2026-12-05, so the text was NOT verified (U). Operate as if 8am-9pm, identify name and company at call start, honour do-not-call requests, use no recorded messages. | yes | 0 | F04-S008 |
| Insurance producer licensing (only for the P&C niche): a person may not 'solicit' (ask or urge someone to apply for a particular kind of insurance from a particular company) without a licence, and unlicensed persons may not be paid for soliciting. Illinois P&C licence: 20 prelicensing hours per line plus Pearson VUE exams. | NAIC Producer Licensing Model Act secs. 2N, 3, 13; Illinois Dept of Insurance; Illinois statute text (215 ILCS 5/500-) U | needs partner |  | F04-S009 |
| Hiring freelance SDRs: a written contract (parties, itemised services, rate, due date) for work of $500 or more in 120 days; pay within 30 days if no due date | Illinois Freelance Worker Protection Act, 820 ILCS 193 (contracts after 2024-07-01) | yes | 0 | F04-S036 |
| Hiring employee SDRs: $15.00/h minimum wage (18+), 1 h paid leave per 40 worked (up to 40 h/yr), payroll registration (IDES/IDOR, U) | Illinois Minimum Wage Law; Paid Leave for All Workers Act | yes |  | F04-S024 |
| Business form: a sole proprietorship is enough to test. An LLC is optional (Illinois filing fee not retrieved, U). An assumed-name filing is needed if trading under a brand (U). General liability or E&O insurance is optional at test stage. | Illinois SOS (site returned 403) | yes |  | F04-S036 |
| Data and platform terms: no scraping or automation on LinkedIn; follow Apollo/Clay terms on data use; avoid EU/UK prospects (GDPR/PECR) and California-specific consumer data issues | Platform ToS (not retrieved, U) | yes | 0 | F04-S017 |

## Operations and fulfilment

### Steps

| step | who | hours_per_unit | tools |
|---|---|---|---|
| Kick-off: client signs a 1-page order form with the written qualification checklist, target account list approval and calendar access | Founder | 3 | Google Docs, Calendly/Google Calendar |
| Build 500-1,000 contacts at approved accounts (lab manager, QA/QC manager, R&D director, procurement) and verify emails | Founder, then SDR | 4 | Apollo Basic, Clay Launch (optional), email verification |
| Write 3-step plain-text sequences in the client's voice with a technical hook (method, compliance, throughput) | Founder | 3 | Google Docs |
| Set up 2-3 secondary domains and 2 inboxes each (SPF/DKIM/DMARC); warm up for 14-21 days | Founder | 2 | Google Workspace, Instantly or Smartlead |
| Send (<=30/inbox/day) and handle replies the same day | SDR | 6 | Instantly/Smartlead |
| Manual calls to published direct and main lines; 60-100 dials/week per client, 9-11am and 3-5pm buyer time | SDR | 10 | Quo |
| Book; send invite plus agenda; reconfirm 24 h and 1 h before; rebook no-shows | SDR | 2 | Calendar, Quo |
| Verify held meeting (client form within 48 h); QA call recordings weekly; invoice weekly | Founder | 2 | Stripe/QuickBooks (pricing U), HubSpot free CRM (U) |

### Tools

| tool | price | purpose |
|---|---|---|
| Apollo.io Basic | $49/user/month (Professional $99) | Contact data and sequencing |
| Instantly Outreach Growth | $47/month ($37.6 annual) | Cold email sending and warm-up |
| Smartlead Base (alternative) | $39/month | Cold email sending |
| Clay Launch | $54-60/month entry tier | Enrichment and personalisation |
| Quo Starter | $15-19/user/month | Business phone, unlimited US calling (fair use) |
| Google Workspace inboxes + domains | Price not rendered on Google's page (U); domains ~$10-15/yr (E) | Sending infrastructure |


## Unit economics

**Price per unit:** ~$2,800/client/month blended ($1,500 + ~5 held meetings x $260); pilot $500 + $300/meeting

**Variable cost per unit:** Tools/data ~$250-400/client/month (C prices) + card fees ~3%. If an SDR delivers it, ~$1,700-1,800/client/month (a part-time student at $17-20/h for ~80 h, or 1 FTE at $4,500 per 2.5 clients)

**Gross margin pct:** Founder-delivered ~85-88% (before his ~25 h/client-month); SDR-delivered ~24-35% before management

**Cac:** Cash ~$300-1,200 per retained client (data, trips, free meetings) plus ~15-25 founder hours

**Ltv:** ~12.5-month life at 8%/month churn: revenue ~$35k; gross profit ~$8-12k SDR-delivered or ~$30k founder-delivered

**Payback months:** <1 month on cash CAC; 2-4 months counting founder selling time at $30/h

**Grade:** E (inputs C/A)

**Notes:** Volumes for monthly owner profit at $2,800/client, SDR-delivered contribution ~$700-950/client after ~10% management. $5k/mo: 2 founder-delivered + ~3-4 SDR-delivered clients. $10k/mo: ~10-12 clients with founder full-time QA. $25k/mo: ~30 clients and ~12 SDRs plus a manager. $50k/mo: ~60 clients. Founder-delivered, the business pays ~$85-100 per founder hour, an excellent student wage but not an enterprise.


## Decision-critical numbers re-verified

| claim | team_value | verified_value | changed | source_id | grade |
|---|---|---|---|---|---|
| CIENCE outsourced SDR price | $2,000/mo team + $499 platform + SDR $1,750 offshore / $3,500 US | Same; month-to-month; bonus starts at 60% of held-meeting target; 1 offshore seat all-in $4,249, 1 US seat $5,999 | False | F04-S010 | C |
| Per-held-meeting market price | $200-500/meeting (E) | No named firm publishes per-meeting prices; vendor blogs conflict ($15-100 SalesRoads; $50-500 Belkins, both D); SalesHive refuses per-meeting pricing. The market prices SDR seats ($2,500-11,950/month) | True | F04-S028 | D |
| Sopro B2B CPL (IT/MSP, business insurance) | $501 / $424 | Same ($501 range $385-617; $424 range $388-460); 'lead' undefined; no life-science line; updated 2025-09-22 | False | F04-S027 | C |
| Clay entry price | Launch from $167/mo; Growth $446/mo | Launch tiers start at $54/mo annual or $60 monthly (headline $167); Growth from $185-205 | True | F04-S020 | C |
| Apollo price | Prices not rendered | Basic $49/user/mo; Professional $99 (schema data) | True | F04-S017 | C |
| Gmail spam-rate rule | <0.3% | Keep below 0.10%; never reach 0.30%; bulk = >5,000/day to Gmail; Yahoo: unsubscribes within 2 days | True | F04-S004 | A |
| CAN-SPAM penalty and B2B coverage | $53,088/email; no B2B exemption | Same (Jan-2024 adjustment shown) | False | F04-S006 | A |
| Founder-run gross margin | 85-95% | True only if founder time is free; SDR-delivered contribution ~24-35% given Illinois $15 minimum wage and $61,840 Champaign sales-rep median | True | F04-S022 | E (wage inputs A) |
| Agency exit multiples | 2.5-3.5x SDE (<$500k EBITDA) | Same (FE International, 2026-10-19); also only 21% of potential earn-out dollars paid; founder-run sales means SDE pricing and longer earn-outs | False | F04-S026 | C |
| Year-3 owner income | T14 base $90k; T13 base $80k; blind scorers ~$50k | Model base: SDE ~$51k in year 3 (~$20k after charging selling time at market wage); $78k in year 4 | True | F04-S022 | E |
| Illinois P&C producer licence | U | 20 prelicensing hours per P&C line (7.5 in classroom), Pearson VUE exams; NAIC model defines 'solicit' broadly; Illinois age rule and statute text U | True | F04-S035 | A |
| SDR ramp and turnover | not given (ramp cost $6-10k E) | Ramp 3-6 months (C); SDR turnover 34%, tenure 1.8 years (Bridge Group 2021 via SalesRoads, D) | True | F04-S030 | D |

## The 28 research questions

**1. What is sold.** First meetings with qualified lab-side buyers for lab instrument, software and service vendors, as a paid pilot and then a hybrid retainer plus per held meeting.

**2. Who pays.** The vendor's owner, VP Sales or US country manager, at firms with roughly 10-200 staff.

**3. Why they pay.** Few reps cover a national territory; one won instrument or LIMS deal is worth $10k-250k; an in-house SDR costs ~$5k+/month loaded and takes 3-6 months to ramp (F04-S016, S022).

**4. Problem solved.** Top-of-funnel pipeline with technically credible first conversations that generic offshore SDRs cannot hold.

**5. Purchase frequency.** Monthly; meetings billed weekly.

**6. Competitors.** CIENCE, SalesRoads, Belkins, SalesHive, Leadium, Martal, Sopro, Callbox, freelancers, and DIY stacks (Apollo/Instantly/Clay) plus AI-SDR tools.

**7. How successful companies acquire customers.** Their own outbound, Clutch (Belkins: ~$140/lead, 3% lead-to-deal), SEO/content and referrals (85% of agencies cite referrals).

**8. Actual market prices.** SDR seats: $4,249-5,999/month (CIENCE single seat), $11,950/4 weeks (SalesRoads), $2,500+/month (Leadium budgets), GBP3k+ (Sopro). Per meeting: only grade-D blog ranges ($15-100; $50-500).

**9. Gross and net margins.** Founder-delivered gross ~85-88% (his time excluded). SDR-delivered contribution ~24-35%; net SDE margin ~10-20% at 10-30 clients (E); agency benchmark average net 13%, ~30% for narrowed specialists (team T13-S001/S018, B).

**10. Sales cycle.** Vendor sale 2-4 weeks to pilot and 30-60 days to retained. Meeting-to-revenue for the client: 1-12 months, which is a churn risk.

**11. Licences/insurance.** No licence for lab or MSP niches. CAN-SPAM, Gmail/Yahoo rules, TCPA (manual dialing only), TSR misrepresentation rules, Illinois telemarketing acts (text U). P&C niche: producer-licensing boundary (needs a partner or licence). Employment law once hiring.

**12. Difficulty of establishing credibility.** Moderate. Age is invisible on the phone, and chemistry fluency plus a performance-priced pilot offsets having no track record. Credibility will be hardest with VP Sales at larger firms.

**13. Initial capital.** ~$300-600 for the first 2-3 months of tools and domains.

**14. Capital to scale.** ~$30-60k to carry 4-8 SDR FTE and receivables ahead of revenue to reach ~20 clients; more capital does not create demand.

**15. What $1,000 validates.** Whether vendors will pay upfront ($500 pilot fees) and convert to a monthly fee, whether he can book held meetings with lab buyers, show rate, and the client-reported opportunity rate.

**16. What invalidates.** No paid pilot after ~600 vendor touches and 15 conversations; or fewer than 4 held meetings per pilot after ~1,500 prospect touches; or clients report <15% of meetings becoming opportunities; or spam complaints over 0.3%.

**17. Founder hours.** 15 h/week in term: ~5 h selling, ~8-10 h delivery for 1-2 clients, 1-2 h admin. Full-time from summer.

**18. Can employees do it.** Yes for delivery (student SDRs with scripts, QA and call recording). Selling to vendors stays founder-led until a closer is affordable.

**19. Recurring?.** Partially: month-to-month retainers, ~8%/month churn assumed (E).

**20. What stops replication.** Little. Niche knowledge, lab-buyer lists, client case studies and the founder's technical credibility are mild advantages; tools are commodities.

**21. Operational risks.** Deliverability collapse (domain burn), SDR turnover (~34%/yr, D), meeting-quality disputes, founder bandwidth in exam periods, client concentration.

**22. Likely bottleneck.** Demand (signing vendors) and then quality control at scale, not capital.

**23. What extra capital unlocks.** SDR capacity ahead of signed demand ($10-50k accelerates only with a waitlist); beyond that it subsidises.

**24. Recession performance.** Pro-cyclical. Budget cuts are the #1 agency churn reason (42%), and Bruker reports US academic buyers delaying purchases after 2025 funding cuts. Some vendors outsource more instead of hiring, which partly offsets this.

**25. Failure modes.** Pilots that book meetings that never convert; disputes and non-payment under per-meeting pricing; founder becoming the only producer; churn faster than replacement; deliverability bans; AI-tool price compression.

**26. Exit.** Sale to a larger outbound agency or a vendor-marketing firm at ~2.5-3.5x SDE if under $500k (FE International); founder-dependent books often fetch less or are unsellable. Earn-outs pay ~21% of potential dollars.

**27. Skills built even if it fails.** Cold calling, copywriting, deliverability, B2B selling and pricing, hiring and QA of reps, and deep knowledge of the lab-equipment market and its buyers. All transferable, including to any life-science venture later.

**28. Can it generate capital for a larger venture.** Modestly. It can fund itself and throw off ~$40-80k/yr during college and build a vendor and buyer network in the lab market. It is a launchpad for a product, distribution or manufacturer's-rep business, not a $60M vehicle on its own.

## The $1,000 validation challenge

### Spend items

| item | usd | why |
|---|---|---|
| 2 secondary .com domains | 25 | Protect the main domain while sending cold email |
| Google Workspace: 4 sending inboxes x 3 months | 100 | Authenticated sending (price page did not render; estimate) |
| Instantly Outreach Growth x 3 months (or Smartlead Base) | 141 | Sequencing, warm-up and reply handling |
| Apollo Basic x 2 months (start on free tier) | 98 | Contact data for vendor targets and pilot lists |
| Quo Starter x 3 months | 57 | Business phone for manual dialing |
| Clay Launch x 1 month, only after a pilot is signed | 60 | Enrichment for the first client list |
| One day trip: Moline (Parr) and Vernon Hills/Lake Bluff (Heathrow, Buehler) in-person visits, only if phone contact gets a yes | 90 | In-person credibility with Illinois vendors |
| Unspent reserve | 429 | Do not spend; keep for a second niche test if the first fails |

### Day1

- Pick ICP-1 and ICP-2; take the 43 organisations in prospects.csv and extend to 150 small vendors
- Write the 1-page offer, qualification checklist and order form
- Buy 2 domains; set up SPF/DKIM/DMARC; start inbox warm-up
- Write the call script; make 25 practice dials to vendor main lines

### Week1

- 150 dials and 100 personal emails from the main domain to vendor sales leaders
- Goal: 10 conversations, 4 discovery calls
- Book 2 'proof' meetings for one vendor at no charge to create a case study
- Track every touch in a CRM sheet

### Month1

- Sign 2 paid pilots ($500 upfront each), or written LOIs stating the price
- Launch pilot campaigns once domains are warm (day 14-21)
- Deliver 3+ held meetings per pilot; measure show rate and get client feedback within 48 h
- Keep vendor-side outreach at ~300 touches/week

### Day90

- 2+ retained clients paying >=$1,500/month
- Cumulative cash collected >=$4,000
- Show rate >=75%; client-reported meeting-to-opportunity >=20%
- Spam complaints <0.1%; zero CAN-SPAM/TCPA issues
- Decide on the first part-time SDR hire

**Continue if:** By day 90: >=2 clients retained at >=$1,500/month, >=$4,000 cash collected, show rate >=75%, >=20% of held meetings judged opportunities by clients, Gmail spam rate <0.1%

**Pivot if:** Vendors take calls (>=8 discovery calls) but <=1 pays: switch the ICP to lab-software/testing-services vendors (ICP-2), or after a licensing review to local P&C agencies with a flat, non-contingent fee. If meetings book but <15% become opportunities: narrow to industrial/QC buyers only

**Kill if:** By day 60: 0 paid pilots after >=600 vendor touches and >=15 decision-maker conversations; or <4 held meetings for a pilot after ~1,500 prospect touches; or spam complaints >0.3%; or both pilot clients decline to continue at any price

**Why this tests real demand:** Success requires vendors to pay cash upfront and then renew monthly at a stated price, with held meetings verified by the client. A website, logo or LLC counts for nothing here.


## Proving backing-worthiness

**Smallest credible demonstration:** Six consecutive months with >=5 retained clients, >=$12k MRR, churn <=6%/month, >=2 part-time SDRs delivering clients at >=75% show rate under founder QA, SDR-delivered accounts showing >=25% contribution after wages, and at least one client renewal at a higher price.

**Accelerate vs subsidise:** $10-50k accelerates only when signed demand exceeds delivery capacity (a waitlist). Money for closers, an SDR floor or a $500k+ agency acquisition subsidises in the base case, because demand and churn, not capital, are the constraints. This is not a capital-absorbing business.


## Recession behaviour

Pro-cyclical and fragile. Budget cuts are the top reason agencies lose clients (42%). Lab vendors exposed to academic buyers are already facing a demand shock: Bruker reports that 2025 US funding cuts had a material adverse effect. Some vendors may outsource instead of hiring SDRs, which only partly offsets this. Expect monthly churn to rise from ~8% toward 12%+ in a downturn (E).

## Failure modes

- Meetings held but never converted, so clients churn after the pilot (long instrument cycles hide ROI)
- Qualification disputes and non-payment under per-meeting pricing (SalesHive: per-booking pay drives volume over quality)
- Domain or inbox burn from over-sending; Gmail rejects above a 0.3% spam rate
- Founder is the only producer; exams or organic chemistry squeeze delivery, and the client churns
- Student SDR turnover each semester; quality drops (~34% annual SDR turnover even in industry, D)
- Commoditisation: vendors run Instantly/Apollo/AI-SDR stacks themselves for $100-300/month
- Client concentration: one client at >25% of revenue
- Academic-funding shock spreading to industrial lab capex

## Exit path

**Path:** Sell to a larger outbound or life-science marketing agency, or merge into a client. Realistically the value is the cash and skills it generates. Under $250k SDE with founder-run sales it may be unsellable apart from the client contracts.

### Comps

| deal_or_benchmark | multiple | source_id | grade |
|---|---|---|---|
| FE International agency benchmark: <$500k EBITDA | 2.5-4x EBITDA (usually 2.5-3.5x SDE); revenue 0.4-1.0x | F04-S026 | C |
| FE International: $1-2.5M EBITDA agencies | 4-6.5x EBITDA | F04-S026 | C |
| Flippa listing: agency with 'lead generation systems', asking price | 2.7x annual profit (asking, LOI received) | F04-S039 | D |


## Realistic ceiling

Owner-operated: ~$60-120k/yr SDE (base). A disciplined specialist with 30-60 clients: ~$300-700k EBITDA (optimistic tail, ~top decile). Above ~$1M EBITDA needs a multi-vertical national agency, which this niche choice works against.

## Pathway C (capital engine -> larger enterprise)

The agency is a paid way to map the lab-equipment market. Within 2-3 years the founder would know which vendors grow, which buyers purchase, and where US distribution is thin. Three larger plays follow: (1) a commission-based manufacturer's representative or distributor for foreign instrument makers entering the US (commission economics U, not researched); (2) acquiring a small lab-equipment distributor or service company with uncle-backed capital once competence is shown (multiples not researched here, U); (3) a vertical data or intent product for lab vendors. None is proven by this research. The agency's honest role is cash, skills and network.

## What would make this recommendation wrong

- Lab vendors routinely pay $500+/held meeting or $4k+/month for specialist setters (would raise margins enough to scale)
- SDR-delivered clients retain for more than 18 months (churn <=5%/month)
- Part-time student SDRs reach founder-level meeting quality within 4 weeks
- Industrial/biopharma lab capex holds up while academic demand recovers (would widen the client universe)
- AI-SDR tools make one SDR serve 5+ clients at the same quality (margin up), or make vendors stop outsourcing (demand down)
- Illinois law treats non-contingent P&C appointment fees as clearly lawful, making the local P&C niche cheaper to sell in person
- The founder leaves the premed track early and sells full-time (optimistic case)

## Launch kit

**Cold call script:** Hi [Name], this is [Founder] in Champaign, Illinois. I'll be quick. I set up first meetings between instrument companies and lab managers and QA/QC leads. I have a chemistry research background, so the conversations are technical, not scripted. Most small instrument makers I talk to have a handful of reps covering the whole US. Is prospecting something your reps do themselves today? [Listen] What does a good first meeting look like for you: which labs, which roles? [If fit] I run a 30-day pilot: $500 setup, refunded if I don't get you 3 qualified meetings that are actually held, then $300 per held meeting, capped at 8. Could we take 15 minutes this week to agree the target list and what counts as qualified?

### Cold emails

- Subject: first meetings with [industry] QC labs

Hi [Name], [Company] sells [product] into [QC/biopharma/testing] labs with what looks like a small US team. I book first meetings between instrument vendors and lab managers, QA/QC leads and R&D directors. I have a chemistry research background, so I can talk method and throughput, not just 'do you have 15 minutes'. Pilot: $500 setup, refunded if fewer than 3 qualified meetings are held in 30 days, then $300 per held meeting. Worth a 15-minute call?

[Founder], [Business name], [postal address]. Reply 'no' and I won't email again.
- Subject: re: first meetings with [industry] QC labs

[Name], one specific idea: labs running [method/regulation, e.g. USP <711> dissolution] are often re-evaluating [category] in Q1 budgets. I'd target [3 named account types] and only count a meeting if your rep says it was the right person. Open to a quick look at a draft target list?

[signature, address, opt-out line]
- Subject: close the loop?

[Name], I'll assume prospecting is covered. If that changes, the pilot terms stand: 3 held meetings or your setup fee back. Thanks either way.

[signature, address, opt-out line]

**Linkedin message:** Hi [Name], I book first meetings between lab-instrument vendors and lab managers and QA/QC leads (chemistry background, based at UIUC). I noticed [Company] covers the US with a small team. Would a pilot where you pay only for held, qualified meetings be useful? Happy to share a draft target list.

**Voicemail:** Hi [Name], [Founder] calling from Champaign, Illinois. I set up first meetings between instrument vendors and QA/QC and R&D lab leaders, with a pilot where you only pay for meetings that are held. I'll send a short email. Again, [Founder], [number].

### Discovery questions

- Who are your best customers by lab type and role, and why did they buy?
- How many US reps do you have, and how many first meetings does each need a month?
- What is your average deal size and time from first meeting to PO?
- What counts as a qualified first meeting, and who on your side takes it?
- What have you tried for outbound before (agency, SDR, trade shows), and why did it stop?
- Which accounts or competitors' customers should we exclude?
- What would make this pilot an obvious yes to continue at day 30?

### Objections

| objection | response |
|---|---|
| We tried an appointment-setting agency and the meetings were junk. | That's common: per-booking pay rewards volume. That's why the checklist is written before we start, you confirm each meeting within 48 hours, and no-shows or off-profile meetings are free. |
| You're a student; our buyers are PhDs. | That's why I'm a fit. I've worked in research labs and can talk method and instrumentation. The pilot is priced so you only pay if your reps say the meeting was real. |
| Our sales cycle is 9 months; 30 days proves nothing. | Agreed, so we judge the pilot on meeting quality and opportunity creation, not closed deals, and target QC and testing labs where cycles are shorter. |
| We can just buy Apollo and Instantly ourselves. | You can, for about $100 a month. The cost is rep time and deliverability. I handle lists, domains, calls and replies, and you only pay per held meeting. |
| Send me something. | Happy to. If I send a 20-account draft target list for your territory, would you look at it for 10 minutes on Thursday? |

**Proposal outline:** 1) Objective and ICP (lab types, roles, accounts, exclusions) 2) Qualification checklist and held-meeting definition 3) Channels and volumes (emails/week, dials/week) with compliance commitments (CAN-SPAM, opt-outs, manual dialing) 4) Pilot terms: $500 setup refundable below 3 held meetings, $300/held meeting, cap 8, 30 days 5) Reporting (weekly sheet, call recordings on request) 6) Post-pilot hybrid pricing and 30-day notice 7) Dispute rule: client confirms within 48 h or the meeting counts 8) Signatures.

### Suppliers or partners

| name | role | source_id |
|---|---|---|
| Apollo.io | Contact data | F04-S017 |
| Instantly.ai / Smartlead.ai | Email sending and warm-up | F04-S018 |
| Clay | Enrichment | F04-S020 |
| Quo | Business phone | F04-S021 |
| UIUC students (chemistry, biology, engineering) as part-time SDRs under Illinois wage rules | Delivery capacity | F04-S024 |

### Software stack

| tool | price | purpose |
|---|---|---|
| Apollo Basic | $49/user/mo | Data + sequencing |
| Instantly Growth | $47/mo | Cold email |
| Quo Starter | $19/mo | Calling |
| Clay Launch (later) | $54-60/mo | Enrichment |
| Google Workspace inboxes | U (page did not render) | Sending |
| Free CRM / Google Sheets | $0 (U for HubSpot free terms) | Pipeline tracking |

**Student weekly schedule:** Tue/Thu 8:30-10:30am CT: 75-100 vendor dials (East Coast 9:30-11:30). Mon/Wed/Fri 30 min: reply handling and booking. Sunday 2 h: list building and next week's sequences. Wednesday 1 h: client reporting, QA and invoicing. Friday 1.5 h: discovery and pilot calls. ~15 h total; double the dials in breaks and summer.

### Weekly metrics

| metric | target |
|---|---|
| Vendor dials / conversations / discovery calls | 100 / 10 / 3 |
| Vendor emails sent / positive replies | 200 / 4 |
| Paid pilots signed (cumulative) | 2 by day 45 |
| Held meetings per active client per week | >=1 |
| Show rate | >=75% |
| Client-confirmed qualified share | >=80% |
| Gmail spam rate (Postmaster) | <0.1% |
| Cash collected | >=$4,000 by day 90 |

### First 10 actions

- Read FTC CAN-SPAM guide and Google sender guidelines; write a 1-page compliance checklist
- Pick ICP-1/ICP-2 and extend prospects.csv to 150 small vendors with public main lines
- Write the offer, qualification checklist and order form
- Register 2 sending domains and set up SPF/DKIM/DMARC; start warm-up
- Draft the call script and practise on 25 dials
- Call 150 vendor main lines in week 1; log every outcome
- Book 2 proof meetings for one willing vendor
- Ask for 2 paid pilots ($500 upfront) or signed LOIs with price
- Launch pilot sequences after warm-up; reconfirm every meeting
- Day-30 review with each pilot client, using the continue/pivot/kill numbers


## niche_decision

**Chosen:** Lab / scientific-instrument, lab-software and lab-service vendors (T13-004 niche), restricted to vendors selling into industrial QC, testing, biopharma and CRO labs

### Why

- Founder edge: chemistry and research-lab experience lets him hold a technical first conversation. Generic SDR shops are generalists (CIENCE, SalesHive, Leadium, Martal), and CIENCE's reviews complain of off-ICP leads.
- Value per meeting: instrument and LIMS deals run $5k-250k+ (E), and manufacturing CPL is $391 vs construction $227 (Sopro, C). That supports $300/meeting or a $1.5k+ retainer.
- Client buyers have small US teams: US subsidiaries of foreign makers and small makers (e.g., Linseis Inc, GOW-MAC, SRI) are natural outsourcing buyers (E, team sizes not verified).
- Pathway C: builds a network in a market adjacent to his science/medical future; the P&C and MSP niches do not.

### Against it

- Bruker 10-K (A): 2025 US academic funding cuts had a material adverse effect. Avoid academic-dependent vendors.
- Long instrument sales cycles hide ROI within a 30-90 day pilot, which raises churn risk.
- Small universe: ~650 US instrument establishments (A), only 19 in Illinois, so no local in-person advantage.

**Runner up:** Independent commercial P&C agencies (T14-002): 91 agencies in Champaign County and 5,679 in Illinois (A), so it can be sold door to door. But the NAIC 'solicit' definition (A) makes unlicensed booking of coverage reviews a grey area (Illinois text U); agents' per-appointment willingness to pay is U; and the founder has no edge. Use it only as a pivot after a licensing review, or with the founder getting an Illinois P&C licence (20 h per line plus exam; age rule U).

**Rejected:** MSP/IT (T14-001 default): the largest universe (58,113 US / 2,200 IL establishments in 541512) and a high CPL ($501), but no founder edge, and MSPs sell commodity IT to SMBs, so meetings are easy to book and hard to convert. No evidence was found that it is a better market (competitive density E).

