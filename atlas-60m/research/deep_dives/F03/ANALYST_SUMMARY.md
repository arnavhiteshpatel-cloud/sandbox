# F03 deep-dive analyst summary

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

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
