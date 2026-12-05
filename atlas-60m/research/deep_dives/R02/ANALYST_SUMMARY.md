# R02 deep-dive analyst summary

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## R02 deep dive (T07-001 + T07-003): contingency/contract recruiting for lab, QC/QA and plant-technical roles

**Verdict: WEAKENED compared with the team.** The legal position and fee economics checked out. The volume did not. Run under the red-team premed caps, this is a small, lumpy side income with the first cash around month 7–9. It is not a fast cash engine, and it does not compound, because a hired recruiter at base productivity only covers their own cost. My recommendation is to keep it as a cheap way to test whether he can sell (under $1k, 90–150 days), not to make it the cash engine.

Everything is in `/home/user/sandbox/atlas-60m/research/deep_dives/R02/`:
- **`deep_dive.json`**: the full schema, all 28 answers (q01–q28) and the launch kit.
- **`model_spec.json`**: includes every key in `build_model.PARAMS`, and the workbook builds without errors.
- **`sources.jsonl`**: 24 sources (R02-S001 to S024), mostly grade A.
- **`prospects.csv`**: 78 named employers, all retrieved from live public job postings dated 2026-12-05. These are LinkedIn's public listings, read without logging in.

### Base-case owner earnings (SDE), from the model's `simulate()`
| | Pessimistic | **Base** | Optimistic |
|---|---|---|---|
| Year 1 | −$4.4k | **$5.2k** | $38k |
| Year 3 | $1.8k | **$33.4k** | $200k |
| Year 10 | −$0.9k | **$34.9k** | $1.83M |

- **Base revenue:** year 3 is $46.7k, from about 3.6 placements a year at 0.30 FTE.
- **Base EBITDA after charging his time at market wage:** about $11.7k in year 3, so most of the "profit" is really his own wage.
- **Cash:** base cumulative cash bottoms at −$4.35k in month 7. He needs about $5k of outlay in total before he is cash-positive, or he must keep tools spending near zero until the first job order.
- **Against earlier estimates:**
  - The blind-score estimate was $50–55k, so my base is about 0.64× of it. That is close to the red team's average shrinkage of 0.58×. I reached it independently, from his available time and recruiter productivity.
  - The team's base was $90k, so mine is about 0.37× of it.
- **If he went full-time from year 2 (founder FTE 0.8):** base SDE would be about $87k in year 2 and $99k in year 3, which is essentially a recruiter's wage.
- **Optimistic case:** this assumes he leaves premed, works at 0.5 FTE or more, and hires one recruiter a year from year 3 to reach 8.

### The five numbers that matter most
1. **Net fee per placement: about $11.5k (E, built from C and A inputs).**
   - A blended salary of about $62k × 20% fee × 0.93 to allow for guarantee fall-offs and discounts.
   - Salaries (IDES 2025, A): Illinois chemical technician median $63,622 (entry $45,304), food science technician $62,523, industrial machinery mechanic $78,355.
   - Fee level: the only fee data I found is Top Echelon's split-network average of 21.5% (2018 data, C). No public fee schedule exists for lab roles.
   - Guarantee: Robert Half's 10-K describes a 90-day guarantee (A). GEE's fall-off refunds were about 4.8% of its direct-hire revenue (A).
