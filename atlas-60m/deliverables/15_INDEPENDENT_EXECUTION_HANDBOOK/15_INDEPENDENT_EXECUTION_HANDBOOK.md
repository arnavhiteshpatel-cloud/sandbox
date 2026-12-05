# 15 — Independent execution handbook

This handbook is for running Atlas without this project's agents. It covers:
- how to run the tests;
- how to keep honest records;
- how to update the models with real data;
- how to judge new ideas the same way this project did;
- which actions need the founder's own decision.

## 1. Actions only the founder can take (nothing here was done for you)
None of the following were done during this project, and none should be done by anyone acting for you. Each needs your own decision.

| Action | When | Cost (verify current fees) | Notes |
|---|---|---|---|
| Send any outreach (calls, emails, LinkedIn, visits) | Day 1 of the chosen test | — | Read the compliance checklist in section 4 first |
| Buy domains, software and data tools | Day 1–14 | ~$300–500 of the $1,000 test | Monthly plans only; cancel on a kill decision |
| Register an Illinois LLC | **After the first paid customer**, not before | Illinois SOS filing fee (verify on ilsos.gov; the project estimated ~$150) | A sole proprietorship is legal until then. Get an EIN (free, irs.gov) and a separate bank account on the day of the first payment |
| Buy insurance (general liability / E&O / cyber) | Only when a client asks for a certificate, or before handling client financial, health or payroll data | $160–5,000/yr depending on the option | F01, F08 and R03-type work needs E&O/cyber before the first client's data |
| Sit licence exams (P&C producer, Enrolled Agent, pesticide technician, etc.) | Per the roadmap | P&C ≈ $700 all-in; EA = 3 × $317 exam parts + $140 enrolment (IRS, A, F01-S007); PTIN $18.75 | Licences are options, not demand tests |
| Sign any contract, lease, loan or personal guarantee | Never before L5 in deliverable 12 | — | Have counsel review anything with a personal guarantee |
| Accept money from the uncle or anyone else | Only per deliverable 12 §4 | — | Gift letter; never to fund losses or make a deal bankable |

## 2. Weekly operating system (≈15 h/week in term)
| Day | Block | What |
|---|---|---|
| Sunday | 2 h | Build lists: 50–100 new prospects with a public contact route. Plan the week's touches. Review last week's metrics against targets. |
| Tue + Thu | 2 × 2 h | **Calling blocks** at the prospects' best hours (8:30–10:30am CT for East-Coast vendors; 7–9am or 4–6pm for trades owners). |
| Mon/Wed/Fri | 3 × 30 min | Replies, booking, follow-ups. |
| Wednesday | 1–2 h | Delivery and quality checks for live clients; invoicing. |
| Friday | 1.5–2 h | Discovery and proposal calls. |
| Saturday | 1 h (optional) | Admin: books, CRM hygiene. |
| Exam weeks | Pause | Pause outreach, keep delivery at the minimum. **Protect the science GPA: it is the one irreversible loss** (T25). |
| Breaks and summer | Full-time | Double the dials; run the summer tests full-time. |

## 3. Records that make the evidence real
Keep these from day 1. A backer, a lender or a later version of you will believe these and nothing else.
1. **CRM sheet.** One row per prospect: source, date of each touch, channel, outcome (no answer / conversation / meeting / proposal / won / lost), reason lost, price quoted, price accepted.
2. **Funnel counts per week:** touches → conversations → meetings → proposals → wins. Close rate per 100 conversations. Founder hours spent selling.
3. **Delivery log per client:** hours per month, deliverables, quality issues, client satisfaction note.
4. **Cohort retention table:** one row per signing month, with columns for months active. Monthly logo churn and revenue churn.
5. **Books:** separate bank account, monthly P&L (cash basis is fine at first), invoices and deposits matched.
6. **Decision journal:** each continue/pivot/kill decision with the numbers on the day, written before looking at how you feel about it.

## 4. Compliance checklist (applies to most outbound tests)
- **CAN-SPAM** (15 USC 7701; FTC guide). Applies to B2B email. Requirements: truthful headers and subjects; your physical postal address; a working opt-out honoured within 10 business days. Penalty up to $53,088 per email (A).
- **Gmail/Yahoo sender rules.** SPF and DKIM, plus DMARC for bulk senders; one-click unsubscribe; spam rate below 0.10%. Send from secondary domains, not your main one.
- **TCPA.** Dial manually. No autodialers or prerecorded messages to mobiles without consent. Honour do-not-call requests.
- **FTC Endorsement Guides and 16 CFR 465 (fake reviews/testimonials).** Never invent case studies, testimonials or customer counts. Never present AI-generated people as customers.
- **Data you handle:**
  - Client payroll and bank data (F01): written information-security plan (FTC Safeguards Rule for tax preparers).
  - Health data (F08): HIPAA Business Associate Agreement and risk analysis.
  - Insurance data (R03/F03): GLBA / Illinois insurance data-security rules.
