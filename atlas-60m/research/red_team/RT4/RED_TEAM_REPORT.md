# RT4 red-team report

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## RT4 report: steelmanning the rejected benchmarks and auditing the funnel

**Files written** (all in `/home/user/sandbox/atlas-60m/research/red_team/RT4/`):
- `red_team.json`: schema as specified. Part B is under `cross_cutting_findings`, plus the extra key `funnel_reentry`.
- `input_corrections.json`: corrections for C02 and C03 only. I found no evidence-based correction for C01.
- `sources.jsonl`: RT4-S001 to S016.

I contacted no one and signed up for nothing.

### Bottom line
All three benchmarks are rightly rejected as primary. But the funnel and the model engine are biased in ways that matter:
- C02's year-3 income is about 2.5× understated.
- At least three distinct, founder-fit businesses were cut on weak reasons.

---

## Part A: the three benchmarks

### C01: equipment, commercial-loan and factoring brokerage. FAILS (as primary); the rejection is justified.

**Strongest case for it:**
- It is the only option whose large-capital endgame (an originate-and-hold lessor or factor) matches an asset class the uncle already invests in. Triumph's factoring segment shows yields of 12.9–13.8% with charge-offs of 0.18–0.97% (A).
- Under $900 buys a hard demand signal. Illinois's contingent-fee exemption needs no licence (A), and some funders accept first-time brokers.
- The analyst never tested one niche where the founder has credibility: a finance desk for used lab and analytical equipment resellers, which links to F06.

**Why the verdict still stands:**
- Even at 4 deals per full-time month and $2,500 per deal (both above any evidence), base year-3 owner earnings (SDE) are about $38k, still below F01.
- The analyst's A-grade Marlin evidence is decisive and I found nothing against it: brokers fell from ~26% to ~2% of originations in 2009, and originations fell 52% in 2020.

**Where the analyst was too harsh:** the comparison is against a "generic recurring B2B service" with all-estimate inputs that yields $99k in year 3. That is about 1.5× the best real finalist (F01, $65k) and 2–3× F03, F05, F07 and F08. The real gap is $20–45k a year, not ~$80k.

### C02: UGC / AI-video creative studio. FAILS (as primary) on durability; the stated income basis is wrong.

**Most important finding: the $30k year-3 figure is mostly a model artifact.**
- `simulate()` in `tools/build_model.py` hires delivery staff in whole full-time units. At about 5 clients (founder capacity 4) it pays a $54k/yr strategist for about 1.2 clients.
- That is why base revenue rises 5× to $792k by year 10 while SDE falls from $40k (year 2) to $17k.

**My corrections** (all in `input_corrections.json`):
- per-client contract strategists at the analyst's own cost per client;
- founder delivery capacity cut from 4 to 2, which is harsher and matches the analyst's own hours note;
- churn of 8% a month, from Adcrate's roughly 12-month tenure, the only creative-studio datapoint (C);
- founder effort at parity with the finalists.

**Result:** base year-3 SDE is about $76k, year 5 about $70k, year 10 about $99k.
- With the analyst's 10% churn kept, it is still $65k in year 3.
- That puts C02 level with F01 and F05 as a cash engine.
- Pessimistic gets worse (about −$3k).

**What does not change:**
- Year 10 is far below F01 ($527k) and F08 ($640k).
- Icon's "$1,000 for 6 human UGC ads" anchor caps price (C). The page is ambiguous on whether that is monthly or one-time.
- There is no moat, and exit value is about zero.

**Untested niche:** claims-checked creative for supplement and skincare brands, where the founder's science background could earn a premium and possibly lower churn.

**Verdict:** relabel C02 as a legitimate fast-cash alternative to F04 and F05, not a "$2–5k/month hobby". It is still not the $60M vehicle.

### C03: real e-commerce. FAILS (as primary); the rejection is justified.

**Points in its favour:**
- The filter programme's base year-3 SDE of $21k beats three finalists' own base cases: F02 $1.5k, F09 $9.3k, F10 −$2.4k.
- Its year-10 collapse to $15k is the same whole-unit hiring artifact; with a part-time driver per block of accounts it is about $52–55k.
- The better version is filter change-out labour (a route service), not delivery.
- The chemistry-fit version is selling calibration buffers to F07's calibration customers (business-to-business), not Amazon.

**Why the verdict still stands:**
- Champaign County has only 37 + 9 property-manager establishments (A).
- Filterbuy sells at $5.09 a filter, which caps price.
- Each account contributes about $105 a month, so a sales rep never pays back.
- GrowGeneration's sales fell 14.4% (A), which undercuts the hydroponics channel.

**Ranking among the three for this founder:** C02, then C03, then C01.

---

## Part B: funnel audit

### Systematic biases (quantified)

