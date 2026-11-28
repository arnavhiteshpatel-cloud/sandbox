# Digital products (Category E) and datasets (Category F): demand evidence and verdicts

Checked 2026-11-28. Research only: nothing was listed, bought, signed up for or contacted. Companion file: `channels.jsonl` (44 channel rows).

## Bottom line

| # | Idea | Verdict | One-line reason |
|---|---|---|---|
| E1 | Niche financial-model templates (industry or deal-specific Excel) | **Park** (small test later) | Some demand, but free models dominate and most new paid listings show no traction. Build only as a by-product of paid custom work. |
| E2 | Business KPI dashboards (Excel, Sheets, Power BI, Tableau) | **Reject** | Prices of $5 to $20, saturated, and needs an existing audience. |
| E3 | Competitor-analysis and market-research templates or kits | **Reject** as a product | One creator has 681 sales; the rest have 1 to 9. Use a free version as a lead magnet for paid packs. |
| E4 | Ready-made industry reports sold as PDFs | **Reject** now; **park** the publisher route | Almost no off-the-shelf sales on Gumroad. Research and Markets needs a catalogue and vetting. Searchers already get 15,000 reports through SearchFunder. |
| E5 | M&A, due-diligence and CIM templates | **Reject** as a product | 18 Gumroad products, none with more than 2 ratings, and strong free alternatives. Use them inside the service instead. |
| F1 | Curated industry databases or directories (company-level, non-personal) | **Park** | Proven sellers have audiences (772 and 221 sales). Without distribution, a zero-sale outcome is likely. Lower legal risk than the other datasets. |
| F2 | Procurement or tender datasets | **Reject** as a dataset | Incumbent vendors charge €3,000 to $20,000 and free open data exists. A monitoring or bid-brief *service* is a separate test. |
| F3 | Acquisition-target datasets | **Pursue, but as a custom per-buyer target-list service**, not a resold dataset | Searchers pay $199 to $500+ per list and $350 to $2,000+ a month. Off-the-shelf resale collides with ToS, database rights and privacy. |
| F4 | Investor, lead or contact email databases | **Reject** | Personal data; Gumroad prohibits email and mailing lists; GDPR and anti-spam rules. |
| F5 | Scraped business-for-sale listings, or SEC/financial-statement datasets | **Reject** | Portal ToS and database rights. SEC data is free, and 8+ Apify actors already compete. |

**Overall:** research deliverables should be sold as **custom services** (catalogue items 1 to 5) through the channels in `channels.jsonl`. Digital products are only a low-cost add-on once real client work has produced reusable, non-confidential assets. No digital product or dataset beats a service channel on time to first dollar.

---

## How the evidence was gathered (and its limits)

- **Gumroad:** the public search JSON (`https://gumroad.com/products/search?tags=<tag>&sort=most_reviewed|newest&from=N`) returns price and rating count. Each product page carries a `sales_count` value, but only when the seller chooses to display it; otherwise it is `null`.
  - The "most reviewed" lists show the best case.
  - To estimate how often things fail, I sampled up to 36 of the **newest** products per tag (4 pages) and kept only the paid ones.
  - Ratings understate sales. On the almohtakir Excel trackers, about 1 rating appears per 3 sales; Andy Kriebel's KPI dashboard has 4 ratings on 155 sales. So "zero ratings" does **not** mean zero sales, but it is a strong signal of low traction.
- **Etsy:** etsy.com returns 403 to direct fetches, so the listing and shop figures come from search-engine snippets (and may be stale). Etsy policy text came from the public Zendesk API (`etsy.zendesk.com`).
- **Datarade:** the site returns 403; prices come from search snippets of its category pages.
- **Apify Store:** the public API (`https://api.apify.com/v2/store?search=…`) shows total users and users in the last 30 and 7 days per Actor. This measures demand for *data extraction* tools.
- **No figure below is invented.** Where a value is a judgment, it is labelled as an estimate.

---

## E1. Niche financial-model templates — PARK

**Demand evidence**

