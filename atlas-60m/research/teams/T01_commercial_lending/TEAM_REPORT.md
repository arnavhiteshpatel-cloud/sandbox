# T01_commercial_lending: team report

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## T01 Commercial lending and loan brokerage: condensed report

REPORT.md was not written (writing report files was blocked), so this reply stands in for it. Two files are done in /home/user/sandbox/atlas-60m/research/teams/T01_commercial_lending/:
- `opportunities.jsonl`: 16 records (3 ADVANCE, 8 PARK, 5 REJECT).
- `sources.jsonl`: 43 sources.

**Research limits.** The shared web-search budget ran out after 6 searches, so I worked from WebFetch and curl on primary pages: SBA's procedures manual SOP 50 10 8.1 (effective 2026-10-01), SEC filings (OnDeck S-1 and 2019 10-K, Enova and NewtekOne 2025 10-Ks), statutes and the Fed's 2025 small-business credit survey.

### How the money works
- **Funders pay brokers.**
  - OnDeck paid brokers an average 7.5% of principal in 2013 and referral partners 2.1–2.5% (S026, A).
  - Enova still gets a significant share of small-business customers through brokers (ISOs). It pays commission upfront with no clawback on default, and warns that ISOs mislead applicants (S025, A).
  - Equipment lessors pay "up to 15 points" and onboard with a W-9 and driver's licence (S015, C).
- **Funder access is gated for new brokers.** OnDeck requires 2 years in business and $1M a month in volume (S014). National Funding's ISO programme is closed (S017). The broker share of OnDeck's loans fell from 68.5% to 28% (S026, S027).
- **SBA rules (S007, A).**
  - A broker the borrower pays may charge at most 2% up to $1M plus 0.25% above, capped at $30k.
  - That fee cannot be a flat fee or depend on the loan closing.
  - A lender may pay a referral fee, disclosed on SBA Form 159.
  - SBA's Inspector General found loans that paid referral fees defaulted 28% more often (S012).
- **Demand (S022, B).** 22% of applicants get nothing and 36% get only part. 60% of online-lender borrowers said costs were higher than expected.
- **Licensing.**
  - **Illinois:** the Loan Brokers Act exempts anyone whose fee is paid only when the loan closes, with no upfront fee (815 ILCS 175/15-80(a)(5), S001, A). A 19-year-old can broker commercial loans there with no licence.
  - **California:** AB 2116 (2026) requires a state licence for small-business finance brokers from 2028, with $25k net worth and a $25k bond (S003–S005).
  - **Other states:** Texas requires broker registration (S029); New York and Florida have disclosure laws, and Florida bans broker advance fees (S030–S032).

### Top candidates
1. **T01-001: commission-only multi-product broker, sourced through CPAs, bookkeepers and bank turndowns.**
   - Economics (E): about $100k average deal at about 3% gives $3k, or $1.5k under a 50% split. $10k a month needs about 4 deals a month.
   - Year-3 owner income (E): $15k / $60k / $180k (low/base/high).
   - $1k test:
     - Day 1: form an Illinois LLC and list 80 CPAs, 15 banks and 15 business brokers.
     - Week 1: sign up with 2 equipment lessors, 1 factor and 1 aggregator; book 10 meetings.
     - Month 1: 30 meetings and at least 3 complete files.
     - 90 days: continue at 15+ files and 2+ funded deals; kill at fewer than 5 files or no funded deal by day 120.
2. **T01-002: SBA 7(a) business-acquisition financing desk.**
   - Economics (E): about $12k per closing on a lender-paid fee of about 1%; $10k a month needs about 11 closings a year. Year-3 base $70k.
   - Test: 15 lenders and 20 business brokers in week 1; 2 signed referral agreements by month 1; a term sheet by 90 days; kill at 0 closings in 9 months.
   - Borrower-paid fees here can't depend on closing, so they likely need Illinois broker registration (my inference).
3. **T01-005: factoring broker for trucking and staffing firms, paid ongoing residuals.**
   - Economics (E): about $150 a month per client; $5k a month needs about 35 active clients.
   - First revenue in about 2 months; kill at fewer than 3 clients in 90 days.
   - This is the route into a balance-sheet factoring book, the most capital-predictable step for the uncle's lending interest.

### Equipment versus general commercial brokerage
Neither wins clearly. Equipment pays more points and is easier to sign up for. General brokerage covers more needs and adds the SBA and acquisition upside. Best is to start with equipment and factoring, then add bank and SBA.

### Failure evidence
- OnDeck's originations fell 57% in 2020; CAN Capital and Kabbage collapsed (S023, S033).
- The only broker income evidence is a forum post (D) and the BLS median of $76,690 for salaried loan officers (S013, A).
- Factor Finders, an established factoring broker, paid partners only $214k in 2025 (S021).

**MCA ISO (T01-010) is rejected:** high regulatory and ethical risk. Stacking and confession-of-judgment products are DISQUALIFY. The real wealth path is a private credit fund (T01-012, PARK), viable only after 2–4 years of deal flow and loss data.

**Biggest surprise:** Illinois needs no licence for commission-only commercial brokering.

**Biggest uncertainty:** current commission rates, SBA referral-fee norms, factoring residual percentages, year 1–3 income and close rates. The FTC and New York actions against MCA firms and the Utah, Virginia, Georgia, Connecticut, Kansas and Missouri laws are unverified (U).
