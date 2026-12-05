# F08: Credentialing entry offer -> Illinois small-practice billing/RCM (behavioral health, PT/OT/SLP)

_Compiled by the coordinator from the deep-dive analyst's structured output (deep_dive.json) because analysts could not write prose files in this environment. Grades: A primary, B association/research, C press/company, D forum/listing, E estimate, U unknown. Source ids refer to research/deep_dives/F08/sources.jsonl and deliverable 14._

## Analyst's summary (verbatim hand-back)

## F08 deep dive: credentialing entry offer leading to Illinois small-practice billing (RCM)

**Verdict: weaker than the team's view.** The legal structure and the lead data both hold up, and the lead data is better than the team thought. But the credentialing entry offer is already commoditised, and realistic client economics are about a quarter of what the team assumed. In my base case, owner earnings (SDE, profit before paying the founder) are about $34k in year 3. The team estimated $80–110k and the blind score $40–50k. It is still a cheap, legal way for this founder to build real skills and raise some capital. Its upside depends mainly on buying retiring billers' client books for about 0.4–0.7x annual revenue, paid mostly as earn-outs.

**Files written** (all in `/home/user/sandbox/atlas-60m/research/deep_dives/F08/`):
- `deep_dive.json`: every schema key is present and all 28 questions are answered.
- `model_spec.json`: all required parameters with p/b/o values, the capital ladder and milestone notes. I checked it with `tools/build_model.py`: it builds and simulates without errors.
- `sources.jsonl`: 45 sources (F08-S001 to S045). 10 of them are team sources carried over and labelled as not re-checked.
- `prospects.csv`: 60 real Illinois organisations, taken from CMS's public provider registry (NPPES) and its weekly files. Only business listings; the website column is marked "not verified" rather than guessed.

**Access problems:**
- ilga.gov returned errors (503 and a certificate-chain failure), so I checked the statute text through FindLaw instead.
- The Census data API now requires a key, so I used the County Business Patterns 2023 bulk file.
- The shared BLS API quota is used up.
- Headway, HHS business-associate pages, TherapyNotes pricing and BizBuySell were blocked (403/404 or page content not readable).

### The 5 numbers that matter most

1. **About $500 per client per month** (estimate, E). This is the contribution from a billing client once a hired biller does the work. It assumes a 1–4 clinician practice collecting about $18k a month, a 6% fee (about $1,100), 7% tools and fees, 4% overhead, and one biller (about $4.8k a month loaded) serving about 10 clients. The team assumed about $1,900, based on a PT clinic collecting $60k a month. That is not the typical central-Illinois prospect.
2. **Credentialing is priced at $99–260 per application, or free (C).**
   - SimplePractice charges $149 per application (fulfilled by Medallion) and gives it free in a sign-up promotion.
   - TheraThink charges $120 for a commercial plan and $260 for Medicare or Medicaid; MedSole charges $99.
   - Grow, Headway and Alma credential therapists free, under the platform's own group contract.
   - Grow says this averages 5–7 days; Alma says under 45 days.
   - So $149 is the market price, not a founding discount, and credentialing alone earns only about $90 contribution per application.
3. **About 127 new Illinois organisation NPIs a month in the target specialties (A).** NPIs are the provider IDs CMS issues; my figure comes from my own parse of the four November 2026 weekly files.
   - Totals for those 4 weeks: 838 new Illinois individuals and 387 new Illinois organisations.
   - Target-specialty organisations: 117 (counselors 46, social workers 26, nurse practitioners 14, chiropractors 9).
   - Target-specialty individuals, excluding behavior technicians: 387, about 420 a month.
   - Midwest (8 states): about 410 target organisations a month; US: about 2,700.
   - Champaign-Urbana-Savoy-Mahomet has only about 2.4 new behavioral-health organisations a month (about 220 exist), so the business has to be statewide and remote.
4. **Billing prices: 4–10% of collections in the US, and published offshore floors have fallen to 2.49–2.99% (C).** MedSole's October 2026 page reports one vendor cutting from 2.99% to 2.69% and another advertising 2.49%. Public company CareCloud states in its annual report (10-K) that its offshore staff cost about 17% of comparable US labour (A).
5. **Small billing books sell for about 0.4–0.5x annual revenue (A data, my calculation).** In April 2025 CareCloud bought RevNu, an audiology billing firm, for 20% of the acquired clients' revenue for 42 months. The fair value was $565k against about $882k of revenue in nine months.

### Other checks against the team's claims

- **Illinois percentage billing, 225 ILCS 60/22.2(d): confirmed.** It is allowed only if the practice controls its fees and all collections go into an account in the practice's name. Subsection (f)(iv) bans percentage pay for negotiating payer terms, so credentialing and contracting must be flat-fee.
  - The team missed one point: section 22.2 covers only MDs, DOs and chiropractors.
  - The acts for physical therapists and counselors (225 ILCS 90/17(L) and 107/80(a)(12)) have only a general ban on fees "for services not actually rendered", and no explicit safe harbour for percentage billing. I recommend using the 22.2(d) structure for every client; how this applies to non-physician licensees is unknown.
- **Medicare billing-agent rule, 42 CFR 424.73: confirmed.**
- **Payer enrollment timelines: the team's 60–120+ days is too blunt.**
  - Medicare is fast. CMS's manual for its regional contractors requires 95% of online applications with no site visit to be processed within 15 days, and all within 50 days (A).
  - Commercial payers commonly take 60–180 days (C, a Carepatron article citing Verisys).
- **New Medicare enrollment demand:** counselors (LCPCs) and marriage and family therapists have been able to enroll in Medicare since 2024 (42 CFR 410.53/410.54, A).
- **HIPAA:**
  - Every billing client needs a business associate agreement (BAA), and the Security Rule's written risk analysis applies directly to the founder's firm.
  - Fines start at $100–$50,000 per violation.
  - The stricter Security Rule proposed in January 2025 has no final rule in the Federal Register as of 2026-12-05.
  - Insurance medians are about $1,552 a year for cyber and $1,051 for professional liability (C; all-industry figures, so healthcare billing is likely higher).
