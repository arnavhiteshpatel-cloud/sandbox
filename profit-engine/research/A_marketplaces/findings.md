# Team A: Marketplace ecosystems with built-in distribution (findings)
Retrieved 2026-12-05. Saved by the coordinator from Team A's hand-back (the team's own write was blocked). Raw data in this folder: Atlassian app CSV (public Marketplace REST API), top-voted unresolved Atlassian suggestions, stale WordPress plugin list. The web-search budget ran out; ecosystems marked "not investigated" were not checked.

## Bottom line
1. **Big marketplaces are flooded with AI-built micro-apps.** Of 4,204 paid Jira Cloud apps the median has 3 installs; 3,290 have <50; 1,227 have 0 (observed). New listings come from vendors with 35–54 apps each and near-zero installs (Digital Shijil 35 apps/2 installs, TechnofyStore 37/0, Great Work 54/14; observed).
2. **Visible demand gets cloned** (observed): Sprint JQL (JRACLOUD-75868, 1,493 votes) → 8 apps with 0–3 installs; last-comment column (799 votes) → 3 apps with 0 installs; Sentry for Jira (16,171 installs, 2.5★) → 5 paid challengers Aug–Nov 2026 with 0–2 installs.
3. **Traction is slow even when it comes.** Canary's paid Google Chat app: ~34 months to 119 installs; 42nd's Harvest app: 361 after ~9 years (observed). Atlassian pays out only after $500 accrued. No marketplace route reaches first revenue within 30 days.
4. **Gated vertical app stores** (Jobber, Clio, ServiceTitan) have less competition but are closed to solo developers or have unknown terms.

**No BUILD candidates.** Two leads worth a free check (A-01, A-07); the rest rejected or Atlas-only.

## Ecosystem scan
| Ecosystem | Payments / revenue share | Saturation | Verdict |
|---|---|---|---|
| Atlassian | Atlassian bills. Forge apps keep 100% up to $1M lifetime from 2026-01-01, then 84%→83%; Connect 80%→75%; payout after $500 ([FAQ](https://developer.atlassian.com/market/faqs/pricing-payment-billing), observed). Indie report $4,149 MRR in 2020 ([IH](https://www.indiehackers.com/post/reaching-4149-mrr-in-the-atlassian-marketplace-a3cc93a067), third_party) | Very high | A-01 check; A-02/A-03 reject |
| Atlassian DC → Cloud | DC end of life 2029-03-28 (third_party). 300/774 Jira and 193/427 Confluence paid DC apps lack a Cloud listing under the same app ID (observed) | Gaps being filled | A-04 Atlas only |
| WordPress.org | Freemium | 90 of top 2,000 plugins stale; each has a maintained substitute (observed) | A-05 reject |
| Google Workspace | Developer bills users directly (third_party) | High: ~20 QuickBooks add-ons, many with 0–174 users (observed) | A-06 reject |
| Salesforce | $999 security review for paid apps (third_party) | n/a | A-09 reject |
| monday.com | 0% rev share to $200k lifetime, then 15% (observed) | Not investigated | No gap found |
| Slack | Unlisted apps limited to 1 req/min on history since 2025-05-29 (observed) | Listing = moat | A-08 Atlas only |
| Xero | Starter free (5 connections); Core AUD 35/mo; Plus AUD 245/mo (observed) | n/a | viable cost structure |
| QuickBooks | Builder tier free, 500k calls/mo (third_party) | n/a | viable cost structure |
| Chrome / n8n / Figma | No in-store payments since 2021; n8n may reject nodes competing with paid features (third_party) | n/a | A-11 reject |
| Jobber | ~100 integrations (third_party); dev docs 403, terms unknown | Low | A-07 more evidence |
| Clio | >300 partners (third_party); requests small (Missive↔Clio 6 upvotes, observed) | Moderate | not pursued |
| ServiceTitan | 14 certified partners; rev share (observed) | Gated | A-10 reject |
| Not investigated | AppSource, Zapier/Make gaps, Airtable/Notion, Raycast/Alfred, VS Code, Obsidian, Home Assistant, Grafana, Stripe Apps, Procore, Toast, Housecall Pro, HubSpot | unknown | unknown |

## Leads
- **A-01 — paid replacement for Google Chat for Jira Cloud.** Google's app: 10,884 installs, 2.3★ from 109 reviews; 1-star reviews 2025-04→2026-08 say setup fails; users want notifications only when tagged/watching/assigned (observed, reviews API). Competitors: 1 free (404 installs), 1 paid (119), 3 clones Oct–Nov 2026 with 1–2. Base ≈ $200/mo net at month 12 (estimated). Counter-evidence: 2026 Sentry challengers have no traction. Next: track installs weekly for 4 weeks via the public Marketplace API (no build).
- **A-07 — Jobber per-visit automation.** Jobber's Zapier app has 11 triggers, none for visits (observed). Demand rests on one forum snippet (403).

## Strongest negative findings
- The AI-clone flood makes "technically easy" a liability.
- Installs concentrate with incumbents and official integrations; install counts include free tiers.
- Listing review, 30-day trials and payout thresholds push first revenue to 60–120+ days (estimated).
- Abandoned popular WordPress plugins are trivial utilities with maintained free substitutes.
- Gated app stores trade the clone problem for access costs or unknown terms.
