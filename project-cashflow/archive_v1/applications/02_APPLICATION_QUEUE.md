# Application queue: ranked, ready for approval

**Nothing here has been sent.** For each item: verify it's still open, edit anything you can't defend, then submit it yourself (or reply `submit #n` to Claude with the Upwork connector). Log every submission in `tracking/cashflow_tracker.xlsx` → Pipeline.

Placeholders: `[NAME]`, plus the `[OPTIONAL]` lines from `00_POSITIONING_AND_PROFILES.md`. Prices are suggestions.

| # | Channel | Opportunity | Value | Competition | Why it's here | Status to check |
|---|---------|-------------|-------|-------------|---------------|-----------------|
| P1 | PeoplePerHour | Svelte HTML document editor: cleanup, docs, bugs | €23/hr, open-ended (prefunded) | 4 proposals | Lowest competition seen anywhere. Prefunded = credible buyer. Recurring. Public repo to review first. **Owner wrote it without AI on purpose, so disclosure is front and centre** | Live 2026-11-28 |
| U1 | Upwork | Market research + competitor analysis + sales pitch for a B2B AI SaaS (document/spreadsheet extraction) | $600 fixed, milestones | unknown | Research is Claude's strongest deliverable; highest budget; the buyer's product is in our exact niche | Snippet Nov 22, verify |
| U2 | Upwork | Shopify theme 404 on import + remove 3 templates + clean theme files | $40 | 15–20 | Narrow code task. Client says they regularly need Shopify work | Snippet Nov 21, verify |
| U3 | Upwork | ShipStation UPS vs USPS true-cost audit (~900 pkgs/week) | $400–500 | unknown | Pure CSV analysis, an ideal Claude + pandas fit | Snippet Nov 6, likely filled, verify |
| U4 | Upwork | Competitor research, garden design products (paid trial → larger project) | $200 trial | unknown | Explicit follow-on work | Snippet Nov 2, likely filled, verify |
| U5 | Upwork | LeadCapture.io → Juiced webhook + geo-routing | $150 | unknown | Narrow integration; needs account access | Snippet Nov 15, verify |
| U6 | Upwork | 3 Excel files → 800 leads into Pipedrive (dedupe, map, import) | $20 | 20–50 | Review-earner only: demo 2 is exactly this | Snippet Nov 12, verify |
| P2 | PeoplePerHour | AI-assisted developer for ERP system (part-time, long term) | £80–100/month | 50 | Buyer explicitly encourages Claude; recurring. Low pay and **UK business-hours availability required**: only if that fits you | Live 2026-11-28 |
| P3 | PeoplePerHour | DealerMargin: review/sign off PHP Autotrader integration | £180 | 47 | Good money, but you'd be the **named competent developer** for AI-assisted code. Only if you can genuinely own PHP code | Live 2026-11-28 |
| F1–F3 | Freelancer.com | PDF→Excel / A4 merge / invoice reconciliation micro-jobs | $15–25/hr | 38–119 bids | Optional lottery. Needs a $20 account balance to bid; 6 free bids a month | Live 2026-11-28 |
| E1 | Expensify (GitHub + Upwork) | Issue #107808, small navigation bug | $250 | 4 proposals | Optional. Real money, but needs their dev setup (~3 h), and pays ≥7 days after production deploy | Live 2026-11-28 |

Not recommended (seen and rejected): HousingCare.org scraping (£30, 48 proposals; site terms unchecked), "daily number lookup" (worker pays upfront; directory ToS), every Freelancer.com INR-band job, audit contests, and the honeypot "bounty" repos the bounty agent flagged.

---

## P1 — PeoplePerHour: Svelte document editor
URL: https://www.peopleperhour.com/freelance-jobs/technology-programming/programming-coding/contribution-advice-for-a-svelte-html-document-editor-proj-4530703

**Before sending (10 min):** open https://github.com/martinm07/document-editor and its demo yourself, so the first sentence is true. If you want, ask Claude Code to clone it and give you a 1-page code review first. That makes the proposal even more specific.

