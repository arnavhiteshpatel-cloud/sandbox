# T07_staffing: team report

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

T07 Staffing, final report (condensed, because writing REPORT.md was blocked)

**Files:** /home/user/sandbox/atlas-60m/research/teams/T07_staffing/
- opportunities.jsonl: 16 records (2 ADVANCE, 8 PARK, 6 REJECT). All schema keys are present, except that "who_pays / why_they_pay" is split into two keys. Every record cites sources.
- sources.jsonl: 41 sources, mostly grade A (10-Ks, merger proxy, Illinois Department of Labor (IDOL) pages and data).
- REPORT.md: the tool refused it ("subagents return text"), so it was not written.
- I used no personal or Upwork connectors. The shared web-search budget ran out after about 20 searches; I used direct page fetches after that.

**Landscape (source ids in brackets)**
- **Market.** US staffing is $183.1B in 2026, up 2.4%, the first growth year after three down years [S003, S030]. Industrial is about $40.9B, healthcare about $39–40B, engineering $10.6B.
- **Permanent placement** is close to 100% gross margin but highly cyclical. Robert Half placements fell 13.6% in 2025 [S005], Kelly's organic perm revenue fell 24.2% in 2024 [S021], and Kforce direct hire fell 11.1% [S010].
- **Executive search.** Korn Ferry averages about $1.64M fees per consultant and about $97K per engagement billed, both derived from its filing [S006].
- **Contract staffing gross margins:**
  - Robert Half 39.0% [S005]
  - Kforce flex 25.8% [S010]
  - Kelly science/engineering 23.6% [S021]
  - TrueBlue 22.8% [S032]
  - Cross Country 20.3% [S007]
  - Kelly industrial 17.8% [S021]
- **Scale doesn't guarantee profit.** TrueBlue lost $48M in 2025 and holds $136.6M of workers'-comp collateral; current-year workers' comp is about 2.2% of revenue [S032].
- **Travel nursing collapse.** AMN's nurse and allied revenue fell from $3.98B (2022) to $1.65B (2025), about −59%, with bill rates down about 15% in 2023 [S015, S016]. Median travel gross margin went from about 25% to 19.9% [S014]. Aya terminated its Cross Country merger, followed by a $77.9M impairment [S008]. Locum tenens is the healthy segment (+4–5%), but malpractice and credentialing requirements bar newcomers [S007, S027].
- **Payroll funding.** Funders advance up to 90–100% of invoices and underwrite the client's credit, not the owner's; new agencies can qualify [S017, S038]. No funder publishes fees, so my cost figure is an estimate (E).
- **Exit multiples.** For Heidrick's sale (via BofA's fairness opinion), precedent deals ran 8–11x EBITDA, with vertical staffing comps at a 9.4x median [S033]. Small-firm multiples are unverified.
- **Illinois rules:**
  - Employer-paid recruiters are excluded from the Private Employment Agency Act [S012].
  - The Day and Temporary Labor Services Act costs $3,000/yr plus a bond. Clerical and professional-only agencies may be exempt. Covered agencies must give equal pay after 90 days [S034, S037].
  - A nurse agency licence needs a supervising RN and $1M/$3M liability cover [S035].
- **AI.** LinkedIn's Hiring Assistant automates sourcing, screening and outreach [S020, vendor claims]. Robert Half and Manpower cite AI as a demand risk [S005, S022]. AI hurts generic, clerical and RPO work most. It barely touches the payroll, compliance and float functions of contract staffing.

**Top candidates**
1. **T07-001: contingency perm recruiting of lab, QC/QA and chemistry staff for Midwest manufacturers.** ADVANCE.
   - Fee about $13K (20% of about $65K; BLS chem tech median $60,390 [S025]).
   - $5K/$10K/$25K/$50K per month of owner profit needs about 6/11/24/50 placements a year; the higher levels need hired recruiters.
   - Startup cost about $1.5K. Year-3 owner earnings, base case about $90K.
2. **T07-002: payroll-funded contract and contract-to-hire lab/QC staffing.** ADVANCE. This is the capital-unlock path.
   - Per hour: bill $46, pay $29, burden $4.35, funding about $2.30 (E). That leaves about $10/hr, or about $18.6K per contractor-year.
   - $5K/$10K/$25K/$50K per month needs about 4/8/24/48 contractors.
   - Each contractor ties up about $12–14K of receivables; 50 contractors means about $650K of AR. That is where outside capital pays off predictably.
   - The ceiling is about $3M EBITDA at around 400 contractors.
3. **T07-007: per diem nursing for downstate Illinois long-term care.** PARK. IDOL data show large but noisy spreads (Champaign RN $265.70 charged vs $115.63 paid [S036]). The segment is shrinking (−7%), nursing-home buyers are weak credits, and the RN licensing burden is heavy.

**$1K validation test (for 001, feeding 002)**
- **Budget:** Illinois LLC, domain, VoIP line, sourcing tool for 3 months.
- **Day 1:** build a list of 150 sites (pharma, food, chemical, contract labs) and a call script.
- **Week 1:** 100 dials, 50 emails, 20 candidate calls; confirm the agency-act exclusion with a lawyer.
- **Month 1:** 400 dials; target 3 signed fee agreements and 6 submittals.
- **Day 90:** 10 submittals, 4 interviews, 1 offer; at least 2 written contract-staff requests; conditional approval from funders.
- **Continue** if there is an accepted offer by day 120 plus 5 open job orders.
- **Kill** if fewer than 2 fee agreements after 400 dials, or 0 interviews after 15 submittals.

**Failure and survivorship evidence**
- In Top Echelon's survey of mostly 25-year veterans, 48% billed under $200K and the most common bucket was 1–5 placements a year [S018].
- Paraform's and LinkedIn's success stories are hand-picked by the vendors.
- The 2021–22 healthcare staffing windfall was temporary.

**Biggest surprise:** Illinois temp-labour regulation is strict, so industrial temp is out. Lab techs may escape it only if they count as "professional" workers.

**Couldn't verify:**
- The exact statute text for the recruiter exclusion (ilga.gov was down).
- Whether lab techs qualify for the professional exemption.
- Funder pricing.
- Placements per new recruiter and time to first placement (my estimate: first fee in 3–6 months, 3–8 placements in year 1).
- Small-firm sale multiples (listing sites were blocked).
