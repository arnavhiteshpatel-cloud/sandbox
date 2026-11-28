# Workstream 2a: marketing-side agency prospects for research deliverables

Checked: 2026-11-28. Data file: `prospects_marketing.jsonl` (68 organisations, one JSON object per line, sorted by fit score).
None of the 68 duplicate the 26 organisations in `../raw/agencies.jsonl`. Digital Reach Agency also appears in `opportunity_database.csv`, but only for its HubSpot contract role.

Research only. Nothing was contacted, applied to or signed up for. The 15 outreach drafts are text only.

## Method

1. **Sources** (15 WebSearch calls, 3 of them in extended mode; everything else was a direct fetch):
   - Public ATS APIs and pages:
     - Workable job search (jobs.workable.com), about 25 queries for freelance or contract strategist, researcher and analyst roles.
     - Greenhouse, Lever and Ashby board APIs, probed for about 45 agencies (e.g. Walker Sands, Siege Media, WebFX, Seer, Superside, Zambezi).
     - Built In.
   - A scripted site sweep of about 100 agency websites (homepage plus up to 8 linked pages on services, case studies, careers, pricing, contact and about). It grepped for competitor or market research, freelance, white-label, contact emails and size statements. Every quote in the JSONL comes from this fetched text, a fetched job posting, or (where marked) a search snippet.
   - Vendor pricing pages fetched directly: Elevated Signal, ReportLoom, Competely, Competitors App, Panoramata, RivalSense, Drive Research.
2. **Contacts** are copied exactly as published, with the page URL.
   - Where only a form exists, the record says "Contact form" and gives its URL.
   - Where nothing was found, `public_contact` is null.
   - Several sites list named staff emails (Clarity, Weidert, Marketing Maven). Those records point to the contact page instead of picking a person.
3. **Size.** Size hints are only given where the site states a size (e.g. Omniscient "+30 people across 10 countries", Sagefrog "40+ team members", Conversion.com "over 100 specialists"). Everything else says "Not checked" or "Not published". I did not estimate headcounts.
4. **Pilot prices and recurring ranges** are my own proposals, sized against the price evidence below. They are not quotes from the agencies.
5. **Blocked or excluded:**
   - Directories blocked: Clutch, DesignRush, GoodFirms and Sortlist returned 403.
   - LinkedIn job search was refused by the permission classifier, so I didn't use it.
   - Vendasta customer stories returned 429.
   - Workable rate-limits bursts.
   - Reddit white-label threads (r/DigitalMarketing, r/SEO) are anonymous, so they were not used as prospects.
   - Excluded as not agencies: KittySpout and Primal Storm (DTC brands), Hire Digital (talent marketplace), Euromonitor (research firm).
   - Inflow excluded: its careers page says "Inflow is not hiring contractors".
   - Elevated Signal and ALM Corp are treated as competitors, not prospects.

## Evidence-class counts (68)

| Class | Count | Who |
|---|---|---|
| open-paid-assignment | 0 | No agency posted a specific open, paid research assignment. |
| explicit-contractor-hiring | 14 | **Research or insight specific (7):** Bellweather, Taylor, Elevate Healthcare, Maker Lab, MSQ DX, CNC Agency, We Are Social.<br>**Contract or freelance, but not for research (7):** Tavern, Digital Reach, Siege Media, Raindrop (indexed), Superside, WebFX, Seer. |
| explicit-outsourcing-requirement | 0 | None found. |
| established-purchasing-behavior | 3 | Ten Speed (contractor network staffs client work), Grizzle (freelance writers plus white-label for agencies), Intergrowth (freelance team; no openings now). |
| existing-budget | 0 | Separately: published freelance rates for this work exist (Bellweather $75–100/hr, Taylor $25–150/hr). Those are recorded under contractor hiring. |
| credible-prospect | 42 | These sell competitor or market research to their own clients, or run white-label programs (Hinge, Overthink, Zen Media, Omniscient, Re:signal, Eskenzi, Lean Labs, Rock The Rankings, etc.). |
| speculative-target | 9 | Profile fits, but there is no direct evidence (e.g. Sagefrog, Weidert, Belkins, Leadium, Drive Research). |

Fit scores: one at 5, eleven at 4, 28 at 3, 26 at 2, and two at 1.

**Caution.** "credible-prospect" means the agency already sells this kind of research, so buying production could pay for it. It is not evidence that the agency buys outside research today.

## Published prices: what agencies pay for outsourced or white-label research

