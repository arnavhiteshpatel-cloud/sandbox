# Listings harvest: HN, Upwork, WWR, RemoteOK, Contra, Guru, Reddit

Checked 2026-11-28 (05:31Z). Data file: `listings_opps.jsonl` (56 rows). Freelancer.com and PeoplePerHour were skipped because they are being harvested separately.

## What I could reach

| Source | Method | Rows | Confidence |
|---|---|---|---|
| HN "Freelancer? Seeking freelancer?" Nov 2026 (id 50338744) and Oct 2026 | Algolia API | **0 buyers** | Both threads contain only SEEKING WORK posts (19 in Nov, 21 in Oct). |
| HN "Who is hiring?" Nov 2026 (id 50338728, 237 top-level posts) | Algolia API | 9 | verified-live. Only contract or part-time roles were kept. One closed post was dropped. |
| Upwork | WebSearch snippets only (WebFetch returns 403, Bash is blocked) | 29 | indexed. The index runs about 3-7 days behind and has few posts after Nov 23. |
| We Work Remotely | RSS: main feed plus 10 category feeds, 1,268 unique items | 6 | verified-live. The main feed lists only Full-Time roles, so the category feeds were needed. |
| RemoteOK | API, 100 jobs | 0 | Contract roles there are support, sales or translation work. None fit. |
| Contra | WebFetch gets a JS shell; WebSearch finds only "hire" and community pages | 0 | No job listings could be seen. |
| Guru | 403 on WebFetch; WebSearch returns no guru.com job pages | 0 | Not reachable. |
| Reddit: r/forhire, r/slavelabour, r/DoneDirtCheap, r/jobbit, r/hiring, r/PythonJobs, r/n8n, r/automation, r/shopify, r/excel, r/googlesheets | Arctic Shift archive API (`arctic-shift.photon-reddit.com`, reachable from Bash), about 5,300 posts since Nov 12 | 12 | indexed. Live status was not checked. |

**Reddit caution:** most matching "[Hiring]" posts in r/forhire and r/slavelabour had already been **removed by moderators or Reddit** when archived. Examples are the $350 tech blog site, the $5,000 music platform, the n8n/Zapier Upwork agency post and the Claude API setup task. I left those out of the JSONL.

## Where buyers with real budgets are

- **Upwork is the only source with real volume of narrow, Claude-doable buyer posts.** These are Shopify and WordPress fixes, scraping to Excel, Make/n8n/Zapier builds, CRM imports and research. Most budgets are small, and competition shows up fast.
- **HN** had no freelance buyers this month. Its contract roles are senior and long-running ($55-150/hr or $3-6k/mo), are often limited to the US, Canada or the EU, and none would pay before Dec 5.
- **WWR** contract roles behave like jobs: agency benches (SiteCare WordPress, Digital Reach HubSpot) and AI-native product roles. Most are region-locked.
- **Reddit** budgets are tiny ($20-$50). Many buyers pay by crypto or Cashapp, and posts get 13-80 replies.
- **AI-training platforms** are the best-paying "contract" work in every source: Cocient $60-150/hr, Terac ~$100/hr, OpenTrain $30-100/hr, and a recruiter post at $80/hr. Most are US-only, and none use Claude for the work.

## Typical budgets by category (from the listings seen)

| Category | Typical posted budget | Notes |
|---|---|---|
| PDF/data entry to Excel or Sheets | $15-$50 fixed | e.g. $50 for 200+ scanned PDFs. Reddit pays $1-$35. |
| Web scraping to Excel | $35-$50 for small one-offs; $450-$900 for a reusable script plus dataset | |
| Sheets / Apps Script | $20 fixed to $20-40/hr; about $500 for CRM-in-Sheets builds | |
| Make / n8n / Zapier | Many $5-$20 placeholder budgets; real ones are $150-$500 fixed or $20-50/hr | Audits run $80-200/hr. |
| CRM import or cleanup | $10-$20 | |
| Shopify / WordPress fixes | $10-$80 small fixes; $250 for plugin fatal-error fixes; $500 redesigns | |
| Research / competitor analysis | $30-$600 | $200 paid trial that leads to a larger project. |
| Python apps and bots | $30 (Reddit) to $1,500 (trading engine) | |

## Competition

- **Upwork small jobs:** "Proposals 15 to 20" (Shopify theme fix, $40), "20 to 50" (Pipedrive import, $20), "50+" (Make.com $500, scraping $35, Zapier plumbing). These counts appear within days of posting.
- Some briefs require a keyword or phrase at the start of the proposal to filter out bots (Python Quant, n8n invoice agent).
- **Reddit:** 10-80 comments per post.
- **HN and WWR:** applicant counts are not visible, and applications go by direct email or ATS.

## Explicit AI-use statements by buyers

