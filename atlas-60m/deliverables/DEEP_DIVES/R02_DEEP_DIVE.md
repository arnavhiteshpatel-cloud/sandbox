# R02: Contingency (later contract) recruiting of lab, QC/QA and plant-technical staff for central-Illinois and Midwest manufacturers and labs (T07-001 merged with T07-003)

_Compiled by the coordinator from the deep-dive analyst's structured output (deep_dive.json) because analysts could not write prose files in this environment. Grades: A primary, B association/research, C press/company, D forum/listing, E estimate, U unknown. Source ids refer to research/deep_dives/R02/sources.jsonl and deliverable 14._

## Analyst's summary (verbatim hand-back)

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

## Verdict vs team view

weakened

## Why

Primary checks confirm the legal and unit economics: employer-paid search needs no Illinois licence (IDOL FAQ quoting 225 ILCS 515 exclusion, A), perm gross margin is ~100% (GEE 10-K, A), fees are a percentage of first-year pay with a 90-day guarantee (Robert Half 10-K, A), and a ~$62k blended salary at ~20% gives ~$11.5k net per placement. But the volume side is much weaker than the team assumed. The core occupations are tiny locally (Champaign-Urbana MSA has 20 chemical technicians and 80 chemists; all Illinois has 1,320 chemical technicians and 3,040 chemists; IDES OEWS 2025, A). Veteran recruiters' modal output is 1-5 placements a year (Top Echelon 2026, C). Under the red-team premed caps (0.2/0.3 FTE), the base case is about 3.6 placements a year: SDE ~$5k in year 1, ~$33k in year 3 and ~$35k in year 10, against the team's $90k (0.37x) and the blind $50-55k (~0.64x). It is a real but small, lumpy, slow side-income (first fee around month 7, cash around month 8). It is not a fast cash engine and not a compounding one, because a junior hire at base productivity only covers their own cost. Merging in T07-003 helps a little: Illinois has 12,100 industrial machinery mechanics at a $78k median, so the same plant HR buyers have a larger, better-paid pool. The contract arm adds recurring spread but probably triggers Illinois DTLSA registration ($3,000/yr + $5,000 bond) for non-'professional' lab techs. Keep it as a cheap, skill-building side test, not as the cash engine.

## Business model

Sign standard contingency fee agreements (20% of first-year base salary; 18% floor; 90-day pro-rata refund or free replacement; fee due 30 days after start) with HR or plant/lab managers at small and mid-sized food, ag-processing, chemical, packaging and contract-testing employers within ~120 miles of Champaign (Decatur, Danville, Peoria, Bloomington, Paris, Gridley, west-central Indiana), plus Chicago-area and Midwest labs by phone. Take only open, posted, hard-to-fill roles at $50-95k: QC/lab technician II+, QC chemist, microbiologist, food-safety/QA specialist or supervisor, and maintenance/controls technician. Source candidates through LinkedIn, the job-board resume databases and referrals. Screen them on technique (HPLC/GC, titration, micro plating, GMP/SQF documentation; for maintenance: PLC, hydraulics). Submit 2-3 vetted candidates within 5 business days, manage interviews and the offer, and invoice on the start date. Never charge candidates, which keeps the business outside the Private Employment Agency Act. Add W-2 contract or contract-to-hire placements only after (a) a client asks in writing, (b) a payroll funder or employer-of-record has approved the client's credit, and (c) DTLSA registration is done if the workers are not 'professional'.

## Ideal customer profiles

| name | firmographics | pain | budget_evidence | source_ids |
|---|---|---|---|---|
| Small/mid food & ag processors in central Illinois | NAICS 311/3112; 50-500 employees; 1-3 plant QA/lab staff and 5-30 maintenance techs; HR generalist, no recruiter. Examples observed hiring: Stratas Foods, Macon Foods, Tillamook (Decatur), Watershed Foods (Gridley), Ferrero (Bloomington), Cargill (Paris), Conagra (Henning), Kraft Heinz (Champaign). | Night-shift QA/lab techs and maintenance techs churn; vacancies stall batch release, SQF/BRC audits and uptime. Small labour pool: Decatur MSA has 420 inspectors/testers at a $59,010 median and 160 industrial machinery mechanics. | They already pay agencies: an agency (BlackRock Resources) is posting a Decatur QC lab tech at $21.42/h (R02-S017), and 12+ DTLSA-registered generalist agencies have central-IL branches (R02-S021). Perm fee levels for these employers are unverified (U). | ["R02-S013", "R02-S015", "R02-S016", "R02-S017", "R02-S021"] |
| Chemical, coatings, cleaning-products and packaging plants with QC labs | NAICS 325/326; IL has 665 chemical-mfg establishments (40,553 emp) and 620 plastics/rubber; Champaign County has 8 chemical plants (427 emp) and 8 plastics plants (1,158 emp). Examples: PurposeBuilt Brands (Champaign, Chemist I), Daubert Chemical, Dover Chemical, Plastipak (Champaign). | Need QC chemists and technicians who can run wet chemistry and chromatography; Champaign MSA has only 20 chemical technicians. | IL chemical technicians earn a $63,622 median (entry $45,304), so a 20% fee is about $9-13k (R02-S013). Fees are not published (U). | ["R02-S013", "R02-S015", "R02-S016"] |
| Contract-testing and environmental/food labs | NAICS 541380: 292 IL establishments (7,415 emp), 7 in Champaign County, 4 in Peoria, 4 in Macon. Examples: Tentamus (Decatur), Pace Analytical (Peoria), Accugen (Addison), SGS (Lincolnshire), Bureau Veritas (Lake Zurich). | High-volume analyst turnover and shift coverage; analysts are needed fast for contract-driven backlogs. | Large testing networks also use insourcing/contract models (Eurofins PSS posting GMP chemists, R02-S016). Fee willingness for small labs is unknown (U). | ["R02-S015", "R02-S016"] |

