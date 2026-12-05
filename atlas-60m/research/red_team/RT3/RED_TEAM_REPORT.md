# RT3 red-team report

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## RT3 red-team report: ownership and acquisition pathways (F03, F10, F02)

**Bottom line:** none of the three is a credible route to a $5–8M EBITDA platform by about age 40. F03 (insurance) survives only with major revisions; F10 (pest buyout) and F02 (fire extinguishers) fail as the primary path.

I wrote three files to `/home/user/sandbox/atlas-60m/research/red_team/RT3/`:
- `red_team.json` follows the schema and adds an `acquisition_arithmetic` table and a `model_reruns` section.
- `input_corrections.json` has keys F03, F10 and F02.
- `sources.jsonl` holds RT3-S001 to S017.

I re-read the primary sources myself:
- **SBA SOP 50 10 8.1:** I downloaded the .docx (effective 2026-10-01) and read Appendix 15 plus the sections on loan limits, rates, fees, collateral and guarantees.
- **Fed H.15:** prime is 7.00%.
- **Rentokil FY2025 20-F:** I reproduced its acquisition figures.
- Also re-read: Big I's Agency Universe page, MarshBerry, Ad Astra, Smart Start, Pye-Barker, the BizBuySell report coverage, the Yale ETA study and the Reagan young-producer study.

I re-ran `simulate()` with my corrections.

**Not verified:**
- SBA loan-level data (data.sba.gov returned 404).
- Live Oak's pest-control lending page (404).
- Live agency and route asking prices.

### SBA rules that change the arithmetic (A, RT3-S001/S002)
- **Earnouts are banned.** Strategic buyers routinely use them: Rentokil had $13m of contingent consideration in 2025, and MarshBerry's 11.5x upfront rises to 15.48x with earnout.
- **Sellers cannot stay on**, except as a consultant for up to 24 months, in an Initial Acquisition or Business Expansion.
- **Asset purchases default to "Initial Acquisition".** That means 10% equity that "cannot be reduced or eliminated" and DSC 1.25. Business Expansion requires buying 100% of the ownership interest. **This contradicts F03's plan to buy books under Business Expansion.**
- **Owner Buyout is confirmed:**
  - A single owner can sell 100% to an employee who has been "actively participating… for at least the last 24 consecutive months".
  - Equity is 10% of the purchase price, and the lender may waive it.
  - DSC 1.25; no quality-of-earnings review required.
- **SBA's guarantee cap is $3.75M per borrower including affiliates (about $5M of loans).** That caps an SBA-financed platform at roughly $0.8–1.0M EBITDA. Beyond that needs senior debt or private-equity money, with dilution.
- **Personal exposure:**
  - Every owner of 20% or more gives an unlimited personal guarantee.
  - If collateral falls short, the lender must take available equity in personal real estate.
  - Life insurance is required when the business depends on one owner.
  - Global DSC must be at least 1:1 when owner pay is adjusted.

### Acquisition arithmetic (my calculation; grade E inputs on grade-A rules)
Terms: prime 7% plus SBA's maximum spread, 10-year amortisation, SBA fee financed, 2% closing costs. DSCR = EBITDA after a market owner/GM wage ÷ debt service. Cash equity is the founder's cash share of the 10% injection; in the F10 rows half the 10% is on a full-standby seller note.

