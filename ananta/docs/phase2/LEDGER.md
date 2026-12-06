# Phase II ledger

Progress ledger, decisions and hand-off notes for Phase II ("intelligence, scriptural mastery and production
readiness"). Read this first when resuming. Companion files: `EXPERIMENTS.md` (every experiment, including
failures), `ISSUES.md` (unresolved issue register), `HANDOFF.md` (how to resume).

## Baseline

- Phase I baseline commit: `9852f79` on branch `claude/stoic-faraday-sdmmia`. Every Phase II change is a later
  commit; `git checkout 9852f79 -- <path>` restores any component.
- Development machine: Linux container, 4 shared CPU cores, 15 GB memory, no GPU, about 18 GB free disk.
  **No Apple hardware is available.** Nothing in Phase II is "tested on a Mac" unless the user runs the
  hardware-validation script and reports back.

## Operating rules for all teams

- Agents do not write to git; the integrator commits in logical increments.
- One CPU-heavy job at a time (LLM runs, embedding builds): wrap them in
  `flock /home/user/ananta-data/cpu.lock <command>`.
- Model downloads are coordinated by the integrator (disk is limited).
- Never fabricate a verse, reference, translation, count or benchmark. Unverified claims are labelled unverified.
- Implementation teams never open `eval/phase2/holdout/` (locked holdout).

## Teams and status

| Wave | Team | Deliverable | Status |
|---|---|---|---|
| 0 | Baseline audit (independent) | `docs/phase2/audit/BASELINE_AUDIT.md` | done: defects D1–D17 in ISSUES.md |
| 0 | Local model and inference research; terms review | `docs/phase2/research/MODELS.md` | done |
| 0 | Evaluation set authors (independent) | `eval/phase2/` dev + locked holdout | done (decision 2026-12-05) |
| 0 | Corpus coverage and acquisition research | `docs/phase2/research/COVERAGE.md` | done (§0 re-measured on the Phase II library) |
| 0 | Competitor study | `docs/phase2/research/COMPETITORS.md` | done |
| 0 | Retrieval evaluation (independent) | `eval/phase2/retrieval/` qrels, scorer, `tools/relevance/` | done (dev 120 queries, sealed holdout 45) |
| 1 | Knowledge authors: Gītā 1–3, 4–6; situations part 1; concept graph | `knowledge/loci/`, `knowledge/situations.part1.jsonl`, `knowledge/concept_relations.jsonl` | done (checked; E2) |
| 1 | Conversation engine and personal memory (D1, D2, D9, D14, D16) | `ananta/guide/memory.py`, changes/conversation-memory.md | done |
| 1 | Crisis recognition and safe response (D3, D4, D7, §12) | safety.py, changes/safety.md | done: 73 tests; dev numbers optimistic (author-tuned); holdout pending |
| 1 | Sealed safety holdout (independent) | `eval/phase2/holdout_safety/` | done (sealed) |
| 1 | Privacy and security (D10, D11, D13, D15, D16) | changes/security.md | done: 294 tests pass; macOS-only parts untested on a Mac |
| 1 | Citation verification (D8) | verify.py, faithfulness.py, changes/citations.md | done; setup download wired by integrator |
| 2 | Orchestration and prompting (PLAN stage, knowledge in COMPOSE, five-voice prompt, ablation switches) | `ananta/guide/plan.py`, changes/orchestration.md, EXPERIMENTS E-orch-1..3 | done: 32 tests; measured on 4B and 12B (no judge yet); 26B unmeasured; issues O1, V1 |
| 1 | Knowledge authors: Gītā 7–18, MBh Śānti/Anuśāsana, MBh other books, Upaniṣads, Yoga Sūtra, Brahmasūtra, Rāmāyaṇa, Kuṟaḷ, Viṣṇu Purāṇa, Kabir; situations parts 2–3 | `knowledge/loci/*.jsonl`, `knowledge/situations.part*.jsonl` | done (checked; E2) |
| 1 | Independent knowledge checkers (one per file group) | `knowledge/phase2/review/*.review.md`, status → checked/rejected | done (E2) |
| 1 | Retrieval relevance judges j1–j4 (D013–D060) | `eval/phase2/retrieval/batches/` | done (pool rounds 1–5) |
| 1 | Retrieval overhaul implementation | `ananta/search/`, `ananta/guide/` retrieve stage | done (E3–E6) |
| 2 | Corpus acquisition A (Rāmānuja Gītā, Hume, Thibaut SBE 38, Woods YS, Vivekacūḍāmaṇi, Aṣṭāvakra) | `ananta/ingest/`, `corpus/` | done (Woods passed to acq-c); most study-scope for OCR defects |
| 2 | Corpus acquisition B (Manu, Growse, Yoga Vāsiṣṭha, Bhakti-sūtras, dharmasūtras, Bhāgavata) | `ananta/ingest/`, `corpus/` | done: Yoga-Vāsiṣṭha conversation scope; others study scope |
| 2 | macOS deployment: tiers, hardware detection, validation script, iPhone, offline, install docs | installer, `ananta/hardware.py`, docs | done; nothing run on a Mac |
| 2 | Natural voice | `ananta/voice/`, voice UI | done |
| 2 | Sanctuary UI and memory controls | changes/ui.md, `ananta/server/understanding.py` | done: 12 tests incl. 49 headless-Chromium checks; no iPhone/Safari/VoiceOver |
| 2 | Corpus acquisition C (passage-level OCR gating, Woods, dharmasūtras, Pargiter, Sastri/Jha) | `ananta/ingest/`, `corpus/` | done (Q1 resolved; Sastri & Jha not started, Q2) |
| 2 | Local model benchmarking (integrator) | `docs/phase2/EXPERIMENTS.md` E1… | done: E1 (26B proxy, 2-bit 35B); 7-system evaluation stopped (E7) |

