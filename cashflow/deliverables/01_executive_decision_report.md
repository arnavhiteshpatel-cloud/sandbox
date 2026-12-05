# 01: Executive decision report, Operation Cashflow

**Goal:** at least $250 a month of sustainable **net** profit, to fund a $200 a month AI subscription.
- Ideally under 3 h a week, at most 5.
- Preferably under $50 to start.
- First revenue within about 30 days.
- Must run without the subscription.

**Bottom line**
- No lead earned **BUILD AND LAUNCH**.
- The best plan anyone near a plasma centre can start this week is **plasma donation plus paid user-research studies**: $0 up front, about 4.5 h a week. It has about a 46% chance of netting ≥$250 a month after a 25% tax set-aside at 12 months, 60% of ≥$200, and about 68% in the first month thanks to new-donor bonuses.
- **If you have a spare room you may rent, a lodger is the strongest single option**: about 0.5 h a week, about a 73% chance alone, about 81–86% combined with plasma. It is conditional, and it carries real tenant-law and insurance risk.
- All figures are ESTIMATES from red-team inputs. The one-page version is 13.

## What was done

1. **Research.**
   - 15 research teams (A–O) surveyed places where money already changes hands: intermediation, resale, marketplace gaps, buyer demand, digital fulfilment, data transformation, affiliate, intelligence, app ecosystems, royalties, small-business outsourcing, revenue share, physical distribution, incentives, and unconventional mechanisms.
   - Three follow-up waves deepened the strongest leads: the card buylist (C2, W2), paid participation (W3a), and owner assets (W3b).
   - **Result:** 382 opportunities, 546 evidence items, each labelled VERIFIED / OBSERVED / THIRD-PARTY / ESTIMATED / UNKNOWN (02, 03).
2. **Red teams.** Five red teams (RT1–RT5), each told to try to reject, reviewed 29 leads (05).
   - 6 VALIDATE WITH A LOW-COST EXPERIMENT, including 2 conditional on eligibility or assets.
   - 5 PROMISING (one is a duplicate listing of another).
   - 18 REJECT.
   - In the full database: 7 validate, 28 promising, 347 reject. The extra validate is W2-01, merged into C-03. 12 lists every rejection with its reason.
3. **Modelling.** A Monte Carlo portfolio model at 30, 60, 90, 180 and 365 days, with correlated risks, one-time failure losses, and before- and after-tax views (06).
4. **Build.** All local, standard-library Python, with no paid APIs (08, 09):
   - a cashflow ledger that keeps score, sets tax aside and enforces each stream's stop rules and the plasma spacing law;
   - a buylist scanner for the free card test;
   - the portfolio model;
   - the database builder.
5. **Audit.** An independent audit found 28 defects, two critical; all were fixed. A second independent audit then re-checked (`audit/`).

## Ranked result

See 04 for the full ranking and 07 for how each stream finds its payer.

**Available to most owners**

| # | Lead | Verdict | Net/month at 12 mo, base (before tax) | h/wk | Why it ranks here |
|---|---|---|---|---|---|
| 1 | Plasma donation (N-01) | VALIDATE | $340 | 3.5 | Payer waiting; published new-donor offers of $500–800 in month 1; $0 to start |
| 2 | Paid user research (N-02) | VALIDATE (supplement) | $120 | 1.0 | About $100/h when picked, but most applications go nowhere |
| 3 | Card buylist spread (C-03) | VALIDATE (free Stage A only) | $90 | 2.5 | Real, verified spread, but thin after per-seller shipping. Stage A is expected to KILL |
| 4 | Payroll referral panel (G-01) | VALIDATE ($0 add-on) | $40 | 0.4 | Real payouts; traffic unproven |
| 5 | WordPress care, warm network only (K-01) | PROMISING | $150 | 1.0 | Only if you personally know 10+ site owners |

**Conditional**

| # | Lead | Verdict | Net/month at 12 mo, base (before tax) | h/wk | Why it ranks here |
|---|---|---|---|---|---|
| 1 | Lodger (W3b-05) | VALIDATE | $520 | 0.5 | Best $/hour of anything found; needs a rentable spare room |
| 2 | Sperm donation (W3a-01) | VALIDATE | $650 if accepted | 2.0 | Only for eligible men near a bank; under 4% are accepted |
| 3 | Neighbor storage (O-02) / Sniffspot (O-01) | PROMISING | $100 / $175 | 0.25 / 1.5 | Only with spare space or a fenced yard |