1. **Stage 2 was ADVANCE-only in practice.**
   - All 76 selected records were team ADVANCE; no PARK record got in. ADVANCE alone exceeded the 75 target, so `stage2_select.py`'s PARK fill never ran.
   - 153 of 204 non-disqualified PARK business records had author scores at or above the lowest selected ADVANCE (4.35).
   - Applying the measured author inflation (+0.85, sd 0.43), about 5 PARK records would be expected in the blind top 25. If PARK authors inflated less (0.6 or 0.4), it is about 12 or 22.
   - So entry depended on each team's own ADVANCE count: T22 advanced 6, while T02, T07 and T12 advanced 2.
2. **Same-model scorers.** Blind scorers A and B correlate 0.91; authors versus blind correlate 0.67. The scorers agree with each other far more than with anyone else, which is what correlated errors look like. Their agreement is not two independent votes.
3. **Blind year-3 income poorly predicts deep-dive results.**
   - Deep-dive base divided by blind year-3 averaged 0.58 (median 0.64), ranging from 0.03 (F02, blind #2) to 1.0 (F01).
   - Blind #2 (F02) and #11 (F10) produced the two worst deep dives.
   - Records ranked 16–22 were cut on those same blind numbers. Re-entered records should also be expected to shrink by 35–40%.
4. **The model engine's whole-unit hiring** hits high-ticket, low-capacity services hardest. With per-client delivery, base year-3 SDE moves:

   | Option | Year-3 SDE now | With per-client delivery |
   |---|---|---|
   | C02 | $30k | $77k |
   | F05 | $40k | $86k |
   | F04 | $51k | $83k |
   | F09 | $9k | $55k |
   | F08 | $34k | $57k |
   | F01 | $65k | $80k |

   This should be fixed engine-wide before any ranking is final.
5. **Benchmarks got less founder effort than finalists** for the same 15 h/week student: 0.40 FTE from year 2 versus 0.52.
6. **Stage-4 cluster merging** gave finalist slots to records ranked 25 (T04-003) and 29 (T22-001). Distinct models ranked 16, 20, 21 and 22 were cut with one-line reasons, two of which do not hold.

### Re-entry verdicts (each with a primary-source check)

- **T27-001, water treatment and Legionella programmes: RE-ENTER, full deep dive.**
  - Blind ENT #7, blind year-3 $40–45k, which is above F07's deep-dive $35k. It is the deepest use of the founder's chemistry.
  - The CMS memo QSO-17-30 says certified hospitals, critical-access hospitals and nursing homes "must have water management plans and documentation" (A).
  - CMS data list 72 certified nursing homes in the 14-county ring around Champaign (A).
  - The entry offer is the compliance-document and lab-sampling layer; chemical programmes come later through a partner or a trainee stint.
  - Risks: outbreak liability, incumbents bundling the service, and prices that are estimates only.
- **T17-001, insurance-agency back-office desk: RE-ENTER, merged with F03 step 1 and T04-018.**
  - Blind year-3 $50–55k.
  - T04 independently proposed the same business; "multiple teams found it" was the test used to promote F06.
  - The cut reason "subsumed by F03/F04" is wrong: this is a recurring managed service, and the best acquisition-sourcing engine for F03.
  - About 37,000 US agencies, whose stated key challenge is finding talent (B).
  - Catch: Illinois's clerical licensing exception (215 ILCS 5/500-20, A) is written for *employees* of an insurer or producer. An outside vendor's position is unclear unless the founder holds a producer licence, which F03 already obtains at 18.
  - Same-day certificate turnaround clashes with class hours.
- **T07-001, lab/QC recruiting: RE-ENTER as a cash-engine deep dive**, competing with F04 and F05, not as the compounding primary.
  - Blind CAP #9, blind year-3 $50–55k, higher than 10 of the 13 deep-dive base results.
  - Illinois excludes recruiters "compensated solely by any employer" from employment-agency licensing (A).
  - Chemical technicians: median $60,390 and about 7,600 US openings a year (A), so roughly a $12k fee at 20%.
  - Fees are one-off and the first fee takes about 5 months.
  - T07-003 (controls/instrumentation recruiting, the prior project's own pick) was cut at Stage 2 without blind scoring.
- **T23-002, R&D tax-credit studies: DO NOT re-enter standalone; fold into F01 as an upsell.** Primary checks weaken it:
  - Form 6765 Section G becomes required only for tax years after 2025, and it is *not* required for filers with research expenses ≤ $1.5M and receipts ≤ $50M on an original return (A). That covers most of the target clients.
  - The small-business retroactive window for R&D expensing closed on 2026-07-06 (Rev. Proc. 2025-28, A).
- **T04-018 and T07-003:** merge into the T17-001 and T07-001 re-entries rather than deep-diving them separately.

### Could not verify
- Typical (not maximum) equipment-broker commission points.
- Creative-retainer churn cohorts.
- Water-treatment and Legionella service prices.
- Illinois statute text for employment agencies: ilga.gov is blocked, Justia returned 403 and FindLaw 404, so I relied on the Illinois Department of Labor FAQ (A).
- ASHRAE 188 (403).
- Whether Applied Epic and other agency-management systems already ship AI certificate features (page 404).
