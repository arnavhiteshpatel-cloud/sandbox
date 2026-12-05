# 01 Executive decision report: Operation Profit Engine

Date: 2026-12-05. Every claim below links back to labelled evidence (verified / observed / third_party / estimated / unknown) in the master database (02) and the team findings. This project spent no money and contacted no one: nothing was sent, published, bought, bid on or registered.

## The answer in five lines
1. **Build: Atlas, dealer-led.** It is the only opportunity that survived an independent red team with a BUILD AND LAUNCH verdict (RT3, 70/100). Base-case owner income is about $37k in year 1 and about $336k in year 5 (estimates, dashboard 10). The conservative case never reaches $300k.
2. **Category A (automated income): nothing qualifies to build and launch.** The best candidates are two cheap validation tests. The stronger is E02 certified payroll: the free converter is built and ready to publish on your approval. The weaker is E01 refrigerant logs. Neither has evidence yet that it reaches $200/mo at ≤5 h/week.
3. **The data and lead businesses were rejected as products.** The obvious angles are already sold: trucking authority leads at $79–249/mo, permit alerts at $75–125/mo, DROP compliance tooling. The Signal Engine is still useful, but as Atlas's internal prospecting tool.
4. **The procurement reseller and a $25–100k SaaS purchase were both rejected as Category B** (RT3). Procurement is margin- and capital-capped and carries CMMC and False Claims Act risk. A SaaS purchase cannot reach your income target, and Atlas earns more per dollar.
5. **$1–3M EBITDA is not credible within 5 years on $100k** for anything found here. Atlas would need 25–60 productive reps, or funding the deals itself with a credit facility.

## What was done
- **8 research teams** covered 13 verticals (A–M) and produced **80 opportunities** with 271 evidence items and 140 priced competitors.
- **3 independent red teams** inspected primary evidence:

  | Red team | Covered | Result |
  |---|---|---|
  | RT1 | DROP compliance, benchmarking rescue | Both rejected |
  | RT2 | Trucking leads, permit alerts | Both rejected |
  | RT3 | Atlas, procurement reseller, micro-SaaS purchase | Atlas built; the other two rejected |

- **Verdicts:** 50 opportunities rejected; 23 survive in some form; 13 are ranked in 03.
- **5 working systems** were built and tested (05). An independent technical audit found 1 critical and 13 major defects. The auditor's re-check confirmed 20 of 22 findings fixed and found 8 smaller new issues. Those and the 2 partial fixes were then fixed with tests, but have not been re-checked independently (09 §C).

| System | Purpose |
|---|---|
| Signal Engine | Live public-data lead engine, 6 states, 5 sources |
| Atlas Workbench | Offline broker tool with 36 real funders |
| eCPR converter | Output validates against California DIR's schema |
| Acquisition evaluator | Max-bid and screening calculations for business purchases |
| Opportunity DB builder | Builds the master database |

- **Interactive financial dashboard** (10): four scenario models with adjustable inputs.

## Decisions for you

| # | Decision | Recommendation | Cost | Reversible? |
|---|---|---|---|---|
| 1 | Run Atlas dealer-led per the 30-day plan (11) | **Yes** | ~$0–500 in month 1 | Yes |
| 2 | Missouri broker registration + $10k surety bond | Ask counsel first: it may not apply to lease-only or purchase-money-only brokers | Bond premium ≈ $100–300/yr (est.) | Yes |
| 3 | Approve sending the dealer emails (drafts in 07) | Yes, personalised, from your own mailbox | $0 | Messages can't be unsent |
| 4 | Publish the free eCPR converter (E02 test) | Yes, before the 2027-01-13 V1 cut-off | ≤ $12/yr | Yes |
| 5 | Signal Engine 300-lead side test | Yes, by hand, email only; stop at < 2 funded deals | Owner time ≈ 27 h/month (est.) | Yes |
| 6 | Any acquisition | No, unless a listing passes the evaluator | — | — |

## Final selections (the six the brief asked for)

| Selection | Pick | Verdict |
|---|---|---|
| Strongest low-maintenance | E02 certified-payroll bridge | VALIDATE WITH A LOW-COST EXPERIMENT. **No Category A opportunity qualifies for BUILD AND LAUNCH.** |
| Alternative low-maintenance | E01 refrigerant leak-rate log | VALIDATE WITH A LOW-COST EXPERIMENT |
| Strongest scalable | Atlas brokerage, dealer-led | **BUILD AND LAUNCH** |
| Most valuable intelligence system | Signal Engine | SUITABLE FOR ATLAS ONLY. Not saleable (RT2) |
| Strongest acquisition | **None qualifies.** F-02 opportunistic screening only | PROMISING BUT REQUIRES MORE EVIDENCE |
| Most unconventional credible | M04 contractor-paid inspection-report portal | PROMISING BUT REQUIRES MORE EVIDENCE |

## Atlas in numbers (estimates; adjust in dashboard 10)
- **Per deal:** about $3,000 net revenue (4–6 points on a $40–75k ticket); no inventory, no credit risk.
- **Owner EBITDA by year:**

  | Case | Y1 | Y3 | Y5 |
  |---|---|---|---|
  | Base | $37k | $168k | $336k |
  | Conservative | −$2k | $67k | $95k |
  | Optimistic | $112k | $390k | $791k |

- **Assumptions:** reps are 1099, paid 40%, ramp for 6 months, and about half fail.
- **What decides the outcome:** deals per rep (2.5 vs 4 a month moves Y5 from $336k to $142k), net revenue per deal (±$1k moves Y5 by ±$209k), and funded deals per active dealer. The last one is unmeasured and is what the 30-day plan tests first.
- **Maximum realistic loss:** $40–75k out of pocket.

## Biggest uncertainties
1. **Dealer and rep productivity.** No public data exists. Only your own outreach will tell.
2. **Compliance:** California AB 2116 (a broker licence from 2028?), plus Utah, Georgia and Kansas statute text. Official sites blocked automated reading, so these are labelled third_party.
3. **E02 demand** in a crowded field.
4. **Gaps in the research itself.** The shared web-search budget ran out mid-project, and several review and forum sites returned 403, so first-hand customer complaint evidence is thin.

## What not to do (saves money)
- Do not sell lead lists, permit alerts, trucking-authority feeds or surplus alerts. Each is already sold cheaply.
- Do not buy a procurement course or start DLA/DIBBS quoting.
- Do not build marketplace apps hoping for discovery. The median paid Jira Cloud app has 3 installs.
- Do not buy a business under $5k, or any listing whose financials you cannot verify read-only.
- Do not market to sole proprietors from public filings, or autodial cell numbers.

## Where everything is
| Deliverable | Contents |
|---|---|
| 02 | Master database |
| 03 | Ranked opportunities |
| 04 | Finalists and verdicts |
| 05 | Software |
| 06 | Data dictionary and provenance |
| 07 | Outreach drafts |
| 08 | Atlas package |
| 09 | Audit |
| 10 | Dashboard |
| 11 | First 30 days |
| 12 | Handoff |
