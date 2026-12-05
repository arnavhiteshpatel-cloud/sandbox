# R01: T27-001 re-entry: Legionella water management programme service (ASHRAE 188 / CMS QSO-17-30) for central-Illinois nursing homes, critical access hospitals and large buildings; cooling-tower/potable-water chemical treatment as an adjacent, later option

_Compiled by the coordinator from the deep-dive analyst's structured output (deep_dive.json) because analysts could not write prose files in this environment. Grades: A primary, B association/research, C press/company, D forum/listing, E estimate, U unknown. Source ids refer to research/deep_dives/R01/sources.jsonl and deliverable 14._

## Analyst's summary (verbatim hand-back)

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

## Verdict vs team view

weakened

## Why

The team ADVANCED a full commercial water-treatment business at ~$650/month per account with a $110k year-3 base. Primary evidence confirms the regulatory hook exists, but it is weak. CMS requires certified hospitals, CAHs and nursing homes to have a water management plan. It also says 'CMS does not require water cultures' and that LTC surveyors 'will not cite the facility based on the specific risk assessment or testing protocols in use' (R01-S001, R01-S003). The CDC toolkit is free (R01-S004/S005). 48 of the 64 certified nursing homes within 60 miles belong to chains (R01-S032). Incumbent treaters bundle service into chemical prices (R01-S028), and an Illinois specialist (Phigenics, Warrenville) holds the nearby Danville VA testing contract (R01-S012). The part a 19-year-old premed can credibly sell is the plan-writing and programme-management wedge. It is real and cheap to test, and ASSE 12080 certification has no prerequisite (R01-S022). But it is small-ticket and mostly one-off, and it is limited by his 0.2–0.3 FTE selling time. Base SDE is about -$2k in year 1, $12k in year 3 and $29k in year 10. EBITDA after a market wage stays negative until year 7. The serious money is in cooling-tower and boiler chemical accounts (A-grade federal benchmarks of ~$660–1,000/month per site), and incumbents hold those.

## Business model

Get ASSE 12080 Legionella Water Safety & Management Specialist certification ($897 promotional training + $200 exam, no prerequisite; R01-S021/S022). Use the free CDC toolkit and ASHRAE 188 structure, or a licensed cloud WMP platform such as HC Info LAMPS as an implementation partner (R01-S023), to deliver a fixed-fee 'water management plan' for CMS-certified independent nursing homes, critical access hospitals, assisted-living buildings and hotels/high-rises within ~60–100 miles of Champaign. The plan includes a site survey, water-system flow diagrams, a risk assessment of every aerosol source (showers, ice machines, cooling towers, fountains, whirlpools), control measures and limits, corrective-action steps and team roles, for $1,500–3,500. Then sell an annual programme-management agreement ($150–250/month). It covers quarterly on-site verification of the facility's temperature and disinfectant logs, an annual plan review, survey-readiness binder or dashboard updates, staff training and outbreak or positive-result escalation. Legionella validation sampling is optional: samples go to a CDC ELITE-proficient lab (lab cost ~$130/sample, R01-S020) and are resold at ~$250–336/sample (R01-S015). Never touch chemicals or plumbing. Refer chemical treatment to an independent treater and remediation to a licensed plumber, possibly for a referral fee. Carry general liability and professional/pollution cover that does not exclude bacteria. Every contract states that the facility owns and operates its programme.

## Ideal customer profiles

| name | firmographics | pain | budget_evidence | source_ids |
|---|---|---|---|---|
| Independent, county-owned or non-profit CMS-certified nursing home (25–160 beds) within 60 miles | 18 such facilities in prospects.csv, e.g. Piatt County Nursing Home (Monticello, 100 beds), McLean County Nursing Home (Normal, 148), Clark-Lindsey Village (Urbana, 25), Fair Havens Senior Living (Decatur, 154), Newman Rehab (60), Pleasant Meadows (Chrisman, 109), Prairieview Lutheran (Danforth, 90), Westminster Village (Bloomington, 48). Buyer: administrator plus maintenance director and infection preventionist. | F880 survey exposure: CMS expects a WMP 'available for review' (R01-S001, R01-S003). Small maintenance staff, plan often stale or a template. Illinois memory of the Quincy veterans' home outbreak (13 deaths, R01-S010). | No public nursing-home WMP prices (U). Federal WMP awards range from $2,980 to $25,000 (R01-S013, R01-S018). Nursing-home margins are thin (E), so expect $1,000–2,500. | ["R01-S001", "R01-S003", "R01-S010", "R01-S013", "R01-S018", "R01-S032"] |
| Critical access hospital (CAH) not run by a large system | 11 CAHs in the 20-county ring (R01-S033), e.g. Kirby Medical Center (Monticello), Gibson Community Hospital (Gibson City), Paris Community Hospital, Warner Hospital (Clinton, local government), Abraham Lincoln Memorial (Lincoln), Iroquois Memorial (Watseka), Taylorville Memorial, Pana Community. Carle Hoopeston and Carle Eureka probably follow Carle system vendors. Buyer: facilities director plus infection prevention. | CMS 485.635 infection-control CoP plus accreditor water-management standards (TJC standard cited secondhand, R01-S025). Patients are immunocompromised. Many have a cooling tower and a sterile-processing water need (AAMI ST108). | Hospital-scale WMP updates are $12–25k in federal awards (R01-S018). VA hospitals pay $110–175k/yr for testing (R01-S012, R01-S019), but a CAH budget is far smaller (U). | ["R01-S012", "R01-S018", "R01-S019", "R01-S025", "R01-S033"] |
| Non-mandated large buildings: assisted living, hotels with central hot water or cooling towers, high-rise student housing | Core 8 counties: 42 assisted-living establishments, 158 hotels/motels (CBP 2022, R01-S034). Campus high-rises in Champaign-Urbana (not enumerated: U). | Liability and insurer pressure; the CDC toolkit says these buildings 'should' have a WMP (R01-S005). No regulatory deadline. | None verified (U). Expect lower willingness to pay without a mandate (E). | ["R01-S005", "R01-S034"] |