- **Allowed or required:**
  - Upwork "Open 3,000 Links": "You can use Python, browser automation, AI, scripts…"
  - Upwork Claude Code video ads: requires Claude Code + MCP.
  - Upwork agency dashboard: "build … with Claude Code".
  - Make.com lead follow-up: wants an LLM step in the workflow.
  - 3Y Health (WWR): "We build with AI coding agents every day and expect you to do the same."
  - Sendery (HN): AI coding tools a plus.
  - r/slavelabour trading research: buyer offers Claude access.
  - WooCommerce task: wants AI-generated descriptions.
- **Banned or restricted:**
  - An older Upwork "Manual Data Entry from PDF to Excel" job says "no OCR, AI, or automated tools".
  - The horror-story researcher does not want AI-generated stories.
  - Elvoro wants output "without AI slop".
  - Anti-bot proposal phrases on several Upwork posts.
- **AI-training gigs (Cocient, Terac, OpenTrain):** using AI to do the work is very likely prohibited, though the posts do not say so.

## Top 8 for a new, no-review profile

Contact for every pick is an Upwork proposal (Connects). Each pick is still marked "indexed", so open the listing and confirm it is open before bidding.

1. **Shopify theme 404/import fix and file cleanup.** $40 fixed, posted Nov 21, 15-20 proposals, contract-to-hire. [Link](https://www.upwork.com/freelance-jobs/apply/Shopify-Developer-Needed-Fix-Theme-Issues-Clean-Theme-Files_~022124035741591820958/)
   - The fix is in the theme code itself, so Claude Code can do most of it from the exported theme.
   - It has the lowest visible competition of the picks.
   - The client says they "regularly need Shopify work".
2. **WordPress + Brevo AFI plugin integration fix.** $25 fixed, about Nov 25-26 (the freshest item), urgent. [Link](https://www.upwork.com/freelance-jobs/apply/WordPress-Brevo-Email-Automation-Integration-Troubleshooting-Setup_~022125879435924480234/)
   - Likely an API-key or permissions fix of about an hour, which makes it a fast first review.
3. **Web scraping and data extraction (product names, prices, descriptions, images).** Posted Nov 23, budget not shown. [Link](https://www.upwork.com/freelance-jobs/apply/Web-Scraping-and-Data-Extraction_~022124897535385367535/)
   - A core Claude task. Offer a free 20-row sample to stand out.
4. **LeadCapture.io to Juiced webhook and geo-routing.** $150 fixed, posted Nov 15, open worldwide. [Link](https://www.upwork.com/freelance-jobs/apply/Lead-Generation-Operations-Webhook-Automation-Specialist_~022121761498156855903/)
   - Narrow API and field-mapping work.
   - The buyer asks for an example of a similar project, so build a small demo first.
5. **B2B AI SaaS market research plus sales pitch (Europe/France).** $600 fixed, posted Nov 22, milestone payments. [Link](https://www.upwork.com/freelance-jobs/apply/Market-research-competitor-analysis-sales-pitch-for-B2B-SaaS_~022124638240273005578/)
   - Research is a Claude strength and this is the best budget for clear scope.
   - The proposal must cover experience, approach and delivery speed.
6. **Advanced n8n automation (GHL, HubSpot, Make, Zoho).** $350-400 fixed, posted Nov 21, contract-to-hire. [Link](https://www.upwork.com/freelance-jobs/apply/Advanced-n8n-Automation-Specialist-GHL-HubSpot-Make-com-Zoho-Integrations_~022124064044367405511/)
   - Recurring potential. Pin down which workflows are in scope before bidding.
7. **ShipStation UPS vs USPS cost audit.** $400-500 fixed, posted Nov 6, about 900 packages a week. [Link](https://www.upwork.com/freelance-jobs/apply/ShipStation-UPS-USPS-Shipping-Cost-Audit-Specialist_~022118517106576419973/)
   - Pure CSV and invoice analysis, which is ideal for Claude, and monthly re-audits could follow.
   - At 22 days old it may already be filled.
   - The buyer asks for UPS/USPS adjustment-audit experience.
8. **Garden design competitor research.** $200 paid trial with a larger project to follow, posted Nov 2. [Link](https://www.upwork.com/freelance-jobs/apply/Competitor-research-consumer-garden-design-products-paid-trial-larger-project-follow_~022117386379123698294/)
   - The buyer is an Australian studio and the follow-on project is explicit.
   - At 26 days old it may already be filled.

**Reddit backup outside the top 8:** the r/slavelabour "AI in trading" research task. $50, posted Nov 28, about 13 replies, contact by comment or DM, paid by PayPal or Cashapp. [Link](https://www.reddit.com/r/slavelabour/comments/1y78umo/task_find_and_develop_uses_of_ai_in_tradingstock/)
- It is fresh, but the buyer wants someone with real trading knowledge.

**Avoid for now:**
- Make.com $500 (50+ proposals).
- Zapier plumbing (50+ proposals).
- Python trading engine (live-money liability).
- OSINT "identify the creator's store" (ethics).
- Reddit daily phone-number lookup (worker pays the subscription).
- ORFF Maestra (unpaid scoping, grant-contingent).
