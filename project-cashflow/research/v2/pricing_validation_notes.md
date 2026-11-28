# Pricing validation, buyer demand, and recurring-intelligence demand (Workstreams 3 and 6)

*Checked Sat Nov 28, 2026. The data is in `pricing_validation.jsonl`, which has 90 price points: 34 SaaS, 28 marketplace gigs, 15 agencies, 9 data vendors and 4 freelancers (48 per-month, 39 one-off, 3 per-hour). Annual contracts there are converted to monthly equivalents (÷12), and each conversion is noted.*

## How the evidence was gathered
- I fetched pricing pages directly where I could. That worked for Visualping, Prisync, Competitors App, Competely, Owletter, Panoramata, Distill, ChangeTower, RaportAgent, Instrumentl, Exploding Topics, Elevated Signal, Clearly Acquired, ProjectionHub, SerpApi, Firecrawl, Apify, Google Maps Platform, Yelp, SAM.gov docs, Vendr, PPH Offers and beehiiv. Each record says where its figure came from.
- **Blocked:** fiverr.com and upwork.com (403 from WebFetch and Bash), G2, Clutch, Civic IQ and Freedom251. Fiverr and Upwork prices therefore come from **search snippets only**, and I've marked them as such. The auto-mode policy also denied one attempt to reach those pages through Wayback snapshots. I didn't try again.
- WebSearch calls used: 22 of the budget of ≤25.
- **PPH review counts are per seller, not per offer.** PPH shows the seller's rating and total reviews on each offer card. Read them as evidence that the seller has sold before, not as sales of that offer.

---

## 1. Price bands by deliverable

| Deliverable | AI self-serve | Marketplace gigs | Productised boutique or agency | Enterprise or credentialed |
|---|---|---|---|---|
| **Competitor pack (about 5 competitors)** | RaportAgent €12–19 per report. Competely: free for 2 competitors, $39–99/mo for 10–15 | PPH: $65 ("5 companies"), $110–250 for most, $485–490 from sellers with 247–664 reviews. A new seller's "competitor brief with each price and feature sourced" is **$195**. Fiverr entry prices are $45–100, with tiers up to $800–1,000 (snippet). Fiverr's cost guide says a 5–10 competitor review adds about **$200–400** (snippet). Upwork catalog add-ons run $25–35 per extra competitor | Elevated Signal lists $1,000–2,000 (Quick Scan) and $4,500–7,500 (Standard), with no evidence of purchases | Klue and Crayon median **$30k/yr** (Vendr: 108 and 93 purchases) |
| **Market or industry opportunity report** | RaportAgent €19. Exploding Topics $39–249/mo. Searchfunder includes 15,000+ industry reports for $19/mo | PPH: $40 ("industry of choice"), $140–250 typical, $355 (in-depth CI), $455–490 at the top | **VantaInsights $239–399 instant, $299–499 custom from federal data.** ProjectionHub plan plus basic market research $1,000–2,500 | IBISWorld $800 Spotlight or $2,850 full report (secondhand). SBA-grade feasibility studies **$4,900–25,000** (MMCG) |
| **Monthly competitor monitoring** | ChangeTower $12–78. Distill $0–80. Visualping $14–350. Owletter $29–99. ScoutRival $29. Competely $39–99. Competitors App $14.90–19.90 per competitor ($75–100/mo for 5 on the Nov promo, $149–199 at list). Panoramata $99–179. My Intel Brief $40–1,500 | Contra: "monitoring + weekly briefings from $199" for 30 days (snippet; the listing is now 404) | **RivalMappd $299 / $549 / $799 per month** (done-for-you, bundled with SEO posts, no reviews). Elevated Signal $2,000–4,500 per client white-label, or $4,000/mo direct (list price only) | Klue, Crayon, Kompyte and Contify: about $830–5,000/mo equivalent |
| **White-label research for agencies** | AgencyAnalytics $20 per client per month. SpyFu branded reports $39/mo. Award SEO $5–39 per report (snippet). My Intel Brief Super-Pro $500/mo resells 5 businesses | n/a | ALM Corp: pricing hidden ("wholesale pricing"). **The "$2,000/mo" figure could not be re-verified on the live page**, so it is recorded as null. Elevated Signal $2,000–4,500 per client (list) | n/a |
| **CIM / offering memorandum** | Flippa "BrokerAI CIM Builder" (vendor claims 5 minutes) | Fiverr CIM design gigs exist (prices not captured) | **WebAcquisition $1,500 flat** (15 sections, 7–10 days). Deal Memo: CIM personalisation $550, financial model $2,000 (snippet), or an offshore analyst at $750/mo plus salary | n/a. BizBen says a CIM takes **10–40+ hours** to write |
| **Deal sourcing for searchers** | Clearly Acquired AI toolset $49/mo. Searchfunder $6–19/mo | VA trial: 10 hours for $39 | Caprae $925/mo (50 calling hours). Captarget from under $2,000/mo. Clearly Acquired $3,000 / $6,000 / $10,500 per month, plus a success fee | n/a |
| **Grant prospect research** | GrantStation $199/yr. **Instrumentl $299–1,159/mo (5,500+ nonprofits)** | Upwork catalog $150–600 (snippet). PPH $85–275 (thin: 5 offers) | Fully Funded $800 per report (2019 sheet). Grants Office $3,000 per project (2023) | n/a |
| **RFP or tender discovery** | Free: SAM.gov, BidNet basic, **APEX Accelerator Bid Match** (expert-curated, fee not stated). Bid Banana $49.99/mo. Fed360 $49/mo. HigherGov $42–208/mo equivalent. GovTribe $100–175 per seat per month. BidSparq $199–249/mo | n/a | n/a | BidPrime $383–792/mo equivalent. GovSpend median $11,576/yr. RFPMart and FindRFP show no public price |
| **Industry newsletter (paid tier)** | beehiiv medians: $10/mo overall, **business $15/mo**, investing $27/mo | n/a | n/a | n/a |
| **Financial model or pitch deck** | n/a | PPH models $100–545, decks $130–560 (sellers with 134–1,396 reviews), business plans $90–1,270 | ProjectionHub projections $750, plan plus projections $2,500 | Deal Memo model $2,000 |

