# Evidence standard and record schema

## Labels (exactly one per material claim)
| Label | Meaning |
|---|---|
| `VERIFIED` | Two independent primary sources agree, or we ran the query/API ourselves and reproduced it |
| `OBSERVED` | Seen directly by us on a primary source (sold listing, order counter, award record, API response, official programme page) on the retrieval date |
| `THIRD-PARTY` | Reported by someone else (article, report, seller or affiliate claim, forum post, income report) |
| `ESTIMATED` | Our estimate; write the assumptions next to it |
| `UNKNOWN` | Not established |

Each evidence item: `claim`, `label`, `url`, `retrieved` (YYYY-MM-DD), `note`. Never invent URLs, prices, volumes, customer counts, earnings or testimonials. If a page wouldn't load, say so; don't guess its contents. Seller and affiliate income claims are `THIRD-PARTY`, never `VERIFIED`.

**Demand evidence ranking** (strongest first): completed transactions or sold listings with prices > public award/contract records > platform order or review counters on comparable offers > buyer requests that state a budget > documented affiliate/referral payouts > disclosed seller earnings > everything else. Competitor price pages, market sizes and search volume do **not** count as demand evidence on their own.

## Opportunity record (one JSON object per line in `research/<TEAM>/opportunities.jsonl`)
```json
{
 "id": "A-01", "team": "A", "name": "...", "mechanism": "who pays whom, for what",
 "what_is_sold": "...", "buyer": "...",
 "demand_evidence": [{"claim": "...", "label": "OBSERVED", "url": "...", "retrieved": "2026-12-05", "note": "..."}],
 "acquisition": {"channels": ["..."], "evidence_channel_works": "...", "first_customer_plan": "...",
                 "cac_usd": "...", "ongoing_acq_hours_week": 0, "initial_prospects": ["..."]},
 "competitors": [{"name": "...", "price": "...", "activity_evidence": "...", "url": "..."}],
 "startup_cost_usd": 0, "working_capital_usd": 0, "max_capital_loss_usd": 0,
 "unit_economics": {"price": "...", "costs": "...", "gross_margin_pct": 0, "net_margin_pct": 0, "label": "ESTIMATED", "assumptions": "..."},
 "monthly_net_profit": {"d30": [c, b, o], "d90": [c, b, o], "d365": [c, b, o], "label": "ESTIMATED", "assumptions": "..."},
 "owner_hours_week": {"setup_total": 0, "steady_state": 0},
 "time_to_first_revenue_days": 0,
 "automation": "what software does vs what a human does; runs without Claude? yes/no",
 "platform_dependency": "...", "legal_regulatory": "...", "liabilities": "...",
 "smallest_experiment": "cost, time, pass/fail threshold",
 "fatal_flaw": null, "prelim_verdict": "BUILD AND LAUNCH | VALIDATE WITH A LOW-COST EXPERIMENT | PROMISING BUT REQUIRES ADDITIONAL EVIDENCE | REJECT",
 "verdict_reason": "...", "confidence": "low|medium|high", "prior_overlap": "none, or which prior idea and what is new"
}
```
Rejected ideas get a record too (short is fine): the reject list is a deliverable.
