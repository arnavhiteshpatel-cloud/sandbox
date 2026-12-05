# 08 — Financial models: how to read them and what they say

## Files
| File | What it is |
|---|---|
| `<ID>_model.xlsx` | One driver-based, formula-live model per option, built on the deep-dive analyst's own inputs. |
| `<ID>_model_CORRECTED.xlsx` | The same model with the red team's input corrections and the coordinator's harmonisation applied. **Use these for decisions.** |
| `Atlas60M_Decision_Table.xlsx / .csv / .json` | One row per option and founder case (stays premed / full-time from year 2), corrected inputs, better of two hiring policies. **The main comparison.** |
| `Atlas60M_Sensitivity.xlsx / .csv` | One-at-a-time flex of each corrected base: close rate ×0.5/×1.5, churn ×2/×0.5, price ×0.8, founder time, variable cost, launch lag. |
| `Atlas60M_Finalist_Comparison.xlsx`, `comparison_metrics.json` | Every option × {analyst, corrected} × {pessimistic, base, optimistic}, plus corrected full-time. Includes first month reaching each income level. |
| `model_verification.json` | Recalculation check for every workbook. |

Option IDs:

| ID | Option | ID | Option |
|---|---|---|---|
| F01 | Bookkeeping/payroll/tax for trades firms | F07 | Lab calibration → biosafety-cabinet certification |
| F02 | Fire-extinguisher inspection route | F08 | Provider credentialing → medical billing |
| F03 | P&C insurance producer → agency → book purchases | F09 | Commercial janitorial |
| F04 | Appointment setting for lab/scientific vendors | F10 | Employee-to-owner pest-control buyout |
| F05 | Google Local Services Ads management for contractors | C01 | Equipment/loan/factoring brokerage (benchmark) |
| F06 | Used lab-equipment resale | C02 | UGC / AI-video creative studio (benchmark) |
| | | C03 | E-commerce: filter delivery, calibration-solution brand, reseller (benchmark) |

Re-entry options R01–R05 (added after the red team) have deep dives in `deliverables/DEEP_DIVES/` and models `R0x_model(_CORRECTED).xlsx` here; they were built by fresh analysts already following the harmonised conventions.

## Workbook structure (every model)
| Sheet | Contents |
|---|---|
| `README` | What the option is and its key assumptions. |
| `Inputs` | Every driver with pessimistic / base / optimistic values, unit, evidence grade and source. Yellow cells are editable, and every other sheet recalculates from them. |
| `Monthly_P / _B / _O` | 120 months of customers, revenue, costs, staff, SDE, EBITDA after a founder wage, tax and cumulative cash. |
| `Annual` | Year 1–10 roll-up for each scenario. Owner earnings at 3, 6, 12, 24 and 36 months, 5 years and 10 years are read from here. |
| `Milestones` | First month in which monthly SDE reaches $1k, $5k, $10k, $25k, $50k and $100k. Also covers $83.3k/month (= $1M a year) and $3M EBITDA a year. |
| `WhatMustBeTrue` | For each income target, the customer count or deal volume required at the option's price and margin. |
| `CapitalLadder` | What $10k, $50k, $100k, $500k, $1M and $5M+ would buy, the mechanism, the incremental EBITDA, whether it **accelerates** or **subsidises**, and the precondition. |
| `Valuation` | Year-5 and year-10 enterprise value = EBITDA after a market wage × the analyst's multiple × the founder's ownership. **No acquisition debt is deducted.** |