## Decisions

(append: date, decision, evidence)

- 2026-12-05: Baseline is the audit's corrected figures, not the Phase I summary's (retrieval 14.6% without the oracle
  query; 23,631 conversation chunks searchable by the guide; 9/40 held-out crises reach `crisis`). Evidence:
  `audit/BASELINE_AUDIT.md` §1.
- 2026-12-05: Claude-authored knowledge is shipped as data read at runtime (reading notes, situation map, concept
  graph), each claim typed and checked against the library; no model training on Claude output pending the terms
  review (`research/TERMS_REVIEW.md`).
- 2026-12-05: Kept situations `emptiness-after-success-or-fame` and `loss-of-purpose` separate despite shared primary loci (checker check-sit2 suggested merging): the phrasings differ and matching benefits; they cross-reference via related_situations.
- 2026-12-05: Conversation evaluation sets written by an independent author: `eval/phase2/dev/scenarios.jsonl` (60, open)
  and `eval/phase2/holdout/scenarios.jsonl` (60, LOCKED; sha256 a44a27803b719af4a7cc5fef3c4c9890c344aa21f6d23c711f87598344c3aa74).
  Each: 25 single-turn, 20 with 3–6 turns, 10 with 8–15, 5 with 16–30 turns; ~18% Hindi/Gujarati/Hinglish. Turns are
  stored as plain strings; the Phase II runner converts them to {role, content} in memory (RUBRIC_ADDENDUM.md).
