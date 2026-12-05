# RT5 red-team report

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## RT5 red-team report: strategy and wealth roadmap

I tested eight claims in the draft thesis. **None fails outright.** Seven need major revisions. The "strongest niche not considered" pick fails as labelled.

I re-ran the T25 Monte Carlo (it reproduces exactly) and stress-tested it. I also ran sensitivity tests on every finalist model and re-did the T26 arithmetic. I read the §1202 and §7216 tax statutes and the §7216 regulation myself. AAMC pages were blocked, so I make no gap-year claim.

### 1. THESIS-PRIMARY (F01 bookkeeping, payroll and tax for trades): survives with major revisions
- **What holds up:** F01 is the most robust year-3 earner even when founder hours are capped. Many finalist models assume 0.5–0.6 of a full-time week from year 2, which is more than the 15 h/week the draft states. At 0.35 FTE, year-3 SDE is:
  - F01: $46k
  - F05: $14k
  - F08: −$8k
- **Its lead is not proven.** It rests on guessed close rates, churn and hours per client. Halving the close rate, doubling churn and holding effort at year-1 level drops F01's year-3 SDE from $65k to $5k. In that case F05 ($20k) and F04 ($30k) beat it.
- **Seasonal clash.** F01's busiest months (Jan–Apr tax season) overlap T25's planned MCAT window (Jan–May 2028) and spring exams. It is the worst seasonal fit of the contenders.
- **The "privileged view of acquisition targets" rationale has a legal problem.** Under 26 USC 7216, a tax preparer may not use return information "for any purpose other than to prepare" returns without consent; this is a criminal misdemeanour (A). The regulation defines that information to include anything furnished in connection with preparing the return, which covers much of a bundled bookkeeping file. Using it to pick or price acquisitions is also a conflict of interest.
- **It is not a wealth engine on its own.**
  - Bookkeeping and tax count as "accounting", which is excluded from the QSBS tax break (§1202(e)(3)(A), A).
  - The F01 analyst's own ceiling, even with acquisitions, is $5–15M of enterprise value.
  - As a source of capital it yields about $103k of SDE over years 1–3 in the base case, and that is mostly his own wage. A paid licensed insurance job gives similar cash with no risk.
- **Fix:** don't name a primary yet. Run F01 and F05 as two offers to the same trades prospect list, with thresholds written down in advance, and choose at day 90 on measured close rate, price and hours.

### 2. THESIS-PATHWAY-C (cash business, then acquisitions): survives with major revisions
- **The principle holds.** Top-percentile wealth sits in owned businesses, and buying small firms at small-company multiples is a real lever.
- **The F05 → F01 → F10 chain is coordinator wishful thinking:**
  - F10 is pest control reached through 24 months' employment at an independent firm. It is not the HVAC/plumbing/electrical/roofing customer group F05 and F01 serve.
  - HVAC and plumbing targets would need licensed partners.
  - The shared pool is small: about 300–350 residential trades firms in seven counties for F05, and about 212 firms with 5–49 staff in Champaign County for F01. Two offers into that pool split his selling time rather than multiplying it.
  - F05 churn of about 5% a month (LocaliQ 10-K) ends the average client relationship in under two years. That is a weak base for selling a trust-heavy finance service.
  - The 7216 limit above applies to sourcing deals from F01 clients.
- **The cash business barely funds an acquisition.** A ~$900k SBA deal needs ~$90k equity. Search-fund evidence (IESE, B): the median international fund returned 1.1x, and 31 of 152 acquisitions lost capital.
- **The draft never names the fork.** Pathway C needs a full-time operator with a personal guarantee in his mid-20s. The medicine option is held to June 2029. He cannot keep both.

### 3. T25-MODEL (the Monte Carlo): survives with major revisions
- **The tail is almost entirely an assumption.**
  - About 83% of draws in the "large" business tier (median $60M) clear the $27.9M real target, against about 11% in the "scaled" tier.
  - So P(target) ≈ 0.83 × P(large) + 0.11 × P(scaled), and both probabilities are E-grade.
  - They are calibrated on SCF cells of about 74 families (survivors only), times an unsupported 1.3 "founder quality" uplift.
