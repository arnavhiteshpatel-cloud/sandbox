# RT1: Red team on Finalist 1 (DROP compliance autopilot) and Finalist 2 (benchmarking rescue)
Retrieved 2026-12-05. Labels follow coordination/EVIDENCE_STANDARD.md.
Limits: the web-search budget ran out before this review started, so I fetched known URLs and sitemaps directly. leginfo.legislature.ca.gov returned a Cloudflare challenge, so I did not read the statute text (Civ. Code 1798.99.80+). The Elevate and eenovators price pages did not load. I did not check Chicago's lists or verify Vermont H.211.

## Finalist 1: DROP compliance for small data brokers. Verdict: REJECT (as scoped for Category A)

### What the primary sources say
- **Cadence.** Brokers must download DROP lists at least every 45 days from 2026-08-01. **From 2027-01-01 (AB 883) the minimum is every 30 days.** Status must be reported within 45 days of each download. Brokers must keep a suppression list and screen new data against it. `observed`: https://privacy.ca.gov/drop-for-data-brokers/processing-drop-requests/
- **Penalties.** $200 per day for each unfulfilled deletion request, and $200 per day for failing to register. The annual fee is $6,000. `observed`: https://privacy.ca.gov/drop-for-data-brokers/. I could not read the statute itself.
- **API is optional.** The page says "Integration via API is not required. You may use the manual download/upload option." `observed`, same page.
- **Third parties allowed.** Brokers "may authorize a third-party integrator" to access their DROP account. `observed`, same page.
- **Mechanics.** There are six lists: name+DOB+ZIP, email, phone, MAID, name+VIN and CTV ID. Each list is a CSV inside a ZIP, with columns `Id,Hash`. Hashing is SHA-256 over UTF-8, encoded as Base64, with published standardization rules and composite hashes. Authentication is an `X-API-KEY` header. A sandbox, webhooks with HMAC signatures, and status codes 2/3/4/5 (exempted, deleted, opted out, not found) are provided. `observed`: OpenAPI v1.3.0 at https://dropresources.blob.core.windows.net/apidocs/databroker_api.yaml
- **Volume.** More than 300,000 consumers had signed up by June 2026. `observed`: https://privacy.ca.gov/2026/06/privacy-momentum-builds-300000-californians-sign-up-for-drop-as-registered-data-brokers-hit-a-record-high/
  - Every broker gets every request on each list it selects. The other team's "median 81 requests" (I reproduced it: 624 rows, 180 zeros, 318 at or below 100) counts prior-year direct CCPA requests. **It says nothing about DROP workload.**
- **Audits.** Independent audits start in 2028. `third_party`: Mine, https://mineos.ai/hub-articles/august-1-is-not-the-finish-line-10-drop-compliance-lessons-from-calprivacy-mine

### Who the brokers are (registry CSV, 625 rows, `observed`: https://cppa.ca.gov/data_broker_registry/registry.csv)
- I drew a random sample of 30 (seed 42) and classified each by name and website. The classification is `estimated` and not checked against headcount data.
  - **6 large:** Epsilon, Deloitte FAS, S&P Global, Valassis/RRD, J2/Ziff Davis, Audigent (contact address at experian.com)
  - **10 mid-size or VC-backed with engineers:** People Data Labs, Amplemarket, MediaWallah, Stirista, Start.io, MobileFuse, 33Across, PMG, Affinity Answers, USADATA
  - **14 small:** e.g., Milestone Marketing, Giant Partners, SpyFly, Social Catfish, SenioROI
- That gives roughly 47%, or about 290 small brokers in total (`estimated`).
- **428 of 625 contact emails (68%) are privacy@, legal@, compliance@ or DPO-style addresses** (`observed`, my computation). "privacy@" alone accounts for 261. These are consumer-rights intake inboxes, not buyer inboxes.

### Competitors (all `observed` on vendor pages; no prices published)
- **DataGrail DROP module.** It runs the full cycle and **"provides open-source libraries and a mock DROP server"** for teams that want to pre-hash. https://www.datagrail.io/solutions/drop-compliance/
- **Mine (MineOS).** An "end-to-end DROP solution" with a customer-hosted hash lookup, a managed suppression list and audit logs (dated 2026-07-30). https://mineos.ai/hub-articles/always-compliant-always-ready-mines-end-to-end-drop-solution
- **Ketch Rights Management** says it "handles what DROP requires" (updated 2026-12-02). https://www.ketch.com/blog/posts/california-drop-platform-data-broker-compliance
- **OneTrust DSR Automation** plus a DROP readiness checklist: https://www.onetrust.com/blog/ai-california-drop-and-the-new-operating-model-for-data-subject-rights/
- **Securiti** has DROP whitepapers (found in its sitemap).
- **Unknown:** whether small DROP-specific startups exist. I could not search for them.

### Red-team answers
1. **Why hasn't someone exploited it?** They have. At least four privacy-ops vendors shipped DROP features before 2026-08-01, and DataGrail gives the hashing code away.
   - The DROP part is the easy part: a SHA-256 join over a CSV. A competent contractor can do it in a day, and brokers can use the manual upload option.
   - The hard, valuable part is deleting and suppressing across each broker's own databases, ad platforms and downstream partners. That is bespoke integration work, not "autopilot".
