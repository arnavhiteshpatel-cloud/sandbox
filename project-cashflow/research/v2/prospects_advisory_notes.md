# White-label prospects: professional-services and M&A side (Workstream 2b)

Checked 2026-11-28. Data file: `prospects_advisory.jsonl` (56 organisations, one JSON object per line, sorted by fit score).

- **Fit scores:** two at 5, six at 4, thirteen at 3, twenty-one at 2, fourteen at 1.
- **Outreach drafts:** 15, each of 120 words or fewer.
- **Public contact:** 19 records have a contact channel copied as published. The rest are `null`, or name only a web form or booking link.
- **Overlap with earlier work:** none with `../raw/agencies.jsonl`, which covered digital/dev agencies only.
- **No contact made:** nothing was contacted, applied to, signed up for or commented on.

## Method

1. **Sources, strongest evidence first.**
   - **OnlineJobs.ph search** (public, server-rendered). I ran 25 keyword searches, which returned 574 postings. I kept 2026 postings in relevant categories and fetched about 45 job pages individually. This was the most productive source: small US, UK and AU firms hiring contract or offshore help for CIM support, target lists, grant research and supplier research. Most name the company in the description.
   - **Searchfunder public post pages.** I fetched about 40. Job listings show firm name, relative date ("7mos ago"), applicant count and expiry. Poster identity is often redacted, and some pages render only for members. Four names that appeared only in search snippets (Caprae Capital, Arlington Peak Partners, NovaSpark Holdings, Emanate) were dropped because I could not confirm which URL belonged to which firm.
   - **Employer and job-board pages:** Built In (Woodbridge), Handshake share previews (BrainWaves, Summit Procurement), careers-page.com (Wilkinson), Workable (Euromonitor), Qwoted (Boss Group), and company homepages and pricing pages (Think and Ink, Creop, Praxis Rock, Deal Memo, IBBA Supplier Directory).
   - **Reddit and HN.** Checked through Arctic Shift and the Algolia API. They gave almost no named organisations in these segments: Reddit posters are anonymous, and HN hiring threads are tech-only.
2. **Budget used:** 17 WebSearch calls (limit 25) and about 10 WebFetch calls. Everything else was direct `curl` fetches. Raw downloads are in the scratchpad, not the project.
3. **Confidence labels** in `evidence_confidence`:
   - `verified-live`: page fetched and still open.
   - `fetched`/`verified`: page fetched, but expired, or open status unknown.
   - `indexed`: seen only in search-engine summaries. These quotes are marked "search-engine summary/snippet" and are not verbatim page text.
4. **Excluded:**
   - Anonymous posters. The best of them are listed below as unnamed leads.
   - AI-training recruiters posing as "equity research" gigs (careers-page.com/24-mag listings at $115-300/hr).
   - Talent benches (Project Blackbook) and staffing agencies.
   - End-client nonprofits hiring their own grant writers (about 25 on OnlineJobs). They are direct clients, not white-label buyers.
   - Sutton Place Strategies. Its "$12-25k/month" figure came from a search summary and was not on the fetched page.
5. **Estimates.** Recurring USD/month figures are my estimates from posted pay and scope, not quotes from the firms.

## Evidence-class counts (56 records)

| Class | Count | Notes |
|---|---|---|
| open-paid-assignment | 0 | Nothing open that could be taken as a fixed deliverable today without claiming experience the owner lacks. |
| explicit-contractor-hiring | 29 | Includes offshore contractor hires at $4-12/hr. These prove outsourcing behaviour but set a low price anchor. |
| explicit-outsourcing-requirement | 0 named | The only clear one is an anonymous Toronto boutique asking for outside CIM consultants (see unnamed leads). |
| established-purchasing-behavior | 0 | Vendor sites show brokers buy CIM packages, but no named buyers are visible (Deal Memo testimonials are anonymous). |
| existing-budget | 7 | Full-time in-house hires for the same work: Woodbridge, Morgan & Westfield, Benchmark, Stambaugh Ness, Summit Procurement, Lee & Associates Houston, Mohr Partners. |
| credible-prospect | 15 | Mostly searchers recruiting unpaid or success-fee-only interns: the need is clear, a cash budget is not. |
| speculative-target | 5 | Competitors or platforms that might subcontract overflow (Praxis Rock, Nodior, Deal Memo, Clearly Acquired) and Bay City Property Group. |