## Initial offer

'Lab & plant technical search': contingency, no fee unless hired. 20% of first-year base (18% for a second hire in 12 months). 2-3 screened candidates within 5 business days or the client can walk away. 90-day guarantee (one free replacement, or pro-rata refund if the client prefers). Founder screens technique himself (chemistry background). Optional later: contract-to-hire at a quoted bill rate with conversion fee waived after 520 hours (E).

## Pricing

**Our price:** 20% of first-year base salary, 18% floor for repeat clients; invoice at start, net 30; 90-day free replacement or pro-rata refund. Contract (later): bill 1.45-1.55x pay (E).

**Rationale:** Top Echelon network average fee 21.5% (2018, C) and its contingency range 10-35% (C); retained executive search ~33% (Heidrick 10-K, A) is not attainable for him. A newcomer must price at or slightly below market, and 20% on a $62k blended salary gives ~$12.4k gross, or ~$11.5k after a ~5-7% falloff allowance (GEE falloffs ~4.8% of direct-hire revenue, A).

### Competitor prices

| competitor | price | source_id | grade |
|---|---|---|---|
| Top Echelon split network (independent recruiters) | Average fee 21.5% of starting salary; avg fee $20,283 on $93,407 salary (2018 data) | R02-S010 | C |
| Contingency recruiters generally (vendor guidance) | 10-35% of first-year wages | R02-S011 | C |
| Retained executive search (Heidrick & Struggles) | ~one-third of first-year compensation | R02-S009 | A |
| Robert Half permanent placement | 'Generally a percentage of the new employee's annual compensation'; 90-day guarantee; average fee +3.8% in 2025 (percentage not disclosed) | R02-S005 | A |
| Contract staffing gross margin (Kforce flex / GEE professional contract) | 25.8% / 25.5% gross margin on billings | R02-S006 | A |
| BlackRock Resources (agency, Decatur lab tech) | Pays contractor $21.42/h; bill rate not public (U) | R02-S017 | C |


## Market evidence

### Counts

| geo | metric | value | source_id | grade |
|---|---|---|---|---|
| Illinois | Chemical technicians employed / median wage (2025) | 1,320 / $63,622 | R02-S013 | A |
| Illinois | Chemists employed / median | 3,040 / $87,616 | R02-S013 | A |
| Illinois | Biological techs / food science techs / other life-phys-sci techs / food scientists | 790 / 290 / 750 / 780 | R02-S013 | A |
| Illinois | Inspectors, testers, sorters, samplers (QC inspectors) / median | 31,700 / $49,013 | R02-S013 | A |
| Illinois | Industrial machinery mechanics (T07-003 arm) / median | 12,100 / $78,355 | R02-S013 | A |
| Champaign-Urbana MSA | Chemical techs / chemists / biological techs / food scientists / ag techs / QC inspectors | 20 / 80 / 80 / 30 / 70 / 490 | R02-S013 | A |
| Decatur MSA | Inspectors/testers (median) / industrial machinery mechanics | 420 ($59,010) / 160 | R02-S013 | A |
| Illinois | Estimated annual openings, core lab occupations (chem/bio/food/env/ag techs + chemists + food scientists etc.) | ~870/yr (IDES employment x O*NET national openings ratios 7-14%) | R02-S022 | E |
| Illinois | Estimated annual openings, industrial machinery mechanics | ~1,200/yr (12,100 x 9.9%) | R02-S022 | E |
| Illinois | Establishments: food mfg / chemical mfg / pharma / testing labs / scientific R&D (CBP 2023) | 1,433 / 665 / 69 / 292 / 521 | R02-S015 | A |
| Champaign County | Establishments: food mfg / chemical / plastics / testing labs / sci R&D | 15 (1,381 emp) / 8 (427) / 8 (1,158) / 7 (136) / 39 (359) | R02-S015 | A |
| Macon County (Decatur) | Food mfg / grain & oilseed milling / chemical mfg establishments | 21 (1,620 emp) / 11 (1,397) / 5 (1,120) | R02-S015 | A |
| 8 Midwest states (IL, IN, WI, MO, IA, MI, OH, MN) | Food mfg / chemical mfg / testing-lab establishments | ~6,750 / ~3,310 / ~1,430 | R02-S015 | A |
| Illinois | Competing establishments: placement agencies 561311 / exec search 561312 / temp help 561320 | 356 / 329 / 1,511 | R02-S015 | A |
| Central IL (25 mi of Champaign, Decatur, Peoria, Bloomington, Danville) | Distinct non-clinical lab/QC/quality postings observed in one snapshot | ~60 postings from ~30 employers, incl. 9 ADM lab/scientist roles | R02-S016 | C |

