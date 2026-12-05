# T25_medicine_vs_entrepreneurship: team report

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

**T25 — Medicine vs entrepreneurship (condensed report; REPORT.md was blocked, as the coordinator anticipated)**

Files in /home/user/sandbox/atlas-60m/research/teams/T25_medicine_vs_entrepreneurship/:
- opportunities.jsonl: 13 career-pathway records, each with net_worth_at_50_usd.
- sources.jsonl: 31 sources.
- model_networth.py: Monte Carlo, seeded.
- model_output.txt.

**Method.** I got about 12 web searches before the shared search budget ran out. I then made about 35 direct fetches of primary pages and downloads. I did not reach the 40+ searches the brief asked for.
- Read directly: the NRMP 2026 Charting Outcomes PDF, AAMC Table A-23, BLS employment and wage data, BLS business-survival tables, the SCF 2022 microdata (my own weighted calculations), and the AMA and Doximity reports.
- Not verified (U): Medscape wealth report (paywalled), resident stipends, ASC and aesthetic-practice economics, finance and consulting pay, and Hamilton (2000).

All figures are real 2026 dollars. $60M nominal in 2057 equals about $27.9M real at 2.5% inflation.

**Key facts**
- **Admission:** 54,699 applicants and 23,440 matriculants in 2025, about 43% (S001). By stats: GPA ≥3.8 with MCAT 514–517 gives 75%; 510–513 gives 67%; GPA 3.4–3.59 with MCAT 506–509 gives 34% (S022).
  - Assumption: P(he becomes a practising physician) ≈ 0.56.
- **Specialty match, 2026, US MD seniors who ranked it first (S002):**

| Specialty | Matched / applied | Rate |
|---|---|---|
| Integrated plastics | 208/318 | 65.4% |
| Dermatology | 455/727 | 62.6% |
| Orthopaedics | 765/1,108 | 69.0% |
| Family medicine | — | 99.1% |

  - From today, P(he becomes a plastic surgeon) ≈ 15–20% (E).
- **Timeline:** MD at about 26–27, first attending paycheck at about 30 (primary care) to 33–34 (plastics/neurosurgery).
- **Earnings forgone ages 22–33:** about $1.2–1.8M gross versus a sales peer (S012).
- **Cost and debt:** 4-year cost of attendance $298k public / $408k private (S018). Class of 2025 debt: mean $223k, median $200–215k (S017).
- **New loan rule (S026, grade C):** P.L. 119-21 ended Grad PLUS and capped federal loans at $50k a year and $200k total from July 2026. Any gap must come from private loans or family.
- **Pay, 2025 (Doximity, S023):** neurosurgery $829k, orthopaedics $697k, plastics $626k, dermatology $498k, family medicine $325k. Medscape is lower: plastics $554k (S021).
- **Headwinds:**
  - Medicare physician pay is down 33% in real terms since 2001 (S004).
  - Private-practice share fell from 60.1% to 42.2% between 2012 and 2024 (S003).
  - Burnout ran 45–56% in 2021–24 (S024).
- **Physician wealth:** 45–54-year-olds with a professional degree have median net worth $1.66M and p90 $5.5M; only 1.7% hold ≥$24M in 2022 dollars (S013). In Medscape's 2019 survey, only about 2% of physicians aged 45–49 had more than $5M (S025).
- **Where $60M-scale wealth sits:** the top 1% of US families starts at $14.9M; 77% of them actively run a business and 53% are self-employed. Only 0.13% of families have ≥$60M (S013).
- **Base rates for founders:** half of new establishments close within 5 years (S008). The median sole-proprietor business has zero net value (S014). About 75% of VC-backed founders get nothing at exit (S005). The average founder of a top 0.1% growth firm is 45 (S007).

**Modelled net worth at 50 ($M, real) and P(≥$60M nominal)**

