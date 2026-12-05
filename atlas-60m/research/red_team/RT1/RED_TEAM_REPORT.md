# RT1 red-team report

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## RT1 red-team report: F01, F05, F04, F09

**Verdicts:**
- **F01** (bookkeeping, payroll admin and tax for trades firms): survives with major revisions. Ranked first.
- **F05** (flat-fee Google Local Services Ads management for contractors): fails as a primary business. Ranked second.
- **F09** (small-commercial janitorial, Champaign-Urbana): fails as a primary business. Ranked third.
- **F04** (pay-per-held-meeting appointment setting for lab-equipment vendors): fails as a primary business. Ranked fourth.

None of them fails entirely: each still works as a cheap, real-money demand test. Only F01 has economics that outside capital could improve. Correcting the inputs cuts F01's base year-3 owner earnings (SDE) from $65k to about $32k. It turns the staffed base cases of F05, F04 and F09 cash-negative.

### Method
- I re-ran `tools/build_model.py simulate()` on all four `model_spec.json` files and reproduced the figures in `comparison_metrics.json`.
- I then ran sensitivities with my corrected inputs, and worked out what book of clients a hired seller can sustain once churn is applied (new clients per month ÷ monthly churn).
- I opened the primary sources directly: the Paychex FY2026 10-K and the USA TODAY Co. (LocaliQ) FY2025 10-K on EDGAR, the IRS 1120-S and W-2 instructions, the IRS Enrolled Agent FAQ, the UIUC Spring 2027 calendar, Google's LSA bidding and screening help pages, the Pilot, QuickBooks Live and WebFX pricing pages, AgencyAnalytics 2026 and 26 USC 6694.
- Several fetches failed and are logged as grade U: Gusto (403), Artisan (no prices shown), AAMC MCAT dates (404), the Hiscox embezzlement study (402), and two janitorial-churn pages (500/404).
- I contacted no one and signed up for nothing.

---

### F01: SURVIVES WITH MAJOR REVISIONS (rank 1)

**Most damaging finding: the model leaves out the founder's tax-season hours.**
- He prepares every return himself, at about 6 hours each by the analyst's own operations table.
- The deadlines are fixed: W-2s are due Feb 1, 2027 and 1120-S returns in mid-March (A). The UIUC spring semester runs Jan 19 to May 13, 2027 (A). The Enrolled Agent exam cannot be taken in March or April (A).
- At about 30 clients that is roughly 180 hours in February to April, which is his whole term-time budget. Yet the model still has him selling at 0.5 of a full-time seller.
- Correcting this, plus churn and price (below), brings base year-3 SDE to about $32k (not $65k) and year 5 to about $46k. After charging him a market wage, year-3 profit is about $8k.

**Other criticisms:**
- **Churn of 1.5% a month is not conservative.** Paychex keeps only 82–83% of its payroll clients a year (A, FY2026 10-K), which is about 1.6% a month for a 50-year national brand on 30-day terms. I corrected base churn to 1.8% (pessimistic 2.5%).
- **(a) Trust.** He needs QuickBooks accountant access, a payroll admin role, bank feeds, employee SSNs and tax-information consent. A preparer who takes an unreasonable position owes at least $1,000 or 50% of the fee per return (26 USC 6694, A). No evidence shows owners will give this access to a 19-year-old. The test should count signed engagement letters with access actually granted within 14 days.
- **(e) AI pressure on price.** Pilot's $99 tier is cash-basis with a standard chart of accounts and no payroll or tax (C), so it cannot do job costing. The sharper threat is QuickBooks Live, which sells AI-backed "expert" bookkeeping inside the client's own software at an unpublished price.
- **Price.** The $500 blended price assumes most clients also buy their tax return from him. Most trades owners already have a CPA for that. I corrected the base to $425.
- **(f) Tax season.** This is the decisive operating problem, not a side note.

**(d) The $1,000 test.**
- It tests real money, but "continue" needs 5 retainers by day 90 while the model's base predicts about 1.5. The base case therefore lands in "pivot".
- The $350 price floor leaves about $67 a month per client after bookkeeper labour, so a pass at $350 is an economic fail.
- Churn cannot be observed in 90 days.
- **Fixes:** a $450 average-price floor, a 6-month retention gate, an access-granted metric, and no tax returns in the first season unless a contract EA signs them.

---

### F05: FAILS (as primary) (rank 2)

**Most damaging finding: hiring does not pay at this churn.**
- A hired seller producing 1.4 clients a month can only sustain about 21–25 clients at 5.5–6.5% monthly churn.
- At a realistic $600 fee that book contributes about $5.0k a month against about $6.1k of rep cost. Even on the analyst's own $750 and 5.5% it is a thin $8.9k against $6.7k.

**Other criticisms:**
- **The $750 fee is too high for this entrant.**
  - It equals WebFX's floor for clients spending $100–5,000 a month, and WebFX says the norm is 10–20% of ad spend (C).
  - Google recommends a minimum budget of 10 leads a week on its default bidding mode (A). At $60–130 per lead that is about $2.6–5.6k a month of spend, so $750 is 15–30% of it.
  - Corrected base: $600.