## Definitions
- **SDE** (seller's discretionary earnings): the owner's pre-tax cash before paying himself. This is "owner income" throughout the project.
- **EBITDA after wage**: SDE minus a market wage for the founder's own selling and delivery time. This is what a buyer values.
- **Founder FTE**: the fraction of a full-time seller's capacity he supplies. 15 h/week in term plus full-time summers ≈ 0.45 FTE in total. The corrected base splits this as ≤0.25 selling (year 1), ≤0.30 selling (later years), plus ~0.15 delivering.

## What was corrected, and why
The deep-dive analysts built the first models. The independent red team, RT1–RT5 (deliverable 09), found input errors and engine flaws.

| # | Correction | Source |
|---|---|---|
| 1 | Red-team input corrections replace the analyst's values for 2–7 drivers per option (prices, churn, close rates, founder capacity, timing). Applied from `research/red_team/*/input_corrections.json`. | RT1–RT5 |
| 2 | **Fractional delivery staffing.** The original engine hired whole full-time staff (ceil), charging a full salary for one or two clients. | RT4 |
| 3 | **Founder delivery time charged at market wage** in EBITDA-after-wage, not only his selling time. | RT1, RT5 |
| 4 | **Founder selling time capped** at 0.25 FTE in year 1 and 0.30 FTE from year 2 in the base case while premed. Analysts had counted the same 15 hours twice. F10 is exempt because its founder is an employee until the buyout. | RT1, RT5 |
| 5 | **Fixed overhead growth capped at 15%/yr.** Several analysts had compounded overhead at 30–70% a year for 10 years, unrelated to business size. | F04 analyst's response |
| 6 | **Hiring policy.** The decision table evaluates the analyst's hired-seller schedule and "no hired sellers", and reports the higher 10-year cumulative SDE. Forced hires often destroyed value. | RT1, RT3 |

The analysts were then shown the corrections and asked to accept or reject each one with evidence (deliverable 09, section D). Every analyst accepted most corrections. None defended an original year-3 figure.

## Headline results (corrected base, decision table)
| ID | Option | Y3 SDE (student) | Y10 SDE (student) | Y3 SDE (full-time from y2) | Y10 SDE (full-time) | Min cumulative cash |
|---|---|---|---|---|---|---|
| F04 | Appointment setting for lab/scientific vendors | $63k | $87k | $101k | $180k | ≈ −$1k |
| C02 | UGC/AI creative studio | $60k | $60k | $128k | $147k | ≈ −$1k |
| F01 | Trades bookkeeping/payroll/tax | $40k | $284k | $83k | $458k | ≈ +$1k |
| F05 | Contractor Google LSA/Ads | $35k | $48k | $67k | $116k | ≈ $0 |
| F09 | Janitorial | $33k | $72k | $67k | $192k | ≈ −$2k |
| C03 | Filter delivery (e-commerce) | $15k | $40k | $40k | $100k | ≈ −$4k |
| C01 | Equipment-finance brokerage | $11k | $7k | $40k | $36k | ≈ −$2k |
| F06 | Lab-equipment resale | $10k | $5k | $21k | $19k | ≈ −$5k |
| F07 | Lab calibration → biosafety-cabinet (BSC) certification | $10k | $33k | $34k | $86k | ≈ −$19k |
| F03 | P&C producer → books (organic only) | $7k | $30k | $23k | $98k | ≈ −$28k |
| F08 | Credentialing → billing | −$5k | $342k | $45k | $528k | ≈ −$35k |
| F02 | Fire-extinguisher route | −$6k | $1k | $4k | $32k | ≈ −$93k |
| F10 | Pest buyout (business only; he is an employee until ~month 66) | −$2k | $405k | −$2k | $405k | ≈ −$152k (template artefact; real closing cash ≈ $60–130k) |
| R03 | Insurance-agency back office (re-entry) | $29k | $146k | $81k | $318k | ≈ −$1k |
| R02 | Lab/QC recruiting (re-entry) | $33k | $35k | $99k | $114k | ≈ −$4k |
| R04 | Orgo/MCAT tutoring (re-entry) | $32k | $53k | $52k | $68k | ≈ +$1k |
| R01 | Legionella water management (re-entry) | $12k | $29k | $33k | $87k | ≈ −$4k |
| R05 | Obsolete MRO-parts sourcing (re-entry) | $10k | $13k | $20k | $38k | ≈ −$4k |

All values are model outputs on E-graded drivers. The year-3 gaps between neighbouring options are smaller than the swing from one plausible driver change (see sensitivity). Treat the ranking as tiers, not exact positions:
- **Tier 1 for near-term cash:** F04, C02.
- **Tier 2:** F01, F05, F09.
- **Compounders by year 10:** F01, F08, F10.

## Sensitivity: what moves the answer (`Atlas60M_Sensitivity.xlsx`)
- **Founder time dominates everything.** Going full-time from year 2 roughly doubles year-3 SDE for every option (F01 $40k→$83k, F04 $63k→$101k, C02 $60k→$128k). Medicine-vs-business is the biggest financial decision, not the choice of business.
- **F04 is the most robust in year 3.** Its worst single flex is price ×0.8 → $40k. It is weak by year 10 ($56–143k) and has no exit value.
- **F01 carries the year-10 upside.** Year 10 ranges from $81k (close rate halved) to $464k (close rate ×1.5). Churn ×2 gives $156k.
- **F08 is fragile.** With close rate halved, year 10 falls from $342k to $42k and year 3 to −$28k. It works only with a full-time founder or proven close rates.
- **C02 depends on churn.** Churn ×0.5 lifts year 10 from $60k to $112k; churn ×2 cuts it to $33k.
- **F10 depends on timing.** Doubling the launch lag (the buyout moves past month 120) removes all of its 10-year value.

## "What must be true" (corrected F01, from its `WhatMustBeTrue` sheet; every workbook has one)
Steady-state arithmetic at the corrected base inputs: ~$7.6k of steady-state monthly profit per one new client a month
(after bookkeeper delivery), churn ~1.8%/month, and a demand ceiling of ~6 new clients a month in the reachable market.

| Owner earnings target | New clients/month needed | Steady-state active clients | Within demand ceiling? |
|---|---|---|---|
| $1k/month | <1 | ~9 | yes |
| $5k/month | ~1 | ~39 | yes |
| $10k/month | ~1–2 | ~75 | yes; probably needs the founder full-time or a lead bookkeeper |
| $25k/month | ~3–4 | ~200 | yes; a full-time career with a manager/EA reviewer |
| $50k/month | ~8 | ~450 | **no**: needs acquisitions of retiring practices |
| $100k/month | ~17 | ~950 | **no** |
| $1M/yr owner earnings | ~14 | ~785 | **no**: acquisitions plus a management layer |
| $3M EBITDA | ~44 | ~2,450 | **no**: only as a PE-style acquisition platform |

## Known limitations (read before using any number)
1. **Every growth driver is an estimate (grade E):** close rates, churn, founder hours per client, accepted prices. The $1,000 tests exist to measure them. Replace estimates with measured values in the `Inputs` sheet as soon as data exists.
2. **Acquisitions are poorly represented.** The template spreads a lump purchase over months, ignores acquisition debt in equity value, and treats F10's purchase as a monthly flow. For F03/F10/F02 acquisitions use RT3's deal-by-deal table (deliverable 09 and 13).
3. **No kill rule.** Pessimistic cases run 10 years of losses (e.g. F01 −$364k). In reality the pre-registered kill rule stops the test at day 90–120 with under $1,000 lost.
4. **Minimum cash includes owner draws.** Tax has no loss carry-forward.
5. **No management layer** is costed above ~100 clients. Optimistic year-10 figures above ~$1M SDE (F01, F08) are not planning cases (the F01 analyst agrees).
6. **Verification checks mechanics, not truth.** "0 mismatches" means the spreadsheet formulas equal the Python mirror: 96 cells per workbook across 36 workbooks, recalculated in LibreOffice. It says nothing about whether the inputs are right.
7. **Year-10 figures assume he is not in medical school.** Under the stays-premed case they assume 0.30 FTE of selling continues through medical school, which is unrealistic (T25: residency and practice leave almost no time).