---

## 2. Where demand is proven and where it is assumed

**Proven (established-purchasing-behavior or existing-budget):**
- **Enterprise competitive intelligence:** Vendr records 108 Klue, 93 Crayon and 37 GovSpend purchases. The budgets are real but about $30k/yr, which is out of reach for this offer.
- **Monitoring and discovery software in the $100–500/mo range:** Instrumentl charges $299/mo, or $349 billed monthly, and claims "5,500+ nonprofits". Visualping Business costs $140–350/mo and claims "2 million users" and "85% of Fortune 500". Competely claims "1,500+ customers, including marketing teams, product teams and agencies". Competitors App has 24 Capterra reviews averaging 5.0. Prisync runs $99–799/mo for retailers. **This is the strongest evidence of recurring SMB spend, and it is all for software, not human-written reports.**
- **One-off research on marketplaces:** PPH lists 284 competitor-analysis offers (119 above $100) and 232 market-research offers. Sellers with hundreds of reviews hold $140–490.
- **Agencies already pay per client for automated branded reports:** AgencyAnalytics charges $20 per client per month.

**Open paid assignments, but thin:** Upwork had a $200 competitor-research paid trial (Nov 2) and a $600 market research and pitch project (Nov 22). The earlier Freelancer and PPH scans found almost no buyer posts for research. Demand for one-off packs exists, but at low volume.

**Assumed or speculative-target:**
- **Done-for-you monthly competitor reports at $199–299 for SMBs.** The supply exists (RivalMappd, My Intel Brief, a Contra freelancer), but none shows reviews or customer counts. My Intel Brief is still offering "50% lifetime discount" to its first 100 signups. RivalMappd bundles SEO blog posts, review replies and GBP notes to justify $299, which suggests a monitoring report alone doesn't sell at that price.
- **Elevated Signal's $1,000–30,000 menu:** list prices on a pages.dev site, with no client evidence.
- **Agencies buying white-label research:** Forrester reports that "nearly nine out of 10 marketing agencies use generative or agentic AI", including for "research and competitive intelligence". It also says "fewer than 10% of marketing agencies monetize genAI investments as a line of business." Agencies mostly do this work in-house with AI.