- **NPPES as a lead source: confirmed.** The data is free, disclosable under FOIA, providers cannot opt out, and CMS states no marketing restriction. Phone and email rules (TCPA, CAN-SPAM) still apply. Many solo clinicians list cell phones, so calls must be dialled manually and no automated texts sent.
- **Collection Agency Act (205 ILCS 740/2.03):** I found no exemption for healthcare billing services. Bill and send statements only in the practice's name, never collect bad debt in our own name or account, and refer it to a licensed agency.
- **Denial rates:** KFF found 20% of in-network claims denied in HealthCare.gov plans in 2023 (B). Experian's survey says 40% of providers see 10% or more of claims denied (C). I found no credible evidence of how much a billing service lifts collections, so that is unknown.
- **Pending rule:** CMS's CRUSH proposed rule (19 November 2026) would revise provider-enrollment rules; comments close 2027-01-19. Its effect is unknown.
- **What a 19-year-old can do:** everything. No licence is needed to bill or credential. The CPC certificate is optional (CPC-A apprentice status if under two years' experience). A certified coder matters only for physician or nurse-practitioner office-visit coding or code audits. Therapists choose their own billing codes, and the biller must never change them.

### Model (base / pessimistic / optimistic)

| Scenario | Year 3 revenue | Year 3 SDE | Year 5 SDE | Year 10 SDE |
|---|---|---|---|---|
| Base | $254k (24 clients) | $34k | $131k | $640k (143 clients) |
| Pessimistic | ~$29k | loses money | stays below ~7 clients | — |
| Optimistic | — | $675k | — | — |

- After charging a $60k market wage for the founder, base year-3 profit is about −$2k.
- The pessimistic case loses money as soon as a biller is hired; it is the kill path, not a plan.
- The optimistic case needs 2.2 closes per full-time-seller month and 1.5% monthly churn, neither of which has any evidence behind it.

How many billing clients each monthly profit level needs:

| Monthly owner profit | Billing clients needed |
|---|---|
| $1k | 2–3, served by the founder himself |
| $5k | about 11 |
| $10k | about 18–24 |
| $25k | about 55 |
| $83k ($1M a year) | about 180 (around $2.4M revenue), only via acquisitions |
| $250k ($3M EBITDA) | 550+ clients; only as a regional roll-up |

### $1,000 test

Spend, about $970, with $30 kept unspent:

| Item | Cost |
|---|---|
| Letters and postage to ~250 new practices | $200 |
| Business phone/e-fax, 3 months | $75 |
| Domain and Google Workspace on a plan covered by a BAA | $75 |
| Two day-trips to Bloomington, Decatur and Danville | $100 |
| Attorney review of the agreement and BAA templates (only if a quote of $300 or less exists) | $300 |
| First month of cyber and E&O insurance, only when a billing client signs | $220 |

Steps:
- **Day 1:** script the NPPES weekly filter and pull about 120 new organisations; write the one-page offer ($149 per application, submission within 5 business days, no outcome guarantee).
- **Week 1:** 60 calls or emails plus 50 letters; offer free 90-day denial reviews to 10 established central-Illinois practices; get insurance quotes without buying.
- **Month 1:** at least 3 paid credentialing clients and 2 denial reviews; time every application.
- **Day 90:** at least 8 paid credentialing clients (about $3k collected) and 2 signed billing agreements at 5% or more.

Decision rules:
- **Continue** if, by day 90, there are at least 8 paid credentialing clients and at least 2 signed billing agreements, the founder spends 4 hours or less per application, and 30% or fewer of lost prospects cite free platforms.
- **Pivot** if credentialing sells but billing does not: become a credentialing and maintenance boutique, or target only PT, speech and chiropractic organisations. If billing sells but credentialing does not: drop credentialing and lead with denial reviews.
- **Kill** if there are fewer than 3 paid clients after about 400 qualified contacts by day 75, or more than 40% of prospects say they will use free credentialing, or applications average more than 6 hours.

### Backing-worthiness

The smallest credible proof would take 12–15 months:
- 15 or more billing clients, at least $15k of monthly recurring revenue;
- churn of 2% a month or less for 6 months;
- one hired biller serving 8 or more clients, with labour at 50% of fees or less;
- no HIPAA incidents.

After that, a $100k earn-out purchase of one retiring biller's book that keeps 85% or more of its revenue after 12 months would show that capital turns into EBITDA.

What each amount buys:

| Amount | Buys | Classification |
|---|---|---|
| $10k | Compliance setup and a part-time biller | Accelerates, once demand exceeds the founder's capacity |
| $50k | First full-time biller and a part-time seller | Accelerates |
| $100k | One book acquisition | Accelerates |
| $500k | 2–3 books and an operations manager | Accelerates |
| $1M | Larger roll-up platform | Not useful yet |
| $5M+ | Would only subsidise losses or overpay | Not useful yet |

### Biggest risk

The two ends of the market are squeezing the wedge. Free group-contract networks and EHR-bundled credentialing (SimplePractice/Medallion, Carepatron) take the credentialing step. Offshore billing at 2.49–2.99% caps what can be charged for the recurring billing. Meanwhile a premed student's limited selling time (about 0.3 of a full-time seller in year 1) and the trust gap slow down billing sales, which take 6–12 weeks to close. The funnel conversion rates and client churn have no public benchmarks; they are my estimates, and the $1k test exists to measure them.

### Recommendation could be wrong if

- Measured close rates come in at double my estimates.
- Typical clients collect more than $40k a month.
- Headway's new $9.99 per-session fee pushes clinicians to want contracts in their own name.
- Payer APIs, required from 2027, let one biller serve 25 or more clients. That is the upside; the downside is that EHRs absorb billing entirely.
- Illinois treats percentage billing for non-physician licensees as illegal fee splitting, which would force flat or per-claim pricing.
- The team flagged a possible 2027-01-01 repeal date for the Medical Practice Act; I could not check it because ilga.gov was down.

## Verdict vs team view

weakened

## Why

Legal structure verified (225 ILCS 60/22.2(d), 42 CFR 424.73) and lead data is better than the team thought (~127 new IL organisation NPIs/month in target taxonomies). But the credentialing wedge is commoditised: Grow, Headway and Alma credential therapists free under group contracts (Grow: 5–7 days), SimplePractice sells credentialing at $149/application via Medallion and gives it free on sign-up, Carepatron bundles 5 payers, offshore $99. Billing price floors fell to 2.49–2.99% (offshore) while US full-service stays 4–10%. With honest delivery labour (~10 small clients per biller) contribution is ~$500/client/month after staff, so base year-3 owner earnings (SDE) are ~$35k, below team's $80–110k and below blind $40–50k. Still a cheap, legal, skill-building capital-generation path whose upside is mainly acquisitions of retiring billers' books at ~0.4–0.7x revenue (CareCloud/RevNu, audited).

## Business model

Pull the weekly CMS NPPES file every Monday, filter newly enumerated Illinois organisation and individual NPIs in counselor/LCSW/MFT/psychologist/PT/OT/SLP taxonomies, and contact them (business line, letter, email) offering a flat-fee 'Insurance Launch' package: CAQH ProView setup, Medicare PECOS (where eligible, including LCPCs/MFTs since 2024), Illinois Medicaid IMPACT and MCO, and 3–5 commercial payer applications at $149 per application (never a percentage, because 22.2(f)(iv) bars percentage pay for negotiating payer terms), with weekly status tracking until effective dates are confirmed. Every credentialing client and every established 2–6 clinician practice in central Illinois is then offered a free 90-day denial/aged-AR review and a full-cycle billing service working inside the practice's own EHR/PM system (SimplePractice, TherapyNotes, WebPT etc.) at 6% of collections (minimum $350/month), structured so the practice sets its fees and all payer and patient money flows directly into the practice's own bank account (22.2(d), 42 CFR 424.73/424.80), with a signed HIPAA BAA, 12-month term and 60-day out. The founder sells and does the first 4 clients' billing himself; each further ~10 clients is served by a US-based biller (~$4.8k/month loaded). Growth beyond organic selling comes from buying retiring local billers' books on earn-outs.

## Ideal customer profiles

| name | firmographics | pain | budget_evidence | source_ids |
|---|---|---|---|---|
| ICP-A: newly formed Illinois behavioral-health group practice or solo PLLC wanting its own payer contracts | 1–4 licensed clinicians (LCPC/LCSW/LMFT/psychologist/PMHNP), organisation NPI enumerated in last 0–6 months; IL statewide ~79 new behavioral org NPIs per 4 weeks, ~2.4/month in Champaign-Urbana-Savoy-Mahomet; often leaving group practices or Headway/Alma | Cannot bill insurers until enrolled; commercial enrollment commonly 60–180 days (C); platforms like Headway/Alma credential under their group NPI so clinicians don't own contracts and must re-credential when leaving | Market price exists and is paid: SimplePractice $149/application; TheraThink $120 commercial / $260 Medicare or Medicaid; MedSole $99 | ["F08-S001", "F08-S020", "F08-S009", "F08-S012", "F08-S011", "F08-S015"] |
| ICP-B: established small outpatient therapy practice (PT/OT/SLP or multi-clinician counseling group) with in-house or owner-done billing | 2–10 staff, $10k–80k monthly collections, central IL (Champaign County: 21 PT/OT/SLP and 33 non-physician mental-health employer establishments; IL: 2,509 and 2,487) | Denials (KFF: 20% of in-network Marketplace claims denied; Experian: 40% of providers see >=10% denials), aged AR, owner time, biller turnover; in-house billing clerk ~$69.7k/yr loaded (C) | Industry quotes 4–10% of collections, most 5–7% (C); TheraThink 6.5–8% of allowed; Carepatron 3.9% + $99/provider/month | ["F08-S002", "F08-S018", "F08-S031", "F08-S011", "F08-S016", "F08-S012"] |
| ICP-C: newly formed IL chiropractic / PT / SLP clinic (organisation NPI) needing payer enrollment + billing from day one | New org NPIs Nov 2026 in IL: chiro 9, PT 3, SLP 3, OT 1 in 4 weeks; often multi-location operators (e.g., several new chiropractic PLLCs from one group) | Need enrollment and a billing workflow before opening; rehab billing has modifiers/plan-of-care/visit-limit rules | WebPT and other EHRs sell RCM services (quote-only); chiropractors fall under the Medical Practice Act so 22.2(d) applies directly | ["F08-S001", "F08-S032", "F08-S003"] |

## Initial offer

(1) Insurance Launch: CAQH + up to 4 payer applications (Medicare/IMPACT/commercial), status tracking to effective date, $149 per application, $595 for 4; written 5-business-day submission SLA; no outcome guarantee (payers decide). (2) Credentialing maintenance: CAQH re-attestation, revalidation calendar, roster updates — $35/provider/month. (3) Billing/RCM: claims, ERA posting, denial follow-up, patient statements in the practice's name, monthly KPI report — 6% of collections, $350/month minimum, credentialing of up to 3 payers included for 12-month agreements. (4) Free 90-day denial/aged-AR review as the door-opener for ICP-B.

## Pricing

**Our price:** $149 per payer application (flat); $595 for 4; maintenance $35/provider/month; billing 6% of collections (min $350/month)

**Rationale:** $149 matches SimplePractice/Medallion's in-EHR price so it is credible, but we compete on hands-on status chasing, Illinois Medicaid/MCO familiarity and owning contracts under the clinician's NPI; free platforms (Grow/Headway/Alma) win clinicians who want referrals and don't care about owning contracts. Billing at 6% sits mid-market (US full-service 4–10%), above offshore 2.49–2.99% which often excludes denial work. Flat fees for credentialing are legally required (22.2(f)(iv)).

### Competitor prices

| competitor | price | source_id | grade |
|---|---|---|---|
| SimplePractice (credentialing fulfilled by Medallion) | $149/application; free credentialing promo on sign-up; claims $1.79/claim | F08-S009 | C |
| TheraThink | Billing 6.5–8% of allowed amount; credentialing $120 commercial, $260 Medicare, $260 Medicaid | F08-S012 | C |
| MedSole RCM (offshore-priced) | Billing from 2.99% of collections; credentialing $99/payer application | F08-S011 | C |
| Unnamed billing vendors cited by MedSole | Published starting rates 2.69% and 2.49% (Sep–Oct 2026) | F08-S011 | C |
| Carepatron managed billing | $99/provider/month ($79 annual) + 3.9% of collections + $0.25/claim; credentialing up to 5 payers included | F08-S016 | C |
| Grow Therapy | Free credentialing + enrollment (group contracts), 5–7 days average | F08-S013 | C |
| Alma | Monthly membership fee (amount not shown); credentialing <45 days; negotiates rates | F08-S014 | C |
| Headway | No fee to join; $9.99 per session on marketplace-sourced clients being added (per Carepatron) | F08-S015 | C |
| Medallion / WebPT RCM | Quote-only | F08-S017 | C |
| Industry range (Carepatron, Medical Economics) | 4–10% of collections, most 5–7%; quotes of 4/5/7% | F08-S043 | C |


## Market evidence

### Counts

| geo | metric | value | source_id | grade |
|---|---|---|---|---|
| Illinois | New active NPIs enumerated 2026-11-02..11-29 (4 weeks), all taxonomies | 838 individuals; 387 organisations | F08-S001 | A |
| Illinois | New organisation NPIs in target taxonomies, 4 weeks | 117 (counselor 46, social worker 26, NP 14, chiro 9, behavior 8, MFT 5, SLP 3, PT 3, psych 2, OT 1) ≈127/month | F08-S001 | A |
| Illinois | New individual NPIs in target taxonomies, 4 weeks | 518 incl. 131 behavior techs; 387 excluding techs (counselor 117, NP 85, social worker 81, PT 44, OT 30, SLP 18) ≈420/month | F08-S001 | A |
| Midwest-8 (IL,IN,WI,MI,OH,MN,IA,MO) | New org NPIs in target taxonomies, 4 weeks | 379 (~410/month) | F08-S001 | A |
| US | New org NPIs in target taxonomies, 4 weeks | 2,482 (~2,700/month) | F08-S001 | A |
| Champaign-Urbana-Savoy-Mahomet | Behavioral-health organisation NPIs / enumerated since 2025-01 | ~220 / ~58 (≈2.4 new per month) | F08-S020 | A |
| Champaign County | Employer establishments 2023: PT/OT/SLP offices (621340); non-physician mental health (621330); chiropractors (621310) | 21 (142 emp); 33 (216 emp); 22 | F08-S002 | A |
| Illinois | Employer establishments 2023: 621340; 621330; 621310; 621111 | 2,509; 2,487; 1,749; 6,757 | F08-S002 | A |
| Illinois | Employer establishments 2023 NAICS 541219 (other accounting services, incl. billing firms — competitors/acquisition targets) | 1,703 (Champaign County 18) | F08-S002 | A |

**Notes:** Local Champaign market is too small for a billing business on its own (~2–3 new behavioral practices/month; ~55 small target employer establishments); the plan is statewide remote with in-person visits along I-74/I-57/I-55 (Bloomington, Decatur, Danville, Springfield, Peoria). CBP excludes non-employer solo practices, which are numerous among therapists. A new NPI is not proof of a new independent practice; organisation NPIs are the better signal. Thanksgiving week depressed the 4-week totals.


## Competitors

| name | pricing | positioning | weakness | source_id |
|---|---|---|---|---|
| Grow Therapy | Free to clinicians; credentialing free (5–7 days avg) | Network/marketplace; contracts under Grow; supplies referrals | Clinician does not own contracts; per-session rates set by platform; insured patients tied to network | F08-S013 |
| Headway | No join fee; $9.99/session on marketplace-sourced clients (rolling out) | Network, group-NPI credentialing | Contracts belong to Headway; spread between payer rate and clinician rate not shown; mental-health only | F08-S015 |
| Alma | Monthly membership (amount not public) | Membership network, <45-day credentialing, negotiates rates | Group contracts; membership cost | F08-S014 |
| SimplePractice (with Medallion) | $149/application; promo free credentialing; EHR $49–99/month | In-EHR self-serve credentialing for its large therapist base | Self-serve, no local/Medicaid MCO hand-holding; limited to SimplePractice users | F08-S009 |
| TheraThink | 6.5–8% of allowed; credentialing $120/$260 | US mental-health billing specialist | Credentialing pricing page dated 2019; national, not IL-specific | F08-S012 |
| MedSole RCM and other offshore-priced firms | 2.99% (others 2.49–2.69%); $99/payer credentialing | Low price | Scope exclusions; communication/time zone; HIPAA subcontractor chains; 'rate under 4% often signals basic/offshore' (Carepatron) | F08-S011 |
| Carepatron managed billing | $99/provider/month + 3.9% + per-transaction fees | Software + managed billing bundle; own-NPI contracts | Requires moving to Carepatron software | F08-S016 |
| WebPT RCM (PT clinics) | Quote-only | EHR-integrated RCM for rehab | Tied to WebPT; enterprise-style | F08-S032 |
| CareCloud (public RCM, offshore Pakistan workforce) | Not published | Tech-enabled RCM; acquirer of small billing books | Targets larger practices; is the likely exit buyer rather than direct competitor | F08-S019 |
| Medallion, Verisys, ProviderTrust, CertifyOS (B2B credentialing/CVO) | Quote-only | Enterprise/payer/health-system credentialing | Not aimed at 1–5 clinician practices (they sell via EHR partners instead) | F08-S017 |
| ~1,703 small IL 'other accounting/billing' firms (NAICS 541219) | Typically % of collections (U per firm) | Local relationships | Owner-operators retiring; fragmented — also acquisition targets | F08-S002 |

## Customer acquisition

### Channels ranked

| channel | why | cost_per_month | expected_conversion | grade |
|---|---|---|---|---|
| NPPES weekly new-organisation list → business-line call + mailed one-page letter + email (IL statewide) | Only channel that reaches practices at the exact moment they need enrollment; free FOIA data, no opt-out (F08-S021) | $60–120 (postage/printing, phone) | ~127 new IL target orgs/month; reach 60%; 8–12% take a call; 25–35% of calls buy at least one application => ~2–4 credentialing clients/month (E) | E |
| Free 90-day denial/AR review for established central-IL small practices (walk-in visits + letters) | Proof-based; creates a quantified $ case for switching billers | $100–200 travel | 20 practices visited → 4 reviews → 1 contract per month at best (E) | E |
| Referral partners: accountants, practice attorneys, group-practice owners hiring associates, clinical supervisors of new LCPCs | Trusted intermediaries; no fee-splitting if no % of practice fees is paid (flat referral fees to non-licensees still need AKS/22.2 review — prefer no referral fees) | $0–50 | Slow; 0–1 client/month in year 1 (E) | E |
| State associations / CE events for counselors, social workers, PT/SLP (exhibitor or attendee) | Concentrated ICP; credibility | $0 until validated; exhibitor fees U | U | U |
| SEO content (Illinois Medicaid IMPACT / BCBSIL / MCO credentialing how-tos) | Incumbents (MedSole, Carepatron) acquire this way | $0 (founder time) | 6–12 month lag (E) | E |

### Funnel

**Touches per week:** 60

**Reply or connect rate:** 10–15% of touches reach a decision-maker (E)

**Meeting rate:** ~4–6% of touches become a scoped call/review (E)

**Close rate:** Credentialing 30% of scoped calls; billing 20–30% of completed AR reviews (E)

**Cycle days:** Credentialing 7–21; billing 45–90 (notice to old vendor, BAA, system access)

**Grade:** E

**Notes:** No public conversion benchmarks for this niche were found; all funnel rates are estimates to be replaced by the $1k test's measured numbers. Solo practitioners often list cell phones in NPPES: call manually only, no autodialer/prerecorded messages or texts (TCPA), CAN-SPAM opt-out + postal address on emails.



## Regulatory assessment

| requirement | authority_or_statute | founder_can_do_at_19 | cost_usd | source_id |
|---|---|---|---|---|
| Percentage billing fees only if practice controls fees and all collections go to practice-controlled account; no percentage for marketing/management/network participation/negotiating payer terms | 225 ILCS 60/22.2(d),(f) (MD/DO/DC licensees) | yes | 0 (attorney review of template ~$300–1,000 E) | F08-S003 |
| Non-physician licensees (PT, LCPC, LCSW, SLP) have no explicit billing safe harbor; their Acts bar compensation 'for services not actually rendered' — apply the 22.2(d) structure to all clients anyway | 225 ILCS 90/17(L); 225 ILCS 107/80(a)(12) (and analogous Acts — U) | yes | 0 | F08-S006 |
| Medicare: billing agent paid by percentage only if Medicare payments go to provider-named account; agent compensation otherwise unrelated to amounts | 42 CFR 424.73, 424.80 | yes | 0 | F08-S007 |
| Anti-kickback: no paying/receiving remuneration for referrals of federal-program business; OIG skeptical of percentage arrangements bundling marketing | 42 U.S.C. 1320a-7b(b); OIG AO 98-4 | yes | 0 | F08-S037 |
| HIPAA business associate agreement with every billing client; subcontractor BAAs with any vendor touching PHI (Google Workspace, clearinghouse, offshore staff) | 45 CFR 164.504(e), 164.502(e) | yes | 0 (template) + Workspace plan with BAA ~$15–25/user/month (E) | F08-S038 |
| HIPAA Security Rule: written risk analysis, safeguards, breach notification; BAs directly liable; penalties $100–$50,000 per violation base tiers; stricter Security Rule NPRM (Jan 2025) pending, not final as of 2026-12-05 | 45 CFR 164.308; 160.404; NPRM 2024-30983 | yes | $300–1,500/yr tooling (encrypted laptop, password manager, MDM) (E) | F08-S025 |
| Collection Agency Act: do not collect delinquent debts in own name or into own account; patient statements only in practice's name; refer bad debt to a licensed agency | 205 ILCS 740/2.03 | yes | 0 | F08-S028 |
| Cyber liability + professional liability (E&O) insurance (contractual expectation of practices, not a statute) | Market practice | yes | ~$1,552 + ~$1,051 per year (all-industry medians; healthcare billing likely higher) | F08-S029 |
| Business entity (LLC) and Illinois/IRS registrations | Illinois LLC Act; IRS EIN | yes | ~$150 IL LLC filing (E: not re-verified) | none (E) |
| Outreach rules: TCPA (no autodialed/prerecorded calls or texts to cell phones without consent), CAN-SPAM for email; Illinois telemarketing rules (U) | 47 U.S.C. 227; 15 U.S.C. 7701 et seq. | yes | 0 | F08-S021 |
| No licence or certification required to bill or credential; CPC/CPB optional (CPC-A apprentice if <2 yrs experience). A certified coder (CPC) is advisable only if serving physician/NP E/M coding or auditing code selection; therapists select their own CPT codes | No statute; AAPC credential | yes | $425+ exam (optional) | F08-S035 |
| Provider PII (SSNs, DOB, licence numbers) handled during credentialing: Illinois Personal Information Protection Act breach duties likely apply (not re-verified) | 815 ILCS 530 (U — not fetched) | yes | 0 | none (U) |
| Program-integrity changes to provider enrollment proposed (CRUSH NPRM, comments close 2027-01-19) — may add paperwork (demand) and risk | CMS proposed rule 2026-23461 | yes | 0 | F08-S027 |

## Operations and fulfilment

### Steps

| step | who | hours_per_unit | tools |
|---|---|---|---|
| Monday: download NPPES weekly zip, filter IL new org/individual NPIs by taxonomy, dedupe, load to CRM | Founder (script) | 1 h/week | Python, Google Sheets/CRM |
| Outreach: call business line, send letter/email with $149/application offer | Founder | 4–6 h/week for ~60 touches | Phone (Google Voice/Dialpad-type), Workspace |
| Credentialing intake: provider data form, documents (licence, malpractice, CV, W-9), CAQH profile build/attest | Founder | 2–3 h per provider (E) | CAQH ProView (free to providers), encrypted storage |
| Payer applications: PECOS, IMPACT, MCO and commercial portals; track and chase weekly until effective date and contract countersigned | Founder | 1.5–4 h per application over 1–4 months (E; team assumed 3–5) | Payer portals, tracker |
| Billing onboarding: BAA, agreement (22.2(d) clauses), EHR/PM user access, clearinghouse enrollment, ERA/EFT to practice account, fee schedule load | Founder | 6–10 h per client (E) | Client EHR (SimplePractice/TherapyNotes/WebPT), clearinghouse (Office Ally/Availity-type) |
| Weekly production: eligibility checks, claim scrub/submit, ERA posting, denial work, patient statements in practice name | Founder → hired biller | 6–8 h per small client per month (E) | Client EHR, clearinghouse |
| Monthly KPI report: charges, collections, denial rate, AR>90, net collection rate; invoice 6% of prior month collections | Founder | 0.5 h per client | Sheets/Looker Studio |
| Compliance: annual risk analysis, access reviews, BAA register, incident log | Founder | 2 h/month | Policy templates |

### Tools

| tool | price | purpose |
|---|---|---|
| Google Workspace (plan covered by Google BAA) | ~$14–22/user/month (E; price page not readable) | Email, Drive with BAA |
| CAQH ProView | Free to providers (E) | Provider data repository used by commercial payers |
| Clearinghouse (Office Ally/Availity-type) | Often $0–35/month per TIN+NPI (TheraThink passes $35 Office Ally fee) | Claims/ERA |
| Cyber + E&O insurance | ~$2,600/yr combined medians | Contract requirement/risk transfer |
| Business phone + e-fax | $20–40/month (E) | Payer follow-up; many payers still fax |
| Password manager / device encryption / MDM | $5–20/month (E) | Security Rule safeguards |


## Unit economics

**Price per unit:** Billing client: ~$1,100/month (6% of ~$18k collections); credentialing application: $149

**Variable cost per unit:** Billing: ~$77 tools/fees (7%) + ~$44 G&A + ~$480 biller time (1/10 of $4.8k) ≈ $600/month; credentialing: ~2.5 h founder time (~$60 at $24/h) + ~$5 postage/fax

**Gross margin pct:** Billing ~45% when staff-delivered (~89% founder-delivered, but that is his wage); credentialing ~60% after valued labour

**Cac:** ~$400 cash (letters, travel) + ~10–15 founder hours per billing client (E)

**Ltv:** Billing: ~$500 contribution × ~50 months (2% churn) ≈ $25k gross-profit LTV (E)

**Payback months:** <1 month on cash CAC; ~4–6 months including founder time valued at $25/h

**Grade:** E

**Notes:** Contribution per staff-delivered client (~$500/month) is the key number; team assumed ~$1,900 by using a $60k/month PT clinic as the typical client — the central-IL ICP is smaller. Credentialing alone yields ~$90 contribution per application, so $5k/month owner profit would need ~55 applications/month — not realistic part-time.


## Decision-critical numbers re-verified

| claim | team_value | verified_value | changed | source_id | grade |
|---|---|---|---|---|---|
| Credentialing market price | $99/payer offshore; US boutique $150–300/payer (E); $1,200 package of 6 payers at $200 | $149/application (SimplePractice/Medallion), $120 commercial & $260 Medicare/Medicaid (TheraThink), $99 (MedSole); FREE via Grow/Headway/Alma and SimplePractice promo; Carepatron bundles 5 payers | True | F08-S009 | C |
| Billing fee level | 4–10%, most 5–7%; offshore 2.99% | Still 4–10% / 5–7% claimed; offshore published floor now 2.49–2.69% (Oct 2026); TheraThink 6.5–8% of allowed; Carepatron 3.9% + $99/provider/month | True | F08-S011 | C |
| Illinois new-provider lead flow | 238 IL new NPIs in one (Thanksgiving) week; ~30–60/week in target individual taxonomies | 4 weeks Nov 2026: 838 IL individuals, 387 IL orgs; target-taxonomy orgs 117 (~127/month), individuals ex-techs 387 (~420/month); Champaign-area ~2.4 new behavioral orgs/month | True | F08-S001 | A |
| Illinois % billing legal under 22.2(d) | Legal if practice controls fees and collections go to practice account; (f) bans % for marketing/management/negotiating | Confirmed text (current as of 2025-01-01); applies to MD/DO/DC only — PT/LCPC Acts have only a generic 'services not actually rendered' clause (no explicit safe harbor); credentialing/contract negotiation must be flat-fee | False | F08-S003 | A |
| Medicare billing-agent rule | Comp must be unrelated to amounts unless deposits go to provider account | Confirmed 42 CFR 424.73(b)(ii)-(iii) | False | F08-S007 | A |
| Payer enrollment timelines | 60–120+ days | Medicare PECOS: 95% processed within 15 days, 100% within 50 (no site visit) per CMS PIM; commercial 60–180 days (C, citing Verisys); Alma <45 days; Grow 5–7 days (group contracts) | True | F08-S023 | A |
| Typical client economics | $60k/month PT clinic × 6% = $3,600; ~$1,900 contribution; blended $1,200 | Central-IL ICP mostly 1–4 clinician behavioral practices: ~$18k/month collections × 6% ≈ $1,100; ~$500 contribution after a biller serving ~10 clients (E) | True | F08-S002 | E |
| Small RCM business sale multiples | U (not verified) | CareCloud bought RevNu (audiology billing) for 20% of acquired revenue for 42 months, FV $565k vs ~$882k revenue in 9 months => ~0.4–0.5x annual revenue (A data, E calc) | True | F08-S019 | A |
| Insurance cost | $1–2.5k/yr E&O + cyber (E); billing $2–5k | Medians: cyber $1,552/yr, professional liability $1,051/yr (all-industry; healthcare billing likely higher) | True | F08-S029 | C |
| Offshore cost advantage | Offshore entry at 2.99% | CareCloud: ~3,300 offshore staff at ~17% of comparable US labour cost | True | F08-S019 | A |
| NPPES usable as lead source | Public weekly files with practice phone | FOIA-disclosable, free, no opt-out, no marketing restriction stated; TCPA/CAN-SPAM still apply | False | F08-S021 | A |

## The 28 research questions

**1. What is sold.** What is sold: flat-fee payer credentialing/enrollment (CAQH, PECOS, IMPACT/MCOs, commercial) and full-cycle billing/RCM for small outpatient practices at ~6% of collections.

**2. Who pays.** Who pays: practice owners — newly independent LCPC/LCSW/LMFT/psychologist/PMHNP practices and small PT/OT/SLP/chiro clinics in Illinois.

**3. Why they pay.** Why: no insurance revenue until enrolled; denials/aged AR leak revenue (KFF 20% in-network Marketplace denial rate, B; 40% of providers report >=10% denials, C); in-house biller ~$69.7k/yr loaded (C).

**4. Problem solved.** Problem solved: time-to-first-insurance-payment and cash-flow leakage; owner time on admin; owning payer contracts under own NPI instead of a platform's group NPI.

**5. Purchase frequency.** Frequency: credentialing one-off per payer + maintenance/revalidation (Medicare every 5 yrs, A); billing monthly, ongoing (12-month terms typical, E).

**6. Competitors.** Competitors: Grow/Headway/Alma (free/group-contract credentialing), SimplePractice+Medallion ($149/app), TheraThink, Carepatron, MedSole and offshore firms (2.49–2.99%), WebPT RCM, CareCloud, ~1,703 small IL billing/accounting firms.

**7. How successful companies acquire customers.** Incumbents acquire via EHR bundling (SimplePractice→Medallion; Carepatron), network marketplaces offering free credentialing + referrals, SEO content, and referrals; small billers via relationships and book purchases.

**8. Actual market prices.** Prices: credentialing $99 (offshore) / $120–149 (US commercial) / $260 (Medicare/Medicaid at TheraThink) per application or free with platforms; billing 2.49–10% of collections, most 5–7%; per-claim $1.79 (SimplePractice software) to $3–12 (services).

**9. Gross and net margins.** Margins: staff-delivered billing ~45% gross, owner-operator EBITDA after market wage ~0–25% early, 25–35% at scale (E); credentialing ~60% gross but tiny dollars.

**10. Sales cycle.** Sales cycle: credentialing 1–3 weeks; billing 6–12 weeks incl. notice to prior vendor.

**11. Licences/insurance.** Licences/insurance: none required; BAAs, HIPAA Security Rule program, cyber (~$1.55k/yr median) + E&O (~$1.05k/yr median); a 19-year-old can obtain all (insurer underwriting of a new firm U).

**12. Difficulty of establishing credibility.** Credibility: moderate-hard for billing (handing over revenue to a 19-year-old student); easier for flat-fee credentialing with a 5-day SLA; mitigate with free AR review, references from first clients, CPB/CPC later.

**13. Initial capital.** Initial capital: ~$600–1,000 (insurance can wait until first PHI-touching client).

**14. Capital to scale.** Capital to scale: ~$50–100k organic to ~25 clients (billers ahead of revenue); $0.5–1M for acquisitions-based roll-up.

**15. What $1,000 validates.** $1,000 validates: willingness to pay $149/application from new IL practices, founder hours per application, and whether >=2 practices sign 6% billing agreements after a free review.

**16. What invalidates.** Invalidates: <3 paid credentialing clients after ~400 qualified touches; >40% of prospects choosing free platforms; >5 h per application; 0 billing contracts after 8 reviews.

**17. Founder hours.** Founder hours: ~15/week in term (≈6 selling, 7 delivery, 2 admin); full-time needed to pass ~10 clients.

**18. Can employees do it.** Employees: yes — billing and credentialing are trainable clerical-technical work (BLS median $23–25/h); founder must keep compliance and client relationships.

**19. Recurring?.** Recurring: billing yes; credentialing partially (maintenance, revalidation, new hires).

**20. What stops replication.** Replication barriers: low; switching costs (system access, AR handover), local relationships, Illinois Medicaid/MCO know-how and service quality are the only moats.

**21. Operational risks.** Operational risks: claim errors and missed timely-filing deadlines (liability), HIPAA breach, key-person dependence on one biller, clients' EHR changes.

**22. Likely bottleneck.** Bottleneck: founder selling time as a student and trust; then biller hiring/training quality.

**23. What extra capital unlocks.** Extra capital unlocks: billers ahead of demand (accelerates only after demand proven) and especially book acquisitions on earn-outs at ~0.4–0.7x revenue.

**24. Recession performance.** Recession: defensive — insured outpatient volumes fairly stable; risks from Medicaid coverage changes and practice closures (E).

**25. Failure modes.** Failure modes: can't win billing trust; credentialing commoditised by free platforms; underpricing small clients; churn when owners adopt EHR-bundled billing; compliance incident.

**26. Exit.** Exit: sell the book to CareCloud-type or regional RCM firms; observed RevNu deal ≈0.4–0.5x annual revenue via 42-month 20% earn-out (A data, E calc); small-firm market multiples otherwise U.

**27. Skills built even if it fails.** Skills even if it fails: payer enrollment, claims/denial mechanics, HIPAA compliance, healthcare B2B selling, managing remote clerical staff — directly useful for a future physician-owner or MSO founder.

**28. Can it generate capital for a larger venture.** Capital for larger venture: modest — base case ~$35k SDE in year 3, ~$130k in year 5; a credible platform for a billing roll-up or behavioral-health MSO only if acquisitions work.

## The $1,000 validation challenge

### Spend items

| item | usd | why |
|---|---|---|
| Printed one-page letters + postage to ~250 newly enumerated IL practices over 10 weeks | 200 | Second touch that lands with practices whose phones go to voicemail |
| Business phone/e-fax number (3 months) | 75 | Separate business line; payers fax |
| Domain + Google Workspace on a BAA-eligible plan (3 months) | 75 | Professional email; BAA before any PHI |
| Travel: two day-trips (Bloomington-Normal/Decatur/Danville) for 15–20 in-person drop-ins | 100 | Tests in-person conversion for ICP-B |
| Flat-fee attorney review of credentialing + billing agreement/BAA templates (if a quote <=$300 can be found; otherwise defer) | 300 | 22.2(d)/(f) compliance before signing first billing contract |
| First month of cyber + E&O premiums — ONLY when a billing client signs | 220 | Contract requirement before touching PHI |
| Unspent reserve | 30 | Do not spend because budget exists |

### Day1

- Write/finish NPPES weekly-file filter script (IL, Type-2 and Type-1, taxonomies 101Y/1041/106H/103T/363L-PMH/2251/225X/235Z/111N); produce list of ~120 orgs enumerated in last 4 weeks
- Draft one-page offer: $149/application, 5-business-day submission SLA, status tracking, no outcome guarantee
- Draft intake checklist and price sheet; read CAQH, PECOS, IMPACT enrollment guides

### Week1

- 60 touches (calls to business lines + emails) to new orgs; log reach/response/objections in CRM
- Send 50 letters
- Call 10 established central-IL PT/SLP/counseling groups offering free 90-day denial review
- Request E&O/cyber quotes (online quote pages, no purchase)

### Month1

- ~250 touches; target >=3 paid credentialing clients (>= $900 collected) and >=2 AR reviews started
- Time every application step; target <=4 h per application
- Ask every client: who does your billing, what do you pay, would you switch for X?

### Day90

- >=8 paid credentialing clients / >=$3,000 collected
- >=2 signed billing agreements at >=5% (or >=$350 minimum) with practice-controlled deposit accounts and BAAs
- >=1 client paid for maintenance; measured close rates replace all E funnel inputs in model_spec

**Continue if:** >=8 paid credentialing clients AND >=2 signed billing agreements by day 90, average <=4 founder hours per application, and <=30% of lost prospects citing free platforms

**Pivot if:** Credentialing sells (>=6 clients) but 0 billing contracts after >=8 reviews → run as credentialing + maintenance boutique and test PT/SLP/chiro organisations only; OR billing interest strong but credentialing not → drop credentialing, go audits-first to established practices

**Kill if:** <3 paid clients after ~400 qualified touches by day 75, OR >40% of reached prospects say they will use Grow/Headway/Alma/SimplePractice free credentialing, OR average >6 h per application

**Why this tests real demand:** Success requires money collected for credentialing applications and signed billing agreements with a price and a BAA — not a website or LLC. It also measures the two numbers the business hinges on: founder hours per unit and conversion from credentialing to recurring billing.


## Proving backing-worthiness

**Smallest credible demonstration:** 12–15 months of operation with >=15 paying billing clients (>= $15k MRR), monthly churn <=2% over 6 months, client net-collection rates >=95% with denial rate trending down in monthly reports, one hired biller serving >=8 clients at labour <=50% of fee revenue, zero HIPAA incidents, and the founder closing >=1 billing client per selling-FTE-month. Then a $100k earn-out acquisition of one retiring biller's book with >=85% 12-month retention proves capital converts to EBITDA.

**Accelerate vs subsidise:** Capital accelerates only (a) hiring billers when signed demand exceeds delivery capacity and (b) buying books of business on earn-outs at ~0.4–0.7x revenue. Funding sellers or marketing before the close rate is measured, or buying software, would subsidise; $1M+ is not useful until two acquisitions are integrated.


## Recession behaviour

Defensive but not immune: insured outpatient visits and mental-health demand are relatively stable; percentage fees track collections so revenue dips with patient volume and self-pay. Risks: Medicaid coverage contraction and payer fee cuts squeeze Medicaid-heavy behavioral clients; practice closures raise churn; price competition from offshore vendors intensifies when practices cut costs (E).

## Failure modes

- Credentialing wedge fails because clinicians pick free network credentialing (Grow/Headway/Alma) or EHR self-serve ($149) — the team did not price this in
- Billing trust gap: practices won't hand AR to a student; long sales cycle drains term-time hours
- Underpricing tiny solo clients (<$8k/month collections) whose fees don't cover biller time
- Compliance incident: PHI breach, missed timely filing, or code changes without clinician sign-off creating FCA/upcoding exposure
- Key-person risk with first biller; quality slips during exams
- Founder's premed path (MCAT, medical school) caps selling capacity — the base model assumes only 0.3→0.6 FTE
- Offshore price compression (2.49%) forcing price cuts below US-labour break-even

## Exit path

**Path:** Sell the client book (asset sale) to a regional or public RCM firm (e.g., CareCloud, which buys small books on earn-outs) or to a local billing firm; or merge into a behavioral-health MSO. Expect earn-out structures that pay only on retained revenue.

### Comps

| deal_or_benchmark | multiple | source_id | grade |
|---|---|---|---|
| CareCloud acquisition of RevNu Medical Management (audiology billing), Apr 2025 | ~0.4–0.5x annual revenue (20% of acquired revenue for 42 months; FV $565k vs ~$1.2M annualised revenue) | F08-S019 | A |
| CareCloud acquisition of Medsphere (HIT software + services), Aug 2025 | $16.5M; ~$10.5M revenue in ~4 months post-close (≈0.5x annualised revenue, E) | F08-S019 | A |
| R1 RCM take-private (TowerBrook/CD&R), Nov 2024 | ~$8.9B on ~$2.1B revenue ≈4x revenue (enterprise scale, not comparable) | F08-S041 | C |
| Small billing businesses on broker sites | U — BizBuySell not accessible this session | F08-S034 | U |


## Realistic ceiling

Owner-operated organically: ~100–150 small-practice clients, $1.5–2.2M revenue, $0.4–0.65M SDE by year 8–10 in the base case (E). $1–3M EBITDA only via a roll-up of small billing books plus offshore/automation production (E). Not a credible $10M+ EBITDA path on its own.

## Pathway C (capital engine -> larger enterprise)

Three routes, all conditional: (1) Billing-book roll-up across IL/Midwest using earn-outs (capital converts to EBITDA if retention holds) — the only route that benefits from uncle-scale capital; (2) Behavioral-health MSO offering billing + credentialing + HR to group practices (watch 22.2(f) — management fees cannot be percentage-based for MD/DO/DC clients; non-physician practice ownership rules U); (3) Data/denial analytics software built from the billing book. The skills and payer data directly support a later clinic/MSO venture if he becomes a physician.

## What would make this recommendation wrong

- Measured close rates are >=2x the E assumptions (e.g., >=2 billing clients per FTE-month) — then the base case understates income
- Free platforms' group-NPI model loses favour (e.g., Headway's new per-session fee pushes clinicians to own contracts), enlarging the paid-credentialing market
- Typical clients are larger than assumed (>$40k/month collections), lifting contribution toward the team's ~$1,900
- Illinois statute or courts treat percentage billing for non-physician licensees as fee splitting (would force flat/per-claim pricing)
- AI automation (payer APIs required from 2027 under CMS-0057-F) collapses production labour so one biller serves 25+ clients (upside) or lets EHRs absorb billing entirely (downside)
- Founder leaves premed track and goes full-time early, doubling selling capacity

