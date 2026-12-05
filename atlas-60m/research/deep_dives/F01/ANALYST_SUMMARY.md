# F01 deep-dive analyst summary

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## F01 deep dive: trades-focused bookkeeping, payroll-admin and tax firm (T23-001)

**Verdict versus the team: WEAKENED.** The business is legal, cheap to test and recurring, but the team's year-3 owner income was overstated. The blind scorers' estimate of about $60–70k is right.

**Files written** to `/home/user/sandbox/atlas-60m/research/deep_dives/F01/`:
- `deep_dive.json`: all schema keys and all 28 answers. It renders through `tools/render_deep_dive.py` to about 7,700 words; the test render is at `/tmp/claude-0/s/532916807590/scratchpad/F01_render_test.md`.
- `model_spec.json`: all required parameters with pessimistic/base/optimistic values. It builds cleanly with `tools/build_model.py`.
- `sources.jsonl`: 38 sources, ids F01-S001 to F01-S038.
- `prospects.csv`: 46 real organisations. That is 43 trades and home-service firms in Champaign County and Bloomington-Normal, plus 3 supply houses as referral channels. All came from OpenStreetMap, and websites were spot-checked on 2026-12-05.

### Why it is weakened
1. **Year-3 owner income.**
   - The team's $140k base implies about 115 clients by year 3. A 15-hour-a-week premed student cannot sell or supervise that many.
   - My model uses an explicit funnel: founder at 0.3 of a full-time seller in year 1 and 0.5 after that, 2.5 new clients per full-time seller per month, 1.5% monthly churn, $500 blended price, and half-time bookkeepers at $2,500 a month each serving about 11 clients.
   - Result: about **31 active clients, $178k revenue and ~$65k SDE in year 3**. After charging a market wage for his part-time role, that is about $35k. Most of the "profit" is his own wage.
   - Year 5 is about $125k SDE on 77 clients; year 10 about $527k on 195, and that assumes he eventually goes full-time.
   - In the pessimistic case it loses money every year and should be killed.
2. **AI is pushing prices down at the low end.**
   - Pilot Essentials is $99 a month, with AI doing the categorising, reconciling and monthly close (C).
   - 1-800Accountant says AI automates 25% of a return (C).
   - Plain bookkeeping is becoming a commodity. Only the trade-specific bundle (job costing, payroll and tax) holds a $400–700 monthly price.
3. **Tax season clashes with premed.** January to April is the best selling window and the busiest delivery period. It is also exam and MCAT season, and the Enrolled Agent exam cannot be taken in March or April.

### What was confirmed or strengthened
- **Regulation is easy:**
  - Bookkeeping and tax preparation are open to non-CPAs in Illinois. Only audit-type work is reserved, and he must never use the "CPA" or "public accountant" titles (A). I could not re-fetch the Illinois statute (ilga.gov was down; FindLaw and Justia returned 403), so this rests on the team's citation.
  - The IRS preparer number (PTIN) needs age 18 and costs $18.75 (A, re-verified).
  - The Enrolled Agent exam is $317 per part plus a $140 enrolment fee, with no stated age requirement (A).
  - Tax and accounting firms must have a written data-security plan under the FTC Safeguards Rule, "regardless of size" (A, IRS Pub 5708).
  - Payroll liability stays with the employer. The design is to run payroll on the client's own account so the firm never holds client money; this avoids personal liability for unpaid payroll taxes (A, IRS; 26 USC 6672).
- **Competitor prices re-verified:**
  - Bench: $199 / $399 / $649 (with tax) / $699 / $999+ per month.
  - Bookkeeper360: bookkeeping from $400 a month, payroll from $200, business returns from $1,200.
  - 1-800Accountant: $209 / $299 / $469 per month, billed annually.
  - Hiline: from $499 a month.
  - A contractor-bookkeeping lead-generation site quotes $400–1,500 a month for small contractors (D).
- **Bench's collapse confirmed:**
  - It shut down without notice on 2024-12-27, defaulted on more than $65M of debt and filed for bankruptcy in Canada in January 2025.
  - It resumed under Employer.com in January 2025.
  - Trustpilot shows 14% one-star reviews. Recent complaints cover tax errors and billing after cancellation; one is from an HVAC company (D).
  - This gives a local, accountable firm a real selling point.

### The 5 numbers that matter most
1. **Local market:** Champaign County has 218 specialty-trade establishments (NAICS 238), 99 of them with 5+ employees. Across trades and home-service sectors there are about 212 firms with 5–49 employees, and about 700 across 10 surrounding counties (A, Census 2023). Locally this caps revenue at roughly $0.4M a year; growth needs the region, remote selling or acquisitions.
2. **Price:** $450–650 a month for bookkeeping plus payroll, a $500–1,500 catch-up project, and $1,500–2,500 for the annual return. The model uses a $500 monthly blend (C/E).
3. **Contribution per client:** about $193 a month (roughly 39%) after bookkeeper labour, tools and overhead. About 30 clients give $5k a month owner profit and 55–60 give $10k (E).
4. **Exit value:** small practices sell for about 1x annual gross revenue by rule of thumb (C, Poe Group). Buyers often use 10–25% down with SBA or 2–5 year seller notes (C, Accounting Practice Sales). PE platforms are said to pay 3–5x EBITDA for firms under $5M revenue (D, snippet only).
5. **Client failure:** only about 56% of new construction establishments survive 5 years (A, BLS). That drives churn, modelled at 1.5% a month in the base case.

