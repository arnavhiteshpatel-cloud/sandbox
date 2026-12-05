# R03 deep-dive analyst summary

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## R03 deep dive: managed back-office service for independent P&C agencies (T17-001 merged with T04-018)

**Verdict: weakened compared with both teams.** This is a real, legal, recurring business that can be tested for under $1,000. But the teams priced it too high and overstated how much it feeds F03. It is worth doing as a small, capped side-business or apprenticeship for 5–10 agencies. It should not be a finalist, and it should not be treated as F03's source of acquisition deals.

All four files are in `/home/user/sandbox/atlas-60m/research/deep_dives/R03/`:
- `deep_dive.json` has the full schema, including `launch_kit` and answers q01–q28.
- `model_spec.json` has every key in `build_model.PARAMS`. I built and recalculated the workbook with LibreOffice: 96 checks, 0 mismatches, 0 formula errors.
- `sources.jsonl` has 39 sources, R03-S001 to S039.
- `prospects.csv` has 38 real independent agencies in central Illinois, retrieved from Progressive's public agent directory pages across 13 towns. HUB, Gallagher and the bank-owned First Mid are flagged as not fitting the target customer.

### Base-case owner earnings (SDE)
I followed the red-team conventions: `fractional_staffing` = 1, `founder_delivery_fte_at_capacity` = 0.15, `founder_eff_y1` = 0.20 and `founder_eff_y2p` = 0.25.

| | Year 1 | Year 3 | Year 10 |
|---|---|---|---|
| Base SDE | **$2.9k** | **$27.8k** (~7 clients) | **$127.5k** (~34 clients) |
| Pessimistic SDE | −$5.5k | −$7.3k | −$19k (he would stop at day 90) |
| Optimistic SDE | $28k | $304k | $2.0M |

- **Year 4 dips to −$18.8k** because the base hires one seller that year and pays for the ramp.
- **Without any hire**, base SDE levels off at about $50k a year with about 10 clients.
- **Against the teams:** they had $100k (T17) and $60k (T04) in year 3. My base is about 0.53× the blind estimate, close to the red team's 0.58× pattern. That figure came out of the evidence; I did not aim for it.
- **Funding need:** the lowest cumulative cash in the base case is −$4.7k.
- **Value:** base year-10 EBITDA after paying the founder a market wage is about $104k. At about 3× that is roughly $300k.

### The five numbers that matter most
1. **Price is about $1,000 a month, not $2,000 (estimate anchored to grade-C vendor prices).**
   - Insurance-trained offshore assistants sell a full-time dedicated person for $1,730–2,349 a month. Agency VA lists $2,349 a month, or $3,449 for a trained team (R03-S011). InsuranceVAs charges $10–12 an hour (R03-S012).
   - A 4–12 person agency will not pay the teams' $2,000 for a part-time service.
   - Price is the biggest swing factor. At $700 the business never makes money. At $1,500, year-3 SDE is about $59k.
2. **Staff hours per client: about 27 a month (estimate, unmeasured).** With student staff at about $2,900 per full-time-equivalent, that leaves about $367 a month per client (37%), not the teams' 65%. At 40 hours a client, the base goes negative once a seller is hired.
3. **Churn: about 3% a month, or 31% a year (estimate).** Competitors sell with "no contracts or minimums". ReSource Pro's claim that 96% of clients stay a decade is unaudited marketing about large clients.
4. **Founder selling time: 0.20–0.25 of a full-time seller, giving about 3–4 new clients a year.** This is the binding constraint. If he left premed and sold at 0.6, year-3 SDE would be about $61k.
5. **The local market is thin (grade A, Census County Business Patterns 2023).**
   - The 12 core counties around Champaign have 320 agency establishments, but only 62 have 5 or more employees, and that count includes captive agents. State Farm and Country Financial are headquartered in Bloomington.
   - Champaign County has 91 establishments, 22 of them with 5 or more employees.
   - Illinois has 5,679 establishments, 1,510 with 5 or more employees. I estimate 500–750 of those are independent agencies of a viable size.
   - The work can be delivered remotely, so there are enough prospects for 20–40 clients. But trust is built in person, so selling slows outside driving range.

### Primary-source findings that change the picture
- **Licensing (grade A, FindLaw reproduction; ilga.gov returned 503 and a TLS error):**
  - Pure clerical work is not selling, soliciting or negotiating under 500-10 and 500-15(a), so it needs no licence.
  - However, **500-15(b) bars anyone without a licence from offering, for a fee, any "advice, counsel, opinion, or service with respect to the benefits, advantages, or disadvantages under any policy."** Policy checking, coverage comparisons in renewal packets, and answering certificate holders' coverage questions sit close to that line.
  - The 500-20 clerical exception covers **employees** of insurers and producers, not outside vendors.
  - **So the P&C licence (F03 step 1, about $700, open at 18) is genuinely useful for this business.**
  - Fees must be flat or per task, never tied to premium (500-80).
  - Whether the service firm itself needs a business-entity licence is unknown.
