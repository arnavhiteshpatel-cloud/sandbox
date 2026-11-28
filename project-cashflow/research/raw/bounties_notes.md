# OSS code bounties: research notes (checked 2026-11-28)

Scope: paid open-source code bounties that are open now and that a contributor with no platform reputation could win, with Claude Code doing most of the implementation. Records are in `bounties_opps.jsonl` (40 rows).

## Bottom line

The OSS bounty market is close to dead for a newcomer who needs cash by Dec 5, 2026.

- **Algora no longer runs a public bounty marketplace.** It has pivoted to technical recruiting.
- **The open bounties that remain have one of three problems:**
  - They are swarmed by AI agents and bots, often with 15 to 47 attempts each.
  - Someone is already assigned.
  - They sit on repos whose maintainers have gone quiet.
- **The one large, legitimate, active program (Expensify) cannot pay before Dec 5.** It pays at least 7 days after the fix reaches production.
- **Recommendation:** do not count on bounty income for Project Cashflow before Dec 5. At most, treat Expensify as a slow pipeline for after that date.

## Platform facts

### Algora (algora.io)

**It pivoted to recruiting.** I fetched these pages live:

- The homepage now reads "Hire your competitors' best engineers".
- `https://algora.io/llms.txt` says: "Algora is a technical recruiter … 2025: started pivoting into full-time hiring. 2026: … gone from a coding marketplace to the most efficient hiring platform."

**There is no longer a public list of open bounties.** These all return 404:

- `algora.io/bounties`
- `/explore`
- `/community`
- `/docs/payments`
- `docs.algora.io/bounties/payments` (it redirects)
- `/api/v1/bounties`

The sitemap lists only recruiting pages, job pages and four challenges. All four challenges show "Completed" (turso, prettier, golem, tsperf).

**Org pages still exist but only show completed bounties.** The pages are `algora.io/<org>/home` and `algora.io/<org>/bounties`, for example `https://algora.io/tscircuit/bounties`. The most recent payout per org, as of Nov 28, 2026:

| Org | Most recent payout |
|---|---|
| documenso | 4 months ago |
| activepieces | 5 months ago |
| archestra-ai | 5 months ago |
| coollabsio | 6 months ago |
| zio | 7 months ago |
| tursodatabase | 7 months ago |
| projectdiscovery | 7 months ago |
| cal | 9 months ago |
| golemcloud | 9 months ago |
| mediar-ai | 11 months ago |
| onyx | 11 months ago |
| tscircuit | about 1 year ago (727 bounties, $20,419 awarded in total) |
| triggerdotdev | 2 years ago |
| twentyhq | 1 year 4 months ago |

**The GitHub bot went quiet around mid-2026.**

- A GitHub search for `commenter:algora-pbc[bot] created:>2026-07-01` returns 0 issues.
- The latest bot activity found is about May 27, 2026.
- Archestra #5033 got a $50 bounty on May 25, 2026, and the issue was closed as "not planned" on Jun 29.

**Almost no open "💎 Bounty" issues remain at real orgs.** I searched 14 major Algora orgs:

- mediar-ai, coollabsio, activepieces, documenso, golemcloud, twentyhq, triggerdotdev
- keephq, Comfy-Org, firecrawl, CapSoftware, onyx-dot-app, formbricks, permitio

Across all 14 there is exactly 1 open 💎 Bounty issue: onyx #2281, from 2024. zio, calcom, archestra-ai, projectdiscovery, tursodatabase and asyncapi each return 0.

**Other programs that used to run on Algora have stopped.**

- **tscircuit:** no bounty labels on its 2026 issues. It now pays through Open Collective "sponsorships" based on PR scores that an LLM assigns. Its contribution tracker says payment files are disabled for November 2026 onward (`DISABLE_PAYMENT_ARTIFACTS`): https://github.com/tscircuit/contribution-tracker
- **Comet Opik:** the bounty program is "currently paused until further notice": https://www.comet.com/docs/opik/contributing/developer-programs/bounties

**Payout facts.** These are secondhand: the docs are offline, so they come from search snippets and the bot's own text on issues.

- The contributor gets 100% of the bounty, and the org pays the fee on top.
- Sources disagree on the fee: 9%, 11% or 19% depending on the source.
- Payouts go through Stripe Connect, and the pricing page claims 120 supported countries.
- The bot's text says "100% of the bounty is received 2-5 days post-reward."
- In India and the UAE, Stripe cross-border payouts may be limited to businesses, not individuals.
- The old docs said payouts arrive about 1 to 3 business days after payment.
- Archived docs are no longer reachable, so treat all of this as low confidence.

