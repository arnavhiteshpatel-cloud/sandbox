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


## A. Every option: red-team verdict, analyst response and corrected numbers

Analyst base = deep-dive analyst's original inputs. Corrected = red-team input corrections + coordinator harmonisation (08 README). Year-3 SDE shown for the student founder; full-time = founder full-time from year 2. 'Analyst revised' is the analyst's own number after reading the critique (free text, E).

| ID | Red-team verdict | Analyst response | Analyst base y3 | Corrected y3 (student) | Corrected y10 (student) | Corrected y3 (full-time) | Analyst revised y3 |
|---|---|---|---|---|---|---|---|
| C01 | RT4: FAILS (as primary) | partially accept | $20k | $11k | $7k | $40k | ≈ $11.5k (student, corrected); range ≈ $15–19k if commissions prove to |
| C02 | RT4: FAILS (as primary) | partially accept | $30k | $60k | $60k | $128k | 59000 |
| C03 | RT4: FAILS (as primary) | partially accept | $21k | $15k | $40k | $40k | $15.0k (corrected student base: founder 0.25/0.30 FTE, fractional deli |
| F01 | RT1: SURVIVES WITH MAJOR REVISIONS | partially accept | $65k | $40k | $284k | $83k | ~$35k SDE in year 3 for the student founder (range $30-40k; ~$5-10k af |
| F02 | RT3: FAILS (as primary) | accept | $1k | $-6k | $1k | $4k | About -$6k (corrected student base: -$5,966 in year 3, -$2.4k in year  |
| F03 | RT3: SURVIVES WITH MAJOR REVISIONS | partially accept | $42k | $7k | $30k | $23k | Stays-premed base (the true base): ~$6.5k (red-team inputs) to ~$9.7k  |
| F04 | RT1: FAILS (as primary) | partially accept | $51k | $63k | $87k | $101k | $55,000 (range $45-65k). The RT-corrected run gives $60k at an unverif |
| F05 | RT1: FAILS (as primary) | partially accept | $40k | $35k | $48k | $67k | ~$30-35k SDE in year 3 as a premed student (corrected row: $34.6k; ~9  |
| F06 | RT2: FAILS (as primary) | partially accept | $26k | $10k | $5k | $21k | ~$10k (range $5-15k) as a premed student at 0.25-0.30 FTE; ~$20k if fu |
| F07 | RT2: FAILS (as primary) | accept | $35k | $10k | $33k | $34k | ≈ $10k (range −$5k to +$25k) for the student case, pipette/balance onl |
| F08 | RT2: SURVIVES WITH MAJOR REVISIONS | partially accept | $34k | $-5k | $342k | $45k | About −$7k (accepting the harmonised table: student founder, scripted  |
| F09 | RT1: FAILS (as primary) | partially accept | $9k | $33k | $72k | $67k | ~$31k SDE in year 3 (student base: selling 0.25/0.30 FTE, ~17 accounts |
| F10 | RT3: FAILS (as primary) | partially accept | $-2k | $-2k | $405k | $-2k | About -$2,400 business SDE in year 3 (Dec 2029, age ~22): no business  |

## B. Stage-2 selection-bias check (RT4 finding)

RT4 found Stage 2 admitted only team-ADVANCE records. The coordinator sent the 40 highest author-scored PARK business records, anonymised and shuffled, to both blind scorers on the original calibration (tools/park_combine.py). Mean author-minus-blind gap for these PARK records: +0.586 (ADVANCE records: about +0.85). Records that would have entered Stage 3 (rank among the original 76):

| ID | Name | Blind combined | Would-be rank | Disposition |
|---|---|---|---|---|
| T14-004 | Google LSA + search-ads management for home-service contractors (performance-tilted retain | 5.88 | 5 | Same model as F05 (Google LSA for contractors): no new deep dive |
| T27-009 | Organic chemistry / MCAT small-group tutoring for premeds, scaled into a boutique tutoring | 5.35 | 18 | Distinct: deep-dived as R04 |
| T05-004 | Obsolete/hard-to-find industrial automation & MRO parts sourcing, PO-first (Central IL pla | 5.34 | 19 | Distinct: deep-dived as R05 |
| T04-018 | Outsourced agency operations service: renewal remarketing, certificates, AMS data cleanup  | 5.22 | 23 | Merged into R03 (insurance-agency back office) |
| T23-004 | Buy-and-build of retiring tax/bookkeeping practices in downstate Illinois (non-attest) | 5.17 | 26 | Practice acquisition = F01's long-term path; covered in 13 roadmap |
| T22-008 | Bookkeeping/payroll/tax-prep practice acquisition (non-attest) roll-up | 5.04 | 34 | Practice acquisition = F01's long-term path; covered in 13 roadmap |
| T21-018 | Later-stage acquisition of a retiring owner's fire-equipment or calibration/certification  | 4.97 | 38 | Fire/calibration acquisition = F02/F07 acquisition leg (RT3 deal table) |
| T22-002 | Fire & life-safety inspection/testing company (extinguisher, sprinkler, alarm) acquisition | 4.92 | 40 | Fire/life-safety acquisition = F02 acquisition leg (RT3 deal table) |
| T14-010 | Outbound infrastructure / 'GTM engineering' service (domains, inboxes, Clay enrichment wor | 4.88 | 43 | Outbound infrastructure service: commodity, below F04 on both scorers' rationale; not deep-dived |
| T13-014 | Upwork/marketplace-first PPC freelancer that productises into a micro-agency | 4.81 | 46 | Upwork PPC freelancing: a wage; not deep-dived |

## C. The five red-team reports (verbatim as compiled)

## RT1 red-team report


### RT1 red-team report: F01, F05, F04, F09

**Verdicts:**
- **F01** (bookkeeping, payroll admin and tax for trades firms): survives with major revisions. Ranked first.
- **F05** (flat-fee Google Local Services Ads management for contractors): fails as a primary business. Ranked second.
- **F09** (small-commercial janitorial, Champaign-Urbana): fails as a primary business. Ranked third.
- **F04** (pay-per-held-meeting appointment setting for lab-equipment vendors): fails as a primary business. Ranked fourth.

None of them fails entirely: each still works as a cheap, real-money demand test. Only F01 has economics that outside capital could improve. Correcting the inputs cuts F01's base year-3 owner earnings (SDE) from $65k to about $32k. It turns the staffed base cases of F05, F04 and F09 cash-negative.

#### Method
- I re-ran `tools/build_model.py simulate()` on all four `model_spec.json` files and reproduced the figures in `comparison_metrics.json`.
- I then ran sensitivities with my corrected inputs, and worked out what book of clients a hired seller can sustain once churn is applied (new clients per month ÷ monthly churn).
- I opened the primary sources directly: the Paychex FY2026 10-K and the USA TODAY Co. (LocaliQ) FY2025 10-K on EDGAR, the IRS 1120-S and W-2 instructions, the IRS Enrolled Agent FAQ, the UIUC Spring 2027 calendar, Google's LSA bidding and screening help pages, the Pilot, QuickBooks Live and WebFX pricing pages, AgencyAnalytics 2026 and 26 USC 6694.
- Several fetches failed and are logged as grade U: Gusto (403), Artisan (no prices shown), AAMC MCAT dates (404), the Hiscox embezzlement study (402), and two janitorial-churn pages (500/404).
- I contacted no one and signed up for nothing.

---

#### F01: SURVIVES WITH MAJOR REVISIONS (rank 1)

**Most damaging finding: the model leaves out the founder's tax-season hours.**
- He prepares every return himself, at about 6 hours each by the analyst's own operations table.
- The deadlines are fixed: W-2s are due Feb 1, 2027 and 1120-S returns in mid-March (A). The UIUC spring semester runs Jan 19 to May 13, 2027 (A). The Enrolled Agent exam cannot be taken in March or April (A).
- At about 30 clients that is roughly 180 hours in February to April, which is his whole term-time budget. Yet the model still has him selling at 0.5 of a full-time seller.
- Correcting this, plus churn and price (below), brings base year-3 SDE to about $32k (not $65k) and year 5 to about $46k. After charging him a market wage, year-3 profit is about $8k.

**Other criticisms:**
- **Churn of 1.5% a month is not conservative.** Paychex keeps only 82–83% of its payroll clients a year (A, FY2026 10-K), which is about 1.6% a month for a 50-year national brand on 30-day terms. I corrected base churn to 1.8% (pessimistic 2.5%).
- **(a) Trust.** He needs QuickBooks accountant access, a payroll admin role, bank feeds, employee SSNs and tax-information consent. A preparer who takes an unreasonable position owes at least $1,000 or 50% of the fee per return (26 USC 6694, A). No evidence shows owners will give this access to a 19-year-old. The test should count signed engagement letters with access actually granted within 14 days.
- **(e) AI pressure on price.** Pilot's $99 tier is cash-basis with a standard chart of accounts and no payroll or tax (C), so it cannot do job costing. The sharper threat is QuickBooks Live, which sells AI-backed "expert" bookkeeping inside the client's own software at an unpublished price.
- **Price.** The $500 blended price assumes most clients also buy their tax return from him. Most trades owners already have a CPA for that. I corrected the base to $425.
- **(f) Tax season.** This is the decisive operating problem, not a side note.

**(d) The $1,000 test.**
- It tests real money, but "continue" needs 5 retainers by day 90 while the model's base predicts about 1.5. The base case therefore lands in "pivot".
- The $350 price floor leaves about $67 a month per client after bookkeeper labour, so a pass at $350 is an economic fail.
- Churn cannot be observed in 90 days.
- **Fixes:** a $450 average-price floor, a 6-month retention gate, an access-granted metric, and no tax returns in the first season unless a contract EA signs them.

---

#### F05: FAILS (as primary) (rank 2)

**Most damaging finding: hiring does not pay at this churn.**
- A hired seller producing 1.4 clients a month can only sustain about 21–25 clients at 5.5–6.5% monthly churn.
- At a realistic $600 fee that book contributes about $5.0k a month against about $6.1k of rep cost. Even on the analyst's own $750 and 5.5% it is a thin $8.9k against $6.7k.

**Other criticisms:**
- **The $750 fee is too high for this entrant.**
  - It equals WebFX's floor for clients spending $100–5,000 a month, and WebFX says the norm is 10–20% of ad spend (C).
  - Google recommends a minimum budget of 10 leads a week on its default bidding mode (A). At $60–130 per lead that is about $2.6–5.6k a month of spend, so $750 is 15–30% of it.
  - Corrected base: $600.
- **Churn.** LocaliQ's "95% budget retention" comes with a 7% net drop in customers (A); the period of that figure is not defined in the passages I read. AgencyAnalytics' long client lifetimes come from surviving agencies with mostly referred clients (B). Its "85% referrals" is the share of agencies citing referrals, not the share of new business. Corrected base churn: 6.5%.
- **Founder time is double-counted.** The analyst's own 25 delivery hours a month supports about 5 clients, not 9.
- **(a) Trust** is low here: a Google manager-account link, and no money flows through him. This is F05's real advantage.
- **(e) Automation.** Google now credits bad leads automatically, has merged its badges, and automates bidding and Search ad matching (A). Management shrinks toward one-time setup.
- **(d) Test timing.** Google verification takes 3–4 weeks after documents are submitted (A), plus extra technician checks for HVAC, plumbing and electrical. Renewal at $700+ by day 90 would rest on about 30 days of winter lead data, not the 45 days the plan requires.

**Corrected base.** Founder-only, about 5–9 clients at about $600: a $30–60k a year student job. The staffed base loses money in the model.

---

#### F04: FAILS (as primary) (rank 4)

**Most damaging finding: on the analyst's own inputs, a hired account executive loses money.**
- Each executive's steady-state book is about 13 clients, contributing about $5.0k a month against about $9.1k of cost.
- With churn corrected to 10% the base case falls to about –$140k cumulative cash. A 30–90 day pilot cannot show closed instrument deals, and contracts are month-to-month.
- No named firm publishes per-meeting prices. Incumbents sell SDR seats, and SalesHive refuses per-meeting pricing because of disputes (C).

**Other criticisms:**
- **No local or real expertise edge.** Illinois has only 19 analytical-instrument establishments (A). His "science fluency" is that of an undergraduate. Many small instrument makers sell through distributors, a substitute the analyst did not examine.
- **(e) DIY and AI competition.** The DIY tool stack costs $100–400 a month. AI-SDR prices could not be verified (U).
- **Deliverability and law.** Delivery depends on high-volume cold email under Gmail's spam limits and CAN-SPAM, which has no B2B exception and fines of $53,088 per email (A).
- **(d) The $1,000 test.** "Continue" needs about 4x the base trajectory (2 clients against about 0.5). The free "proof" meetings blur the demand signal. The test never checks delivery by a hired SDR.

---

#### F09: FAILS (as primary) (rank 3)

**Most damaging finding: the base case needs outside money.**
- On the analyst's own base it needs about $81k of outside cash (trough around month 85) and loses money after a market wage in year 3 (–$10.9k).
- Using the BLS janitor median wage of $17.71 an hour (A) instead of the assumed $16.50 deepens the trough to about –$150–196k.
- The brief says backing must never be what makes an unprofitable business viable, so this base fails that rule.

**Other criticisms:**
- **Churn.** The 2.5% a month has no source; I could not find any janitorial churn figure either. Local competition is visible (A, from the analyst's sources):
  - a federal Urbana site drew 14 bids and was won by a Miami firm;
  - the county has 40 janitorial employers plus 372 one-person firms;
  - RamClean already runs W-2 crews with GPS inspections.
- **Time.** Cleaner call-outs clash with a premed schedule. Supervising 15 sites does not fit a 15-hour week; I corrected founder capacity to about 10 sites.
- **(d) The $1,000 test.** The founder cleans the first account himself, which flatters the margin unless his hours are costed. There is no working-capital criterion, although cash is what breaks the base case.

---

#### Cross-cutting findings
1. **Founder time is counted twice in all four models.** Each gives him 0.3–0.5 of a full-time seller plus his own delivery work. That is 20+ hours a week averaged over the year, which is effectively "premed in name only". Each base case should be presented as conditional on whether he stays premed.
2. **Every "continue" threshold is 2–6x above the model's own base-case trajectory.** So the base case lands in "pivot" every time, and no test can see churn, the variable that drives value in all four.
3. **(c) F01 and F05 are the same go-to-market.** They target the same roughly 200 Champaign County trades owners, and 8 named prospects appear in both lists. F01 dominates on retention (about 4x lower churn), on how useful capital is, and on exit path. F05 wins only on speed and trust. Run one, using F05-style free Google audits only as a door-opener.
4. **The model charges his market wage only on selling time, not on delivery hours.** "Profit after market wage" is therefore overstated in every year he delivers himself.

#### Ranking
1. **F01:** the only item with low churn backed by primary evidence, where outside capital (including buying retiring practices at about 1x revenue) can improve returns. It also gives the best deal-flow toward later buying a trades business.
2. **F05:** the best 60–90 day cash test, but a founder wage.
3. **F09:** real demand with A-grade local prices, but cash-negative and hostile to a premed schedule.
4. **F04:** no edge, no evidenced price, and hiring destroys value.

Files are in `/home/user/sandbox/atlas-60m/research/red_team/RT1/`:
- `red_team.json`
- `input_corrections.json`
- `sources.jsonl` (RT1-S001 to RT1-S021)

## RT2 red-team report


## RT2 red-team report: F07, F06, F08 (Atlas-60M)

**Verdicts:**
- **F07** (lab calibration → biosafety-cabinet certification): **FAILS (as primary)**
- **F06** (used lab-equipment recommerce): **FAILS (as primary)**
- **F08** (credentialing → billing for small practices): **SURVIVES WITH MAJOR REVISIONS**

**Ranking:** F08 > F07 > F06.

Corrected base case, year 3, using the project's own simulator with my input corrections:

| Item | Owner earnings (SDE) | After market wage | Analyst's SDE |
|---|---|---|---|
| F07 | ~$21k | ~−$4k | $35k |
| F06 | ~$20k | ~−$2.5k | $26k |
| F08 | ~−$11k | — | $34k |

All three are part-time wages in years 1–3, far below the $60M path. Only F08 (buying billing books on earn-out) and F07 (rolling up certifiers) have a path that absorbs capital, and both need years of proof first.

### F07: lab calibration → BSC certification. FAILS (as primary)

**Most damaging finding: the "local gap" is a measurement error.**
- The NSF directory has two searches, by physical location and by service location. The analyst used only the first; the 7 Illinois certifiers is correct for that.
- The service-location search returns **57 accredited certifiers serving Illinois** (A). They include Lewis Testing and CBRE in Indianapolis (about 2 h from Champaign, closer than Chicago), Winergy in Fort Wayne, Integra in Ohio (names Illinois explicitly), Quality Air in Michigan, plus Wisconsin firms, TSS and ENV.
- UIUC's DRS page says department safety contacts already "coordinate the certification of BSCs with a qualified vendor". DRS also keeps a list of vendors who have certified on campus, plus a cabinet database that sends expiry reminders (B).
- So the cabinets are already certified every year by routed incumbents. The gap is distance from current vendors, not unmet demand. A new entrant has to displace someone on price or service.

**Is the accreditation path achievable?**
- 6 of the 7 Illinois certifiers were first accredited between 2020 and 2026, all while employed at existing certifier firms (A). The path works, but only from inside an incumbent. That incumbent is his future competitor and is likely to want a non-compete.
- I could not verify the requirement itself (20 reports including 5 on B2 cabinets). NSF returned 403 and the Wayback Machine was unreachable. The analyst's own source says "per team, not re-verified".
- DRS says most campus cabinets are Class II A2, so logging 5 B2 reports locally is hard.
- Weekday field work clashes with premed classes.

**The $30–40k kit:** it is real (federal purchase records), but it is only justified with about 150+ committed cabinets. The plan's 40-cabinet LOI threshold is about $9k a year of revenue.

**Procurement and conflict of interest:**
- The state statute does not block him. 30 ILCS 500/50-13 covers only state employees paid more than 60% of the Governor's salary (A).
- UIUC's internal conflict-of-commitment policy and purchasing pages were unreachable (403/404).
- If he is a paid lab employee, sales to his own lab or department need written disclosure.

**Model mechanics (why the year-5 dip and the −$90k):**
- The year-5 dip is a simulator artefact. It hires a whole $62k technician the month accounts pass 120, while base growth is only about 4 accounts a month. SDE falls from $44.5k in year 4 to $10.7k in year 5; without the hire, year 5 is $73k.
- The −$90k minimum cash is mostly owner draws ($1k a month from month 30, about $91k in total) plus capex at 12% of revenue forever (about $168k over 10 years against a $30–40k kit).
- With draws at zero the real trough is −$12.7k; with that capex at zero it is −$11.4k.
- **Base is not really base.** It bills BSC revenue from month 4, before accreditation is possible. The analyst's own pipette-only account is about $41 a month, not $55. It also counts the mix-shift price growth twice.

**Other points:**
- The ISO 8655-6 balance-resolution table is unverified. On my reading of the standard (E), pipettes of 10 µL and below need a 0.001 mg microbalance, which the $4.3k balance is not.
- **Science background:** partly real (easier access to labs, GLP/ISO literacy). But BSC certification is airflow, HEPA and electrical technician work learned by apprenticeship.
- **$1k test critique:**
  - The pipette part tests a commodity layer: about $3.75k of revenue at $17.50–25 market prices.
  - The BSC LOIs are costless. Labs must use accredited certifiers, so an LOI to an unaccredited student shows politeness, not intent to switch.
  - The "average under $20" kill rule sits below the market floor and will almost never trigger.
  - The real gate is a signed apprenticeship or subcontract from an incumbent that allows central-Illinois work.

### F06: used lab-equipment recommerce. FAILS (as primary)

**Most damaging finding: supply is the binding constraint, and the model doesn't treat it as one.**
- On 2026-12-05 the State of Illinois surplus site (iBid) showed "No items found" under Lab Equipment and no University of Illinois storefront. Viewing is "Virtual Only", so he cannot inspect before buying (B).
- The analyst found 9 centrifuge lots nationally on Public Surplus.
- The model's supply ceiling of 40 units a month never binds. The base case is capped by founder time anyway, so it barely changes. But with a realistic ceiling of 15, the optimistic case collapses to year-10 SDE of −$25k, because its 5 hired sourcers have nothing to buy.

**Prices are unverifiable.** The $1,100 average sale price and 25% buy cost rest on asking prices: LabX lots and Marshall's recertified units with warranty (D). eBay sold listings are still blocked. At $900 and 6 units a month, year-3 SDE is about $20k.

**Other points:**
- **Consignment risk:** university-owned equipment may not be consignable by a PI to a private reseller (U). He must check before pitching UIUC labs.
- **Science background:** genuinely useful here (valuing and testing instruments), but on a business with a low ceiling and near-zero exit value.
- **Base case:** a modest, honest part-time base, but built on grade-D anchors and an unevidenced supply ceiling.
- **$1k test critique:** it is the most honest test of the three (real buys and sales, measured contribution and $/hour). But 6 units is too few to mean much. The "8 or more qualified buying opportunities a month within 250 miles" threshold should be the primary gate, and at least half the units should come from a repeatable source.

### F08: credentialing → billing for small practices. SURVIVES WITH MAJOR REVISIONS

**Most damaging finding: the reachable customers are already served free or cheaply.**
- The NPPES-sourced prospects are about 70% counselors, social workers and nurse practitioners.
- Grow, Headway and Alma credential them for free and bill insurers for them. Grow's page says "Clients pay $21/session" with insurance (C; Headway's page returned 403).
- SimplePractice self-billing costs $1.79 a claim, about $320 a month for a 180-claim practice, against $1,100 a month at 6% (C).
- Offshore billers advertise 2.49–2.99% starting rates (vendor blog, C). CareCloud's annual report puts offshore labour at 15–17% of US cost (A).

**Regulatory checks:**
- **Medicaid rule missed:** the analyst cited only Medicare's billing-agent rule. 42 CFR 447.10(f) (A) bars percentage fees whenever the billing agent receives the payment. That matters because Illinois Medicaid plans are a big payer for counselors. Every contract must route deposits to an account the practice controls.
- **Fee-splitting is less of a worry than feared.** The Social Work Act, 225 ILCS 20/19(1)(l) (A), only bans pay for services "not actually rendered" and carves out bona fide contractor arrangements.
- **HIPAA penalties are understated.** The 2025 inflation-adjusted figures are $145–$73,011 per violation with a $2.19M annual cap, not the $100–$50k cited (A).

**Model:**
- The base uses 0.6 founder FTE (F06 and F07 use 0.5), a 6% fee, $700 onboarding revenue per client, and an unevidenced close rate of 1.4 clients per full-time-seller month.
- The pessimistic −$742k comes from fixed costs compounding 40% a year with only 7 clients, so it tells you nothing.
- The optimistic case implies a 59% SDE margin, which is implausible.

**Other points:**
- **Science background:** mostly a story here.
- **$1k test critique:** paid credentialing tests the commoditised hook, not the business. "2 signed billing agreements" is the right gate but too small. It should require at least a month of live claims, with measured hours per client and the fee actually realised. Add a kill rule if more than 40% of qualified billing prospects say DIY, their EHR, or offshore at 3% or less is good enough.
- **Revision required:** move to complex-billing specialties (PT/OT/speech, chiropractic, multi-provider groups) and treat buying billing books on earn-out as the scaling engine.

### Problems with the model code (all finalists)

These come from `simulate()` in `tools/build_model.py`:
- The founder's market wage is charged only on his selling time, not on the hours he spends delivering the service. So "EBITDA after market wage" is overstated for any business the founder delivers himself.
- Staff are hired in whole full-time units as soon as capacity is exceeded, whatever the economics.
- The founder's time is flat from year 2 to year 10, with no step up after graduation.
- Minimum cash includes owner draws, so it mixes personal income with a funding need.
- Fixed costs compound regardless of business size.
- Tax is charged on each profitable month with no offset for losses (minor).

### Input corrections

| Item | Input | Change (base) | Reason |
|---|---|---|---|
| F07 | Revenue per account/month | $55 → $40 (pessimistic 25, optimistic 65) | Pipette-only until accredited |
| F07 | Price growth | 5% → 3% | Mix shift counted twice |
| F07 | Capex | 12% → 5% of revenue | 12% forever charges ~$168k vs a $30–40k kit |
| F06 | Supply ceiling | 40 → 6 units/month (3 / 6 / 15) | iBid and Public Surplus scarcity |
| F06 | Average sale price | $1,100 → $900 (600 / 900 / 1,400) | Anchors are asking prices, not sales |
| F08 | Revenue per client/month | $1,100 → $950 (550 / 950 / 1,300) | Offshore, DIY and 4–7% quotes |
| F08 | Onboarding revenue | $700 → $400 (100 / 400 / 900) | Credentialing is free or $99–149 |
| F08 | Founder time from year 2 | 0.6 → 0.5 FTE | Consistent with F06/F07 |

### What I could not verify
- NSF accreditation requirements and fees
- UIUC conflict-of-interest and purchasing policy, and current BSC vendors and cabinet count
- eBay sold prices
- Headway's terms for clinicians
- Whether the Medical Practice Act's repeal date was extended
- The ISO 8655-6:2022 balance table

Everything was read-only: no contact, no sign-ups, no forms.

Files are in /home/user/sandbox/atlas-60m/research/red_team/RT2/:
- red_team.json
- input_corrections.json
- sources.jsonl (RT2-S001 to S020)

## RT3 red-team report


### RT3 red-team report: ownership and acquisition pathways (F03, F10, F02)

**Bottom line:** none of the three is a credible route to a $5–8M EBITDA platform by about age 40. F03 (insurance) survives only with major revisions; F10 (pest buyout) and F02 (fire extinguishers) fail as the primary path.

I wrote three files to `/home/user/sandbox/atlas-60m/research/red_team/RT3/`:
- `red_team.json` follows the schema and adds an `acquisition_arithmetic` table and a `model_reruns` section.
- `input_corrections.json` has keys F03, F10 and F02.
- `sources.jsonl` holds RT3-S001 to S017.

I re-read the primary sources myself:
- **SBA SOP 50 10 8.1:** I downloaded the .docx (effective 2026-10-01) and read Appendix 15 plus the sections on loan limits, rates, fees, collateral and guarantees.
- **Fed H.15:** prime is 7.00%.
- **Rentokil FY2025 20-F:** I reproduced its acquisition figures.
- Also re-read: Big I's Agency Universe page, MarshBerry, Ad Astra, Smart Start, Pye-Barker, the BizBuySell report coverage, the Yale ETA study and the Reagan young-producer study.

I re-ran `simulate()` with my corrections.

**Not verified:**
- SBA loan-level data (data.sba.gov returned 404).
- Live Oak's pest-control lending page (404).
- Live agency and route asking prices.

#### SBA rules that change the arithmetic (A, RT3-S001/S002)
- **Earnouts are banned.** Strategic buyers routinely use them: Rentokil had $13m of contingent consideration in 2025, and MarshBerry's 11.5x upfront rises to 15.48x with earnout.
- **Sellers cannot stay on**, except as a consultant for up to 24 months, in an Initial Acquisition or Business Expansion.
- **Asset purchases default to "Initial Acquisition".** That means 10% equity that "cannot be reduced or eliminated" and DSC 1.25. Business Expansion requires buying 100% of the ownership interest. **This contradicts F03's plan to buy books under Business Expansion.**
- **Owner Buyout is confirmed:**
  - A single owner can sell 100% to an employee who has been "actively participating… for at least the last 24 consecutive months".
  - Equity is 10% of the purchase price, and the lender may waive it.
  - DSC 1.25; no quality-of-earnings review required.
- **SBA's guarantee cap is $3.75M per borrower including affiliates (about $5M of loans).** That caps an SBA-financed platform at roughly $0.8–1.0M EBITDA. Beyond that needs senior debt or private-equity money, with dilution.
- **Personal exposure:**
  - Every owner of 20% or more gives an unlimited personal guarantee.
  - If collateral falls short, the lender must take available equity in personal real estate.
  - Life insurance is required when the business depends on one owner.
  - Global DSC must be at least 1:1 when owner pay is adjusted.

#### Acquisition arithmetic (my calculation; grade E inputs on grade-A rules)
Terms: prime 7% plus SBA's maximum spread, 10-year amortisation, SBA fee financed, 2% closing costs. DSCR = EBITDA after a market owner/GM wage ÷ debt service. Cash equity is the founder's cash share of the 10% injection; in the F10 rows half the 10% is on a full-standby seller note.

| Case | Price | Multiple | Cash equity | Loan / rate | Debt service | DSCR |
|---|---|---|---|---|---|---|
| F10 pest, $1.2M revenue, $300k SDE, $110k GM → $190k EBITDA, 2.5x SDE | $750k | 0.62x revenue | $38k | $706k @10% | $115k | **1.65** |
| F10, 3.0x SDE | $900k | 0.75x revenue | $45k | $850k | $138k | **1.37** |
| F10, 3.5x SDE | $1.05M | | $52k | $991k | $161k | 1.18 ✗ |
| F10, 3.0x, SDE 15% lower after normalising | | | | | | 1.05 ✗ |
| F10, 3.0x, 10% revenue loss after the sale | | | | | | 0.94 ✗ |
| F10, 3.0x, GM paid $135k (BLS Illinois mean) | | | | | | 1.19 ✗ |
| F10, strategic price 1.5x / 1.8x revenue | $1.8M / $2.16M | | $90k / $108k | | $277k / $332k | 0.69 / 0.57 ✗ |
| F03 book, $100k commissions, 50% incremental margin, 1.5x / 1.75x | $150k / $175k | | $15k / $18k | @13% | $26k / $30k | **1.93 / 1.65** |
| F03 book, 2.5x / 3.0x commissions | $250k / $300k | | | | | 1.15 / 1.02 ✗ |
| F03 agency, $1.5M revenue, $450k EBITDA, 5x | $2.25M | | $225k (non-waivable; half may be seller standby) | | $346k | **1.30** |
| F03 agency, 6x / 7x | | | | | | 1.08 / 0.93 ✗ |
| F03 agency, private-equity price 11.5x | $5.2M | | $518k | | $796k | 0.57 ✗ |
| F02 micro route, $300k revenue, $75k SDE, $50k owner wage → $25k EBITDA, 2.0x SDE | $150k | | | @13% | | 0.97 ✗ |
| F02 micro route, 3.0x SDE | | | | | | 0.64 ✗ |
| F02 firm, $1.0M revenue, $220k SDE, 3.0x | $660k | | $66k | | | **1.29** |
| F02 firm, strategic 1.4x revenue | | | | | | 0.60 ✗ |

**Rule of thumb:** an SBA buyer can pay at most about 5.3x EBITDA after a market wage. Strategic and private-equity buyers pay 9.5–11.5x on that basis. The founder therefore wins only off-market, relationship-priced deals, so deal supply, not customer demand, is the binding constraint.

#### F03: Illinois P&C licence → own agency → book purchases → roll-up
**Verdict: SURVIVES WITH MAJOR REVISIONS.**

**Most damaging finding:** the base case is not a base case. It assumes he leaves the medical track (0.6 FTE from year 2). It also gives the founder the survivor-only selling rate (Reagan's full-time hires at large agencies) while discounting hired producers by about 50% for failure. And it assumes $8.5k-premium accounts, when Insureon's median small-business policies (business owner's policy $83/month plus workers' comp $54/month) leave about $160/yr of commission.

Correcting those two inputs cuts base owner earnings (SDE):

| | Year 3 | Year 5 | Year 10 |
|---|---|---|---|
| Analyst base | $42k | $85k | – |
| RT3 base, no producer hires | ~$16k | ~$34k | ~$57k |
| RT3 base, with the analyst's producer hires | | | −$94k |

**Other criticisms:**
- **Book purchases** are SBA Initial Acquisitions, with no earnouts and the seller limited to consulting. The usual retention earnout therefore has to sit in a seller note outside SBA.
- **Supply:** 87% of agencies have "some type of perpetuation tool or plan" (Big I, B). MarshBerry says tuck-in multiples are "under pressure", but the average is still 11.5x. Process sales clear about 25% higher than off-market deals (Ad Astra citing Sica|Fletcher, C). Orphaned supply is mostly tiny personal-lines books: enough for a $0.3–1M EBITDA agency, not for $5–8M.
- **Aggregator access** for a 19-year-old principal is unconfirmed. Smart Start's page says nothing on eligibility; Renaissance requires P&C experience.
- **$1k test:** about $700 of it buys the licence. That is a real option, not a demand test. Three binds in 120 days says little, nothing about the acquisition thesis is tested, and binds made as an employee prove the employer's demand, not his.

#### F10: pest-control employee → SBA Owner Buyout → add-ons
**Verdict: FAILS as the primary path; keep it as a post-graduation option.**

**Most damaging finding:** DSCR is fragile. It is 1.37 at 3.0x SDE, but Owner Buyout needs no quality-of-earnings review, and DSCR drops to 1.05 after a 15% SDE normalisation, 0.94 after 10% customer loss and 1.19 with a $135k GM wage. Strategic buyers pay 1.47x revenue (2024) to 1.80x (2025), which I re-derived from Rentokil's 20-F (A/E); that is a DSCR of 0.57–0.69.

So the plan needs one of about 5 Champaign-Urbana employer establishments, several of them chain branches, to:
- sell to him at roughly half the strategic price,
- exactly when a 24-consecutive-month clock ends,
- a clock he can realistically run only full-time after graduation, which rules out medical school.

**Other criticisms:**
- **Model problems:**
  - The template treats the lump platform purchase as a monthly flow.
  - The comparison's equity value ignores about $2M of acquisition debt.
  - Cumulative cash bottoms at −$273k with no funding source.
  - The base assumes about 3 below-strategic tuck-ins a year in a market of about $55M.
- **Corrected base at year 10 (age ~29):**
  - Inputs: lag 66 months, 0.35 blocks per FTE-month, cap 0.5 per month.
  - Results: revenue about $2.1M, SDE about $0.33M, EBITDA after a market wage about $0.24M.
  - The analyst had $4.5M / $0.93M / $0.84M.
- **Personal risk:** an unlimited personal guarantee on about $850k at age 24.
- **Bankability of a young buyer is unverified:** the SOP sets no minimum age or experience, but lenders weigh "management experience" and I found no lender-published criteria.
- **$1k test:** "8 of 30 owners open to talking" and a non-binding right-of-first-offer letter are cheap talk. The test should get price expectations of no more than 3x SDE, a price formula in writing, and a lender pre-screen.

#### F02: fire-extinguisher inspection route → route acquisitions
**Verdict: FAILS as the primary path.**

**Most damaging finding:** neither leg builds equity.
- **Organic:** the analyst's own base gives about $12k SDE in year 5. That falls to about $6.6k if the unverified $25–40 trip charge is dropped, which the main regional competitor (D I Fire) does not charge.
- **Micro-route purchases:** once the owner-technician's labour is replaced, they don't cover debt service even at 2x SDE on a prime+6% loan.
- **Larger firms:** only firms with $1M+ revenue pencil. Pye-Barker, with 22 acquisitions in H1 2026 and 100+ in two years, calls itself the "preferred partner" for exiting owners (C), and APi is also buying.
- **Scaling:** reaching $5–8M EBITDA needs sprinkler capability (inspectors must be 21+) and alarm licences (which require prior experience), plus competing with those consolidators head-on.
- **$1k test:** the agreements it collects are unpaid and conditional, and the test cannot check the acquisition path.

#### Cross-cutting answers
- **(c) Premed:** the conflict is binary, not a blended FTE. All three need near full-time work by about 22–23; F10 requires it outright through the 24-month clock. Comparisons should be weighted by an explicit probability that he leaves medicine; I assumed 35–50% (E, unverified).
- **(d) Model template:** it cannot handle acquisitions. Use my deal table or a deal-by-deal model instead.
- **(e) Uncle's capital:** an unborrowed gift counts without limit as SBA equity, which removes the 10% hurdle. But it cannot make a strategic-level price bankable: matching 1.5x revenue on the pest deal needs about $0.8–0.9M of extra equity earning about a 4% cash yield. A stake of 20% or more forces an unlimited guarantee; under 20% gets no non-tax distributions until the loan is repaid; a standby lender cannot also take equity.
- **No-uncle case:**
  - Still feasible: F03 book deals ($15–25k equity) and an F10 Owner Buyout with half the equity on seller standby (about $45k from savings).
  - Not feasible: whole-agency deals (at least $112k cash) and any $5–8M platform.
- **(f) Odds of $5–8M EBITDA by about 40 (E, my judgement):**

| | Unconditional | If he commits full-time |
|---|---|---|
| F03 | ~2–4% | ~6–8% |
| F10 | ~1–3% | ~3–6% |
| F02 | <1% | ~1–2% |

  Even a $6M EBITDA platform at 11x, minus about 3.5x debt, is roughly $45M of equity. After private-equity dilution the founder holds about $22–32M at 40, which must roughly double to reach $60M by 50.

#### Ranking
1. **F03:** cheapest real option, partly student-compatible, best exit multiples, and small books pencil.
2. **F10:** the most bankable single deal structure, but a fragile single shot that is incompatible with medicine.
3. **F02:** organically a wage, and micro routes don't cover debt service.

#### Input corrections (in `input_corrections.json`)
| Item | Parameter | Analyst (base) | RT3 (pessimistic / base / optimistic) |
|---|---|---|---|
| F03 | new accounts per FTE-month | 5 | 2 / 3.5 / 6 |
| F03 | commission per account per month | $75 | $25 / $50 / $90 |
| F10 | months before the buyout | 54 | 96 / 66 / 48 |
| F10 | route blocks per FTE-month | 0.65 | 0.2 / 0.35 / 0.6 |
| F10 | cap on blocks per month | 1.0 | 0.25 / 0.5 / 1.0 |
| F10 | owner draw start month | – | 108 / 79 / 61 (keeps the analyst's lag + 12 rule) |
| F02 | revenue per site per month | $15 | $8 / $12 / $20 |

## RT4 red-team report


### RT4 report: steelmanning the rejected benchmarks and auditing the funnel

**Files written** (all in `/home/user/sandbox/atlas-60m/research/red_team/RT4/`):
- `red_team.json`: schema as specified. Part B is under `cross_cutting_findings`, plus the extra key `funnel_reentry`.
- `input_corrections.json`: corrections for C02 and C03 only. I found no evidence-based correction for C01.
- `sources.jsonl`: RT4-S001 to S016.

I contacted no one and signed up for nothing.

#### Bottom line
All three benchmarks are rightly rejected as primary. But the funnel and the model engine are biased in ways that matter:
- C02's year-3 income is about 2.5× understated.
- At least three distinct, founder-fit businesses were cut on weak reasons.

---

### Part A: the three benchmarks

#### C01: equipment, commercial-loan and factoring brokerage. FAILS (as primary); the rejection is justified.

**Strongest case for it:**
- It is the only option whose large-capital endgame (an originate-and-hold lessor or factor) matches an asset class the uncle already invests in. Triumph's factoring segment shows yields of 12.9–13.8% with charge-offs of 0.18–0.97% (A).
- Under $900 buys a hard demand signal. Illinois's contingent-fee exemption needs no licence (A), and some funders accept first-time brokers.
- The analyst never tested one niche where the founder has credibility: a finance desk for used lab and analytical equipment resellers, which links to F06.

**Why the verdict still stands:**
- Even at 4 deals per full-time month and $2,500 per deal (both above any evidence), base year-3 owner earnings (SDE) are about $38k, still below F01.
- The analyst's A-grade Marlin evidence is decisive and I found nothing against it: brokers fell from ~26% to ~2% of originations in 2009, and originations fell 52% in 2020.

**Where the analyst was too harsh:** the comparison is against a "generic recurring B2B service" with all-estimate inputs that yields $99k in year 3. That is about 1.5× the best real finalist (F01, $65k) and 2–3× F03, F05, F07 and F08. The real gap is $20–45k a year, not ~$80k.

#### C02: UGC / AI-video creative studio. FAILS (as primary) on durability; the stated income basis is wrong.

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

#### C03: real e-commerce. FAILS (as primary); the rejection is justified.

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

### Part B: funnel audit

#### Systematic biases (quantified)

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

#### Re-entry verdicts (each with a primary-source check)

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

#### Could not verify
- Typical (not maximum) equipment-broker commission points.
- Creative-retainer churn cohorts.
- Water-treatment and Legionella service prices.
- Illinois statute text for employment agencies: ilga.gov is blocked, Justia returned 403 and FindLaw 404, so I relied on the Illinois Department of Labor FAQ (A).
- ASHRAE 188 (403).
- Whether Applied Epic and other agency-management systems already ship AI certificate features (page 404).

## RT5 red-team report


### RT5 red-team report: strategy and wealth roadmap

I tested eight claims in the draft thesis. **None fails outright.** Seven need major revisions. The "strongest niche not considered" pick fails as labelled.

I re-ran the T25 Monte Carlo (it reproduces exactly) and stress-tested it. I also ran sensitivity tests on every finalist model and re-did the T26 arithmetic. I read the §1202 and §7216 tax statutes and the §7216 regulation myself. AAMC pages were blocked, so I make no gap-year claim.

#### 1. THESIS-PRIMARY (F01 bookkeeping, payroll and tax for trades): survives with major revisions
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

#### 2. THESIS-PATHWAY-C (cash business, then acquisitions): survives with major revisions
- **The principle holds.** Top-percentile wealth sits in owned businesses, and buying small firms at small-company multiples is a real lever.
- **The F05 → F01 → F10 chain is coordinator wishful thinking:**
  - F10 is pest control reached through 24 months' employment at an independent firm. It is not the HVAC/plumbing/electrical/roofing customer group F05 and F01 serve.
  - HVAC and plumbing targets would need licensed partners.
  - The shared pool is small: about 300–350 residential trades firms in seven counties for F05, and about 212 firms with 5–49 staff in Champaign County for F01. Two offers into that pool split his selling time rather than multiplying it.
  - F05 churn of about 5% a month (LocaliQ 10-K) ends the average client relationship in under two years. That is a weak base for selling a trust-heavy finance service.
  - The 7216 limit above applies to sourcing deals from F01 clients.
- **The cash business barely funds an acquisition.** A ~$900k SBA deal needs ~$90k equity. Search-fund evidence (IESE, B): the median international fund returned 1.1x, and 31 of 152 acquisitions lost capital.
- **The draft never names the fork.** Pathway C needs a full-time operator with a personal guarantee in his mid-20s. The medicine option is held to June 2029. He cannot keep both.

#### 3. T25-MODEL (the Monte Carlo): survives with major revisions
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

#### 4. T26-MATH: survives with major revisions
- **The arithmetic reproduces:** $33.5M after tax at 40, $47.0M pre-tax, $41.0M with QSBS, and $7.8M / $5.9M EBITDA at 6x / 8x.
- **The QSBS exclusion list is wrong.** T26-S003 omits accounting and insurance, both excluded by §1202(e)(3). So F01 and F03 get no QSBS, and F08 (health) probably doesn't either; F05 is uncertain.
  - Pest, fire/life-safety and trades route businesses run as C-corps are likely eligible.
  - Without QSBS, T26's Path C example falls from $55M to about $46–47M.
- **If $60M means today's money:** $129M nominal, $101M pre-tax at 40, and $12.6–16.8M EBITDA.
- **$60M is roughly a 99.9th-percentile outcome** (0.13% of families). Optimising for it pushes toward concentration, leverage and personal guarantees.
  - The plan should maximise P(≥$5M) and P(≥$10M) in real terms within a ruin limit, and keep $60M as a stretch goal.

#### 5. UNCLE: survives with major revisions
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

#### 6. METHOD: survives with major revisions
- Every agent and both blind scorers are the same model (scorer correlation 0.91), so their agreement is not corroboration.
- Searches were mostly unavailable: T26 ran none, T15 three, T25 about twelve.
- "0 formula mismatches" verifies spreadsheet mechanics, not inputs.
- The year-3 gaps between finalists ($65k / $40k / $34k) are smaller than the swing from plausible input changes.
- The models assume more founder hours than the stated 15 h/week (example correction in `input_corrections.json`).
- The simulator has no kill rule, so "pessimistic" cases show −$364k (F01) and −$742k (F08). The real downside is "stop at day 90, lose under $1k".
- Year-10 figures assume he is not in medical school.

#### 7. NICHE (F07 biosafety-cabinet certification): fails as the "strongest niche not considered"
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

#### 8. EMPLOYMENT: survives with major revisions
- **The paid P&C insurance role in Champaign holds up:** licence at 18, about $700 all-in, local median $53k (A), and it feeds F03.
- **Drop the pest-route trainee for now.** Champaign has only 5 pest employers, several of them chain branches, and chain tenure doesn't count toward a buyout. Whether part-time hours count toward the 24-month clock is undefined.
- **Missing post-graduation path:** T25's own "D" path (sales career, then a business around 28). It is best or tied on the tail, funds acquisition equity without the uncle, and fits T15's technical/medical-sales track (sales engineers' median $124.9k, A).

#### My alternative recommendation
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

#### Files are in /home/user/sandbox/atlas-60m/research/red_team/RT5/
- red_team.json
- sources.jsonl
- input_corrections.json


## D. Analyst responses (verbatim hand-backs; structured versions in research/deep_dives/<ID>/response_to_red_team.json)

### C01 analyst response to red team


#### C01 response to red team: partially accepted

I accepted most of the critique; it lowers my numbers further. I rejected nothing outright, accepted the lab-equipment niche point only partly, and added two corrections of my own.

**Corrections accepted:**
- **Selling-time cap (0.25 FTE in year 1, 0.30 later).** My original 0.45 double-counted his hours: processing (~8–10 h per funded deal) comes out of the same 15 h/week. The corrected student base year-3 SDE is **~$11.5k**, down from my ~$20k.
- **Fractional delivery staff and founder delivery time at market wage.** Both are correct. After paying his wage the business earns ~$1.7–4.7k, so it is essentially a part-time wage.
- **Full-time from year 2 gives ~$39.9k.** My own cross-check reproduces this: ~0.75 FTE left for selling × 3 deals × $2k comes to ~$41–43k. I withdraw my "$80–150k full-time solo" figure, which only holds at 4–6 deals a month.

**Head-to-head comparator (accepted):** the generic retainer business had untested inputs, so I withdraw the "5× income / 10× exit" claims.
- Restated against the finalist year-3 figures quoted in the critique (F01 $65.1k, F03 $41.6k, F05 $40.2k, F07 $35.2k, F08 $34.3k), C01 trails by **~$23–54k a year**.
- I made no exit-value comparison, because I am not allowed to read the other finalists' models.
- The decisive reasons for rejection are still the A-grade ones: revenue is non-recurring, and in recessions the broker channel is cut first (Marlin: −65% in 2009, −52% in 2020).

**Lab-equipment niche (partially accepted, now checked):**
- None of the funders I checked that welcome first-time brokers markets lab or analytical equipment (TimePayment, C.H. Brown, Ameris). C.H. Brown restricts the pharmaceuticals industry.
- Navitas runs a credit-based programme for low-collateral and healthcare equipment, which is the closest fit; whether it takes new brokers is unverified.
- Conquer Scientific, a used-lab reseller, already offers built-in financing through Trio Capital, approving up to $150k on the application alone.
- So this is worth only a zero-cost side check (ask 3–5 resellers what their finance partner declines), not a primary.

**Errors I found myself:**
- C.H. Brown restricts private-party deals under $50k and non-titled private-party sales. That weakens the auction and private-party channel I ranked third; I have demoted it to unknown, test only.
- My pessimistic spec ran 10 years of losses (about −$92k cumulative). That is not realistic: the kill rule ends the test by month 4–6 with about $1.5k lost.

**Questions answered:**
- **Lab funders:** possible but unproven (above).
- **Broker survival 2008–2011:** unknown. AACFB publishes no counts. The closest proxy is Marlin's broker channel, cut from ~26% to 2% in 2009 and back to ~15% of active contracts by 2020, so the channel recovered but individual survival is unmeasured.

**Revised verdict:** same direction, sharper reasons. Equipment brokerage is the best of the three financing middleman models but should not be a primary: ~$11.5k year-3 SDE as a student, ~$40k full-time. It is still a legitimate test costing under $900. A new metric for the test: funded deals per 10 dealer visits, continue if at least 0.5.

**What would change my mind:** commissions of $3k+ per deal and 2+ funded deals a month at 0.30 FTE within 120 days, or a verified recurring lab-equipment vendor channel. Neither would change the recession finding.

Files are in /home/user/sandbox/atlas-60m/research/deep_dives/C01/:
- response_to_red_team.json
- sources.jsonl (5 sources appended, C01-S046 to S050)

### C02 analyst response to red team


C02 response to the red team: I partly accept the critique. Most of the corrections are right, and the corrected base is **about $59k year-3 owner earnings (SDE)**, not the $30k I reported.

Files:
- `/home/user/sandbox/atlas-60m/research/deep_dives/C02/response_to_red_team.json`
- `/home/user/sandbox/atlas-60m/research/deep_dives/C02/sources.jsonl`, with two new sources appended (C02-S036 and S037, now 37). No other file was changed.

**Accepted:**
- **Whole-FTE strategist hiring was a model artifact.** On my own spec, per-client delivery alone raises year-3 SDE from $30.4k to $76.5k. About $46k of my shortfall was paying a full strategist for about 1.2 clients.
- **Founder delivery capacity of 2 clients:** my own notes contradicted my base of 4. This takes off $18k.
- **Churn of 8% a month:** both 8% and 10% are estimates, and my 10% sat outside the only datapoint (Adcrate's self-reported 12-month tenure). This adds $8.5k. I did not accept AgencyAnalytics as support for anything lower: a re-fetch shows it is per-agency, self-reported, and dominated by PPC and SEO agencies, with only 19% offering video.
- **Founder effort:** the benchmarks were modelled with less effort than the finalists. I accept the coordinator's caps (0.25/0.30 selling plus 0.15 delivering), not RT4's uncapped 0.45, which gives $79.5k and I treat as the top of the base range.
- **The head-to-head used untested inputs, and I withdraw "4x at year 3".** Re-run with the harmonised mechanics and B2B sales at half C02's rate:

  | Year | Generic B2B service | C02 |
  |---|---|---|
  | 3 | $68–72k | $59k |
  | 5 | $110–122k | $62k |
  | 10 | $187–235k | $48k |

  The point that survives is structural only: high retention compounds and churn plateaus. Decisions should use real finalist outputs, which I have not read.
- **Icon's $1,000 is ambiguous:** a re-fetch shows both "$1000 / mo" and a single charge at 72 hours. My $2,800 retainer is unproven. At $2,000 a month, year 3 drops to about $33k.
- **Add a claims-sensitive arm** (supplements, skincare, oral care) to the $1,000 test.

**Corrected base, with the decomposition reproduced exactly:**
- Year-3 SDE $59.2k; year 5 $62.3k; year 10 $48.1k with no hired sellers.
- Earnings after charging his own wage are about $28–31k, so I withdraw "about $0 above wage".
- My range is $35–80k (grade E).

**Revised verdict:**
- Still weakened against the teams' $90–120k claims.
- The blind ranks of 37–42 look slightly harsh on year-3 income and fair on durability.
- It still fails as the main $60M vehicle: year 10 is no higher than year 3, it has no moat, and exit value is about zero.
- It is a legitimate cash and skills business: about $5k a month by year 3 while premed, about $10k a month if he goes full-time.
- My Higgsfield conclusions and T09-006 at about 50/76 are unchanged.

**Biggest remaining unknown:** realised churn and realised price. Only the month-6 renewal gate in the test can settle them.

### C03 analyst response to red team


#### C03 response to red team: overall "partially accept"

I accepted every correction except one, and rejected none outright. The response is in `/home/user/sandbox/atlas-60m/research/deep_dives/C03/response_to_red_team.json`. I added two BLS wage sources (C03-S040 and S041) to `sources.jsonl` and changed no other files.

**Corrections accepted:**
- **Founder selling time capped at 0.25 FTE in year 1 and 0.30 after:** accepted. My own term-time schedule gives only 6–7 hours a week to selling, so my original 0.30/0.40 was inconsistent with it.
- **Fractional delivery staff:** accepted. With the cap and fractional staff I get exactly the coordinator's corrected base: year-3 SDE $14,967, year 5 $26.4k, year 10 $40.1k.
  - My "peaks at $37k in year 5" claim came from the model hiring a whole full-time driver too early, so I withdrew it.
  - My year-10 figure of $15k was too low for the same reason.
- **Delivery staff cost:** accepted. The 2025 Champaign-Urbana mean wage for maintenance workers is $26.48 an hour (BLS, A). Selling filter change-outs inside units needs staff at that level, not an $18–19 an hour driver.
- **Founder delivery time charged at market wage:** accepted. It doesn't change SDE (profit before paying the founder), but it shows the business is mostly his own wage: EBITDA after that wage is $8.9k in year 5.

**Red-team criticisms:**
- **Commodity pricing caps the business:** accepted.
- **Inconsistent bar for rejecting C03 while keeping finalists with lower year-3 numbers:** partially accepted. The selection rule should be stated as year-10 enterprise value plus whether capital speeds growth. On that rule C03 still fails: its corrected year-10 value is $63k, and extra capital only subsidises it.
- **Validation test:** accepted. I added a priced change-out offer and a 6-month churn checkpoint.

**Head-to-head against the generic B2B service:** accepted as flawed. Every service input was my own untested estimate, and 1.2 retainer sales a month at $2k for a 19-year-old with no network was the weakest number in the dive. I withdrew the "5–10x better" claim and re-ran it with the corrected caps:

| Service inputs | Year-3 SDE |
|---|---|
| My original generic inputs | $118k |
| $1.5k retainers, 0.6 sales a month | $37–43k |
| $1k retainers, 85% retention | $24k, about the filter programme's level |

So the service wins by about 1.5–3x at plausible inputs, and only if he can actually close retainers.

**The red team's two questions:**
- **Change-out labour at $5 a filter:** each account would bring in about $375 a month instead of $250, and contribute about $105–170 instead of $105.
  - It loses money on scattered homes, which need $12–15 a filter.
  - Year-3 SDE rises to about $24–30k (my estimate; untested).
  - It doesn't change the ceiling or let a sales rep pay for himself.
- **Pricing buffer sales to F07's calibration customers:** I hadn't, because the brief barred reading other deep dives. My estimate is about $100–300 a month revenue per technician, which makes it a cross-sell, not a business.
  - I could not verify the red team's point that regulated labs need ISO 17034-accredited reference materials (the pages returned 403). It is consistent with Hanna selling separate COA and "FDA" grades.

**Revised base year-3 SDE:** $15.0k.

**Revised verdict:** rejecting C03 as a primary candidate is justified. The filter programme remains the best of the three e-commerce models, but only as a sub-$1,000 proof that he can sell and run repeat B2B accounts.

### F01 analyst response to red team


#### F01: response to the red team: **partially accept**, mostly agreeing with the critique

**Files changed:**
- Wrote `/home/user/sandbox/atlas-60m/research/deep_dives/F01/response_to_red_team.json`.
- Appended 4 new sources, F01-S039 to S042, to `sources.jsonl` in the same folder, which now has 42 entries.
- No other files were edited.

**Corrections I accept, with evidence:**
- **The model never counted the founder's tax-prep time.** This is the biggest flaw in my original base case. My own operations table puts about 6 hours on each return, but the model neither costs those hours nor cuts selling time in February to April.
  - The UIUC spring 2027 term runs January 19 to May 5, with finals May 7–13 (A, S041).
  - The Enrolled Agent exam cannot be taken in March or April.
  - Fix: in season 1 the founder prepares no returns himself. A contract EA/CPA signs and is paid per return, or the firm sells only bookkeeping and payroll until he is an EA.
- **Selling time while premed:** capping it at 0.25 of full-time in year 1 and 0.30 after that is right. My 0.5 was really the "goes full-time" case.
- **Churn:** Paychex's FY2026 10-K shows 82–83% annual client retention (A, S039). A new firm has no grounds to beat that, so I accept 1.8% a month base and 2.5% pessimistic.
- **Price:** my $500 monthly blend quietly assumed high tax-return attach, which I have no evidence for (U). I accept $450–475, with $450 for bookkeeping plus payroll as the floor.
  - Pilot's $99 tier does no job costing.
  - QuickBooks Live does not publish its prices (checked; S040).
- **The $1k test:** a $350 price floor leaves about $67 a month of contribution once a bookkeeper does the work, and "continue" at 5 clients was above the base model's own path. New rules:
  - Continue at 3 or more retainers averaging at least $450 (none below $400), each granting QuickBooks and payroll access within 14 days.
  - Before any capital, all clients must still be paying at month 6, with February deadlines met.
- **Tax-preparer penalty:** the penalty for an unreasonable position is the greater of $1,000 or 50% of the fee per return (A, S042). In season 1 the contract EA/CPA should sign the returns and carry that exposure.

**Partly accepted:**
- **Overlap with F05:** I was not allowed to read F05, so I could not check the 8 shared prospects. The principle stands: he should pick one.
- **Corrected outputs:**
  - I accept the student base ($38.7k SDE in year 3) and the full-time-from-year-2 row ($81k), but shade the student base to about $35k for the cost of outsourced returns in season 1.
  - I reject the optimistic row's $3.7M SDE in year 10 as a planning case. It needs 600 or more clients and a management layer the model does not cost, so in practice it requires acquisitions.

**Revised base year-3 SDE:** about **$35k**, range $30–40k. That is roughly $5–10k after charging a market wage for his time. If he goes full-time from year 2, about $80k.

**Revised verdict:** weakened further versus the team. It is legal, cheap to test and recurring. As a premed side business, though, it is mainly his own wage plus a vehicle for building capital and deal flow. It deserves backing only after the revised test passes, including the 6-month retention gate, or if he goes full-time.

**Still unverified (U):**
- QuickBooks Live prices.
- Tax-return attach rate.
- How willing trades owners are to give a student payroll and bank access.
- Whether a non-signing preparer is also exposed to that penalty.

### F02 analyst response to red team


#### F02 response to the red team: I accept all of it, and the verdict gets worse

I accepted every criticism and every coordinator correction, with one exception: I only partly accept the fractional-delivery-staff correction. It is a fine way to compare businesses, but a first hire comes with a van, insurance and workers' comp. Those costs don't come in fractions, so the model makes the first-hire cash squeeze look gentler than it is.

**Revised base year-3 owner earnings: about –$6k.**
- **Still premed, corrected base:** –$5,966 in year 3, about –$2.4k in year 5, about +$0.5k in year 10. Cumulative cash bottoms out around –$93k.
- **Full-time from year 2:** about +$4.4k in year 3 and about $19k in year 5.
- **Earnings after paying the founder a market wage:** negative through year 10 in both cases.

**Revised verdict: fails as a primary candidate.** Organically, while he is premed, it does not pay for his time. Acquisitions only work for firms with $1M+ revenue, which need $0.6–1M of capital and a general manager, and consolidators already compete for those. At most it is an optional, cheap way to learn the trade (the extinguisher-technician certificate, or summer work for an existing firm). It should not get the $1,000 test budget ahead of other finalists.

**Evidence behind the main points:**
- **Acquisition arithmetic (red-team #1).** I re-ran it with today's numbers: prime is 7.00% (Federal Reserve data), and SBA caps loans of $50–250k at prime + 6% over 10 years.
  - A small route ($300k revenue, $75k owner earnings, about $25k after hiring someone to replace the owner's labour) bought at 2× earnings covers its loan payments only 0.93 times with no down payment, and 1.03 times with 10% down.
  - It only reaches about 1.25–1.4× coverage if bought at 1.5× earnings.
  - The red team's coverage figures differ slightly from mine depending on assumptions, but the direction holds.
- **Consolidators (red-team #2) — new finding against my own report.** On re-reading the State Fire Marshal licensee list, Illini Fire Equipment's Urbana address now carries a licence issued in August 2025 to "MES Service Company, LLC dba FESSI-Illini Fire." The same technician appears under both licences.
  - That suggests Champaign-Urbana's biggest local firm was absorbed by a multi-location operator. This is my inference from the licence pattern; no deal announcement was found.
  - I also missed F.E. Moran's Champaign licence (6 technicians). Local licensed technicians are about 28, not the 13 I reported.
- **Trip charge (red-team #3).** Accepted. My base price wrongly included a trip charge my own offer waived, and the main regional competitor advertises none. Building it up item by item gives about $125–145 per site per year.
- **Targets to buy (red-team #5).** Only about 8–10 independent downstate firms with 3–5 technicians look realistic.

**The four questions:**
- **Real invoice prices:** still unknown.
- **Earnings of small downstate firms:** no public data; my estimate is $20–60k a year after paying a replacement technician.
- **Insurance cost for a 19-year-old operator:** still unknown.
- **Do big buyers pay 3× earnings or less for tiny routes?** No evidence either way.

**Validation test:** I agree free "conditional agreements" overstate demand. Each signer should commit to a dated service month (a purchase order that starts once he is licensed). A refundable deposit should only be taken if the State Fire Marshal confirms that is allowed. He should also talk with three small downstate owners about sale price and terms. The continue threshold is now at least 15 such purchase orders from 150 doors, and a typical current invoice of at least $11 per unit.

I appended four new sources to `sources.jsonl` (F02-S043 to S046) and changed no other existing file.

Files are in `/home/user/sandbox/atlas-60m/research/deep_dives/F02/`:
- response_to_red_team.json
- sources.jsonl

### F03 analyst response to red team


F03 response to the red team: **partially accept**, in practice nearly all of it. I now rate F03 **weakened** (previously "unchanged"). The response is at `/home/user/sandbox/atlas-60m/research/deep_dives/F03/response_to_red_team.json`. I added six sources (F03-S048 to S053), so `sources.jsonl` now has 53 entries.

**Accepted:**
- **Premed conflict hidden inside the 0.6 FTE base.** There should be two cases with a decision date of May 2028, before the 2029 medical-school application cycle. I put the chance he commits full-time at about 30% (my estimate).
- **Account size.** The $8.5k average premium was my own assumption. Insureon micro-account prices (business owner's policy $83/mo, workers' comp $54/mo, general liability $45/mo) and Census size data (about 58% of target firms in the 9 counties have under 5 employees) support about $50/month retained commission per account.
- **All three coordinator adjustments:** fractional service staff, his servicing time charged at market wage, and selling time capped at 0.25/0.30 FTE.
- **SBA categorisation.** I re-read the SOP. An asset purchase of a book counts as Initial Acquisition: 10% equity that cannot be waived, debt cover of 1.25x, no earnouts. Business Expansion only covers buying 100% of the shares. No lender ever told me otherwise; the error was mine.
- **Whole agencies only pencil at about 5x EBITDA or less.** My recomputation at prime 7.00% gives debt cover of 1.36x at 5x, 1.13x at 6x and 0.59x at 11.5x.
- **SBA $3.75M guaranty cap (about $5M of loans) and limited supply of retiring-owner books.** The SBA and self-funded route tops out around $0.3–1M EBITDA.
- **The $1k test critique.** The test should count only accounts he sources himself, run 6 months with 8 or more binds, and track:
  - average retained commission of $600/yr or more;
  - accounts won per 10 selling hours;
  - asking prices from 10 agency owners aged 60+;
  - one lender pre-screen conversation (no application).

**Partially accepted:**
- **Founder productivity of 3.5 accounts per FTE-month.** My original 5 was already only about 40–50% of what successful Reagan producers wrote in dollars. Cutting both account count and account size discounts him twice, so I use 4. The difference in year-3 owner earnings is small: about $8–10k versus the red team's $6.5k.
- **Dependence on the aggregator.** Smart Choice's sign-up page lists no requirements on experience, age or premium volume, and its Illinois page shows about 20 commercial carriers, including AmTrust, Guard and Hartford. But no stated criteria is not the same as acceptance.

**Book-deal table: I agree with it.** My own run uses SBA maximum rates (13% on loans up to $250k), 90% retention and a 50% incremental margin:

| Price (x commissions) | Debt cover | Stressed (85% retention, 45% margin) |
|---|---|---|
| 1.5x | 1.81x | 1.54x |
| 1.75x | 1.55x | 1.32x |
| 2.0x | 1.35x | 1.15x |
| 2.5x | 1.08x | 0.92x |

That means a bid ceiling of 1.75x for SBA-financed books. The SOP does allow performance-based "buyer rebates", so a retention clawback can be written that way, though whether a lender accepts that wording is unknown.

**Revised base year-3 owner earnings:**
- Stays premed (the real base): about $8k (range $6.5–9.7k).
- Full-time from year 3: about $20–22k.
- Probability-weighted: about $11k.
- Profit after charging his time at market wage is about zero through year 5.

**Revised verdict:** weakened. F03 is not a near-term capital generator for a premed. It is a cheap option (about $700 for the licence) that becomes a credible $0.3–1M EBITDA agency only if he goes full-time and buys books at 1.75x or less. Anything bigger needs PE-style capital.

**What would change my mind:**
- Upward: 0.3 or more self-sourced accounts per 10 selling hours, average retained commission of $800 or more, written network acceptance, at least 3 of 10 retiring owners asking 1.75x or less, and a full-time commitment.
- Downward to park or reject: under 0.1 accounts per 10 hours, average commission under $400, or sellers asking 2.5x or more.

### F04 analyst response to red team


#### F04 response to the red team

**Overall: I partially accept the critique.** I agree with almost all of it, and my verdict moves further toward "weakened". The one thing I reject is part of the corrected output table: some of its tail numbers come from an input mistake of mine, not from the business.

**Accepted:**
- **Hired account executives lose money, and they should not be in my base case.** On my own inputs each staff-delivered client contributes about $384 a month. An AE adds about 13 clients at steady state, worth roughly $5k a month, against about $9.1k a month of salary and commission. My capital ladder already marked that hire as "subsidises", so including it in the base contradicted myself.
- **Churn should be 10% a month, not 8%.** Contracts are month-to-month, academic instrument demand has been hit (Bruker 10-K), and a 30–90 day pilot can't show closed deals.
- **Founder selling time capped at 0.25 FTE in year 1 and 0.30 FTE later.** These caps are, if anything, still generous during term.
- **Part-time delivery staff.** That matches my own plan to use student SDRs.
- **Charging his delivery time at market wage.** I had already flagged this gap. With it charged, the corrected base earns only about $23k in years 3 and 5 after his wage.
- **No published per-meeting prices.** I still can't name a firm that publishes one. The $2,800-a-month blended price is a hypothesis, not a market price.
- **The optimistic case is not credible at about $606k year-3 owner earnings.** About $150–300k is.
- **Validation test changes.** Free "proof" meetings no longer count as evidence. I added a 180-day gate: three or more retained clients, one delivered by a paid student SDR at 25% or more contribution, and 6-month retention of at least two in three.

**Partially accepted:**
- **Founder edge.** I scanned all 43 prospect homepages: 14 of them (33%, a minimum) advertise distributors, dealers or reps, so the substitute channel is real. The new source is F04-S044. His science edge is plausible against offshore generalist SDRs, but it is untested.
- **Corrected output table.** The year-10 owner earnings of –$39k and the pessimistic low of –$62k cash come from my own input error. I set fixed costs to grow 50% a year (30% in the pessimistic case), compounding, even with no team growth. With 10% growth, the base case is about $28k, $64k, $72k and $91k of owner earnings in years 1, 3, 5 and 10, and cash never falls below about –$755. Pessimistic cash bottoms near –$3.3k, and the day-60 kill rule would stop it near –$1k. An exit value of about $0 is still right in substance.

**Questions answered:**
- How a pilot is judged: by client-confirmed pipeline events within 14 days (a demo, sample test or quote request). The target is 30% or more of held meetings reaching one.
- Hired AEs: only in a conditional branch, if price reaches $3,500 or more and retention 70% or more.

**Revised base year-3 owner earnings: about $55k (range $45–65k).** It is almost all wage.

**Revised verdict:** a cheap way to test demand and build skills, not a primary capital engine and not something to back. Four measured gates together would change my mind: five or more paid pilots at the target price, 6-month retention of 70% or more, a student-delivered account at 25% or more contribution, and evidence that clients pick him for his technical edge.

I only edited the response file and added one row to `sources.jsonl`.

Files are in `/home/user/sandbox/atlas-60m/research/deep_dives/F04/`:
- response_to_red_team.json
- sources.jsonl

### F05 analyst response to red team


#### F05: response to the red team

I partially accept the critique, and on the numbers that matter the red team is right. My response is in `/home/user/sandbox/atlas-60m/research/deep_dives/F05/response_to_red_team.json`. I added three re-check sources to `sources.jsonl` (F05-S034 to S036) and edited no other files.

**Accepted:**
- **Hired sellers don't pay.** At about 6.5% monthly churn a rep's book levels off at about 21 clients. At $600 a client that contributes roughly what the rep costs, and it turns negative after overheads. No hiring until measured churn is 4.5% or lower and the realised price is $750 or more.
- **Churn of 6.5% base / 9% pessimistic.** The 10-K mentions LocaliQ's "95% budget retention" only once, with no period and no logo-or-revenue basis. I also misread AgencyAnalytics' "85% referrals": it is the share of agencies citing referrals, not the share of new business.
- **Founder delivery capacity is 5 clients, selling effort 0.25 FTE.** I had counted the same 15 hours a week twice, once for selling and once for delivery.
- **The validation timing was impossible.** Google verification takes 3–4 weeks after documents, so the decision point moves to day 120. Target firms already running LSA or Google Ads first, record their numbers at signing, and test renewal at $600+ only after 45+ live days.
- **The coordinator's harmonisation** (fractional delivery staff, founder delivery time charged at market wage) and the market-size and competition points.

**Partially accepted:**
- **Price $600.** WebFX's $750 Lite plan covers $100–5,000 of ad spend. Its LSA management appears to start at the $975 tier, so $750 is not a high benchmark for LSA work. But a 19-year-old with no case studies and a $400 tier will realise less, so I accept $600 as the base.
- **The service is shrinking.** Google's automation is real. I add a one-time $300–500 LSA setup fee as a separately measured offer. There is no evidence that managed LSA beats an owner running it himself; that is unknown.

**Questions:**
- Champaign cost per lead, which of the 48 prospects run LSA, and SearchKings' fee all remain unknown; I did not guess.
- Pilot clients should commit $1,000–1,500 a month or more in ad spend (estimate). Google recommends 10+ leads a week, which implies about $2.6–5.6k a month.

**Revised base year-3 SDE:** about $30–35k as a premed student, nearly all of it his own wage. About $65k if he goes full-time from year 2.

**Revised verdict: weakened further.** This is not a main way to build capital. It is a cheap, legitimate way to earn the first $1–5k a month and learn selling directly to owners.

**F05 + F01 as two offers to one list:** I agree with one trades list and one sales motion, not two businesses; the founder has only 15 hours a week. I have not read F01 (independence rule), so this part is conditional on F01's evidence holding:
1. Lead with a free Google audit.
2. Sell the paid $300–500 LSA setup as a real demand test and first transaction.
3. Make F01 the primary recurring offer.
4. Offer the F05 retainer only on request.

**What would change my mind:**
- **Upward:** by day 120, 5+ paying clients at $700+ realised, 6-month churn of 4% or less a month, cost per booked job 20% or more better than the client's own starting figure, and 20%+ of audits closing.
- **Kill:** fewer than 2 paid setups or pilots after 150 owner conversations, or no renewals at $600+ after 45 live days.

### F06 analyst response to red team


#### F06 response to the red team: partially accept, and I agree with RT2 that F06 FAILS as a primary candidate

I wrote the response to `/home/user/sandbox/atlas-60m/research/deep_dives/F06/response_to_red_team.json`. It has 11 responses and answers all 4 questions. I added two new sources to `sources.jsonl` (F06-S040 and F06-S041), so it now has 41.

**Accepted:**
- **Supply is the binding constraint.** I re-checked the State of Illinois iBid auction site. Its Lab Equipment category has no lots, there is no University of Illinois storefront, and viewing is "Virtual Only", so he cannot inspect before buying. My own report called supply the bottleneck, but the model's 40-units-a-month ceiling and the optimistic plan to hire sourcers contradicted that. The optimistic year-10 owner earnings of $914k were unsupported.
- **Average price of about $900, not $1,100.** My figure was anchored on LabX asking prices and on Marshall's recertified prices, which include a 6-month warranty I would not offer. No sold or auction hammer price was ever observed.
- **Founder time capped at 0.25 FTE in year 1 and 0.30 FTE later.** Delivery staff counted fractionally, and his delivery time charged at a market wage.
- **It is a wage, not an asset.** Exit value is about zero.
- **eBay dependence is a real risk.** I propose adding a target of at least 30% of revenue from direct or local buyers.
- **A lecturer or lab head cannot consign UIUC-owned equipment.** This was a real error in my launch kit. Consignment should be limited to privately owned equipment, such as startups and closing private labs.
- **The validation test was too weak.** It is now two gates:
  - **Gate 1, supply:** 8 weeks of logging, with at least 8 qualifying lots a month within 250 miles, a hand-built sheet of 100 eBay sold prices, and UIUC's surplus rules in writing. Almost nothing gets spent before Gate 1 passes.
  - **Gate 2, sales:** at least 10 units sold, at least half from a repeatable source, at least 40% contribution, at least $30 per hour of his time.

**Partially accepted:**
- **The cap of 6 units a month.** I accept it as the base, but it is unknown rather than evidenced. UW-Madison SWAP had 28 Lab/Medical lots live, and GovDeals could not be observed.
- **The corrected year-10 figures.** They are negative mostly because fixed costs compound at 20% a year on flat volume, plus hiring a rational owner would not do. In practice he would freeze costs or shut down. This does not change the decision.

**Answers to the questions:** all four remain unknown.
- **How UIUC disposes of lab surplus:** the controlling UI System policy site still returns 403. The campus policy manual has no surplus policy, and ilga.gov and web.archive.org were unreachable.
- **Hammer prices within 250 miles:** not observable.
- **eBay sold medians:** eBay blocks automated fetches (403), so the sheet has to be built by hand in a browser.
- **Can a lab head consign UIUC equipment:** probably not (my estimate, not confirmed in writing).

**Revised base year-3 owner earnings:** about $10k (range $5–15k) as a premed student, or about $20k if full-time from year 2. After a market wage for his time it is negative in both cases.

**Revised verdict:** weakened further. At best this is a supply-gated side experiment costing almost nothing until Gate 1 passes. Its real value may be as an entry point into lab services (biosafety-cabinet certification, lab decommissioning, multi-vendor instrument service), which deserves its own investigation.

**What would change my mind:**
- **Upgrade** only if all three happen: written UIUC or nearby-university reseller access, or at least 2 private consignment agreements; at least 8 lots a month at no more than 30% of eBay sold prices for 8 weeks; and at least 10 sales at 40% or better contribution.
- **Reject** if tested units sell for less than about 2x landed cost, or if fewer than 4 lots a month turn up.

### F07 analyst response to red team


#### F07 red-team response: I accept the critique

I accepted 9 of the 11 items in full and 2 in part, and rejected none.

**The 57 certifiers serving Illinois: accepted, with one caveat.**
- I missed the NSF directory's service-location search. Re-running it today returns exactly 57 accredited certifiers who list Illinois as a service area.
- Only 4 name Illinois explicitly (Integra in Ohio, Northern Air Flow in Wisconsin, one TSS certifier, ARTEC in Indianapolis). About 49 just say "United States", including firms in California, North Carolina, Texas, India, and one marked "New England only".
- The red team's real point still holds. At least 12 Midwest firms 2–4 hours away serve Illinois, and the Indianapolis firms are closer than Chicago. Adding the 6 other certifiers based in Illinois gives about 63 in total.
- My phrase "real local gap" was wrong. Incumbents have a travel-distance disadvantage, not unserved demand, so a new entrant has to displace one.

**"UIUC already certifies its cabinets": partially accepted.**
- The cabinets are already certified every year. Campus research safety coordinates through departmental safety contacts using "qualified vendors", tracks it in a cabinet-management system with reminder emails, and keeps a vendor list.
- But UIUC staff do not certify them in-house. Its page says labs must use accredited outside certifiers, paid by purchase order. In-house testing applies to fume hoods only, so insourcing cabinets is a risk, not current fact.
- Campus research safety also confirms "most BSCs on campus are Class II Type A2". The only documented nearby B2 cabinet is one at the USDA lab in Peoria, so the 5 B2 test reports NSF requires would have to be logged elsewhere.

**Model corrections: all accepted.**
- Base revenue wrongly included cabinet certification from month 4.
- Price growth counted the same mix shift twice.
- Capex at 12% of revenue forever overstated equipment spend.
- The model hiring a whole technician at 121 accounts was an artifact.
- The coordinator's harmonisation is right. **Revised base year-3 owner earnings are about $10k** (range −$5k to +$25k) as a student, or about $30–35k only if he goes full-time from year 2.

**New evidence on the balance requirement.**
- I still can't read the ISO 8655-6:2022 balance table. iso.org returns 403, and the free preview from the Estonian standards body sits behind a captcha form, which I didn't submit.
- My recollection of the 2002 edition agrees with the red team: pipettes of 10 µL and below need a 0.001 mg balance. I treat this as likely but unverified.
- Recent federal purchases put 6-digit microbalances at $15–35k. So the $6k starter kit only covers pipettes above 10 µL.

**Validation test: redesigned as the red team proposed.**
- The gating test is now supply-side: a written subcontract or apprenticeship from a named NSF-accredited incumbent that permits central-Illinois work.
- Purchase orders replace cabinet LOIs: at least 5 departments ordering a partner-performed route day of 25 or more cabinets.
- The pipette kill threshold rises from under $20 to under $24, the accredited competitor's price.

**Revised verdict:** weakened further. This fails as a primary capital-generation vehicle, so PARK it unless the supply-side test passes.

I added 4 sources (F07-S051 to S054) to `sources.jsonl`. No outreach and no form submissions; no other files changed.

Files are in /home/user/sandbox/atlas-60m/research/deep_dives/F07/:
- response_to_red_team.json
- sources.jsonl

### F08 analyst response to red team


#### F08 response to the red team: I partially accept, and the verdict is weaker again

My response is in `/home/user/sandbox/atlas-60m/research/deep_dives/F08/response_to_red_team.json`. I added five new sources to `sources.jsonl` (F08-S046 to S050). I edited no other files.

**Corrections I accept**
- **Lower prices:** recurring revenue $1,100 → $950 a month, onboarding $700 → $400. I have no real Illinois signed fees to defend the higher figures.
- **Founder time:** selling capped at 0.25 FTE in year 1 and 0.30 after, while premed. His delivery hours should be charged at market wage, and fractional delivery staff is fine.
- **Seller hiring must depend on results.** In my re-run with whole staff, the scripted seller hires cause the year-3 loss. With no hires while premed, year-3 owner earnings (SDE) are about +$21.5k, but the business stalls near 20 clients (about $15–58k a year). That is side income, not a capital engine.
- **HIPAA penalties were understated.** I cited the unadjusted amounts. The 2024 inflation-adjusted figures in 45 CFR 102.3 are $145 to $73,011 per violation, capped at $2,190,294 a year. I now budget about $3.5–5k a year for cyber and E&O insurance (estimate).
- **The optimistic case is unrealistic.** CareCloud's audited figures show about a 22.9% adjusted EBITDA margin. My optimistic case showed about a 59% SDE margin.
- **Claims per biller:** I lower it to about 1,000–1,400 a month, or roughly 8 clients per biller. No public benchmark exists.
- **The $1k test gates change.** Continue only with at least 3 signed billing agreements, at least one of them live for 30 days or more. Kill if more than 40% of billing prospects say do-it-yourself billing or offshore at 3% or less is good enough.

**What I partially accept or reject**
- **Medicaid rule 42 CFR 447.10(f):** I accept that I left it out. My original structure already complied, because all payments go to the practice's own account and we never receive them. The contract now names 447.10 and bans any lockbox or account we control. Whether the rule covers Medicaid managed-care payments is unknown, so I assume it does. The red team's point about the Social Work Act is confirmed: it carves out bona fide independent-contractor arrangements, which lowers the fee-splitting risk for non-physician clients.
- **Refocus on complex-billing specialties:** directionally right, but these practices are not newly registering. Only 16 new Illinois PT/OT/SLP/chiropractic organisations appeared in 4 weeks, against 79 behavioral ones. Reaching them means outreach to established practices, which is slower and competes with WebPT RCM.
- **Buying billing books on earn-out:** I accept this as a phase-2 lever, worth doing only after 15 or more clean clients of his own. The RevNu deal (about 0.4–0.5x annual revenue) supports it.
- **"RevNu not reached":** I reject this. The deal is in CareCloud's FY2025 10-K and I cite it as source F08-S019.
- **Free platforms and do-it-yourself billing:** I accept the threat. The $320 vs $1,100 comparison is unfair to billing services, though, because do-it-yourself still costs the practice its own staff time. The answer is to drop solo practices as billing targets.

**Still unknown**
- Whether the Medical Practice Act's January 1, 2027 repeal (listed in 5 ILCS 80/4.37 on FindLaw) was extended; ilga.gov was down the whole time.
- How many new practices already use Grow, Headway, Alma or bill themselves in their EHR.
- What real Illinois PT practices sign up for in billing fees.

**Revised base year-3 SDE:** about −$7k on the coordinator's corrected table, about +$5–20k if seller hiring is tied to results, and about $43k if he works on it full-time from year 2.

**Revised verdict:** PARK it as a primary vehicle. Only run the $1k test if he is willing to go full-time within 12–18 months.

### F09 analyst response to red team


**F09 red-team response: partially accept. Corrected base is about $31k owner earnings (SDE) in year 3; it fails as a primary candidate but is self-funding.**

**Files**
- `/home/user/sandbox/atlas-60m/research/deep_dives/F09/response_to_red_team.json`
- Two new sources appended to `/home/user/sandbox/atlas-60m/research/deep_dives/F09/sources.jsonl`:
  - F09-S040: IDES Champaign-Urbana wage data, 2025 (grade A).
  - F09-S041: federal Prompt Payment rule, 5 CFR 1315.4 (grade A).

**Accepted**
- **Founder time and validation.**
  - Delivery capacity capped at 10 sites, with an on-call backup cleaner from account #2.
  - Selling time capped at 0.25 of a full-time seller in year 1 and 0.30 later.
  - Every cleaning hour, including his own, is costed at $20.77/h loaded.
  - The day-90 continue bar drops to 2 agreements and $1,000 a month. Collections must be within 10 days.
  - No backing until churn has been measured for 6 months.
- **Churn of 2.5% a month is unsourced.** It stays as an explicit estimate. At 4% a month, year-3 SDE is $27k and the business plateaus at about 19 accounts.
- **"Fails as primary."** The ceiling is about $55k SDE as a student-run firm and about $180k if he is full-time.
- **The coordinator's harmonisation.** Delivery staff in fractional units, his delivery time charged at a market wage, and the selling caps.

**Partially accepted: the cleaner wage**
- New local data: Champaign-Urbana janitors earn $16.34 entry and $19.22 median; maids $17.21 median.
- My $16.50 was too low. The national $17.71 median is the wrong anchor, because the local median is higher and probably inflated by university and hospital employers.
- New base is $17.75/h with variable cost at 63.5% of revenue; pessimistic is $19.22.
- Supervisor cost rises to $4,700/month, from the local median of $48.8k a year.

**Rejected: the business is backing-dependent**
- I re-ran the model:
  - The $81k cash trough came from my own assumptions: a salaried sales rep from year 4 and full-time salaried supervisors.
  - Without sellers, with fractional lead-cleaner time and the caps, the trough is about -$1.8k.
  - With the higher wage it is about -$1.9k, and about -$0.7k if collections are within 10 days.
- The red team's -$150–196k came from combining whole-unit supervisors with the wage change. With fractional staff and the full local median wage, the trough is -$2.1k.
- My submitted base did break the backing rule, so I withdraw it.

**Answers to the red team's questions**
- **Who funds the trough?** Nobody needs to under the corrected structure; hired sellers come only after proof.
- **Billing.** Private clients can pay monthly in advance by autopay (my estimate, unsourced). Federal accounts pay in arrears about 30 days after the payment period starts, so they should stay a small share.

**Revised numbers (student case)**

| | Year 3 | Year 5 |
|---|---|---|
| Owner earnings (SDE) | ~$31k (range $25–35k) | $45k |
| After charging his time at a market wage | ~$9k | $22k |

Year-3 SDE is about $63–66k if he works full-time from year 2. The year-3 figure is close to the coordinator's corrected $32.4k. Most of it is about a $40/h wage for 15 hours a week.

**Revised verdict.** Weaker than the team's view. Keep it only as a secondary cash-and-skills track or a route to buying local cleaning businesses.
- **Upgrade if:** 5 or more accounts at $38+ per costed labour-hour, churn of 1.5% a month or less, a walkthrough-to-close rate of 30% or more, hires at $18/h or less, and a retiring owner willing to sell a book at no more than 2x SDE.
- **Kill if:** margin below 30%, hiring needs $19.50/h or more, or churn of 4% a month or more.

### F10 analyst response to red team


#### F10 red-team response

I partially accept the red team's critique: I accept almost all of it, and reject one point. The response is written to `/home/user/sandbox/atlas-60m/research/deep_dives/F10/response_to_red_team.json`. I added one source to `sources.jsonl`: F10-S040, the SBA SOP sections on pledging personal real estate as collateral and on life insurance. I did not edit any other file.

**Debt-service coverage is fragile — accepted.** I re-ran the numbers and they match the red team's. On a $1.2M-revenue, $300k-SDE company bought with a 10%, 10-year loan:

| Scenario | Coverage at 3.0x SDE | Highest price that keeps 1.25x |
|---|---|---|
| As stated by the seller | 1.37 | 3.29x SDE (0.82x revenue) |
| Seller's cash flow 15% overstated | 1.04 | 2.49x |
| 10% of revenue lost after the sale | 0.94 | 2.22x |
| Manager's wage at the BLS Illinois mean ($135k) | 1.19 | 2.85x |

- **Proposed buying rule:** pay at most 2.7x cash flow, checked against 3 years of tax returns and bank deposits.
- **Proposed checks:** commission a light earnings review (~$10–20k) even though the SBA does not require one. The deal must still cover debt service at 1.0x after a 10% revenue loss.

**Also accepted:**
- Big consolidators paying roughly 1.5–1.8x revenue: the founder cannot match their earnouts, which SBA loans prohibit.
- The thin local supply of sellers.
- The 24-month employment clock realistically starts at graduation. The base delay is now 66 months, with the purchase at about age 24.5–25.
- The unlimited personal guarantee, verified in the SOP. At about 24 he likely owns no real estate to pledge.
- The uncle's money cannot fix coverage. The base case now assumes none.
- Lender appetite for a 24-year-old buyer is unverified.
- Company value must be shown net of acquisition debt. I flagged this in my notes but the decision table does not deduct it.
- The coordinator's harmonised corrections.

**Partially rejected: the -$273k cash shortfall.** Most of it comes from how the template works. It spreads a one-day purchase over many months and charges loan payments and owner draws against revenue that, in reality, arrives in full at closing. The real cash needed at closing is about $60–130k (equity, due diligence and a cash buffer).

I agree the tuck-in pace was too fast: about one add-on every 18–24 months, not three a year.

**Revised base case, year 10:**
- Revenue about $2.0–2.4M.
- Cash flow before owner pay about $0.40–0.48M.
- EBITDA after paying a market-rate manager about $0.30–0.37M.
- Founder's equity about $0.9–1.0M after debt.

I accept the corrected table's $405k cash flow.

In year 3 the business makes about -$2.4k, because nothing has been bought yet. His roughly $35–40k income that year is a technician's wage.

**Test redesigned as the red team suggested:**
- At least 3 owners must state an asking price of 3x cash flow or less.
- His employer must sign a non-binding letter with a pricing formula and agree to share tax returns.
- One SBA lender pre-screen must say whether part-time work counts toward the 24 months.
- The canvass of 30 owners happens before he takes a job, so he is not approaching his employer's competitors while employed there.

**Revised verdict:** F10 fails as a primary near-term option. It stays a post-graduation option, conditional on an explicit decision against medicine. The cheap parts can run now: a summer technician job, the state certificate, the owner price canvass and the lender pre-screen. Compared with the team's view it is still "weakened", and more so than before.

**What would change my mind:** an upgrade if the test produces those price statements, a signed letter with a pricing formula, and a lender willing to finance a 24-year-old. A downgrade to reject if owners expect consolidator prices or he chooses medical school.