By segment: m&a-advisor 15, search-fund 11, grant-consulting 8, business-broker 7, consulting 5, procurement 4, cre 4, market-research 2, investment-research 0.

## Do business brokers outsource CIM writing?

**Yes, at the main-street level, but CIM writing is priced as a commodity. Mid-market firms keep it in-house.**

- **Deal Memo** markets "white-labeled CBRs and CIMs delivered in 72 hours" to main-street brokers (fetched). It also places offshore analysts at "$750 + Salary / month" (fetched). Its CIM pack is indexed at "$1250 + Fees" per CIM; that pricing tab did not render when fetched.
- **Boss Group International** (self-described business brokerage) hired contract CIM writers to turn seller discovery interviews into 1,500-2,500-word CIMs at **$18-22/hr** (Qwoted, 2024-02-21). At that rate a CIM costs roughly $50-150 in labour.
- **OnlineJobs.ph (2026), anonymous brokers:**
  - A broker hired a VA for **$600/month at 30 hrs/week**, with duties including "CIM Generation: Assist in populating presentation templates, blind teasers, and Confidential Information Memorandums" (2026-07-23).
  - A NJ/NY franchise brokerage hired at **$7/hr** to "Format and distribute CIMs" and says it uses "AI-powered research tools" (2026-03-03).
  - A NZ brokerage hired an EA at **$10-14/hr** who will prepare "marketing material" (2026-08-22).
- **Web Acquisition**: indexed flat fee of **$1,500 per CIM**, aimed at online-business sellers. The page is behind a bot check.
- **IBBA Supplier Directory**: brokers buy CIM software (CIM-PRO; BizProValue "SaaS application for BOV and CIM"), pay-as-you-go CIM/CBR help (Admin Success, indexed) and per-project marketing (BBMS Media, indexed).
- **Searchfunder:**
  - A boutique lower-middle-market advisory firm asked for "independent consultants who have experience preparing high-quality transaction materials, including Confidential Information Memorandums (CIMs), teasers" and asked applicants for "Pricing (project-based or hourly)" (about 2026-06; 309 views, 12 comments; anonymous).
  - A separate post by ex-bankers planning a "software + service" CIM shop shows the space is getting crowded.
- **Mid-market firms keep it in-house:**
  - Woodbridge International was hiring a remote full-time Business Writer for CIMs and teasers (posted 2026-11-16).
  - Benchmark International analysts prepare CIMs (indexed).
  - Morgan & Westfield's remote project managers "prepare documents ... conduct research".

**Implication:** a $450-650 CIM first draft is above the main-street norm of $150-1,500 per package, which is often offshore labour at $600/month. The better wedge is non-confidential components: industry and market sections, buyer universes, and listing teasers. These also avoid most of the conflict problem described below.

## Published prices

### CIM / sell-side materials

| Source | Price | Confidence |
|---|---|---|
| Deal Memo white-label CIM | $1,250 + fees per CIM | indexed |
| Deal Memo offshore analyst | $750 + salary / month | fetched |
| Web Acquisition CIM | $1,500 flat | indexed |
| Freelance CIM writer (Boss Group) | $18-22/hr, 1,500-2,500 words | fetched, 2024 |
| Broker VA incl. CIM templating | $600/month, 30 hrs/wk | fetched, 2026 |
| Creop (commercial real estate offering memorandums, BOVs, flyers) | $89/month or $72/month annual, "Unlimited Offering Memorandums", with AI location summaries | fetched |

The Creop line is CRE-specific: software makes offering-memorandum production nearly free.

### Deal sourcing / target lists

