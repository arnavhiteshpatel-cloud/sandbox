# F02 deep-dive analyst summary

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## F02 deep dive: fire-extinguisher inspection route in Champaign-Urbana

**Verdict: weakened compared with Team T21.** Getting licensed is easier and cheaper than the team said. The business, though, is a small, crowded local market where organic growth mostly pays the founder's own wage. It becomes a real capital engine only by buying retiring owners' routes, which needs operating proof first and then outside money.

All four files are written to `/home/user/sandbox/atlas-60m/research/deep_dives/F02/`:
- `deep_dive.json`: every schema key filled, all 28 answers, the launch kit.
- `model_spec.json`: all required parameters with p/b/o values, the capital ladder and milestone notes. It builds cleanly with `tools/build_model.py`.
- `sources.jsonl`: 42 sources.
- `prospects.csv`: 35 real organisations, each checked against its own website or the state licensee list.

No one was contacted. WebSearch was not used.

### The 5 numbers that matter most
1. **Licensing cost and barrier.**
   - Fees: Class A distributor licence $900 and Class 1 employee licence $300, each for 3 years. Minimum age 18 (A, 41 Ill. Adm. Code 251.230/251.250).
   - The required ICC/NAFED exam is open-book: 100 questions, 2 hours, online proctored, no experience required (B, NAFED).
   - The distributor also needs $1M liability insurance, proof of workers' comp, and a written statement from a federally registered (DOT RIN) hydrostatic-test provider (A).
   - Correction to the brief: the statute is **225 ILCS 217**, not 225 ILCS 218.
2. **Size of the local market.**
   - Champaign County has 4,237 employer establishments, including 439 restaurants and 62 bars (A, Census CBP 2023). A ring of 11 nearby counties has 14,932.
   - My estimate of the whole county's extinguisher and kitchen-system service spend is **$0.5–1.5M a year (E)**. Winning 10–20% of it means only about $50–300k of revenue.