> Hi Martin,
>
> I read through document-editor and the demo. It's a nice idea to keep authors this close to the real HTML/CSS. Your README says you built it without AI coding agents, so I want to be upfront: I work AI-assisted (Claude) and personally review everything before it reaches you. If that isn't what you want for this codebase, no hard feelings.
>
> If it is, here's how I'd start (first ~4 hours):
> 1. A short written review: structure, places that will be hard to change later, and a prioritised list.
> 2. Add the basics that make collaboration safer: ESLint + svelte-check in CI, and a few Vitest tests around the core editing operations, so later refactors can't silently break things.
> 3. Draft the missing documentation (component props, events, limitations, including the unsanitised-output warning) as a PR you can edit.
>
> After that, bug fixes and features in small, reviewable PRs, one concern each.
>
> Which part of the code are you least happy with today?
>
> [NAME]

Suggested rate: accept €23/hr. Propose a first block of 4 hours.

## U1 — Upwork: B2B AI SaaS market research ($600)
URL: https://www.upwork.com/freelance-jobs/apply/Market-research-competitor-analysis-sales-pitch-for-B2B-SaaS_~022124638240273005578/

> Hi, competitor research for a document/spreadsheet-extraction SaaS is close to home: I build extraction workflows myself (PDF/invoice → validated Excel), so I know what buyers in this space compare on: accuracy checks, exception handling, formats supported, pricing per page or per document.
>
> What you'd get (milestone 1, 4 days):
> • A comparison sheet of 10–15 direct and indirect competitors: features, target customers, pricing model and published prices, strengths and weaknesses, with a source link for every claim
> • Target segments for France and wider Europe, with buyer roles and triggers
>
> Milestone 2: the sales pitch and a presentation outline built on the gaps the research shows.
>
> I use AI research tools (Claude) and check every claim against its source. Nothing goes in without a link.
>
> Two questions: should competitors' French-language sites and pricing be covered in the original language? And who is the pitch for (CFOs, ops teams, or integrators)?
>
> $600 across 2 milestones. First milestone in 4 days.

## U2 — Upwork: Shopify theme 404 + cleanup ($40)
URL: https://www.upwork.com/freelance-jobs/apply/Shopify-Developer-Needed-Fix-Theme-Issues-Clean-Theme-Files_~022124035741591820958/

> Hi, a 404 that only appears after importing the theme into another store usually comes from something store-specific baked into the theme: a hard-coded page/collection handle, a template or section referencing an alternate template that doesn't exist in the new store, or settings_data.json pointing at missing resources.
>
> My plan: export the theme, trace every handle and template reference, fix the 404 on a **duplicate theme** in the second store, remove the three product templates (after checking no products still use them), and clean out unused sections and assets. You get a short list of exactly what changed.
>
> I work AI-assisted (Claude) and check every change in the theme preview before handing over.
>
> Could you share the URL path that 404s and the theme name? With collaborator access I can finish within 24 hours. $40 fixed.

## U3 — Upwork: ShipStation shipping-cost audit ($400–500)
URL: https://www.upwork.com/freelance-jobs/apply/ShipStation-UPS-USPS-Shipping-Cost-Audit-Specialist_~022118517106576419973/

> Hi, at ~900 packages a week, the list rate is only part of the real cost. The difference is in the surcharges and the adjustments that land after shipping.
>
> Approach: from your September ShipStation export (plus UPS/USPS adjustment reports if you have them), I'd rebuild the true cost per package: base rate, fuel, residential/DAS, dimensional weight and post-shipment adjustments. Then I'd compare UPS and USPS by weight/zone/size band and show where switching would have saved money and by how much. You get an Excel workbook (every number traceable to the raw rows) and a one-page summary of recommendations.
>
> I build these analyses with Python and AI assistance (Claude), and I reconcile totals back to your carrier invoices before sending.
>
> Can you export September with carrier, service, zone, weight, dimensions and the adjustment fields? $450 fixed, 4 days from receiving the data.

## U4 — Upwork: garden design competitor research, paid trial ($200)
URL: https://www.upwork.com/freelance-jobs/apply/Competitor-research-consumer-garden-design-products-paid-trial-larger-project-follow_~022117386379123698294/

