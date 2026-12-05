# F10 deep-dive analyst summary

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## F10 deep dive: employee-to-owner pest-control buyout, then roll-up

**Verdict: weakened compared with the team's view.** The SBA rules the team relied on are real, and the insider route is in some ways better than they said. But three findings from primary sources make this a 5–10 year career path rather than a source of capital in the next 3 years:
- **The local pool of targets is tiny.**
- **Big consolidators pay about twice what SBA loan maths allows a young buyer to pay.**
- **The 24-month employment clock clashes directly with premed.**

It is still the most credible way for this founder to end up owning a route-based platform.

All four files are in `/home/user/sandbox/atlas-60m/research/deep_dives/F10/`:
- `deep_dive.json` (all schema keys and all 28 answers)
- `model_spec.json` (all 43 parameters; it builds cleanly with `tools/build_model.py`)
- `sources.jsonl` (39 sources)
- `prospects.csv` (40 organisations)

### What I re-checked against live primary sources

**1. SBA SOP 50 10 8.1 (effective 2026-10-01), read in the downloaded document (A, F10-S001).**
- **First-time purchase ("Initial Acquisition"):** the buyer must put in 10% of total project cost, and this "cannot be reduced or eliminated." A seller note counts towards that 10% only if it receives no payments for the whole life of the SBA loan, and then for at most half of it.
- **Earnouts:** banned.
- **Seller after the sale:** in an Initial Acquisition or Business Expansion the seller may only consult, for up to 24 months.
- **"Owner Buyout" by an employee:** confirmed. A single owner may sell 100% to "an individual who has been employed for at least 24 months preceding the application." The SOP elsewhere says "actively participating … for at least the last 24 consecutive months."
- **New details the team missed on Owner Buyout:**
  - The 10% equity is based on the purchase price, not total project cost.
  - The lender may reduce or waive it, but only if the business has enough liquidity and did not have negative net worth at its last year-end.
  - No quality-of-earnings report is required.
  - Debt-service coverage must still be 1.25x.
  - The seller-departure rule is written only for Initial Acquisition and Business Expansion, so the seller can stay on as an employee.
  - Someone with less than 24 months' employment can buy less than 50% only. Otherwise Initial Acquisition rules apply.
- **Where the equity can come from:**
  - Unborrowed cash, including a gift, counts without limit. So the uncle's gift is the clean route.
  - A minority investor below 20% gets no distributions except for taxes until the loan is repaid.
  - Anyone lending on full standby cannot also take equity.
- **Guarantees and eligibility:**
  - Every owner of 20% or more gives an unlimited personal guarantee.
  - All owners must be US citizens or nationals; green-card holders are not eligible.
  - No minimum years of experience are stated. The lender must simply describe the buyer's "industry experience and management team."
- **Rates and fees:**
  - Maximum rate is prime plus 3% for loans over $350k, which is 10.00% today; plus 4.5% for $250–350k; plus 6% for $50–250k.
  - The upfront guaranty fee is about $23k on an $876k loan.
- **Prime rate:** 7.00% on the Federal Reserve H.15 release for Nov 27 – Dec 3, 2026 (A).

**2. Illinois licensing, from IDPH pages and forms (A).**
- **Technician exam and certification:**
  - The exam costs $75 and needs 70% to pass. Certification renews every 3 years with 9 credit hours.
  - The owner does not need to be certified, but the business must employ at least one certified technician.
- **Working uncertified:** allowed under supervised on-the-job training, with the company's certified technician reviewing the service records. So he can be paid from his first job.
- **Business licence:** $250 per location per year, and it is not transferable when ownership changes; the buyer needs a new licence before operating. Operating unlicensed carries a $1,000 initial fine.
- **Insurance minimums:** $100k per person / $300k per occurrence bodily injury plus $50k property damage, or a $350k combined limit.
- **Scale:** about 750 licensed business locations and about 2,600 certified people in Illinois.
- **Minimum age is still unknown.** The form asks for age and a high-school diploma or GED but states no minimum. The statute site (ilga.gov) returned 503 errors and the Cornell mirror was blocked, so I could not read the Act itself (logged as F10-S039).