| Case | Price | Multiple | Cash equity | Loan / rate | Debt service | DSCR |
|---|---|---|---|---|---|---|
| F10 pest, $1.2M revenue, $300k SDE, $110k GM → $190k EBITDA, 2.5x SDE | $750k | 0.62x revenue | $38k | $706k @10% | $115k | **1.65** |
| F10, 3.0x SDE | $900k | 0.75x revenue | $45k | $850k | $138k | **1.37** |
| F10, 3.5x SDE | $1.05M | | $52k | $991k | $161k | 1.18 ✗ |
| F10, 3.0x, SDE 15% lower after normalising | | | | | | 1.05 ✗ |
| F10, 3.0x, 10% revenue loss after the sale | | | | | | 0.94 ✗ |
| F10, 3.0x, GM paid $135k (BLS Illinois mean) | | | | | | 1.19 ✗ |
| F10, strategic price 1.5x / 1.8x revenue | $1.8M / $2.16M | | $90k / $108k | | $277k / $332k | 0.69 / 0.57 ✗ |
| F03 book, $100k commissions, 50% incremental margin, 1.5x / 1.75x | $150k / $175k | | $15k / $18k | @13% | $26k / $30k | **1.93 / 1.65** |
| F03 book, 2.5x / 3.0x commissions | $250k / $300k | | | | | 1.15 / 1.02 ✗ |
| F03 agency, $1.5M revenue, $450k EBITDA, 5x | $2.25M | | $225k (non-waivable; half may be seller standby) | | $346k | **1.30** |
| F03 agency, 6x / 7x | | | | | | 1.08 / 0.93 ✗ |
| F03 agency, private-equity price 11.5x | $5.2M | | $518k | | $796k | 0.57 ✗ |
| F02 micro route, $300k revenue, $75k SDE, $50k owner wage → $25k EBITDA, 2.0x SDE | $150k | | | @13% | | 0.97 ✗ |
| F02 micro route, 3.0x SDE | | | | | | 0.64 ✗ |
| F02 firm, $1.0M revenue, $220k SDE, 3.0x | $660k | | $66k | | | **1.29** |
| F02 firm, strategic 1.4x revenue | | | | | | 0.60 ✗ |

**Rule of thumb:** an SBA buyer can pay at most about 5.3x EBITDA after a market wage. Strategic and private-equity buyers pay 9.5–11.5x on that basis. The founder therefore wins only off-market, relationship-priced deals, so deal supply, not customer demand, is the binding constraint.

### F03: Illinois P&C licence → own agency → book purchases → roll-up
**Verdict: SURVIVES WITH MAJOR REVISIONS.**

