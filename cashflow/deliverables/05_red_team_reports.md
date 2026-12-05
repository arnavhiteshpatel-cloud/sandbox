# 05: Red-team reports

Four independent red teams re-checked the strongest leads from the 15 research teams and the follow-up discovery team. Each was told to try to reject. Their full reports:

| Team | Leads | Report |
|---|---|---|
| RT1 | Card buylist spread (C-03), other card games (C-05) | `redteam/RT1_mtg_buylist/report.txt` |
| RT2 | E-rate contract briefs (H-01, H-03), federal transcription (D-01), accounting migrations (D-02) | `redteam/RT2_procurement_data/report.txt` |
| RT3 | Plasma (N-01), paid user research (N-02), Sniffspot (O-01), Neighbor storage (O-02/N-22), car wraps (N-21/O-18) | `redteam/RT3_participation_assets/report.txt` |
| RT4 | Ten small add-on streams (G-01, K-01, A-01, I-01, K-02, L-04, K-03, E-11, M-04, J-06) | `redteam/RT4_small_streams/report.txt` |

Scores are out of 100: demand 25, acquisition 25, net profit 15, hours 15, capital and risk 10, time to revenue 5, durability 5.

- **p250** is the red team's subjective chance (ESTIMATED) of at least $250 a month in net profit before income tax at 12 months.
- **Net/month** shows conservative / base / optimistic at 12 months. It is an ESTIMATE, before income tax.