| Product (Gumroad) | Price | Traction | URL |
|---|---|---|---|
| Cap Table and Exit Waterfall Tool (Hemrock) | $0 (free) | 173 ratings | https://tdavidson.gumroad.com/l/captable |
| Runway Budgeting Tool / Standard Financial Model / SaaS Forecasting Tool (Hemrock) | $0 | 83 / 54 / 45 ratings | https://tdavidson.gumroad.com/l/simplemodel |
| The Startup Virtue Financial Model | $149 | 25 ratings | https://startupvirtue.gumroad.com/l/startup-virtue-financial-model |
| Cap Table Waterfall Model for Founders and Investors | $39.99 | 124 sales | https://marclert.gumroad.com/l/cap-table-waterfall-model-for-founders-and-investors |
| Private Palantir Valuation Model + Report + Pitch | $20 | 91 sales, 13 ratings | https://palantirvision.gumroad.com/l/palantirmodel |
| Deal Calculator – Rental Property & STR | $15 | 564 sales | https://passivefreedom.gumroad.com/l/ZdxcL |
| Financial Model for Hydrogen Production (niche industry) | $50 | **5 sales** | https://bankrun.gumroad.com/l/HydrogenFM |
| 3-Statement + DCF Financial Model Excel Template | $9.99 | 0 ratings | https://sankarsrinivasan.gumroad.com/l/3-statement |
| Your-Operating-Partner: DCF, FCF valuation, NBO (free) and an "All-Templates" bundle | $0 / $399 | 0–1 ratings | https://youroperatingpartner.gumroad.com/l/kxupjo |