**Notes:** The local core market is thin. Champaign-Urbana has only about 350 non-university lab-technician and chemist jobs. Even with an agency share of 10-15% (U), central Illinois may produce only ~10-30 agency-filled lab placements a year across all agencies (E). A desk must therefore recruit Midwest-wide by phone, which removes much of the 'local' advantage, or add the larger plant-maintenance/controls pool (T07-003), where Illinois has ~1,200 openings a year at $78k. The biggest employers (ADM, AbbVie, Baxter, Lilly, Cardinal) route contract labour through MSP vendor lists (e.g. Rangam's 'RCI-ABBV' AbbVie requisition code), so they are poor first clients.


## Competitors

| name | pricing | positioning | weakness | source_id |
|---|---|---|---|---|
| BlackRock Resources LLC | Unpublished (U); posts Decatur QC lab tech contract at $21.42/h | Scientific/lab contract staffing, actively posting central-IL lab tech roles | Contract-first and entry-level; no visible local presence; not in IDOL DTLSA list (U whether exempt or unregistered) | R02-S017 |
| Kelly Science, Engineering & Technology (Kelly Services) | Unpublished; Kelly total GM 20.1% FY2025 | National science/clinical staffing; Bloomington IL branch; posts analytical chemist roles (St Louis) | Net loss $254M FY2025, $102M goodwill impairment; perm fees falling; large-account/MSP focus leaves small plants underserved (E) | R02-S008 |
| Actalent (Allegis Group) | Unpublished (U) | National scientific staffing + scientific support services and quality consulting for life sciences | Targets large pharma/med-device programs; small food plants are low priority (E) | R02-S024 |
| Eurofins PSS Insourcing Solutions / Astrix / MSP vendors (Rangam, Mindlance, The Fountain Group, Sterling Engineering) | Unpublished; MSP vendors pay VMS admin fees | Embedded contract lab staff at large pharma/CPG (AbbVie, Lilly, MilliporeSigma); several are DTLSA-registered | Locked into enterprise vendor programs; a newcomer cannot get onto these lists, and they ignore small plants | R02-S016 |
| Central-IL generalist agencies (Express Champaign/Urbana/Rantoul, Adecco Champaign, Advance Services, Peoria Manpower, Staff Management Solutions, Spherion and Central Illinois Staffing Services in Decatur) | Unpublished (U) | Light-industrial temp and temp-to-hire, some direct hire; all on the IDOL DTLSA registered list | Do not screen lab technique; volume-oriented; weak for degreed QC chemists and microbiologists (E) | R02-S021 |
| Independent split-network recruiters (Top Echelon TE Network, 500+ agencies) | ~21.5% average fee | Veteran solo recruiters sharing jobs and candidates | Generalist; most produce 1-5 placements a year | R02-S010 |
| In-house TA + LinkedIn Recruiter/Hiring Assistant + direct job posting | Employer's own cost | Default channel; most of the ~60 observed postings are employer-direct | Hard-to-fill night-shift and specialised roles linger (E) | R02-S016 |

## Customer acquisition

### Channels ranked

| channel | why | cost_per_month | expected_conversion | grade |
|---|---|---|---|---|
| Phone calls to plant QA/lab managers and HR at employers already posting a matching role (job-posting-triggered calls), plus a voicemail and an email | A live posting proves budget and pain; small plants answer phones; it costs nothing | 20 | ~1 fee agreement per 60-120 decision-maker dials (E); ~25-35% of contingency job orders eventually filled by someone, the agency's share lower (E) | E |
| 'MPC' marketing: present one strong, consenting candidate (e.g., an HPLC-experienced QC chemist) to 20-30 similar plants | The standard agency BD tactic; converts better than a cold pitch (D/E) | 0 | ~1 interview request per 15-25 presentations (E) | E |
| LinkedIn InMail and connection requests to QA managers in food/chem plants | Reaches managers at Chicago/Indy/St Louis without travel | 170 | Reply rate ~5-15% (E) | E |
| In-person visits to Decatur/Danville/Peoria plants (drop-in and a scheduled coffee) | Credibility for a 19-year-old is better face to face; Decatur is 47 mi away | 120 | Unknown (U) | U |
| Regional associations (IFT Chicago section, ACS Illinois sections, SQF practitioner events) | Meet QA managers; low cost for a student member | 30 | Unknown (U) | U |

### Funnel

**Touches per week:** 60 dials + 20 emails/InMails in term, inside ~8 business-hours hours a week

**Reply or connect rate:** Decision-maker connect 10-15% of dials (E)

**Meeting rate:** 25-40% of conversations agree to send a job spec or a fee agreement (E)

**Close rate:** Signed fee agreement on ~30-50% of received job specs (E); placement on ~20-30% of signed contingency job orders (E)

**Cycle days:** First fee agreement 3-8 weeks; job order to accepted offer 30-90 days; offer to start 14-30 days; invoice to cash 30-45 days (E; RHI recognises on acceptance, A)

**Grade:** E

**Notes:** All funnel rates are estimates; no primary data exist for a part-time student recruiter. The binding constraint is the founder's business-hours time, not the size of the lead list.



## Regulatory assessment

| requirement | authority_or_statute | founder_can_do_at_19 | cost_usd | source_id |
|---|---|---|---|---|
| Private employment agency licence: NOT required if compensated solely by the employer to identify, appraise or recommend candidates aged 18+; never take candidate fees | 225 ILCS 515/1 (via IDOL FAQ); licence list shows almost no employer-paid recruiters | yes | 0 | R02-S001 |
| If ever licensed (candidate-paid or theatrical/domestic): annual licence, $5,000 bond, fee schedule filed with IDOL | 225 ILCS 515; IDOL licence instructions | yes | 500 | R02-S020 |
| Day and Temporary Labor Services Act registration for W-2 contract workers whose work is not 'professional' (routine lab testing likely not professional); $3,000/yr + $750/branch; $5,000 surety bond; applicant 18+; equal pay and benefits after 90 days at a client; clients must verify registration | 820 ILCS 175; 56 Ill. Adm. Code 260.100, 260.310; IDOL DTLSA page | yes | 3500 | R02-S003 |
| Employer obligations for W-2 contractors: payroll tax, IDES unemployment insurance, workers' compensation, wage payment law; normally via a payroll funder or employer of record | Illinois Wage Payment and Collection Act (cited in 56 IAC 260.310), state UI/WC laws | needs partner | 0 | R02-S004 |
| Anti-discrimination in screening and referral (Title VII; Illinois Human Rights Act); Illinois salary-history and criminal-history screening limits likely apply to agencies (not verified this session) | Federal/IL employment law (U: statute text not fetched) | yes | 0 | R02-S001 |
| Cold-email compliance (CAN-SPAM opt-out, true sender); no autodialed or texted marketing without consent (TCPA) | 15 USC 7701 et seq.; 47 USC 227 (not fetched) | yes | 0 | R02-S001 |
| Contracts: a 19-year-old can sign binding contracts (age of majority 18); use an LLC plus an attorney-reviewed fee agreement with guarantee, ownership-of-referral (12 months) and payment terms | General contract law (E) | yes | 450 | R02-S011 |
| Insurance: general liability and E&O are often required by clients before contract work (E); not needed for a perm-only test | Client contracts (E) | yes | 1200 | R02-S024 |

## Operations and fulfilment

### Steps

| step | who | hours_per_unit | tools |
|---|---|---|---|
| Build target list from live postings (LinkedIn guest search, employer career pages) and CBP/plant directories | Founder | 2 h/week | Spreadsheet/ATS |
| BD calls/emails to QA/lab/plant managers; send fee agreement | Founder | ~25-40 h per signed, workable job order (E) | VoIP, email, LinkedIn |
| Intake call: must-haves, shift, pay, interview process | Founder | 1 h per job order | Intake template |
| Sourcing: LinkedIn search, resume databases, ACS/UIUC alumni referrals, boolean searches; contact 50-100 people per order | Founder (later a sourcer) | 15-25 h per job order | LinkedIn Recruiter Lite (U ~$170/mo), TE Recruit ATS $95/mo |
| Technical phone screen (instrumentation, GMP, SQF, shift tolerance, compensation, counter-offer risk) and reference pre-check | Founder | 1 h per candidate; 6-10 per order | Screen scorecard |
| Submit 2-3 candidates; schedule interviews; debrief; manage the offer and counter-offer | Founder | 6-10 h per order | Email, calendar |
| Invoice on start date; 30/60/90-day check-ins (guarantee) | Founder | 1-2 h per placement | Invoicing (Wave/QuickBooks) |
| Contract arm (later): staffing agreement, funder credit approval, onboarding (I-9, W-4, DTLSA notices), weekly timesheets | Founder + payroll funder/EOR | ~3 h onboarding + 0.5 h/week per contractor | Payroll funder portal (fees unpublished, U) |

### Tools

| tool | price | purpose |
|---|---|---|
| TE Recruit ATS (Standard) | $95/user/month monthly or $79 annual | Candidate/job pipeline |
| LinkedIn Recruiter Lite or Premium | U (~$170/month, not verified) | Sourcing and InMail |
| VoIP number (Google Voice/OpenPhone class) | $0-20/month (E) | Business line for calls |
| Domain + email | ~$6-10/month (E) | Credibility |
| Illinois LLC | ~$150 filing + annual report (E, not fetched) | Contracting entity |
| Attorney review of fee agreement | ~$300-500 one-off (E) | Enforceable guarantee and fee terms |


## Unit economics

**Price per unit:** $12,400 gross perm fee (20% x $62k blended base); $11,500 net of falloffs/discounts

**Variable cost per unit:** ~$700 acquisition (travel/data) + ~6% of revenue (job boards, background checks, payment fees)

**Gross margin pct:** ~90% per placement after direct costs; ~100% accounting gross margin (GEE: direct hire GM 100%, A)

**Cac:** ~$700 cash + ~25-40 founder hours of BD per workable job order; ~120-170 founder hours per completed placement including failed searches (E)

**Ltv:** Repeat client ~1.5-3 placements over 3 years = $17-35k (E); a contractor yields ~$1,400/month net spread x ~10 months = ~$14k (E)

**Payback months:** First fee arrives ~7-8 months after launch (base model first revenue month 7; cumulative cash positive again by ~month 14)

**Grade:** E

**Notes:** Monthly owner profit of $5k / $10k / $25k / $50k needs ~6 / ~12 / ~30 / ~60 placements a year (or contractor equivalents at ~$1.4k/month each: ~4 / ~8 / ~18 / ~36 live contractors). Above $5k/month this is a full-time recruiter's output, and above $10k/month it needs hired producers.


## Decision-critical numbers re-verified

| claim | team_value | verified_value | changed | source_id | grade |
|---|---|---|---|---|---|
| Employer-paid recruiters excluded from Illinois Private Employment Agency licensing | Excluded (A, statute unverified) | Confirmed via IDOL FAQ wording; ~50 PEA licensees are modelling/domestic/home-care, no employer-paid recruiters. Statute text still unreachable (ilga.gov TLS/503; Justia/FindLaw 403) | False | R02-S001 | A |
| DTLSA applies to contract lab techs? | Likely NOT required if 'professional' - unconfirmed | 'Professional' = 29 CFR 541.3 (2003) duties test: 'predominantly intellectual and varied ... rather than routine'; routine QC testing likely fails, so registration ($3,000 + $5,000 bond) is likely required for tech-level contract work; lab staffers (Astrix, Rangam, Mindlance, Fountain Group) are registered | True | R02-S003 | A/E |
| Perm guarantee period | 60-90 days | Robert Half: 90-day guarantee; GEE falloffs ~$571k = ~4.8% of $11.8M direct-hire revenue | False | R02-S005 | A |
| Contingency fee level | 18-25% (D/E) | Top Echelon network average 21.5% (2018, C); 10-35% range (C); retained 1/3 (A). No primary public fee schedule for lab roles found | False | R02-S010 | C |
| Chemical technician salary basis | $60,390 national median | Illinois $63,622 median, entry $45,304; Champaign MSA $60,425 but only 20 jobs; agency entry lab tech Decatur $21.42/h (~$44.5k) | True | R02-S013 | A |
| Size of core occupation in reach | ~7,600 US openings/yr (national) | Illinois chem techs 1,320 and chemists 3,040; core-lab IL openings ~870/yr (E); Champaign MSA chem techs 20; industrial machinery mechanics 12,100 IL (~1,200 openings/yr) | True | R02-S013 | A/E |
| Perm cyclicality | RHI placements -13.6%, Kforce DH -11.1% | Confirmed (RHI 10-K; Kforce DH $25.7M vs $28.9M). Kelly FY2025 net loss $254M, perm fees down | False | R02-S005 | A |
| Contract gross margin | 20-28% | Kforce flex 25.8%; GEE professional contract 25.5%; Kelly total 20.1% | False | R02-S007 | A |
| Year-3 base owner earnings | $90,000 | ~$33,000 SDE (model, premed caps); ~$99,000 if full-time from year 2 | True | R02-S012 | E |
| Small-firm exit multiple | U; E 2-4x SDE | GEE/Hornet ~2.1x minimum gross profit ($1.5M for $720k GP), earn-out protected | True | R02-S007 | A |

## The 28 research questions

**1. What is sold.** Employer-paid contingency search (later W-2 contract placements) for QC/lab technicians, chemists, microbiologists, QA/food-safety specialists and plant maintenance/controls technicians.

**2. Who pays.** The hiring employer (HR or the plant/lab manager). Candidates never pay; this keeps him outside 225 ILCS 515 licensing (R02-S001, A).

**3. Why they pay.** Hard-to-fill shift and technical roles stall batch release, audits and uptime. There is no fee unless the hire happens. Small plants lack recruiters. The Champaign MSA has only 20 chemical techs and 80 chemists to draw from (R02-S013, A).

**4. Problem solved.** Time-to-fill and candidate quality for technical roles that job postings alone do not fill. The founder's chemistry literacy lets him screen technique that generalist agencies cannot.

**5. Purchase frequency.** Per placement. Repeat clients typically hire 1-3 such roles a year (E). Contract placements bill weekly for ~10 months on average (Kforce average assignment length, team source).

**6. Competitors.** BlackRock Resources, Kelly SET, Actalent, Astrix, Eurofins PSS, MSP vendors (Rangam, Mindlance, The Fountain Group, Sterling Engineering), central-IL generalists (Express, Adecco, Advance Services, Peoria Manpower, Spherion, Staff Management Solutions), split-network independents, and in-house TA with LinkedIn (R02-S016, S021).

**7. How successful companies acquire customers.** Cold calls to hiring managers, MPC candidate marketing, LinkedIn outreach, reactivating past clients, and MSP/VMS vendor-list membership at large accounts (team record; LinkedIn snapshot shows MSP requisition codes, R02-S016). Top Echelon 2026: 60.7% of recruiters say new clients/assignments are the #1 priority (R02-S012, C).

**8. Actual market prices.** Contingency 10-35% of first-year pay (C); Top Echelon network average 21.5% (C); retained ~33% (A, Heidrick); Robert Half: % of annual compensation with a 90-day guarantee (A). Contract: Kforce flex GM 25.8%, GEE contract GM 25.5% (A); Decatur agency lab-tech pay $21.42/h (C).

**9. Gross and net margins.** Perm: ~100% gross margin (GEE, A); ~90% after direct costs; SDE margin ~70% of revenue in the base model (y3 SDE $33k on $47k revenue). Contract: ~25% of billings gross, ~20% after funder fees (E). After charging his time at market wage, EBITDA is only ~$12k in year 3 (base).

**10. Sales cycle.** Fee agreement 3-8 weeks after first contact; job order to accepted offer 30-90 days; start 2-4 weeks later; cash 30-45 days after start. First cash ~month 7-9 (E).

**11. Licences/insurance.** Perm, employer-paid: no Illinois licence (A). Contract: DTLSA registration ($3,000/yr, $5,000 bond, 18+) is likely for non-professional lab techs (A for rules, E for classification), plus WC/UI via a funder or EOR. A 19-year-old qualifies for all of it.

**12. Difficulty of establishing credibility.** High at first. Clients sign contingency agreements easily (no cost), but give the same order to several agencies, so he must win on speed and quality. Age shows on calls and LinkedIn; mitigate with technical fluency and a fast shortlist. Retained search is not credible for him (E).

**13. Initial capital.** ~$600-1,000 to test. ~$4-5k cumulative outlay before the first fee if he runs full tools for 6-7 months (base model cash trough -$4.4k against $1k starting cash).

**14. Capital to scale.** Solo desk: <$10k. Contract book of 20 contractors: funder-financed, plus ~$10-25k reserves, DTLSA and insurance (E). Boutique of 5 recruiters: ~$150-250k to cover ramp losses (E).

**15. What $1,000 validates.** Whether small/mid plants will (a) sign fee agreements with him, (b) interview his submittals, and (c) make an offer, i.e. a paid placement. Signed fee agreements alone are weak evidence because they are free to sign.

**16. What invalidates.** <2 signed fee agreements after ~300 decision-maker dials + 150 emails; 0 client interviews after 10 qualified submittals; no accepted offer within ~150 days; or clients refusing fees above ~15%.

**17. Founder hours.** ~15 h/week in term. Only ~8-10 of those hours fall in business hours, which caps effective FTE at ~0.2-0.3. Roughly 120-170 h per completed placement including failed searches (E).

**18. Can employees do it.** Sourcing and scheduling can be delegated to part-time students. BD and closing are founder-dependent. Full recruiters only pay off at >=~1 placement/month each; at base productivity (0.55/month) a junior hire roughly equals their base plus commission, so hiring is not accretive.

**19. Recurring?.** Partial. Perm fees are one-off and repeat clients give some recurrence. The contract arm produces weekly recurring spread while assignments last (~10 months).

**20. What stops replication.** Little stops replication; there are 356 placement agencies and 329 search firms in IL (CBP). The defensible pieces are client relationships, a candidate database in a narrow niche, and technical screening credibility.

**21. Operational risks.** Fall-offs within the 90-day guarantee (GEE ~4.8% of fees), candidate counter-offers, clients hiring his candidate 'directly' (fee disputes), client payment delays, and for contract work worker misclassification, DTLSA equal-pay compliance and workers'-comp claims.

**22. Likely bottleneck.** Founder business-hours time: calls collide with classes and labs. After that, the job-order supply from small plants.

**23. What extra capital unlocks.** Little until his own desk proves >=1 placement/month. Then: funder-backed contract book (accelerates), or acquiring a small staffing firm at ~2x gross profit (GEE/Hornet comp) once he is full-time.

**24. Recession performance.** Poor. Robert Half placements -13.6% in 2025, Kforce direct hire -11.1%, Kelly perm fees down (A). Robert Half says perm demand is 'even more sensitive to economic and labor market conditions' than contract. Food/ag QC is more defensive than tech.

**25. Failure modes.** BD failure (no job orders), slow and cancelled searches (Top Echelon 2026), age-credibility objections, burnout against premed workload, fee disputes, and collecting no cash for 9+ months and quitting.

**26. Exit.** Owner-dependent desks sell for little. The comp is GEE Group buying Hornet Staffing for $1.1M cash + $0.4M notes against $720k/yr minimum gross profit (~2.1x GP, A). Public staffing trades at 8-9x EBITDA, but that does not apply to a solo desk.

**27. Skills built even if it fails.** Cold calling, B2B negotiation, candidate assessment, labour-market knowledge in food/chem manufacturing, and a Rolodex of plant QA/lab managers. These are useful for any later B2B lab-services, testing or staffing venture.

**28. Can it generate capital for a larger venture.** Modestly. Base retained cash is ~$228k cumulative over 10 years at a ~$35k/yr steady state, which proves sales competence but does not fund a large venture. Full-time it is ~$100k/yr SDE, essentially a recruiter's wage.

## The $1,000 validation challenge

### Spend items

| item | usd | why |
|---|---|---|
| Domain + Google Workspace-class email (3 months) | 40 | A credible sender address for fee agreements |
| VoIP business number (3 months) | 45 | Separate line; call logs |
| Attorney one-hour review of a contingency fee agreement (guarantee, 12-month referral ownership, net-30) | 350 | An enforceable fee is the whole business; avoids disputes |
| LinkedIn Premium/Recruiter Lite, 1 month, ONLY after the first signed job order | 170 | Sourcing for a live order; do not buy before |
| Mileage for 3-4 plant visits (Decatur/Danville/Bloomington) | 120 | In-person credibility test |
| Reserve (LLC filing ~$150 only once a client wants to sign with an entity) | 150 | Avoid spending before demand appears |

### Day1

- Pull 40 live lab/QC/maintenance-tech postings at small and mid employers from prospects.csv plus new searches; record hiring manager titles
- Write a one-page fee agreement draft and a 30-second call opener
- Block two fixed 2-hour business-hours calling windows a week around classes

### Week1

- 60 dials to plant QA/lab/HR managers tied to live postings; 20 emails
- Book attorney review
- Recruit 10 consenting experienced candidates (QC techs/chemists) from LinkedIn/alumni for MPC presentations
- Confirm with IDOL hotline (312-793-2805) that an employer-paid model needs no licence (read-only question; optional)

### Month1

- ~250 dials, ~100 emails, 3 plant visits
- Target: >=2 signed fee agreements and >=4 submittals
- Track connect rate, conversations, job specs received

### Day90

- Cumulative >=600 dials, >=4 signed fee agreements, >=10 qualified submittals, >=3 client interviews, >=1 offer in process
- Test one contract-to-hire request: does any client ask for a temp? (record only; do not register DTLSA yet)
- Compute founder hours per submittal and per interview

**Continue if:** >=3 signed fee agreements AND >=3 client interviews by day 90 AND >=1 accepted offer (invoice issued) by day 150

**Pivot if:** Fee agreements are signed but 0 interviews after 10 submittals (shift to maintenance/controls techs or narrower roles); or clients only want temps (move to contract via a funder + DTLSA)

**Kill if:** <2 signed fee agreements after 300 decision-maker dials and 150 emails, OR no accepted offer by day 180, OR median fee offered <15%

**Why this tests real demand:** Only an accepted offer with an issued invoice (and the 90-day guarantee survived) is paid demand. Fee agreements and interviews are leading indicators, logged separately because they cost the client nothing.


## Proving backing-worthiness

**Smallest credible demonstration:** Twelve consecutive months with >=8 paid placements (or >=6 placements + 5 live contractors) from >=4 different clients, guarantee fall-offs <10%, and a documented funnel (dials -> job orders -> submittals -> interviews -> offers). Only then is a first hire testable.

**Accelerate vs subsidise:** Capital mostly subsidises. A junior recruiter at base productivity roughly equals their cost, and there is no inventory or loan book to fund. The one accelerating use is working capital or reserves for a funded contract book once clients ask for contractors, and later an acquisition at ~2x gross profit, both conditional on him going full-time.


## Recession behaviour

Perm placement is the most cyclical staffing line (RHI placements -13.6% in 2025; Kforce direct hire -11.1%; Kelly perm fees down; RHI: perm 'even more sensitive' than contract, A). Food and ag QC roles are steadier than tech, and contract-to-hire demand rises relative to perm in downturns.

## Failure modes

- Not enough business-hours time; calls lose to organic chemistry and MCAT prep
- Wins fee agreements but loses races to incumbents and in-house postings
- Candidates accept counter-offers; fall-offs in the guarantee period
- Fee disputes when a client 'already had' the candidate
- Long dry spells (searches paused) lead to abandonment before the first fee
- Contract arm launched without DTLSA registration or a funder: legal exposure and payroll cash crunch
- Concentration in one large client (e.g., one ADM plant) that moves to an MSP program

## Exit path

**Path:** Realistically none for a solo desk; the value is cash and skills. A multi-producer boutique with a contract book could sell to a regional staffing firm at ~2x gross profit with an earn-out.

### Comps

| deal_or_benchmark | multiple | source_id | grade |
|---|---|---|---|
| GEE Group acquisition of Hornet Staffing (Jan 2025): $1.1M cash + $0.4M notes vs $720k/yr minimum gross profit, earn-out reductions | ~2.1x gross profit | R02-S007 | A |
| Public staffing comps / precedent deals (team source T07-S033, Heidrick proxy) | 8-11x EBITDA (large firms only) | R02-S009 | A |
| GEE sold its Industrial segment assets for ~$1.04M total consideration | n/a (distressed) | R02-S007 | A |


## Realistic ceiling

As a premed side desk: ~$30-40k/yr SDE (base). As a full-time solo desk: ~$100k/yr SDE (a wage). As a boutique of 5-9 recruiters plus a contract book: $0.5-1.8M SDE by year 8-10, but only in the optimistic, leave-premed path.

## Pathway C (capital engine -> larger enterprise)

Use the desk to build relationships with plant QA/lab managers across central Illinois. If clients keep asking for temps or overflow testing, the larger venture is either (a) a funded technical contract-staffing firm (DTLSA-registered, payroll funder) acquired up via ~2x-GP tuck-ins, or (b) a lab-services business (e.g., outsourced QC testing or sampling) sold to the same buyers. Neither is credible while he is premed.

## What would make this recommendation wrong

- He achieves >=1 placement per 30-40 desk-hours (vs ~120-170 assumed): then even 0.3 FTE yields 8-10 placements a year and ~$80-100k SDE
- Small central-IL plants pay 25% fees routinely and give exclusives
- UIUC network gives privileged access to experienced (not entry-level) QC talent, cutting sourcing time
- Lab technicians are held 'professional' under 56 IAC 260.100, so the contract arm avoids DTLSA and equal-pay overhead, and clients prefer contract-to-hire
- He leaves premed: full-time base SDE rises to ~$100k by year 3 and hiring becomes testable
- Downturn: perm volume falls 15-25% (RHI/Kelly pattern), making even the base optimistic

## Launch kit

**Cold call script:** Hi [Name], this is [Founder] with [Firm], a technical recruiting desk in Champaign focused on QC lab and plant-technical roles. I saw you're hiring a [2nd-shift QC lab technician]. I'll be quick: I recruit people who already run [HPLC/titrations/micro plating] in GMP or SQF plants. It's contingency, so no fee unless you hire. Is that role still open, and what's made it hard to fill? ... If I send two screened candidates by [Friday], would you look at them? I'll email a one-page agreement: 20% of base, 90-day guarantee.

### Cold emails

- Subject: Your [QC Lab Technician] opening - 2 screened candidates by Friday? / Hi [Name], I recruit QC and lab staff for food and chemical plants in central Illinois. I screen technique myself (I'm a chemistry student at Illinois with lab research experience). If your [role] is still open, I can send two pre-screened candidates within 5 business days. Contingency, no fee unless hired, 90-day guarantee. Worth a 10-minute call? [Name] [phone]. Reply 'no' and I won't follow up.
- Subject: Re: [QC Lab Technician] / Quick follow-up: I have a candidate with [3 yrs HPLC, cGMP documentation, open to 2nd shift] within 30 minutes of [city]. Want the anonymised profile?
- Subject: Closing the loop / I'll stop here. If [role] or a maintenance/controls tech opening comes up, I'm at [phone]. Thanks, [Name]

**Linkedin message:** Hi [Name], I recruit QC/lab and plant-technical staff for Midwest food and chemical manufacturers (chemistry background, based in Champaign). I noticed [Company] is hiring a [role]. Open to a quick note on two candidates I'm speaking with?

**Voicemail:** Hi [Name], [Founder], technical recruiter in Champaign. Calling about your [QC lab tech] opening; I have screened candidates with [skill]. [Phone], again [phone]. I'll also send a short email.

### Discovery questions

- What must the person be able to run on day one (instruments, methods, standards)?
- Shift, pay range and the last offer that was declined, and why?
- How long has it been open, and what has that cost (overtime, holds, audit findings)?
- Who else is working on it (agencies, referral bonus)?
- Interview steps and how fast you can move?
- Would you consider contract-to-hire if the right person needs to start now?

### Objections

| objection | response |
|---|---|
| We don't use agencies / fees are too high | Understood. It's contingency, so the cost is zero unless you hire, and the 90-day guarantee covers you. Can I send one profile so you can judge quality? |
| You're a student - how can you evaluate chemists? | I screen on technique: I've run [methods] in research labs, and I'll send my screening notes with each candidate. Judge me on the first two profiles. |
| We already have three agencies on it | Then speed matters. I'll send two candidates in 5 business days who aren't on job boards, and if they don't fit you've lost nothing. |
| Send me resumes, but I won't sign anything | I need a signed agreement before sending names, to protect the candidates and both of us. It's one page, and you only pay on a hire. |

**Proposal outline:** One page: scope (role, location, shift, salary band); fee 20% of first-year base, invoiced on start date, net 30; 90-day free replacement or pro-rata refund; candidate ownership 12 months from submittal; no fee if the client already had the candidate in process (documented within 48h); termination anytime with no charge.

### Suppliers or partners

| name | role | source_id |
|---|---|---|
| Top Echelon (TE Recruit ATS; TE Network split placements) | ATS; split-fee network for overflow job orders and candidates (network requires an established full-time recruiter, per team source) | R02-S018 |
| Payroll funder / employer of record (e.g., Advance Partners, eCapital - team sources T07-S017/S038) | Contract arm: payroll, payroll tax, funding against client invoices; pricing unpublished (U) | R02-S021 |
| Illinois Department of Labor | DTLSA registration if the contract arm proceeds | R02-S002 |

### Software stack

| tool | price | purpose |
|---|---|---|
| TE Recruit ATS | $79-95/user/month | Pipeline |
| LinkedIn Premium/Recruiter Lite | U (~$170/month) | Sourcing |
| VoIP | $0-20/month | Calls |
| Spreadsheet CRM (until first fee) | $0 | BD tracking |

**Student weekly schedule:** Term week (~15 h): 2 x 2-hour business-hours calling blocks (Tue/Thu between classes) = 4 h BD; 3 h candidate calls (lunch hours and 5-7 pm, when candidates are free); 4 h sourcing and screening notes (evenings); 2 h admin, intake and interview scheduling; 2 h one Friday-afternoon plant visit every other week. Summer: 30-40 h/week, which is when most placements should be made.

### Weekly metrics

| metric | target |
|---|---|
| Decision-maker dials | 60 |
| Conversations with hiring managers | 6-8 |
| New signed fee agreements | 0.5 |
| Qualified candidate screens | 6 |
| Submittals | 2 |
| Client interviews | 0.7 |
| Offers | 0.1 |

### First 10 actions

- Pick the niche: QC/lab techs and chemists at food, ag and chemical plants, plus maintenance techs at the same plants
- Load prospects.csv into a sheet; add hiring-manager titles from the postings
- Draft the fee agreement and book an attorney review
- Set up the domain, email and VoIP number
- Write the 30-second opener and objection answers
- Line up 10 experienced, consenting candidates for MPC calls
- Block calling windows in the class schedule
- Make 60 dials in week 1, logging every outcome
- Visit two Decatur plants on a Friday afternoon
- At day 30, compare against the continue/pivot/kill numbers and decide

