# 06: Financial models

All figures are **net profit**: after platform fees, refunds, shipping, sales tax on purchases, expected losses and cash at risk. Unless a line says "after tax", they are **before income tax**. Every input is a red team's subjective ESTIMATE, built on the OBSERVED and VERIFIED prices cited in 05. The model only combines those estimates; it can't make them more certain than they are.

- **Model:** `software/models/portfolio_sim.py`, a Monte Carlo of 20,000 runs with seed 7, so results are reproducible.
- **Inputs:** `software/models/streams_finalists.json` and `streams_if_eligible.json`.
- **Outputs:** `06_financial_models/portfolio_*.{txt,json}`.
- **To re-run with your own numbers:** see 09, section 4.

## How the model works

For each stream and each horizon (30, 60, 90, 180, 365 days), each run does this:
1. Draw whether the stream **works**, with probability p_work = 1 − the red team's P(fail).
2. If it works, draw a monthly net from a triangle (conservative / base / optimistic) for that horizon.
3. If it fails, book a one-time loss between $0 and the red team's maximum loss in the month the stream would be stopped, and $0 in every other month.
4. Add up the streams in a portfolio. Apply a 25% tax set-aside to positive totals in the "after tax" files.

**Correlated risk.** Sniffspot (O-01) and Neighbor storage (O-02) share one shock: about a 30% chance you have no suitable property, which kills both at once.

The model does not capture these correlations; read the results with them in mind:
- **Your health** drives plasma, sperm donation and stool donation together. One illness or medication can defer all of them at once. The top portfolios contain only one of these, so the effect on them is small.
- **Owning a home** makes the lodger, Sniffspot and Neighbor options more likely together. The model treats the lodger as independent, which slightly understates portfolios that combine them.
- **Industry-wide pay cuts:** plasma operators tend to cut bonuses together when supply is high, and research-panel volume falls with tech hiring. These sit inside each stream's own range.

**Tax.** Pay from plasma centres, research studies, lodgers and donations is generally taxable. 25% is a placeholder for federal plus state set-aside, not advice. Your real rate may be lower, especially if your other income is modest. The ledger sets the money aside year to date.

## Single streams (red-team inputs)

| Stream | Verdict | h/week | Net/month at 12 mo, c / b / o | P(fail) | Cash before revenue | Max loss | About $/hour (base) | Break-even |
|---|---|---|---|---|---|---|---|---|
| N-01 Plasma | VALIDATE | 3.5 | $120 / $340 / $440 | 0.30 | $0 | $20 | about $22 | first visit (CAC $0) |
| N-02 Paid user research | VALIDATE (supplement) | 1.0 | $25 / $120 / $300 | 0.45 | $0 | $0 | about $28 | first paid study |
| C-03 Card buylist | VALIDATE (Stage A only) | 2.5 | $0 / $90 / $300 | 0.60 | $400 | $150 | about $8 | first CK payout, about day 30–45 |
| G-01 Payroll referrals | VALIDATE ($0 add-on) | 0.4 | $0 / $40 / $250 | 0.80 | $12 | $12 | about $23 | first vendor payout, months away |
| K-01 WordPress care | PROMISING | 1.0 | $0 / $150 / $450 | 0.70 | $0 | $10 | about $35 | first client month |
| O-01 Sniffspot | PROMISING, conditional | 1.5 | $0 / $175 / $550 | 0.80 | $0 | $50 | about $27 | first booking |
| O-02 Neighbor storage | PROMISING, conditional | 0.25 | $0 / $100 / $300 | 0.75 | $0 | $0 | about $90 (asset return) | first renter |
| W3b-05 Lodger | VALIDATE, conditional | 0.5 | $250 / $520 / $950 | 0.25 | $300 | $300 if no lodger is found; up to $6,000 if one must be removed | asset return, not labour | first month's rent, about day 30–60 |
| W3a-01 Sperm donation | VALIDATE, conditional | 2.0 | $0 / $650 / $1,400 if accepted | 0.80 | $0 | $0 | about $75 if accepted | first paid donation, about day 60–100 |

$/hour = base net ÷ (hours a week × 4.33), before tax. Customer acquisition cost (CAC) is $0 cash for every stream above. The real acquisition costs are time and rejection rates, set out in 07.

## Probability of reaching the target (from the model)

### Before income tax: `portfolio_pretax.txt`