## Initial offer

'Survey-ready in 30 days' Legionella Water Management Plan. Fixed fee, intro price $1,500 for a nursing home under 120 beds and $2,500 above 120 beds or for a CAH. Includes an on-site survey, flow diagrams, risk assessment, control-limit tables, corrective-action protocols, a team roster and a 1-hour staff training. Annual add-on, 'Water Programme Care', $175/month: quarterly verification visit and log audit, annual review, positive-result and outbreak escalation protocol, and a mock-survey pack. Optional 'Validation' tier at +$125–300/month for 4–6 Legionella samples per quarter through an ELITE lab. Satisfaction guarantee on the plan: if the facility's surveyor cites the plan's existence or structure under F880 within 12 months, he fixes it free.

## Pricing

**Our price:** WMP $1,500–2,500 one-time; programme care $175/month; validation sampling tier +$125–300/month (model base blends to $275/month recurring + $2,000 one-time)

**Rationale:** Price below federal WMP awards ($2,980–$25,000) because nursing homes are smaller and price-sensitive, and because the free CDC toolkit and chain templates cap willingness to pay. Sampling is resold at ~2x lab cost ($130 WSLH list) and below the federal delivered rate (~$336/sample).

### Competitor prices

| competitor | price | source_id | grade |
|---|---|---|---|
| J's Associates LLC (GSA, Chicago Metcalfe Federal Building WMP) | $2,980 per WMP (2025) | R01-S013 | A |
| Carnow, Conibear & Assoc. (GSA childcare centre: testing + WMP) | $28,780 (2023-24) | R01-S014 | A |
| Homeyer Consulting (DoD WMP development) | $7,906 (2023) | R01-S018 | A |
| Phigenics (VA revised WMP) | $13,800 (2024) | R01-S018 | A |
| LiquiTech (VA Bay Pines WMP) | $25,000 (2026) | R01-S018 | A |
| Phigenics (Danville VAMC Legionella testing) | $520,433 over ~3 years (~$173k/yr) | R01-S012 | A |
| Jones Lang LaSalle (GSA JCK building, 30 Legionella tests) | $10,093 per quarter (~$336/sample delivered) | R01-S015 | A |
| Wisconsin State Laboratory of Hygiene (lab only) | $130 per Legionella sample | R01-S020 | A |
| H-O-H Water Technology (FAA Chicago TRACON full water treatment) | $48,960 over ~4.5 yrs (~$900/month) | R01-S016 | A |
| H-O-H Water Technology (FAA ZAU ARTCC water treatment) | $23,747 obligated 2024-10 to date (~$660–1,000/month, E) | R01-S017 | A |
| CDC toolkit / corporate chain templates | $0 (free substitute) | R01-S004 | A |


## Market evidence

### Counts

| geo | metric | value | source_id | grade |
|---|---|---|---|---|
| Illinois | CMS-certified nursing homes | 663 | R01-S032 | A |
| <=30 / 60 / 100 miles of Champaign | CMS-certified nursing homes (beds) | 13 (991) / 64 (6,130) / 160 (16,788) | R01-S032 | A |
| <=60 miles | nursing homes in a chain / in chains of >=5 facilities | 48 / 46 of 64 (~75%) | R01-S032 | A |
| 8 named counties (Champaign, Vermilion, Piatt, Douglas, Ford, Macon, McLean, Sangamon) | CMS-certified nursing homes | 40 (4,5,2,3,4,7,7,8) | R01-S032 | A |
| 8 named counties | CBP NAICS 623110 nursing care establishments (2022) | 53 | R01-S034 | A |
| 17-county ring | CBP NAICS 623110 establishments | 83 | R01-S034 | A |
| 8 named counties | CBP 623312 assisted living / 721110 hotels-motels / 622 hospitals | 42 / 158 / 19 (21,632 employees) | R01-S034 | A |
| 20-county central-IL ring | CMS-listed hospitals (incl. 11 CAHs, VA Danville, 2 psychiatric) | 25 | R01-S033 | A |
| Illinois | nursing homes with ownership change in last 12 months | 6 of 663 | R01-S032 | A |
| Illinois | Reported Legionnaires' cases (2016) | 318 | R01-S010 | A |
| central Illinois | cooling towers (no registry) | unknown | R01-S008 | U |