## Launch kit

**Cold call script:** Hi, is this [Practice name]? My name is [Name], I run a small Illinois credentialing and billing service. I saw your practice recently registered its organisation NPI — congratulations. Are you planning to take insurance, and are you getting credentialed under your own NPI or through a platform? [Listen.] We do the CAQH profile and payer applications — Medicare, Illinois Medicaid and the MCOs, Blue Cross and others — for a flat $149 per application, submitted within five business days of getting your documents, and we chase each one weekly until you have an effective date. Payers decide approval, so we never guarantee outcomes, but we do guarantee the submission timeline. Would it help if I emailed a one-page checklist and price sheet, and we set 15 minutes to scope which payers make sense for your caseload?

### Cold emails

- Subject: Insurance credentialing for [Practice] — flat $149/payer

Hi [Practice] team,
Your organisation NPI was issued recently, so you may be setting up insurance. We build your CAQH profile and submit Medicare, IL Medicaid/MCO and commercial applications for $149 each (5-business-day submission, weekly follow-up until effective). Contracts stay under your own NPI and Tax ID. Want our checklist?
[Name], [Business], [postal address] — reply 'no thanks' and we won't email again.
- Subject: Re: credentialing checklist

Quick follow-up — the most common delay we see is an incomplete CAQH attestation or a mismatch between NPPES and IMPACT addresses. Happy to send our free 1-page checklist even if you do it yourself. [Name] [address] — reply 'stop' to opt out.
- Subject: Last note — billing review