| Option | h/week | P(≥$250) at 30 d | at 90 d | at 365 d | P(≥$500) at 365 d | Median at 365 d |
|---|---|---|---|---|---|---|
| Plasma alone | 3.5 | 0.70 | 0.62 | 0.53 | 0.00 | $263 |
| Plasma + user research | 4.5 | 0.70 | 0.67 | 0.63 | 0.11 | $317 |
| Plasma + user research + Neighbor storage | 4.8 | 0.70 | 0.69 | 0.67 | 0.18 | $341 |
| Best portfolio without plasma (research + card buylist + WordPress + Neighbor) | 4.8 | 0.00 | 0.27 | 0.40 | 0.08 | $207 |

### After a 25% tax set-aside: `portfolio_after_tax25.txt`

| Option | h/week | P(≥$250) at 30 d | at 90 d | at 365 d | P(≥$200) at 365 d | Median at 365 d |
|---|---|---|---|---|---|---|
| Plasma alone | 3.5 | 0.67 | 0.35 | 0.25 | 0.49 | $197 |
| Plasma + user research | 4.5 | 0.68 | 0.52 | 0.46 | 0.60 | $238 |
| Plasma + user research + Neighbor storage | 4.8 | 0.68 | 0.55 | 0.52 | 0.64 | $256 |
| Best without plasma (research + WordPress + Sniffspot + Neighbor) | 3.8 | 0.00 | 0.10 | 0.26 | 0.35 | $145 |

At 60 and 180 days, plasma + user research after tax is 0.52 and 0.50. P(≥$1,000) is 0.00 for every portfolio without the conditional streams.

### Only if eligible (spare room, or donor eligibility), after tax: `portfolio_if_eligible_after_tax25.txt`

| Option | h/week | P(≥$250) at 30 d | at 90 d | at 365 d | P(≥$500) at 365 d | Median at 365 d |
|---|---|---|---|---|---|---|
| Lodger alone | 0.5 | 0.08 | 0.72 | 0.73 | 0.20 | $376 |
| Plasma + lodger | 4.0 | 0.72 | 0.81 | 0.81 | 0.54 | $527 |
| Plasma + user research + lodger | 5.0 | 0.74 | 0.85 | 0.86 | 0.61 | $579 |
| Lodger + user research | 1.5 | 0.15 | 0.72 | 0.74 | 0.34 | $429 |
| Sperm donation alone | 2.0 | 0.00 | 0.17 | 0.18 | 0.10 | $0 |

- **How the lodger's risk is modelled.** If no suitable lodger is found (25%), up to the $300 spent preparing the room is lost. If one is found, there is a 5% chance in the first year that they stop paying and must be removed, costing up to RT5's $6,000. That 5% is a coordinator ESTIMATE, not a red-team figure; the probabilities above barely move with it, but the averages do. The insurer answer, state-law check, screening and deposit exist to keep that tail small.
- Sperm donation's median is $0 because about 4 out of 5 eligible applicants aren't accepted. If you are accepted, it is worth $600–650 a month.

## What the numbers say

1. **Only plasma reaches $250 on its own, and only before tax or in the first months.** New-donor bonuses make month 1 worth $500–800. After that, returning-donor pay of about $45–65 a visit gives about $340 a month before tax: roughly $255 after a 25% set-aside, right on the line.
2. **Plasma + paid user research is the best unconditional plan.** About a 46–52% chance of ≥$250 after tax at 12 months, and about 60–64% of ≥$200, within 4.5–4.8 h a week. It is a coin flip, not a sure thing.
3. **Without plasma, nothing unconditional reaches $250 reliably.** The best is about 26% after tax. The software-led ideas (card buylist, referral panel, care plans) each add $40–150 in the base case.
4. **A spare room changes the answer.** If you have one and may rent it, the lodger alone is about a 73% chance of ≥$250 after tax for about 0.5 h a week. Paired with plasma it is about 81%. It carries a large tail risk (removing a non-paying lodger), which the up-front checks are meant to contain.
5. **Nothing here pays a $200 subscription without your own time or assets.** The streams that survived are labour (plasma, studies, donation) or asset rental (room, space). Every "build software and sell it" idea failed on acquisition (see 12).

## Cash needs

- **Unconditional plan (plasma + research):** $0 up front. The first plasma pay arrives on the day of the first visit, on a prepaid card.
- **Card buylist Stage B (only if Stage A passes):** about $350 at checkout, maximum loss about $150, returned about 30–45 days later.
- **Lodger:** about $300 before first rent (cleaning, lock, a background check, an insurance rider if needed). The deposit covers part of the tail risk.
- **Working capital of $500–2,000 is not needed** for any recommended stream.