- **Gumroad tag sizes:** "financial model" has 68 products and "excel template" has 349.
- **Newest-sample failure rate:** 62% of 24 paid "financial model" listings have zero ratings, and only 3 display sales (5, 26 and 124).
- **Etsy:** the business and finance Excel shop ExcellaCraft shows "Sales 106", on Etsy since 2025. ReadyCalc shows 2 sales. Someka has 435 reviews since 2016. Unattributed snippets show Excel shops at "Sales 2,166" and "Sales 49". (https://www.etsy.com/it/shop/ExcellaCraft, https://www.etsy.com/shop/ReadyCalc, https://www.etsy.com/shop/someka)
- **Specialist marketplaces:**
  - eFinancialModels lists custom-modelling commissions of 20% on orders up to $500 and 15% on $500 to $1,000. This is a snippet of https://www.efinancialmodels.com/vendor-dashboard; the template commission was not found.
  - Eloquens claims a "community of 200,000+ professionals" (https://about.eloquens.com/?p=8358).

**Read-through**
- Generic startup and SaaS models compete with high-quality **free** ones.
- Paid sales cluster at $15 to $40 for narrow, practical tools (cap-table waterfall, rental deal calculator).
- Niche industry models sell a handful of copies; for example, the hydrogen model has 5 sales at $50 (about $250 lifetime).

**Time to first sale:** estimate 3 to 10 weeks on Etsy, eFinancialModels or Gumroad, if there is any sale at all. Gumroad pays out weekly after a 7-day hold, with a **$100 minimum payout** (https://gumroad.com/help/article/13-getting-paid).

**P(zero sales in 90 days), per listing with no audience:** estimate 50 to 70%.

**Expected revenue:** about $0 to $150 a month for 3 to 5 listings.
- Claude can build a template in hours; personal QA is about 2 to 4 hours per model.
- At $15/h, a template has to sell about 4 to 8 copies at $15 to $40 just to repay that QA time.

**Legal:**
- Build original models; do not copy other templates' structure or text.
- Include a "not investment advice" disclaimer.
- Never reuse client data or confidential numbers from custom work.
- Purely AI-generated material may not be copyrightable (US Copyright Office, Part 2 report, Jan 29, 2025: https://www.copyright.gov/ai/), so there is little protection against copying.

**Verdict:** **park**.
- Revisit after the first 3 paid modelling jobs.
- Strip one into a generic, industry-specific template and list it on eFinancialModels and Gumroad. Do not list on Notion.
- Use it as a portfolio sample on Upwork.

## E2. Business KPI dashboards — REJECT

| Product | Price | Traction | URL |
|---|---|---|---|
| Tableau: Interactive KPI Dashboard (Andy Kriebel, a known Tableau educator) | $5 | 155 sales | https://andykriebel.gumroad.com/l/interactive-kpi-dashboard |
| Dashboard KPI: Gestión y Reporte de Metas | $8 | 112 sales | https://cafeinablog.gumroad.com/l/plantilla-kpis |
| 100+ Power BI Dashboard Templates Bundle | $7.95 | 84 sales | https://openworksheet.gumroad.com/l/100-power-bi-templates-upsell |
| Client Tracker excel (almohtakir) | $5 | 317 sales, 100 ratings | https://mohtakir.gumroad.com/l/ClientTrackerexcel |
| Construction Management Dashboard | $12 | 5 sales | https://rawadabdo.gumroad.com/l/hqlfaoq |
| Supply Chain Management Dashboard (Excel) | $19.99 | 0 ratings | https://logisticssystemshub.gumroad.com/l/vtgjpz |
| Enterprise Cybersecurity KPI Dashboard | $7 | 0 ratings | https://grctemplates.gumroad.com/l/cybersecurity-kpi-dashboard |
| The Procurement KPI Dashboard | free | 24 downloads | https://thehardwarehawk.gumroad.com/l/kpidashboard |
| Etsy: "Small BUSINESS Tracker, Google Sheets" | — | 196 reviews, 4.7 | https://www.etsy.com/listing/1005324301/small-business-tracker-google-sheets |
| Etsy: Small Business Bookkeeping Spreadsheet (P&L) | — | 298 ratings, 4.8 | https://www.etsy.com/listing/1202732233/small-business-bookkeeping-spreadsheet |

- **Gumroad "kpi dashboard":** only 22 products in total.
- **Newest-sample failure rate:** 78% (KPI dashboard) and 75% ("dashboard") of new paid listings have zero ratings.

**Read-through**
- Demand is real but low-ticket ($5 to $20).
- The winners are either established creators with audiences or long-running Etsy shops with hundreds of reviews.

**Economics:** about 30 to 60 sales a month at $5 to $12 would be needed for $300 a month. That is not plausible for a new shop within 3 months.

**Verdict:** **reject**. A custom dashboard build sold as a service, at $150 to $750 on Upwork or Freelancer.com, is a better use of the same skill.

## E3. Competitor-analysis and market-research templates/kits — REJECT as a product (use free, as a lead magnet)

| Product | Price | Traction | URL |
|---|---|---|---|
| Competitive Market Analysis (ProductKit) | $37 | **681 sales**, 48 ratings | https://productkit.gumroad.com/l/competitivemarketanalysis |
| Competitor Spy (Notion template) | $7 | 438 sales | https://thulseo.gumroad.com/l/Spy |
| CompeteOS (free) | $0 | 384 downloads | https://ajinkyabhat.gumroad.com/l/competos |
| **Custom Competitor Research Document** (a service sold as a product) | $100 | **1 sale** | https://demandmyths.gumroad.com/l/custom-competitor-research |
| Hermes Research Desk: Competitor Intel From Checked Sources | €59 | 1 sale | https://hubflowca.gumroad.com/l/hermes-research-desk |
| Deep Research OS | $47 | 9 sales | https://mentalweapons.gumroad.com/l/deepresearch |
| Customer Persona Builder | $20 | 49 sales | https://bundly.gumroad.com/l/customer-persona-builder-bundly |

- **Newest-sample failure rate:** 83% ("competitor analysis") and 72% ("market research") of new paid listings have zero ratings.
- **Displayed sales on new listings:** competitor analysis 1, 1, 4, 4, 7 and 681; market research 1, 9, 9, 19 and 49.

**Read-through**
- Template demand is concentrated in one or two creators with an audience.
- Attempts to sell *custom* competitor research through Gumroad get about 1 sale.
- Gumroad also lists "consulting firms" and "billing services (… accepting payment for services rendered …)" as **prohibited** (https://gumroad.com/prohibited), so it is the wrong storefront for custom work anyway.

**Verdict:** **reject** as a revenue product. A free "competitor teardown template + sample pack" is worth publishing as a lead magnet and portfolio piece that links to the paid $199 to $349 pack sold through Upwork, Fiverr or direct checkout.

## E4. Ready-made industry reports (PDF) — REJECT now, PARK the publisher route

- **Gumroad:** the "industry report" tag has 1 product, a 2017 VR Industry Report (Japanese translation) at $1,495 with 0 ratings (https://greenlightinsights.gumroad.com/l/NFawV). A free Korean Web3 gaming report has 5 ratings.
- **Research and Markets** resells research for 900+ publishers to "450+ Fortune 500 clients", "without any start-up or annual fees" (https://www.researchandmarkets.com/publishers). Revenue share and acceptance criteria are not published, and publishers need a credible catalogue and methodology.
- **SearchFunder** membership already licenses "over 15,000 industry reports" to searchers (https://www.searchfunder.com/). Generic industry primers are therefore partly commoditised for the M&A-searcher audience.
- **Time to first sale:** months, through publisher acceptance.
- **P(zero sales in 90 days):** above 80% (estimate).
- **Legal and quality:** do not reproduce paywalled statistics (Statista, IBISWorld and similar) or copyrighted text; cite public sources; label AI assistance; verify every number. Errors in a sold report create refund and reputation risk.

**Verdict:** **reject** off-the-shelf reports for now. Sell *custom* market/industry reports ($349 to $599) as a service. Once 3 to 5 strong niche reports exist with no client-confidential content, **park** a Research and Markets publisher application as an experiment.

## E5. M&A, due-diligence and CIM templates — REJECT as a product

- **Gumroad tags:**
  - "due diligence" has 18 products, the best with 2 ratings; a free Financial Due Diligence Checklist leads.
  - "business acquisition" has 2 products; the Dominion Acquisitions Playbook ($97) shows 2 sales (https://camreedy.gumroad.com/l/bqqdq).
  - "private equity" has 26 products, all with 2 ratings or fewer.
  - Your-Operating-Partner gives many PE/M&A templates away free (https://youroperatingpartner.gumroad.com/l/DGtBA-FREE).
- **Verdict:** **reject**. Fold these templates into the M&A support service (CIM drafting support, teaser drafts, industry brief) for brokers and searchers instead.

---

## F1. Curated industry databases/directories (company-level, no personal data) — PARK

| Product | Price | Traction | URL |
|---|---|---|---|
| Creator Economy Tools – Full Database with 1000+ tools | $109 | **772 sales** (about $84k lifetime gross at list price) | https://janismjartans.gumroad.com/l/creatoreconomytools |
| TIMS – searchable database of 200+ free tools/resources | $49 | 221 sales | https://qvee.gumroad.com/l/gettims |
| Chrome Goldmine – 9,656 expired extension opportunities | $23.20 | 62 sales | https://r4fken.gumroad.com/l/ChromeGoldmine |
| ZIP Code Lookup Template [Excel] | $15 | 166 sales | https://spotlightimpact.gumroad.com/l/XPDdv |
| 38000+ AI Tools Database | free | 11,291 downloads | https://altiamkabir.gumroad.com/l/Largest-AI-Tools-Database |

- **Newest-sample "database" tag:** 44% of paid listings have zero ratings, the lowest of all tags sampled. The tag mixes in technical e-books, though.
- **Read-through:** directories sell when they target an audience the seller already reaches (creators, indie hackers). B2B industry directories (for example "US self-storage operators by state, with unit counts") have no public sales evidence in this scan.
- **Legal limits:**
  - **Website terms:** most directories and portals forbid scraping and reuse. Compile from sources whose terms allow it (open-government registers, company websites read manually, official APIs) and record provenance per row.
  - **Database rights:** the EU sui generis database right (Directive 96/9/EC, https://eur-lex.europa.eu/eli/dir/1996/9/oj) and the UK equivalent (SI 1997/3032, https://www.legislation.gov.uk/uksi/1997/3032/contents/made) bar extracting or re-using a *substantial part* of someone else's database. In the US, facts are not copyrightable (*Feist v. Rural*, https://www.law.cornell.edu/supremecourt/text/499/340), but site contracts and ToS still bind.
  - **Privacy:** include **no personal data**: no named owners, personal emails or phone numbers. Business contact data about identifiable people is personal data under the GDPR (lawful-basis rules: https://gdpr-info.eu/art-6-gdpr/) and UK PECR/ICO direct-marketing rules (https://ico.org.uk/for-organisations/direct-marketing-and-privacy-and-electronic-communications/).
- **Time to first sale:** 1 to 3 months.
- **P(zero sales in 90 days):** 60 to 80% without an audience (estimate).
- **Verdict:** **park**. Reconsider only as a by-product of target-list work (F3), for example an aggregated, company-level industry map after 3 or more searchers have asked for the same niche, sold through SearchFunder or LinkedIn rather than Gumroad Discover.

## F2. Procurement/tender datasets — REJECT as a dataset

- **Incumbent prices on Datarade:**
  - Datlab EU procurement data "starts at €3,000 / purchase".
  - Another Datlab product "$20,000 / purchase", with free samples, 10+ years of history and "2+ Million Public Tenders & Contracts".
  - Sources: https://datarade.ai/data-categories/procurement-data/datasets and https://datarade.ai/data-products/datlab-eu-b2g-procurement-data-market-research-analysis-datlab
- **Free substitutes:** OpenTender and OCDS publications (for example EU Institutions, https://data.open-contracting.org/en/publication/94), TED, SAM.gov.
- **Apify tender/procurement scrapers (users total / last 30 days):**
  - EU TED: 72/21 and 55/12
  - Bonfire: 62/24
  - Singapore GeBIZ: 50/25
  - SLED bids: 31/10
  - Saudi Etimad: 8–22
  - These are small user counts across 8+ competing Actors (https://apify.com/foxlabs/ted-tenders).
- **Gumroad gov-contracting playbooks** show modest sales: "Hit Submit Full Bundle" $349, 11 sales (https://justhitsubmit.gumroad.com/l/bundle); "Hit Submit" playbook $249, 0 sales displayed.
- **Platform barriers:**
  - Datarade needs a provider application and enterprise-style licensing; its commission is unverified (a 30% figure appears only in third-party pages).
  - AWS Data Exchange requires a support organisation, an update process, tax/VAT registration and a US bank account (https://docs.aws.amazon.com/data-exchange/latest/userguide/provider-getting-started.html).
- **Legal:**
  - Public procurement notices are generally reusable public-sector information.
  - Strip named contact persons, emails and phone numbers, which are personal data.
  - Respect each portal's API and fair-use terms.
- **Time to first sale:** 3 to 6+ months on data marketplaces.
- **P(zero sales in 6 months):** above 85% (estimate).
- **Verdict:** **reject** as a dataset. A narrow "weekly tender digest + bid/no-bid brief" for one sector/region is a *monitoring service* variant of catalogue item 3. Test it only if a buyer asks for it.

## F3. Acquisition-target datasets — PURSUE as a custom target-list service (not as a resold dataset)

**Demand and price evidence**

| Evidence | Figure | Source |
|---|---|---|
| Privsource buy-side target lists | $299/mo (5,000 credits) or **$199 per list** | https://www.privsource.com/pricing |
| Searcher quote on SearchFunder | "**$500 for a regional list** based on my criteria" + $500 per owner meeting | https://searchfunder.com/post/freelancer-for-offmarket-deal-sourcing |
| Searcher lead-gen vendor | "starting at $350/month"; "most firms will charge at least $2,000 a month" | https://searchfunder.com/post/source-off-market-deals-with-lead-gen-services |
| Caprae Capital | $925/month cold-call package; $950 kickoff package | https://www.newswire.com/news/caprae-capital-launches-925-month-cold-call-package-to-supercharge-22564122 |
| DIY sourcing tools | $59–120/month; Grata, SourceScrub, Inven and PitchBook on quote | https://www.papermark.com/blog/search-fund-tools |
| Apify BizBuySell scrapers | 699 / 238 / 202 / 179 total users; BizQuest 151; BusinessesForSale 171 | https://apify.com/acquistion-automation/bizbuysell-scraper |
| SearchFunder reach | ">80% of those involved in searchfunds maintain a Searchfunder account" | https://www.searchfunder.com/ |

**Read-through**
- There is established purchasing behaviour (searchers pay per list or per month) and an identifiable channel (SearchFunder, Upwork, LinkedIn).
- The buyers want lists matched to *their* buy box (industry, geography, size proxies, ownership signals). That favours a per-order deliverable over a static dataset.

**Legal limits (decisive here)**
- **No personal data.** Do not include owner names, personal emails or mobile numbers. Many SMB owners are identifiable individuals, so GDPR/UK GDPR and PECR apply, and US anti-spam rules apply to the buyer's outreach.
- **Company-level fields only:** legal name, website, location, NAICS/SIC, public size proxies, registration status, licence numbers, and public review counts recorded manually with a source URL.
- **No scraping of portals whose terms forbid it:** BizBuySell, LinkedIn, Google Maps, Etsy and similar. No bulk re-use of a third-party database (EU/UK database right).
- **Prefer open registers and official APIs:** state Secretary of State registers, UK Companies House, SEC EDGAR (fair-access rules), and licensing-board lists. Check each source's terms.
- **Deliver as research,** with a provenance column and confidence flags. Do not deliver as a "leads list" for spam.

**Fit and economics**
- **Price:** $199 to $499 per custom list of 50 to 150 company-level targets with fit scoring, plus an optional 2 to 4 page industry brief. A monthly refresh at $199 to $299 maps to catalogue items 3 and 4.
- **Personal time:** 1 to 2.5 hours per order for scoping, spot-checks and delivery.
- **Time to first sale:** estimate 2 to 6 weeks via Upwork proposals or SearchFunder posts.
- **P(zero sales in 90 days):** about 35 to 55% (estimate). That is far better than any off-the-shelf product here.

**Verdict:** **pursue**, as a **service** inside catalogue item 4, sold through Upwork, SearchFunder and LinkedIn. **Reject** building or reselling a standing acquisition-target database.

## F4. Investor, lead and contact email databases — REJECT

- **Gumroad examples:**
  - "Comprehensive Global Startup Investor Database – 6000+ investors", £100, 8 ratings (https://jonnyplein.gumroad.com/l/Investordatabase)
  - "16,500+ investor emails database", £50, 1 rating (https://athenaventures.gumroad.com/l/investor-list-16k)
  - "Top 1000 Active Angel Investors and VC List", $50, 8 sales (https://ineerajkroy.gumroad.com/l/most-active-angel-investors-for-startups)
  - "1.8 Million Premium USA Leads", $199 (https://estoreera.gumroad.com/l/USApremiumleads)
  - "Investor Black Book", $1,497, 0 ratings (https://datanerd.gumroad.com/l/InvestorBlackBook)
- **Policy:** Gumroad explicitly prohibits "bulk marketing tools which includes email lists" and "mailing lists" (https://gumroad.com/prohibited). AWS Data Exchange bars data identifying a person unless it is Publicly Available Information (https://docs.aws.amazon.com/data-exchange/latest/userguide/publishing-guidelines.html).
- **Verdict:** **reject**. It involves personal data, breaches platform rules and carries regulatory risk, and demand is weak anyway (single-digit sales).

## F5. Scraped business-for-sale listings, or SEC/financial-statement datasets — REJECT

- **Business-for-sale listings:** the BizBuySell data appetite is real (Apify actors with 699 users), but supplying it means scraping a portal and re-using its database. That is a ToS and database-rights risk, and 8+ actors already compete.
- **SEC data:** EDGAR is free. Apify already lists SEC actors (startup-funding tracker 210 users, EDGAR scraper 86).
- **Verdict:** **reject**. If a client needs public-filing analysis, sell the *analysis* (catalogue item 5), not the data.

---

## Cross-cutting facts for any digital product

| Storefront | Fee | Payout | Policy notes |
|---|---|---|---|
| Gumroad | 10% + $0.50 direct; **30%** via Discover; merchant of record (tax handled) | Weekly (Friday), at least a 7-day hold, **$100 minimum payout** | Prohibits consulting firms, billing for services, email/mailing lists, and AI services fulfilled off-Gumroad. Sources: https://gumroad.com/pricing, https://gumroad.com/prohibited, https://gumroad.com/help/article/13-getting-paid |
| Etsy | Set-up fee + $0.20 per listing per 4 months + 6.5% transaction + payment processing (+ Offsite Ads if triggered) | Weekly Monday by default for new sellers | Must disclose AI use. Bans bot-generated content, AI-generated functional instructions and AI prompt bundles. Sources: https://help.etsy.com/hc/en-us/articles/115014483627, https://help.etsy.com/hc/en-us/articles/360024112614-What-Can-I-Sell-on-Etsy |
| Lemon Squeezy | 5% + $0.50, merchant of record | — | No traffic of its own. Source: https://www.lemonsqueezy.com/pricing |
| Payhip | 5% free plan / 2% at $29/mo / 0% at $99/mo, plus PayPal/Stripe fees | "Immediately" | No traffic of its own. Source: https://payhip.com/pricing |
| Notion Marketplace | — | Biweekly, $20 minimum, 14-day hold | Native selling needs waitlist approval, which "may take a few months". Source: https://www.notion.com/help/selling-on-marketplace |

### Probability-of-zero-sales summary (judgment estimates, no audience, single listing)

| Idea | Horizon | P(zero sales) |
|---|---|---|
| E1 niche financial models | 90 days | 50–70% |
| E2 KPI dashboards | 90 days | 60–80% |
| E3 competitor/market kits | 90 days | 70–85% |
| E4 off-the-shelf industry reports | 90 days | >80% |
| E5 M&A templates | 90 days | 75–90% |
| F1 B2B directories | 90 days | 60–80% |
| F2 procurement datasets | 6 months | >85% |
| F3 custom target-list service | 90 days | 35–55% |
| F4 contact lists | — | n/a (rejected on legal grounds) |

**What these estimates rest on:**
- The newest-listing samples: 44–83% of paid listings with zero ratings.
- Displayed sales counts, which are mostly in single digits for new niche listings.
- The fact that the successes in every tag belong to sellers with an existing audience or a long track record.
