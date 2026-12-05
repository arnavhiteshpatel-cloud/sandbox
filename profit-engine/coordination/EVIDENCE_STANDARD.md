# Evidence standard (all teams)

Every material figure carries exactly one label:
1. `verified`   — independently verified (two independent primary sources, or we ran the query/API ourselves and reproduced it)
2. `observed`   — directly observed by us on a primary source (pricing page, listing, API response, dataset) on the retrieval date
3. `third_party`— reported by a third party (article, report, seller claim, press release)
4. `estimated`  — estimated from stated assumptions (assumptions must be written next to it)
5. `unknown`

Each evidence item: claim, label, url, retrieved (YYYY-MM-DD), note. No fabricated URLs, prices, volumes, revenue, or customer counts.
If a page could not be fetched, say so; do not infer its contents.
Seller-reported financials are always `third_party`, never `verified`.

## Opportunity record schema (research/<team>/opportunities.jsonl, one JSON object per line)
id, name, category (A|B|both), vertical, mechanism, customer, problem,
evidence[{claim,label,url,retrieved,note}], competitors[{name,price,url}],
pricing_hypothesis, acquisition_channel, build_effort_days,
monthly_net_profit{conservative,base,optimistic} (USD, label=estimated, with assumptions),
hours_per_week, startup_cost_usd, time_to_first_revenue_days,
key_risks[], fatal_flaw (null or text), prelim_verdict
(BUILD AND LAUNCH | VALIDATE WITH A LOW-COST EXPERIMENT | PROMISING BUT REQUIRES MORE EVIDENCE | SUITABLE FOR ATLAS ONLY | REJECT),
next_experiment, confidence (low|medium|high)

## Operating rules
No contacting anyone, no sign-ups that require agreeing to commercial terms on the user's behalf, no purchases,
no listings, no bids. Respect robots.txt / ToS / API limits. Public information only.