| Source | Price / terms | Confidence |
|---|---|---|
| Praxis Rock fee survey: retained | $5,000-25,000/month | fetched (vendor blog, 2026-03-29) |
| Praxis Rock: hybrid | $3,000-8,000/month + 0.5-2% success fee | fetched |
| Praxis Rock: buy-side advisors | $5,000-15,000/month retainers + 1-5% success fees | fetched |
| Searcher preference (Searchfunder thread, 28 comments) | Success-only "2-3% EV"; "milestone-based payments ... per qualified meeting" | fetched |
| Strategic Finds | Retainer optional, "up to 50% is credited back against any success fee" | fetched |
| Intern labour | Unpaid plus finder's fee; "$10,000 cash bonus paid at close" (Paradosi); "$20-$50k" per closed deal (TLC) | fetched |
| Offshore full-time | Guidesource $500-700/month; Concordia research analyst $750/month; Regalis deal analyst $1,300-1,500/month; Profitability Partners M&A/FP&A $2,500/month | fetched |
| Nodior | Sample-first: "one sub-vertical in one metro, 10 to 20 companies"; no price published | fetched |

Takeaway: professional sourcing firms charge thousands per month, but searchers resist retainers and use free interns. Price small fixed-scope research ($150-450). Sell to the firms that resell sourcing (Guidesource, Evercap, DealsX) rather than to individual searchers.

### Grant prospect research

| Source | Price | Confidence |
|---|---|---|
| Think and Ink, client pricing: "Strategy and Grant Research" | $3,500/month average ($42k/yr) | fetched via WebFetch |
| Think and Ink: Grant Writing / Full engagement | $5,500/month / $9,500/month | fetched via WebFetch |
| Think and Ink: assessment / mock review | E.P.I.C. Assessment $1,750; Mock Review $999-5,225 | fetched via WebFetch |
| Upwork grant prospect research gig | $250 / $450 / $600 tiers, 3-7 days | indexed |
| BrainWaves Consulting contractor | $1,600/month for ~32 hrs (≈$50/hr) | fetched |
| The Wilkinson Firm | $75-150/hr, or 5-10% contingency | fetched |
| Think and Ink 1099 consultants | $50-100/hr | indexed |
| AM Crawford 1099 writers | $55-85/hr | indexed |
| Pinnacle Consulting Group | $35-45/hr | indexed |
| Offshore grant researcher/writer (20+ OnlineJobs posts, 2026) | $2-11/hr; $250-600/month | fetched |
| Databases | Candid/GuideStar paid plans from $219.99/month; iWave $4,150/yr | indexed (2026 comparison article) |

Takeaway: grant consultancies resell research at roughly $3,500/month and pay US contractors $35-150/hr. A $300 prospect scan is cheap for them, so this is the best-priced segment found.

### Consulting / market-research outsourcing

| Source | Price | Confidence |
|---|---|---|
| Prosen Center (boutique consultancy) contractor | $40-50/hr, 5-10 hrs/wk | indexed |
| Roman (expert network) analysts | "Paid hourly/weekly", ~15 hrs/wk | fetched, 2025 |
| Fiverr guide: market researchers | $40-300/hr; projects average $73-352 | indexed |
| Upwork market research analysts | $25-70/hr | indexed |
| Flatworld Solutions (offshore KPO) | from $14/hr | indexed |
| CleverX (vendor): independent practitioners | $800-3,000/day | indexed |
| CleverX (vendor): boutique blended rate | $1,200-2,500/day | indexed |
| Euromonitor freelance analysts | Project-based; rate not shown | fetched |

## Confidentiality and conflict-of-interest issues

1. **Sell-side broker and M&A work vs. the owner's own acquisition initiative. This is the main conflict.**
   - CIM drafting, CBRs, teasers and data-room summaries expose confidential seller financials and identities.
   - An active buyer who sees them risks breaching broker and seller NDAs, which usually restrict use to "evaluating a transaction" or to the engagement.
   - It also risks being seen as front-running or self-dealing, and losing broker trust as a future deal source.
   - Records flagged HIGH: Woodbridge, Morgan & Westfield, Benchmark, Stambaugh Ness, First Choice Business Brokers, Boss Group, Admin Success, Deal Memo, CT Acquisitions, Profitability Partners. Home services is a classic acquisition-entrepreneur target, so Profitability Partners is the sharpest conflict.
   - **Mitigation:**
     - Disclose the initiative in writing before any engagement.
     - Keep a written exclusion list of the owner's target sectors and geographies, and decline any engagement in them.
     - Never bid on, approach or use information about any company seen through client work.
     - Prefer non-confidential components (industry sections, buyer universes from public data).
     - Keep the research business in a separate entity.
     - If the acquisition search is active in a sector, do not do sell-side work there at all.
