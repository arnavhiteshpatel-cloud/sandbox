# Team F: Buying existing cash flow (micro-acquisitions)
Retrieved 2026-12-05. Labels follow EVIDENCE_STANDARD. All seller figures are `third_party`. We did not log in, contact anyone, or bid.

## Bottom line
- **Under $10k:** we found no deal with a good risk-adjusted return. Verified profit in this band is usually too small to matter, and the share of fraud or template listings is high.
- **$25k–$100k:** a Stripe-verified recurring micro-SaaS bought at 2.0–2.5x conservative SDE is the only acquisition route we would develop (F-01). Recommended next step: run a screening feed for 4 weeks.
- **Content and affiliate sites:** reject (F-06).
- **Abandoned Chrome extensions and WordPress plugins:** the mechanism can work, but we found no verified monetization benchmark. It now carries real policy risk and a stigma attached to ownership changes (F-03, F-04).

## 1. Marketplaces
| Venue | Seller fee | Buyer cost / escrow | Verification | Notes |
|---|---|---|---|---|
| Flippa | Listing $29–$699 per term plus 9–10% success fee (`observed`, flippa.com/pricing; some blocks are promotional) | Free; Escrow.com from 1.2%, FlippaPay from 1% | "Data Verified" means read-only integrations (GA, Stripe, Shopify…). "Vetted" means human checks of revenue, expenses and traffic. | Third-party summaries say vetting applies at ≥$50k. We `observed` Vetted badges on a $15k listing (14441234) and on an auction bidding at $6k (14721057). |
| Empire Flippers | $10k flat up to $70k; 15% from $70k to $700k (`observed`, /sell) | No buyer fee stated; EF runs the migration and holds the domain during earnouts | EF vetting. Requires ≥$24k/yr profit and 12 months of history. | Cheapest live listing $43,099. 31 of 165 live listings are under $100k (`observed`, public API). |
| Acquire.com | 8% + $25/mo (<$250k), 7% + $50/mo, 6% + $100/mo (`observed`) | Free escrow; buyer plans from $390 | Buyer ID and funds vetted | Listings require login, so not observed. |
| Microns.io | 10% / 8% / 6% at ≥$1k / ≥$10k / ≥$100k; no listing fee (`observed`) | Free, or $299/yr | States "only profitable startups ≥5 months" | We `observed` a listing with $9 ARR, which contradicts that rule. |
| IndieMaker | not captured | Non-custodial transfer | Each field labelled Declared / Calculated / Recorded | Live mix: 72% no revenue, 2% at $500–2k/mo, 1% at $5k+/mo. 90% of declared ages are under 1 year (`observed`). All 4 sellers we checked: "Identity Verified: No". |
| FE International / Quiet Light | Fees not published; third parties estimate ~10–15% | Broker escrow | FE says it turns down 90% of businesses (`third_party`) | Quiet Light minimum is ~$200k+ (`third_party`); listings page returned 403. |
| BizBuySell, Tiny Acquisitions | – | – | – | 403 and unreachable respectively (`unknown`) |
| SideProjectors, Tiny Startups | – | – | – | Mostly pre-revenue showcase and launch directories, not cash-flow marketplaces (`observed`) |

## 2. What multiples actually look like
**Empire Flippers sold listings (`observed`).** Computed by us from EF's public API: 2,691 sold records, of which 561 were listed in 2023 or later. Multiples are annual SDE at the final list price, which is not a confirmed closing price.
- **By deal size:** <$50k: median 2.08x (IQR 1.67–2.33, n=43). $50–100k: 2.33x (n=160). $100–250k: 2.67x. $1M+: 3.38x.
- **By business type:** SaaS 2.92x (n=17). Subscription 3.17x. Display-ad content 2.92x. Amazon FBA 2.67x. eCommerce 2.5x. YouTube 2.0x. Agency 2.08x.
- **Over time:** medians by listing year were 3.5x (2021), 3.0x (2023), 2.42x (2025) and 2.42x (2026). Multiples have compressed about 30% from the peak.
- **Live EF listings:** median 2.5x. 76 of 165 show a negative 12-month profit trend.

