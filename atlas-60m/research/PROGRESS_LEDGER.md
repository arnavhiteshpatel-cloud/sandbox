# Atlas-60M progress ledger (coordinator)

Repo/branch: arnavhiteshpatel-cloud/sandbox @ claude/gifted-cori-ijfosb, folder atlas-60m/

## Prior work found (read-only, not anchored on)
- playground branch origin/claude/confident-newton-ql284g `project-atlas/` (2026-11-28): 630 records, 18 workstreams;
  recommended contingency recruiting desk for controls/I&C engineers (Illinois); alternatives: construction subcontractor
  back office (WIP + certified payroll), large-C&I energy cost management. Honest headline: no from-scratch option showed
  $500k+/yr owner cash in 5 years.
- sandbox branch origin/claude/quirky-lovelace-6e696k `profit-engine/` (2026-12-05): "Atlas" = owner's equipment-finance
  brokerage, dealer-led; verdict BUILD AND LAUNCH (RT3 70/100); base Y5 owner EBITDA ~$336k (estimate). Workbench,
  36-funder DB, Signal Engine, dealer outreach drafts, 30-day plan.
- sandbox branch origin/claude/cashflow-income-validation-5u63xl `project-cashflow/` (2026-11-28): Upwork AI freelancing.
- Only Team 2 was given access to prior work (to audit it).

## Wave 1 — 27 independent team agents (launched 2026-12-05)
Folders: research/teams/T01..T27. Each writes opportunities.jsonl, sources.jsonl, REPORT.md.
Limitation disclosed: all agents are instances of the same underlying model; independence = separate contexts with no
access to each other's outputs, not different human analysts.

## Next waves (plan)
- W1.5 coordinator: merge -> master DB, dedupe, compute CAP/ENT scores, blind re-score of top ~75 by separate agent.
- W2: ~10 finalist deep dives (agents) -> model inputs JSON, acquisition plan, $1k validation, capital ladder.
- W3: independent red team (agents that did not write recommendations); W3b teams respond.
- W4: coordinator builds xlsx models, deliverables 00–15, launch kits; publish exec report; commit+push.

## Status 2026-12-05 (wave 1 complete)
- All 27 teams finished: 480 records (432 business, 32 employment/career, 16 investment), 16 disqualified on risk.
- Environment limits (disclosed): subagents could not write .md files -> coordinator compiled TEAM_REPORT.md from each
  team's final hand-back (tools/extract_handback.py). Shared WebSearch budget exhausted early (most teams 4–20 searches,
  T26/T27 zero); teams substituted direct WebFetch of primary sources (SEC EDGAR, eCFR, statutes, APIs).
- Upwork connector: T09 and T10 ran read-only Upwork searches via the user's connected account before being told to
  stop; nothing was sent. T10 withdrew its Upwork-derived figures (addendum). T09's Upwork observations remain, labelled.
- Stage 2: 76 ADVANCE business records selected (tools/stage2_select.py); rest logged with reasons in
  research/screening/stage2_not_selected.csv. Blind packet (team ids removed, shuffled) sent to 2 independent scorers
  (A: operator/lender view; B: PE/growth investor view). tools/stage3_combine.py merges them.

## Status 2026-12-05 (stage 3/4)
- Blind re-scoring complete (76/76 by both scorers). Author self-scores exceeded blind scores by +0.80 (CAP) and +0.90 (ENT)
  on average; largest inflation T11 (+1.52), T24 (+1.44), T22 (+1.23). A-vs-B correlation 0.91 (high agreement — note
  both scorers are the same underlying model, so agreement overstates independence). No blind disqualifications.
- Stage 3: 27 records (top 25 blind combined + blind top-10 CAP/ENT). research/screening/stage3_selected.csv.
- Stage 4: 10 finalists (F01–F10, clusters of near-duplicates merged) + 3 benchmarks (C01 equipment/commercial finance
  brokerage, C02 UGC/AI video, C03 e-commerce) because the brief asks about them directly. stage4_finalists.json.
  13 deep-dive agents launched; outputs research/deep_dives/<ID>/ (deep_dive.json structured, since .md is blocked).

## Status 2026-12-05 (stage 4 complete; red team launched)
- 13/13 deep dives returned (deep_dives/<ID>/: deep_dive.json, model_spec.json, sources.jsonl, prospects.csv,
  ANALYST_SUMMARY.md compiled from hand-back). Every deep dive WEAKENED or left unchanged (F03) the team view.
- 13 workbooks built and recalculated in LibreOffice: 96 cells checked each, 0 mismatches, 0 formula errors
  (deliverables/08_FINANCIAL_MODELS/model_verification.json).
- Coordinator draft thesis written for attack (research/COORDINATOR_DRAFT_THESIS.md).
- Red team: RT1 (F01,F05,F04,F09), RT2 (F07,F06,F08), RT3 (F03,F10,F02 + acquisition arithmetic),
  RT4 (steelman C01–C03 + funnel re-entry audit), RT5 (strategy, T25/T26, uncle, methodology). Only RT5 sees the thesis.
