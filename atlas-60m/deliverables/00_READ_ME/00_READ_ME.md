# 00 — READ ME: Project Atlas, the $60M wealth initiative

**Start with `01_EXECUTIVE_DECISION_REPORT`.** It has the decision on one page, the five picks, the final ranking, answers to all 11 questions and the limitations.

**If you only act on one other file, read `10_PRIMARY_BUSINESS_LAUNCH_KIT`.** It has everything needed to start tomorrow morning.

## The decision in five lines
1. **Now:** F04, technical appointment setting for lab-instrument vendors. Fastest and most robust cash for a premed: ~$55–63k a year of owner earnings by year 3 (E). Pre-registered kill and continue dates: **Feb 3, Mar 5 and Jun 3, 2027**.
2. **Summer 2027:** F01, bookkeeping + payroll for trades firms. This is the compounding business: ~$284k a year of owner earnings by year 10 as a student, ~$458k if full-time (E). It can later grow by buying retiring practices.
3. **Licence:** an Illinois P&C producer licence in May 2027 and a part-time agency job. This is the apprenticeship for the long-term enterprise.
4. **Long term:** a holding company that buys recurring-revenue service businesses at small-company prices:
   - first, insurance books and retiring practices;
   - then a route-service platform;
   - then institutional capital.
5. **Fork by June 2028:** medicine with passive ownership, **or** operator-acquirer. Not both. $60M by 50 is ~1–4% likely on any path. The plan maximises P(≥$10M in today's money) and treats $60M as the stretch.

## What is where
| # | Deliverable | Contents |
|---|---|---|
| 00 | READ_ME | This file |
| 01 | EXECUTIVE_DECISION_REPORT | Decision, picks, ranking, 11 answers, limitations |
| 02 | MASTER_OPPORTUNITY_DATABASE | All 480 records (xlsx/csv). Each has a final stage and reason, author and blind scores, risk flags, and every field the teams collected |
| 03 | CAPITAL_GENERATION_BUSINESSES | Ranking of all 18 deep-dived options for near-term cash (corrected models) |
| 04 | MAJOR_ENTERPRISE_OPPORTUNITIES | Which paths can reach $3–8M EBITDA; SBA acquisition arithmetic; odds |
| 05 | UGC_HIGGSFIELD_AND_AI_ADVERTISING | Verdict on UGC, AI video and Higgsfield, with corrected figures |
| 06 | REAL_ECOMMERCE | Verdict on Amazon/DTC/B2B e-commerce |
| 07 | TRADITIONAL_BUSINESS_AND_MIDDLEMAN_MODELS | Equipment financing vs other middlemen; route and "unsexy" businesses |
| 08 | FINANCIAL_MODELS | 36 formula-live Excel models (analyst and corrected), decision table, sensitivity, comparison. **Start with README.md** |
| 09 | INDEPENDENT_RED_TEAM_AUDIT | 5 red-team reports, 13 analyst responses, the parked-idea bias check, 5 re-entry results |
| 10 | PRIMARY_BUSINESS_LAUNCH_KIT | F04: rules, budget, 90-day calendar, scripts, emails, objections, proposal, compliance, software, metrics, 43 named prospects |
| 11 | CAPITAL_GENERATION_LAUNCH_KIT | F01 (with the F05 door-opener as an appendix): the same contents, with 46 and 48 named prospects |
| 12 | INVESTOR_READINESS_PLAYBOOK | What to prove before capital helps; SBA rules; how to take the uncle's money |
| 13 | WEALTH_ROADMAP | Arithmetic of $60M; trunk and three branches with dates; no-uncle base case; failure and restart scenarios |
| 14 | SOURCE_DATABASE | 1,979 graded source records (852 A · 255 B · 726 C · 104 D · 19 E · 23 U) |
| 15 | INDEPENDENT_EXECUTION_HANDBOOK | Actions only you can take; weekly operating system; compliance; how to update models; how to judge new ideas |
| — | DEEP_DIVES | 18 full deep dives (F01–F10, C01–C03, R01–R05), ~7–10k words each |

## Evidence grades used everywhere
| Grade | Meaning |
|---|---|
| A | Primary: statute, regulator, government data, SEC filing |
| B | Association or academic research |
| C | Press or company page |
| D | Forum or listing |
| E | Estimate (the model's or the analyst's) |
| U | Unknown or could not be retrieved |

**Every close rate, churn rate, founder-hours figure and accepted price in the models is E.** The $1,000 tests exist to replace those estimates with your own measurements.

## What was not done (by your instruction)
- No outreach was sent.
- Nothing was bought.
- No business was registered.
- No money was spent.
- No commitment was made.

One disclosure: two research teams viewed about 70 Upwork postings **read-only** through your connected Upwork account before connector use was stopped. Nothing was posted or changed, and those figures were excluded from the economics. See 01, Limitations.

## Where the raw work lives
| Location | What it holds |
|---|---|
| `research/teams/T01…T27/` | Each team's records (`opportunities.jsonl`), sources and compiled report |
| `research/screening/` | Blind packets, blind scores, combination, selection and the parked-idea re-score |
| `research/deep_dives/<ID>/` | `deep_dive.json`, `model_spec.json`, sources, prospects, analyst summary, red-team critique and response |
| `research/red_team/RT1…RT5/` | Auditor reports, structured findings and input corrections |
| `research/PROGRESS_LEDGER.md` | Dated log of what was done and when |
| `tools/` | Every script used to score, select, model, verify and compile. Rerun `build_all_models.py`, `decision_table.py`, `sensitivity.py` and `build_databases.py` to regenerate the outputs |