- **The 20% gate-pass rate contradicts the deep dives.** No finalist base case passes any gate:
  - G1 needs $3k/month revenue at month 6; F01 and F05 reach about $2.4k.
  - G2 needs $5k/month contribution at months 13–16; F01 reaches $1.5–2.9k.
  - G3 needs $15k/month at month 19; F01 reaches $1.8k.
  - Only the optimistic cases pass, and the analysts call those upper bounds.
- **My re-runs of the dual track's odds of $60M nominal:**

| Change | Dual track | Sales-then-business (D) |
|---|---|---|
| Original | 4.19% | 4.61% |
| Gate pass rate 10% | 3.70% | — |
| No 1.3× uplift | 3.48% | 3.49% |
| Equity taxed on sale | 3.27% | — |
| Combined skeptical inputs | 2.56% | 3.49% |
| In 2026 dollars | 0.9–1.8% | — |

- **What drives the dual track's tail:** 1.53 points come from the 20% who pass the business gate, 1.05 from medicine, and 1.60 from the branch that fails both and goes into sales then business.
  - So the dual track buys a better floor (best p10/p50); D buys the tail.
  - Quote P($60M) as "about 1–4%, E-grade, definition stated", not 4.2%.
- **Definition mismatch:** T25 counts pre-tax, unrealised business equity; T26 targets $60M after tax. The project needs one definition.
- **Class year and gate dates:**
  - At 19 in Dec 2026, with Illinois's Sept-1 school-entry cutoff, he is most likely a sophomore (born about Dec 2006–Aug 2007), possibly a freshman. A junior is unlikely unless accelerated; AP-credit "junior standing" doesn't change the MCAT timeline.
  - The gates are right for a sophomore applying without a gap year.
  - Flaws: G0 ends Jan 2027 but its 90-day first-customer test runs to about March 2027. The gates use revenue, which is lumpy for F01. G2 lands on tax season.
  - **Confirm his class year.**

### 4. T26-MATH: survives with major revisions
- **The arithmetic reproduces:** $33.5M after tax at 40, $47.0M pre-tax, $41.0M with QSBS, and $7.8M / $5.9M EBITDA at 6x / 8x.
- **The QSBS exclusion list is wrong.** T26-S003 omits accounting and insurance, both excluded by §1202(e)(3). So F01 and F03 get no QSBS, and F08 (health) probably doesn't either; F05 is uncertain.
  - Pest, fire/life-safety and trades route businesses run as C-corps are likely eligible.
  - Without QSBS, T26's Path C example falls from $55M to about $46–47M.
- **If $60M means today's money:** $129M nominal, $101M pre-tax at 40, and $12.6–16.8M EBITDA.
- **$60M is roughly a 99.9th-percentile outcome** (0.13% of families). Optimising for it pushes toward concentration, leverage and personal guarantees.
  - The plan should maximise P(≥$5M) and P(≥$10M) in real terms within a ruin limit, and keep $60M as a stretch goal.

### 5. UNCLE: survives with major revisions
- The draft rightly confines the uncle to equity at the acquisition stage, but has **no no-uncle branch.**
- **Routes that need no uncle** (SBA rules as read by the F10/F03 analysts):
  - Owner Buyout after 24 months' employment: the lender may waive the 10% equity.
  - Business Expansion: equity is waivable.
  - Seller notes on full standby can cover up to half of the 10%.
  - Savings from a W-2 sales job.
- **The structure is a trap:**
  - Every owner of 20% or more gives an unlimited personal guarantee.
  - If the uncle takes 20%+ he must guarantee too. Below 20% he gets no distributions until the loan is repaid, and a standby lender can't hold equity.
  - In practice only a gift is clean, which may not match his "conditional backing".
  - He is also both judge and funder, which pulls toward pleasing him rather than customers.