- **Data security (grade A):**
  - Illinois has adopted NAIC model #668 as the Insurance Data Security Law, 215 ILCS 215 (NAIC lists it as 2024; the effective date is unknown).
  - Its vendor-oversight section (Section 10) **does not apply to licensees with fewer than 50 employees**, which is almost every target client. That lowers the legal burden, but buyers still worry: 48% of agencies not using AI cite security and privacy.
  - The rule on investigating a security incident (Section 15) still reaches incidents inside a vendor's systems.
  - Illinois' insurance privacy rule (50 Ill. Adm. Code 4002, NAIC model 672) mirrors federal Reg P (12 CFR 1016.11). A service provider may use client data only to perform the service. Reg P's own example says it "could not… use that information for your own marketing purposes." I read the federal rule, not the Illinois text.
- **Software absorbing the work:**
  - Vertafore AMS360 now ships live AI agents for reconciliation and policy checking, claiming 90% time saved (vendor claim, R03-S018).
  - Certificial gives agents certificate-of-insurance tools for $0.
  - Two of the named tasks (commission/download reconciliation and policy checking) are turning into features of the agencies' own software.
- **Market data:** Big I says about 37,000 independent agencies and 87% with a perpetuation plan. Its own pages disagree on AI use (54% on the summary page, 46% in the technology report).

### Fatal risks
1. The price ceiling set by full-time offshore assistants meets premed selling capacity: if pilots convert only at $700–800, there is no business.
2. Agency software vendors absorb reconciliation, policy checking and certificates.
3. A wrong certificate (for example, additional-insured wording) causes an errors-and-omissions claim, or a client's data leaks through shared logins.
4. Conflict of interest: a licensed producer who is also a vendor to competing local agencies. Many principals will refuse, which shrinks exactly the central-Illinois market where his trust is built.

### Effect on the F03 path
- **Operating know-how: yes, and it is the real benefit.** He would learn AMS systems, carrier downloads, commission accounting, ACORD forms and endorsements. A cheap servicing desk is also the margin lever when he buys small books. I estimate it saves about $15–25k a year in servicing cost per book of roughly $200k commissions. RT3 found small books pencil out at 1.5–1.75× commissions.
- **Credibility: modest but real** with 10–30 principals.
- **"Proprietary deal flow": mostly illusory, for three reasons.**
  - **Size mismatch.** Agencies that can afford a $1,000-a-month retainer (5–20 staff, $1–5M revenue) are worth more than he can finance; RT3 says whole agencies need at least $112k cash and a price of 5× EBITDA or less. The micro-books he could buy cannot afford the service.
  - **Data rules.** Client data cannot legally or ethically be used to find or price deals.
  - **Arithmetic.** About 2.3% of agencies change hands each year, so 30 clients produce about 0.7 sales a year, mostly to private-equity-backed buyers with earnouts. That means about 0.1–0.3 qualified conversations a year for him (estimate).
- **Better sourcing for F03:** buy the Illinois Department of Insurance's licensee lists ($150–300 by zip code or the downstate region) and write to producers aged 60 and over. That gives more deal flow with no conflict.
- **Net:** F03 is unchanged and remains the main path. R03 is an optional apprenticeship and servicing engine. If he runs it, serve agencies outside the territory where he will produce, and sign contracts that forbid using client data or soliciting clients.

### $1,000 test
- **Spend:** about $220 mileage, $180 materials and agreements, $120 tools, $250 E&O/cyber (bound only when the first pilot signs), $230 reserve.
- **Day 90 thresholds:**
  - **Continue** if there are at least 3 paid $400 pilots from no more than 60 principal conversations, at least 2 retainers at $900 a month or more, 30 staff-hours or fewer per client a month, and zero errors that reach a client or certificate holder.
  - **Pivot** if retainers clear only at $500–800 or delivery takes more than 30 hours per client. The pivot is one-off data clean-up projects, or the same service for MSPs or accounting firms.
  - **Kill** if there are fewer than 2 pilots after 50 conversations, no retainer at $800 or more by day 120, any data incident, or most prospects say their software or offshore assistant already does it.

### What would make me wrong
- Agencies treat it as a replacement for a US CSR and pay $1,500 or more.
- AI cuts delivery to 18 hours or less per client, lifting the margin to 55–60%.
- Churn turns out at 1.5% a month or less because the service becomes embedded.
- He leaves premed by about 21 and sells full-time.
- Client principals really do invite him into deals at 5× EBITDA or less, or small books at 1.75× commissions or less.
- Agencies want humans to run the software vendors' new AI agents, which would turn this into a higher-value "AI-agent operator" service.

### Not verified
- Prices for ReSource Pro, Patra and Cover Desk (none published).
- Big I's "Guide to Service Provider Contracts" (members only), so vendor-contract norms are unknown.
- Any Illinois Department of Insurance guidance on outsourced agency vendors (none found).
- Whether Illinois has a certificate-of-insurance statute (the CIAB page returned 429).
- Wages for the Champaign metro area (the BLS API hit its daily limit).
- Hours per task, and churn, have no primary data. Both are estimates, and the pilot time study is the first real measurement.
