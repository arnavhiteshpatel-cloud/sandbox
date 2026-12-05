# RT3 Red Team: Category B finalists (Atlas+software, procurement reseller, micro-SaaS buy)
Retrieved 2026-12-05. Labels: obs, 3p, est, unk. No web searches. I ran our DB and tools and fetched eCFR (DFARS 204.7503, 252.204-7021, 252.246-7008; 32 CFR 170.3; 13 CFR 121.406). Not verified: FCC DNC text, actual broker payouts, rep productivity, DIBBS margins, SaaS decay rates.

## Verdicts
| # | Finalist | Verdict |
|---|---|---|
| 1 | Atlas brokerage + software | **BUILD AND LAUNCH**, dealer/vendor-led. The signal engine stays internal tooling and is tested as a 90-day side experiment, not as the acquisition engine. Start-up trucking leads are excluded. |
| 2 | DIBBS/SAM procurement reseller | **REJECT** for now. Below-target returns, a working-capital drag, and compliance tail risk. It competes with Atlas for the owner's time. |
| 3 | $25–100k micro-SaaS buy | **REJECT** as Category B. In practice it is a small Category A yield asset, capped at about $15–25k/yr per $50k. |

## 1. Atlas + signal engine + Workbench
**What the engine actually produces (obs, our signals.db, signals dated 2026-11-05 to 12-04, 6 states):**
- Equipment-finance tiers: A = 0, B = 19, C = 250.
- B/C mix: 114 "new private fleet", 94 start-up carriers or pending authorities, 36 large-permit contractors, 15 heavy-NAICS federal awards, about 10 license/build-out leads.
- **The fleet_growth rule (base 45, the strongest existing-business signal) has produced 0 signals.** That signal type does not appear in `status`.

**Attacks:**
- **"New" private fleets are partly re-registrations.** #430 LAUNCHPAD ACADEMY IL (dba "160 Driving Academy", 102 trucks) is an existing CDL school. A sister LLC was added the same day at the same address (obs, raw records). That is a corporate restructuring, not new demand.
- **USDOT registration usually follows the truck purchase.** That makes the signal lagging for that truck (est, regulatory logic; 49 CFR 390.19 not fetched).
- **Federal-award leads are mostly established contractors with bank lines.** Examples: VA awards of $3.6–26.7M, often performed out of state (obs). These buyers are not typical broker clients (est).
- **Start-up truckers are weak paper.** Of 1,167 new carriers, 62% have one truck and 63% use gmail addresses (obs, RT2). In funders.csv, start-up trucking is restricted:
  - CHB: real estate for start-up power units, $100K net worth, GPS, 625 FICO, 3 months of bank statements.
  - Dakota: 25% down or extra collateral.
  - Quality: needs experience and reserves.
  - Maxim: the realistic home (no minimum FICO, risk-based down payment).

  So these deals need 15–40% down (est) and are contested by many lead vendors (RT2).
- **Channel economics (est).** About 160 actionable leads/month (private fleets, big-permit contractors, heavy-NAICS awards). Funnel: 30% reached × 10% in-market × 50% apply × 55% funded gives **about 1.2 funded deals/month** (range 0.3–3). That takes about 27 h/month of manual work. Implied CAC is about $1,100–4,500 per funded deal, against $300–800 via dealers (est, Team L). **Signals supplement the dealer channel; they cannot replace it.**
- **Compliance.** Email works under CAN-SPAM opt-out rules (up to $53,088 per email, obs). Cell numbers must be hand-dialed (TCPA, obs). Sole proprietors' cells likely need a DNC scrub (est). MO broker registration plus $10K bond (obs); possible CA licence in 2028 (3p).
- **Which leads a broker would act on:**
  - Private-fleet registrants with 3+ units at an established firm (verify time in business on SOS).
  - Fleet growth, once the rule is fixed.
  - Contractors on permits of $250K or more.
  - Heavy-NAICS small awards under $2M to firms 2+ years old.

  Ignore pending authorities, single-truck carriers and Chicago licenses (startups, small tickets, captive and POS competition).

**5-year P&L (EBITDA = owner income before tax; est).** Revenue per deal is $3.0k (cons $2.5k, opt $3.5k), from 4–6 points on $40–75K (Team L, est). Reps are 1099 at 40% payout and productive after 6 months at 2.5/4/5 deals/month (cons/base/opt). Half of reps fail. One processor ($55k) per 35 deals/month.