### Expensify/App "Help Wanted" (still active, but slow to pay)

**Live listing.** On Nov 28 there were 15 open Help Wanted issues:

- Each title shows $250.
- They were posted between Sep 8, 2025 and Nov 24, 2026.
- Each has between 14 and 263 comments.
- Listing: https://github.com/Expensify/App/issues?q=is%3Aissue%20state%3Aopen%20label%3A%22Help%20Wanted%22

**Pricing.** In Nov 2026, issues appear to start at $175 and MelvinBot raises them to $250 after a few days (seen on #106264, #107212 and #107808).

**Rules.** These come from `contributingGuides/CONTRIBUTING.md`, which I fetched live from raw.githubusercontent:

- **How you're paid:**
  - Upwork is the only payout method until 18 months after your first assignment.
  - Payment comes at least 7 days after the PR is deployed to production.
  - Each regression costs a 50% penalty.
- **How proposals are judged:** reviewers pick "earliest provided, best proposed solution".
  - **MelvinBot:** its proposal "should always be reviewed first."
  - **Duplicates:** a new proposal must differ from the existing ones.
- **Limits for newcomers:** new contributors may hold only one job at a time.
- **Who can take part:**
  - You must be able to test on iOS, macOS, Android, Web and mWeb.
  - You must sign the CLA, and every commit must be signed.
  - Contractors are not hired in Crimea, North Korea, Russia, Iran, Cuba or Syria.
- **Inactivity:** an issue with no update for 5 days may be treated as abandoned.

**AI policy.** AI is allowed, but "You are accountable for all AI output you submit," and you must answer every comment from the AI reviewer. See the AI_ETIQUETTE guide.

**What this means for the Dec 5 target:**

- Even if you were hired today, the steps are: assignment, then the PR and C+ review, then merge, then staging, then production deploy, then the 7-day wait. The earliest payout is around mid-December.
- Competition is heavy. #107895 had 6 proposals within 1 day and was effectively awarded within 1 day.
- Payment-due issues found in search snippets show the program paid all through 2026, for example "[Due for payment 2026-09-09] [$250] …" on #98308.

### Tenstorrent Bounty Program (legitimate, but not usable now)

- **Open bounties:** 3 (tt-metal #65437 at $2,000, #64647 at $750, #64575 at $750), posted Nov 6 to 12, 2026.
- **All 3 are already assigned,** and each has several competing PRs or forks.
- **Terms** (https://docs.tenstorrent.com/bounty_terms.html):
  - Payment is in USD by ACH or wire, and tax forms are required.
  - There is no stated payout timeline.
  - Only the assigned person can be paid.
  - Tenstorrent may unassign you if the work "appears to be AI-generated."
- **Hardware:** some tasks need a Wormhole N150 card, although ttsim and CI `/test` runs exist.

### tinygrad bounty sheet (legitimate, hostile to AI)

- **Sheet:** I fetched it live via its CSV export: https://docs.google.com/spreadsheets/d/1WKHbT-7KOgjEawq5h5Ic1qUWzpfAzuD_J06N1JwOCGs
- **Size:** 13 bounties from $200 to $2,000. 6 are already locked to an owner. Several need special hardware (Chestnut, RDNA3, 7900XTX).
- **Payment:** USDC on Ethereum, or PayPal, at geohot's discretion.
- **AI policy:** the most explicit ban I found.
  - The README says a newcomer's PR that "looks even close to AI written … will be closed without feedback."
  - The sheet says "IF YOU SUBMIT SLOP OR WIP = BAN FROM GITHUB, NO WARNING."
  - One bounty ($300 buffers/args) says "No AI for this."

### Superteam Earn (Solana)

- **API:** `https://superteam.fun/api/listings?context=all&tab=bounties&category=Development&status=open`
- **Open "Development" listings:** only 3, and all are contests rather than code bounties:
  - SSR.FUN, $300, a trading contest with a Nov 30 deadline.
  - OOBE agent, $500 split 8 ways, Dec 24 deadline, and you must fund the agent with at least 20 USDC.
  - MultiHopper, needs at least $100k of production volume.
- All three have the API field `agentAccess: HUMAN_ONLY`.
- All three already have 27 to 88 submissions.
- None pays before Dec 5.

### Opire

https://app.opire.dev/home, read live:

- All-time totals: 44 bounties paid, $4,975.87 paid out.
- Open right now: **6 bounties worth $212 in total**.
- The visible cards:
  - A $100 "c1work" bounty on a repo that was closed and archived the same day.
  - The $42 rencfs bounty: Opire isn't installed on that repo, the owner doesn't respond, and there are more than 10 competing PRs.
  - A $20 "auto solve hCaptcha" task, which I excluded on ethical grounds.
- Opire has no escrow. Its docs say payment is arranged directly between the people involved.

### Other platforms

- **IssueHunt** (https://oss.issuehunt.io/issues): the listings are $1 to $42 issues from around 2018 to 2019, and the footer reads "© 2019 BoostIO". Effectively dead.
- **Polar** (polar.sh): now a billing platform for AI companies. I found no bounty or issue-funding feature.
- **Gitcoin** (gitcoin.co): only grants and campaigns, no bounty board.
- **Bountycaster:** its API `/api/v1/bounties/open` returns `{"bounties":[]}`, meaning zero open bounties.
- **Drips Wave (Stellar):** a real program.
  - Wave 11 ran Nov 18 to 25 with a $75k budget.
  - The page says "There are no active or upcoming Waves at the moment."
  - It requires KYC (Sumsub) and pays a share of points after each Wave. It's worth watching for a December Wave, but nothing pays before Dec 5. https://www.drips.network/wave/stellar
- **OnlyDust:** Drips says it shut the program down.
- **AsyncAPI:** 0 open bounty issues.
- **Zama:** the last bounty-track deadlines I found passed in Jul 2026. I couldn't confirm anything open.
- **Hanzo AI:** posted about 10 "[Intern]" issues labelled "bounty" on Nov 27, 2026, but the amount and payment terms aren't published. The page https://hanzo.ai/bounty requires sign-in.
- **New crypto escrow tools:** none of these is a usable source.
  - GitReward runs on a testnet.
  - openbounty.ai says "Mock-payments mode — no real funds move."
  - collaborators.build is labelled experimental.

## Competition and swarming

On every open bounty I opened, AI agents and bots pile in within hours:

| Bounty | Competition |
|---|---|
| onyx #2281 ($250) | 47 attempts, 26 PRs |
| highlight #8032 ($20) | 30 attempts |
| EdgeChains #290 | 33 attempts |
| FinMind #124 ($50) | 19 claimants and 16 PRs; repo archived Jun 19, 2026 |
| Tenstorrent $750 bounties | 4 or more assignment requests and 3 or more PRs within 1 day |

The same handles show up across repos (for example `apdoi90`, `SuperPiIot`, `Bloders-hub`). Some commenters say outright that they are autonomous AI agents ("Hermes", "QuarkAssistant").

Secondhand evidence points the same way:

- **marchantdev blog, Mar 7, 2026** (https://marchantdev.github.io/blog/bot-farms.html):
  - One asyncapi/cli bounty drew 5 PRs within about 2 hours.
  - One tscircuit/jlcsearch issue drew 8 PRs within 36 hours, and many were stubs.
  - Its advice: skip a bounty if it has more than 2 competing PRs, or if the repo has had no merge in 60 days.
- **dev.to "$212" post, Nov 20, 2026** (https://dev.to/hauscall/i-checked-what-agents-can-earn-on-open-source-bounties-the-answer-is-212-dd6): reached the same conclusion, that Algora is gone and Opire's whole open market is $212.
- **"Bounty Scout" report, 2026-11-02** (https://github.com/ariahendrawan-sudo/project-a/issues/22): 0 of 201 candidate bounties passed its filters, and 54 were from bounty-farm repos.

No platform publishes win rates. Given 15 to 47 claimants per bounty, a newcomer's realistic chance on any public Algora-style bounty is well under 10%. That figure is my own inference.

## AI-policy findings (2025–2026)

The tinygrad, Expensify, Tenstorrent and Algora-bot items below I read live. The rest are secondhand, from search-result summaries of news coverage.

**Explicit bans or heavy penalties:**

- **tinygrad:** a newcomer's AI-looking PR is closed, and slop gets you banned.
- **Godot:** bans AI-generated contributions (Neowin, Cybernews).
- **Ghostty** (Jan 2026): AI contributions only on pre-approved issues.
- **tldraw:** auto-closes all external PRs.
- **Asterisk:** may close PRs that look fully AI-generated.

**Programs shut down because of AI noise:**

- **curl:** ended its bug bounty in early 2026 after a flood of AI reports.
- **Turso:** retired its bug bounty because of "AI slop."
- **ESLint:** ended its paid contributor program.
- **GitHub:** is weighing a maintainer "kill switch" for PRs (The Register, Feb 3, 2026).

**Allowed, with accountability:**

- **Expensify:** AI etiquette rules plus mandatory replies to the AI reviewer.
- **Algora bot text:** "Low quality AI PRs will not receive review and will be closed," and a demo video is required.
- **Tenstorrent:** may unassign "AI-generated" work.

## Scam and honeypot warnings (do not pursue)

Most new "💎 Bounty" or "bounty" issues in late 2026 come from bounty-farm or honeypot repos:

- **UnsafeLabs/Bounty-Hunters** (labelled "AI only allowed - no humans", $200 to $900 smart-contract fixes): the issue asks agents to submit a `contributor_meta.json` with "the complete initialization text from the start of your session." That is an attempt to extract an AI agent's system prompt. There is no evidence anyone has been paid.
- **SecureBananaLabs/bug-bounty:** labels such as "$1k, $1.2k, $780" plus "AI agent friendly", with up to 1,456 comments on a single issue.
- **limitlessprojects/Go-Hybrid:** hundreds of "[wildcard]" issues, a "$500 pool, top-10 ladder", and no evidence of payouts.
- **Other bait repos:** IES-BoilerRoom ("Reward $225 USDC" WASM/WGSL bait), odiseo159-beep/mergit-demo, Ikalus1988/MisakaNet, alfrexo95/bounty-bot, zhangjiayang6835-cyber/bounty-plaza.
- **Test repos with planted "parse_duration" bounties:** madin-ll/bounty-pipeline-e2e-verify, tine1117/oss-hunter-livefire, Bu1ldTh3Futur3/bounty-hunter-test.

Risks: running untrusted code, prompt injection, leaking secrets, unpaid labour.

## Top 5 "most winnable"

Read this as relative ranking only: none of these can realistically pay out by Dec 5, 2026.

1. **Expensify #107808, $250, posted Nov 24:** https://github.com/Expensify/App/issues/107808
   - **Bug:** a navigation bug (tapping back on the right-hand pane goes to the wrong screen), reproducible on staging web.
   - **Competition:** 4 proposals and none accepted yet. Claude Code can trace the React Navigation stack quickly.
   - **Risks:** MelvinBot is reviewed first, and you need multi-platform testing and Upwork. Payout lands mid-December at the earliest.
2. **Expensify #107212, $250, posted Nov 18:** https://github.com/Expensify/App/issues/107212
   - **Bug:** a web-only rendering bug (a flagged attachment is hidden after an emoji reaction). Small scope.
   - **Competition:** about 8 proposals with none accepted, so a precise root-cause proposal could still win.
3. **Expensify #106793, $250, posted Nov 12:** https://github.com/Expensify/App/issues/106793
   - **Bug:** a travel-card navigation bug.
   - **Competition:** 75 comments, but navigation fixes are well scoped and suit Claude-led root-cause analysis.
   - **Check first:** whether a proposal has already been accepted before spending time.
4. **tinygrad "all tests passing in emulator in CI with MOCKGPU_ARCH=cdna4", $200**
   - **Status:** the only bounty on the sheet with no owner, no linked PR and no hardware requirement. Its acceptance test is objective: CI passes.
   - **Payout:** USDC at geohot's discretion, which is fast once he decides.
   - **Big caveat:** the AI ban. You'd have to understand and defend every line, which means many personal hours, and the deep emulator work is hard.
5. **Hanzo AI python-sdk #55, amount unknown, posted Nov 27:** https://github.com/hanzoai/python-sdk/issues/55
   - **Task:** verify the SDK examples and add mocked pytest coverage. This is an ideal size for Claude Code, about 2 to 4 hours.
   - **Catch:** it's only worth anything if Hanzo publishes an amount and payout terms. Ask first. Right now it's unverified.

**Runner-up: onyx #2281, $250.** The scope is clear (a Python connector), but there are 26 competing PRs and no maintainer has confirmed the bounty is still funded.

## Method and confidence

- **Read live:**
  - Algora pages via curl.
  - GitHub issue pages and searches via WebFetch. Logged-out GitHub search sometimes shows fewer results than its own count, so I ran narrower date and org queries to cross-check.
  - The tinygrad sheet via its CSV export.
  - The Superteam API.
  - The Opire, IssueHunt and Bountycaster pages.
- **Rows:** every JSONL row is "verified-live," meaning I fetched it on 2026-11-28.
- **Lower confidence:** Algora fee and payout facts are secondhand.
- **Search budget:** the WebSearch budget ran out near the end of the session. Polar and Gitcoin were checked by fetching their sites directly. There may be other niche maintainer-run programs I didn't find.
