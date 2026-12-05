# R01 deep-dive analyst summary

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## R01 (T27-001 re-entry): Legionella water-management programme services, central Illinois

**Verdict compared with the team: WEAKENED.** The team ADVANCED this as a commercial water-treatment business with a $110k year-3 base. My base is about **$12k of SDE in year 3**. That is 0.27× the blind estimate of $40–45k, so it shrinks further than the red team's 0.58× average. I recommend **PARK**. Run the $1k test only if the founder is specifically drawn to it.

The regulatory hook is real but weak. The work a 19-year-old premed can credibly sell (writing water management plans and running the programme afterwards) is small-ticket and mostly one-off. The real recurring money is cooling-tower and boiler chemical treatment, and incumbents hold it.

### Files written to /home/user/sandbox/atlas-60m/research/deep_dives/R01/
- `deep_dive.json`: the full schema (25 keys), all of q01–q28 and a complete launch_kit.
- `model_spec.json`: every key in build_model.PARAMS, plus capital_ladder and milestone_notes. It builds cleanly with tools/build_model.py.
- `sources.jsonl`: 43 sources, mostly grade A. Failed fetches are logged as U.
- `prospects.csv`: 97 named facilities, all pulled from the CMS provider-data API. That is 72 nursing homes and 25 hospitals, each with its certification number, beds, ownership, chain and a priority tag.

### What primary evidence settled

**1. The regulatory hook (grade A)**
- CMS QSO-17-30 (revised 2018-07-06) and the nursing-home survey guidance (Appendix PP, F880, Rev. 225, 2024) say facilities "must have water management plans and documentation".
- The same documents also say:
  - "CMS does not require water cultures."
  - Nursing-home surveyors "will not cite the facility based on the specific risk assessment or testing protocols in use."
- So the mandate is that a plan exists. Its quality is not enforced, and testing is optional.
- 42 CFR 483.80 itself contains no water language.
- The CDC toolkit (v1.2, Sept 2025) is free and names "contractors/consultants" as possible team members.
- **No licence or credential is needed to write plans or take samples.**
- CDC ELITE is a proficiency scheme for labs, not samplers, so he would need a lab partner.
- Illinois:
  - IDPH only "requests" that facilities review their plans (2018 letter).
  - I found no Illinois Legionella or cooling-tower rule.
  - The Department of Agriculture's 17 pesticide categories include none for cooling towers.
  - ilga.gov could not be reached, so the statute check is grade U.
- Illinois still remembers the Quincy veterans' home outbreak: 13 deaths and a $6.4M state water plant.
- I could not reach the ASHRAE or Joint Commission sites (403). The Joint Commission standard number is cited only secondhand.

**2. Who buys and at what price (grade A from federal awards)**
- Written-plan prices in federal awards:
  - $2,980 for a large Chicago federal building.
  - $7,906, $12,334, $13,800, $15,000 and $25,000 for other plan development or update awards.
  - $28,780 for testing plus a plan at a federal childcare centre.
- Sampling prices:
  - About $336 per Legionella sample delivered (collection, lab and report; 30 tests for $10,093).
  - The Wisconsin state lab's list price is $130 per sample.
- Full cooling-tower and boiler treatment at two FAA sites in Illinois runs about $660–900 a month, which supports the team's ~$650 figure.
- Danville VA hospital Legionella testing:
  - Held by **Phigenics**, which is based in Warrenville, Illinois.
  - $520k over about 3 years.
  - It drew 7 offers as a small-business set-aside.
- Incumbent treaters fold service into the chemical price. H-O-H's pricing page offers a "bundled services" option.
- HC Info sells its LAMPS plan software to any treater or consultant through a "two weeks" partner programme. That lowers the barrier for him and for everyone else.
- No nursing-home plan price is published anywhere (U).

**3. Reachable market (grade A)**
- Certified nursing homes near Champaign:

| Distance | Facilities | Beds |
|---|---|---|
| Within 30 miles | 13 | 991 |
| Within 60 miles | 64 | 6,130 |
| Within 100 miles | 160 | 16,788 |

- **48 of the 64 within 60 miles belong to chains** (46 to chains of five or more), which probably buy centrally.
- Only 18 independent or county homes are on the list (Piatt County, McLean County, Clark-Lindsey, Fair Havens and others).
- The 8 named counties hold 40 certified homes. Census County Business Patterns counts 53 nursing establishments there, plus 42 assisted-living sites and 158 hotels.
- There are 25 hospitals in the ring, including 11 critical access hospitals and the VA in Danville.
- Cooling-tower counts are unknown; no registry exists.
- The Census API now needs a key, so I used the 2022 flat file. The BLS site and BizBuySell were blocked.

**4. Can a 19-year-old do it?**
- The ASSE 12080 Legionella specialist certificate needs 24 hours of training plus an exam, with no prerequisite and no degree. It costs $897 (promotional price) plus a $200 exam.
- Generic consulting insurance runs about $32/month for general liability and $62/month for errors and omissions. Cover that includes bacteria is unverified; I estimate $150–400/month.
- Credibility is the real barrier: he would be advising on a disease that is about 9% fatal, against treaters with 15–35 years' experience.
- He needs partners for the lab, any plumbing fixes and chemical treatment.
- Contracts must state that the facility runs its own programme. Liability after an outbreak is the tail risk.

