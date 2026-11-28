> **SUPERSEDED (2026-11-28).** This v1 report assumed downgrading the Claude plan was acceptable. It isn't: the owner keeps the $200 plan for other businesses. The replacement is the profitability and resource-utilisation framework in `FINAL_MONETIZATION_RECOMMENDATION.md` (§ Decision framework). Kept for history only.

# Renewal decision report: should the $200 Claude plan be renewed on Dec 5?
*Prepared Nov 28, 2026 (evidence Level 0). Update the evidence table on Dec 5; the decision rules below are fixed in advance so the outcome can't be rationalised afterwards.*

## Plan facts (claude.com/pricing, fetched 2026-11-28)
| Plan | Price | Claude Code | Usage | Monthly API credits |
|------|-------|-------------|-------|---------------------|
| Pro | $20/mo ($17/mo annual) | Yes | 1× | none |
| Max | $100/mo | Yes | 5× Pro | $100 |
| **Ultra** (presumably your current $200 plan; check Settings → Billing) | $200/mo | Yes | 10× Pro weekly, no 5-hour limit for verified accounts | $200 |

What the work actually needs:
- Everything in this workspace (scanners, extraction, cleanup, reports, proposal drafting) is light Claude Code and chat work. The Upwork connector works on **any** plan, including Free.
- API-based extraction for client documents costs cents to a few dollars per 100 invoices at our volumes. Max's $100 or Ultra's $200 of API credit is only worth anything if you'd otherwise buy that API usage.
- Untested assumption: Pro's usage limits are enough for ~10–15 hours a month of client work. We'll learn this on the first paid job. If Pro throttles paid work, that is the trigger to move to Max.

Terms that matter (from the research):
- Consumer plans cover individual use of Claude Code. A pipeline that processes customers' documents as a service should use an **API key** (commercial terms, no training on data).
- Disclose AI assistance to clients. Upwork recommends it, PeoplePerHour requires it for mainly-AI Offers, and Anthropic's usage policy expects it.

## Model (estimates, not evidence)
From `tracking/cashflow_tracker.xlsx` → Scenarios. Hours are your personal hours, including applications.

| Month | Scenario | Net before Claude | Hours | After Ultra $200 | After Max $100 | After Pro $20 | $/h after Pro |
|-------|----------|------------------:|------:|------:|------:|------:|------:|
| Dec | conservative | $19 | 9 | −$181 | −$81 | −$1 | ~$0 |
| Dec | **base** | **$140** | 13 | **−$60** | $40 | **$120** | $9 |
| Dec | optimistic | $457 | 18 | $257 | $357 | $437 | $24 |
| Month 3 | conservative | $90 | 12 | −$110 | −$10 | $70 | $6 |
| Month 3 | **base** | **$679** | 20 | $479 | $579 | **$659** | $34 |
| Month 3 | optimistic | $1,646 | 28 | $1,446 | $1,546 | $1,626 | $58 |

Your target ($500–1,000/month before Claude, ≥ $300 profit after Claude, ≤ 10–15 hours) is **not reachable in December on any realistic scenario**. It becomes reachable around month 3 if reviews and repeat clients compound, and even then the base case needs about 20 hours. Cutting proposal volume once repeat work exists is what brings hours down.

## Decision rules for Dec 5 (agreed in advance)
| Evidence on Dec 5 | Plan for the next month |
|-------------------|-------------------------|
| **Level 0–1**: no commitments (replies at most) | **Pro ($20).** Keep running the playbook for 2–4 more weeks at low cost. Re-decide at the first paid job. |
| **Level 2**: scoping or price talks, no funded work | **Pro.** Upgrade only if a specific contract needs more capacity than Pro gives. |
| **Level 3**: funded milestones or committed work totalling < $500/month | **Pro** by default; **Max** only if Pro limits slowed the paid work. |
| **Level 3–4**: commitments or payments ≥ $500/month, plus a credible repeat path, with ≤ 15 h/month | **Max ($100)**. Ultra only if Max's limits demonstrably blocked paid work in the trial month. |
| Any level, but cumulative hours spent per $ earned below about $15/hour after expenses | Reconsider the whole approach. Note: the non-Claude benchmark below pays more per hour. |

**Preliminary recommendation (Level 0 today): do not renew at $200. Move to Pro on Dec 5 unless the evidence table below says otherwise.** Ultra's main advantages (higher limits and $200 of API credit) don't bind for this workload at this scale.

## Non-Claude benchmark (for honesty about your time)
The best-paying "contract" work we saw in every source was AI-training and evaluation work for humans: Cocient lists $60–150/hr, OpenTrain $30–100/hr (HN, Nov 2026). Most of it is US-only and requires real expertise, and **using AI to do that work is against those platforms' rules**, so it does nothing to justify a Claude subscription. It's still worth knowing: if your goal is simply the best return on your hours, that may beat freelancing with Claude in month 1.

## Evidence table (fill on Dec 5; Claude can compute it from the tracker)
| Measure | Value on Dec 5 |
|---------|----------------|
| Applications submitted (Upwork / PPH / agency / other) | |
| Buyer replies (Level ≥ 1) | |
| Scoping or price discussions (Level 2) | |
| Funded milestones or confirmed orders (Level 3): count and $ | |
| Money received (Level 4): $ | |
| Repeat or recurring commitments (Level 5) | |
| Expenses this week (Connects etc.) | |
| Personal hours logged | |
| Usage-limit friction on the current plan (yes/no, when) | |
| **Highest evidence level** | |
| **Decision (per rules above)** | |
