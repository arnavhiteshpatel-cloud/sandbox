# Agencies research notes: subcontract / white-label buyers

Checked: 2026-11-28. Data file: `agencies.jsonl` (26 organisations, one JSON object per line).
Fit scores: one at 5, five at 4, eleven at 3, nine at 2.

## Method

1. **Sources.** I only used sources where a named organisation publicly asked for contractors, freelancers or white-label partners:
   - Agency careers pages: Barrel, Chek Creative, Ace Workflow, Viget (Lever), Bejamas.
   - Job boards with company names and dates: jobs.wordpress.net, Get on Board, Himalayas, Wellfound, Built In, Torre.
   - Practitioner forums with dated hiring posts: Make Community "Hire Help" (read through Discourse JSON), n8n Community Jobs, Airtable Community Jobs Board, Clay Community, Roots Discourse.
   - Hacker News "Who is hiring?" and "Freelancer? Seeking freelancer?" threads for Aug–Nov 2026, read through the HN/Algolia item API.
2. **Verification.** I fetched every evidence URL myself on 2026-11-28 unless the record says otherwise. Quotes are copied from the fetched text. `evidence_confidence` records how solid each one is:
   - `verified-live`: the post was fetched and is still open.
   - `fetched; closed/filled`: the post was fetched but is no longer open.
   - `indexed`: only seen in search snippets. Underwaterpistol is the only one.
3. **Contact channels** are copied exactly as published: the application email, form or forum DM named in the post. I did not guess any personal emails. Where no channel was published, the record says so.
4. **Estimates.** Value per month is my own estimate from the posted rate and hours, and the basis is shown in each record. It is not a quote from the company.
5. **Excluded:**
   - Staffing firms and talent marketplaces: Pavago, Huzzle, Bamboo Works, Remote Talent LATAM, Activate Talent, Cloud Accountant Staffing, AutoMatch, Toptal, Lemon.io. Storetasker and ShopExperts were left out too, because their only freelancer listings are from about 2022–2023.
   - Full-time-employment-only roles: Moonland, Workiz, Ecom Consulting, Aprio, Rea.
   - Language-locked roles: an Indonesian coaching company (Gratyo).
   - Posts dated before 2026 or of uncertain identity: Acasa AI (Sep 2025), Understory (May 2025), Madeo (Dec 2024), The 95 Agency (Twine post, about Feb 2026, location conflicts with the Atlanta website), Veza Agency Network (form only, company unclear).
   - InBeat: its Ashby board on 2026-11-28 showed no Shopify or dev contract role.
   - Anonymous Upwork or forum posts with no company name. There were many, but they don't give a nameable organisation.
6. **Limitations.**
   - The shared web-search budget ran out partway through. After that I only fetched known URLs and forum JSON, so some sectors are thin. Bookkeeping/accounting firms and market-research firms are the main gaps: the 2026 evidence I found there was anonymous Upwork posts or full-time roles, so none made the list.
   - The user's location is unknown, and several roles are geo-restricted. The restrictions are in each record's `constraints`.

## Top 10, with reasoning