| Path | p10 / p50 / p90 | P($60M) |
|---|---|---|
| (a) Medicine only, employed (from today) | 0.19 / 1.13 / 3.44 | ~0% |
| (a) If he reaches a high-pay surgical specialty | 1.09 / 2.35 / 4.79 | ~0% |
| (b) Medicine + practice/ASC ownership + aggressive investing | 0.18 / 1.71 / 8.2 | 1.4% |
| (b) Same, if he becomes a physician | 1.14 / 3.76 / 11.8 | 2.5% |
| (c) Pure entrepreneurship from 19 | 0.40 / 1.58 / 10.7 | 3.9% |
| (d) Sales career, then a business at ~28 | 0.71 / 2.02 / 12.9 | 4.6% |
| **(e) Dual track with decision gates** | **0.74 / 2.62 / 12.7** | **4.2%** |
| (f) MD, then healthcare venture or PE | 0.18 / 1.12 / 4.8 | 2.2% |
| (g) CRNA / PA | 0.22 / 0.90 / 2.2 | 0% |
| (g) Investment banking to PE (inputs unverified) | 0.18 / 0.99 / 5.6 | 1.3% |
| (g) Consulting | 0.18 / 0.95 / 3.9 | ~0% |

How the model works:
- **Medicine paths:**
  - Physicians earn the Doximity tier figure with real pay drifting down 0.5% a year.
  - Tax is about 41% at the top.
  - Spending is $55k plus 55% of after-tax income above that.
  - Debt is $300k at 4.5% real; investments return 5% real (16% volatility).
- **Business paths:**
  - The business outcome falls into one of five size tiers, from failure to large. I anchored the tier odds to SCF data on college-educated self-employed 45–54-year-olds.
  - I halved the SCF odds because those are survivors, not everyone who tries.
  - I then scaled them up 1.3× for founder quality.
- **Dual track:** 20% of runs pass the business gate, and that group has a 7.6% chance of $60M. The rest go to medicine a year later (P(MD) 0.54), or into sales then business if they don't get in.
- **Sensitivity:** with the "scaled" and "large" tier odds halved or raised by 50%, the ranking holds. The dual track and sales-then-business stay on top (2.1–6.9%), ahead of pure entrepreneurship and then medicine with ownership. Employed medicine stays at about 0%.
- **Why employed medicine can't get there:** saving about $200k a year for about 17 years would need roughly 15% real annual returns to reach $28M.

**The uncle: replicable or survivorship?** The structure is replicable; the outcome is a tail event.
- Even $1.5M a year of owner income, half saved for 25 years at 7% real, gives about $47M. Going past $100M needs equity: owned businesses sold at a multiple, leveraged property, or PE.
- His career also rode tailwinds that are gone: higher real fees, a dominant private-practice model, and a 40-year fall in interest rates.
- Fewer than 2% of professional-degree households reach about $28M.
- The wealth came from the ownership and investing layer, not from surgery itself. That layer can be learned now, without the 14-year training lag, and it is exactly what his backing is conditional on.
- His >$100M is reported, not verified (U).

**Recommendation.** Keep the premed option while testing a business with explicit gates. Holding the option is nearly free until the MCAT and application stage, and expensive after medical school starts. The business test produces the most useful information available. In the model this path has the highest p10 and p50 of any path, with a tail within about 0.4 points of the best. Don't drop premed now, and don't commit to medicine-only.

**Decision gates** (dates assume he is a sophomore; shift one year if he is a freshman):
- **G0, now to January 2027:**
  - Spend at most 15 hours a week on the business.
  - Have 50 or more customer conversations and land the first paying customer within 90 days.
  - Protect a science GPA of at least 3.7; GPA is the one irreversible loss.
- **G1, June 2027:**
  - Business: at least $3k a month in revenue plus a repeatable way to win customers, otherwise pivot once.
  - Premed: take the free AAMC practice MCAT.
- **G2, December 2027 to March 2028:**
  - If contribution profit is at least $5k a month and growing at least 10% a month, skip the spring MCAT and keep building.
  - Otherwise take the MCAT between January and May 2028; the target is at least 511.
- **G3, June 2028 (applications open for 2029 entry):**
  - If profit is at least $15k a month, or he has arm's-length outside investment, don't apply.
  - Otherwise apply broadly to MD and DO schools.
- **G4, June 2029:** one final application cycle with a gap year. After that, stop holding the medicine option.
- **Accountability:** write the thresholds down now and review them monthly with an independent adviser, not the uncle.

**Biggest surprise.** Even if he gets into plastic surgery, staying employed gives essentially 0% odds of $60M. In the SCF data, the wealthiest group is professionals who also own businesses. So "MD versus business" is a false choice: ownership is what drives the outcome.

**Biggest uncertainty.** The odds for each business size tier are my own estimates (E), and the 2.5–5% tail figures move nearly in proportion to them. ASC and aesthetic-practice economics, and finance pay, are unverified.
