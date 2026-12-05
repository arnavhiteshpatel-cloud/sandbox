# R04 deep-dive analyst summary

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## R04 (T27-009) re-entry deep dive: orgo/MCAT tutoring at UIUC, scaled into a boutique agency

**Verdict: unchanged vs the team (PARK).** It earns cash quickly and suits a chemistry premed, but it is not a capital-generation engine. Most of its profit is his own wage. More capital does not speed it up. And the hours it needs are the same hours that protect his premed GPA.

**Compared with bookkeeping or ads services for trades businesses, it is the worse capital engine.** It is better only at getting a first dollar within weeks. The trades services win on churn, seasonality, ability to hand work to staff and resale value. I did not re-research the trades services in this dive, so that side of the comparison is structural and graded E.

Files are in `/home/user/sandbox/atlas-60m/research/deep_dives/R04/`:
- `deep_dive.json`: full schema, including q01–q28 and the launch kit.
- `model_spec.json`: every key in PARAMS. It runs cleanly through `build_model.simulate` and `build`.
- `sources.jsonl`: 34 sources, R04-S001 to S034. S034 logs every blocked fetch.
- `prospects.csv`: 27 channels, competitors and courses, with columns name, type, url, notes.

### Base-case owner earnings (SDE), from model simulation

| | Year 1 | Year 3 | Year 10 |
|---|---|---|---|
| Revenue | $22.6k | $88.7k | $120.6k |
| SDE | **$16.9k** | **$32.1k** | **$52.7k** |
| EBITDA after founder market wage | −$0.4k | $9.6k | $30.2k |
| Active students at year end | 13 | 40 | 40 |

- **Year 10 is an upper bound.** It assumes he still puts in about 0.3 FTE while in medical school, which is unlikely. Without a hired manager, which is not modelled, the business probably ends around age 22–23.
- **Cumulative retained cash** (after tax and $500/month draws) is about $40k by month 36 and $62k by month 48.
- **Pessimistic case:** revenue of about $6k a year, with SDE around zero to negative from Y1 to Y10. The kill rule would stop it.
- **Optimistic case:** Y3 SDE of $236k. This needs his own verified 520+ MCAT score, national online demand and three ambassadors. I put it below 10% likely, and it conflicts with going into medicine.

**Model mapping.**
- A customer is one paying student. Base spend is $185 per active month, a blend of small-group orgo, 1:1 orgo and some MCAT.
- Churn is 30% a month, so a client lasts about 3.3 months: clients stop at the exam, the final or the semester end.
- New-customer rates are 12-month averages (term-time rate × ~0.7), because the model has no seasonality.
- "Sellers" are student campus ambassadors at about $650/month, not salaried reps.
- Hired tutors are W-2 hourly staff (fractional_staffing = 1), costing $3,575 per tutor FTE-month for 40 students.
- He tutors about 6 h/week himself (0.15 FTE). Founder selling effort is 0.25 in Y1 and 0.30 from Y2. The base demand ceiling is 12 new students a month at UIUC.