**Churn and retention signals:**
- beehiiv newsletter churn runs 5.06–16.67% a month by vertical, and 13.33% for the AI vertical.
- A G2 reviewer complained that a BidPrime auto-renewal rose from $749 to $812 (snippet).
- In a Reddit r/ProductMarketing thread (Oct 30, 2026), a former Klue user said "it was about £30k per year… now at a startup… looking at Claude agents or N8N". Another wrote "Crayon and Klue were out of budget, so I vibe coded my own CI tool with Claude."

**Buyer complaints, which are openings:**
1. Price. One post (Mar 9, 2026) says "Klue/Crayon charging $35,000 for their minimum packages".
2. AI tools get the "so what" wrong. A synthesis of 60+ discussions (Mar 27, 2026) found one tool "hallucinated the identity of the company", and another produced "22-page PDF reports with generic template recommendations". It describes the usual setup as Google Alerts plus manual checks plus ChatGPT, at 2–5 hours a week.
3. Internal data matters more than public intel. One comment: "win/loss notes from sales way more useful than any alert feed".
4. Demand to fix AI slop is growing. Listings to fix AI work rose 87% on Freelancer.com (10,760 posts, Aug 2025 to Jun 2026), and AI-remediation gigs rose 70% year on year on Upwork (SEJ, Sep 3, 2026).
5. Forrester says agencies' main AI concern has shifted to "reliability and accuracy".

---

## 3. How commoditised AI-generated research already is
**Generic desk research is fully commoditised:**
- RaportAgent sells a sourced market report for €12–19 that takes 15 minutes. Competely gives a 2-competitor analysis free and runs $39/mo.
- VantaInsights sells 25–40 page industry reports instantly for $239–399.
- ChatGPT, Claude and Gemini all include deep research on plans around $20/mo.
- IBISWorld now ships MCP connectors into Claude and ChatGPT, and Searchfunder bundles 15,000+ industry reports for $19/mo.
- Agencies can generate branded competitor reports for $5–39 each (Award SEO, SpyFu).
- Several Reddit posts come from founders launching CI tools (BridgeStag, competitorinsight.app, a "$200 a month flat" tool). Supply is outrunning demonstrated demand.

**Where a premium still holds**, judging by how incumbents defend their prices:
1. **Verification and traceability.** Elevated Signal says "every claim cross-validated… source links for every claim", and offers a refund if a report fails on accuracy. IBISWorld sells "human-verified data" against "AI hallucinations".
2. **Buyer-specific "so what" analysis** grounded in the client's own pricing and positioning.
3. **A designed, client-ready, white-label deliverable** that an agency can forward unchanged.
4. **Data that needs manual collection.** Examples: quote-only pricing, local Google Business Profile and review reading, and SLED portals that aren't on SAM.gov (FAR 5.101 only requires actions over $25k to be posted there).
5. **A named person accountable for a deadline.**
6. **Vertical niches.** RivalMappd's local-services focus is an example.

Credentialed lender-grade work (SBA feasibility studies) also commands a premium, but a new provider cannot honestly claim it.

---

## 4. Data and API costs for recurring monitoring

| Source | Cost | Limits and terms |
|---|---|---|
| SAM.gov Opportunities API | Free with an API key | 10 requests/day for a non-federal user with no role; 1,000/day with a role or a system account; up to 1,000 records per page |
| Wayback Availability API | Free, no key | Returns the closest snapshot. Useful for history of competitors' pricing pages (not exercised in this run) |
| Visualping / Distill / ChangeTower | $0–14 to start (Visualping free covers 5 pages and 150 checks; Distill free; ChangeTower $12) | Visualping includes the REST API and an MCP server on every plan |
| SerpApi | Free for 250 searches; $25/1k, $75/5k, $150/15k | About $25/mo covers 10 clients × 5 competitors |
| Firecrawl | Free for 1k credits; $16–83/mo | Page capture |
| Apify | Free $5 credit; $19–999/mo; reviews $0.30/1k, places $1.50/1k | Scraping Google, Yelp or G2 breaches those sites' terms |
| Google Places API | Free caps (Text Search Pro: 5k/mo; reviews SKU: 1k/mo), then $25–40 per 1k | Terms forbid scraping, caching, or "copy and save business names, addresses, or user reviews" |
| Yelp Places API | $229–643/mo plus overage | Licensed for consumer-facing display. Yelp's ToS ban robots and scraping |
| G2 / Capterra | n/a | G2's terms ban scrapers and AI training on site content. capterra.com/legal/terms-of-use now serves G2's terms |
| Trustpilot | Not extracted (the page renders with JS) | Check before using |