**Notes:** The certified-healthcare pool inside 100 miles is about 185 facilities, about 75% chain-run near Champaign. At 10–15% per year realistically 'in play' (new administrator, survey scare, plan due for review), the base ceiling is about 3 new clients per month. National CDC data: 43% of outbreak buildings lacked a WMP (R01-S006), so gaps exist. Census API calls now require a key; the CBP 2022 flat file was used instead.


## Competitors

| name | pricing | positioning | weakness | source_id |
|---|---|---|---|---|
| Phigenics LLC (Warrenville, IL) | Danville VAMC testing ~$173k/yr; VA WMP revision $13,800 (A) | Independent 'defensible WMP' specialist with its own labs and the phiAnalytics platform, founded in Naperville IL; many VA contracts incl. Danville and Hines | Priced and structured for hospitals/VA; small rural nursing homes are probably below its sweet spot (E) | R01-S026 |
| Nalco Water (Ecolab) | VA boiler/cooling-tower/chiller treatment ~$137–168k/yr (A); WMP pricing not public | Largest treater; bundles Legionella risk management with chemical programmes | Programme tied to chemical sales; site was not fetchable (403/404) | R01-S043 |
| ChemTreat (Veralto) | Not public | Industrial/institutional treater; markets Legionella control practices; Veralto gross margin ~60% | Field engineers cover large territories; WMP is an add-on to chemistry (E) | R01-S030 |
| H-O-H Water Technology (Palatine, IL) | FAA sites ~$660–900/month full treatment (A); 'bundled services' pricing option | Independent treater offering Legionella risk assessments, WMPs, testing | Listed Illinois service counties are all northern Illinois | R01-S028 |
| Chem-Aqua (now Solenis) | Not public | National treater (URL redirects to Solenis) | U | R01-S030 |
| HC Info LAMPS + implementation partners | Not public; ASSE 12080 course $897 promo | Cloud WMP software that water treaters, engineers and IH firms resell; 'about two weeks' to onboard | It is also a possible enabler for the founder; it lowers barriers for everyone | R01-S023 |
| HGS Engineering / Hyperion Biotechnology / Venergy / Mabbett (federal Legionella sampling contractors) | $111k–$230k/yr VA testing contracts (A) | Federal set-aside sampling specialists | Federal focus; not chasing rural nursing homes (E) | R01-S019 |
| Chardon Laboratories (with Special Pathogens Lab) | Not public | Treater whose service managers collect samples; lab via an ELITE partner | Ohio/Midwest footprint; IL coverage U | R01-S031 |
| Free substitutes: CDC toolkit, corporate chain templates, in-house infection preventionist | $0 | Satisfies a surveyor who only checks that a plan exists | Plans go stale; CDC says 40% of outbreak buildings had a WMP that was not followed (R01-S006) | R01-S004 |

## Customer acquisition

### Channels ranked

| channel | why | cost_per_month | expected_conversion | grade |
|---|---|---|---|---|
| In-person drop-ins plus phone to administrators and maintenance directors of independent and county nursing homes and CAHs (list in prospects.csv) | Small rural facilities buy from people they meet; the founder is local; CMS list gives names, beds and ownership | 150 | ~2 meetings/week from ~40 touches; ~10% of meetings buy a WMP (E) | E |
| Referral partnership with an independent central-IL water treater or plumbing/mechanical contractor lacking Legionella capability | Treaters already hold the cooling-tower relationship; some avoid Legionella work for liability reasons (R01-S026, D) | 50 | 0–2 referrals/month if a partner exists (U) | E |
| Illinois Health Care Association / LeadingAge Illinois / Illinois Health and Hospital Association events | Administrators and infection preventionists in one place | 200 | U (booth prices not verified) | U |
| Infection-preventionist networks (APIC Illinois chapters) and free 'F880 water-management' webinars | Infection preventionists own F880 (R01-S003) | 0 | Lead generation only (E) | E |
| Federal small-business bids (VA Danville, GSA buildings) via SAM.gov | Real budgets (R01-S012) | 0 | ~0 until past performance exists; Danville drew 7 offers | A/E |

### Funnel

**Touches per week:** 40

**Reply or connect rate:** 0.15

**Meeting rate:** 0.3

**Close rate:** 0.1

**Cycle days:** 60

**Grade:** E

**Notes:** ~6 conversations/week → ~2 meetings → ~0.2 WMP sales/week in term. Recurring conversion after a WMP is assumed at 50–70% (E). The base model uses 0.3 new recurring clients/month at 0.3 FTE.



## Regulatory assessment