| # | Organisation | Evidence | Offer | Why |
|---|---|---|---|---|
| 1 | Chek Creative (fit 5) | [Make post, 2026-03-17](https://community.make.com/t/hiring-senior-make-com-automation-engineers-ongoing-contractor-work-75-95-hr/105775) + [careers page](https://www.chekcreative.com/careers/) | Overflow Make/API automations and Shopify performance fixes | 2–5-person web/growth agency with a standing contractor bench at $75–95/hr. Contractor demand is listed for custom Shopify storefronts and page performance. Publishes an email for applications (hello@, subject "Application"). |
| 2 | Barrel (fit 4) | [AI Engineer / Shopify Developer, 2026-07-30](https://www.barrelny.com/jobs/ai-engineer-shopify-developer) | Shopify data-migration and content-population scripts, plus small app/integration tickets | Established Shopify Plus agency. Explicitly "open to contractor engagements" at $30–80/hr, names Claude Code as a tool, and also posts a freelance QA/data-entry role built on AI tools. Listings are tagged US. |
| 3 | Ace Workflow (fit 4) | [Airtable board, 2026-10-01](https://community.airtable.com/jobs-board-16/ace-workflow-is-hiring-airtable-builders-48770) + [careers page](https://www.aceworkflow.io/company/careers) | Scoped Airtable + Make/n8n builds with Python glue | Wins the clients itself and farms scoped projects out to builders (the white-label pattern). Certifications are only "nice to have". Americas or EU. |
| 4 | Beyond Creator (fit 4) | [n8n post, 2026-11-08](https://community.n8n.io/t/hiring-agency-operations-ai-systems-builder-remote-part-time/327583) | Internal ops automation and reporting dashboards | Ongoing part-time role of about 15 hrs/week, which is effectively a retainer at an AI-marketing agency. |
| 5 | AssumeAI (fit 4, UK only) | [HN Oct 2026](https://news.ycombinator.com/item?id=49961551) | Contract AI engineering with Claude Code | Contract pay £30–50/hr, the stack is Claude Code, multi-month projects, and paid onboarding. Only viable if the user is UK-based. |
| 6 | Lazy Dog Digital (fit 4) | [jobs.wordpress.net, 2026-11-17](https://jobs.wordpress.net/job/web-developer-partner/) | Monthly WordPress fix/maintenance block | Tiny shop and the owner reads the inbox (published email). Budget is low ("20-25"), but it matches the small-web-fixes offer exactly. |
| 7 | Drochaid AI (fit 3) | [Make post, 2026-10-05](https://community.make.com/t/looking-for-white-label-make-com-automation-developers-agency-partner/116649) | White-label Make + AI builds, paid per project | Exactly the requested model. But the thread is very crowded (156 posts, 4,330 views), there's no website, and revenue share is risky. |
| 8 | Commerce Theory (fit 3) | [Get on Board, 2026-08-21](https://www.getonbrd.com/jobs/programming/shopify-technical-specialist-commerce-theory-remote) | Shopify app-conflict, metafield and Flow tickets | Recurring work maintaining managed DTC stacks. Pay is low ($16–28/hr). |
| 9 | Mass (fit 3) | [Airtable board, 2026-11-10](https://community.airtable.com/jobs-board-16/hiring-a-support-specialist-for-airtable-agency-uk-eu-48928) | Second-line Airtable script/API support | Prefers a freelancer and the work is recurring by nature. Requires GMT±3 and some live support calls. |
| 10 | Kreative Media (fit 3) | [Himalayas, 2026-11-08](https://himalayas.app/companies/kreative-media/jobs/ai-automation-expert-n8n-make-zapier-ai-agents) | n8n/Make + LLM ad-production pipelines | Pays well and hires worldwide, but wants full-time ("contract-to-hire possible"), so a part-time pitch may be refused. |

Next tier:
- Constructive (fit 3): only if the user is a US W-9 contractor who knows the Roots stack. Pays up to $75/hr.
- Bejamas, Viget, Execution Space, Liquid Lemon (fit 3): standing networks or contract roles with experience bars.

## Response-rate evidence for cold outreach

None of these studies isolates agency-to-agency subcontract pitches. Treat them as ranges for B2B cold email.

- **Instantly, Cold Email Benchmark Report 2026** (data Jan 1 – Dec 18 2025; updated Jan 2026). Average reply rate 3.43%. The top 10% of senders get 10.7% or more, the top 25% get 5.5% or more. 42% of replies come from follow-ups. It recommends 4–7 touches and a first email under 80 words. https://instantly.ai/cold-email-benchmark-report-2026
- **Belkins, 2026 study** (7,530,489 emails sent in 2025; page updated 2026-06-26). 0.45% unique replies per email sent. https://belkins.io/blog/cold-email-response-rates
- **Woodpecker, "Cold Email Statistics… (2026 Benchmarks)"** (updated 2026-06-23):
  - Advanced personalisation gets about 17–18% replies, versus about 7–9% for basic or none.
  - Campaigns under 50 contacts average 5.8%; 1,000+ contacts average 2.1%.
  - 3–5 follow-ups get 8.3%, versus 4.1% with none.
  - Several of these figures are cited from Belkins or Instantly.
  - https://woodpecker.co/blog/cold-email-statistics/
- **Backlinko / Pitchbox** (12M outreach emails; updated 2019, so old). 8.5% response rate. One follow-up gave +65.8% replies, and contacting several people at one organisation gave +93%. https://backlinko.com/email-outreach-study
- **Signs of competition in these channels:**
  - HN "Freelancer? Seeking freelancer?" threads, Aug–Nov 2026: 79 top-level posts. 77 were SEEKING WORK and 0 were SEEKING FREELANCER (counted from the HN API).
  - Forum hiring posts attract large crowds: Drochaid 156 posts and 4,330 views; Chek Creative 49 posts and 2,027 views; Steek Lab 2,869 views within 5 days.

**Planning assumption** (my inference, not a sourced figure): for about 25 hand-personalised emails that answer a published request, expect a mid-single-digit to roughly 15% reply rate, and fewer actual engagements than that. Cold emails to agencies that didn't ask for help should land closer to the 0.5–3.5% benchmarks.

## Pitfalls

1. **Answer what was published, don't cold-pitch.** Most of these organisations named the exact channel they want (a form, an email with a set subject line, a forum DM). Use it. Do not scrape staff emails or post replies in forum threads.
2. **Geo and eligibility gates:**
   - US only: Constructive (W-9), nobrainer, Blackbird. Barrel and Execution Space listings are also tagged US.
   - UK only: AssumeAI.
   - GMT±3: Mass.
   - EU: EggAI.
   - Americas or EU: Ace Workflow.
   
   Check these before spending time on an application.
3. **Experience bars.** Viget asks for 5+ years, Sanctuary 8, Blackbird 5+, Steward 4+, Liquid Lemon 5. Don't overstate experience. The honest pitch is AI-assisted production that the user personally reviews, backed by concrete shipped work (e.g. the user's own Shopify apps).
4. **AI disclosure.** Barrel and AssumeAI ask for Claude Code or similar AI tooling. Others may not want it. Say up front that the work is AI-assisted and human-verified, and check each client's policy on client data and IP.
5. **Commercial risk:**
   - Revenue-share offers (Drochaid, and the unnamed agency in Make topic 107876) and "paid on approved delivery" terms can mean late or no payment. Ask for per-project fees, deposits or milestones.
   - Some posters have no verifiable website (Drochaid AI, Steek Lab, GenFlows). Verify the business before doing work.
6. **Unpaid tests.** Ace Workflow (30 minutes) and Revenanas (case project) set unpaid exercises, while Bejamas says it sets none. Cap unpaid effort at about an hour.
7. **Low rate bands.** Commerce Theory ($16–28/hr), Lazy Dog ("20-25"), GenFlows ($500–1,500/month), Steek Lab ($20–55/hr) and Revenanas are priced for low-cost regions. Only take them as fixed-price blocks where AI makes the effective hourly rate worthwhile.
8. **Stale listings.** These are marked "closed", "filled" or "on hold": Full Funnel Growth, Anatta, Sanctuary, nobrainer. They show the buying pattern only. Re-check before contacting.
9. **Scraping work** (GenFlows): respect site terms and data-protection law, and avoid personal-data scraping in the EU and UK.
10. **Human-only components.** Mass's role includes live support calls, and several roles need client-facing calls. Budget the user's own time for these; they can't be automated.
