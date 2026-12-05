# T22_acquisition_rollups: team report

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

T22 (acquisition and roll-ups as a future destination): I wrote 18 opportunity records and 34 sources. REPORT.md was blocked, so this is the condensed report the coordinator asked for.

**Files** (all in `/home/user/sandbox/atlas-60m/research/teams/T22_acquisition_rollups/`):
- `opportunities.jsonl`
- `sources.jsonl`
- `deal_model.py` and `model_output.txt` (SBA, roll-up, search-fund, sponsor and compounding maths; assumptions are labelled E)

**Research limits.** Only 4 web searches ran before the shared budget ran out, far short of the 40+ requested; everything else used WebFetch on primary pages. These could not be read: BizBuySell and BizQuest (403), Pepperdine (404), GF Data tables (paywalled), the Stanford 2024 PDF and Search Fund Primer (behind a form, not submitted), Reuters (so Thrasio is unverified, U), and the full IESE report.

## Small-business deal economics
- **Small deals are cheap because the profit is mostly the owner's wage.**
  - BizBuySell Q3 2026: deals under $1M had median cash flow (SDE) of $123k and sold at 2.30x; deals over $1M sold at 3.73x. Median price overall was $350k. (B, T22-S005/S006)
  - Buyers say their biggest obstacle is too few quality businesses (31%). 78% expect to use SBA loans.
- **Larger search-fund deals cost far more:** median about $14–16M at 7.0x EBITDA (B/C, S001/S002). GF Data reports a record 2.8x valuation gap between large and small platforms (S025).
- **Many owners are retiring, but few businesses sell.** Baby Boomers own 51% of businesses, and only 20–30% of listed businesses sell (C, S031). Over half of employer firms have owners over 55 (C, S022).
- **What working roll-ups look like:**
  - Rollins (pest control): 6.9% organic growth plus 4.1% from acquisitions, 52.8% gross margin, 22.7% adjusted EBITDA margin, about 75% recurring revenue, 26 deals in 2025 (A, S013).
  - BrightView (landscaping): a KKR roll-up with $2.7B revenue and net income of only $1.0M (A, S026). Scale without pricing power did not create profit.
- **Search-fund medians are poor.**
  - Yale (S003): 36% of searches never acquire anything; only 51% of entrants get their money back (≥1.0x); median multiple 1.0–1.6x; 10x outcomes are 2%.
  - Yale (S004): CEOs without an MBA have a median IRR of 1% (mean –28%), and solo non-MBA searchers 0%. This is the worst bucket, and it is where he sits today.

## SBA rules now in force (SOP 50 10 8.1, effective 2026-10-01; A, S008)
- **Equity:** first-time buyers must put in 10% of total project cost, and this cannot be waived. A seller note counts for at most half of it, and only if it receives no payments for the life of the loan.
- **Coverage and terms:** cash flow must cover debt service 1.25x for a first acquisition and 1.15x when an existing business (2+ years under current owner) buys another in the same industry. Projections cannot be used. Loans amortise over at most 10 years.
- **Deal terms:** earnouts are banned. The seller can only consult, for up to 24 months.
- **Due diligence:** a full earnings audit (quality-of-earnings with bank-statement cash proof) is required at prices of $3M or more.
- **Guarantees:** anyone owning 20% or more must sign an unlimited personal guarantee. All owners must be US citizens or nationals; green-card holders are now ineligible.
- **Insider route:** an employee with at least 24 months at the business can buy it as an "Owner Buyout", where the lender may reduce or waive the 10% equity and the seller can stay on.
- **What this means for the uncle:** at 20% or more he must guarantee the loan; below 20% he gets no distributions except for taxes until the loan is repaid. He fits better as an investor in a later non-SBA deal, or as a lender whose loan sits behind the bank.

## Deal maths (model, assumptions labelled E)
- **A target platform:** SDE of $400k bought at 3.0x (about $1.35M all-in).
  - He would need about $67k of his own cash, with the seller note covering the other half of the 10%.
  - Debt service is about $190k a year, giving 1.52x coverage; at a 3.5x price coverage drops to 1.32x.
  - He would take home about $160k in year 1, including a manager's salary.
- **A tiny $60k-SDE route** fails the 1.25x test, so it must be bought with cash plus a seller note.
- **A platform plus six add-ons** (at 3.5x EBITDA with modest efficiency gains) reaches about $2M EBITDA by year 10, worth $8–16M. That is still short of $60M.
- **Reaching $60M by 50** requires about 28% after-tax compounding from $100k at age 24. Compounding at 20% gives $11M; 30% gives $92M. Only a "permanent owner" holding company that keeps reinvesting (T22-017) clears the bar.
- **Investor structures:**
  - Searcher equity is 25% solo or 30% with a partner (S004).
  - The independent-sponsor terms I modelled (8% preferred return, 20% share of profits) give the sponsor $0.23M to $2.7M on a $3M equity deal.
  - A good model for manager incentives: U.S. Physical Therapy lets local managers own 25–35% of their unit, with a buyout at a preset earnings multiple (A, S027).

## Top candidates (a sequence, not alternatives)
1. **T22-005: deal-sourcing service, now.** He cold-calls IL owners aged 55+ in pest control and fire/life-safety and sells qualified introductions to searchers and private-equity add-on teams.
   - Costs under $1k to test. Assumed economics: about $1.3k profit per client per month, so 4 clients ≈ $5k/month.
   - Its real value is building his own pipeline of sellers.
   - Unverified: what buyers will pay, and federal and Illinois broker rules.
2. **T22-004 / T22-003: build a record cheaply.**
   - T22-004: buy a sub-$100k service route with seller financing. He would need $10–20k for the down payment.
   - T22-003: get a P&C insurance producer licence. The minimum age is believed to be 18 but is unverified.
3. **T22-006 → T22-001 → T22-017: the main path.** Work 24+ months for a retiring pest-control owner, buy the business as an insider, add competitors, then grow into a permanent holding company. The best target industry is pest control: recurring, state-licensed (IDPH, A, S032), fragmented, with a proven consolidator.

## Failure evidence
- Funeral homes: Loewen went bankrupt in 1999 (S015).
- HVAC: Comfort Systems was forced to sell 19 subsidiaries in 2002 (S029).
- Healthcare: Envision filed for bankruptcy in 2023 (S016) and Steward in 2024 with about $9B of liabilities (S017).
- Moody's: private-equity-backed firms default about twice as often (S019).
- Rejected ideas:
  - Landscaping (BrightView's profitless scale).
  - Dental and vet roll-ups (non-clinician ownership limits and heavy private-equity competition).
  - Buying online micro-businesses.
  - Vending.

## Biggest surprise and biggest uncertainty
- **Surprise:** the SBA's 2026 rules strongly favour buying as an insider over an outsider search. Earnouts are banned and the seller must stay on full standby.
- **Uncertainty:**
  - Not verified:
    - live local listings;
    - industry multiples;
    - insurance-book prices;
    - fire-safety licensing;
    - whether any buyer will pay a 19-year-old for deal sourcing.
  - Premed directly conflicts with the 24-month insider path.