**Flippa reports (`third_party`).**
- **2025, average profit multiples:** SaaS 2.7x (top quartile 5.8x), content 2.6x, apps 2.4x, YouTube 1.8x, e-commerce 1.4x. By deal size: $10–100k 1.8x; $1M+ 2.9x.
- **H1 2026:** content averaged 2.32x against a top quartile of 4.68x. Content deals fell 39%.

**Flippa asking prices (`observed`).** Asking price divided by claimed annual profit, from the first 50 public search results per band:
- **SaaS:** 2.76x (<$2k), 3.41x ($5–10k), 3.26x ($10–25k), 2.66x ($25–100k).
- **Content:** 2.5x–2.6x.

So small-deal asking prices run above EF sold multiples for comparable sizes (about 2.1–2.3x).

**Other sources (`third_party`).** FE International puts SaaS under $1M ARR at 2.5–4x SDE. Acquire.com's H2-2022 report gave about 5x profit for SaaS, and a Jan-2024 summary gives 4.3x. Both come from the pre-compression market and are secondhand.

## 3. Listings observed
We logged 30 listings in `listings_observed.csv` across all bands, from Flippa (21), Microns (4), IndieMaker (3) and EF (2). Patterns:
- **Clone clusters:** five Flippa AI-SaaS listings (14988380, 14987043, 14990215, 14990678, 14991224). Each is under 1 year old, claims $351–359/mo profit on $381–389 revenue, and auctions at $2,000–2,500.
- **Repeated sales template:** "Newbie friendly… sign NDA to watch video" listings claim $1.2k–2.2k/mo profit while bids sit at $300–1,000.
- **Implausible multiples:** 17 of 165 unique Flippa listings claiming ≥$300/mo profit ask less than 1.0x annual profit.
- **Headline profit doesn't match the listing's own profit field:**
  - 12224154: title says $481/mo, card says €3,106/mo, and about €7.5k of Google Ads spend is excluded.
  - 14441234: $655 vs $379.
  - 13434962: Vetted, yet card and page disagree, a 100% margin is claimed, and the ask is 0.2x.
  - 12000168: an "MRR $75,609" field next to $12.3k annual revenue.
- **Grey or hazardous categories:** IPTV, sites selling links, homework-answer extensions, AI "rewriters", casino affiliates.
- **Overpriced but clean:** a Google Forms add-on, Vetted plus Data Verified, asking 7.0x (12043701).
- **Most interesting `third_party` profile:** a 13-year-old WordPress-form-to-CRM micro-SaaS (13555723). Asks $80k at 1.9x claimed profit ($3,922/mo), MRR $3,115, 992 subscribers, Stripe Data Verified. Overall churn is 30% over an unstated period, which must be decomposed into cohorts before any conclusion.

## 4. Base rates, frauds and post-mortems
**No public dataset gives a failure rate for micro-acquisitions (`unknown`).** One search found no buyer-outcome survey. What exists is anecdotal:
- A $52.5k Amazon-affiliate site bought via EF lost about 80% of its traffic within months, for a net loss of about $40k (`third_party`, hooshmand.net).
- A Flippa blog case study describes a site sold after successive core updates (`third_party`).

**Documented fraud and failure modes (`third_party`):**
- HTML-edited revenue screenshots are the most cited Flippa scam.
- Bot traffic, and earnings bundled from several sites.
- Algorithm exposure: the Sept-2023 Helpful Content Update (reported drops of 40–80%), with AI Overviews cited as the cause of the 2025–26 content slump.
- Amazon Associates cut rates from 8% to 3% on furniture and home categories (2020-04-21).
- Chrome Web Store affiliate-injection ban, enforced from 2025-06-10.
- Manifest V2 extensions removed from the Chrome store.
- Malicious buyers of extensions: Particle 2017, "Save image as Type" in Nov 2025.
- Malicious buyers of WordPress plugins: the Essential Plugin portfolio (30+ plugins) was bought on Flippa in early 2025 and backdoored in Aug 2025. WordPress.org closed 31 plugins on 2026-04-07.

