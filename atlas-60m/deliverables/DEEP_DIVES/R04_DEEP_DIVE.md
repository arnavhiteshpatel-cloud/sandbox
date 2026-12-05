# R04: Organic-chemistry / MCAT small-group tutoring for UIUC premeds, scaled into a boutique tutoring agency (re-entry of T27-009)

_Compiled by the coordinator from the deep-dive analyst's structured output (deep_dive.json) because analysts could not write prose files in this environment. Grades: A primary, B association/research, C press/company, D forum/listing, E estimate, U unknown. Source ids refer to research/deep_dives/R04/sources.jsonl and deliverable 14._

## Analyst's summary (verbatim hand-back)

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

## Verdict vs team view

unchanged

## Why

Team PARK holds. New evidence works in both directions. The pain is real and measurable: CHEM 232 has about 1,620 graded students a year, a mean GPA of 2.5-3.0, and 28-45% of students finish at C+ or below or withdraw (R04-S013). Validation costs little and pays out in weeks. Against that: free CHEM 232 tutoring already exists (CARE, Jeffries Center), UIUC students get Kaplan test prep courses free through a State appropriation (R04-S022), the founder's own orgo grade and MCAT score are unknown, and the tutoring hours come out of the same 15 h/week that protects his GPA. Moving from a GPA above 3.79 to the 3.60-3.79 band cuts MD acceptance from 70.5% to 60.0% at MCAT 510-513 (R04-S027). Base SDE is about $17k in Y1, $32k in Y3 and ~$53k in Y10 (if he stays involved), and most of it is his own wage: Y3 EBITDA after market wage is about $10k. It is fast and a good fit, but it is not a capital-generation engine, and capital does not accelerate it.

## Business model

Sell semester packages of small-group (3-4 students) and 1:1 organic chemistry tutoring to UIUC premeds taking CHEM 232/236 (then 332/436). Groups run weekly 90-minute sessions keyed to the course exam calendar, using the founder's own original problem sets (never instructor materials and never graded work), plus paid pre-exam review sessions. Price: ~$30/student-hour in groups (e.g., $120 for a 4-session exam block) and $50-60/h 1:1. Collect payment up front through a payment link. Acquire students through class-cohort word of mouth (GroupMe/Discord), referrals with a $20 credit, pre-health RSO talks, flyers where posting is allowed, and short orgo-mechanism videos. When the founder's ~6 h/week of teaching is full, hire high-scoring students (A in the course, or later a 515+ MCAT) as W-2 hourly tutors at ~$22-30/h and keep the ~45-55% gross spread. Add MCAT tutoring at $75-100/h only once a verifiable 515+ score exists on the team.

## Ideal customer profiles

| name | firmographics | pain | budget_evidence | source_ids |
|---|---|---|---|---|
| Struggling or anxious CHEM 232/236 premed (sophomore) | UIUC; ~1,620 CHEM 232 + ~140-225 CHEM 236 graded students/yr; 28-54% end at C+ or below or W; often after a weak Exam 1 | One C in orgo materially lowers MD odds; science GPA of matriculants averages 3.75 (R04-S026) | Families buy MCAT tutoring at $183-329/h (R04-S002) and Blueprint courses at $595-2,095 (R04-S001); willingness to pay for course tutoring at $25-60/h is UNVERIFIED locally (Wyzant blocked) - E | ["R04-S013", "R04-S026", "R04-S002", "R04-S034"] |
| GPA-protecting premed in CHEM 332 / PHYS 211 / MCB 150 | CHEM 332 ~690/yr (GPA 3.2-3.6), PHYS 211 ~2,200/yr, MCB 150 ~1,070/yr | Wants an A rather than an A-; time-poor | Same as above (E); free CARE/Jeffries options reduce willingness to pay | ["R04-S013", "R04-S017", "R04-S018"] |
| UIUC MCAT taker wanting affordable 1:1 help | 362 UIUC MD applicants in 2025-26 (R04-S005), plus DO/repeat takers (count U); Illinois-resident MD applicants 2,163 | Median applicant MCAT 506.3 vs matriculant 512.1 (R04-S026); national tutoring at $137-329/h | Shemmassian $137-250/h, TPR $183-329/h, Blueprint $185-250/h (R04-S014, R04-S002, R04-S029); free Kaplan courses for UIUC students (R04-S022) | ["R04-S005", "R04-S007", "R04-S026", "R04-S022"] |

