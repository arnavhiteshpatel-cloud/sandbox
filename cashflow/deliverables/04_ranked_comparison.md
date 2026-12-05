# 04: Ranked comparison

The 382 opportunities from 15 research teams and three follow-up waves were screened down to 29 red-teamed leads. This ranks every lead that survived review. The full list is in `02_master_opportunity_database` (sortable by score, which is a numeric column). Rejections, each with its reason, are in 12.

**Ranking rule.** Leads available to anyone come first, ordered by red-team score. Score is out of 100: demand 25, acquisition 25, profit 15, hours 15, capital and risk 10, speed 5, durability 5. Conditional leads come next; they apply only if you have the asset or meet the eligibility. "c / b / o" is the red team's conservative / base / optimistic monthly net at 12 months, before tax (ESTIMATED).

## A. Available to most owners

| Rank | ID | What | Verdict | Score | Net/month c / b / o | h/wk | P(≥$250) alone, 12 mo | Up-front cash | Max loss | Role |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | N-01 | Plasma donation at a commercial centre | VALIDATE | 74 | $120 / $340 / $440 | 3.5 | 0.50 | $0 | $20 | **Core stream** |
| 2 | N-02 | Paid user-research studies (Respondent, User Interviews) | VALIDATE | 60 | $25 / $120 / $300 | 1.0 | 0.12 | $0 | $0 | **Supplement** |
| 3 | C-03 | Card Kingdom buylist vs Mana Pool asks (with W2-01) | VALIDATE, Stage A only | 55 | $0 / $90 / $300 | 2.5 | 0.15 | $400 (Stage B) | $150 | Free 14-day test; expected to fail |
| 4 | G-01 | Disclosed payroll-vendor referral panel on the free eCPR converter | VALIDATE ($0 add-on) | 41 | $0 / $40 / $250 | 0.4 | 0.05 | $12 | $12 | Optional add-on |
| 5 | K-01 | WordPress care plans sold only to people you know | PROMISING | 37 | $0 / $150 / $450 | 1.0 | 0.15 | $0 | $10 | Only with 10+ warm contacts |

## B. Conditional: only if you have the asset or meet the eligibility

| Rank | ID | What | Condition | Verdict | Score | Net/month c / b / o | h/wk | P(≥$250) alone, 12 mo | Up-front cash | Max loss |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | W3b-05 | Lodger in a spare bedroom | Own the home or have written landlord consent; spare room; insurer OK; willing to share | VALIDATE | 64 | $250 / $520 / $950 | 0.5 | 0.65 | $300 | about $6,000 |
| 2 | W3a-01 | Sperm donation at a commercial bank | Male, about 18–39, within 30 min of a bank, meets its education bar; under 4% of applicants are accepted | VALIDATE | 55 | $0 / $650 / $1,400 | 2.0 | 0.15 | $0 | $0 |
| 3 | O-02 | Rent garage, storage or parking on Neighbor | Spare space; lease or HOA allows | PROMISING | 48 | $0 / $100 / $300 | 0.25 | 0.08 | $0 | $0 |
| 4 | O-01 | Private dog-park hours on Sniffspot | Securely fenced yard of about 0.25 acre+ | PROMISING | 47 | $0 / $175 / $550 | 1.5 | 0.10 | $0 | $50 |
| 5 | W3a-09 | Stool donation | Lives or works within about 10 min of a recruiting programme (Twin Cities) | PROMISING (not red-teamed) | 45 | not modelled | — | — | $0 | $0 |
| 6 | W3b-03 | Monthly parking spot (SpotHero seller) | Spare off-street spot in a dense core; same spot as O-02 | PROMISING | 40 | $0 / $100 / $190 | 0.1 | 0.03 | $0 | $200 |

## C. Best combinations within 5 hours a week (after a 25% tax set-aside)

From `06_financial_models` (Monte Carlo over the red teams' estimates):

| Plan | Who it's for | h/wk | P(≥$250) at 90 d | P(≥$250) at 12 mo | Median at 12 mo |
|---|---|---|---|---|---|
| Plasma + user research + lodger | Has a rentable spare room | 5.0 | 0.75 | 0.86 | $577 |
| Plasma + lodger | Has a rentable spare room | 4.0 | 0.75 | 0.80 | $523 |
| Plasma + user research + Neighbor storage | Has spare space | 4.8 | 0.55 | 0.52 | $256 |
| **Plasma + user research** | **Anyone near a plasma centre** | **4.5** | **0.52** | **0.46** | **$238** |
| Plasma alone | Anyone near a centre | 3.5 | 0.35 | 0.25 | $197 |
| Best without plasma | No centre or not eligible | 3.8 | 0.10 | 0.26 | $145 |

## How the leading ideas compare on the brief's criteria

| Criterion | Plasma | User research | Card buylist | Lodger (conditional) |
|---|---|---|---|---|
| Hours a week | 3.5 (over the 3 h ideal, within 5 h) | 1.0 | 2.5 | 0.5 |
| Start-up cost | $0 | $0 | $0 test; about $350 basket | about $300 |
| First revenue | Day 1–3 | Weeks 2–6 | Day 30–45 after Stage B | Day 30–60 |
| Runs without Claude | Yes | Yes | Yes (scanner is stdlib Python) | Yes |
| Acquisition | None needed: the payer is waiting | Applications, with high rejection | None needed on the sell side; the buy side is the limit | Listing; renters come to you |
| Main risk | Health deferral, pay cuts | Few studies match | Spread too thin; platform limits | Bad lodger; tenant law |
| Evidence | OBSERVED offers; VERIFIED federal rule | OBSERVED rates | VERIFIED feeds | OBSERVED asking rents |

## Why the software ideas rank low

The mission favoured deterministic software, and three products were built and tested: the buylist scanner, the eCPR converter referral panel, and the ledger. The ideas that needed software to *earn* money all failed on the same point: **no reliable, permitted way to reach paying buyers within 5 hours a week.** The red teams found that:
- marketplaces were crowded (Garmin, Canva, JetBrains);
- the only channel was barred (USAC email harvesting);
- buyers wanted a credentialed professional (accounting migrations);
- or the spread was eaten by fees (card buylist).

The software that survives is support software: the ledger, which keeps score and enforces the stop rules; the scanner, which runs a free test; and the converter, a free tool with a disclosed referral option.