**3. How big the local market really is (Census, A).**
- **2022 Economic Census, pest control:**
  - US: 13,928 firms with $19.9B in receipts.
  - Illinois: 335 firms, 404 establishments, $540M in receipts.
  - Champaign-Urbana metro area: only 5 establishments with employees, $7.67M combined receipts and 66 employees — and several of those are Orkin, Terminix or Rentokil branches.
  - Bloomington $8.7M, Decatur $3.0M, Springfield $11.4M, Peoria $24.1M.
- **2023 County Business Patterns:**
  - Illinois has 395 pest establishments; only 55 have 20 or more employees.
  - Champaign County has 5.
- **2023 Nonemployer Statistics:** Illinois has at least 267 one-person pest firms averaging about $41k in receipts.

**4. Owner age (Census Annual Business Survey 2023, A).**
- 51.3% of US employer-firm owners are 55 or older; in Illinois it is 53.5%.
- In US building services (the closest published category to pest control) it is 44.9%.
- This upgrades the team's grade-C advocacy-group figure to grade A.

**5. What strategic buyers actually pay (company filings, A; the multiples are my derivation, grade E).**
- **Rentokil:**
  - 2024: 36 businesses for $232M against about $158M of annualised revenue, roughly 1.5x revenue.
  - 2025: 36 businesses for $115M against about $64M, roughly 1.8x revenue.
  - I estimated annualised revenue as pro-forma revenue minus reported revenue plus the in-year contribution.
- **Rollins:**
  - Bought Saela for $207.2M.
  - Paid $130.1M for 25 other businesses in 2025.
  - Confirmed: revenue $3.76B, 6.9% organic growth, 52.8% gross margin, 22.7% adjusted EBITDA margin, about 75% recurring revenue.
- **Why this matters:** for small-company margins, 1.5x revenue is roughly 6–9x EBITDA, against the team's assumed 3–4x. If a young SBA buyer matched 1.5x revenue on a $1.2M-revenue firm, debt-service coverage would be about 0.70x, well short of the 1.25x required. He only wins sellers who accept about half the strategic price because they value legacy, their staff or continuity.

**6. Other checks.**
- **BizBuySell Q3 2026 multiples:** confirmed at 2.30x cash flow for deals under $1M and 3.73x over $1M (B).
- **Technician pay (BLS, May 2025):** Illinois pest-control workers average $22.84 an hour ($47,510 a year); Champaign-Urbana $22.14 an hour (A).
- **Search-fund outcomes:** the Yale finding that solo searchers without an MBA had a 0% median return is confirmed, but it rests on only 14 cases (B).