| ID | Verdict | Score | Net/month at 12 mo (c / b / o) | p250 | P(fail) | Hours/wk | Cash before revenue | Max loss | Decisive reason |
|---|---|---|---|---|---|---|---|---|---|
| N-01 | VALIDATE WITH A LOW-COST EXPERIMENT | 74 | $120 / $340 / $440 | 0.5 | 0.3 | 3.5 | $0 | $20 | Only mechanism with a waiting payer that alone clears $250/mo (twice weekly ~$340-400 pre-tax; first month $500-800 per OBSERVED CSL/Octapharma offers), but it is personal bodily participation contingent on health eligibility and a centre within ~20 min, an… |
| N-02 | VALIDATE WITH A LOW-COST EXPERIMENT | 60 | $25 / $120 / $300 | 0.12 | 0.45 | 1.0 | $0 | $0 | Rates are real (OBSERVED: $100/h modal professional, Respondent 5% fee, paid 7-10 business days) but income is selection-limited: User Interviews reports $60M lifetime paid to 6-7.6M registrants and Respondent a 5M+ panel, so it is a lumpy supplement (~$50-… |
| C-03 | VALIDATE WITH A LOW-COST EXPERIMENT | 55 | $0 / $90 / $300 | 0.15 | 0.6 | 2.5 | $400 | $150 | Spread, binding CK buyer and 4-day gap persistence are verified, but Mana Pool charges $1.35 per seller package (<$60) and profitable copies sit 1-4 per seller, so a realistic 30-40 card basket needs 13-19 sellers and nets ~$1.8/card falling to ~$0.8/card a… |
| G-01 | VALIDATE WITH A LOW-COST EXPERIMENT | 41 | $0 / $40 / $250 | 0.05 | 0.8 | 0.4 | $12 | $12 | Miter $1,000/sale, Foundation $100/demo and P4C $100/lead payouts CONFIRMED on primary pages and the converter exists, but converter traffic is unproven; this is a $0 add-on to E02, not a standalone stream |
| O-02 | PROMISING BUT REQUIRES ADDITIONAL EVIDENCE | 48 | $0 / $100 / $300 | 0.08 | 0.75 | 0.25 | $0 | $0 | Best $/hour if a renter appears and terms are confirmed (OBSERVED: 4.9%+$0.30 fee, $1M personal-liability Host Guarantee, Stripe payout 2-3 business days), but the owner's spare space is unknown and local prices/occupancy were unobservable (Cloudflare); cov… |
| N-22 | PROMISING BUT REQUIRES ADDITIONAL EVIDENCE | 48 | $0 / $100 / $300 | 0.08 | 0.75 | 0.25 | $0 | $0 | Duplicate of O-02 (Neighbor.com); see O-02. |
| O-01 | PROMISING BUT REQUIRES ADDITIONAL EVIDENCE | 47 | $0 / $175 / $550 | 0.1 | 0.8 | 1.5 | $0 | $50 | Entirely conditional on the owner already having a securely fenced ~0.25+ acre space with no HOA/lease/insurance bar, and local demand is unobserved (sniffspot.com 403); fees ~24.4%+$0.22 plus a $2.25+0.25% monthly payout fee, and host insurance terms confl… |
| K-01 | PROMISING BUT REQUIRES ADDITIONAL EVIDENCE | 37 | $0 / $150 / $450 | 0.15 | 0.7 | 1.0 | $0 | $10 | Fulfilment verified (WP Umbrella $2.19/site) and ~$74/site net at $79, but no evidence of any reachable buyer at >=$49/mo except the owner's undocumented warm network (Upwork pays $20/mo) |
| D-02 | REJECT | 38 | $0 / $80 / $450 | 0.1 | 0.8 | 2 | $60 | $60 | Only ~0.3 qualifying posts/week (2 of 16 migration posts in 6.5 weeks meet >=$300 fixed and <=15 proposals) across ~14 software pairs; buyers explicitly hire accountants/CPAs/ProAdvisors for reconciliation judgement; scripted conversion already sold by MMC … |
| D-01 | REJECT | 36 | $0 / $0 / $1000 | 0.08 | 0.88 | 4 | $100 | $100 | Only ~3-5 openly competed, non-court/non-medical/non-SDVOSB R603 RFQs per year on SAM.gov (team's own pass bar is 12); most dollars flow via IDIQ/GSA orders or sole source to incumbents; ASR-friendly open jobs draw up to 20 offers; HACI/CUI security duties … |
| H-01 | REJECT | 35 | $0 / $0 / $150 | 0.06 | 0.88 | 2 | $30 | $50 | Sole acquisition channel is harvesting provider emails from USAC Open Data, which USAC's privacy policy calls an unauthorized use; the intelligence itself is free (USAC trains providers to use it, free Connect K-12 contract-expiring tool, FFL daily 470 aler… |
| N-21 | REJECT | 33 | $0 / $50 / $150 | 0.02 | 0.85 | 0.1 | $0 | $0 | Owner cannot cause revenue: Carvertise pays $100/mo base only when an advertiser campaign targets their metro and it prefers rideshare/delivery drivers with 2015+ cars (team's '2009+, 30 mi/day' is out of date), and the category is the subject of repeated FTC… |
| O-18 | REJECT | 33 | $0 / $50 / $150 | 0.02 | 0.85 | 0.1 | $0 | $0 | Duplicate of N-21 (car-wrap advertising); see N-21. |
| A-01 | REJECT | 31 | $0 / $20 / $250 | 0.05 | 0.88 | 1.5 | $0 | $0 | Programme terms require a decision-maker contact or a connection (King Surplus explicit; Rasmus 'connect us'; MFO phone follow-up); a public WARN tip with no relationship is unlikely to be registered as new or paid |
| I-01 | REJECT | 27 | $-8 / $20 / $150 | 0.04 | 0.8 | 0.5 | $100 | $100 | The incumbent's >=10k downloads come from an app approved 2023-01-23, before paid apps existed (Aug 2024), so they are not purchase evidence; ~10 sauna clones were approved in Nov 2026; a $100/yr fee plus 15% leaves the base case near $0-40/mo |
| K-02 | REJECT | 27 | $0 / $25 / $100 | 0.02 | 0.85 | 0.5 | $20 | $20 | Seasonal, with a ceiling of ~$100/mo averaged even in the team's base case; zero buyer demand observed; IRS-confirmed $2,000 threshold shrinks the market; TIN/PII liability |
| L-04 | REJECT | 22 | $0 / $0 / $250 | 0.04 | 0.92 | 2.5 | $30 | $30 | No published rep-commission terms; incumbents already market directly to municipalities via associations (NUR flyer); cold outreach to public officials; first payout 4-9+ months via the auditor's unauditable reporting |
| K-03 | REJECT | 20 | $0 / $20 / $100 | 0.02 | 0.9 | 1.5 | $15 | $15 | ~$20 tickets, ~1-2 Upwork jobs per fortnight, per-state credential and penalty risk; $250/mo needs ~40 seller-state returns a quarter |
| E-11 | REJECT | 20 | $0 / $15 / $100 | 0.03 | 0.88 | 2.0 | $0 | $0 | Same mechanism as prior #36: new Fiverr seller vs leaders with 600-900 reviews, free chatbot restoration substitutes, buyer distrust of AI faces; no reachable-buyer evidence |
| H-03 | REJECT | 18 | $0 / $0 / $100 | 0.02 | 0.95 | 0.5 | $0 | $20 | Category 2 is one-time equipment purchasing so there is no expiring contract or price-to-beat; team's FRN counts double-count Original+Current versions (~2x); C2 budgets are already a free USAC tool; contingent on H-01, which fails. |
| M-04 | REJECT | 17 | $0 / $0 / $60 | 0.01 | 0.95 | 2.5 | $230 | $300 | Existing eBay gasket stores already list True-compatible made-to-order gaskets at $39.95-49.95 (one shows 3.6K sold); at $45 the reseller net is about -$1/order after eBay fees, fabricator cost, shipping and remakes |
| J-06 | REJECT | 14 | $0 / $0 / $150 | 0.02 | 0.93 | 3.0 | $50 | $50 | No acquisition route for a non-credentialed seller against certified safety consultants; ~40 h setup tracking proprietary ISN/Avetta protocols; refund and liability risk if RAVS review fails |
| C-05 | REJECT | 12 | $0 / $0 / $0 | 0.01 | 0.97 | 0 | $0 | $0 | No permitted machine-readable buylist + ask feed pair exists outside MTG: TCGplayer buylist closed 2024-07-17, Card Kingdom has no Pokemon buylist (collections by email approval only), Mana Pool is MTG-only; remaining store buylists are capped JS apps requi… |

## Corrections the red teams forced

- **Card buylist (C-03), cut from about $110–225 a month to about $95 a month after tax at about 2.3 h/week, roughly $13 an hour before tax:**
  - Mana Pool charges $1.35 per seller package, not about $0.30 a card.
  - Card Kingdom pays 80% for EX non-foils and 75% for EX foils, not 85%.
  - The singles price export does not specify language (found by W2).
  - 56% of gaps close because Card Kingdom cuts its price.
  - The scanner was rebuilt on the language-specific feed with these costs. The 2026-12-05 snapshot yields 30 qualifying printings, 15 of them at $1.60 a card or more.
- **E-rate briefs (H-01):**
  - The research team's bid counts were double-counted.
  - USAC's Open Data privacy policy bars harvesting emails for bulk mailing. That removes the only acquisition channel.
- **Federal transcription (D-01):**
  - Most awards are orders under existing vehicles, or were not competed.
  - About 3–5 suitable open notices a year, against a needed 12.
- **Plasma (N-01):** confirmed as the only lead that clears $250 a month on its own. It is personal time and depends on health and a nearby centre.

## A breach of site terms during red-teaming, and what was done

- **What happened.** RT1 fetched 409 Mana Pool card pages to measure seller depth. Mana Pool's robots.txt allows those pages, but its Terms forbid automated crawling or scraping without consent.
- **What was removed.**
  - The cached pages were deleted.
  - The derived table and the fetching and parsing scripts were removed from the repository. An earlier commit on this private branch still holds them.
- **What is no longer used.** The findings that rested on them (seller depth, how many top candidates are really buyable, cards per seller) are marked unusable for decisions.
- **What the scanner does instead.** It uses only Mana Pool's published price feeds.
