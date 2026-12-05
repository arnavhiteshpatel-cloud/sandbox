# F-02 / micro-acquisition sourcing package (no offers, no seller contact without authorization)

## Status
- **F-02 verdict:** PROMISING BUT REQUIRES MORE EVIDENCE (Category A yield asset).
- **F-01 verdict:** REJECT as Category B, per red team RT3. Deal flow is thin and every logged $15–100k listing carried red flags. Two $50k deals would still give only about $35–45k/yr.

Treat this strictly as an opportunistic yield purchase.

## Screen (weekly, about 30 minutes)
1. Browse Flippa, Empire Flippers, Acquire.com and Microns manually, logged in as yourself, under each site's terms. **Do not scrape.**
2. Copy promising listings into a CSV with the columns of `software/acquisition_evaluator/data/screened_listings_2026-12-05.csv`.
3. Run:

   ```bash
   python3 -m acqeval screen my_listings.csv
   ```

4. Run `python3 -m acqeval evaluate listing.json` on survivors only.

**Hard rules, built into the evaluator:**
- Conservative SDE = min(TTM, 4 × last 3 months), after charging owner hours above 1 h/week at $40/h.
- **Never bid above 2.5× conservative SDE** (30-month payback).
- Fatal (no bid):
  - unverifiable financials;
  - under 6 months of revenue;
  - top customer above 40% of revenue;
  - restricted categories (IPTV, link selling, content spinning and similar).
- Penalties:
  - Google organic ≥ 50% of traffic;
  - platform dependency;
  - churn above 4%.

**Target profile:** recurring SaaS, Chrome extension, or Jira/Shopify/WordPress add-on with **Stripe or marketplace payout history of 12 months or more**, $8–25k/yr conservative SDE, 4 h/week or less to run, and a fixable growth lever.

## Diligence and terms
When the owner authorises contact, use the evaluator's DD plan (`dd_plan()` output). The essentials:
- Read-only Stripe or processor access; bank statements matching payouts.
- Google Search Console and analytics access.
- Code walkthrough; dependency and API cost review.
- Platform-policy check.

**Offer terms to propose:**
- Price at or below the evaluator's max bid.
- Escrow (the marketplace's own, or Escrow.com).
- **15–30% holdback over 3–6 months**, released against verified revenue.
- 30 days of seller transition support.
- Non-compete in the niche.
- Asset purchase, not equity.

## Kill rule
After 8 weeks of screening, stop if none of these appears: a listing with verifiable 12-month history, within the max bid, and with no fatal flag. The dashboard's acquisition tab shows why. At 2.25× with a 20% handover drop, the base case roughly breaks even after valuing the owner's time.