### Base-case SDE from my spec (model simulate)

| | Year 1 | Year 3 | Year 10 |
|---|---|---|---|
| **Base** | **−$1.9k** | **$11.8k** | **$28.6k** |
| Pessimistic | −$7.0k | −$5.7k | −$6.3k |
| Optimistic | $14k | $75k | $895k |

- In base, active clients reach about 7 by year 3 and 16 by year 10. Profit after charging a $55k market wage stays negative until year 7.
- Pessimistic loses money every year and would be killed at the 90-day gate.
- Optimistic needs 243 clients over about 150 miles, the founder selling at 0.45 FTE and three hired sellers. That is more than the certified pool within 100 miles.
- I followed the red-team conventions: fractional staffing = 1, founder delivery 0.15 FTE at capacity, base founder selling 0.20 in year 1 and 0.30 after. Close rates, churn and hours are grade E with wide ranges.
- **The binding constraint is the founder's selling time, not market size.**
- Hired sellers are 0 in base. One seller's book (about 0.6 new clients a month at about $100 per client-month after technician cost) never covers a $5k monthly salary.

### The five numbers that matter
1. **Selling capacity: about 0.3 new recurring clients a month** in base (0.30 FTE × 1.0 close per full-time seller-month; grade E).
2. **Recurring revenue per client: $275 a month** (grade E). It is anchored by the A-grade $130 lab cost and $336 delivered sample, but CMS does not require testing, so attach rates are uncertain.
3. **Plan fee: $2,000 one-time** (grade E). Federal comparables run $2,980–25,000 (A); small nursing homes are price-sensitive and have the free CDC toolkit.
4. **Pool: 64 certified nursing homes within 60 miles, about 75% chain-run; about 185 certified homes and hospitals within 100 miles** (grade A). The base ceiling is about 3 new clients a month.
5. **Contribution per client-month of about $100 once a technician delivers** (grade E). Owner profit of $5k/month needs about 50 active clients and $10k/month about 100. Cooling-tower treatment at $660–900 a month (A) is where the money is, and incumbents own it.

### Fatal risks
- **Weak enforcement.** The plan's content is not cited and testing is optional, so many buyers will pick a free template, a chain template or the plan their treater bundles.
- **Chain dominance.** About 75% of nearby homes are chain-run and probably decide centrally.
- **No moat.** Treaters bundle the service and LAMPS lets anyone produce plans in two weeks.
- **Liability tail.** A Legionnaires' death at a client could produce a claim, and standard policies may exclude bacteria.
- **Founder exit.** The premed path takes him to medical school and leaves clients unserved. Capital cannot fix this, because selling time is the bottleneck.

### $1k test (detail in deep_dive.json)
- Spending:
  - $250 mileage for about 25 visits.
  - $60 printed readiness checklist.
  - $45 email and domain.
  - $120 thermometer and chlorine kit.
  - $200 ASSE exam, paid only after the first deposit (the training is funded from that deposit).
  - $150 insurance reserve.
  - $175 left unspent.
- Offer: a written plan for $1,500 (50% deposit) plus programme care at $175/month.
- **Continue** if, within 90 days and from no more than 60 qualified conversations, he has at least 3 paid plans (≥$3k collected) and at least 2 signed programme agreements at ≥$150/month.
- **Pivot** if he gets 1–2 sales, or if more than 60% of refusals say "our treater or corporate gives us this free". Pivot options: subcontract for an independent treater or an HC Info partner, or target non-mandated buildings.
- **Kill** if there are no paid plans, the accepted price is below $750, or bacteria-inclusive insurance costs more than $5k a year.

### What would make me wrong
- At least 30% of independent homes and critical access hospitals turn out to lack a current plan and will pay ≥$2k plus ≥$200/month.
- An independent central-Illinois treater or plumber feeds him 2 or more jobs a month as a subcontractor.
- Illinois passes a New Jersey-style Legionella law, or CMS starts citing plan quality or requiring validation testing.
- A federal small-business set-aside such as Danville (about $173k a year) becomes winnable through a teaming partner.
- He goes full-time. With selling at 0.8 FTE, base could reach roughly $60–100k SDE by year 5 (my estimate).
- The longer route exists but is speculative: buy a retiring independent's chemical-treatment book after building ASSE and CWT credentials and relationships. It needs full-time commitment, acquisition capital and comparables I could not verify.

### Re-checks against the team's claims
- **Confirmed:** Veralto gross margin (59.95% FY2025, 59.84% trailing twelve months), AWT representing 500+ companies, and a treatment price of roughly $650+/month.
- **Changed:**
  - The CMS hook is weaker than the team stated.
  - Delivered sample cost is higher ($336, against the team's $50–150).
  - Plan prices are higher in federal awards.
  - Startup capital for the plan-writing service is about $1–4k, not $15k.
  - Year-3 base is $12k, not $110k.
- **Unverified:** ChemTreat's "15 years' experience" claim is no longer on its homepage.