| requirement | authority_or_statute | founder_can_do_at_19 | cost_usd | source_id |
|---|---|---|---|---|
| Facility must have a water management plan/programme (risk assessment, control measures, testing protocols, documentation) - obligation is on the facility, not the vendor | CMS QSO-17-30 (rev. 2018-07-06); 42 CFR 482.42, 483.80, 485.635(a)(3)(vi); SOM App. PP F880 (Rev. 225) | yes | 0 | R01-S001 |
| No licence or credential is required to write a WMP or collect water samples; the CDC toolkit lists 'contractors/consultants' as team members | CDC toolkit v1.2 (2025); CMS F880 | yes | 0 | R01-S005 |
| ASSE/IAPMO/ANSI 12080 Legionella Water Safety & Management Specialist (voluntary credibility credential): 24 h training + exam; no prerequisite | ASSE International | yes | 1097 | R01-S021 |
| Laboratory analysis by a lab passing CDC ELITE proficiency (the ELITE scheme covers labs, not samplers) | CDC ELITE / Wisconsin State Lab of Hygiene | needs partner | 130 | R01-S007 |
| ASHRAE Standard 188 and Guideline 12 (consensus standards referenced by CMS/CDC; buy a copy) | ASHRAE (pages returned 403; editions unverified) | yes |  | R01-S041 |
| Accreditor water-management standard for hospitals (TJC EC.02.05.02 / PE.04.01.05, cited secondhand) | The Joint Commission (403) | yes | 0 | R01-S025 |
| Illinois: no Legionella-specific or cooling-tower registration rule found; IDPH only 'requests' WMP review | IDPH 2018 letter; IDPH Legionella page; ILGA statute search failed (U) | yes | 0 | R01-S009 |
| Pesticide applicator licence: Illinois has 17 categories, none for cooling towers; needed only to apply restricted-use or commercial pesticides - relevant only if he later applies biocides | Illinois Pesticide Act / IDOA (commercial applicator $300/3 yrs) | needs partner | 300 | R01-S011 |
| Plumbing remediation (mixing valves, dead-leg removal, piping) requires an Illinois licensed plumber (Illinois Plumbing License Law - statute text not retrieved) | 225 ILCS 320 (U - ilga.gov unreachable) | needs partner |  | R01-S040 |
| General liability + professional (E&O) + pollution/bacteria-inclusive cover; standard policies may exclude bacteria (E) | Contractual requirement of facilities (E) | yes | 1500 | R01-S035 |
| Federal bids: SAM.gov registration, past performance; VA testing contracts are small-business or SDVOSB set-asides | FAR / VA | yes | 0 | R01-S012 |
| Business entity (Illinois LLC) - fee not verified | Illinois Secretary of State (not fetched) | yes |  |  |

## Operations and fulfilment

### Steps

| step | who | hours_per_unit | tools |
|---|---|---|---|
| Pre-visit: pull CMS profile, ask for floor plans, existing WMP, temperature logs, cooling-tower vendor reports | founder | 1.0 | CMS data, email |
| Site survey: walk the water system from the meter to the fixtures; photograph heaters, mixing valves, dead legs, ice machines, whirlpools, cooling tower; spot temperature and chlorine checks | founder (ASSE 12080) | 3.0 | Calibrated digital thermometer, chlorine colorimeter, camera |
| Draft flow diagrams, hazard analysis, control limits and corrective actions (CDC toolkit / ASHRAE 188 structure or LAMPS) | founder | 6.0 | LAMPS (price U) or Word/Visio templates |
| Review meeting and 1-h staff training; sign-off by the facility water management team | founder | 2.0 | Slides |
| Driving (rural central IL, 30–120 mi round trip) | founder | 2.0 | Car (mileage) |
| Quarterly programme-care visit: log audit, spot checks, optional samples packed on ice and shipped overnight to an ELITE lab, report | founder, then a fractional technician | 5.0 | Sample bottles with thiosulfate, cooler, courier |
| Positive-result escalation: interpret results against the plan, recommend the facility call its treater/plumber/IDPH; never perform remediation | founder | 2.0 | Written escalation protocol |

### Tools

| tool | price | purpose |
|---|---|---|
| ASSE 12080 training + exam | $897 promo (+$200 exam) | Credential |
| Digital thermometer + chlorine colorimeter + sample supplies | ~$150–300 (E) | Field checks |
| ELITE-proficient lab (e.g., WSLH) | $130/sample | Legionella culture |
| LAMPS WMP platform (HC Info partner) | U (not public) | Plan generation and documentation hub |
| Google Workspace | ~$7–14/user/month (E, not fetched) | Email, docs |
| Insurance (GL + E&O/pollution) | $94/month generic consulting (C); bacteria-inclusive cover U, E $150–400/month | Contract requirement |


## Unit economics

**Price per unit:** $2,000 one-time WMP + $275/month recurring (base blend)

**Variable cost per unit:** 30% of revenue (lab, shipping, mileage, software) ≈ $83/month + ~$600 on the WMP

**Gross margin pct:** 70

**Cac:** 300

**Ltv:** ≈ $8,000 contribution per client at 1.5%/month churn with staffed delivery ($2,000×0.67 + ~$101/month ÷ 0.015); ≈ $13,600 if founder-delivered

**Payback months:** <1 on cash CAC (the WMP fee covers it); founder time ~14 h per new client is the true cost

**Grade:** E (anchored by A-grade federal prices)

**Notes:** Contribution per staffed client-month ≈ $275 − 30% variable − 3% G&A − $83 technician (60 clients/FTE at $5k) ≈ $101. Steady-state owner profit of $5k/month needs ~50 active clients, $10k needs ~100. The certified pool within 100 miles is ~185 facilities, ~75% chain-run near Champaign.


## Decision-critical numbers re-verified

