# PROJECT ATLAS-60M — SHARED RESEARCH BRIEF (read fully before researching)

Date context: today is 2026-12-05. Record the publication/observation date of every source.

## The founder
- 19 years old, undergraduate at the University of Illinois Urbana-Champaign (Champaign, IL; Chicago is ~2.5 h away).
- Background: chemistry and economics, advanced mathematics, medical and scientific research experience at major
  academic/medical institutions, technology and AI familiarity, currently premed.
- Willing to: work extremely hard, cold call, do heavy outreach, sell directly, learn unglamorous industries, attend
  conferences, visit businesses in person, manage employees, negotiate, reinvest, eventually go full-time.
- Does NOT require passive income or automation.
- Validation capital: ~$1,000 now (a validation budget, not a lifetime cap). Profits get reinvested.
- Conditional backing: an uncle (plastic surgeon, reportedly >$100M net worth; invests in public equities, private
  businesses, real estate, PE, lending). He will NOT hand over millions; backing is conditional on independently
  demonstrated competence, genuine commercial success, and proof an opportunity scales. Do not assume access to his
  employees, customers, reputation or businesses. Backing must never be what makes an unprofitable business viable.
- Goal: personal net worth >= $60M by age 50 (31 years from now), no upper limit.
- Constraints of being 19: limited credit history, no professional licences yet, no industry network, no track record,
  student schedule (but willing to go full-time later). Some licences have age/experience requirements — check them.

## Rules for every team
1. Do real research: web search and read actual pages. Find actual companies, customers, prices, industry economics,
   case studies, failures. Prefer: government statistics, regulators/statutes, industry associations, public company
   filings (10-K etc.), transaction/valuation reports, actual business-for-sale listings, supplier price lists, actual
   customer pricing pages, credible founder interviews with numbers, documented failures. Reddit/forums/YouTube are for
   discovery only; label them grade D and corroborate when important.
2. Never fabricate a source, number, company, quote or URL. If you could not verify something, say so. Label every
   important claim with an evidence grade:
   - A = primary/authoritative (statute, regulator, government statistics, audited filing)
   - B = industry association, reputable research firm, major publication with stated methodology
   - C = credible press, founder interview, company's own published pricing/claims
   - D = forum/social/anecdote/marketing claim/listing claim
   - E = your own estimate or assumption (state the logic)
   - U = unknown
3. Do NOT contact anyone, submit any form, create accounts, sign up for trials, buy anything, or post anything. Read only.
4. Do not read any other team's folder, and do not read prior research in git branches (except Team 2, which is
   explicitly instructed to). Stay independent. Do not anchor on equipment financing or any sector.
5. Be skeptical of income screenshots, course sellers, "gurus", and survivorship bias. Look for failure evidence.
6. Distinguish revenue, gross profit, contribution margin, EBITDA, and owner cash flow. Owner earnings must charge the
   founder's own labour honestly (note when "profit" is just a wage).
7. Legal and ethical only. Flag regulatory risks (licensing, TCPA/CAN-SPAM, HIPAA, Stark/AKS, corporate practice of
   medicine, securities law, consumer finance law, FTC endorsement/disclosure rules, platform ToS, IP). Opportunities
   with unacceptable risk get flagged "DISQUALIFY" with the reason, regardless of financial appeal.

## Required outputs (write into your team folder: /home/user/sandbox/atlas-60m/research/teams/<TEAM_FOLDER>/)

### A. `opportunities.jsonl` — one JSON object per line, 12–20 DISTINCT opportunities (not trivial variants).
Keys (all required; use null or "unknown" if needed):
```
id                      e.g. "T09-003"  (team number + sequence)
team                    e.g. "T09 UGC & creator"
name                    short, specific (e.g. "Pay-per-video UGC for Shopify skincare brands, creator network")
description             2–4 sentences: exactly what is sold, to whom, how delivered
who_pays / why_they_pay
purchase_frequency      one-off / monthly / per transaction / annual renewal ...
competitors             named real competitors (comma-separated)
how_incumbents_acquire  customer acquisition channel(s) incumbents actually use
price_evidence          actual market prices with grade, e.g. "$150–$300/video (C: Billo, Insense pricing pages 2026-12)"
gross_margin            realistic range + grade
sales_cycle             e.g. "1–3 weeks"
licences_insurance      what is required, and whether a 19-year-old can obtain it
startup_capital_usd     number (realistic minimum to operate)
capital_to_scale_usd    number (to reach the stated ceiling)
validation_with_1000    what can actually be tested with <= $1,000 (must test real demand: paid customers, signed LOIs, etc.)
kill_criteria           what result would invalidate the hypothesis
time_to_first_revenue_months  number
recurring               "yes" / "partial" / "no"
owner_income_y3_usd     {"low":..,"base":..,"high":..}  honest annual owner earnings in year 3 (after paying staff; note if mostly own wage)
realistic_ceiling       e.g. "$300–800k EBITDA as owner-operated firm; $5M+ only via acquisitions"
capital_unlocks         what outside capital specifically buys and whether it predictably generates returns
recession_behaviour
exit_path               how it could be sold, typical multiple with grade
skills_built            commercially valuable skills even if it fails
key_risks               top 3 risks
failure_modes
risk_flags              {"regulatory":"L/M/H/DISQUALIFY","ethical":"..","financial":"..","operational":"..","notes":".."}
cap_scores              {"owner_income":1-10,"acquire_customers":1-10,"unit_economics":1-10,"time_to_revenue":1-10,"capital_efficiency":1-10,"skills_network":1-10}
ent_scores              {"wealth_potential":1-10,"prove_demand_cheaply":1-10,"benefit_from_capital":1-10,"sustainable_profit":1-10,"defensibility":1-10,"execution_feasibility":1-10}
founder_fit_notes       any advantage/disadvantage specific to this founder (age, premed/science background, location)
evidence_grade_overall  A–E
source_ids              list of source ids from sources.jsonl
team_verdict            "ADVANCE" (worth detailed commercial investigation) / "PARK" / "REJECT"
verdict_reason          1–3 sentences
```