> Hi, here's how I'd handle the three trial profiles:
> 1. The largest remote/online garden design service across AU/NZ, US and UK: offer, packages and prices, turnaround, how they deliver the design, and what reviews praise or complain about.
> 2. One that shut down or pivoted: what they sold, the timeline, and the most likely reasons, with evidence (archived pages, press, founder posts).
> 3. A B2C research sample: what homeowners say they want and dislike, from reviews and forums, quoted with links.
>
> Each profile is 2–3 pages with a source link for every claim, so you can judge the method before the larger project. I use AI research tools (Claude) and verify each fact against its source.
>
> Is there a competitor you already know you want covered? $200 for the trial, delivered in 3 days.

## U5 — Upwork: LeadCapture → Juiced webhook ($150)
URL: https://www.upwork.com/freelance-jobs/apply/Lead-Generation-Operations-Webhook-Automation-Specialist_~022121761498156855903/

> Hi, I'd build the multi-step ACA form in LeadCapture.io, then post submissions to Juiced through its API with a bearer token and a written field-mapping table (form field → Juiced field, with format rules for phone, DOB and zip). For routing, I'd set the zip → state → licensed-agent rules in Juiced and prove them with test leads from at least one zip in every licensed state, plus one unlicensed state that should be rejected.
>
> You get the working setup, the mapping table, and a test log showing each test lead and where it landed. I work AI-assisted (Claude) and run every test myself.
>
> Do you have Juiced's API docs or a sandbox, and the list of states per agent? $150 fixed, 2 days after access.

## U6 — Upwork: 800 leads into Pipedrive ($20, review-earner)
URL: https://www.upwork.com/freelance-jobs/apply/Excel-CRM-Transfer-800-Leads-into-Pipedrive-with-Field-Mapping_~022120899193607460346/

> Hi, I'd merge the three files, remove duplicates (by email and phone, with near-matches flagged for you rather than guessed), standardise names, phones and stages, then import to Pipedrive with your field mapping. You also get a change log listing every cell changed and every duplicate removed with the reason, and I'll spot-check 20 records in Pipedrive afterwards, as you asked.
>
> Example of the cleanup report (demo on synthetic data) in my portfolio. AI-assisted (Claude), checked by me. $20, same day.

## P2 — PeoplePerHour: AI-assisted ERP developer (only if UK hours work for you)
URL: https://www.peopleperhour.com/freelance-jobs/technology-programming/erp-crm-development/ai-assisted-developer-coder-erp-system-long-term-4531839

> Hi Simeon, Claude is my main coding tool, so the way you describe the role matches how I already work: use AI to draft changes, then review, test and explain them before they go to your head developer. I'd suggest starting with a handful of small fixes from your backlog, so your head developer can judge my review quality before trusting me with larger changes.
>
> I'm available `[HOURS]` UK time. What's the stack (language, framework, database), and how do changes get reviewed today?
>
> [NAME]

## P3 — PeoplePerHour: DealerMargin PHP integration review (only if you can own PHP code)
Skip unless you can personally read and defend PHP 8 code in a call. The buyer needs a named competent developer because Autotrader's AI policy requires one. If that's you, ask Claude to draft from the listing. Otherwise do not apply.

## F1–F3 — Freelancer.com (optional; $20 balance required; 6 free bids/month)
Use only if you want a cheap second lottery. Draft for any PDF → Excel or Sheets micro-job:
> I'll extract the data with a script and then check it against the PDFs (row counts match, every total reconciles, 10% hand spot-check), so you get accuracy without slow manual typing. Happy to do the first file free inside the milestone so you can verify before I run the rest. AI-assisted and checked by me. [price] fixed, [24h].

Live candidates (2026-11-28): "Batch PDF A4 Resizing & Merge" (fl-40836044), "PDF Contacts to Excel" (fl-40834996), "Excel Invoice Data Reconciliation" (fl-40838502). Links are in `opportunities/opportunity_database.xlsx`.

## E1 — Expensify #107808 (optional)
https://github.com/Expensify/App/issues/107808. Read Expensify's CONTRIBUTING.md and proposal template first. Their process requires reproducing the bug in their dev environment and posting a proposal (root cause + fix) as a GitHub comment, which needs your approval as a public post. Expensify hires the accepted contributor through Upwork. Expect 3+ hours of your time for a $250 chance that pays mid-December at the earliest. Recommended only after the Upwork and PPH queue is done.