If you're already credentialed, we also offer a free review of your last 90 days of denials and unpaid claims, with a written list of recoverable dollars. No obligation. [Name] [address] — reply 'stop' to opt out.

**Linkedin message:** Hi [Name] — congrats on opening [Practice]. I help new Illinois practices get credentialed under their own NPI (flat $149 per payer) and run billing for small therapy practices. If useful, I can send a free CAQH/payer checklist. No pitch beyond that.

**Voicemail:** Hi, this is [Name] with [Business], an Illinois credentialing and billing service, calling [Practice] about insurance setup. We submit payer applications for a flat $149 each within five business days. I'll send a short email with a checklist; you can reach me at [business number]. Thanks.

### Discovery questions

- Which payers do your clients ask for most (BCBSIL, Aetna, UHC/Optum, Cigna/Evernorth, Medicare, IL Medicaid MCOs)?
- Are you credentialed now through Headway/Alma/Grow or a former employer's group NPI?
- Do you have CAQH set up and attested? Malpractice policy, IL licence, NPI type 1 and 2, EIN?
- What EHR do you use, and who submits claims today?
- Monthly collections, claims volume, and % insurance vs self-pay?
- Current denial rate and AR over 90 days (if known)?
- What would make you switch billing providers, and what notice does your current contract require?