| claim | team_value | verified_value | changed | source_id | grade |
|---|---|---|---|---|---|
| CMS requires hospitals/CAHs/nursing homes to run Legionella water management | Required (T27-S011) | Plan required and surveyors expect it available; CMS does NOT require cultures; LTC surveyors will not cite specific risk assessment/testing protocols | True | R01-S001 | A |
| Veralto gross margin | 59.95% FY2025 | 59.95% FY2025; 59.84% TTM Oct-2026 | False | R01-S037 | B |
| AWT represents 500+ companies | 500+ | 'over 500 companies' | False | R01-S036 | B |
| ChemTreat FSEs average 15 years' experience | 15 years | Not found on current ChemTreat homepage (unverified) | True | R01-S030 | U |
| Commercial treatment price per account | ~$650/month (E) | ~$660–900/month at FAA Illinois sites, full service (A) | False | R01-S016 | A |
| Legionella culture price | $50–150/sample (E) | $130 lab list (WSLH); ~$336 delivered incl. collection (GSA/JLL) | True | R01-S020 | A |
| WMP drafting price | $1,000–2,500 (E) | $2,980–$25,000 federal awards; nursing-home price unverified | True | R01-S018 | A |
| Reachable certified nursing homes | Not stated (RT4: 72 in 14-county ring) | 64 within 60 mi (48 chain), 160 within 100 mi | True | R01-S032 | A |
| Licence needed | No general state licence (U for biocide rules) | No licence needed to write WMPs or sample; IDOA has no cooling-tower category; Illinois statutes unverifiable (ilga.gov down) | False | R01-S011 | A/U |
| Startup capital | $15,000 | ~$1k to test, ~$3–4k to operate the WMP wedge; chemical treatment needs far more | True | R01-S021 | E |
| Year-3 owner earnings (base) | $110,000 | ~$11,800 SDE (model base) | True | R01-S032 | E |

## The 28 research questions

**1. What is sold.** What is sold: a written, ASHRAE 188/CDC-toolkit-structured Legionella water management plan (survey, flow diagrams, hazard analysis, control limits, corrective actions) plus an annual programme-management subscription and optional validation sampling through an ELITE lab. Chemical treatment and plumbing remediation are referred out.

**2. Who pays.** Who pays: administrators/owners of CMS-certified independent nursing homes and critical access hospitals; secondarily assisted living, hotels and high-rises. Chains (~75% of nearby nursing homes, R01-S032) buy centrally.

**3. Why they pay.** Why: CMS expects a water management plan available to surveyors (F880 / QSO-17-30, R01-S001/S003); liability fear (Quincy IVHQ outbreak, 13 deaths, R01-S010); accreditor standards for hospitals. The hook is weak: no cultures required and plan content is not cited.

**4. Problem solved.** Problem solved: survey readiness and a defensible, actually-implemented programme. CDC found 43% of outbreak buildings had no WMP and 40% had one that was not followed (R01-S006).

**5. Purchase frequency.** Frequency: one-off WMP plus an annual review; recurring quarterly visits and sampling only if the client sees value. Cooling-tower treatment, if ever added, is monthly.

**6. Competitors.** Competitors: Phigenics (Warrenville IL), Nalco/Ecolab, ChemTreat, Chem-Aqua/Solenis, H-O-H, Garratt-Callahan, HC Info LAMPS partners, HGS Engineering, Hyperion, Venergy, Chardon, plus free CDC toolkit and chain templates.

**7. How successful companies acquire customers.** How incumbents acquire: treaters bundle WMP/sampling into chemical contracts ('bundled services', R01-S028); specialists win VA/GSA bids (R01-S012) and hospital-system deals through engineering referrals and conferences; HC Info recruits treaters/IH firms as resellers (R01-S023).

**8. Actual market prices.** Prices: WMP $2,980–$25,000 in federal awards (A); Legionella lab $130/sample (A), ~$336/sample delivered (A); full cooling/boiler treatment ~$660–900/month at FAA sites (A); VA hospital testing $111–173k/yr (A). Nursing-home prices are not public (U).

**9. Gross and net margins.** Margins: ~70% gross before labour (E). Contribution ~$101 per client-month with a fractional technician. Owner-delivered margin is mostly his own wage: EBITDA after a $55k market wage is negative until ~year 7 in base.

**10. Sales cycle.** Sales cycle: 1–4 months for an independent nursing home (E); 3–12 months for hospitals; federal bids follow solicitation calendars.

**11. Licences/insurance.** Licences/insurance: none required to write plans or take samples; ASSE 12080 optional ($1,097, no prerequisite, R01-S021/S022); ELITE lab partner; licensed plumber/treater for remediation; GL + E&O with bacteria/pollution cover (E $1.5–5k/yr). All obtainable at 19.

**12. Difficulty of establishing credibility.** Credibility difficulty: high. He would be advising on a disease that kills ~1 in 10 cases (CMS memo: ~9% fatal, R01-S001), as a 19-year-old premed, against 15–35-year treater veterans. ASSE 12080, a chemistry background, a sample plan and a fixed low price partly offset this.