### The five numbers that matter most
1. **Champaign-Urbana's whole employer pest market is $7.67M across 5 establishments** (A). The founder will probably have to target Peoria, Springfield or Bloomington, or work for a second employer.
2. **Strategic buyers pay about 1.5–1.8x revenue for add-on businesses** (E, derived from A). The SBA price ceiling is about 0.75–0.85x revenue (3.0–3.5x SDE, i.e. cash flow before the owner's pay).
3. **Owner Buyout needs at least 24 months of employment first**, but the lender can then waive the 10% equity (A). Whether part-time student work counts is not defined; ask lenders.
4. **Deal maths for a likely local platform** (E from A inputs):
   - $1.2M revenue and $300k SDE, bought at 3.0x SDE: $900k price, $876k loan at 10.0%, about $139k a year in debt service.
   - Cash flow after a $110k general-manager salary is $190k, so coverage is 1.37x and passes.
   - At 3.5x SDE coverage is 1.18x and fails.
5. **The founder's pay while he serves the 24 months is about $22.84 an hour** (A). The apprenticeship is self-funding, but it is a wage, not profit.

### Model (`model_spec.json`)
- **What a "customer" is:** a $100k-a-year block of route revenue.
- **The employment years** are a revenue-free launch lag of 84 / 54 / 36 months (pessimistic / base / optimistic), with his wage kept outside the model.
- **Workarounds for the template:**
  - Acquisition debt service sits in the capital-spending percentage (12% of revenue in the base case).
  - Business overheads sit in the admin percentage, because the template would otherwise charge fixed costs during the employment years.
  - The buyer's cash equity sits in startup spending: $90k / $45k / $0.
- **Caveat:** the template adds acquired revenue as a steady monthly flow, so the first two years after the purchase are understated. I included a separate calculation of the actual purchase in the model notes.
- **Results:**
  - **Base:** revenue about $4.5M, SDE about $0.93M and EBITDA after a market manager's wage about $0.84M by year 10 (founder about 29). Owner earnings reach $1M a year at about month 119. Enterprise value is about $4.2M at 5x before roughly $2M of acquisition debt.
  - **Pessimistic:** never reaches $25k a month of SDE within 10 years, and cash stays negative.
  - **Optimistic:** about $3.4M EBITDA by year 10, needing outside equity.

### $1,000 test
- **Spend:**
  - $75 IDPH exam and $15 photos.
  - About $560 mileage for in-person visits to 30 central-Illinois owners.
  - $300 for one attorney hour to review a non-binding right-of-first-offer letter, spent only once an owner agrees in principle.
  - $50 held in reserve.
- **What it tests (real commitments, not a website):**
  - A paid trainee job offer.
  - A passed certification exam.
  - At least 8 of 30 owners aged 55+ open to a succession conversation.
  - A written, non-binding succession-intent letter with a right of first offer from his employer.
- **Continue** if he has a paid role at an independent within 60 days, passes the exam within 90 days, at least 8 of 30 owners are open, and his employer signs the intent letter.
- **Pivot** if:
  - his employer has a successor or is talking to a strategic buyer: move to a second independent within 12 months;
  - only 3–7 of 30 owners are open: widen to other metro areas or to fire and life-safety;
  - only chains hire him: take the job for training, knowing chain tenure does not count towards buying an independent.
- **Kill** if:
  - he has no paid role within 90 days;
  - fewer than 3 of 30 owners are open;
  - every owner anchors on strategic prices (4x SDE or more, or 1.2x revenue or more);
  - he will not commit to at least 24 months of substantial work at one independent before about age 23.

### Backing
- **Smallest credible demonstration:**
  - 24 months or more at one firm, at least 12 of them running routes and pricing;
  - a signed letter of intent at 3.3x normalised SDE or less, with a full-standby seller note;
  - a lender term sheet showing historical coverage of 1.25x or better after a market manager's salary;
  - tax returns reconciled by an independent accountant.
- **When the uncle's money helps:**
  - A $45–100k gift then accelerates the purchase. It must never be used to make an under-covered deal bankable; that would be subsidy, and the personal guarantee puts the risk on the founder.
  - $0.5–1M helps only after two full fiscal years of results post-purchase.
  - $5M or more is "not useful yet."

### Biggest risk
He spends 2–4 years as an employee and then the owner sells to Rollins or Rentokil at about twice the SBA-financeable price, or hands the business to family. The premed conflict and the unlimited personal guarantee at about 24 are close behind.

### Gaps (labelled E or U in the files)
- Not retrieved:
  - Illinois statute and admin code: ilga.gov returned 503.
  - IDPH business lookup: blocked by a firewall.
  - PCT magazine: blocked by bot protection.
  - BizBuySell and BizQuest: 403.
  - SBA loan-level data: 404.
  - Census API: now needs a key, so I used the static data files instead.
- Not found anywhere: small-firm customer churn, a pest-specific SDE multiple, Illinois non-compete law (820 ILCS 90, unverified) and fire/life-safety licensing.
- `prospects.csv` holds public business information only, and no owner is labelled as retiring. Chain branches are included but marked as competitors or likely bidders, not targets.
