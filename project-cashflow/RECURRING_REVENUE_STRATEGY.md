# Recurring revenue strategy

**Honest starting point (red team + pricing research):** proven recurring spend at $100–500/month in this space goes to **software** (Visualping, Competely, Instrumentl). Done-for-you monitoring at $249/month has no purchase evidence, and the grant tracker and grant-writer wholesale offers had none either. So recurring revenue here comes mainly from **repeat clients and refresh cycles**, not subscriptions. Test subscriptions only once there's evidence.

**Target by month 6:** 3–4 repeat clients giving about $300–500/month of predictable work, on top of new jobs.

## What repeats, and how we capture it
| Mechanism | Why it repeats | Offer | When to introduce |
|---|---|---|---|
| **Repeat Upwork clients** (same client, new question) | Buyers who post research jobs have recurring decisions: new market, new competitor, board update. Upwork shows clients' hire history, so repeat buyers are visible | Open an Upwork contract for ongoing work, or reorder at the same price | In the delivery note: "If you have a follow-on question, I can usually turn it around in 3–5 days." |
| **Quarterly competitive refresh** | Competitors change prices, packaging and claims. `monitor.py` detects page and price changes automatically | **$99 per refresh** (or 4 refreshes prepaid at $349) | 7 days after delivery, with one concrete example of what the refresh would have caught |
| **Agency / consultant inbound** | Small agencies and consultancies that like a pack may resell it white-label. There's no cold-outreach evidence, so this is inbound only | White-label pack at the client price minus 15% for 3+ orders a quarter | When a buyer says it's "for my client" |
| **Grant line: 6-month funder refresh** | New 990-PF filings appear in monthly IRS releases, and boards ask for updated prospect lists | **$79** one-off | At delivery of any Peer Funder Map |

## Reducing purchasing effort
- One-message reorder: "Same as last time for [competitor set / region]."
- Refreshes reuse the stored job folder (`jobs/<job>/`), so Claude re-runs the pipeline and diff. Your time is about 20–30 min, mainly review.
- Keep clients on-platform (Upwork) for payment protection. Use direct invoicing only after 3 successful jobs and only if the client asks.

## Showing ongoing value
Each refresh leads with a **"What changed since [date]"** table: price changes, new features or claims, rating movement, new competitors. Then **three actions**, each tied to a change. If nothing material changed, say so and charge half.

## What runs automatically and what needs you
| Step | Automatic? | Who |
|---|---|---|
| Page snapshots + diffs for a client's watchlist | Yes (`monitor.py run`, inside a Claude Code session or scheduled task you start) | Claude |
| Draft refresh report | Yes (same engine) | Claude |
| Review + send | No | You (≈20 min) |
| Billing | No | You (platform or invoice) |

No unattended external sending. Client-supplied files go only through the API (commercial terms).

## Recurring math (assumptions; see PRICING_AND_UNIT_ECONOMICS.xlsx)
| Month-6 mix (base case) | Revenue | Your hours |
|---|---:|---:|
| 2 new competitor packs @ $199 | $398 | 4.4 |
| 1 custom research job @ ~$400 | $400 | 3.2 |
| 2 quarterly refreshes @ $99 (repeat clients) | $198 | 1.9 |
| Acquisition + admin | — | 4.0 |
| **Total** | **≈ $1,000** | **≈ 13.5** |

Economic profit ≈ $1,000 − 15% fees − $200 − $15 × 13.5 h ≈ **$440/month**. That's positive under your formula but below the preferred $600–1,000 band. Reaching that band needs higher prices after reviews ($199 → $249 packs) or 1–2 more repeat clients. These are targets, not observations.
