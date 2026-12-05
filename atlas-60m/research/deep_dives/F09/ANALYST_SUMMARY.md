# F09 deep-dive analyst summary

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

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
