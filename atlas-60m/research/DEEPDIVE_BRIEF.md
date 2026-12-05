# Atlas-60M — Stage 4 DEEP DUE DILIGENCE BRIEF (finalists)

Read /home/user/sandbox/atlas-60m/research/BRIEF.md first (founder profile, evidence grades, rules). Then read the team
REPORT.md and records named in your assignment. You are a NEW analyst: verify the team's claims rather than trusting
them. Re-check the 5–10 most decision-critical numbers against live primary sources and say what changed.

Write into /home/user/sandbox/atlas-60m/research/deep_dives/<FINALIST_ID>/ :

1. `DEEP_DIVE.md` (6,000–10,000 words):
   - Exact business model (one paragraph a stranger could execute), ideal customer profiles (2–3, with firmographics),
     initial offer, pricing (with real competitor price points).
   - Market evidence: size of the reachable market around Champaign-Urbana / Illinois / national as relevant, with
     counts from Census CBP / association data / directories. Named example prospects (10+ real organisations that fit
     the ICP — public business information only; no personal phone numbers/emails of private individuals).
   - Competitive analysis: named competitors, their pricing, positioning, weaknesses (cite reviews/complaints).
   - Customer acquisition plan: channels ranked, expected conversion funnel with numbers and grades.
   - Regulatory assessment: every licence/registration/insurance/contract requirement, cite statutes/regulators; what the
     founder can do at 19; what needs a licensed partner.
   - Operations/fulfilment: step-by-step, who does what, hours per unit, tools and their prices.
   - Unit economics and the full answer to the 28 questions in BRIEF.md.
   - The $1,000 VALIDATION CHALLENGE: itemised spend plan (do not spend just because budget exists); day 1; week 1;
     month 1; 90 days; numeric continue / pivot / kill thresholds. Must test real demand (payments, signed agreements,
     LOIs with price, repeat orders) — a website/logo/LLC is not evidence.
   - PROVING BACKING-WORTHINESS: the smallest credible demonstration that more capital accelerates profit; what each of
     $10k / $50k / $100k / $500k / $1M / $5M+ buys and returns (or "not useful yet"); accelerate vs subsidise.
   - Recession behaviour, failure modes, exit path (with comparable transaction multiples and grades).
   - Realistic ceiling and the path from capital-generation business to larger enterprise (Pathway C) if any.
   - What would make this recommendation wrong.
2. `model_spec.json` — inputs for the standard driver-based model (tools/build_model.py). Format:
```
{"id":"<FINALIST_ID>","name":"..","summary":"2-4 sentences","model_notes":["how this business maps onto the generic drivers"],
 "params": {"<key>": {"p":<pessimistic>,"b":<base>,"o":<optimistic>,"unit":"..","grade":"A-E","source":"source/logic"} ...},
 "capital_ladder":[{"amount":10000,"buys":"..","mechanism":"..","incremental_annual_ebitda":<number or null>,
   "classification":"accelerates|subsidises|not useful yet","precondition":".."}, ... for 10000,50000,100000,500000,1000000,5000000],
 "milestone_notes":{"1000":"what must be true for $1k/mo","5000":"..","10000":"..","25000":"..","50000":"..","100000":"..",
   "83333":"for $1M/yr owner earnings","250000":"for $3M EBITDA"}}
```
   Required param keys (all of them, each with p/b/o): launch_lag_months, founder_eff_y1 (founder selling FTE while a
   student, e.g. 0.3–0.5), founder_eff_y2p, new_cust_per_seller_month, max_new_cust_per_month, rep_ramp_months,
   rep_productivity, reps_y1 … reps_y10 (hired SELLERS on payroll each year), recurring_rev_per_cust_month,
   one_time_rev_per_new_cust, monthly_churn, price_growth_per_year, variable_cost_pct, cac_per_new_cust, rep_cost_month,
   rep_commission_pct, founder_delivery_capacity, customers_per_delivery_staff (0 if no delivery staff),
   delivery_staff_cost_month, fixed_opex_month_y1, fixed_opex_growth_per_year, admin_overhead_pct,
   founder_market_wage_year, owner_draw_month, owner_draw_start_month, tax_rate, ar_days, inventory_days, ap_days,
   startup_capex, capex_pct_revenue, initial_cash (1000), ev_multiple, founder_ownership.
   Model mechanics: new customers/month = MIN(max_new_cust_per_month, (founder_eff + productive hired sellers ×
   rep_productivity) × new_cust_per_seller_month); revenue = active recurring customers × recurring_rev + new × one_time_rev;
   SDE = revenue − variable costs − CAC − seller costs − delivery staff − fixed − G&A. Map your business honestly onto
   these drivers (e.g. a "customer" can be a placement, a funded deal, a client account, a store). Pessimistic must be
   genuinely pessimistic (it may lose money). Base should be what you would bet on, not a hope.
3. `sources.jsonl` (same format as BRIEF.md; ids "<FINALIST_ID>-S001"...).
4. `prospects.csv` — columns: organisation, type, city, state, website, why_fit, public_contact_route (e.g. "main line on
   website", "contact form"), source_url, observed_date. 25–60 real organisations. Public business info only.

Rules: read only; do not contact anyone, sign up, buy, or submit forms. Never fabricate. Save files incrementally.
Final reply to coordinator ≤300 words: verdict (strengthened / weakened / unchanged vs team view), the 5 numbers that
matter most with grades, $1k test summary, biggest risk.
