# 09 — Independent red-team audit, team responses and revised rankings

## What was done
After the Stage-4 deep dives, five red-team auditors were started fresh. They had not taken part in any earlier stage, and each was asked to **break** the work rather than improve it:

| Auditor | Scope |
|---|---|
| RT1 | Capital-generation services: F01, F04, F05, F09 |
| RT2 | Lab and healthcare niches: F06, F07, F08 |
| RT3 | Ownership and acquisition paths: F02, F03, F10 |
| RT4 | The rejected benchmarks (C01 finance brokerage, C02 UGC/AI video, C03 e-commerce), with the strongest case **for** them, plus the screening funnel itself |
| RT5 | The coordinator's draft thesis, the medicine Monte Carlo (T25), the $60M arithmetic (T26), the uncle's role and the method |

Each auditor:
- re-read primary sources itself, including the SBA SOP 50 10 8.1 .docx, 26 USC 1202 and 7216, the NSF certifier directory, 10-Ks, eCFR and Census data;
- re-ran the models;
- wrote `input_corrections.json`.

The coordinator then did three things:
1. Applied the corrections and fixed the engine flaws the auditors found (deliverable 08 README).
2. Sent each of the 13 deep-dive analysts their critique, asking them to accept or reject each point **with evidence**.
3. Ran the two follow-ups RT4 asked for: a blind re-score of parked records, and new deep dives on records the funnel had wrongly cut (R01–R05).

## Headline findings
1. **Every option got worse under audit, and every analyst agreed.** All 13 analysts accepted most corrections (11 "partially accept", 2 "accept", 0 "reject"). None defended an original year-3 figure. The largest falls in year-3 owner earnings (SDE) for a premed founder:

| Option | Before | After |
|---|---|---|
| F03 insurance | $42k | ~$7–10k |
| F08 credentialing/billing | $34k | about −$5k to +$20k |
| F07 lab calibration | $35k | ~$10k |
| F01 trades bookkeeping | $65k | ~$35–40k |
| F02 fire-extinguisher route | ~$1k | about −$6k |

   Two options went **up** once a modelling artefact (whole-FTE hiring) was removed:
   - C02 UGC/AI studio: $30k → ~$59k
   - F09 janitorial: $9k → ~$31k

2. **Four engine flaws biased the comparison:**
   - whole-unit hiring;
   - the founder's delivery time never charged a wage;
   - the same 15 hours a week counted twice, once for selling and once for delivering;
   - fixed costs compounding at 30–70% a year.

   All four were fixed and all 26 workbooks were rebuilt and re-verified (0 mismatches). See deliverable 08.

3. **The funnel was biased toward self-advanced ideas.** RT4 found that Stage 2 admitted only records their own teams had marked ADVANCE. A blind re-score of the 40 strongest parked records found:
   - 10 would have entered Stage 3;
   - 8 of them duplicate or extend existing options;
   - 2 were new and were deep-dived (R04 tutoring, R05 MRO parts sourcing).

   RT4 also named three records cut at Stage 4 with weak reasons. These were deep-dived as R01 (Legionella water management), R02 (lab/QC recruiting) and R03 (insurance-agency back office).

4. **The strategy survived in shape, not in detail (RT5).** Its findings:
   - No primary can be named on present evidence; it must be chosen by measurement.
   - The cross-sell chain "F05 → F01 → F10" was wishful thinking.
   - Using tax-client information to source acquisitions is barred by 26 USC 7216.
   - The QSBS tax exclusion does not apply to accounting, insurance or health businesses.
   - P($60M) should be quoted as roughly 1–4% (E), not 4.2%.
   - The plan needs a no-uncle base case and a named medicine-vs-business fork date (June 2028).

5. **Acquisition arithmetic is the binding constraint on the long-term path (RT3, accepted by the F03 and F10 analysts).**
   - A buyer using SBA financing can pay at most ~5.3x EBITDA after a market manager wage; strategic and PE buyers pay 9.5–11.5x.
   - Small insurance books pencil at 1.5–1.75x commissions, giving debt service coverage (DSCR) of 1.55–1.93x.
   - A pest-control owner buyout is fragile: DSCR 1.37 at 3.0x SDE, below 1.0 under stress.
   - Whole agencies pencil only at ≤5x EBITDA.
   - The SBA guarantee cap limits an SBA-financed platform to ~$0.8–1.0M EBITDA.

6. **Method limits the auditors flagged, and the coordinator accepts them:**
   - All agents and both blind scorers are instances of the same model. The two blind scorers correlate at 0.91, so their agreement is not two votes.
   - The shared web-search budget was exhausted early, so evidence relied on direct fetches of primary pages.
   - Close rates, churn and founder hours are E-graded in every model.
   - "0 formula mismatches" verifies spreadsheet mechanics, not inputs.

## Revised ranking after audit and responses (before R01–R05)
These are tiers, because the gaps inside a tier are smaller than the swing from one plausible input change. Figures come from the corrected decision table and are E-graded.

| Tier | Options | Why |
|---|---|---|
| **A: near-term cash, robust** | F04 lab-vendor appointment setting ($55–63k y3 student; worst single flex $40k) · C02 compliance-first creative studio (~$59–60k y3; churn-sensitive) | Highest year-3 SDE; low capital; but wage-like, ~$0 exit value, month-to-month churn |
| **A: compounding recurring + acquisition path** | F01 trades bookkeeping/payroll (no self-prepared returns in season 1) (~$35–40k y3; $284k y10 student, $458k full-time) | Low churn compounds; retiring-practice acquisitions at ~1x revenue; seasonal clash and 7216 limits |
| **B: secondary cash** | F05 contractor LSA (~$30–35k) · F09 janitorial (~$31k, self-funding once restructured) | Real but weaker; platform-dependent (F05) or labour-heavy (F09) |
| **C: real options, not near-term businesses** | F03 P&C licence → producer job → book purchases at ≤1.75x · F10 pest buyout after graduation · F08 billing (only if full-time within 12–18 months) | Long-term ownership routes; organic numbers weak while premed |
| **D: fail as primary** | F02 fire route · F06 lab resale · F07 BSC certification · C01 finance brokerage · C03 e-commerce | Corrected SDE ≤$15k y3 and/or capital before proof |

### Re-entry deep dives ordered by the red team (R01–R05)
All five were run by fresh analysts using the harmonised conventions. All five came out weaker than their teams had claimed. None displaces a pick.

| ID | Record | Y3 SDE (student) | Verdict |
|---|---|---|---|
| R01 | T27-001 Legionella water management | ~$12k | Park. CMS requires that a plan exists, not that it is good; 75% of nearby homes are chains; treaters bundle the plan |
| R02 | T07-001+003 lab/QC/plant-technical recruiting | ~$33k | Weakened. First fee around month 7; hiring only breaks even; Illinois DTLSA registration likely for contract work |
| R03 | T17-001+T04-018 insurance-agency back office | ~$29k (y10 ~$146k) | Weakened. Price set by offshore VAs at about $1,000/month; deal flow to F03 mostly illusory; confirms the value of the P&C licence |
| R04 | T27-009 orgo/MCAT tutoring | ~$32k | Park. Free substitutes; competes with GPA; ends at medical school |
| R05 | T05-004 obsolete MRO-parts sourcing | ~$10k | Reject. ~18% realised margin; worse than equipment-finance brokerage |

The final ranking and picks are in deliverable 01.
