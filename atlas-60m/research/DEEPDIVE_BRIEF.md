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

## ADDENDUM (coordinator, 2026-12-05) — output format and environment limits. These override the list above where they conflict.
- Subagents in this environment cannot create .md files. Do NOT try other prose formats to get around this. Instead write
  the deep dive as STRUCTURED DATA in `deep_dive.json` (schema below); the coordinator renders it into the deliverables.
  Your final reply (≤2,500 words) is the narrative summary and is saved verbatim by the coordinator.
- The shared WebSearch budget is exhausted. Use WebFetch/curl on primary sources directly: Census CBP API
  (api.census.gov/data/2022/cbp), BLS, eCFR, ilga.gov statutes, Illinois agency pages, SEC EDGAR, competitor pricing pages,
  review sites, association pages. If a fetch fails, say so; never fill a gap with a guess presented as fact (label E/U).
- Do not use any personal-account connector (e.g. Upwork) — read-only public web only.
- Read only your assigned team records/reports + BRIEF.md + this brief. Do not read other deep dives or git history.
- Save each file as soon as it has content; update incrementally.

deep_dive.json schema (all keys required; use null + an "unverified" note rather than inventing):
{"id","name","verdict_vs_team":"strengthened|weakened|unchanged","verdict_reason",
 "business_model":"one paragraph a stranger could execute",
 "icps":[{"name","firmographics","pain","budget_evidence","source_ids":[]}],
 "offer":"..", "pricing":{"our_price":"..","rationale":"..","competitor_prices":[{"competitor","price","source_id","grade"}]},
 "market":{"counts":[{"geo","metric","value","source_id","grade"}],"notes":".."},
 "competitors":[{"name","pricing","positioning","weakness","source_id"}],
 "acquisition":{"channels_ranked":[{"channel","why","cost_per_month","expected_conversion","grade"}],
                "funnel":{"touches_per_week","reply_or_connect_rate","meeting_rate","close_rate","cycle_days","grade","notes"}},
 "regulatory":[{"requirement","authority_or_statute","founder_can_do_at_19":"yes|no|needs partner","cost_usd","source_id"}],
 "operations":{"steps":[{"step","who","hours_per_unit","tools"}],"tools":[{"tool","price","purpose"}]},
 "unit_economics":{"price_per_unit","variable_cost_per_unit","gross_margin_pct","cac","ltv","payback_months","grade","notes"},
 "answers_28":{"q01":"..",...,"q28":".."},
 "verified_numbers":[{"claim","team_value","verified_value","changed":true/false,"source_id","grade"}],
 "validation_1000":{"spend_items":[{"item","usd","why"}],"day1":[],"week1":[],"month1":[],"day90":[],
                    "continue_if":"numeric","pivot_if":"numeric","kill_if":"numeric","why_this_tests_real_demand":".."},
 "backing":{"smallest_credible_demonstration":"..","accelerate_vs_subsidise":".."},
 "recession_behaviour":"..","failure_modes":[],"exit":{"path":"..","comps":[{"deal_or_benchmark","multiple","source_id","grade"}]},
 "realistic_ceiling":"..","pathway_c":"how this capital-generation business becomes / funds a larger enterprise",
 "wrong_if":[],
 "launch_kit":{"cold_call_script":"..","cold_emails":["first","follow-up 1","follow-up 2"],"linkedin_message":"..",
   "voicemail":"..","discovery_questions":[],"objections":[{"objection","response"}],"proposal_outline":"..",
   "suppliers_or_partners":[{"name","role","source_id"}],"software_stack":[{"tool","price","purpose"}],
   "student_weekly_schedule":"how 15 h/week is spent during term","weekly_metrics":[{"metric","target"}],
   "first_10_actions":[]}}