2. **Buy-side work for competing buyers** (searchers, independent sponsors, deal-origination firms).
   - Building target lists for other buyers in the owner's niches creates a two-way leak risk: the owner could be tempted to use the client's thesis, or the client could later compete for a target the owner found.
   - Records flagged: Paradosi, Jaan, Bazaar, Gardner, Fifty, de Laurent, Regalis, Strategic Finds, DealsX, Evercap, Guidesource, Route Two.
   - Same mitigation: written sector carve-outs, and decline any overlap. The two outreach drafts sent to competing buyers (Paradosi, Strategic Finds) already disclose "separate acquisition interests"; the owner should confirm he is comfortable saying this.
3. **AI processing of client data.**
   - Many NDAs forbid sharing with third parties; an AI provider can count as one.
   - Get explicit written consent to AI-assisted processing.
   - On a consumer Claude plan, check the privacy and model-training setting before uploading client material.
   - Anonymise company names where possible, keep files out of shared chats, delete working copies after delivery, and state the retention policy in the engagement letter.
4. **Regulatory limits.**
   - **No valuation opinions** (CVA/ABV territory). Profitability Partners and the anonymous valuation gig ask for valuations: decline that part.
   - **No investment recommendations** for newsletter or investment-research buyers.
   - **No success fees or finder's fees on transactions.** Transaction-based pay can bring broker-dealer, M&A-broker or state business-broker licensing questions. Bill flat research fees only.
5. **Grant ethics.** Grant-profession ethics codes (e.g. the Grant Professionals Association) reject commission or contingency pay. The Wilkinson Firm offers 5-10% contingency: take the hourly or fixed option only. Many "small-business grants" are loans or scams, so verify against the official funder.
6. **Personal data.**
   - UK director and owner data (Think Acquisition, Guidesource) falls under UK GDPR. Use registry-published data only and document the lawful basis with the client.
   - US owner phone numbers or emails in target lists can trigger client-side TCPA/CAN-SPAM issues. The deliverable should say the client is responsible for outreach compliance.
7. **Honesty.** Drafts say "new provider, no clients yet, AI-assisted and checked by a person". Never present AI-drafted market figures without sources. Every row and claim gets a citation.

**Recommended lane** while the acquisition initiative is active:
- Lead with grant consulting (BrainWaves, Think and Ink, Wilkinson, Prestige).
- Add vertical M&A firms outside the owner's sectors (ExitPath for law firms, Think Acquisition for UK property management, Guidesource for UK healthcare and business services).
- Add buy-side list vendors in non-overlapping niches.
- Only take US main-street sell-side work after writing the exclusion list.

## Top 10 with reasoning

1. **Guidesource (UK; fit 5).**
   - Its product is market mapping and target universes for M&A advisers and acquirers, and it already pays contractors offshore (OnlineJobs, 2026-10-16).
   - A white-label "target universe" fits our deliverables exactly, and every new client mandate brings recurring work.
   - Published email. Low overlap with a US search.
2. **BrainWaves Consulting (fit 5).**
   - Pays a US contractor $1,600/month for prospect research, solicitation summaries and competitor-landscape research, and the post explicitly allows AI tools.
   - The highest-value research-only budget found.
   - Weakness: no public contact beyond Handshake, and the website is unverified.
3. **Think and Ink Grant Consulting (fit 4).**
   - Publishes client pricing of "$3,500/mo average" for strategy and grant research and hires 1099 consultants at $50-100/hr (indexed). That margin makes fixed-price research scans attractive.
   - Contact form and booking link are published.
4. **Think Acquisition (UK; fit 4).**
   - Director-led niche brokerage; its current post (2026-11-19) starts owner outreach campaigns, which need segmented lists built from Companies House.
   - Narrow, repeatable public-data work, a published email, and almost no sector overlap.
5. **ExitPath Partners (fit 4).**
   - Single-vertical (law firm) M&A advisory, hiring offshore operations support (2026-09-04).
   - Acquirer lists by practice area and state are standardisable from public bar and firm data.
   - Published email and low conflict.
