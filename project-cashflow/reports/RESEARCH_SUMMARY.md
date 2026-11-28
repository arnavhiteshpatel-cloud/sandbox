# Research summary (Nov 28, 2026)
Detailed notes with source URLs are in `research/raw/*_notes.md`. Raw records are in `research/raw/*.jsonl` and `opportunities/*_scan.jsonl`.

## Scale
| Source | Examined | Kept as relevant | Evidence quality |
|--------|---------:|-----------------:|------------------|
| Freelancer.com (public API, live) | 465 | 327 (99 strong-fit titles ranked) | verified-live |
| PeoplePerHour (public pages, live) | 147 | 51 (strong-fit subset ranked) | verified-live |
| Upwork (search snippets; site blocks automated access) | 29 | 29 | indexed (may be stale) |
| HN Who's Hiring + "Seeking freelancer" Nov 2026 | 237 posts + 2 threads | 9 contract roles; **0** freelance buyers | verified-live |
| We Work Remotely (RSS) / RemoteOK (API) | 1,268 / 100 | 6 / 0 | verified-live |
| Reddit hiring subs (archive API) | ~5,300 posts | 12 | indexed |
| Code bounties (Expensify, tinygrad, Tenstorrent, old Algora, Opire…) | — | 40 open | verified-live |
| Contests and hackathons (Devpost, audits, Superteam, Freelancer contests) | 54+ | 29 | verified-live |
| Agencies with public contractor or white-label demand | — | 26 | verified-live, dated |
| **Opportunity database (relevant, scored)** | | **236** (219 ranked, 17 excluded with reasons) | |

## Findings that drive the plan
1. **Upwork is the main market for narrow Claude-doable work, and it has an official Claude connector** (help article updated 2026-10-29): search jobs, draft proposals and messages for you to confirm, submit milestone work. Accepting offers and funding milestones stay on upwork.com. Constraints: some new freelancers must buy Connects (or Plus) before the first proposal. Profiles are approved "based on … marketplace demand". ID checks can be triggered by proposals. Fixed-price funds release up to 14 days after submission plus a 5-day hold. AI use is allowed unless the client restricts it, and Upwork recommends telling clients.
2. **Freelancer.com is saturated and low-trust.** Median 116 bids on relevant jobs; 48 of 49 buyers sampled had no reviews; many budgets are INR bands (~$8–13/hr). Bidding needs a $20 account balance (6 free bids a month). Fee is 10% or $5, whichever is greater.
3. **PeoplePerHour is smaller, mostly UK buyers, with 4–160 proposals per job.** 15 free proposal credits a month. Fee is 20% on the first £250 billed per buyer. It requires disclosure when a fixed-price Offer is mainly made by AI.
4. **Fiverr:** 20% fee, 14-day clearance. Its AI matchmaker favours sellers with history. AI is allowed, but raw AI output and misrepresenting AI use can lead to suspension. Slow channel.
5. **The zero-reputation code-bounty route has collapsed.** Algora has shut its bounty marketplace (now a recruiting firm, verified via its own llms.txt and 404s). Expensify's $250 issues are active but heavily contested and pay ≥7 days after production deploy. tinygrad closes AI-looking PRs from newcomers. Several "bounty" repos are prompt-injection honeypots.
6. **Contests:** Code4rena closed (May 2026), Sherlock is invite-only, Cantina bans unchecked AI findings, and Devpost prizes pay within 60 days, so 2027. Not a December lever.
7. **HN "Seeking freelancer?" had zero buyers in Oct and Nov 2026** (only people seeking work). Direct "freelance buyer" channels outside marketplaces are thin. Agencies that publicly post for contractors are the better direct route.
8. **Agencies:** 26 with dated public evidence. Best fits are small shops with standing contractor demand (Chek Creative, Lazy Dog Digital), builder networks (Ace Workflow), and white-label requests (Drochaid AI). Many want seniority or a particular region. Cold-email reply benchmarks are 0.5–3.4% average.
9. **Claude plans (verified on claude.com/pricing):** Pro $20 (Claude Code included), Max $100 (+$100 API credit), Ultra $200 (+$200 API credit). Consumer terms: subscriptions are for individual use; a customer-facing pipeline should use an API key. Turn off model training before handling client data on a consumer plan.
10. **Best-paying non-Claude option:** human AI-training and evaluation contracts ($30–150/hr), which forbid using AI for the work.

## Typical posted budgets (from listings seen)
PDF/data entry → Excel $15–50 · scraping one-offs $35–50 (reusable script + dataset $450–900) · Sheets/Apps Script $20 fixed to $20–40/hr · Make/n8n/Zapier real jobs $150–500 · CRM import or cleanup $10–20 · Shopify/WordPress fixes $10–80 (plugin fatal errors ~$250) · research $30–600.

## Integrations: what genuinely helps
| Integration | Use | Needs you |
|-------------|-----|-----------|
| Upwork connector (official) | Job search, proposal drafts + confirmed submission, messages, milestone submissions | One-time OAuth connect |
| Gmail / Calendar (official) | Draft agency emails and replies; schedule scoping calls | Connect if wanted |
| Stripe / PayPal / QuickBooks (official) | Invoicing direct (non-platform) clients | Only once a direct client exists |
| Freelancer.com public API | Read-only scanning (`toolkit/scan_freelancer.py`). Automated bidding is not permitted without written approval | Nothing |
| Fiverr MCP | Buyer-side only, so no use to a seller | — |
| Upwork API | Needs $25k lifetime earnings + JSS ≥ 90%, so out of reach | — |