## Customer acquisition: the deciding factor

The streams that survived have **no selling step**: a plasma centre, a research panel, a buylist, a room-search site or a sperm bank brings the payer. Every idea that needed you to find and persuade buyers failed red-team review. Examples:
- **E-rate briefs:** the only channel was barred by USAC's terms.
- **Accounting migrations:** buyers want accountants.
- **Garmin, Canva and JetBrains add-ons:** crowded marketplaces with no discovery.
- **Federal transcription:** about 3–5 winnable notices a year.

That is the main lesson of this mission, and it repeats the earlier Profit Engine finding: "built first, no buyer channel".

## Money

**Cash**
- The recommended plan needs **$0 up front**.
- The lodger needs about $300 before first rent.
- The card test's Stage B, only if Stage A passes, needs about $350 at checkout, with a maximum loss of about $150.
- No working capital is needed.

**Net, not revenue.** Every figure counts:
- platform fees: Respondent 5%, Mana Pool 4.2% plus $1.35 per seller, Sniffspot about 24%, Neighbor 4.9% + $0.30;
- shipping both ways, sales tax on purchases, and grading downgrades;
- expected failure losses.

The after-tax views apply a 25% placeholder set-aside.

**$/hour, before tax, base case**

| Stream | About $/hour |
|---|---|
| Plasma | $22 |
| User research | $28 |
| Card buylist | $8 |
| Sperm donation, if accepted | $75 |
| Lodger | mostly a return on the room, not on time |

**Correlated risks**
- One health problem can stop plasma and donation together.
- Not owning property removes the lodger, Neighbor and Sniffspot together.
- Plasma operators tend to cut pay together.

## Decisions for you

Each needs your explicit approval under your rules. Full list with timings in 10.

| Decision | Cost | Time | Reversible? |
|---|---|---|---|
| Start plasma donation | $0 | 3.5 h/week | Yes |
| Create two research-panel accounts | $0 | 2 h, then 1 h/week | Yes |
| Ask your insurer about a lodger, then list a room | $0 to list; about $300 before first rent | 1 h, then about 0.5 h/week | Yes until an agreement is signed |
| Apply as a sperm donor (only if eligible) | $0 | 20 min, then about 2 h/week | Yes |
| Card test Stage B (only if Stage A passes) | about $350 | about 2.5 h/week | Partly |
| Publish the eCPR converter with the disclosed referral panel | about $12/year | 2–3 h | Yes |
| List spare space on Neighbor or Sniffspot | $0 | 1–2 h | Yes |

## Integrity notes

- **One terms breach, disclosed and removed.** During review, red team RT1 fetched 409 Mana Pool card pages, which Mana Pool's Terms forbid. The pages, the derived data and the scripts were removed, and those findings are not used. The scanner uses only Mana Pool's published price feeds (05).
- **Owner details aren't assumed.** Some research agents assumed the owner's sex. That was corrected: the owner's sex and gender are unknown, and sex-dependent options are stated as conditions.
- **No fabricated figures.** No customer counts, sales or testimonials are fabricated. Where a figure is an estimate, it says so.
- **Nothing outward-facing has been done.** No account was created, no message sent, no listing published, no money spent and no trade placed.

## Deliverables index

| # | File |
|---|---|
| 01 | this report |
| 02 | `02_master_opportunity_database/` (SQLite, CSV, XLSX) |
| 03 | `03_research_findings.md` |
| 04 | `04_ranked_comparison.md` |
| 05 | `05_red_team_reports.md` (+ `redteam/*/report.txt`) |
| 06 | `06_financial_models.md` (+ `06_financial_models/`) |
| 07 | `07_customer_acquisition_plans.md` |
| 08 | `08_software.md` |
| 09 | `09_install_and_deploy.md` |
| 10 | `10_first_30_days.md` |
| 11 | `11_maintenance_without_claude.md` |
| 12 | `12_rejected_opportunities.md` |
| 13 | `13_final_decision.md` |