2. **Placements per full-time-equivalent month: 1.0 base (range 0.6–1.5, E).** At the premed caps that is about 3.6 placements a year. For context, Top Echelon's 2026 survey (C) found that the biggest group of mostly veteran recruiters made only 1–5 placements in 2025, and 48% billed under $200k.
3. **Time to first fee: about 6 months to the first start date in the base case, with cash around month 7–8 (E).** The steps are: fee agreement in 3–8 weeks, then 30–90 days to an accepted offer, then a 2–4 week notice period, then net-30 payment.
4. **The local market is thin (IDES 2025, A).**
   - Champaign-Urbana has 20 chemical technicians and 80 chemists.
   - All of Illinois has 1,320 chemical technicians and 3,040 chemists. Across the core lab occupations that works out to about 870 openings a year (E, using O*NET's national openings ratios).
   - The T07-003 maintenance arm adds a larger pool: Illinois has 12,100 industrial machinery mechanics, about 1,200 openings a year, at a $78k median.
   - Central Illinois probably produces only about 10–30 agency-filled lab placements a year across all agencies (E). So the desk has to recruit across the Midwest by phone.
5. **A hired recruiter is roughly break-even (E).** At 0.55 placements a month × about $9.5k, a junior hire's billings about equal their base pay plus 25% commission. Extra capital therefore mostly subsidises losses rather than accelerating growth, until his own desk proves about one placement a month.

### What the primary sources settled
- **Illinois licensing for permanent placement: no licence needed (A).** The IDOL FAQ quotes the 225 ILCS 515 exclusion for anyone "compensated solely by any employer to identify, appraise, or recommend" candidates. The IDOL licence list (2026-12-02) has about 50 licensees, almost all modelling, domestic or home-care agencies, and no employer-paid recruiters. The statute text itself was still unreachable: ilga.gov failed with a TLS error or 503, Justia and FindLaw returned 403, and Casetext returned 410.
- **Illinois Day and Temporary Labor Services Act: this changes the team's view.** The team thought contract lab techs were probably exempt. The rule (56 Ill. Adm. Code 260.100, A) only exempts "professional" work, defined by the 2003 federal duties test as "predominantly intellectual and varied … rather than routine." Routine QC testing probably fails that test (E).
  - That means registration is likely: $3,000 a year plus a $5,000 bond, applicant must be 18 or older (A), plus equal pay after 90 days on assignment.
  - Lab and contract staffing firms such as Astrix, Rangam, Mindlance, The Fountain Group and Kforce are on the registered list.
- **Margins and cyclicality (A, from SEC 10-Ks):**
  - Contract gross margins: Kforce flex 25.8%, GEE contract 25.5%, Kelly overall 20.1%. Kelly lost $254M in FY2025.
  - Permanent placement is cyclical: Robert Half placements −13.6%, Kforce direct hire −11.1%.
  - Retained search fees are about one-third of first-year pay (Heidrick 10-K, A), which he cannot charge.
- **Small-firm exit value:** GEE paid $1.1M cash plus $0.4M in notes for Hornet Staffing against $720k a year of minimum gross profit, about 2.1× gross profit (A).
- **Competitors:**
  - BlackRock Resources is posting a Decatur QC lab-tech contract role at $21.42/h.
  - Large pharma routes contract roles through managed vendor programmes; Rangam's posting carries an AbbVie requisition code, "RCI-ABBV". Big employers such as ADM, AbbVie and Lilly are therefore poor first clients.
  - Central Illinois has about 12 registered generalist agencies (Express, Adecco, Peoria Manpower, Spherion and others).
- **Merging in T07-003:** the same plant HR buyers hire both lab/QC and maintenance techs, and maintenance pays more. Offer both as "plant technical roles" to the same small and mid-sized food, ag and chemical plants, such as Stratas, Macon Foods, Tillamook, Watershed, PurposeBuilt Brands and Tentamus.
- **Can a 19-year-old win and fill searches?** Contingency agreements are free for the client to sign, so getting job orders is achievable. Winning them is a speed race against several agencies.
  - His UIUC network mainly reaches entry-level candidates (about $45k, fees of about $9k), where employers are reluctant to pay. Experienced QC chemists, where fees are paid, must be found on LinkedIn the same way any recruiter does.
  - Founder time is about 120–170 hours per completed placement (E). Calls during business hours collide with classes.
  - I could not find UIUC's policy on third-party recruiters (U).

### Fatal risks
1. **Not enough business-hours time while premed.** The founder FTE cap, not market demand, is what binds, and the effective hourly return (about $58/h) arrives in lumps months apart.
2. **Long dry spell, leading him to quit.** Base revenue is zero for 6 months, and paused or cancelled searches are common (Top Echelon 2026).
3. **No leverage.** Hiring is break-even, and premed blocks the path to running a full-time boutique.
4. **Contract arm launched without DTLSA registration or a payroll funder.** That creates legal exposure and a payroll cash crunch.
5. **Downturn.** Permanent-placement volume can fall 10–25% in a year.

### What would make me wrong
- **He is far faster than assumed:** one placement per 30–40 desk-hours instead of 120–170. Then even 0.3 FTE gives 8–10 placements a year and about $80–100k SDE.
- **Pricing:** small central-Illinois plants routinely pay 25% fees or give exclusive searches.
- **Network:** UIUC connections give him privileged access to experienced QC talent, not just new graduates.
- **Contract rules:** lab techs are treated as "professional," so no DTLSA registration or equal-pay overhead applies, and clients prefer contract-to-hire. Then the recurring spread compounds.
- **He leaves premed:** the full-time base becomes about $100k SDE, and hiring becomes worth testing.

### $1k test (detail in `deep_dive.json`)
- **Spend:** about $875 — domain and email, a VoIP line, a one-hour attorney review of the fee agreement, mileage, one month of LinkedIn Premium only after the first job order, and a reserve for the LLC filing.
- **Continue if:** at least 3 signed fee agreements and at least 3 client interviews by day 90, plus an accepted offer with an issued invoice by day 150.
- **Kill if:** fewer than 2 fee agreements after 300 dials to decision-makers and 150 emails, or no accepted offer by day 180, or the median fee offered is under 15%.
- **Pivot to maintenance/controls techs or to contract work if:** there are 0 interviews after 10 submittals, or clients only want temps.

### What I could not verify
- Contingency fee percentages for lab roles specifically (no public schedules).
- Payroll-funder pricing.
- LinkedIn Recruiter pricing.
- The agency share of hires.
- The Illinois statute text itself.
- UIUC's recruiter policy.
- All funnel and conversion rates; these are estimates (E).

The BLS API had hit its daily limit and bls.gov returned 403, and the Census API now requires a key. I used the IDES workbooks and the Census bulk County Business Patterns files instead.