6. **The Wilkinson Firm (fit 4).**
   - A live 1099 post (fetched 2026-11-28) wants a federal and foundation grant pipeline and pays $75-150/hr on the hourly option. Founder-CEO reads applications; email published.
   - It is a one-firm end client, so recurring value is limited. Avoid the contingency option.
7. **Profitability Partners (fit 4).**
   - Pays $2,500/month for M&A support, including "CIM/board-ready exhibits", for home-services exits (2026-11-22). Buyer universes of PE platforms are a clean add-on.
   - Ranked lower than its fit because **conflict risk is HIGH** if the owner targets home services.
8. **Route Two Partners (fit 4).**
   - Owner-run water and wastewater roll-up recruiting a sourcing analyst; founder email published.
   - State licence- and permit-based target lists are a specific, repeatable deliverable.
   - Conflict only if the owner's initiative is in utilities.
9. **Concordia (fit 3; drafted).**
   - Pays offshore for "targeted lists of companies and investors ... on each mandate" (2026-05-17), which is our deliverable 4 verbatim.
   - Held back by having no verified website or contact.
10. **Evercap Advisors (fit 3).**
    - Buy-side origination is its core ("40+ premium databases to build comprehensive target lists"), so list enrichment and thesis briefs are a natural overflow buy.
    - Published email, but no evidence it outsources today.

Woodbridge International was close to the top 10. It shows the clearest current CIM budget (a full-time writer posted 2026-11-16) but is mid-size, staffs in-house, and has sell-side conflict. Its draft offers only non-confidential industry sections.

## Unnamed high-signal leads (not counted; real posts, poster not identifiable)

- **Boutique lower-middle-market M&A advisory firm, Toronto** (Searchfunder, "Can Anyone Recommend a Consultant for Producing High Quality CIMs?", about 2026-06). Explicit outsourcing requirement for CIMs and teasers; asks for project or hourly pricing. Reachable only by replying on Searchfunder from the owner's own account.
- **US financial-services firm serving small businesses** (OnlineJobs 1726541, 2026-09-09; $500 gig, 10 hrs/wk). Wants "Industry research: what revenue and EBITDA/SDE multiples apply ... Market research at three levels" and provides paid research platforms. Fits the industry-research part; decline the valuation part.
- **Business broker VA**, $600/month with CIM templating (OnlineJobs 1695246). **NJ/NY franchise brokerage**, $7/hr, uses AI research tools (1591984). **NZ brokerage**, $10-14/hr (1714576).
- **LA performance-marketing agency** (15 staff, founded 2011): market-research analyst at $1,000-1,500/month building a six-part "research pack for every client" (OnlineJobs 1760155). This is an agency, which overlaps workstream 1.
- **Independent sponsor** seeking "a Professional Grade CIM, Financial Model, and a Data work book" (Searchfunder, about 2025-11).

## Gaps and caveats

- **Investment research and newsletters: 0 qualifying prospects.**
  - Searches surfaced AI-training recruiters (24-mag listings at $115-300/hr) and large research houses (CFRA).
  - No newsletter publisher was found publicly buying contract research.
  - Compliance risk (no recommendations) also makes this a low priority.
- **CRE and market research are thin.**
  - Brokerages staff research in-house, and offering-memorandum production is commoditised by $89/month software.
  - Euromonitor wants in-country analysts.
- **Dates and status.** Many Searchfunder and job posts are expired. Their relative dates are converted to approximate months as of 2026-11-28. Treat them as proof of recurring behaviour, not open orders.
- **Low price anchors.** Most OnlineJobs buyers anchor on $4-12/hr offshore labour. Expect strong price resistance outside grant consulting and the sourcing resellers. Position on fixed scope, 3-5 day turnaround, citations and checking by a person, not on hours.
- **Economics.** A realistic first goal is 2-3 recurring buyers at $300-600/month (for example a grant consultancy, Guidesource or Think Acquisition, and one vertical M&A firm). That gives about $900-1,500/month for roughly 2-4 personal QA and communication hours per client per month, which meets the $600-1,000 target if pilots convert.