### Objections

| objection | response |
|---|---|
| Grow/Headway will credential me for free. | True, and it suits some clinicians. Those platforms contract under their group NPI, so the contracts and rates are theirs; if you leave you re-credential from scratch. We set you up under your own NPI and Tax ID so you keep the contracts. |
| SimplePractice offers credentialing for $149. | Same price — the difference is a named person who chases each payer weekly and knows IL Medicaid/MCO enrollment; you can still use SimplePractice for billing. |
| You're a student — why trust you with my revenue? | Start with a flat-fee credentialing job or the free 90-day review; judge the work. Billing runs inside your own EHR, money goes straight to your bank account, you set your fees, and our contract has a 60-day out and a signed BAA. |
| Offshore billers charge 2.99%. | Check what is included — many low rates exclude denials, appeals and patient statements. We price at 6% including denial work and send a monthly report showing collections and denial rate so you can measure it. |
| Can you guarantee approval in 30 days? | No one honestly can — payers control that. Medicare processes most online applications within weeks; commercial panels can take months or be closed. We guarantee submission speed and weekly follow-up. |

**Proposal outline:** 1) Practice snapshot (providers, payers, EHR, volumes). 2) Scope: credentialing list with per-application price OR billing services list (claims, ERA posting, denials, statements in practice name, reporting). 3) Fee: $149/application flat; billing 6% of collections received in the prior month, $350 minimum. 4) Compliance clauses: practice sets all fees and controls collections; all payer/patient payments deposit directly to practice-named account (225 ILCS 60/22.2(d); 42 CFR 424.73); no marketing/management/negotiation for a percentage; BAA attached. 5) KPIs reported monthly. 6) Term 12 months, 60-day termination, AR handover procedure. 7) Insurance certificates (cyber/E&O).