- **Churn.** LocaliQ's "95% budget retention" comes with a 7% net drop in customers (A); the period of that figure is not defined in the passages I read. AgencyAnalytics' long client lifetimes come from surviving agencies with mostly referred clients (B). Its "85% referrals" is the share of agencies citing referrals, not the share of new business. Corrected base churn: 6.5%.
- **Founder time is double-counted.** The analyst's own 25 delivery hours a month supports about 5 clients, not 9.
- **(a) Trust** is low here: a Google manager-account link, and no money flows through him. This is F05's real advantage.
- **(e) Automation.** Google now credits bad leads automatically, has merged its badges, and automates bidding and Search ad matching (A). Management shrinks toward one-time setup.
- **(d) Test timing.** Google verification takes 3–4 weeks after documents are submitted (A), plus extra technician checks for HVAC, plumbing and electrical. Renewal at $700+ by day 90 would rest on about 30 days of winter lead data, not the 45 days the plan requires.

**Corrected base.** Founder-only, about 5–9 clients at about $600: a $30–60k a year student job. The staffed base loses money in the model.

---

### F04: FAILS (as primary) (rank 4)

**Most damaging finding: on the analyst's own inputs, a hired account executive loses money.**
- Each executive's steady-state book is about 13 clients, contributing about $5.0k a month against about $9.1k of cost.
- With churn corrected to 10% the base case falls to about –$140k cumulative cash. A 30–90 day pilot cannot show closed instrument deals, and contracts are month-to-month.
- No named firm publishes per-meeting prices. Incumbents sell SDR seats, and SalesHive refuses per-meeting pricing because of disputes (C).

**Other criticisms:**
- **No local or real expertise edge.** Illinois has only 19 analytical-instrument establishments (A). His "science fluency" is that of an undergraduate. Many small instrument makers sell through distributors, a substitute the analyst did not examine.
- **(e) DIY and AI competition.** The DIY tool stack costs $100–400 a month. AI-SDR prices could not be verified (U).
- **Deliverability and law.** Delivery depends on high-volume cold email under Gmail's spam limits and CAN-SPAM, which has no B2B exception and fines of $53,088 per email (A).
- **(d) The $1,000 test.** "Continue" needs about 4x the base trajectory (2 clients against about 0.5). The free "proof" meetings blur the demand signal. The test never checks delivery by a hired SDR.

---

### F09: FAILS (as primary) (rank 3)

**Most damaging finding: the base case needs outside money.**
- On the analyst's own base it needs about $81k of outside cash (trough around month 85) and loses money after a market wage in year 3 (–$10.9k).
- Using the BLS janitor median wage of $17.71 an hour (A) instead of the assumed $16.50 deepens the trough to about –$150–196k.
- The brief says backing must never be what makes an unprofitable business viable, so this base fails that rule.

**Other criticisms:**
- **Churn.** The 2.5% a month has no source; I could not find any janitorial churn figure either. Local competition is visible (A, from the analyst's sources):
  - a federal Urbana site drew 14 bids and was won by a Miami firm;
  - the county has 40 janitorial employers plus 372 one-person firms;
  - RamClean already runs W-2 crews with GPS inspections.
- **Time.** Cleaner call-outs clash with a premed schedule. Supervising 15 sites does not fit a 15-hour week; I corrected founder capacity to about 10 sites.
- **(d) The $1,000 test.** The founder cleans the first account himself, which flatters the margin unless his hours are costed. There is no working-capital criterion, although cash is what breaks the base case.

---

### Cross-cutting findings
1. **Founder time is counted twice in all four models.** Each gives him 0.3–0.5 of a full-time seller plus his own delivery work. That is 20+ hours a week averaged over the year, which is effectively "premed in name only". Each base case should be presented as conditional on whether he stays premed.
2. **Every "continue" threshold is 2–6x above the model's own base-case trajectory.** So the base case lands in "pivot" every time, and no test can see churn, the variable that drives value in all four.
3. **(c) F01 and F05 are the same go-to-market.** They target the same roughly 200 Champaign County trades owners, and 8 named prospects appear in both lists. F01 dominates on retention (about 4x lower churn), on how useful capital is, and on exit path. F05 wins only on speed and trust. Run one, using F05-style free Google audits only as a door-opener.
4. **The model charges his market wage only on selling time, not on delivery hours.** "Profit after market wage" is therefore overstated in every year he delivers himself.

### Ranking
1. **F01:** the only item with low churn backed by primary evidence, where outside capital (including buying retiring practices at about 1x revenue) can improve returns. It also gives the best deal-flow toward later buying a trades business.
2. **F05:** the best 60–90 day cash test, but a founder wage.
3. **F09:** real demand with A-grade local prices, but cash-negative and hostile to a premed schedule.
4. **F04:** no edge, no evidenced price, and hiring destroys value.

Files are in `/home/user/sandbox/atlas-60m/research/red_team/RT1/`:
- `red_team.json`
- `input_corrections.json`
- `sources.jsonl` (RT1-S001 to RT1-S021)
