# F04 deep-dive analyst summary

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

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
