# Service offerings

One production engine (`FULFILLMENT_TOOLKIT/`), one QC system (`QUALITY_CONTROL/`), one set of terms (`CLIENT_INTAKE/`). Two lines, tested in parallel for 14 days (FOURTEEN_DAY_VALIDATION_PLAN.md).

---

## PRIMARY: Verified Business Research Desk

### Who buys
Small and mid-sized businesses, founders, small agencies preparing a pitch, and acquirers screening an industry. These are buyers who **post research jobs on Upwork** with budgets of $200–1,000 rather than using self-serve tools. Upwork indexes about 1,516 market-research and 117 competitive-analyst jobs, roughly 9× the grant-research volume (research/v2/RED_TEAM_REVIEW.md).

### The problem
They need a decision-ready answer soon ("how do the five competitors price?", "is this metro worth entering?", "how fragmented is this industry for an acquisition?"). Generic AI reports don't cite sources, get the "so what" wrong, and can't be forwarded to a client or board.

### What we deliver
| Package | Contents | Launch price → after 5 reviews | Delivery |
|---|---|---:|---|
| **Competitor Intelligence Pack** | 5 competitors: positioning (verbatim), published price ladders, feature matrix, ratings and recurring review themes with verbatim quotes, 12-month moves, openings. Designed PDF (8–12 pp) + Excel. Sample: `PORTFOLIO/01-…` | **$149 → $199** (2-competitor mini: $79) | 5 business days |
| **Local Market / Industry Brief** | One industry in one region: Census establishment, employment and wage data, growth, firm-size structure, demand indicators, consolidation context, scorecard with transparent weights. Sample: `PORTFOLIO/02-…` | **$249–349** | 7 business days |
| **Custom research job** (Upwork proposals) | Scoped to the post: market research, competitor analysis, supplier research, acquisition/industry research, pricing research | **Quote to the post's budget** ($150 minimum unless it's a paid trial with stated follow-on work) | As agreed |
| **Quarterly refresh** | Re-run of a delivered pack with a "what changed" section (`monitor.py` detects price and page changes) | **$99** | 5 business days |
| *(On request only)* Acquisition screening model + memo | Formula workbook + memo. Sample: `PORTFOLIO/03-…`. Only when you can defend the model in a call | $399 | 5 business days |

### Why buy from us rather than a tool or a $50 gig
- **Every fact links to a dated public source**, with automated link checks plus human spot-checks. Gig sellers and self-serve tools rarely show this. Incumbents defend premium prices on exactly this verification ("every claim cross-validated").
- **Decision-specific analysis:** "What this means for you" callouts tied to the buyer's stated decision.
- **Client-ready design + the Excel behind it.** Forwardable to a board or client, and white-label on request.
- **Speed:** a 5-competitor pack in days, not weeks.

### Scope limits
Public sources only (no paywalled databases, logins or scraping against site terms). One market, region or competitor set per package. Informational research only, not investment, legal or valuation advice.

---

## FALLBACK: Peer Funder Map (grant funder research)

### Who buys
US 501(c)(3) nonprofits with roughly $100k–2M budgets and no grants staff, buying through Upwork posts and catalog/gig listings. Grant consultants only if they come inbound.

### The problem, restated after the red team
Roughly **76–80% of grant-paying private foundations are invitation-only** (Sample 04: 76% in Arizona; red-team sample 80%). Free tools (Candid's AI assistant, Grantmakers.io) list funders, but small teams still lose weeks on funders they can't apply to. We sell **verified access status and evidence**, not lists.

### What we deliver
| Package | Contents | Launch price → after 5 reviews | Delivery |
|---|---|---:|---|
| **Starter** | 15 funders that gave to your 3 named peers (990-PF grant records), each tagged **Open now** (application text in the filing + funder site checked) or **Relationship only**. XLSX + 2-page summary | **$149 → $199** | 5 business days |
| **Standard** | 30 funders from 5 peers. Open / relationship / community-foundation tiers. Amounts, years and purpose text with filing links. 12-month deadline calendar for open funders. Current federal opportunities (Grants.gov) listed separately. 6–10 pp PDF + XLSX | **$249 → $299** | 7 business days |
| **Premium** | 50 funders, factual fit notes on the top 10 (what they funded, typical size, stated restrictions; no win predictions), 1 revision | **$399 → $449** | 10 business days |
| **6-month refresh** | New filings and grants to your peers since the report | **$79** one-off | 5 business days |

**Not offered in the test (no supporting evidence):** wholesale per-client reports for grant writers, and a monthly tracker subscription. If a consultant asks: 3 Starter maps prepaid at $357.

**Never:** grant writing, winnability scores, award predictions, contingency or percentage fees, or "guaranteed funding" claims. Buyers that are for-profits or individuals are out of scope.

**Pipeline status:** 990-PF grants, access status and application text are built and verified (`fetch_990pf.py`, `funder_report.py`). Federal opportunities are built (`grantsgov_scan.py`). Community-foundation and public-charity grants from 990 Schedule I (EIN-exact peer matches) are **not yet built**. Build them when the first Standard order arrives (≈1–2 h of Claude work). Until then, Standard covers private foundations and federal opportunities only.

---

## Shared standards (both lines)
| Topic | Standard |
|---|---|
| Quality | Three QC layers (`QUALITY_CONTROL/QC_CHECKLIST.md`). Zero automated blockers. Human spot-checks before every delivery |
| Revisions | One round of corrections within 7 days. New questions are new scope |
| Payment | Marketplace: funded milestone or fixed-price order. Direct: 100% upfront under $400, 50/50 above |
| Refunds | Full refund or a free redo if we miss the agreed scope, or the deadline by more than 3 business days |
| Data | Public sources by default. Client files go through the API only (no training) and are deleted after 30 days (`CLIENT_INTAKE/DATA_HANDLING_AND_AI_POLICY.md`) |
| AI disclosure | "Research and drafting are AI-assisted (Claude). A person reviews, spot-checks sources and approves every deliverable." Appears in every proposal, listing and delivery note |
| Not advice | Informational research only |
| Unit-economics guard | Net revenue ÷ all your hours on a job must be ≥ $40/h on the first delivery. If not, cut scope or raise the price one tier before taking the next order |
