# Acquisition evaluator (acqeval)

Screens and values small online businesses (SaaS, extensions, marketplace apps, content sites) **from the buyer's
side**. It is a screening tool, not an appraisal. Python 3.9+, standard library only.

## Use
```bash
python3 -m acqeval evaluate examples/saas_example.json            # full report to stdout
python3 -m acqeval evaluate listing.json --out report.md
python3 -m acqeval screen my_listings.csv --out screened.csv      # bulk red-flag screen
python3 -m pytest -q tests                                        # 21 tests
```

**Listing JSON fields:**
- Required: `name`, `type`, `asking_price`, `ttm_net_profit`.
- Recommended: `last3m_net_profit`, `ttm_revenue`, `documented_addbacks`, `owner_hours_week`, `age_months`,
  `monthly_churn`, `top_customer_share`, `google_organic_share`, `recurring_share`, `processor_history_months`,
  `financials_verifiable` (true / false / null), `api_cost_share`, `verification_badge`.
- Shares are fractions (0.55); 55 is read as 55% with a warning.

The bulk CSV uses the columns of `research/F_acquisitions/listings_observed.csv`.

## Method
The full method, with sources, is in `data/valuation_factors.json`. Multiples are from Empire Flippers sold listings
2023–2026 (observed). Risk turns are estimated.

1. **Conservative SDE** = min(TTM, 4 × last 3 months) + documented add-backs − owner hours above 1 h/week at $40/h.
2. **Base multiple** = blend of the type median and the price-band median. The band is picked from the **buyer's own
   value** (type median × conservative SDE), never from the seller's ask (audit AE-01). Band medians are interpolated
   between band midpoints, so there is no step at a band edge (audit N-3). Small SaaS deals lean on the band median:
   full weight at ≤ $35k of indicative value, sliding to the normal 50/50 blend by $65k. Other types always use 50/50.
3. **Additive risk turns:**
   - Google organic ≥ 50% / > 70%
   - platform dependency
   - churn
   - customer concentration
   - declining profit
   - owner hours
   - AI API costs
   - plus recurring revenue
4. **Limits:** floored at 0.8x; capped at the type's p75, **and never above 2.5x** (buyer policy, red team RT3: 30-month
   payback).
5. **Fatal flags → NO BID:**
   - unverifiable financials;
   - under 6 months of revenue;
   - top customer above 40%;
   - restricted category (IPTV, link selling, content spinning, …).

   Unknown verifiability → "UNVERIFIED — do not bid until read-only processor + bank access".
6. **Output:** max bid, payback at ask and at bid (hurdle: 30 months under $25k, 36 months otherwise), a verdict,
   and a due-diligence checklist by type.

## Rules of use
- No seller contact, offer, LOI or escrow without the owner's explicit decision.
- Browse marketplaces manually, under their terms. Do not scrape.
- Seller figures are third_party until verified with read-only Stripe or processor access and bank statements.

Known gap: bulk `screen` does not parse a free-text listing age, so check age by hand.