**Marginal data cost per monitoring client is about $0–15 a month**, using free or cheap change detection, SerpApi Starter, the free SAM.gov API, and manual reading of reviews summarised with short dated quotes. Don't resell scraped review datasets.

---

## 5. The most defensible price points for a new provider
The provider is new, with no reviews, AI-assisted (disclosed) and human-reviewed.
- **One-off 5-competitor pack:** launch at **$99–149** on PPH or Fiverr to collect the first 5–10 reviews. Then move to **$199**, positioned as "every price and claim sourced and dated, designed PDF plus spreadsheet". Sell at $199–249 direct or wholesale to agencies, where sourcing and design are what they're paying for.
- **Market report:** offer it as a **custom niche or local market-entry brief at $249–349**: one business type, one metro, with competitor counts, price survey, demand indicators and risks. Don't offer a generic "industry report"; VantaInsights, RaportAgent and IBISWorld own that.
- **Monitoring:** **$99–149/mo direct** to SMBs, or **$49–99 per client wholesale** to agencies under their brand. The best way in is a **$49–99/mo add-on** after a one-off pack. Charge $249+ only when bundled with tangible work, such as a quarterly refresh of the pack or review/ad monitoring for a local vertical.
- **Recurring niches with the best evidence of willingness to pay** are grant discovery (Instrumentl at $299–349/mo) and RFP discovery (tools at $49–249/mo). Both are crowded with software and free APEX services. A done-for-you "curated bids or funders shortlist" at $99–199/mo is plausible but **untested**.

**Illustration (assumed volume, not observed):** 3 packs at $149 plus 3 monitoring clients at $99 gives $744 gross. That leaves about $646 after fees (20% marketplace fee on the packs, about 3% card processing on monitoring). Subtract $200 for Claude and $202 for about 13.5 personal hours at $15/hour, and about $243 remains. The formula is positive only if that volume actually materialises.

---

## 6. Verdict on the hypotheses

| Hypothesis | Verdict | Why |
|---|---|---|
| **$199 five-competitor pack** | **Partially supported** | $199 sits inside the band. Fiverr's guide gives $200–400 for 5–10 competitors, Upwork has a $200 paid-trial post, and a new PPH seller lists a near-identical "sourced competitor brief" at $195. But the typical marketplace price is $65–150, sellers with 100+ reviews dominate, and AI substitutes cost €19 or are free. **Launch at $99–149 and step up to $199 after reviews. Sell at $199 direct or to agencies.** |
| **$349 market opportunity report** | **Weak / not supported as a generic product** | VantaInsights sells instant reports at $239–399, RaportAgent at €19, and Searchfunder bundles 15,000 reports for $19/mo. $349 holds only for custom, decision-specific niche or local scope; the PPH top band is $355–490. **Reposition as a $249–349 custom local-market brief.** |
| **$249/month monitoring** | **Not supported as a standalone SMB price** | Self-serve monitoring of 5 competitors costs $29–199/mo. The only done-for-you comparable at about this price (RivalMappd at $299) bundles SEO content and shows no reviews. Elevated Signal's $2,000+ has no purchase evidence, and buyers report doing it themselves with Claude or n8n. Proven $100–500/mo spend is for software (Instrumentl, Visualping, Prisync), not human-written reports. **Test at $99–149/mo, or $49–99 per client wholesale, as an upsell from the pack. Get 2–3 paying clients before building more.** |

Confidence: medium. Software and boutique prices were fetched first-hand. Fiverr and Upwork figures, IBISWorld per-report prices, BidNet tiers, and the Deal Memo and Grants Office prices are secondhand or snippet-level, and are flagged in the JSONL.
