# F08 deep-dive analyst summary

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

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
