# Upwork daily playbook (about 20–30 minutes a day, Nov 30 – Dec 4)

Why Upwork first: it has the most narrow, Claude-doable buyer posts of any source we checked, and an **official Claude connector** (Upwork help article "How to use Claude with Upwork", updated 2026-10-29). With the connector, Claude can search jobs, draft proposals, and submit them **after you confirm each one**. Accepting offers and funding milestones stay on upwork.com. Upwork's rules ban unattended bots, so you confirm every submission yourself.

## One-time setup (≈45 min, you)
1. Create or finish your Upwork freelancer profile with the text in `00_POSITIONING_AND_PROFILES.md`. Upload the 3 portfolio images. Complete ID verification if prompted (Upwork can require it within 7 days of a proposal).
2. If Upwork asks you to buy Connects before your first proposal: buy **$15 (100 Connects)** first. Don't buy more until you've seen what proposals actually cost. Budget cap for this test: **$30 of Connects**.
3. Connect Upwork to Claude: open `claude.ai/directory/upwork` → **Connect** → approve permissions. (Or Customize → Connectors → search "Upwork".)
4. Set up a Claude **Project** named "Cashflow" and paste in `00_POSITIONING_AND_PROFILES.md` and this file, so each daily chat starts with the rules.

## Daily routine (in a claude.ai chat with the Upwork connector on)
Paste this prompt:

```
Using the Upwork connector, search for jobs posted in the last 24 hours that match any of:
"PDF to Excel", "data extraction", "invoice", "Google Sheets", "Excel automation", "Apps Script",
"data cleaning", "remove duplicates", "CSV", "web scraping", "Python script", "weekly report",
"Shopify theme fix", "WordPress fix", "Zapier fix", "Make.com".

Keep only jobs that: are fixed-price ≥ $40 or hourly ≥ $20; have fewer than 20 proposals; have a
payment-verified client; have clear scope I can finish in ≤ 3 hours of my own time; and do NOT forbid AI.
Drop: academic work, account renting, scraping behind logins or of personal data, calling or
appointment setting, anything needing credentials I'd have to keep long-term.

Rank the survivors by: chance I can win as a new profile, then value, then repeat-work potential.
For the top 6, show: title, link, budget, proposals so far, client spend/hire rate, Connects cost,
a one-line verdict, and a draft proposal following my positioning rules (≤ 140 words, open with
their specific problem, state exactly how I'd do it, one sample-first offer, one or two
scoping questions, the AI-disclosure sentence, a concrete price and turnaround).
Do not submit anything until I reply "submit #n".
```

Then, for each draft:
- [ ] Read it. Delete anything you couldn't truthfully defend in a call.
- [ ] Check the Connects cost. Skip anything over 16 Connects unless it's clearly ideal.
- [ ] Reply `submit #n`, then log it in `tracking/cashflow_tracker.xlsx` → Pipeline (Stage = Submitted, Level 0).

**Target:** 5–7 proposals a day for 4 days ≈ 20–28 proposals. Model base case: 4% → about 1 hire.

## When a client replies (Level 1–2)
- Reply within a few hours. Response speed is the biggest edge a new profile has.
- Ask for 1–3 sample files. Propose a small first milestone ("sample + full batch" or a fixed price).
- Paste the thread into Claude Code in this repo: `python3 toolkit/new_job.py ...`, then build, QA and draft the reply.
- **Never** move payment off-platform. Never start work before a milestone is funded (that funded milestone is Level 3).

## What not to do
- No copy-paste proposals: Upwork and buyers both detect them.
- Don't auto-submit, and don't run the connector in an unattended loop.
- Don't accept work where the buyer forbids AI tools, or where you can't verify the result.

## The queue item that already exists
The indexed Upwork listings in `02_APPLICATION_QUEUE.md` (items U1–U6) were seen only in search snippets dated Nov 2–23. On day 1, ask Claude (with the connector) to open each URL and confirm it's still open before using its draft.