- **26 USC 7216.** Never use tax-return information for any purpose other than preparing returns, including sourcing acquisitions or cross-selling, without the client's written consent in the IRS-prescribed form.
- **Licensed activity.** Do not discuss insurance coverage, give tax advice beyond your credential, or perform regulated inspections without the licence.

## 5. Updating the models with real data
1. Open the option's `<ID>_model_CORRECTED.xlsx` in `deliverables/08_FINANCIAL_MODELS/`.
2. In `Inputs`, overwrite the **Base** column with measured values once you have ≥20 data points. Pessimistic and Optimistic become your measured value ± its observed spread. Fields to replace:
   - `new_cust_per_seller_month`: your closes per month ÷ your selling FTE;
   - `monthly_churn`: from the cohort table;
   - `recurring_rev_per_cust_month`: accepted price;
   - `founder_delivery_capacity` and `customers_per_delivery_staff`: from the delivery log;
   - `variable_cost_pct`.
3. Read `Annual`, `Milestones` and `WhatMustBeTrue`. If the measured base cannot reach the next gate in deliverable 13 on time, that is a pivot signal, whatever the feeling.
4. To regenerate all models and the decision table from the JSON specs: `python3 tools/build_all_models.py` then `python3 tools/decision_table.py`. LibreOffice must be installed for the recalculation check.

## 6. Judging a new idea (the same method this project used)
1. **Write the record:** what it is, who pays, price evidence (with source and grade), how customers are acquired, what licence or capital it needs, and an estimate of year-3 owner income.
2. **Score it on both rubrics.** CAP: owner income 25, acquire customers 20, unit economics 20, time to revenue 15, capital efficiency 10, skills 10. ENT: wealth potential 25, prove demand cheaply 20, benefit from capital 20, sustainable profit 15, defensibility 10, feasibility 10. Score 0–10 against the anchors in `research/BRIEF.md`.
3. **Score it blind.** Ask someone who doesn't know whose idea it is. Self-scores in this project were inflated by +0.6 to +1.5 points.
4. **Check for disqualifying risks separately:** illegal, deceptive, requires an unavailable licence, or requires capital before proof.
5. **Build a model** from the template. Expect the first estimate of year-3 income to fall by ~40% once examined (this project's measured ratio: deep-dive ÷ blind estimate = 0.58).
6. **Design a $1,000 test.** It must make a stranger pay or sign. Pre-register continue/pivot/kill numbers.
7. **Red-team it.** Ask someone to argue it fails, and answer each point with evidence.

## 7. Governance
- **Independent adviser.** Hold a monthly 45-minute review with someone who is neither the uncle nor a customer: a SCORE mentor, a professor of entrepreneurship, or a local business owner. Bring the CRM, the cohort table and the decision journal.
- **The uncle sees the same metrics quarterly.** He does not set the thresholds. Thresholds are written in advance (deliverable 12 §1).
- **Red flags that mean stop and reassess:**
  - working more than 20 h/week on the business during term two months running;
  - science GPA below 3.7 in any term while the medicine option is held;
  - any compliance complaint;
  - any request to sign a personal guarantee;
  - spending beyond the pre-registered budget.

## 8. Where everything is
| Need | File |
|---|---|
| The decision and answers to the 11 questions | `deliverables/01_EXECUTIVE_DECISION_REPORT/` |
| What to do on day 1 and every day for 90 days | `deliverables/10_PRIMARY_BUSINESS_LAUNCH_KIT/` and `11_CAPITAL_GENERATION_LAUNCH_KIT/` |
| Every idea examined, with scores | `deliverables/02_MASTER_OPPORTUNITY_DATABASE/` |
| Models | `deliverables/08_FINANCIAL_MODELS/` (start with the README) |
| What the auditors found | `deliverables/09_INDEPENDENT_RED_TEAM_AUDIT/` |
| Proof before capital | `deliverables/12_INVESTOR_READINESS_PLAYBOOK/` |
| Path to $60M and failure scenarios | `deliverables/13_WEALTH_ROADMAP/` |
| Every source with its grade | `deliverables/14_SOURCE_DATABASE/` |
| Full deep dives | `deliverables/DEEP_DIVES/` |
| Raw team research | `research/teams/T01…T27/` |
