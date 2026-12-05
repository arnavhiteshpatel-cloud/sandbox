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

## 2026-12-05 — Post-red-team follow-ups (coordinator)
- Engine corrected (fractional staffing, founder delivery wage); 26 workbooks rebuilt and verified, 0 mismatches. Decision table
  built on corrected and harmonised inputs (tools/decision_table.py).
- Stage-2 bias check (RT4): the 40 highest author-scored PARK records were blind re-scored by both scorers on the same scale
  (tools/park_combine.py; research/screening/park_blind_combined.csv). 10 would have entered Stage 3. Of these:
  - 8 duplicate or extend existing finalists: T14-004 = F05; T04-018 is now in R03; T23-004 and T22-008 = practice
    acquisitions on the F01 path; T21-018 and T22-002 = fire-safety acquisitions on the F02 path; T14-010; T13-014.
  - 2 are distinct and were sent to deep dive: T27-009 tutoring (R04) and T05-004 MRO parts sourcing (R05).
  - Mean author-minus-blind gap for PARKs is +0.59, versus +0.85 for the ADVANCE records.
- Re-entry deep dives launched per RT4: R01 T27-001 (water/Legionella), R02 T07-001+003 (lab/QC recruiting),
  R03 T17-001+T04-018 (insurance agency back office).
- Teams-respond step: all 13 deep-dive analysts were sent their red-team critique
  (research/deep_dives/<ID>/red_team_critique.json). Each responds in response_to_red_team.json.

## 2026-12-05 — Completion (coordinator)
- All 13 analysts responded to the red team. Results: 11 partially accept, 2 accept, 0 reject.
- Second-round harmonisation: fixed-overhead growth capped at 15% a year.
- Re-entry deep dives R01–R05 returned. All five weakened, and none displaces a pick.
- 36 workbooks (18 options × analyst/corrected) were built and verified, with 0 mismatches. The decision table and the sensitivity analysis were rebuilt.
- Final dispositions were written to `stage_status.json`. Databases rebuilt: 480 records; 1,979 sources.
- Deliverables 00–15 written. Final picks:
  1. F04 (now)
  2. F01 (summer 2027)
  3. Long-term enterprise: holding company buying recurring revenue (insurance books/practices → route-service platform)
  4. Alternative: C02
  5. Employment: P&C licence + agency job; technical sales after graduation
- Fork by June 2028.

## 2026-12-05 — Combined PDF
- Compiled every output into `deliverables/Atlas60M_Complete_Report.pdf` (715 pages, bookmarked, with contents and page numbers).
- Contents: deliverables 00–15 (databases 02 and 14 as condensed tables; 08 decision, sensitivity and verification tables), 18 deep dives, the tables from the 18 corrected model workbooks, 27 team reports, briefs, the draft thesis and this ledger.
- Built with `tools/pdf_build/` (markdown-it → Chromium → pypdf).