| Source | Price | Notes / confidence |
|---|---|---|
| Elevated Signal, white-label for agencies ([page](https://elevated-signal.pages.dev/agencies/marketing-agencies/)) | Wholesale per client per month: "Core $2,000, Plus $2,750 and Strategic $4,500", plus a one-time setup of $1,000 / $1,000 / $1,500 | Fetched. First report in 5 business days, rush 3. "You set your own markup". Calls itself "AI + Human". |
| Elevated Signal, direct ([elevatedsignal.com](https://elevatedsignal.com/)) | "A quick competitive scan starts around $1,000, a Standard report runs $4,500 to $7,500" | Fetched. |
| Vantage Research Co | "$299 per report", 15–20 pages, 48 h, white-label, wholesale volume discounts | Search snippet only. The site returned 404 when fetched. |
| Unnamed white-label vendor | "$300–$800 per report"; retainer "$2,000/month per client"; "agencies typically bill 3-5x our cost" | Search snippet only. |
| Vendor estimate of in-house cost | A 20–40 page competitive deck costs about $4,000–10,000 at fully loaded rates | Search snippet. This is the vendor's own claim. |
| pressrelations "pitchsupport for agencies" | "per pitch analysis fee of 890,00 Euro", no contract term | Search snippet. The fetched page didn't show it. |
| Drive Research, ALM Corp | Both sell white-label market research to agencies; no price published | Fetched (Drive) / snippet (ALM). |
| Bellweather freelance strategist | $75–100/hr, including desk research (competitive scans) | Fetched. |
| Taylor freelance roster (incl. data/insights) | $25–150/hr | Fetched. |
| Onward Search freelance B2B brand strategist | $70–75/hr | Search snippet. |
| ZipRecruiter "freelance competitive intelligence" | $60–155/hr | Search snippet. |
| Fiverr market research / Upwork analysts | From $150 per project / about $40/hr | Search snippet. |
| Topseolinks competitor analysis | $299 one-time for 1 competitor, $599 for 3, $299/mo for tracking | Search snippet. |

**What agencies resell research and reporting for** (shows their markup room):
- WebFX: custom reporting at "$250 / month" (Advanced) and "$500 / month" (Premium). Snippet.
- Rock The Rankings: plans from $5,500/mo that include "Competitor analysis and monitoring". Fetched.
- Kuno: retainers of $8,500–15,500/mo that include competitor analysis. Fetched.
- Sagefrog: retainers from $4,950/mo. Fetched.
- Omniscient: engagements from $120,000/yr. Fetched.
- NoGood: average retainer above $20,000/mo. Fetched.

**Pitch economics** (snippets only):
- The 4A's/ANA study says agencies spend an average of $204,461 per pitch (lbbonline).
- adpulp says 70% of marketers expect primary research in agency pitches.

## AI-native competitors selling automated competitor research

| Product | Price | Relevance |
|---|---|---|
| ReportLoom ([page](https://www.reportloom.com/reports/competitive-intelligence)) | "$349" one-time for 5 competitor deep-dives; $499 with a battlecard (snippet) | The closest substitute: same scope and price as our pack, and the page shows "Real output from the pipeline". |
| Competely ([pricing](https://competely.ai/pricing)) | $39 / $59 / $99 per month, plus $20/mo per extra user | Explicit "Agencies and Consultants" use case: clients can be added as brief recipients. Full analysis takes 15–45 min. Briefs come weekly or every two weeks. |
| Competitors App ([pricing](https://competitors.app/pricing)) | $14 per competitor per month; $19.90 for the tier with "White label reports & Data export" | Automated monitoring with white-label reports. |
| Panoramata | From $99/mo | Ad and CRM tracking; includes an MCP for Claude or ChatGPT. |
| RivalSense | No price shown | AI weekly competitor digest from 80+ sources. |
| MyIntelBrief | $299/mo and $499/mo tiers | Snippet. Packages competitor monitoring for consultants to resell as a retainer. |
| Rivalis (lovable.app) | "Fixed fee from A$299" | Snippet. |
| Analyze AI; Kompyte; SpyFu / Owler Pro; SE Ranking; AgencyAnalytics | Analyze AI $99–125/mo; Kompyte "$1,495+/mo floor"; SpyFu / Owler Pro $39/mo; SE Ranking white-label add-on from $69/mo; AgencyAnalytics $20/client/mo | All from snippets or comparison pages. |

Prospects that already automate in-house:
- Embarque: "AI analyses your site, competitors and every question buyers ask".
- Speero: "Reading a whole category's public material with an AI model".
- SimpleTiger: "proprietary onboarding intelligence ... competitive research tools".

**Implications:**
- Automated tools set a floor of about $40–100/month for raw monitoring.
- One-off AI reports sit at about $300–350.
- Human-led vendors start at about $1,000 per scan, or $2,000+ per client per month wholesale.
- A $149–349 human-checked pack is priced between the two. It has to win on agency-specific framing (pitch-ready, white-label, sourced, verified) and turnaround, not on data volume.
- Because a $39/mo tool can do basic monitoring, monthly monitoring should be sold as a curated, client-ready brief at $199–299 per client, not as raw alerts.

## Top 10, with reasoning

| # | Organisation (fit) | Evidence | Why |
|---|---|---|---|
| 1 | Bellweather (5) | [Freelance Strategist](https://bellweather.agency/jobs/freelance-strategist/) | The only agency found that pays freelancers for this exact task: "desk research (competitive scans, cultural audits)" at $75–100/hr. Small, women-owned brand firm. Publishes an application email with a required subject line. The posting is undated (about Mar 2026), so check it is still open. |
| 2 | Rock The Rankings (4) | [About](https://www.rocktherankings.com/about), [pricing](https://www.rocktherankings.com/pricing) | Founder-led B2B SaaS SEO shop whose sales motion is "you vs. your three closest competitors". Plans include competitor monitoring. The founder's email is published. |
| 3 | Lean Labs (4) | [Pricing](https://www.leanlabs.com/pricing) | Runs a free AI baseline and competitor comparison for prospects. That is unbillable pre-sales work, and a $149 pack can absorb it. General email published. |
| 4 | Overthink Group (4) | [Homepage](https://overthinkgroup.com/), [original research](https://overthinkgroup.com/services/original-research/) | Builds "branded market analysis reports" and industry reports, which is our market-report deliverable exactly. Small agency. |
| 5 | Grizzle (4) | [Homepage](https://grizzle.io/) | Already uses freelance writers, sells share-of-voice monitoring, and offers white-label work to agencies. Best fit for a recurring white-label monthly report. No email published. |
| 6 | Eskenzi PR (4) | [Case studies](https://www.eskenzipr.com/case-studies/) | Share of voice against competitors is its headline result, so monthly competitor reporting is native to its work. Small cyber PR shop; email published. |
| 7 | Hinge Marketing (4) | [Competitive analysis service](https://hingemarketing.com/programs-services/services/competitive-analysis) | Sells competitive research as a named service to professional-services firms, and secondary profiling is the subcontractable layer. Form contact only. |
| 8 | Zen Media (4) | [Positioning service](https://zenmedia.com/services/thought-partnership-brand-positioning-and-messaging/) | Lists a "competitor messaging audit" as a component, which makes it easy to scope as a fixed deliverable. |
| 9 | Digital Reach Agency (4) | [Workable contract role](https://jobs.workable.com/view/6zwLac4Fs3zP6bqAN5FoFM/remote-seo-and-content-marketing-strategist---contract-in-united-states-at-digital-reach-agency) | A remote B2B SaaS agency that runs on contractors (SEO, HubSpot, paid) and sells "comprehensive audits". Its contract roles are US-only, but a deliverable pitch is not. |
| 10 | Taylor (4) | [Built In open call](https://www.builtin.com/job/open-call-freelance-talent-creative-strategy/9934090) | A standing freelance roster that names "Data Analysts and Consumer Insights Specialists" at $25–150/hr. Larger agency with more competition for its attention. |

Next tier:
- Re:signal: publishes monthly UK industry reports (e.g. October 2026).
- Omniscient Digital: benchmarks competitors at the start of every engagement.
- White Label IQ: does free RFP scoping for agencies.
- Bospar: survey reports.
- Elevate Healthcare Marketing: freelance "competitive social landscape" work. Pharma experience is expected.
- Each of these has an outreach draft in the JSONL.

## Pitfalls

- **Answer the channel they published.**
  - Bellweather wants jobs@ with a specific subject line.
  - Taylor and CNC want their open-call forms.
  - Ten Speed's contact page says white-label inquiries "will be ignored", so use its Freelance Network form and don't frame the pitch as white-label.
- **Experience bars.** Bellweather asks for 3+ years of creative strategy, MSQ DX 6+, Elevate wants Rx pharma experience, and Raindrop's lead role asked for 8–10 years. Pitch deliverables instead of claiming experience.
- **Geography.** Digital Reach's contracts are US-only. Maker Lab and We Are Social are Singapore, hybrid or on-site. Tavern is NYC.
- **Stale or indexed only.**
  - Raindrop's contract posting now returns 404.
  - Sonus PR's researcher role shows inactive on an aggregator.
  - The Superside network page, and the Interactive Strategies and Zambezi duties, come from snippets only.
  - Bellweather is undated.
- **Size.** Large organisations (WebFX, We Are Social, MSQ, Superside, Shift/AVENIR, Belkins, Leadium) were kept at fit 1–2 for completeness. They are low-odds buyers.
- **Price pressure.** ReportLoom ($349) and Competely ($39–99/mo) mean agencies can self-serve. The value case rests on verified sources, agency-ready formatting and pitch turnaround.