### The five numbers that matter most
1. **CHEM 232 pain is real and measurable (B).** About 1,620 graded students a year (Fa25 855, Sp26 679, Su26 87). Mean GPA is 2.52–2.96, and 28–45% finish at C+ or below or withdraw (61% in summer). Source: UIUC grade data compiled from FOIA releases (R04-S013).
2. **His GPA is worth more than this business (A).** At MCAT 510–513, MD acceptance is 70.5% with a GPA above 3.79, 60.0% at 3.60–3.79 and 48.7% at 3.40–3.59 (AAMC Table A-23, R04-S027). MD matriculants average a 3.81 GPA and a 3.75 science GPA.
3. **Free substitutes are already on campus (A).** UIUC students get Kaplan test-prep courses at no cost through a State of Illinois appropriation, and the MCAT is on the list (R04-S022). CARE lists CHEM 232 peer tutoring, the Jeffries Center offers chemistry drop-in help plus 24/7 NetTutor, and the Chemistry Learning Center covers general chemistry (R04-S017, S018, S011).
4. **The local market is small (A, then E).** UIUC sent 362 MD applicants in 2025-26 (AAMC Table A-2); Illinois residents were 2,163 and the national total 54,699. I estimate about 470 paid-tutoring buyers a year campus-wide (E). That supports a base ceiling of about 12 new students a month for one boutique.
5. **Price gap against national MCAT firms (C).** Princeton Review charges $183–329/h, Blueprint $185–250/h, and Shemmassian $137–250/h with 520+ MD tutors. Self-study costs $10–60 a month (Chad's Prep). His room is about $75–100/h for MCAT, but only with a verified 515+ score. Local orgo rates are unverified because Wyzant, Kaplan and Jack Westin returned 403.

### What I verified, and what changed from the team view
**Unchanged:**
- Nerdy (Varsity Tutors) gross margin of 62–66% and operating margin of −30% in FY2025, −15% TTM.
- Chegg revenue down 70%, from $776M in 2021 to $234M TTM.
- No licence is needed to tutor adults.
- Capital "unlocks little".

**New or changed:**
- Market counts (AAMC and UIUC grade data).
- The free Kaplan access, a significant headwind for MCAT courses at UIUC.
- Free CARE tutoring for CHEM 232.
- The GPA–acceptance trade-off, now quantified.
- A tighter kill rule.

**Rules (A):**
- **Student Code 1-402.** It bans helping another student commit an integrity infraction and "allowing others to … prepare any work for a student" without authorisation. Tutoring itself is not prohibited.
- **Student Code 1-302 item 20.** It bans selling or distributing instructor-copyrighted notes or slides, so he must use only original materials.

**Unverified:**
- Whether a course assistant or TA may tutor their own course for pay. I found no rule, so the recommended policy is never to tutor such a course and to ask the department in writing first.
- The Champaign city business licence (site returned 403).
- The DBA filing under 805 ILCS 405 (the statute page returned 503).
- Rules on using university rooms for paid sessions.

**Employment (A):**
- Illinois minimum wage is $15/h.
- Self-employment tax is 15.3%.
- The IRS common-law test points to employing tutors on W-2 rather than as contractors.

### The $1k test (spend about $390; leave the rest unspent)
- **Gate on day 1.** He must have an official A or A- in CHEM 232/236. If not, do not launch orgo tutoring. He must also hold no course-assistant or grader role in any course he tutors.
- **Offer.** An "Orgo Exam Block": four 90-minute sessions, at most four students, for $120, prepaid, with the first session refundable.
- **Lead capture.** Two free "Exam 1 strategy" sessions in week 2 of term, plus pre-health RSO talks and referrals.
- **Continue at day 90 only if all of these hold:**
  - at least 25 paying students;
  - at least $3,500 collected;
  - at least 40% of buyers rebuy for the next exam;
  - every one of his own premed grades at A- or better;
  - no more than 15 h/week on the business.
- **Pivot** if he has 10–24 paying students or demand is mostly 1:1. Move to MCAT tutoring only once he holds a verified 515+ score.
- **Kill if any of these happens:**
  - fewer than 10 paying students by week 10;
  - less than $1,500 collected by day 90;
  - a repeat rate below 25%;
  - any integrity concern from an instructor;
  - any slip in his own grades.

### Fatal risks
1. **His credentials are unknown.** Without a visible A in orgo there is nothing to sell. MCAT tutoring needs 515+ (about the top 12% of applicants score above 517). If he has neither, the business case collapses to the pessimistic one.
2. **It competes with his GPA.** His own exam weeks fall in the same weeks as his clients' exams. A slide from GPA band 3.8+ to 3.6–3.79 costs about 10 percentage points of MD acceptance probability, which far outweighs roughly $30k a year of SDE.
3. **The demand ceiling is low.** Free campus tutoring and free Kaplan absorb much of the market, and AI or self-study tools at $10/month cap prices. Going national means paying for clients: the education-ads benchmark is $77 per lead (R04-S021), which works out to roughly $220–310 per client (E), against funded incumbents that lose money.
4. **An integrity incident** with a client or hired tutor could threaten his own standing as a student.
5. **It ends when he enters medical school.** There is no buyer and essentially no exit value.

### What would make me wrong
- He already holds an A or A+ in CHEM 232/332 and a 520+ MCAT. Premium national MCAT tutoring at $100–150/h would then be open from day 1, and the optimistic path becomes plausible.
- The first semester produces more than 80 paying students, meaning free campus help is not a real substitute and the ceiling is well above 12 a month.
- Groups sustain four or more students per tutor-hour at $25–30 each, pushing contribution above $100 per tutor-hour.
- He drops medicine. That removes the GPA constraint and frees him to work full time, which changes the comparison with the trades services.
- University channels (School of Integrative Biology tutor referrals, Pre-Health) let him list privately, cutting acquisition cost to near zero.
- On the downside, AI tutoring could erase paid course tutoring faster than assumed.

### Bottom line for the founder
Run it at most as a one-semester test of selling and hiring, and only if he has an A in orgo and his GPA is secure. It will probably produce $15–30k a year and useful skills in direct selling and managing peers. It will not build capital that compounds.

The trades bookkeeping/ads services are slower to start and need business-owner credibility. They have far lower churn, run year-round, can be delivered by staff, and keep growing after he starts medical school. That is the better capital engine; the comparison is structural (E). Do not ask the uncle for capital for this business: capital would subsidise it, not accelerate it.

### Access limits this session
These were blocked, so the related numbers are U or E rather than verified:
- 403: kaptest.com, jackwestin.com, wyzant.com, champaignil.gov, champaigncountyclerk.com, ilsos.gov, courses.illinois.edu, wordstream.com.
- 503: ilga.gov.
- DNS not allowed: champaigncounty.gov, cfo.illinois.edu.
- Reddit could not be fetched.
- The BLS API returned a "busy" page, so tutor wage data is missing.

To verify those numbers, those hosts would have to be allowed in the session's network settings. I could not get the national count of MCAT examinees from AAMC pages, so it is U. A curl request with a browser user-agent was refused by the auto-mode classifier, and I did not try to get around it.
