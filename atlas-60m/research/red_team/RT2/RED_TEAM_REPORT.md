# RT2 red-team report

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

# RT2 red-team report: F07, F06, F08 (Atlas-60M)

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

## F07: lab calibration → BSC certification. FAILS (as primary)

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

## F06: used lab-equipment recommerce. FAILS (as primary)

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

## F08: credentialing → billing for small practices. SURVIVES WITH MAJOR REVISIONS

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

## Problems with the model code (all finalists)

These come from `simulate()` in `tools/build_model.py`:
- The founder's market wage is charged only on his selling time, not on the hours he spends delivering the service. So "EBITDA after market wage" is overstated for any business the founder delivers himself.
- Staff are hired in whole full-time units as soon as capacity is exceeded, whatever the economics.
- The founder's time is flat from year 2 to year 10, with no step up after graduation.
- Minimum cash includes owner draws, so it mixes personal income with a funding need.
- Fixed costs compound regardless of business size.
- Tax is charged on each profitable month with no offset for losses (minor).

## Input corrections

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

## What I could not verify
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