Other inputs: professional liability insurance averages $83 a month in Illinois (C), lower than the team's $1–3k a year. The bookkeeper median wage of $24.36 an hour (BLS) could not be re-fetched because BLS blocked access and the API limit was hit, so it is kept with a flag.

### The $1,000 test
Spend about $874 and keep $126 in reserve:

| Item | Cost |
|---|---|
| PTIN | $18.75 |
| Liability insurance, first 3 months (bought only once a first engagement letter is signed) | $250 |
| Domain and email | $55 |
| Contract EA/CPA reviewer, about 3 hours | $300 |
| 150 printed one-page offers / mailers | $150 |
| Mileage and coffee for visits | $100 |

No LLC, logo or website until someone has paid.

- **Plan:** pick residential HVAC, plumbing and electrical firms with 3–30 employees. Use `prospects.csv` as the starting list. Each week: 40 calls, 15 shop visits and 3 early mornings at supply-house counters. Within the first month, ask 5 local accounting firms whether they turn away monthly bookkeeping clients (a referral test).
- **Month 1 target:** 150 real conversations, 10 discovery meetings and 2 paid catch-ups with deposits.
- **Continue at day 90 only if all hold:** at least 5 retainers at $350+ a month, at least $2,500 cash collected, no more than 6 hours of work per client per month, and zero missed deadlines.
- **Pivot** (catch-up projects only, subcontract bookkeeping for CPA firms, or one trade sold remotely statewide) if he gets 2–4 retainers, $250–350 prices, or 6–10 hours per client.
- **Kill** if he has at most 1 paying client after 150 conversations, prices below $250, more than 10 hours per client, or misses a client deadline because of coursework.

### Is it worth backing?
- **Smallest credible demonstration:** about 12 months with 25+ retainers averaging $450+, churn under 1.5% a month, delivery done by hired bookkeepers rather than the founder, at least 30% of new clients from referrals, and at least $4k a month SDE.
- **What capital does at each level:**
  - $10k (bookkeeper hired ahead of demand, plus Enrolled Agent fees): accelerates, about +$12k EBITDA a year, once he has at least 10 clients.
  - $50–100k (buying a small retiring practice at about 1x revenue): accelerates, about +$18k to +$35k a year, once he is an Enrolled Agent with 30–50+ clients.
  - $500k, $1M and $5M+: not useful yet; that needs a full-time founder and one acquisition already integrated.
- Money put in before the demonstration only subsidises idle bookkeepers. It does not fix the real bottleneck, which is the founder's selling time.

### Ceiling and route to a larger enterprise
- **Organic ceiling:** 150–250 clients, $1–1.5M revenue and $350–550k SDE by about year 8–10, and only if he goes full-time.
- **With acquisitions:** a buy-and-build of retiring practices could reach $5–10M revenue and $1–2M EBITDA, worth roughly $5–15M. That is still not $60M.
- **The more plausible $60M route:** use the firm as training ground and deal flow, then buy and roll up one of the trades businesses it serves (search-fund style, with SBA and seller debt). Many of these owner-operators lack successors, and the bookkeeping relationship gives unusual financial visibility.

### Biggest risk
He cannot sell enough in 15 hours a week and stalls at 5–10 clients. The January–April crunch makes this worse. Close behind: a 19-year-old asking for bank and payroll access at a 20-person firm faces a trust barrier, and $99–300 AI or offshore offers keep eroding plain bookkeeping prices.

### What would make this wrong
- **Better than modelled** if trades owners sign $500+ retainers at more than 10% of meetings, if he leaves premed by year 2 (base then moves toward optimistic, about 100 clients by year 3), or if local CPA firms hand over bookkeeping clients in bulk.
- **Worse than modelled** if owners will not grant a student payroll and bank access, or if AI tiers become "good enough" for contractors with 3–30 employees.

### Gaps (labelled U or E in the files)
- Local CPA firm prices: none are published.
- Gusto and QuickBooks Payroll prices, H&R Block / Block Advisors pages and tax software prices: pages blocked or not checked.
- Illinois LLC fee: ilsos.gov unreachable.
- Statute text not re-fetched: the Illinois statute and 26 USC 7216 (rules on using tax-return information).
- Enrolled Agent exam pass rates.
- Real client churn and hours per client: modelled estimates, to be replaced with data from the $1k test.
- The census API needed a key, so I used the bulk Census files instead (no gap).