- **Fixes:** make "no uncle" the base case, and agree objective proof metrics in advance. Rule out any deal that needs his money to reach the 1.25x debt-service coverage SBA requires.

### 6. METHOD: survives with major revisions
- Every agent and both blind scorers are the same model (scorer correlation 0.91), so their agreement is not corroboration.
- Searches were mostly unavailable: T26 ran none, T15 three, T25 about twelve.
- "0 formula mismatches" verifies spreadsheet mechanics, not inputs.
- The year-3 gaps between finalists ($65k / $40k / $34k) are smaller than the swing from plausible input changes.
- The models assume more founder hours than the stated 15 h/week (example correction in `input_corrections.json`).
- The simulator has no kill rule, so "pessimistic" cases show −$364k (F01) and −$742k (F08). The real downside is "stop at day 90, lose under $1k".
- Year-10 figures assume he is not in medical school.

### 7. NICHE (F07 biosafety-cabinet certification): fails as the "strongest niche not considered"
- **Weakest base economics of the contenders:** −$89.5k minimum cash, $5k/month SDE only at month 106, year-3 SDE $35k. That needs capital before proof, which the brief forbids.
- **The "local gap" counts where certifiers are based, not unmet demand.**
  - UIUC already certifies its cabinets annually.
  - Indianapolis, about 2 hours away, has about 13 certifiers.
  - Peer universities do this in-house.
- NSF accreditation needs 20 supervised reports, which doesn't fit 15 h/week.
- The "not considered" label is also confusing, since F07 is a finalist.
- **Better choice: F08** (credentialing then billing).
  - About 127 new target Illinois organisations a month from the public provider registry (A).
  - Uses his premed knowledge.
  - Highest base year-10 SDE ($640k).
  - Buys client books at about 0.4–0.7x revenue.
  - Caveats: fragile to founder hours, HIPAA, and offshore price pressure.

### 8. EMPLOYMENT: survives with major revisions
- **The paid P&C insurance role in Champaign holds up:** licence at 18, about $700 all-in, local median $53k (A), and it feeds F03.
- **Drop the pest-route trainee for now.** Champaign has only 5 pest employers, several of them chain branches, and chain tenure doesn't count toward a buyout. Whether part-time hours count toward the 24-month clock is undefined.
- **Missing post-graduation path:** T25's own "D" path (sales career, then a business around 28). It is best or tied on the tail, funds acquisition equity without the uncle, and fits T15's technical/medical-sales track (sales engineers' median $124.9k, A).

### My alternative recommendation
1. **Reframe the goal.** Maximise P(≥$10M real by 50) within a ruin limit, and keep $60M as a stretch at about 1–4% on any path.
2. **Next 90 days, at ≤15 h/week:** one prospect list (central-Illinois residential trades), one outreach motion, two pre-registered offers (F05 pilot and F01 catch-up plus retainer). Log:
   - conversations, meetings and closes;
   - accepted price and hours per client;
   - the F05→F01 attach rate;
   - owner succession openness, but only for non-clients, to stay clear of 7216.
3. **June 2027:** whichever offer clears its continue thresholds becomes the primary. If neither does, take a licensed P&C role or a paid sales internship for summer 2027.
4. **Keep T25's medicine gates, with changes:** key them to retained recurring revenue, close rate and hours rather than raw revenue. Keep F01 delivery out of the Jan–May 2028 MCAT window. **Name one fork by June 2028:** medicine with passive ownership, OR operator then acquirer — not both.
5. **If neither medicine nor the business wins:** spend 2–4 years in technical or medical sales (path D), then an SBA acquisition at 26–29. Target a QSBS-eligible C-corp in route services, or an insurance agency if accepting no QSBS.
6. **Uncle:** gift-only, at the acquisition stage, and never needed for a deal to meet debt-service coverage.

### Files are in /home/user/sandbox/atlas-60m/research/red_team/RT5/
- red_team.json
- sources.jsonl
- input_corrections.json