Our own screen of open listings (section 3) suggests red flags are common below $10k.

## 5. Due diligence and valuation framework
This is in `valuation_factors.json`, written to be turned into software. It holds 50 multiple benchmarks with source and label, 12 risk adjustments in "turns", 17 checklist items each with a verification method, a red-flag rule and an "automatable" flag, 7 listing-screen rules, and a marketplace table. Key rules:
1. **Conservative SDE** = min(TTM, last 3 months × 4). Subtract ad spend, LLM/API costs at current prices, and owner hours above 1 h/wk at $40/h (`estimated`).
2. **Base multiple** = EF sold median for the business type, blended with the EF size-band median. Then add risk adjustments:
   - <12 months old: −1.0
   - Declining: −0.5
   - Google-dependent: −0.75
   - Platform-dependent: −0.5
   - Monthly churn >8%: −0.75
   - Recurring revenue ≥80%: +0.5

   Floor 0.8x, capped at the type's p75. The size of each adjustment is `estimated`; the direction is supported by EF and FE data.
3. **Fatal flags (no bid):** financials that can't be verified, a policy-grey category, under 6 months of revenue, or one customer above 40% of revenue.
4. **Verification:**
   - Read-only Stripe/Paddle export reconciled monthly to bank statements, shown live.
   - Refund and dispute rates.
   - Cohort churn.
   - GA4 Viewer and Search Console restricted access, checked against update dates.
   - Chrome Web Store dashboard by screen-share, including policy strikes.
   - WP.org API stats.
   - Clone the code and audit it.
   - Escrow plus a 15–30% holdback over 3–6 months.

## 6. Opportunity by budget band
| Band | Verdict |
|---|---|
| <$2k / <$5k | **Reject** (F-05). On Flippa, only 3 of 50 SaaS listings under $2k and 1 of 50 at $2–5k claim ≥$500/mo. Due-diligence cost exceeds expected value. |
| <$10k | Mostly the same. The only exception is vetted auctions bid well below BIN (F-02; e.g. the RapidAPI SEO API, bid $6k vs BIN $50,230, claimed $1,113/mo). Only worth it at ≤1.5x conservative SDE. Low confidence. |
| <$25k | Asking prices around 3.3x. Few listings would pass the screen. Same F-02 tactic applies. |
| <$100k | **F-01 is the best fit.** A recurring SaaS with Stripe history, bought at 2.0–2.5x conservative SDE with a holdback. Base case is about $1.3k/mo for a $50k deal at roughly 4 h/wk (`estimated`). |

**Distressed Chrome extensions / WordPress plugins.** This is a real mechanism, with weak evidence on the upside.
- **Supply exists.** Team A found 90 stale WP.org plugins with ≥10k installs. We confirmed one (Limit Login Attempts: 200k installs, last updated 2023-04-04), but it is owned by Automattic and so not for sale. Extensions transfer through a Chrome Web Store form.
- **No benchmark.** We found no verified figure for paid conversion after a takeover. Anecdotes only.
- **Monetization is restricted.** Ad and affiliate injection is restricted (Chrome 2025).
- **Ownership changes are viewed with suspicion** after the 2025–26 backdoor cases.
- **Next step:** desk studies of the candidate pool and support load. These are in the opportunity records. They don't involve contacting anyone.

## Gaps
- Acquire.com, Quiet Light, BizBuySell and FE listings could not be observed (login wall or 403).
- No actual closing prices: EF data reflects list prices at the time of sale.
- No base rate for micro-acquisition failure.
- The bigideasdb 2026 dataset (615 Acquire listings: 3.4x overall, SaaS 3.6x) returned 429, so it is unverified.
- Raw snapshots are in `raw/`: 334 Flippa cards, 165 live EF listings and 2,691 EF sold records.
