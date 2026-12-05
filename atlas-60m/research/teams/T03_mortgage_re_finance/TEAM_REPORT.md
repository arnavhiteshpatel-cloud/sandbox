# T03_mortgage_re_finance: team report

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## T03 Mortgage & real-estate finance: condensed report

I wrote 18 records to `/home/user/sandbox/atlas-60m/research/teams/T03_mortgage_re_finance/opportunities.jsonl` and 34 sources to `sources.jsonl` in the same folder. Both files parse as valid JSON lines. REPORT.md could not be written because the tool refuses report files from subagents, so this message is the report. Only about 15 web searches ran before the shared budget ran out. After that I worked from primary pages: 10 SEC 10-K filings pulled from EDGAR, the CFPB's own copies of the regulations, the SAFE Act statute, the 11th Circuit opinion and IDFPR pages.

### How the money works
- **Lenders keep very little per loan.** Independent mortgage banks average about $11.5–11.9k of revenue per loan against $11.1k of cost. Profit per loan was −$1,056 in 2023, +$443 in 2024 and +$785 in 2025. Only 36% of these firms were profitable in 2023 (S005, S006).
- **The value goes to loan officers (LOs) and to whoever owns the referral relationships.** LO pay is about 74–120 bps per loan (S010, grade C). The average loan was $357,631 in 2024 (S005).
- **The median LO earns little.** The average LO closes 21 loans a year (S011). The government median wage for loan officers is $74,180 (S008). About 60% of licensed LOs close no loans at all (S003).
- **The 2021–2024 rate shock was brutal:**
  - Originations fell 44% in 2022 and another 32% in 2023 (S007).
  - Rocket's volume went from $351B to $79B (S019, S018).
  - loanDepot went from $623M profit with 11,307 staff to three years of losses totalling about $545M, and about 4,700 staff (S020, S021).
  - Producing LOs fell 36–47% (S003).
- **The broker channel is growing.** Its share rose from 18.2% (2020) to 27.3% (2024), and broker LOs grew 12.5% in 2025 (S009, S004).
- **Paying for referrals is illegal.** RESPA Section 8 bans it (S014), and the CFPB fined Prospect Mortgage $3.5M (S029).
- **Licensing is cheap and fast.** It takes 20 hours of coursework plus the SAFE test, which 53% pass first time (S002, S013). No federal minimum age; Illinois is unverified. Illinois issues the licence as inactive until a licensed company sponsors you (S001).

### Top 3 candidates (one sequenced plan)
1. **T03-003, transaction coordination for realtors (ADVANCE as a wedge).** Pays within weeks, needs no licence, and builds the realtor network the next steps depend on.
   - Economics: about $400 per file (unverified), roughly 90% margin solo.
   - Thresholds: $5k a month takes about 14 files. Continue at 15 files a month by day 90; kill below 8 by month 4.
2. **T03-001, licensed LO at a mortgage broker (ADVANCE).** Costs about $1–1.5k to get licensed.
   - Economics: about $1,950–3,350 contribution per loan, so $10k a month needs 3–5 loans a month.
   - Thresholds: pass the test and get a sponsor within 30 days. Kill on zero closings by month 6, or fewer than 12 in year 1.
3. **T03-002, broker for real-estate investor loans (ADVANCE).** These are rental-cash-flow (DSCR) and fix-and-flip loans, which federal lending rules (Reg Z) don't cover (S016). Hard-money pricing is 10–13% interest plus 1–3 points (S026).
   - Economics: about $3k per loan to him, so $10k a month needs about 3.6 loans.
   - Thresholds: by day 90, 15 scenarios and 1 funded loan. Kill on zero funded by day 150.
   - This is the route to private lending later, where outside capital could compound.

### Biggest surprise
Title agents keep about 80–83% of the premium (First American, Stewart: S025, S024). Even so, the public hard-money lender Sachem lost $39.6M in 2024 (S026).

### Biggest uncertainty
- Illinois rules I couldn't check: whether the state mortgage licence act covers business-purpose loans, the minimum age, and company net worth and bond amounts. ilga.gov and NMLS were down or blocked.
- All fee levels for transaction coordination, contract processing, notary signing, 1031 exchanges and appraisal management are estimates (grade D/E/U).
- This path competes directly with premed time.