**13. Initial capital.** Initial capital: ~$1,000 to test with document-only plans; ~$2,500–4,000 to operate properly (certification $1,097, meters $300, insurance year-1 deposit, mileage).

**14. Capital to scale.** Capital to scale: modest for plan/programme work (technicians are fractional). Scaling beyond ~$10k/month owner profit requires buying chemical-treatment books ($500k+, comps unverified).

**15. What $1,000 validates.** $1,000 validates: whether independent nursing homes and CAHs will pay ≥$1,500 for a WMP and ≥$150/month for programme care, measured as deposits and signed agreements from ~60 qualified conversations.

**16. What invalidates.** Invalidated by: <1 paid WMP from 60 qualified conversations; >60% of prospects say 'our treater/corporate already gives us this free'; accepted price <$750; insurer refuses bacteria-inclusive cover at <$5k/yr.

**17. Founder hours.** Founder hours: ~14 h per new WMP client (survey 3, drafting 6, review 2, driving 2, prep 1), ~1.5–2 h/month per programme client. 15 h/week supports ~1 new client/month plus ~10 recurring.

**18. Can employees do it.** Employees can deliver quarterly visits and sampling after ASSE 12080 training. Plan writing and selling stay with the founder until a technically credible hire exists.

**19. Recurring?.** Recurring: partial. Plans are one-off with annual review; programme care and sampling recur only if valued. Base churn assumption is 1.5%/month (E).

**20. What stops replication.** What stops replication: very little. LAMPS sells the same capability to anyone in two weeks (R01-S023); treaters bundle it. Only local relationships and service quality defend.

**21. Operational risks.** Operational risks: a Legionnaires' case at a client (litigation naming every consultant); bad sample handling giving false negatives; scope creep into remediation advice; rural driving time.

**22. Likely bottleneck.** Bottleneck: founder selling time (0.2–0.3 FTE as a premed) and credibility, not market size or delivery.

**23. What extra capital unlocks.** Extra capital unlocks little until demand is proven. A rep subsidises at base economics. Real leverage only comes from acquiring an independent water-treatment book, which needs CWT-level operators.

**24. Recession performance.** Recession: defensive. Regulatory and liability-driven healthcare spend persists. Optional sampling is cut first, and nursing-home finances are fragile.

**25. Failure modes.** Failure modes: cannot get past the 'we already have one' objection; sells one-off plans with no recurring attach; underprices and loses money on rural visits; one outbreak claim; founder enters medical school and abandons the clients.

**26. Exit.** Exit: a small book of programme clients could be sold or referred to a regional treater or Phigenics-type specialist. Value is probably ~1–3x SDE (E, no verified comps). Mostly the exit is skills and relationships.

**27. Skills built even if it fails.** Skills built: applied water microbiology and chemistry, healthcare compliance (CMS F880), B2B selling to administrators, field operations; relevant to public health and medicine.

**28. Can it generate capital for a larger venture.** Capital generation for a larger venture: unlikely in base (~$12–29k/yr SDE). A bridge to a larger venture exists only via a later water-treatment roll-up, which requires full-time commitment and acquisition capital.

## The $1,000 validation challenge

### Spend items

| item | usd | why |
|---|---|---|
| Mileage/fuel for ~25 in-person visits across Champaign, Piatt, Douglas, Ford, Vermilion, Macon, McLean | 250 | Rural administrators buy face to face |
| Printed one-page 'F880 water-management readiness check' leave-behinds and sample-plan excerpts (100 copies) | 60 | Credibility artefact built from CMS/CDC text |
| Domain + email (Google Workspace 3 months) | 45 | Professional reply address |
| Calibrated digital thermometer + chlorine test kit | 120 | Needed for the first paid survey |
| ASSE 12080 exam fee, paid only after the first deposit (training $897 funded from deposit) | 200 | Credential once demand is shown |
| Reserve: first-month GL/E&O premium if a client requires a COI before the site survey | 150 | Contract requirement |
| Unspent reserve | 175 | Do not spend just because budget exists |

### Day1

- Filter prospects.csv to the 18 independent/county nursing homes + 8 non-system CAHs; record administrator names from facility websites (public business info only)
- Write a 1-page readiness check that quotes QSO-17-30 and F880 verbatim
- Draft a 12-page sample WMP for a fictional 80-bed home from the CDC toolkit to show prospects

### Week1

- 40 touches (calls + drop-ins) → target 6 conversations, 2 meetings
- Ask every prospect: Do you have a WMP? Who wrote it? When last reviewed? Cooling tower and who treats it? Ever sampled? Survey questions asked?
- Get 2 insurance quotes that explicitly cover bacteria/Legionella (do not bind)
- Start ASSE 12080 coursework only if budget allows after the first deposit

### Month1

- 10 free 30-minute document-only gap checks
- Offer: WMP $1,500 (50% deposit) + Programme Care $175/month
- Target ≥2 deposits; ask one independent central-IL water treater whether it would subcontract WMP/sampling work

### Day90

- Deliver first 2–3 plans; collect written testimonials
- Tally the outcome against the thresholds below; record each 'no' reason (free from treater, corporate template, price, credibility)

**Continue if:** ≥3 paid WMPs (≥$3,000 collected) AND ≥2 signed programme agreements at ≥$150/month from ≤60 qualified conversations within 90 days