2. **Timing.** The mandatory start passed four months ago. Brokers who care have already picked a solution or built one. The ones left are laggards, who are the least likely to buy from an unknown vendor. The 30-day change on 2027-01-01 is a small extra trigger.
3. **Market size.** About 290 small brokers is a finite list that grows only slowly (581 in June, 625 now). I would expect 0.5–2% of cold emails to privacy inboxes to convert, giving 1–6 customers (`estimated`).
4. **Trust and liability.** Hashed emails and phone numbers can be reversed with a dictionary, so they still count as personal information.
   - Any vendor that touches broker data becomes a CCPA service provider, needs a contract, and faces security questionnaires. Data brokers sell to enterprises, so their buyers expect SOC 2 (`estimated`).
   - A normalization bug (the name and character-mapping rules are fiddly) silently produces "not found" when the true answer is "deleted". That exposes the client to $200 per request per day, and puts the blame on you.
   - E&O or cyber insurance would cost far more than the $50 budget (`estimated`; I did not get a quote).
5. **Sales cycle.** Compliance purchases go through legal review, a security review and a DPA. Expect 1–3 months (`estimated`). That misses the target of first revenue within 30 days.
6. **Hours.** Onboarding each customer means mapping their data stores and deletion paths, about 4–10 hours (`estimated`). Ongoing, it is support work under deadline pressure.
7. **Regulatory churn.** The spec is already at v1.3, the cadence changes in January, and an older guidance page is marked "old, do not use". Keeping up is a maintenance burden.
8. **Simpler alternative?** The only sound piece is a free, open-source DROP hasher used as a lead magnet. That is marketing, not a $200/mo business.

**Fatal flaw:** the commodity core is already free, and the valuable work is trust-gated, liability-heavy integration that cannot fit in under 5 hours a week on a $50 budget.
**Salvage test, only if the owner insists (cost $0, about 6 hours):** publish an open-source DROP hasher with a test-vector validator and a one-page "DROP for small brokers" offer. Do not cold-email.
- Pass: 3 or more inbound inquiries and 1 paid setup of at least $300 within 45 days.
- Fail: anything less.

## Finalist 2: Benchmarking rescue from public non-compliance lists. Verdict: REJECT

- **Seattle's list.** 444 entries on the 2026-09-11 list, and I reproduced the count from the PDF (`observed`). Many entries are hotels, hospitals, colleges and Nordstrom, which are institutional owners with property managers, not distressed small owners. https://seattle.gov/documents/Departments/OSE/Benchmark/BenchmarkingNonCompliantBuildings20260911.pdf
- **The channel is poisoned.** Seattle's benchmarking page says: **"Beware of Third-Party Benchmarking Communications… communications currently circulating from soliciting third-party service providers may contain inaccurate information."** Letters from the city "will not request payment for services." `observed`: https://www.seattle.gov/environment/climate-change/buildings-and-energy/energy-benchmarking
  - So the planned outreach is already being done, and the city has flagged it as suspect.
- **Free substitutes.** The city runs a help desk (buildingenergy@seattle.gov). City Light, PSE and Centrio provide automated whole-building data into Portfolio Manager. `observed`: the FAQs page at …/energy-benchmarking/faqs
  - The simple cases are therefore easy to do yourself.
  - "Pending Revisions" cases depend on owner-specific details (meters, floor area, tenants) and need back-and-forth.
- **Small stakes.** Fines are $2,000 a year for 20,000–49,999 sq ft and $4,000 for 50,000 sq ft or more. `observed`: …/energy-benchmarking/penalties
- **Process change.** Compliance is moving to a new Seattle Building & Energy Portal (`observed`), so an outsider's playbook goes stale.
- **WA Tier 2.** Due 2027-07-01 and requires a "qualified energy manager" plus an O&M program and energy management plan. Commerce trains energy managers for free. Penalties are capped at $0.30/sq ft. `observed`: https://www.commerce.wa.gov/cbps/tier-2-compliance/
  - This is consulting work, and local engineers have the advantage.
- **Competitor price.** ~$800/building comparables: `third_party` (pages did not load for me).

### Red-team answers
- **Already exploited.** Soliciting vendors are active enough to trigger a city warning.
- **Hidden labor.** I estimate 2–6 hours per building: utility authorizations, meter reconciliation and revisions (`estimated`).
- **Contact data.** The lists give addresses, not emails. Reaching owners means parcel lookups and postal mail.
- **Seasonal.** Work clusters around the June 1 deadline, so revenue is lumpy.
- **Customer economics.** At $450 per building, $200/mo net needs about 6 buildings a year. That is not impossible, but it conflicts with the hours cap in deadline season and gives the owner no edge from the Midwest.

**Fatal flaw:** the acquisition channel is publicly discredited by the regulator, cheaper substitutes are free (help desk and automated utility data), and the work is manual and seasonal.

## Bottom line
Neither finalist survives. If the owner wants a regulatory-compliance play, look for one where:
- the core deliverable is software the customer runs themselves, with no PII and no liability,
- no free substitute is provided by the regulator, and
- buyers can be found through inbound search rather than regulator-published lists that everyone else is already mining.