### Suppliers or partners

| name | role | source_id |
|---|---|---|
| CAQH ProView | Provider data repository used by commercial payers | none (E: free-to-provider status not re-verified) |
| CMS PECOS / MAC (Illinois: J6) | Medicare enrollment | F08-S023 |
| Illinois HFS IMPACT | Illinois Medicaid provider enrollment | F08-S045 |
| Clearinghouse (e.g., Office Ally) | Claims/ERA transport | F08-S012 |
| Cyber/E&O insurer via broker | Risk transfer | F08-S029 |
| CMS NPPES weekly files | Lead source | F08-S001 |

### Software stack

| tool | price | purpose |
|---|---|---|
| Python + NPPES weekly files | $0 | Lead generation |
| Google Workspace (BAA) | ~$14–22/user/month (E) | Email/Drive |
| Google Sheets or free CRM tier | $0 | Pipeline + application tracker |
| Client's EHR/PM | Paid by client | Billing work |
| Password manager + full-disk encryption | $3–10/month | Security |
| Business phone/e-fax | $20–40/month (E) | Calls/faxes |

**Student weekly schedule:** 15 h in term: Mon 1 h NPPES pull + list build; Mon/Wed/Fri 3×1.5 h outreach blocks (~60 touches) between classes; Tue/Thu 2×2 h credentialing submissions and payer follow-up calls (payer hours 8–5); Sat 3 h billing production/reviews; Sun 1 h metrics, invoicing, compliance log. Exam weeks: pause outreach, keep follow-ups. Summer: 35–40 h with in-person clinic visits.

### Weekly metrics

| metric | target |
|---|---|
| Touches (calls+emails+letters) | 60 |
| Decision-maker conversations | 6–8 |
| Scoped calls / AR reviews started | 2–3 |
| Paid credentialing applications | 3+ |
| Founder hours per application | <=4 |
| Billing proposals sent | 1 |
| Billing clients signed (cumulative) | 2 by day 90 |
| Prospects citing free platforms | <30% of losses |

### First 10 actions

- Build the NPPES weekly filter (taxonomy list in validation plan) and produce the first 120-name list
- Read CAQH, PECOS, IMPACT and two IL commercial payer enrollment guides end-to-end; write a step checklist
- Draft one-page offer + price sheet ($149/application; 5-day SLA; no outcome guarantee)
- Draft credentialing engagement letter and billing agreement with 22.2(d) deposit/fee-control clauses and BAA template
- Set up business phone/e-fax and Workspace with BAA; no PHI until BAA signed
- Make 60 touches; log every objection verbatim
- Visit/phone 10 established central-IL practices offering free 90-day denial review
- Get online E&O/cyber quotes (no purchase until first billing client)
- Track hours per application for the first 5 applications
- Day-30 review against continue/pivot/kill numbers; update model_spec funnel inputs with measured rates

