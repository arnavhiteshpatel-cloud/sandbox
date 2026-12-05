# RT2 Red Team: Finalist A (pending-authority trucking leads) and Finalist B (permit alerts)
Retrieved 2026-12-05. Labels follow coordination/EVIDENCE_STANDARD.md.
**Limit:** the shared web-search budget ran out before my first query. All evidence below comes from fetching known vendor URLs directly, the Apify store API, primary statutes, and our own DB. These were NOT collected: agent forum posts on lead quality, Louisville competitors, state insurance lead-generator statutes (ILGA returned 503), and the FCC TCPA text (eCFR redirected to a bot wall).

## Verdicts
| Finalist | Verdict | Monthly net: conservative / base / optimistic (estimated) |
|---|---|---|
| A: Midwest pending-authority lead feed | **REJECT** | -$30 / $90 / $560 |
| B: Chicago/Cook/Louisville permit alerts | **REJECT** (Chicago/Cook). Louisville alone is unvalidated and too small | -$25 / $50 / $350 |

## A. Why the pending-stage edge is gone
| Evidence | Label | URL |
|---|---|---|
| New Authority Leads (pre-launch, "Cognitive Global", San Diego) sells daily FMCSA leads to truck-insurance agents. Lead types: **pending applications** ("must file proof of insurance before FMCSA grants it"), new/reinstated authorities, insurance-cancellation X-dates, suspensions, plus estimated renewals. Pricing: **$79/mo for 1 state, $149 for 5 states, $249 nationwide**, with a 7-day trial and CSV export. This is our pitch, plus X-dates. | observed | https://newauthorityleads.com |
| DOT Leads (Insurance Apps LLC) offers "New Ventures — To the Minute. Not daily." Buyers: insurance agents, factoring, dispatch. | observed | https://www.dotleads.com |
| Insurance Apps CHIP platform: $99/mo Starter, $399 Team, $999 Agency, $1,500 Enterprise, "No per-lead fees". | observed | https://insuranceapps.com/pricing |
| CarrierOk "New Registrant Sourcing: daily new authority filings with contact info". Plans $149 / $349 / $499 per month. | observed | https://www.carrierok.com/pricing |
| Apify store: about 35 FMCSA lead actors, many explicitly "new authority leads for insurance agents, factoring, ELD". Pay-per-record is **$0.0016–$0.02 per record ($1.60–$20 per 1,000)**. The largest (scrapesage) has 224 total users and 27 in the last 30 days. Most have fewer than 10 users. None mention "pending" yet. | observed | https://api.apify.com/v2/store?search=FMCSA |
| RigDig/Fleetseek sells trucking prospect data to dealers and aftermarket (quote only). | observed | https://www.rigdig.com |
| The pending data is a free public DOT dataset (yu5v-wbh6). Any of the ~35 sellers can add it in a day. | observed (Team B) | https://datahub.transportation.gov/resource/yu5v-wbh6.json |

**Lead quality.** Nationwide in Nov-2026 there were 20,613 Pending and 10,942 granted authorities (observed, Team B). So roughly half of pending applicants may never operate (estimated; the time lag is not controlled). In our DB, among 1,167 new carriers in the 6 states, 62% have 1 truck and 63% of emails are @gmail.com (observed, our signals.db). These are mostly owner-operators who will be called by every vendor above.

**Willingness to pay.** Agents already have $79–$249 nationwide options that include X-dates, which are higher value than pending leads. A 6-state, pending-only feed at $49–199 is strictly dominated (estimated). No agent forum evidence was collected (unknown).

**Economics (estimated).** Inbound/email-only acquisition against funded and pre-launch competitors. Churn 10–15%/mo (estimated; typical for lead lists, unverified). Fixed costs ~$30/mo (Stripe fees, email service, domain).
- Conservative: 0 subscribers = -$30.
- Base: 2 subscribers x $59 = **$90**.
- Optimistic: 8 x $79 = **$560**, reached after 6+ months.

The Apify route fails too: 20 users x 50 records/day x $0.005 = $150/mo before Apify's cut.

**Hidden labor.** Weekly QA of the Motus/census join (schema changed in May-2026). "Remove me" complaints from carriers. Deliverability of daily emails. Refund requests for dead pending leads. About 2–4 h/week.