**Most damaging finding:** the base case is not a base case. It assumes he leaves the medical track (0.6 FTE from year 2). It also gives the founder the survivor-only selling rate (Reagan's full-time hires at large agencies) while discounting hired producers by about 50% for failure. And it assumes $8.5k-premium accounts, when Insureon's median small-business policies (business owner's policy $83/month plus workers' comp $54/month) leave about $160/yr of commission.

Correcting those two inputs cuts base owner earnings (SDE):

| | Year 3 | Year 5 | Year 10 |
|---|---|---|---|
| Analyst base | $42k | $85k | – |
| RT3 base, no producer hires | ~$16k | ~$34k | ~$57k |
| RT3 base, with the analyst's producer hires | | | −$94k |

**Other criticisms:**
- **Book purchases** are SBA Initial Acquisitions, with no earnouts and the seller limited to consulting. The usual retention earnout therefore has to sit in a seller note outside SBA.
- **Supply:** 87% of agencies have "some type of perpetuation tool or plan" (Big I, B). MarshBerry says tuck-in multiples are "under pressure", but the average is still 11.5x. Process sales clear about 25% higher than off-market deals (Ad Astra citing Sica|Fletcher, C). Orphaned supply is mostly tiny personal-lines books: enough for a $0.3–1M EBITDA agency, not for $5–8M.
- **Aggregator access** for a 19-year-old principal is unconfirmed. Smart Start's page says nothing on eligibility; Renaissance requires P&C experience.
- **$1k test:** about $700 of it buys the licence. That is a real option, not a demand test. Three binds in 120 days says little, nothing about the acquisition thesis is tested, and binds made as an employee prove the employer's demand, not his.

### F10: pest-control employee → SBA Owner Buyout → add-ons
**Verdict: FAILS as the primary path; keep it as a post-graduation option.**

**Most damaging finding:** DSCR is fragile. It is 1.37 at 3.0x SDE, but Owner Buyout needs no quality-of-earnings review, and DSCR drops to 1.05 after a 15% SDE normalisation, 0.94 after 10% customer loss and 1.19 with a $135k GM wage. Strategic buyers pay 1.47x revenue (2024) to 1.80x (2025), which I re-derived from Rentokil's 20-F (A/E); that is a DSCR of 0.57–0.69.

So the plan needs one of about 5 Champaign-Urbana employer establishments, several of them chain branches, to:
- sell to him at roughly half the strategic price,
- exactly when a 24-consecutive-month clock ends,
- a clock he can realistically run only full-time after graduation, which rules out medical school.

**Other criticisms:**
- **Model problems:**
  - The template treats the lump platform purchase as a monthly flow.
  - The comparison's equity value ignores about $2M of acquisition debt.
  - Cumulative cash bottoms at −$273k with no funding source.
  - The base assumes about 3 below-strategic tuck-ins a year in a market of about $55M.
- **Corrected base at year 10 (age ~29):**
  - Inputs: lag 66 months, 0.35 blocks per FTE-month, cap 0.5 per month.
  - Results: revenue about $2.1M, SDE about $0.33M, EBITDA after a market wage about $0.24M.
  - The analyst had $4.5M / $0.93M / $0.84M.
- **Personal risk:** an unlimited personal guarantee on about $850k at age 24.
- **Bankability of a young buyer is unverified:** the SOP sets no minimum age or experience, but lenders weigh "management experience" and I found no lender-published criteria.
- **$1k test:** "8 of 30 owners open to talking" and a non-binding right-of-first-offer letter are cheap talk. The test should get price expectations of no more than 3x SDE, a price formula in writing, and a lender pre-screen.

### F02: fire-extinguisher inspection route → route acquisitions
**Verdict: FAILS as the primary path.**

**Most damaging finding:** neither leg builds equity.
- **Organic:** the analyst's own base gives about $12k SDE in year 5. That falls to about $6.6k if the unverified $25–40 trip charge is dropped, which the main regional competitor (D I Fire) does not charge.
- **Micro-route purchases:** once the owner-technician's labour is replaced, they don't cover debt service even at 2x SDE on a prime+6% loan.
- **Larger firms:** only firms with $1M+ revenue pencil. Pye-Barker, with 22 acquisitions in H1 2026 and 100+ in two years, calls itself the "preferred partner" for exiting owners (C), and APi is also buying.
- **Scaling:** reaching $5–8M EBITDA needs sprinkler capability (inspectors must be 21+) and alarm licences (which require prior experience), plus competing with those consolidators head-on.
- **$1k test:** the agreements it collects are unpaid and conditional, and the test cannot check the acquisition path.

### Cross-cutting answers
- **(c) Premed:** the conflict is binary, not a blended FTE. All three need near full-time work by about 22–23; F10 requires it outright through the 24-month clock. Comparisons should be weighted by an explicit probability that he leaves medicine; I assumed 35–50% (E, unverified).
- **(d) Model template:** it cannot handle acquisitions. Use my deal table or a deal-by-deal model instead.
- **(e) Uncle's capital:** an unborrowed gift counts without limit as SBA equity, which removes the 10% hurdle. But it cannot make a strategic-level price bankable: matching 1.5x revenue on the pest deal needs about $0.8–0.9M of extra equity earning about a 4% cash yield. A stake of 20% or more forces an unlimited guarantee; under 20% gets no non-tax distributions until the loan is repaid; a standby lender cannot also take equity.
- **No-uncle case:**
  - Still feasible: F03 book deals ($15–25k equity) and an F10 Owner Buyout with half the equity on seller standby (about $45k from savings).
  - Not feasible: whole-agency deals (at least $112k cash) and any $5–8M platform.
- **(f) Odds of $5–8M EBITDA by about 40 (E, my judgement):**

| | Unconditional | If he commits full-time |
|---|---|---|
| F03 | ~2–4% | ~6–8% |
| F10 | ~1–3% | ~3–6% |
| F02 | <1% | ~1–2% |

  Even a $6M EBITDA platform at 11x, minus about 3.5x debt, is roughly $45M of equity. After private-equity dilution the founder holds about $22–32M at 40, which must roughly double to reach $60M by 50.

### Ranking
1. **F03:** cheapest real option, partly student-compatible, best exit multiples, and small books pencil.
2. **F10:** the most bankable single deal structure, but a fragile single shot that is incompatible with medicine.
3. **F02:** organically a wage, and micro routes don't cover debt service.

### Input corrections (in `input_corrections.json`)
| Item | Parameter | Analyst (base) | RT3 (pessimistic / base / optimistic) |
|---|---|---|---|
| F03 | new accounts per FTE-month | 5 | 2 / 3.5 / 6 |
| F03 | commission per account per month | $75 | $25 / $50 / $90 |
| F10 | months before the buyout | 54 | 96 / 66 / 48 |
| F10 | route blocks per FTE-month | 0.65 | 0.2 / 0.35 / 0.6 |
| F10 | cap on blocks per month | 1.0 | 0.25 / 0.5 / 1.0 |
| F10 | owner draw start month | – | 108 / 79 / 61 (keeps the analyst's lag + 12 rule) |
| F02 | revenue per site per month | $15 | $8 / $12 / $20 |