## Initial offer

'Orgo Exam Block': 4 weekly 90-minute small-group sessions (max 4 students) before each CHEM 232 midterm, with original practice sets and a mock exam, for $120 (~$20/student-hour). Add-ons: 1:1 at $55/h; 2-hour pre-final review at $40. Satisfaction guarantee: the first session can be refunded. Strictly no help on graded homework, quizzes or exams.

## Pricing

**Our price:** Groups $20-30 per student-hour (~$120 per 4-session exam block); 1:1 orgo $50-60/h; MCAT 1:1 $75-100/h, only with a verified 515+ tutor. Modelled blended spend: $185 per active student-month (E).

**Rationale:** Undercut national MCAT tutoring ($137-329/h) by 50-70% while charging peer-tutor rates for course tutoring. Groups raise effective revenue per tutor-hour to $80-120 while staying affordable. Free substitutes (CARE, Jeffries, CLC, Kaplan All Access, Chad's Prep at $10/month) cap prices.

### Competitor prices

| competitor | price | source_id | grade |
|---|---|---|---|
| The Princeton Review MCAT private tutoring | $183/h (60h) to $329/h (10h) | R04-S002 | C |
| Blueprint MCAT tutoring | 10h $2,500 ($250/h); 40h $7,399 ($185/h); courses $595-$2,095 | R04-S029 | C |
| Shemmassian MCAT tutoring | 10h $2,499 to 80h $10,999 ($137-250/h) | R04-S014 | C |
| MedSchoolCoach / Elite Medical Prep / Varsity Tutors | Not published (consultation) | R04-S003 | C |
| Chad's Prep (self-study) | Orgo master course $10/month; MCAT $60/month | R04-S016 | C |
| Kaplan via Illinois Kaplan All Access | $0 for current UIUC students | R04-S022 | A |
| CARE / Jeffries Center / Chemistry Learning Center | Free university services (CARE cost not stated; presumed free - E) | R04-S017 | A |
| Kaplan paid tutoring, Jack Westin, Wyzant local orgo tutors | UNVERIFIED - sites blocked (403) | R04-S034 | U |


## Market evidence

### Counts

| geo | metric | value | source_id | grade |
|---|---|---|---|---|
| UIUC | CHEM 232 graded students per year (Fa25+Sp26+Su26) | ~1,621 | R04-S013 | B |
| UIUC | CHEM 232 share C+ or below or W | 28% (Fa25) to 45% (Sp26); 61% summer | R04-S013 | B |
| UIUC | CHEM 332 / 236 / 436 students per year | ~690 / ~140-225 / ~75 | R04-S013 | B |
| UIUC | MD applicants 2025-26 | 362 | R04-S005 | A |
| UIUC | Pre-Health Canvas site users (engaged pre-health proxy) | ~2,700-3,300 per year | R04-S024 | A |
| UIUC | Health Professions advising appointments 2024-25 | 1,202 | R04-S024 | A |
| Illinois | Illinois-resident MD applicants 2025-26 | 2,163 | R04-S007 | A |
| US | MD applicants 2025-26 / matriculants | 54,699 / 23,440 | R04-S006 | A |
| US | Annual MCAT examinees | UNVERIFIED (AAMC pages 404/blocked); likely well above the 54,699 applicants (E) | R04-S034 | U |
| UIUC | Paid-tutoring buyers per year (organic + other premed courses + MCAT) | ~470 (E; ~10% of organic enrolments, ~3% of other premed-course enrolments, ~15% of MCAT takers) | R04-S013 | E |

**Notes:** Reachable paid demand at UIUC is a few hundred students a year, not thousands, because free tutoring is plentiful. A boutique taking ~30% of it gets ~12 new students a month averaged over the year, which is the base demand ceiling. National MCAT tutoring is large but contested by well-funded incumbents, and buying clients through ads costs far more than referrals do (Education CPL $77.48, R04-S021).


## Competitors

| name | pricing | positioning | weakness | source_id |
|---|---|---|---|---|
| Free UIUC services (CARE, Jeffries Center, CLC, MCB Learning Center, residence-hall tutoring) | Free | Walk-in peer/TA help; CARE explicitly lists CHEM 232 | Walk-in, not exam-structured; CLC covers gen chem only; CARE aimed at engineers | R04-S017 |
| Illinois Kaplan All Access | Free to UIUC students | State-funded test prep courses incl. MCAT | Self-directed; which MCAT products are included is unclear | R04-S022 |
| Blueprint Prep | $185-250/h tutoring; $595-2,095 courses | Premium MCAT, 515+ course | Price | R04-S029 |
| The Princeton Review | $183-329/h | Brand plus guarantee | Price; generic tutors | R04-S002 |
| Shemmassian / MedSchoolCoach / Elite Medical Prep | $137-250/h or by consultation | MD tutors, 520+ | Price; no course-level orgo focus | R04-S014 |
| Varsity Tutors (Nerdy) / Wyzant | Not public / unverified | Marketplaces | Variable tutor quality; Nerdy loses money (op. margin -30% FY2025) | R04-S019 |
| Chad's Prep, Khan/YouTube, AI tutors | $0-60/month | Self-study | No accountability; but substitutes erode willingness to pay (Chegg revenue -70%) | R04-S030 |

## Customer acquisition

### Channels ranked

| channel | why | cost_per_month | expected_conversion | grade |
|---|---|---|---|---|
| Classmate word of mouth plus referral credit ($20) from current clients | Orgo cohorts are tight; trust transfers | $0-100 | 30-50% of referred leads buy (E) | E |
| Pre-health RSO meetings and Career Center events (Kick Off, Grad Fair) | Concentrated premed audiences; leaders attend Kick Off (R04-S008) | $0 | 2-5% of attendees take a free sample session; 30-40% of those buy (E) | E |
| Short orgo-mechanism videos / Instagram / TikTok with a free 'Exam 1 strategy' session | Cheap trust-building content | $0-100 boosts | U | E |
| Flyers where posting is allowed (Chemistry, Life Sciences, residence halls) | Local, cheap | $30 | Low (E) | E |
| Wyzant/Varsity Tutors profiles | Existing demand | Platform fee (unverified) | U | U |
| Google Ads ('orgo tutor Champaign', 'MCAT tutor online') | Intent | $100-500 test | Education CPC $4.81, conv 13.1%, CPL $77.48 (R04-S021); lead-to-client 25-35% (E) | B/E |

### Funnel

**Touches per week:** ~100-200 reach events in term (posts, class announcements, RSO talks, DMs)

**Reply or connect rate:** 5-10% (E)

**Meeting rate:** 40-60% of replies book a free 20-min consult or sample session (E)

**Close rate:** pessimistic 20% / base 40% / optimistic 55% of sample-session attendees buy (E)

**Cycle days:** 1-10 (purchases cluster in the 2 weeks before each exam)

**Grade:** E

**Notes:** All conversion rates are estimates; the $1k test exists to measure them. Demand peaks before exams (late Sept, Oct, Nov, finals; Feb, Mar, Apr, finals).



## Regulatory assessment

| requirement | authority_or_statute | founder_can_do_at_19 | cost_usd | source_id |
|---|---|---|---|---|
| Never help on graded work; never take or share exams/quizzes; never 'prepare any work for a student' | UIUC Student Code 1-402 (Cheating; Facilitating Infractions) | yes | 0 | R04-S009 |
| Do not sell or distribute instructor slides/notes/course materials; use only original materials | UIUC Student Code 1-302 item 20 | yes | 0 | R04-S010 |
| Follow each course syllabus's rules on shared study aids and exam files | UIUC Student Code 1-402 (instructor-specific policies) | yes | 0 | R04-S009 |
| Do not tutor for pay in any course/section where he (or a hired tutor) is a course assistant, grader or TA. No UIUC rule was found; adopt this as policy and ask the Chemistry department in writing before hiring course assistants | UNVERIFIED (department/employment rules not found) | yes | 0 | R04-S033 |
| Use of university rooms for paid sessions | UNVERIFIED facility-use rules; use public library rooms, cafes or Zoom | yes | 0 | R04-S034 |
| Assumed business name (DBA) filing with the county clerk if trading under a name other than his own | Illinois Assumed Business Name Act, 805 ILCS 405 (statute page 503 this session - not re-verified) | yes | U (small county fee) | R04-S034 |
| City of Champaign business licence | UNVERIFIED (champaignil.gov 403); tutoring is not believed to be a licensed category (E) | yes | U | R04-S034 |
| Self-employment tax and quarterly estimates | IRS: SE tax 15.3% on net earnings >= $400 | yes | 15.3% of ~92% of net | R04-S031 |
| Hired tutors: W-2 employment, Illinois minimum wage $15/h, payroll taxes, workers' comp and unemployment registration | Illinois Minimum Wage Law; IRS common-law test (Illinois state tests not fetched) | yes | ~8-12% on top of wages plus payroll service (U) | R04-S020 |
| FTC endorsement rules for testimonials and score/grade claims (substantiate any 'grade improved' claims) | FTC Endorsement Guides 16 CFR 255 (not fetched this session - E) | yes | 0 | R04-S034 |

## Operations and fulfilment

### Steps

| step | who | hours_per_unit | tools |
|---|---|---|---|
| Intake: form plus 15-min call; diagnostic of exam-1 errors; place the student in a group by instructor/section | Founder (later ops lead) | 0.4 | Google Forms, Calendly |
| Prepay through a payment link; confirm no-graded-work policy in writing | Founder | 0.1 | Stripe payment link |
| Weekly 90-min group session using original problem sets keyed to the syllabus topics | Founder or hired tutor | 1.5 h per group (~0.4-0.5 h per student) | Whiteboard, model kits, Zoom |
| Write original practice sets and mock exams (reused across semesters) | Founder | ~20 h per course once, then ~2 h/week upkeep | Google Docs, ChemDraw alternatives (free) |
| Pre-exam review session (2 h) | Founder/tutor | 2 h per cohort | Room/Zoom |
| Tutor recruiting: A in course + mock teaching + references; train on the integrity policy | Founder | ~4 h per hire | Google Forms |
| Quality control: post-exam survey, grade outcome (self-reported), rebooking | Founder | 0.1 | Forms, spreadsheet |

### Tools

| tool | price | purpose |
|---|---|---|
| Stripe payment links | ~2.9% + $0.30 per charge (not re-verified, E) | Prepayment |
| Google Workspace | ~$7-8/user/month (E) | Email, docs, forms |
| Calendly free or similar | $0 | Scheduling |
| Zoom Pro | ~$13-16/month (E) | Online sessions |
| Payroll service (Gusto or similar), once tutors are hired | ~$50-100/month (U) | W-2 tutors |
| General/professional liability insurance | ~$300-600/yr (U) | Optional risk cover |


## Unit economics

**Price per unit:** $185 per active student-month blended (E); ~$600 lifetime revenue per student (3.3 months)

**Variable cost per unit:** ~$9 (5%) processing/materials + ~$89 hired-tutor cost if tutor-delivered ($3,575 per tutor FTE-month / 40 students)

**Gross margin pct:** ~47% tutor-delivered; ~95% founder-delivered before charging his time

**Cac:** $35 (base, referral-led); $220-310 if bought through paid search (E from R04-S021)

**Ltv:** ~$290 contribution (tutor-delivered) to ~$590 (founder-delivered)

**Payback months:** <1 (prepaid)

**Grade:** E

**Notes:** Each delivered hour earns roughly $55-120 depending on group size. Hired tutors cost ~$27/h loaded. Margins look healthy, but absolute profit is capped by local demand (~12 new students/month) and by 30%/month churn.


## Decision-critical numbers re-verified

| claim | team_value | verified_value | changed | source_id | grade |
|---|---|---|---|---|---|
| Local tutoring prices | Not verified (Wyzant blocked) | National MCAT tutoring $137-329/h (Princeton Review, Blueprint, Shemmassian); local orgo rates still unverified (Wyzant/Kaplan/Jack Westin blocked) | True | R04-S002 | C |
| Nerdy (Varsity Tutors) margins | GM 62-70%, op margin -30% FY2025 | GM 62.3% FY25 / 65.7% TTM; op margin -29.9% FY25 / -14.9% TTM | False | R04-S019 | B |
| Chegg revenue decline | -70% 2021-TTM | $776.3M (2021) -> $234.2M TTM Sep-2026 (-70%) | False | R04-S030 | B |
| Market size at UIUC | not quantified | CHEM 232 ~1,620 students/yr; 362 UIUC MD applicants (2025-26) | True | R04-S005 | A/B |
| Competition from free resources | 'free campus resources' mentioned | CARE lists CHEM 232; free Kaplan courses for all UIUC students via State appropriation | True | R04-S022 | A |
| Licences | None; academic-integrity rules | Confirmed for tutoring. Student Code 1-402 and 1-302(20) verified; DBA and city licence unverified | False | R04-S009 | A |
| Startup capital | $200 | $150-400 (E) | False | R04-S034 | E |
| Year-3 owner income base | $35k | $32k SDE base (model); ~$10k EBITDA after market wage | False | R04-S013 | E |
| Kill criterion | <20 paying students in first semester | Kill <10 paying by week 10; continue >=25 paying, >=$3.5k collected and >=40% repeat by day 90, with founder GPA intact | True | R04-S013 | E |
| Cost of GPA slippage | 'competes for his own study time' | At MCAT 510-513, acceptance is 70.5% at GPA >3.79 vs 60.0% at 3.60-3.79 vs 48.7% at 3.40-3.59 | True | R04-S027 | A |

## The 28 research questions

**1. What is sold.** What is sold: exam-structured small-group and 1:1 tutoring for organic chemistry (CHEM 232/236/332/436) and later the MCAT, sold as semester or exam-block packages to UIUC premeds.

**2. Who pays.** Who pays: the student, often with parents' money. Not the university.

**3. Why they pay.** Why: organic chemistry is the premed weeder course. CHEM 232 mean GPA is 2.5-3.0, with 28-45% at C+ or below or W (R04-S013), while MD matriculants average a 3.75 science GPA (R04-S026). One C materially lowers admission odds (R04-S027).

**4. Problem solved.** Problem solved: structured, exam-timed practice and accountability that walk-in free help does not provide; protects GPA.

**5. Purchase frequency.** Purchase frequency: per exam block or semester; mean client life ~3.3 months (E); repeat into CHEM 332 and the MCAT possible.

**6. Competitors.** Competitors: free CARE/Jeffries/CLC/MCB help; free Kaplan All Access; Blueprint, Princeton Review, Kaplan, Shemmassian, MedSchoolCoach, Elite Medical Prep, Jack Westin; Varsity Tutors, Wyzant; Chad's Prep, YouTube and AI tutors.

**7. How successful companies acquire customers.** How incumbents acquire: national firms use SEO/paid search, content and free trials (Education CPL ~$77, R04-S021). Local peer tutors rely on word of mouth, marketplaces and class group chats (D/E).

**8. Actual market prices.** Market prices: MCAT $137-329/h (R04-S002, R04-S014, R04-S029); MCAT courses $595-2,095 (R04-S001); self-study $10-60/month (R04-S016); free Kaplan and campus help. Local orgo tutoring rates UNVERIFIED (Wyzant blocked); assumed $25-60/h (E).

**9. Gross and net margins.** Margins: gross ~47% on tutor-delivered hours and ~95% founder-delivered before his time. Base SDE margin ~36% in Y3 ($32k on $89k revenue). EBITDA after founder market wage ~$10k (11%). Nerdy runs 62-71% gross but negative operating margin at scale (R04-S019).

**10. Sales cycle.** Sales cycle: 1-10 days, clustered before exams.

**11. Licences/insurance.** Licences: none for tutoring adults (E). DBA filing if using a trade name (805 ILCS 405, not re-verified); city licence unverified; SE tax; W-2 compliance for tutors. Binding rules are UIUC Student Code 1-402 and 1-302(20). All doable at 19.

**12. Difficulty of establishing credibility.** Credibility: easy IF he has an A in CHEM 232/236 and can show it. MCAT credibility needs a 515+ (top ~12% of applicants score >517, R04-S027). His grades and MCAT are UNKNOWN, which is the single biggest gate.

**13. Initial capital.** Initial capital: $150-400.

**14. Capital to scale.** Capital to scale: <$10k to reach the UIUC ceiling; more capital does not create demand.

**15. What $1,000 validates.** $1,000 validates: whether 25+ UIUC students will prepay within one semester, at what price and repeat rate, while his own GPA holds (see validation_1000).

**16. What invalidates.** Invalidated by: <10 paying students by week 10 of term; repeat rate <25%; any instructor integrity concern; his own premed grades slipping.

**17. Founder hours.** Founder hours: ~15-16 h/week in term (10 selling/admin plus 6 teaching), near zero in summer. These are the hours that protect his GPA.

**18. Can employees do it.** Can employees do it: yes. High-scoring students can deliver groups after light training. Quality control and recruiting stay with the founder. Tutor turnover is high because students graduate.

**19. Recurring?.** Recurring: partial. Semester-bound, ~30%/month churn, summer gap.

**20. What stops replication.** What stops replication: almost nothing. Any A student can do it; the only defences are brand, reviews and an accumulated problem bank.

**21. Operational risks.** Operational risks: integrity accusations; tutor no-shows; scheduling around exams; refund disputes; seasonality; misclassifying tutors as contractors.

**22. Likely bottleneck.** Likely bottleneck: local paid demand (~12 new/month base ceiling) and founder time during his own exam weeks, which coincide with clients' exam weeks.

**23. What extra capital unlocks.** What extra capital unlocks: little. Paid ads and multi-campus expansion are possible only after the unit economics are proven, and incumbents with capital lose money.

**24. Recession performance.** Recession: mostly resilient (premed demand is counter-cyclical-ish and parent-funded), though discretionary spending on tutoring can soften (E).

**25. Failure modes.** Failure modes: no credential; demand sated by free help; he cannot sell during his own exams; GPA slips; AI tutors drive prices down; tutors poach clients.

**26. Exit.** Exit: essentially none. Founder- and campus-dependent; at best a 0-1.5x SDE sale to a student successor (no verified comps).

**27. Skills built even if it fails.** Skills built even if it fails: direct selling, pricing, hiring and managing peers, payroll compliance, content creation. Mastering orgo and MCAT content also helps his own MCAT.

**28. Can it generate capital for a larger venture.** Can it generate capital for a larger venture: only modestly. Base ~$17-32k/yr SDE, of which ~$10k is above a market wage, so it yields perhaps $30-60k cumulative retained cash over the college years. That is a useful seed and proof of selling ability, but a weaker engine than a recurring B2B service (e.g., bookkeeping or ads for trades).

## The $1,000 validation challenge

### Spend items

| item | usd | why |
|---|---|---|
| Printed flyers/handouts for first sample sessions | 60 | Cheap local reach |
| Organic model kits and whiteboard markers | 60 | Session quality |
| Social boosts for one 'Exam 1 strategy' free session | 100 | Measure paid-reach conversion |
| Domain plus one-page site (optional) | 20 | Credibility; not evidence |
| Refund reserve (first-session guarantee) | 150 | Lowers purchase risk |
| Unspent reserve | 610 | Do not spend because budget exists; use only for a second-semester ad test if month-1 thresholds pass |

### Day1

- Write down his actual CHEM 232/236 grade (and 332 if taken) with an official transcript screenshot. If below A-, do NOT launch orgo tutoring; consider gen chem only if he has an A there, or stop.
- Confirm he holds no course-assistant, grader or TA role in any course he plans to tutor, and read the CHEM 232 syllabus integrity section.
- Draft the offer ('Orgo Exam Block', 4 x 90 min, $120, groups of up to 4) and a written no-graded-work policy; create a payment link.

### Week1

- List channels: CHEM 232 cohort chats he can legitimately join, pre-health RSO officer contacts from public RSO pages, Career Center Pre-Health Kick Off/events, residence-hall boards where posting is permitted.
- Write 2 original problem sets for CHEM 232 Exam 1 topics.
- Schedule 2 free 45-minute 'Exam 1 strategy' sessions in week 2 of term (lead capture, no graded content).

### Month1

- Run the free sessions; offer the Exam 1 block to attendees with prepayment.
- Target >=10 paying students and >=$1,000 collected before Exam 1.
- Log hours each week (selling, teaching, own study) and his own quiz/exam scores.

### Day90

- Target >=25 paying students cumulative, >=$3,500 collected, >=40% of Exam 1 buyers rebuying for Exam 2/3.
- Hire and trial one tutor (A in course) on one group, rated >=4.5/5 by students.
- Founder's own term grades on track (no premed course below A-), and tutoring <=15 h/week.

**Continue if:** >=25 paying students AND >=$3,500 collected AND >=40% repeat purchase by day 90 AND founder's own premed grades all >= A- AND tutoring hours <=15/week

**Pivot if:** 10-24 paying students, or demand concentrated in 1:1 rather than groups (switch to 1:1 premium pricing); or MCAT inquiries dominate (pivot to MCAT only after he holds a verified 515+ score)

**Kill if:** <10 paying students by week 10 of term, OR <$1,500 collected by day 90, OR repeat rate <25%, OR any instructor/integrity concern, OR any decline in the founder's own premed grades attributable to the time spent

**Why this tests real demand:** Every success metric is prepaid cash from students who are not his friends' favours (track the source of each sale) plus repeat purchase within the same term. Free sessions are only lead capture; a website, flyers or an LLC count for nothing.


## Proving backing-worthiness

**Smallest credible demonstration:** Two consecutive semesters with >=40 paying students each, >=40% repeat, CAC <$60, a hired tutor delivering >=50% of hours at >=45% gross margin, and the founder's GPA intact. Even then, outside capital would only fund a second campus or an online MCAT test, with no predictable return.

**Accelerate vs subsidise:** Capital mostly subsidises. Demand, not cash, binds: local paid demand is a few hundred students a year, and national incumbents with capital lose money (Nerdy operating margin -30% FY2025). The uncle's capital is not useful yet and should not be requested for this business.


## Recession behaviour

Premed demand is steady and students keep buying grade protection. Parental budgets could tighten (E). AI substitution (Chegg -70% revenue) is a larger threat than recessions.

## Failure modes

- Founder lacks a visible A in orgo or a 515+ MCAT, so he has no credibility
- Free CARE/Jeffries/CLC help and free Kaplan satisfy most students
- His own exam weeks coincide with clients' exam weeks, so delivery or grades suffer
- GPA slips, damaging the medicine option, which is worth far more than this business
- Integrity complaint (e.g., a client asks for help with graded homework)
- Tutors leave with the clients
- AI tutors compress prices
- Founder enters medical school and the business has no operator

## Exit path

**Path:** Hand over or sell to a student successor or a local tutoring firm for a small sum; no institutional buyer for a single-campus tutoring brand.

### Comps

| deal_or_benchmark | multiple | source_id | grade |
|---|---|---|---|
| Nerdy Inc (Varsity Tutors) public platform | Loss-making at operating level; not comparable | R04-S019 | B |
| Chegg (study-help) revenue collapse | Revenue -70% 2021-TTM: shows multiple compression in the category | R04-S030 | B |
| Small tutoring business sale comps | UNVERIFIED (BizBuySell etc. not fetched); assume 0-1.5x SDE | R04-S034 | E |


## Realistic ceiling

UIUC only: ~$30-50k SDE/yr (mostly founder wage). With online national MCAT tutoring and a full-time founder who holds a 520+ score: perhaps $150-400k EBITDA (optimistic model Y3 SDE $236k), which conflicts with his medicine path.

## Pathway C (capital engine -> larger enterprise)

Weak. Two possible bridges: (1) the cash (~$30-60k over college) and the proof that he can sell, hire and manage provide seed money and credibility for a B2B service business; (2) a later online premed/MCAT advising brand (MedSchoolCoach-like) run by hired MD tutors, which needs national CAC skills and his own elite score. Neither path builds $60M of net worth by itself.

## What would make this recommendation wrong

- He already has an A+/A in CHEM 232 and 332 and a 520+ MCAT, so premium MCAT tutoring at $100-150/h with national demand is open to him from day one
- Local paid demand is much larger than estimated (e.g., >80 paying students in the first semester), which would mean free campus help is not a real substitute
- Group sessions sustain 4+ students per tutor-hour at $25-30/student-hour, pushing contribution well above $100 per tutor-hour
- He decides not to pursue medicine, removing the GPA constraint and freeing 30-40 h/week
- UIUC allows listing private tutors via SIB/Pre-Health channels, cutting CAC to near zero
- AI tutoring makes human tutoring obsolete for course content faster than assumed (downside)

## Launch kit

**Cold call script:** (For pre-health RSO officers, by phone only if a public org number exists; otherwise in person at an event.) 'Hi, I'm [Name], a UIUC premed who [earned an A in CHEM 232 - only if true]. I run small, exam-timed organic chemistry study groups. Since a lot of your members are in CHEM 232 this term, I'd like to give a free 20-minute talk on how to prepare for orgo exams. No pitch beyond a short mention at the end that paid small groups exist. Would a meeting in the next three weeks work?'

### Cold emails

- Subject: Free 20-min orgo exam-prep talk for [Org] members. Hi [Officer], I'm a UIUC premed who [got an A in CHEM 232 - only if true]. Many members take CHEM 232 this term; I'd like to give a free 20-min talk on mechanisms and exam strategy (no graded content, original materials only). Could I take a slot at a meeting before Exam 1? - [Name]
- Follow-up 1: Hi [Officer], following up on the free orgo exam-prep talk. Happy to fit any 20-minute slot, or to share a one-page mechanism cheat-sheet with members instead. - [Name]
- Follow-up 2: Hi [Officer], last note from me. If a talk doesn't fit this term, I'm glad to send the free cheat-sheet for your newsletter. Thanks either way. - [Name]

**Linkedin message:** (For tutor recruiting.) Hi [Name], I saw you're a UIUC chem/biochem student. I run small-group orgo tutoring for premeds and am hiring tutors who earned an A in CHEM 232/332: $22-30/h, 3-8 h/week, and you set your own schedule. Interested in a 15-minute chat?

**Voicemail:** Hi, this is [Name] returning your question about orgo study groups. Exam-block groups start [date], $120 for four 90-minute sessions with four students max. You can text or call me back at [number]. Thanks!

### Discovery questions

- Which section and instructor are you in, and when is your next exam?
- What was your Exam 1 score, and which topics cost you the most points?
- How many hours a week do you study orgo now, and how?
- Have you used CARE, Jeffries or office hours? What was missing?
- Do you prefer a small group or 1:1, and what budget per week works?
- Who is paying: you or your parents?
- Are you also planning the MCAT, and when?

### Objections

| objection | response |
|---|---|
| CARE/office hours are free | Use them! Groups add a fixed weekly plan, original exam-style problems and a mock exam before each test. Try the first session risk-free. |
| I can just use YouTube/AI | Great for explanations. What we add is timed practice, accountability and someone who spots your error patterns. Many students use both. |
| Too expensive | Groups are about $20-30 an hour per student, a fraction of the $183-329/h that national MCAT tutors charge. The first session is refundable. |
| Is this allowed? | Yes. Tutoring is allowed; we never touch graded homework, quizzes or exams and use only our own materials, consistent with Student Code 1-402. |
| Are you qualified? | [Show actual grade/score - if none, do not sell]. Tutors are hired only with an A in the course. |

**Proposal outline:** One page: the problem (exam dates, topics); format (4 x 90 min, max 4 students); materials (original sets plus a mock exam); tutor credentials (verified grade); price and refund policy; integrity policy; schedule and location (library room or Zoom); payment link.

### Suppliers or partners

| name | role | source_id |
|---|---|---|
| UIUC Career Center Pre-Health Advising (events/info only; no endorsement assumed) | Audience/events | R04-S008 |
| ACS Student Chapter (UIUC) | Tutor recruiting pool | R04-S011 |
| School of Integrative Biology advising (tutor referrals) | Possible referral listing | R04-S028 |
| Stripe / scheduling / Zoom | Payments and delivery | R04-S034 |

### Software stack

| tool | price | purpose |
|---|---|---|
| Stripe payment links | ~2.9% + $0.30 (E) | Prepayment |
| Google Workspace or free Gmail/Forms | $0-8/month | Email, intake |
| Calendly free | $0 | Booking |
| Zoom (free, then Pro ~$13-16/month, E) | $0-16 | Online groups |
| Google Sheets CRM | $0 | Leads, repeat tracking, hours log |
| Payroll service once tutors are hired | ~$50-100/month (U) | W-2 compliance |

**Student weekly schedule:** Term week (15 h): Mon 1 h lead follow-ups and scheduling; Tue 1.5 h group A and 1 h problem-set writing; Wed 1.5 h group B; Thu 1.5 h group C or a 1:1; Fri 1 h RSO/talk outreach; Sat 2 h content (video plus mock exam) and 1 h tutor coordination; Sun 1.5 h admin, bookkeeping and weekly metrics. Hard stop: during his own exam weeks, cut to groups only (~4.5 h) and pause all selling.

### Weekly metrics

| metric | target |
|---|---|
| New paying students | >=3/week in the first 10 weeks of term |
| Cash collected | >=$350/week in term |
| Repeat purchase rate (next exam block) | >=40% |
| Students per group session | >=3 |
| Founder tutoring+business hours | <=15 |
| Founder own course performance | No premed assessment below A- average |
| Integrity incidents | 0 |

### First 10 actions

- Verify and document his own CHEM 232/236 grade (gate)
- Confirm no CA/TA/grader role in target courses; read syllabus integrity rules
- Write the no-graded-work policy and refund policy
- Build 2 original Exam 1 problem sets
- Create a payment link and intake form
- Identify pre-health RSOs and officers from public pages; prepare the talk
- Book library/online space for 3 weekly group slots
- Run 2 free 'Exam 1 strategy' sessions in week 2 of term
- Sell the Exam 1 block; track each sale's source
- At week 10, compare against the kill/continue thresholds and log his own grades