3. **Local competition (A, from the state's own licensee list dated 3 Dec 2026).**
   - Statewide there are 185 active distributor licences and about 850 technician licences.
   - Firms based in Urbana, Champaign and Paxton hold about 13 technician licences. The largest local firm, Illini Fire Equipment, has 7.
   - Also serving the county: D I Fire & Safety (Danville; advertises "no trip charges"; authorised by Ansul, the main kitchen-system maker), Getz (has a Champaign branch), Cintas and Koorsen.
   - Pye-Barker has no central-Illinois branch. Champaign County's own facilities department holds its own licence and does its own servicing.
4. **Price per extinguisher: still unverified (U).**
   - No private Illinois price could be found in any public source.
   - Anchors I did find:
     - Federal contracts imply about $45–112 per unit per year, but that includes monthly checks (A/E).
     - Federal GSA hourly rates for this work run $37.65–88.21 (A).
     - A 5-lb extinguisher retails for $46.99–54.49 and a kitchen (Class K) unit for $209.99–266.49 (C).
   - My working assumption is about $180 per site per year (E).
5. **Year-3 owner earnings (E).**
   - My model gives about $1–2k in the base case, about $12k by year 5 and about $30k by year 10. The base case burns about $29k cumulatively before it funds itself.
   - Optimistic is about $64k in year 3. Pessimistic loses money every year.
   - The team's base was $80k, and the blind estimate was $30–60k.

### What changed from the team's view
**Confirmed:**
- The fees, the age-18 minimum, the $1M insurance and workers' comp rules, and the hydro-test provider requirement.
- Kitchen systems need a separate Class B licence ($1,500) plus a kitchen certification (Class 2K, $300).

**Added:**
- Trainees cannot tag equipment and must work under a licensed technician at a licensed firm. So the founder must pass the exam and license his own firm, or work for an incumbent.
- Hydro-test intervals are 12 years for dry-chemical units but **5 years for CO2, water and kitchen units**.
- The tag colour for each year is set by the state (2026 green, 2027 blue). Anyone can read a competitor's colour and punched month to see when a site is due.
- Fines run up to $100, $500 or $1,000 per violation, and a licence is suspended automatically if insurance lapses.
- Sprinkler inspectors must be **21 or older**, and alarm contractors need prior experience. Sprinkler and alarm work stays with partners for years.

**Changed:**
- Startup cost is $5–9k (team: $6k). Licences are $1,200 (A); the insurance cost is unknown.
- First revenue arrives in about 5 months (team: 4).
- The state does not publish how long it takes to process an application.
- I found no small-route sale multiples. Business-for-sale sites were blocked.

**Big-company benchmarks (A):**
- APi paid $3.1B for Chubb: about 14.6x adjusted EBITDA before synergies, 13.3x including synergies.
- APi bought 14 businesses for $233M in 2025.
- Cintas's segment that is mostly fire protection had $1.25B revenue, 47.6% gross margin and 15.3% operating margin in FY2026.
- Pye-Barker (C) made 22 acquisitions in the first half of 2026 and over 100 in two years, including an extinguisher firm founded in 2016.

### Economics in plain terms
- **Per site, founder doing the work:** about $180 a year in revenue, about 70% contribution, about $9.75 a month after admin costs.
- **Break-even:** about $950 a month of fixed costs (insurance, licences, vehicle, software) needs roughly 100 sites.
- **Founder's capacity:** about 400 sites at around 8 field hours a week during term.
- **With a hired technician:** one technician plus van costs about $6,300 a month for about 1,000 sites, which leaves only about $4.20 a month per site.
- **Hiring a salesperson doesn't pay:** a $4.5k-a-month seller adding about 7 sites a month worth $180 a year each never pays back in the model.
- **Sites needed for monthly owner profit:**

| Owner profit per month | Sites needed | Technicians |
|---|---|---|
| $1k | ~200 | 0 |
| $5k | ~890 | 1 |
| $10k | ~2,100 | 2 |
| $25k | ~5,600 | 6 |
| $50k | 11,000+ | many |

Anything above about $10k a month needs kitchen-system revenue, routes in several counties, or acquisitions.

### Can a student run it?
Yes, at small scale. The schedule is two field afternoons plus Saturday canvassing during term, with surges in summer. The limits are hours in exam weeks, the cost and availability of insurance for a brand-new 19-year-old contractor, and being the only licensed technician.

### $1,000 test
**Spend about $460 and hold $540 back.** Unlicensed servicing, and even advertising as a distributor, is illegal, so the test cannot sell actual service yet.
- **What it buys:**
  - The exam, about $250 (fee estimated).
  - $70 of printing for a one-page site check with a conditional service agreement on the back.
  - $120 of fuel and $20 of supplies.
  - Nothing else until the gate is passed.
- **Week 1:** walk 40–50 doors. Record each site's tag colour, due month, current vendor and number of units. Ask to see last year's invoice. Get 3–5 signed conditional agreements that state a price and only take effect once he is licensed.
- **Month 1:** 150 doors, at least 30 real price points, 20+ signed agreements, pass the exam, get insurance quotes. Ask three licensed firms about the hydro-test provider statement or a commission arrangement. Whether a commissioned sales agent is legal needs confirming with the State Fire Marshal (U).
- **Continue if:** at least 25 signed agreements from 150 doors or fewer, covering 150+ extinguishers at $10 a unit or more (or $120 a site a year or more). Also: the typical current invoice is at least $10 a unit, the exam is passed, insurance comes in at $6k a year or less, and a hydro-test provider will sign. Then, within 90 days of licensing, at least 15 paying sites and $2,500 collected.
- **Pivot if:** 10–24 agreements, or prices of $8–10 a unit, or insurance of $6–8k. The pivot is to property-manager portfolios only, or to working as a licensed technician or agent for an incumbent while gathering acquisition targets.
- **Kill if:** fewer than 10 agreements per 100 doors, or a typical invoice under $8 a unit with no trip charge, or insurance over $8k or unobtainable, or no hydro-test provider, or the exam failed twice.

### What backing would need to see
- **Proof first:** 12 months licensed, at least 250 paying sites, at least 85% renewing at their first anniversary, at least $180 per site per year, at least 60% contribution margin, no more than 1 field hour per site visit. Plus one acquisition target from the state's licensee list, with the seller's financials and a non-binding letter of intent.
- **Pool of targets:** 63 of the 122 Illinois-addressed licensed firms have 2 or fewer licensed technicians, and 43 Illinois-addressed firms are outside the Chicago area (A).
- **What capital does at each level:**
  - **$10k:** speeds up licensing once demand is proven.
  - **$50k:** mostly props the business up, because a van and technician before about 1,000 sites lose money.
  - **$100k–1M:** speeds growth only when it buys an existing route whose licensed technicians stay.
  - **$5M+:** not useful yet.

### Recession, exit, ceiling
- **Recession:** defensive, because inspection is legally required and APi calls it "less cyclical." Expect a 5–15% dip from restaurant closures (E).
- **Exit:** sale to Pye-Barker, APi, Cintas, or a regional firm (Getz, DI Fire, Illini). Micro-route multiple about 2–4x owner earnings (E, unverified).
- **Realistic ceiling:**
  - Run by the founder alone: $30–80k owner earnings by years 4–6.
  - Built by acquisitions across central Illinois: $1–3M revenue and $0.2–0.6M EBITDA.
  - A $3M+ EBITDA regional firm only by buying and combining many firms, competing with private-equity-backed buyers.

**Its value for a larger venture** is mainly a repeatable playbook for buying and integrating small firms in regulated, recurring services, not organic cash.

### Biggest risk
The local market is small and already served. The founder's term-time hours and the extinguisher-only revenue per site, which is unverified and possibly near $150–200 a year, leave organic earnings close to an hourly wage. Insurance cost or availability for a 19-year-old new contractor is the second unknown that could stop it.

### This recommendation is wrong if
- Real invoices turn out to be $20+ a unit plus trip charges.
- Property managers sign portfolio accounts quickly.
- A retiring owner seller-finances a route to him by year 2.
- Kitchen-system manufacturers authorise him easily.
- He goes full-time.
- Insurance costs under $2k a year.

### Gaps (U)
- Illinois private prices.
- ICC exam fee.
- Insurance quotes.
- How a no-employee sole proprietor shows workers' comp compliance.
- Whether kitchen-system makers will authorise a tiny distributor.
- Small-route sale multiples.
- State processing time.
- Whether a commissioned sales agent is legal.
- Competitor reviews (BBB, Yelp and Google blocked).
- The full statute text on ilga.gov timed out.

The licensing rules came via Cornell's legal site and the State Fire Marshal's own forms and pages.