## Legal
- **FMCSA data:** U.S. DOT open data. Reuse looks permitted, but we used our config note and did not fetch the policy page (third_party).
- **CAN-SPAM:** applies to B2B email ("makes no exception for business-to-business email"). It is opt-out based. Penalty is up to **$53,088 per email** (observed, https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business). It binds the buyers, and it binds us when we market to agents.
- **TCPA/DNC:** most numbers are likely personal cell phones of sole proprietors (estimated from the 1-truck and gmail shares). Under the FCC rules (47 CFR 64.1200, not fetched, unknown on exact text), autodialed or prerecorded calls and texts need consent, and the DNC registry protects residential and wireless subscribers. Buyers who text or dial these leads in volume carry class-action exposure. Some of that reputational and legal risk flows back to the list seller (estimated).
- **State privacy (Iowa 715D, observed in statute PDF, https://www.legis.iowa.gov/docs/code/715D.pdf):**
  - Thresholds: 100,000 consumers, or 25,000 consumers plus more than 50% of revenue from selling data.
  - "Consumer" excludes a person "acting in a commercial or employment context".
  - "Publicly available information" includes government records.
  - Low risk for us. IN and KY laws (effective 2026-01-01) are believed to be similar, but were not fetched (unknown).
- **Insurance lead-generator or referral-fee rules:** not verified (unknown). A flat subscription not contingent on a sale is likely not a "referral fee" (estimated). Get counsel only if pursuing.

**Fatal flaw (A):** the claimed edge (pending stage plus clean delivery) is already productized at $79/state and $249/nation, with X-dates on top. The underlying data is free and the field has ~35 cheap clones. **Salvage:** keep the pending signal for internal Atlas equipment-finance scoring (already in scoring.json). No standalone launch.

## B. Permits
| Evidence | Label | URL |
|---|---|---|
| Chicago Cityscape Real Estate Pro costs **$125/mo** ($1,375/yr). It includes permit tracking/alerts, contractor and developer histories, builder contact info, Excel/GIS export, and 13 counties in IL/IN/WI. | observed | https://www.chicagocityscape.com/benefits.php |
| Chicago Cityscape "Cityscape Leads" costs **$75/mo**, with a Proposed Projects newsletter (pre-permit, about 112–173 days before the permit). | observed | https://www.chicagocityscape.com/proposedprojects.php |
| Chicago Cityscape publishes daily permit newsletters: Big Permits (≥$50k), Demolitions, Big New Construction, Residential New Construction. Whether they are free or paid is not stated. | observed | https://www.chicagocityscape.com/permits.php |
| ConstructConnect: $129/mo per market (monthly) and $199 Professional; daily project alerts; pre-bid. | observed | https://www.constructconnect.com/pricing |
| Shovels: free tier (500 credits, contractor profiles with contacts), $599 / $999 paid; no alerts mentioned. | observed | https://www.shovels.ai/pricing |
| Apify: about 30 permit actors at ~$3–10 per 1,000. Several cover Chicago (pink_comic, 175 users). | observed | https://api.apify.com/v2/store?search=building%20permits |
| Construction Monitor: weekly nationwide permit leads; price not shown. | observed | https://www.constructionmonitor.com |

**B, Chicago:** a $49–99 alert competes head-on with a 10+ year local incumbent at $75–125 that has richer data. Permits are issued after the GC is chosen, so they are a late signal for subcontractors. Pre-bid data (ConstructConnect, Cityscape Proposed Projects) is what estimators pay for (estimated). The remaining buyers are dumpster/porta-potty rental, fencing, insurance, and window/roofing vendors: price-sensitive, and Cityscape already serves them.

**B, Louisville:** about 22,310 active permits with contractor and cost fields (observed, Team B). No competitor scan was done (unknown). It is a single metro, so reaching $200/mo needs 3–4 subscribers at $59 with no inbound channel identified (estimated).

**Economics (estimated):**
- Conservative: 0 subscribers = -$25.
- Base: 1–2 x $49 = $50.
- Optimistic: 6 x $69 minus costs = $350.

## Cheapest experiments
Not recommended for A or B in Chicago. If the owner overrides on **B-Louisville only**:
1. Desk-check Louisville competitors and the Louisville open-data license ($0, about 2 h).
2. If no incumbent under $100 is found, publish a free weekly "Louisville $50k+ permits" sample page and newsletter signup ($0–12). Post it once in owner-appropriate local trade groups.

**Success:** ≥40 signups and ≥3 people asking to pay within 30 days. **Failure:** fewer than 15 signups, or no payment intent. Then stop.
