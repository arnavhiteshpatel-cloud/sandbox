# Project Cashflow: executive action plan
*As of Sat Nov 28, 2026. Decision date: Sat Dec 5, 2026.*

## Bottom line
1. **Buyers who pay for Claude-doable work exist and are reachable today.** Upwork is the best channel: it has the most narrow data, automation and fix jobs, and an **official Claude connector** that drafts proposals for you to confirm. PeoplePerHour is a cheap second channel (15 free proposals a month). A handful of small agencies publicly want contractors.
2. **The bottleneck is still acquisition, not delivery.** On Freelancer.com, relevant jobs have a **median of 116 bids**. The zero-reputation shortcuts we hoped for are gone: **Algora has shut down its bounty marketplace** (it's now a recruiting firm, verified), audit contests are closed to newcomers, and hackathon prizes pay in 2027.
3. **Realistic December outcome (base case): one or two small paid jobs, about $140 net, for about 13 hours of your time.** That doesn't cover a $200 plan. It does cover Pro ($20/month, which includes Claude Code), and it starts the reviews that make month 3 plausible: base case about $680/month net for about 20 hours.
4. **Preliminary renewal call: don't renew Ultra at $200 on Dec 5 unless Level 3 commitments worth ≥ $500/month appear by then.** Default to **Pro**, and move to Max only if Pro's limits actually block paid work. See `RENEWAL_DECISION_REPORT.md`.

The only way to beat the base case this week is volume plus speed: 20–28 well-targeted Upwork proposals, replies within hours, and a sample-first offer that removes the risk of hiring a no-review freelancer.

## Your action queue (everything that needs you; about 6–7 hours this week)
| # | When | Action | Time | Where |
|---|------|--------|------|-------|
| 1 | Today | Answer 4 facts: country/time zone; confirm you're 18+ (all platforms require it); which marketplace accounts you already have; which languages you can personally review code in | 5 min | Reply in this chat |
| 2 | Today | Decide where this workspace lives. It's committed locally on branch `claude/cashflow-income-validation-5u63xl` of **sandbox, a public repo**. Pushing would publish the drafts and agency list. Options: push as-is, push without `applications/` + `agencies/`, or keep local and download | 1 min | Reply in this chat |
| 3 | Today/Sun | Create or finish your Upwork profile from `applications/00_POSITIONING_AND_PROFILES.md`. Fill the `[NAME]` / `[OPTIONAL]` facts, upload the 3 `portfolio/*/output/preview.png` | 30–40 min | upwork.com |
| 4 | Today/Sun | Connect Upwork to Claude: `claude.ai/directory/upwork` → Connect. Buy Connects only if asked (≤ $15 first, $30 cap) | 5 min | claude.ai |
| 5 | Sun | Create a PeoplePerHour profile. Look over the Svelte repo, then submit **P1** | 30 min | peopleperhour.com |
| 6 | Sun/Mon AM | Approve and send agency messages **A1** (Chek Creative) and **A2** (Lazy Dog Digital). Optionally fill the A3/A4 forms | 20–45 min | your email |
| 7 | Mon–Thu | Daily Upwork routine: paste the prompt from `applications/01_UPWORK_DAILY_PLAYBOOK.md`, review 5–7 drafts, `submit #n`. Day 1 also checks whether U1–U6 are still open | 20–30 min/day | claude.ai + connector |
| 8 | As they happen | Reply to buyers within hours. Paste the thread to Claude Code here → `toolkit/new_job.py` → build, QA, deliver | ~1.5 h per job | this repo |
| 9 | Ongoing | Log submissions, replies, money and hours in `tracking/cashflow_tracker.xlsx` | 2 min each | tracker |
| 10 | Sat Dec 5 | Fill the evidence table in `RENEWAL_DECISION_REPORT.md` (or ask Claude to) and choose the plan | 15 min | — |

Spend cap this week: **≤ $30 Connects**. Freelancer.com ($20 account balance needed to bid) is optional and not recommended.

## Schedule
| Dates | Focus | Exit test |
|-------|-------|-----------|
| Nov 28–29 | Setup (profiles, connector), P1, agency emails | Profiles live, ≥ 3 applications sent |
| Nov 30 – Dec 2 | Upwork volume: 5–7 fresh proposals a day; PPH 1–2 a day if good ones appear | ≥ 15 proposals; first replies (Level 1) |
| Dec 3–4 | Convert: scope calls, sample-first milestones, deliver anything funded | ≥ 1 funded milestone (Level 3) is the goal |
| Dec 5 | Renewal decision from logged evidence | Plan chosen by the rules in the renewal report |

## What I (Claude) do next, without needing approval
- When you share a buyer thread or files: scaffold the job, build, run QA, draft the reply and delivery note.
- Re-run the Freelancer/PPH scanners (`toolkit/scan_*.py`) and re-rank on request. They're read-only.
- Extend the toolkit only when a real job needs it.

## What's in the workspace
| Deliverable | File |
|-------------|------|
| Opportunity database (236 relevant of 750+ scanned, ranked) | `opportunities/opportunity_database.xlsx` |
| Recurring income shortlist | `reports/RECURRING_INCOME_SHORTLIST.md` |
| Agency partner database (26, evidenced) | `agencies/agency_partner_database.xlsx` |
| Application queue + profiles + playbook + outreach | `applications/` |
| Portfolio (3 demos, synthetic data) | `portfolio/` |
| Fulfilment toolkit (tested) | `toolkit/` |
| Income tracker + pipeline + scenario model | `tracking/cashflow_tracker.xlsx` |
| Renewal decision report | `reports/RENEWAL_DECISION_REPORT.md` |
| Research summary (findings + sources) | `reports/RESEARCH_SUMMARY.md` |
| Continuity handoff | `HANDOFF.md` |