| Year | Base deals | Base revenue | Conservative | Base | Optimistic |
|---|---|---|---|---|---|
| Y1 | 24 (solo) | $72k | −$5k | $37k | $90k |
| Y2 | 60 (+1 rep) | $180k | $25k | $81k | $180k |
| Y3 | 150 (3 reps) | $465k | $60k | $198k | $350k |
| Y4 | 230 (5 reps) | $736k | $90k | $246k | $550k |
| Y5 | 320 (7 reps) | $1.06M | $120k | **$321k** | $800k |

- **$300–400k is reached in Y5 in the base case, Y3 in the optimistic case, and never in the conservative case.**
- $1–3M EBITDA needs 1,000–2,500+ deals/year (25–60 productive reps) or own-paper/discounting with a credit facility. That is not credible within 5 years on this capital (est).

**Sensitivity:**
1. Rep productivity: 2.5 vs 4 deals/month cuts Y5 by about $200k.
2. Net revenue per deal: ±$1k moves Y5 by about ±$190k.
3. Dealer-channel activation, i.e. funded deals per active dealer (Team L's 0.1–0.3/month is unvalidated).

**Hiring plan:**
- Y1: solo; part-time processor or VA from about month 9.
- Y2: one experienced rep who brings funder relationships.
- Y3: two or three more reps and a full-time processor.
- Y5: a sales manager at 6+ reps.

**Max realistic loss:** $40–75k out of pocket (tools, legal and registration, travel, rep draws), plus forgone salary. There is no credit risk; commission clawbacks on early defaults are minor (est).

## 2. Procurement reseller
**Attacks:**
- **The comparables are not micro-purchase shops.**
  - GovParts: its top 100 awards total $13.03M of $19.08M FY26 (68%), median $86k, smallest $44k. The other 1,351 actions average about $4.5k (obs, computed from raw).
  - Hoosier: top 100 = $15.55M of $18.0M, median $93.5k. Items include "PIN,TRACK,MOLDED" and "ADAPTER,25 MM" (obs).
  - So the money sits in larger mil-spec awards that likely need approved-source or traceability capability (est).
- **CMMC applies exactly where the money is.** 32 CFR 170.3(c) applies CMMC to DoD contracts **above the micro-purchase threshold** where FCI/CUI is handled, except COTS-only buys (obs). DFARS 252.204-7021 is dated NOV 2025 (obs). Phases begin at the DFARS rule's effective date and repeat yearly: Phase 1 from about Nov 2025 (self-assessment L1/L2), Phase 2 about Nov 2026, i.e. now in effect (L2 C3PAO), Phase 3 about Nov 2027 (dates inferred from the clause date, est). Drawings for build-to-print parts are typically CUI (est). Contracting officers must check SPRS before award (204.7503(b), obs).
- **Counterfeit-part rules.** 252.246-7008 requires buying electronic parts from authorized suppliers or carrying traceability (obs). Buy American/TAA certifications create False Claims Act exposure, with treble damages (est; uncapped tail).
- **The nonmanufacturer-rule waiver is real** for $15k–$350k set-asides (13 CFR 121.406(c), obs). But most DLA micro-awards in the sample had no set-aside (obs: 41 of 50 sampled GovParts/Hoosier ≤$15k awards had "NO SET ASIDE").
- **Competition and margin:** median 3–4 offers (obs), and 10 of 40 sampled small awards went sole source to OEMs (obs). Margin and win rate are pure estimates (12–18% and 3–8%, Team D). DIBBS blocks automated clients (obs), and quoting tools already exist (DIBBSFlow $299–499/mo 3p; HigherGov $500–2,500/yr obs). **Our SAM/USAspending pipeline gives no edge.** The edge is supplier pricing and approved-source access.
- **Working capital (est).** At $5M revenue with a 45-day pay-to-collect gap you need roughly $300–600k, which means a bank line and a personal guarantee.

**5-year P&L (EBITDA; est).** Base: average award $4–6k, 12–15% gross margin, quoters at $55k loaded, tools $8k, CMMC/compliance $30–60k from Y3.

| Year | Base revenue | Conservative | Base | Optimistic |
|---|---|---|---|---|
| Y1 | $0.38M | −$60k | −$20k | $0 |
| Y2 | $1.2M | −$40k (stop) | $10k | $80k |
| Y3 | $2.5M | — | $70k | $200k |
| Y4 | $4.0M | — | $140k | $350k |
| Y5 | $5.0M | — | $220k | $500k |

**Sensitivity:**
1. Gross margin: 8% vs 12% at $5M is −$200k.
2. Awards won per quoter-hour.
3. Ability to win above-MPT DoD work (CMMC, approved sources).

**Hiring:** a quoter at month 0, part-time pack/ship at month 6, a second quoter at 15+ awards/month, a contracts/compliance admin in Y3.

**Max loss:** $80–150k (salary, tools, returns and rejected lots, CMMC prep), plus FCA tail.

## 3. Micro-SaaS acquisition
**Attacks:**
- **Deal flow is thin.** Empire Flippers shows only 17 SaaS sales of all sizes since 2023 and 31 live listings under $100k across all types (obs). All 30 listings we logged carried red flags (obs, listings_observed.csv), including every one priced at $15k–$100k. Acquire.com was not observed (unk).
- **Fraud and failure base rates are unknown.** Anecdotes include an 80% traffic loss on a $52.5k purchase (3p). Small-deal asking prices (about 2.66x claimed) exceed EF sold medians (about 2.1–2.3x) (obs).
- **Our evaluator contradicts the thesis.** On examples/saas_example.json it set a **max bid of $55.4k = 3.12x conservative SDE ($17,760)**, with 37-month payback, against the 2.0–2.5x rule ($35.5–44.4k). It also applied **no Google-dependence penalty at 55% organic traffic** because the threshold is >70% (obs, acqeval/core.py:155). Fix both before use.
- **Owner time:** 4–8 h/week (est). Category A in practice.

**5-year P&L ($50k purchase at 2.25x, conservative SDE $22k; est):**
- Base: −20% transition decay, then −8%/yr. Cash flow 17 / 15.6 / 14.4 / 13.2 / 12.2 = $72k, plus a 2x exit (about $24k). IRR about 30%, at about $35–50 per owner-hour.
- Conservative: misrepresentation; $5k cash in Y1, then nil. Net loss about $35k after recovering the 20% holdback.
- Optimistic: 22 / 25 / 28 / 31 / 34, plus about $70k exit.
- Even two deals ($100k) give about $35–45k/yr: **never $300–400k.** Reaching $1M EBITDA at 2–2.5x would need $2–2.5M of capital.

**Sensitivity:**
1. Verified conservative SDE.
2. Post-close churn.
3. Owner hours.

**Hiring:** a freelance developer on retainer ($500–1,500/mo).

**Max loss:** $30–45k per $50k deal.

**Against Atlas:** $50k into Atlas rep build-out yields, in the base case, about $60–100k/yr of incremental house contribution by Y3, against about $15k/yr from the SaaS. **Atlas dominates if the base case holds.**

## Rubric (Category B, 100 points)
| Criterion | Atlas | Procurement | Micro-SaaS |
|---|---|---|---|
| Demand (20) | 17 | 18 | 8 |
| Long-term profit (20) | 15 | 12 | 6 |
| Acquisition (15) | 8 | 9 | 6 |
| Competitive advantage (15) | 7 | 4 | 5 |
| Unit economics (10) | 7 | 4 | 7 |
| Capital efficiency (10) | 9 | 4 | 5 |
| Operational scalability (5) | 3 | 3 | 2 |
| Regulatory/execution (5) | 4 | 1 | 4 |
| **Total** | **70** | **55** | **43** |

Justifications:
- **Demand:** DLA FY26 had 2.97M awards ≤$15k (obs). Equipment finance is $1.5T, 87% of buyers finance, brokers about 11% (3p). Acquirable SaaS is scarce (obs).
- **Long-term profit:** Atlas compounds via reps with no inventory; procurement is margin- and capital-capped; SaaS decays.
- **Acquisition:** procurement demand is posted but won on price. Atlas's dealer channel is unproven for us and the signal channel weak. SaaS deal flow is thin.
- **Competitive advantage:** weak everywhere. Atlas's tools are efficiency, not a moat; procurement software edge is nil.
- **Unit economics:** about $3k per deal with no COGS, against 12–15% gross margin plus freight.
- **Capital efficiency:** Atlas needs under $75k; procurement needs a $300k+ line; SaaS ties up capital one-for-one.
- **Scalability:** all three depend on hires.
- **Regulatory:** Atlas is mostly exempt; procurement carries CMMC, counterfeit and FCA risk.

## Next actions
1. Atlas: fix the fleet_growth adapter. Drop authority and pending leads from equipment scoring. Add a time-in-business check (SOS). Run a 90-day test with 300 hand-worked leads, tracked via `signalengine mark`. Kill the channel if it yields fewer than 2 funded deals.
2. Park procurement. If it is ever revisited, run a zero-registration paper trade: price 100 awarded NSNs from distributor catalogs against USAspending award prices.
3. Patch acqeval before any use: cap bids at 2.5x and set the Google-dependence threshold at ≥50%.