**Pivot if:** 1–2 paid WMPs, or >60% of 'no' answers cite a treater/corporate free plan → pivot to subcontracting for an independent treater or HC Info partner, or to non-mandated buildings (hotels/high-rises)

**Kill if:** 0 paid WMPs after 60 qualified conversations, OR the accepted price is <$750 per plan, OR bacteria-inclusive insurance costs >$5,000/yr

**Why this tests real demand:** Success requires cash deposits and signed recurring agreements from the actual buyers (administrators) at a stated price, not interest, LOIs without price or a website.


## Proving backing-worthiness

**Smallest credible demonstration:** 12 months with ≥15 active programme clients, ≥$40k trailing revenue, <1%/month churn and a documented ≥1 new client/month close rate at ≤0.3 FTE. Even then, capital buys only a delivery technician. The capital-worthy step is a later acquisition of an independent water-treatment book, which needs proof he will operate it full-time.

**Accelerate vs subsidise:** At base economics capital subsidises: a $5k/month rep adds ~0.6 clients/month worth ~$100/month each. Capital accelerates only when it buys existing chemical-treatment accounts with known retention, or after the founder proves a repeatable close rate ≥2/month full-time.


## Recession behaviour

Defensive but small. Healthcare compliance spend persists, discretionary sampling is cut, and nursing-home cash stress lengthens receivables (base AR 45 days). Hotels and offices cut non-mandated WMP spend.

## Failure modes

- 'We already have one' - chain template or free treater plan; weak CMS enforcement (content not cited)
- Only one-off plans sell; recurring attach <30%
- Underpricing rural visits (2 h driving per visit)
- Outbreak or positive result at a client leads to litigation; insurance excludes bacteria
- Founder's medical-school path ends the business before it has a manager
- Treaters see him as a threat and badmouth him; no referral partner emerges
- Federal bids lost on past performance (Danville drew 7 offers)

## Exit path

**Path:** Sell or assign the programme-client book to a regional treater or WMP specialist (Phigenics-type), or fold it into a later water-treatment acquisition. Realistically, the exit value is skills and relationships.

### Comps

| deal_or_benchmark | multiple | source_id | grade |
|---|---|---|---|
| Danaher acquired ChemTreat (2007) - price not disclosed in team source | U | T27-S035 | U |
| Veralto (owner of ChemTreat) public-market margins: 59.84% gross, 21.5% operating TTM | public multiple not retrieved | R01-S037 | B |
| Owner-operated small compliance-service book | 1–3x SDE (E; BizBuySell blocked) |  | E |


## Realistic ceiling

