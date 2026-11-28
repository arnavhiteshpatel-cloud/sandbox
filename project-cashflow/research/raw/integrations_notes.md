# Integrations, Claude plans and terms (research notes)

Checked: 2026-11-28. Every fact below comes from the cited page as fetched on that date, unless it is marked **UNVERIFIED**. Nothing was signed up for, no account was connected, and no one was contacted. Upwork's main site (upwork.com, including /developer, /legal and /ai/mcp) returned HTTP 403 to every fetch. Upwork facts therefore come from Upwork's official help center (support.upwork.com, read through its public Zendesk JSON API) and from the Claude connector directory.

---

## 1. Integration capability matrix

Legend for the "Allowed by ToS?" column:
- **Yes** means the platform documents this use.
- **Conditional** means it is allowed only within stated limits.
- **No** means the platform's own text prohibits it.
- **Unclear** means no explicit text was found.

| Platform | Capability | Official? | Requires user auth | Allowed by ToS? | Source (date) |
|---|---|---|---|---|---|
| **Upwork: Claude connector / MCP** (`https://mcp.upwork.com/mcp`) | Freelancer side: search the marketplace, see jobs matched to your profile, save or hide jobs | Yes. Made by Upwork; Claude directory tier "partner"; added 2026-08-06; works with claude, claude-code, claude-desktop, claude-api | Yes. Upwork OAuth login ("Grant the requested permissions") | Conditional. Limits: 15/min, 150/hr, 750/day for search. "Do not poll" | support.upwork.com/hc/en-us/articles/52050708559251 (upd. 2026-10-29); /56577997707923 rate limits (upd. 2026-10-29); claude.com/connectors (directory data) |
| Upwork connector / MCP | Submit proposals, optionally boosted. "Claude shows the Connects cost before submitting." Accept or decline invitations | Yes | Yes | Conditional. Claude drafts each proposal; you review it and "explicitly confirm the submission". Limit: 20/min, 60/hr, 150/day. Connects are still charged | /55446516654611 (upd. 2026-10-28); /52050708559251 |
| Upwork connector / MCP | Offers: review, decline, or request changes. **Accepting is done by you on upwork.com** | Yes | Yes | Yes (binding steps stay manual) | /52050708559251 |
| Upwork connector / MCP | Messages: "Message clients on your contracts (on proposal threads, the client has to message first)" | Yes | Yes | Conditional (drafted, then confirmed) | /52050708559251 |
| Upwork connector / MCP | Contracts and milestones: check status; submit completed milestone work with a note and files | Yes | Yes | Conditional. "Other changes" are limited to 4/min, 15/hr, **40/day** | /52050708559251; /56577997707923 |
| Upwork connector / MCP | Payments: track earnings, payment history and Connects balance (read). Funding or approving milestone payments happens on upwork.com | Yes | Yes | Yes (read only) | /52050708559251 |
| Upwork connector / MCP | Project Catalog: create or edit projects | n/a | n/a | **Not supported** ("Not currently") | /55446516654611 |
| **Upwork GraphQL API** (api key) | Job search, proposals, contracts and so on. Scopes are configured per key ("Application permission… also called 'scope'") | Yes | Yes. OAuth 2.0; access tokens "never expire" | Conditional. Key needs approval (requirements below); "personal and internal use only. Commercial use isn't supported"; 40,000 requests/day; 10 req/s per IP; no caching over 24 h. Even with a key, "spamming proposals or invites or scraping public or private data" is off limits | /115015857647 (upd. 2026-10-28); /115015857607; /115015933448; /115015933428; /43342677368467 (upd. 2026-11-02) |
| Upwork RSS feeds | Job feeds | Was official | n/a | **Discontinued** "after August 20, 2024" | /52052528243731 (upd. 2026-09-11) |
| Upwork instant job alerts | Email or app alerts for jobs similar to ones you already bid on | Yes | Upwork account; requires **Freelancer Plus** | Yes (a native feature) | /36001273797907 (upd. 2026-11-02) |
| Upwork: browser bots, extensions, scrapers | Any script or extension that "performs actions faster than a human", auto-refresh tools, job watchers | No | n/a | **No.** Can lead to temporary restriction or permanent block. "We are not able to approve or make exceptions" | /43342677368467 |
| **Freelancer.com REST API**: public endpoints | Search active projects (`/api/projects/0.1/projects/active/`), read project and user data | Yes | **No auth needed** (tested 2026-11-28: HTTP 200, `ratelimit-limit: 200, 200;window=60, 1000;window=3600`) | Conditional. API T&Cs: no circumventing rate limits; "refresh the cache at least every 24 hours". User Agreement §33 also bars robots and "other automated means… including… our API… without our express written permission" (see §4) | live request 2026-11-28; freelancer.com/about/apiterms (last modified 21 Dec 2017); freelancer.com/about/terms (last modified 05 June 2025) |
| Freelancer.com API: bids | `POST /api/projects/0.1/bids/` ("Creates a bid on a project") | Yes | Yes. Scopes `basic` + `fln:project_manage` | **Automatic bidders prohibited**: "it will not be approved (exceptions are sometimes made for internal tools made by an agency for use by themselves)". Manual, human-approved bids through the API: Conditional (needs §33 permission, see §4) | developers.freelancer.com (docs SPA bundle, read 2026-11-28): "Types of Integrations", "Advanced Scopes" |
| Freelancer.com API: messaging | Create threads and send messages | Yes | Yes. Scope `fln:messaging` | Conditional. You can only message users you already have a relationship with (past or current project, or an invited friend). Cold messaging is not possible | developers.freelancer.com "Use Cases // Messaging" |
| Freelancer.com API: milestones | Milestone requests (create, accept, reject); manage milestones | Yes | Yes. Scope `fln:project_manage` | Conditional | developers.freelancer.com (Milestone Requests docs) |
| Freelancer.com API: tokens | Personal Access Token from accounts.freelancer.com/settings/develop. "valid for thirty days"; one active token per environment. A sandbox exists (freelancer-sandbox.com) | Yes | Yes | n/a | developers.freelancer.com "Personal Access Tokens", "Sandbox Environment" |
| Freelancer.com: Claude connector | none found | No official connector in the Claude directory data or the official MCP registry | n/a | n/a | claude.com/connectors data; registry.modelcontextprotocol.io (searched 2026-11-28) |
| **Fiverr MCP** (`https://mcp.fiverr.com/mcp`) | **Buyer side only**: find_freelancers, get_seller_profile, reviews, list_seller_gigs, talk_to_mira, take_brief_to_mira. "All payments and project checkout happen on fiverr.com" | Yes. Made by Fiverr; Claude directory, added Oct 2026; registry `com.fiverr/mcp` | Sign-in not required to browse; may be needed for briefs | Yes, but **it does not help a seller.** No seller tools | claude.com/connectors/fiverr-mcp |
| Fiverr: seller API | none found (third-party write-ups mention only an affiliate API) | No | n/a | ToS §8.8 reportedly bars bots and scrapers (**UNVERIFIED**: fiverr.com returned 403; known only from a search snippet) | web search 2026-11-28 |
| **Contra MCP** | 60+ tools: send proposals, productize services, manage portfolio, send invoices, create payment links, messaging | Yes (Contra's own page) | Yes. OAuth over HTTP, or local stdio. A plain GET to contra.com/mcp returned 401 | Yes. Every write uses a "prepare-and-confirm flow… If you don't confirm within 15 minutes, the draft expires" | contra.com/features/mcp (fetched 2026-11-28) |
| PeoplePerHour | No official API found. Community MCP `dev.cotlet/peopleperhour` (search projects, briefs, freelancers; registry, upd. 2026-11-10) | No (community only) | Unknown | Unclear. A text search of PPH terms (peopleperhour.com/static/terms) found no automation clause. That does not mean automation is permitted | registry; PPH terms |
| Guru.com | No official public API found. guru.com returned 403 | No | n/a | Unclear (**UNVERIFIED**) | web search 2026-11-28 |
| **Gmail** connector (`gmailmcp.googleapis.com/mcp/v1`) | 29 tools, including search_threads, get_thread, create_draft, reply, send_message, labels and filters | Yes. Made by Google; Anthropic verified; added March 2026 | Google sign-in | Yes (your own mailbox) | claude.com/connectors/gmail |
| **Google Calendar** connector (`calendarmcp.googleapis.com/mcp/v1`) | create, update, delete and search events; suggest_time; respond_to_event | Yes. Made by Google; added March 2026 | Google sign-in | Yes | claude.com/connectors/google-calendar |
| **Google Drive** connector (`drivemcp.googleapis.com/mcp/v1`) | search, read, create, update, share and trash files | Yes. Made by Google; added March 2026 | Google sign-in | Yes | claude.com/connectors/google-drive |
| **Stripe** connector (`mcp.stripe.com`) | stripe_api_read, stripe_api_write, balance summary, analytics, docs search | Yes. Made by Stripe; added Nov 2025; registry `com.stripe/mcp` | Stripe sign-in | Yes (your own account) | claude.com/connectors/stripe |
| **PayPal** connector (`mcp.paypal.com/mcp`) | create_invoice, send_invoice, send_invoice_reminder, list_transaction, disputes, refunds, and others (28 tools) | Yes. Made by PayPal; added Nov 2025 | PayPal sign-in | Yes | claude.com/connectors/paypal |
| **Intuit QuickBooks** connector | 74 tools: invoices, estimates, payment links, P&L, A/R aging. "always with a clear preview and your confirmation before anything is sent" | Yes. Made by Intuit; added March 2026 | Listing says sign-in not required to start; account features need QuickBooks | Yes | claude.com/connectors/quickbooks |
| Other invoicing connectors (directory) | Xero (Xero Ltd), Zoho Invoice, Zoho Billing, BILL, Melio, BillingMart, PandaDoc (contracts and e-sign) | Yes (each made by its vendor; tier "partner") | Yes | Yes | claude.com/connectors directory data |
| LinkedIn Hiring Pro | Lets a hirer post one free LinkedIn job. Buyer side, so not useful here | Yes (LinkedIn) | Yes | n/a | directory data |
| Community Upwork MCPs | e.g. `com.flconsole/upwork-jobs` ("new Upwork jobs… within a minute"), `io.github.wmarceau/upwork`; Glama lists browser-automation ones (zcrossoverz, kubegrind) | No | Varies (API keys, browser login, or third-party hosting) | **High risk.** Sub-minute job polling, browser session reuse and scraping are the patterns Upwork says it flags | registry (2026-10-06, 2026-01-27); glama.ai search; Upwork /43342677368467 |
| Community Freelancer.com MCP | `godesigntech/freelancer-mcp-server`: search, bid, message; **"Multi-account support"**; MIT; 5 stars; uses a Freelancer access token | No | Freelancer token | Conditional at best. Must not be used as an auto-bidder. Multi-account use invites trouble | registry (upd. 2026-07-06); GitHub page via WebFetch |
| Community Fiverr MCP | `KyuRish/fiverr-mcp-server`: "Search Fiverr gigs… No API key required" (likely scraping) | No | None | Likely conflicts with Fiverr's anti-scraping terms (**UNVERIFIED**) | registry (upd. 2026-02-24) |

### Claude Code and claude.ai features relevant to a pipeline

| Feature | What it does | Plan | Source |
|---|---|---|---|
| Cloud scheduled tasks (formerly "routines") | Saved prompt + repos + connectors, run on Anthropic cloud on a schedule, by API POST, or on GitHub events. Minimum interval 1 hour. "Research preview". Counts against subscription usage. 100 scheduled runs per hour per account. Connector actions "appear as you" | "available on Pro, Max, Ultra, Team, and Enterprise" | code.claude.com/docs/en/routines.md |
| Desktop scheduled tasks | Run on your own machine; local file access; machine must be on | Paid plans (via Claude Code) | code.claude.com/docs/en/scheduled-tasks.md |
| `/loop` and cron tools | Session-scoped polling. Recurring tasks expire after 30 days | Inherits session | same |
| Headless mode `claude -p` / Agent SDK | Non-interactive runs for scripts and CI. `--bare` "doesn't use your subscription login" (needs `ANTHROPIC_API_KEY`) | Any; billing depends on auth | code.claude.com/docs/en/headless.md |
| Connectors in Claude Code | claude.ai connectors are usable in cloud tasks. Upwork's listing includes `claude-code` | Free to Enterprise. Free plan: one *custom* connector only | routines.md; support.claude.com/en/articles/11175166 (search snippet) |
| "Hand off and schedule tasks" in the Claude app | Feature row on the pricing page | Pro, Max, Ultra (not Free) | claude.com/pricing |

---

## 2. Integrations worth using, with setup steps (all steps are done by the user)

### A. Upwork connector (official) for job discovery and proposal drafting
Why: it is the only Upwork route a non-veteran can use. The API key needs **$25,000 lifetime earnings/spend, JSS ≥ 90%, ID verification**, and so on (support.upwork.com /115015857647). The connector costs nothing extra: "Our connector is available to all Claude users, even if you use the free plan."
1. In a browser: open `claude.ai/directory/upwork` and click **Connect**. Or go to Customize, then Connectors, search "Upwork", and click Connect.
2. Log in to Upwork when prompted and grant the requested permissions.
3. Claude Code (CLI): `claude mcp add --transport http upwork https://mcp.upwork.com/mcp`, then run `/mcp` to finish the OAuth login. **UNVERIFIED** exact command: it comes from a search snippet of upwork.com/ai/mcp, which returns 403. The server URL is confirmed in the Claude directory data.
4. Operating rules from Upwork's rate-limit article:
   - Search first, then view only the jobs you shortlist.
   - Do not run automations that poll every few minutes.
   - Keep "other changes" to 40 a day or fewer.
5. Confirm every proposal yourself. Check the Connects cost shown. If a confirmation fails, "Don't assume your proposal was submitted" and don't retry over and over.
6. Finish accepting offers and funding milestones on upwork.com.

### B. Upwork alerts into Gmail, triaged by Claude (avoids polling Upwork)
1. Optional: Freelancer Plus gives instant job alerts by email. Price is not shown in the help center (**UNVERIFIED**). Without it, use saved searches and notification settings. Job Digest emails go only to Rising Talent and Top Rated freelancers.
2. Connect the Gmail connector in Claude (Customize, then Connectors, then Gmail; sign in with Google).
3. Create a cloud scheduled task (`/schedule` in Claude Code, or claude.ai/code/routines) that runs at most hourly. It should read new alert emails, score them against `research/raw/SCHEMA.md`, and draft proposals. Leave submission to step A.5.

### C. Freelancer.com: read-only search, manual bids
1. Unauthenticated search works now: `GET https://www.freelancer.com/api/projects/0.1/projects/active/?query=...&limit=...`.
   - Read the `RateLimit-Limit` and `RateLimit-Remaining` headers. A request on 2026-11-28 showed 200 per 60 s and 1000 per 3600 s.
   - Keep any cache under 24 h.
2. To bid through the API, the user must:
   - log in at `accounts.freelancer.com/settings/develop` and generate a Personal Access Token (valid 30 days);
   - send it in the `Freelancer-OAuth-V1` header.
   Bids need scope `fln:project_manage`; messaging needs `fln:messaging`.
3. Never auto-bid. Each bid should be human-approved. Given User Agreement §33 (see §4), the safest course is to email `api-support@freelancer.com` before any authenticated automation. Only the user should send that email.

### D. Admin connectors (Gmail, Calendar, Drive, invoicing)
- Gmail, Google Calendar and Google Drive (all made by Google) let Claude draft client replies, schedule calls, and file deliverables.
- For invoicing, pick one: Stripe, PayPal (create_invoice / send_invoice), QuickBooks, Xero, Zoho Invoice, or Contra if you work there. All connect via Customize, then Connectors, then sign in to the service.
- Keep the connectors that send things (Gmail send_message, PayPal send_invoice) under confirmation. Remove unneeded connectors from scheduled tasks: by default "All of your connected… connectors are included".

### E. Invoice/PDF extraction on the API (Commercial Terms)
1. Create a Console organization at platform.claude.com.
2. Either buy credits, or (Max/Ultra only) link the plan's monthly API credits: claude.ai, then Settings, then Billing, then API credits, then "Link organization". You can claim after 7 days on the plan; credits expire monthly with no rollover; "You can't change the linked organization yourself".
3. Create an API key.
4. Use Claude Haiku 5.5 (`claude-haiku-5-5`) first and escalate hard documents to Sonnet 5.5 or Opus 5.5.
5. Use the Batch API (50% off) for non-urgent volume.

---

## 3. Claude plan comparison (claude.com/pricing, fetched 2026-11-28)

| Plan | Price | Claude Code | Usage | API credits included | Other notes |
|---|---|---|---|---|---|
| Free | $0 | No | "Limited" (5-hour and weekly) | No | Connectors: Yes. No "Hand off and schedule tasks". Projects up to 5 |
| Pro | **$20/mo monthly, or $17/mo on annual ($200 billed up front)** | Yes | 1x baseline; "at least 5x more usage per 5-hour session than Free" | No (not eligible) | Monthly or annual billing; Opus available |
| Max | **$100/mo** (billed monthly only) | Yes | **5x Pro**, every 5 hours and every week | **$100/mo** (API, Managed Agents, Agent SDK; not Claude Code) | Fable "up to half your weekly limit"; priority access |
| **Ultra** | **$200/mo** (billed monthly only) | Yes | **10x Pro weekly; "No 5-hour limit" for verified accounts** | **$200/mo** | "Everything in Max". **A plan named "Ultra" does exist.** The user's $200/mo is presumably Ultra (**UNVERIFIED**: check Settings > Billing) |
| Team Standard | $25/seat/mo monthly or $20 annual (2–150 seats) | Yes | more than Pro | pooled, $20/seat, cap $500 | Commercial Terms |
| Team Premium | $125/seat/mo monthly or $100 annual | Yes | 5x Standard | $100/seat, pooled, cap $500 | Commercial Terms |
| Enterprise | $20/seat/mo + usage at API rates, annual | Yes | usage-billed | not eligible | Commercial Terms |

Further facts from the pricing page:
- All paid plans can turn on "usage credits" to keep working "at standard API rates" after hitting limits.
- Claude Code shares one usage pool with chat.
- Downgrades take effect at the end of the billing period.
- The "Model training" row reads "Opt-out" for Free, Pro, Max and Ultra.

---

## 4. Terms findings (with quotes)

### Anthropic Consumer Terms (anthropic.com/legal/consumer-terms, effective Oct 8, 2025, current on 2026-11-28)
- **Scope.** The Consumer Terms govern Claude.ai and Claude Pro "and other products and services that we may offer for individuals". The page also says: "Our Commercial Terms of Service govern your use of any Anthropic API key… For clarity, this does not include Claude.ai or Claude Pro use for individuals or entities." The Claude Code legal page confirms that Consumer Terms cover "Free, Pro, Max, and Ultra users".
- **Commercial use of outputs is allowed.** The terms contain no general non-commercial restriction; only evaluation access is "for your personal, non-commercial use only". On ownership: "Subject to your compliance with our Terms, we assign to you all of our right, title, and interest—if any—in Outputs."
- **Automation restriction:** "Except when you are accessing our Services via an Anthropic API Key or where we otherwise explicitly permit it, to access the Services through automated or non-human means, whether through a bot, script, or otherwise." Anthropic's own features (cloud scheduled tasks, `claude -p`) are documented for subscription plans, which reads as permitted. **That reading is an interpretation, not stated text.** Third-party wrappers or bots driving a consumer login are not covered.
- **Client data warranty:** "By submitting Inputs… you represent and warrant that you have all rights, licenses, and permissions that are necessary". You need the client's permission before uploading their documents.
- **Training:** "We may use Materials… including training our models, unless you opt out of training through your account settings. Even if you opt out, we will use Materials for model training when: (1) you provide Feedback… or (2) your Materials are flagged for safety review".

### Claude Code legal and compliance (code.claude.com/docs/en/legal-and-compliance.md, fetched 2026-11-28)
- "Advertised usage limits for Pro, Max, and Ultra plans assume ordinary, individual usage of Claude Code and the Agent SDK."
- "OAuth authentication is intended exclusively for purchasers of Claude Free, Pro, Max, Ultra, Team, and Enterprise subscription plans and is designed to support ordinary use of Claude Code and other native Anthropic applications."
- "Developers building products or services that interact with Claude's capabilities, including those using the Agent SDK, should use API key authentication… Anthropic does not permit third-party developers to… route requests through Free, Pro, Max, or Ultra plan credentials on behalf of their users."
- In practice:
  - Doing your own client work in Claude Code on a subscription is ordinary use.
  - A pipeline you run *as a service for customers*, or a tool you give clients, should run on an API key.

### Anthropic Usage Policy (anthropic.com/legal/aup, effective Nov 12, 2026)
- Prohibits: "Engage in actions or behaviors that circumvent the guardrails or terms of other platforms or services". **Breaking Upwork's or Freelancer's automation rules with Claude is therefore also an Anthropic policy breach.**
- Prohibits: "Plagiarize or submit AI-assisted work without proper permission or attribution". This is directly relevant to freelance deliverables, so disclose AI use where the client or platform requires it.
- Prohibits: "Promote or facilitate the generation or distribution of spam". It also prohibits "Utilize automation in account creation or to engage in spammy behavior".
- Prohibits: "Resell, proxy, or otherwise provide access to Claude through unauthorized means, including services that route requests through consumer subscriptions".
- Agentic use: "Users are responsible for ensuring that agents they build or deploy, including actions those agents take through tools, browsers, or connected systems, comply with this Usage Policy."
- AI-disclosure rule: "consumer-facing chatbots or AI agents that communicate directly with external users must disclose" that users are talking to AI. This matters if Claude messages clients directly. Note that Upwork's AI-support guidance also says an agent should not "Impersonate you or hide that an AI agent is involved" (support.upwork.com /55751200524947).

### Data and training settings for consumer plans
Source: anthropic.com/news/updates-to-our-consumer-terms, published Aug 28, 2025, and privacy.claude.com/en/articles/10023580, dated March 16, 2026.
- The setting covers "Claude Free, Pro, and Max plans, including when they use Claude Code". Ultra is also listed as Opt-out on the pricing page.
- If you allow training, retention is **five years**. If not: "you'll continue with our existing 30-day data retention period."
- Raw connector content (e.g. Google Drive, MCP) is not used for training "though data may be included if it's directly copied into your conversation". Incognito chats are never used.
- Thumbs-up/down feedback stores "the entire related conversation… for up to 5 years".
- **For client data on a consumer plan:**
  - turn model training OFF (Settings, then Privacy);
  - never rate chats that contain client data;
  - consider Incognito for one-off documents;
  - check each client's NDA, since it may forbid third-party AI processing (**UNVERIFIED**, depends on contract).

### Anthropic Commercial Terms (API) (anthropic.com/legal/commercial-terms, effective Jun 17, 2025)
- "Anthropic may not train models on Customer Content from Services."
- "Customer (a) retains all rights to its Inputs, and (b) owns its Outputs."
- The terms permit use "to power products and services Customer makes available to its own customers and end users".
- API retention: "we automatically delete inputs and outputs on our backend within 30 days of receipt or generation", with exceptions: flagged content kept up to 2 years, Covered Models, and Files/Batch storage (privacy.claude.com/en/articles/7996866).
- Monthly API credits on Max/Ultra are under separate credit terms. They cannot be transferred: "Credits may only be used by the holder of the Anthropic account" (anthropic.com/legal/credit-terms).

### Upwork
- Automation: "Upwork defines bots and automated tools as any scripts, programs, or browser extensions that perform actions faster than a human." Also: "Even with an API key, some actions remain off-limits. Examples include spamming proposals or invites or scraping public or private data." Flag triggers include "Using OAuth2 tokens or session cookies from a browser or an official client in a script or bot" and "background polling that resembles scraping" (/43342677368467, upd. 2026-11-02).
- MCP: "Your use of Upwork MCP must follow the Upwork API and MCP Terms of Use" (upwork.com/legal#apimcpterms). **The full text is UNVERIFIED (403).** Enforcement: "Upwork can throttle, suspend, or terminate your MCP access. See Section 7".
- API key: "Upwork API is available for personal and internal use only. Commercial use isn't supported."

### Freelancer.com
- Developer docs: "If you are planning on building a bot that bids automatically on behalf of your customers (paying or otherwise), please reconsider. This is the most common prohibited integration that we see, and it will not be approved (exceptions are sometimes made for internal tools made by an agency for use by themselves)." The docs also prohibit "Spammy" integrations, meaning those "that result in spamming bids".
- User Agreement §33 (last modified 05 June 2025): "You agree that you will not use any robot, spider, scraper or other automated means to access the Website via any means, including for the avoidance of doubt access to our API or application programming interface, for any purpose without our express written permission." **This clause conflicts with the API T&Cs**, which grant "a limited… license to use the API to develop, test, and support any software application". Treat authenticated automation as needing written permission until Freelancer says otherwise.

---

## 5. API cost estimate: invoice/PDF extraction, per 100 invoices

Prices are from platform.claude.com/docs/en/about-claude/pricing.md and claude.com/pricing (2026-11-28), per million tokens:

| Model | Input | Output | Batch API |
|---|---|---|---|
| Haiku 5.5 (prompts ≤100K) | $0.10 | $0.50 | 50% off |
| Sonnet 5.5 | $2 | $10 | 50% off |
| Opus 5.5 | $4 | $20 | 50% off |

All three support PDF input (pdf-support docs).

Token model, from platform.claude.com/docs/en/build-with-claude/pdf-support.md:
- Each page costs "typically 1,500–3,000 tokens" of text, plus a page image of "at most 1,568 visual tokens".
- **Assumptions (mine):** about 1,000 prompt/schema tokens per request, and 1,000–3,000 output tokens (JSON plus thinking, which cannot be turned off on Opus 5.5).

| Scenario | Input tok / invoice | Output tok | Haiku 5.5 / 100 | Sonnet 5.5 / 100 | Opus 5.5 / 100 |
|---|---|---|---|---|---|
| Low: 2 pages, 1,500 text tok/page | 7,136 | 1,000 | **$0.12** (batch $0.06) | $2.43 (batch $1.21) | $4.85 (batch $2.43) |
| Mid: 3 pages, 2,250 text tok/page | 12,454 | 2,000 | **$0.22** (batch $0.11) | $4.49 (batch $2.25) | $8.98 (batch $4.49) |
| High: 5 pages, 3,000 text tok/page | 23,840 | 3,000 | **$0.39** (batch $0.19) | $7.77 (batch $3.88) | $15.54 (batch $7.77) |

What this means:
- Even Opus 5.5 at the high end is about $15.50 per 100 invoices.
- Max's included $100/month in API credits would cover roughly 640 or more high-end Opus invoices, or about 25,000 or more high-end Haiku invoices, per month (simple division).
- Real invoices are often text-sparse, so actual cost may be lower. Measure with `count_tokens` on real samples before quoting clients.

---

## 6. Cheapest Claude setup that could run this work (analysis)

- **Upwork connector:** works on any plan, Free included (per Upwork).
- **Claude Code and cloud scheduled tasks:** need **Pro ($20/mo, or $17/mo annual)** at minimum.
- **Invoice extraction for clients:** a separate pay-as-you-go API key, probably a few dollars per month at the volumes above. This keeps client data under the Commercial Terms (no training) rather than the Consumer Terms.
- **Candidate minimum:** Pro plus an API key, about $20–25/mo. Whether Pro's usage limits are enough for daily Claude Code work is **UNVERIFIED**. Anthropic publishes multipliers, not hours.
- **Middle option:** Max at $100 gives 5x Pro usage and includes $100/mo in API credits. If the API need is real, Max costs nothing beyond that API spend. Moving from Ultra ($200) to Max saves $100/mo.

---

## 7. Unverified items and gaps
1. **Upwork API and MCP Terms of Use** (upwork.com/legal#apimcpterms), including Section 7: not readable (HTTP 403). The rules above come only from the help center.
2. **upwork.com/ai/mcp page** (exact tool list, Claude Code command, per-tool confirmation settings) and the Upwork press release of Aug 10, 2026: 403. Known only from search snippets.
3. **Upwork GraphQL scope names** (e.g. "Read marketplace Job Postings") and whether the API can submit proposals: developer docs returned 403. The scope name comes from a third-party SDK only.
4. Whether **Freelancer.com §33** (written permission for any automated access, API included) is enforced against personal-token use: not established.
5. **Fiverr ToS §8.8** wording: only from a search snippet (fiverr.com 403). No official seller API was confirmed or ruled out.
6. **Contra MCP**: absent from the parsed Claude directory snapshot (only 831 of the listed connectors were parsed). Its exact server URL, tool list and Contra's MCP terms were not checked.
7. **PeoplePerHour and Guru**: no official API found. Not finding one does not prove none exists. The data source of the community PPH MCP is unknown.
8. **Maintenance status of community MCP servers**: the GitHub API and pages were blocked here. Only registry publish dates were seen. The official `upwork-corp/upwork-mcp` repo is behind Upwork SSO.
9. **Gmail and Calendar connectors on the Free plan**: plan availability per connector was not confirmed.
10. **Which plan the user's $200/mo actually is** (Ultra, or a legacy tier): check claude.ai Settings > Billing.
11. **Pro usage sufficiency**: there are no published hour or message figures.
12. **Freelancer Plus price**: not shown in the help center article.
13. **Invoice token counts**: these are documentation ranges plus my assumptions for prompt and output size. They are not measured.
14. Whether Anthropic regards subscription-authenticated cloud scheduled tasks as "explicitly permitted" automated access under Consumer Terms §3. They are documented for Pro and above, but no explicit statement was found.
15. Consumer Terms version history after Oct 8, 2025: the page showed that date as effective. Version history was not opened.