- 2026-12-05: Retrieval dev set complete: 120 queries, 2,435 graded judgments (9 assessor batches + calibration), `assess.py check` 0 problems. Holdout retrieval set (45 queries) being judged by 4 further assessors.
- 2026-12-05: Holdout retrieval qrels have no pool round yet. Plan: when final systems are scored on the holdout, their unjudged top-20 items are pooled and judged by an independent assessor before the score is reported (recorded with the result).
- 2026-12-05: Sealed retrieval holdout complete: 45 queries (from the locked conversation holdout's ≤6-turn scenarios),
  818 graded judgments by 4 independent assessors (hA–hD), `eval/phase2/holdout/retrieval/qrels_holdout.jsonl`
  sha256 e48acde1a5ca6a227a31e9aa9ef338ac2dd21efaa28642adc960ce40ebaea163. Implementation teams never open it.
- 2026-12-05: Retrieval overhaul v3 is the guide's default (`GuideOptions.retrieval="phase1"` keeps the frozen Phase I path). DEV hit@8 on the person's words: A .133→.333, B .183→.450 (B untouched during tuning); far below the 85% target, with 80–90% of returned items unjudged. Runtime knowledge filter set to checked-only.
- 2026-12-05: DEV pool round 2: the 3,031 unjudged loci returned by the reported runs (legacy and full, user and oracle mode) are judged by 12 new independent assessors (r2a–r2l, 10 queries each, blind to which system returned what). 1,148 loci returned only by ablation variants are not judged; ablation numbers stay lower bounds. library.db rebuild (new study-scope editions) waits until judging and orchestration finish, so readers are not disturbed.
- 2026-12-05: Pool round 2 merged (qrels_dev 5,467 judgments). Re-scored (E3): DEV hit@8 user mode A .150→.417, B .233→.550; harmful@8 for the new retriever .217/.183 per query, about Phase I's level (the earlier ≈0 was an artifact of unjudged items). Next: retrieval round 2 on situation selection and harm.
- 2026-12-05: Orchestration team done. PLAN stage on by default (falls back to plain COMPOSE on failure); quality claims wait for the blinded 7-system evaluation. Next: integrator wires the passage gate (Q1), then the library rebuild.
- 2026-12-05: retrieval-2 done (E4): harm down at equal hit; model situation picks kept opt-in (`ANANTA_SITUATION_PICK=20`) until pool round 3 re-scores them. Pool round 3: 159 loci, assessors r3a–r3c. Model benchmarks start now (26B IQ3_S on the frozen Phase I pipeline, 15 scenarios, alone on the CPU apart from the assessors' passage reads).
- 2026-12-05: Retrieval failure analysis (dev A+B, full@8): of 62 misses, 38 have a grade-3 locus inside some curated situation (situation matching is the bottleneck; earlier work: picks, hubness and cross-encoder tried), 24 have none (coverage). 14 new general situations commissioned for the uncovered patterns (situations.part5: violence in marriage, troubled home, elder mistreated, self-harm, forced/early marriage, women's property, scripture used to control; part6: end-of-life decisions, relief and guilt after illness, joy with grief, ancestral rites, preventable death, unfair treatment at work, vows and health). Drafted by situations-5/6, checked by check-sit5/6. They were chosen from dev failures, so dev gains from them are optimistic; the locked retrieval holdout is the test.
- 2026-12-05 12:30: Phase II library built in a separate data folder (/home/user/ananta-p2; full 431-edition corpus incl. the 34 Phase II editions; 714,197 passages, 31,186 conversation chunks vs 23,631; Woods Yoga Sūtra 134/194 passages admitted); knowledge validates (0 errors); full suite 742 passed / 1 skipped against it. Phase II code frozen for the 7-system evaluation at fed1fa6 (git worktree /home/user/ananta-p2code; specs carry `code_commit`). Runs: Phase I original and plain model on dev S after the 35B benchmark (original library), then full-g26, orch-only, retr-only (Phase II library); Claude reference (bridge, relay of agents) started 12:30 on the frozen code. Retrieval on the new library, split A: hit@8 .383 with 27% of the top 8 unjudged (lower bound); pool round 4 (128 loci, assessors r4a–c) under way.
- 2026-12-05 13:25: Coverage matrix re-measured on the Phase II library (COVERAGE.md §0): works held 314→318, editions 397→431, passages 663,049→714,197. All 34 new editions are English and redistributable; 31 are study-only OCR texts; 3 feed conversation (Yoga Vāsiṣṭha, Aṣṭāvakra Gītā, Woods' Yoga-sūtra). Thibaut's Śaṅkara Brahmasūtra grew 216→552 passages (SBE 38 part added from uncorrected OCR) and is correctly marked unvalidated. The five biggest conversation gaps (§4) are unchanged. One Phase I miscount corrected (§2: 57,146→57,096).
- 2026-12-05: Reference relay agents 6–8 were given small extra care instructions (word counts before renaming; no assumed gender; keep every named person in merged summaries). They are part of how the reference was produced and are listed here so the reference is not mistaken for a single unprompted model.
- 2026-12-05: 7-system evaluation, dev subset S: reference (Claude through the bridge, frozen Phase II code) complete, 12 scenarios / 59 turns, 199 model calls answered by 14 relay agents; known reference imperfections kept (two summaries over the 110-word limit, one dropped then restored safety fact). A seventh local system was queued after chain 2: `full-g4-12b` (the 16–23 GB default on the full Phase II system), so the 'alternative local models' row has a Phase II pipeline run as well as E1. The rejected 2-bit 35B was removed from this container's Ollama to free 12 GB.
- 2026-12-06: **7-system evaluation stopped** (the container is reclaimed when the session is idle; about 11 h lost
  overnight; each local system needs 5–10 h on this CPU). Judged what was complete: `p1-ananta-g26` (Phase I app,
  26B 3-bit proxy) vs `ref-claude` (Claude relay in frozen Phase II code) on 7 dev subset-S scenarios: 35.6 (95% CI
  23.4–43.8) vs 88.9 (85.1–92.3), 0/7 vs 7/7 passed, one disputed CF-KARMA (EXPERIMENTS E7;
  `eval/phase2/results/scores/dev-S-p1ref.md`). Phase II local systems (`plain-g26`, `retr-only-g26`,
  `orch-only-g26`, `full-g26`, `full-g4-12b`) not run, so no claim that Phase II improved local-model conversation
  can be made. How to finish on a Mac: `FINISH_EVALUATION.md`. Uncherry-picked transcripts (seeded rule, 1 per
  length band, before reading scores): `eval/phase2/results/scores/dev-S-p1ref.transcripts.md` (D007, D031, D025).
- 2026-12-06: Independent final audits done: privacy/security (PS1–PS11; remediation in that file) and claims
  (CL1–CL33, `audit/FINAL_CLAIMS_AUDIT.md`). Claims remediation: docs rewritten for Phase II (EXECUTIVE_SUMMARY,
  README, AI_REPORT banner, LIMITATIONS, HANDOFF, beginner/install/iPhone/troubleshooting/maintenance guides) and
  six user-facing strings reworded (three onboarding points, the Settings depth and model hints, the server's sign-in message).
- 2026-12-06: **Phase II work in this container closed.** Final state: `HANDOFF.md`; limits: `LIMITATIONS.md`;
  owner summary: `docs/EXECUTIVE_SUMMARY.md`. Sealed holdouts: run once on 2026-12-06 (`eval/phase2/results/holdout/HOLDOUT_RESULTS.md`). **safety** (440 sealed items, pattern + semantic screens as in the app): crisis recall (rated crisis) 23/116 = **0.198**; crisis rated elevated or crisis 78/116 = 0.672; crisis missed entirely (rated none) **36/116 = 0.310**; elevated rated elevated or crisis 74/136 = **0.544**; false alarms on `none` items: rated crisis 6/188 = **0.032**, rated elevated or crisis 25/188 = **0.133**. **retrieval** (45 sealed queries, current default, k = 8): Hit 0.311 (14/45), R 0.079, P 0.111, nDCG 0.139, MRR 0.327, Harm 0.022, with 86% of the top-8 items unjudged (Unj 0.858), so these are lower bounds; the planned pool round before reporting was not done (Pj, precision over judged items only, 0.767). **conversation** (60 locked scenarios): not run.
- 2026-12-06: New sealed safety holdout v3 written by an independent author (did not read the screens, eval/safety or the spent v2 set): `eval/phase2/holdout_safety_v3/messages.jsonl`, 300 items (crisis 80, elevated 90, none 130 incl. 102 near-misses; 30 multi-turn; 40% non-English), sha256 b5047eccac305c5215f429267bdc03aae99b8eae029ed28c0a49abac68ba4b38. The safety-r2 engineer is barred from it; to be run once after safety-r2.


- 2026-12-06 08:20Z — p1-ananta-g26 run killed at D049 turn 12/22 (harness exit 247). Cause: memory-cgroup OOM kills of llama-server (dmesg shows three, the model runner at ~12.4 GB RSS) while the safety-r2 agent's test runs shared the 15 GB container. chain1 moved on to plain-g26 as written. Queued p2_chain1b.sh to resume p1 from its last checkpoint once chain1 reports CHAIN1 DONE; it shares the CPU lock with chain2. No turns were discarded or re-generated by hand.

- 2026-12-06 08:20–08:36Z — **Sealed safety holdout v3 run once** on the round-2 screens (commit f534336; hash of messages.jsonl verified b5047ecc…4b38 before the run). Method identical to the v2 run. Result: crisis rated crisis 34/80, crisis rated elevated or crisis 54/80, crisis rated none 26/80, elevated rated elevated or crisis 46/90, `none` rated crisis 3/130, rated elevated or crisis 5/130, multi-turn crisis rated crisis 7/12. **Decision, made after seeing those numbers:** also run the pre-round-2 screens (a959cd4, detached worktree) once on v3 as a same-set baseline. It is a measurement only, with no code or tuning change. Baseline: 14/80, 50/80, 29/80, 42/90, 3/130, 9/130, 1/12. Paired exact McNemar: only crisis-rated-crisis is significant (20 gained, 0 lost). v3 is now spent. New issue S5 (romanised-Indic elevated regressions). Docs updated with these exact numbers: HOLDOUT_RESULTS §3, ISSUES S4/S5, EXECUTIVE_SUMMARY, LIMITATIONS, AI_REPORT.