As a part-time founder: ~$20–40k/yr SDE (mostly his own wage) from 10–20 programme clients. As a full-time owner with techs: ~$100–150k SDE from ~100 clients across ~150 miles (E). Beyond that requires chemical-treatment accounts or a roll-up: $1–3M EBITDA only as a regional treater (team's ceiling, unverified).

## Pathway C (capital engine -> larger enterprise)

Phase 1 (premed years): WMP/programme business builds ASSE 12080, healthcare facility relationships and a reputation. Phase 2 (only if he goes full-time or finds a CWT partner): acquire a retiring independent treater's cooling-tower/boiler book in central Illinois and cross-sell WMP/sampling, the treatment economics that Veralto and Ecolab monetise. Phase 3: buy-and-build regional treater for a strategic/PE exit. Each phase needs the founder to choose this over medicine. Nothing in the evidence says phase 1 alone funds phase 2.

## What would make this recommendation wrong

- Discovery shows ≥30% of independent nursing homes/CAHs lack a current plan AND will pay ≥$2,000 + ≥$200/month (would roughly double base)
- An independent central-IL treater or plumbing contractor hands him ≥2 WMP/sampling jobs per month as a subcontractor
- Illinois passes a NJ-style Legionella law or CMS starts citing plan quality/validation testing
- Federal small-business set-asides (Danville VA ~$173k/yr) prove winnable within 2–3 years via a teaming partner
- The founder goes full-time (selling FTE 0.8+) - base would then reach ~$60–100k SDE by year 5 (E)
- Bacteria-inclusive insurance turns out to be unobtainable at any price (would make it worse, not better)

## Launch kit

**Cold call script:** Hi, is this the administrator? My name is ___. I'm a chemistry student at the U of I and an ASSE-certified Legionella water management specialist [only after certification]. I work with nursing homes in [county] on the CMS F880 water management plan surveyors ask for. Quick question: when was your water management plan last reviewed, and who wrote it? ... Many homes I talk to have a binder from 2017 that no longer matches the building. I do a free 30-minute document check. If anything is missing I'll show you exactly what, and you can fix it yourselves or have me update it for a fixed fee. Would Tuesday or Thursday work?

### Cold emails

- Subject: Your F880 water management plan - 30-minute check

Hi [Name], CMS QSO-17-30 expects [Facility] to have a water management plan with a risk assessment, control limits and documentation available to surveyors. I help central-Illinois homes keep theirs current. I offer a free 30-minute document check, and a fixed-fee update ($1,500) only if you want it. Could I stop by [day]? - [Name], ASSE 12080 Legionella specialist, Champaign
- Follow-up 1: Hi [Name], one detail I see often: plans list water-heater set points but no one logs the return-loop temperature, which CDC lists as a common gap (40% of outbreak buildings had a plan that wasn't followed). Happy to check yours in 30 minutes, free.
- Follow-up 2: Last note. If a check isn't useful now, I'm glad to send our one-page F880 readiness checklist for your maintenance director. Just reply 'checklist'.

**Linkedin message:** Hi [Name], I'm a U of I chemistry student and ASSE 12080 Legionella specialist helping central-Illinois nursing homes and CAHs keep CMS water management plans survey-ready. Would a free 30-minute plan check be useful for [Facility]?

**Voicemail:** Hi [Name], this is ___ in Champaign, about [Facility]'s water management plan for CMS surveys. I do a free 30-minute check for homes in [county]. My number is ___, again ___. Thanks.

### Discovery questions

- Do you have a written water management plan? Who wrote it and when was it last reviewed?
- Who is on your water management team?
- Do you have a cooling tower, whirlpool tubs, ice machines, decorative fountains? Who treats the tower?
- Do you log hot-water and return temperatures? Disinfectant residuals?
- Have you ever sampled for Legionella? What triggered it?
- What did your last surveyor ask about water management?
- Is the plan set by corporate?
- What would a plan update be worth to you, and who signs?

### Objections

| objection | response |
|---|---|
| Our water treatment company already did our plan | Great. Does it cover the domestic hot/cold system, not just the tower? CDC's outbreak reviews found most failures in plans that weren't followed. I'll check it for free and tell you honestly if it's fine. |
| Corporate handles that | Understood. Could I send corporate a one-page gap check for this building? Plans need to match each building's actual water system. |
| You're a student | Yes, and I'm ASSE 12080-certified in Legionella water management, with a chemistry background. I keep prices fixed and low, and the plan follows the CDC toolkit line by line so your team can verify every page. |
| CMS doesn't require testing | Correct, testing is optional (QSO-17-30). The plan is not optional, and I can set it up with no testing at all. |
| No budget | The update is $1,500 once. You can also use the free CDC toolkit and I'll give you the checklist. |

**Proposal outline:** 1) Facility and scope (buildings, systems, devices) 2) Regulatory basis (QSO-17-30, F880, ASHRAE 188, CDC toolkit) 3) Deliverables: survey, flow diagrams, hazard analysis, control-limit table, corrective actions, team roster, training 4) Timeline: 30 days 5) Price: fixed fee, 50% deposit 6) Optional Programme Care and Validation tiers 7) Responsibilities: the facility operates the programme; the consultant does not perform chemical treatment or plumbing 8) Limitation of liability and insurance certificate.

### Suppliers or partners

| name | role | source_id |
|---|---|---|
| Wisconsin State Laboratory of Hygiene (or another ELITE-proficient lab) | Legionella culture at $130/sample | R01-S020 |
| HC Info (LAMPS; ASSE 12080 training) | Credential training and optional WMP platform as an implementation partner | R01-S023 |
| Independent central-IL water treater (to be identified; none verified) | Chemical treatment referrals / subcontract source | R01-S036 |
| Licensed Illinois plumber (to be identified) | Remediation referrals | R01-S040 |
| Insureon or an environmental-specialty broker | GL/E&O quotes; confirm bacteria coverage | R01-S035 |

### Software stack

| tool | price | purpose |
|---|---|---|
| Google Workspace | ~$7–14/month (E) | Email/docs |
| LAMPS (HC Info) | U | WMP generation |
| Spreadsheet CRM (Google Sheets) | $0 | Pipeline |
| Invoicing (e.g., Wave/QuickBooks - price not verified) | U | Billing |

**Student weekly schedule:** Term (15 h): Tue/Thu afternoons 2×3 h drop-ins and visits within 45 min of Champaign; Mon/Wed/Fri 3×1 h calls and emails (40 touches/week); Saturday 4 h plan drafting/reporting; Sunday 1 h pipeline review. Breaks: full-time selling to Decatur/Bloomington/Springfield and the cert coursework.

### Weekly metrics

| metric | target |
|---|---|
| Touches (calls+drop-ins+emails) | 40 |
| Decision-maker conversations | 6 |
| Gap checks/meetings | 2 |
| Proposals sent | 1 |
| Deposits/signed agreements | 0.25 (1 per month) |
| Programme-care attach rate on WMPs | ≥50% |

### First 10 actions

- Filter prospects.csv to priority-A facilities (18 independent NHs + non-system CAHs)
- Read QSO-17-30, F880 water section and CDC toolkit v1.2 end to end
- Build the sample WMP from the CDC toolkit for a fictional 80-bed home
- Write the one-page F880 readiness check
- Get 2 insurance quotes that confirm Legionella/bacteria coverage
- Call 40 facilities in week 1; log every objection
- Ask one central-IL independent treater about subcontracting WMP/sampling
- After the first deposit, enrol in ASSE 12080 ($897) and book the exam ($200)
- Deliver first plan in ≤30 days; ask for a testimonial and a referral
- Day-90 review against the continue/pivot/kill thresholds