Score anchors (be calibrated and harsh; a 19-year-old with no network and $1,000 is the subject):
- owner_income (year-3 base owner earnings): 1 <$10k, 3 ≈$30k, 5 ≈$75k, 7 ≈$150k, 9 ≈$300k, 10 ≥$500k
- acquire_customers: 10 = a 19-year-old with no network can win paying customers through a clear direct channel within
  weeks; 5 = possible but slow / needs credibility; 1 = requires licence, track record or relationships he cannot get
- unit_economics: 10 = high contribution margin, fast payback, low working capital; 1 = thin/negative margins
- time_to_revenue: 10 = first paid revenue in <1 month; 7 ≈ 3 months; 5 ≈ 6 months; 3 ≈ 12 months; 1 >24 months
- capital_efficiency: 10 = validates under $1k and self-funds growth; 5 ≈ needs $25k before cash-positive; 1 >$250k
- skills_network: 10 = builds highly transferable, scarce skills/relationships; 1 = nothing transferable
- wealth_potential: 10 = credible path to $10M+ EBITDA / $100M+ enterprise value; 7 ≈ $3M EBITDA; 5 ≈ $1M EBITDA;
  3 ≈ $300k; 1 < $100k ceiling
- prove_demand_cheaply: 10 = paid demand + repeatable acquisition provable with ~$1k; 1 = needs large capital to learn anything
- benefit_from_capital: 10 = capital converts predictably into returns (inventory with proven turns, loan book, acquisitions
  with proven playbook, more reps with proven quota); 1 = capital does not help or merely subsidises losses
- sustainable_profit: 10 = durable margins through cycles; 1 = arbitrage likely to vanish
- defensibility: 10 = licences, contracts, switching costs, scale/network effects, proprietary assets; 1 = trivially copied
- execution_feasibility: 10 = a capable 19-year-old can realistically execute and manage it; 1 = unrealistic for him

### B. `sources.jsonl` — one per line:
`{"id":"T09-S001","title":"..","publisher":"..","url":"..","published_or_observed":"2026-11 / observed 2026-12-05","grade":"A–D","finding":"the specific fact used (short quote or number)","limitations":".."}`
Aim for 25–60 real sources. Every number in REPORT.md should trace to a source id or be labelled E.

### C. `REPORT.md` — the team's narrative report (target 3,000–6,000 words). Structure:
1. Scope and method (what you searched, what you could not access).
2. Landscape: how money is actually made in this space; real economics with citations.
3. Opportunity table (all records: id, name, verdict, one-line reason).
4. Detailed commercial investigation of your TOP 2–4 candidates. For each, answer all 28 questions:
   (1) what is sold (2) who pays (3) why (4) problem solved (5) purchase frequency (6) competitors (7) how successful
   companies acquire customers (8) actual market prices (9) gross and net margins (10) sales cycle (11) licences/insurance
   (12) difficulty of credibility (13) initial capital (14) capital to scale (15) what $1,000 validates (16) what
   invalidates (17) founder hours (18) can employees do it (19) recurring? (20) what stops replication (21) operational
   risks (22) likely bottleneck (23) what extra capital unlocks (24) recession performance (25) failure modes (26) exit
   (27) skills built even if it fails (28) can it generate capital for a larger venture.
   Plus: a rough unit-economics table (price, COGS/fulfilment, CAC, contribution margin, monthly volume needed for
   $5k / $10k / $25k / $50k per month owner profit) and a concrete $1,000 validation experiment with day-1, week-1,
   month-1, 90-day steps and continue/pivot/kill numbers.
5. Evidence of failure and survivorship-bias check for this space.
6. Founder-specific advantages and disadvantages.
7. Rejected ideas and why.
8. Open questions / what you could not verify.

Write files incrementally (save partial work early) so nothing is lost if you are interrupted.
Final message back to the coordinator: <= 250 words: number of records, top 3 candidates with one-line economics,
biggest surprise, biggest uncertainty. Do not paste the report.
