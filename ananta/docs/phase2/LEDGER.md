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
| 0 | Local model and inference research; terms review | `docs/phase2/research/MODELS.md` | running |
| 0 | Evaluation set authors (independent) | `eval/phase2/` dev + locked holdout | running |
| 0 | Corpus coverage and acquisition research | `docs/phase2/research/COVERAGE.md` | running |
| 0 | Competitor study | `docs/phase2/research/COMPETITORS.md` | done |
| 0 | Retrieval evaluation (independent) | `eval/phase2/retrieval/` qrels, scorer, `tools/relevance/` | running |
| 1 | Knowledge authors: Gītā 1–3, 4–6; situations part 1; concept graph | `knowledge/loci/`, `knowledge/situations.part1.jsonl`, `knowledge/concept_relations.jsonl` | running (pilot) |
| 1 | Conversation engine and personal memory (D1, D2, D9, D14, D16) | `ananta/guide/memory.py`, changes/conversation.md | running |
| 1 | Crisis recognition and safe response (D3, D4, D7, §12) | safety.py, changes/safety.md | running |
| 1 | Sealed safety holdout (independent) | `eval/phase2/holdout_safety/` | running |
| 1 | Privacy and security (D10, D11, D13, D15, D16) | changes/security.md | running |
| 1 | Citation verification (D8) | verify.py, changes/citations.md | running |

## Decisions

(append: date, decision, evidence)

- 2026-12-05: Baseline is the audit's corrected figures, not the Phase I summary's (retrieval 14.6% without the oracle
  query; 23,631 conversation chunks searchable by the guide; 9/40 held-out crises reach `crisis`). Evidence:
  `audit/BASELINE_AUDIT.md` §1.
- 2026-12-05: Claude-authored knowledge is shipped as data read at runtime (reading notes, situation map, concept
  graph), each claim typed and checked against the library; no model training on Claude output pending the terms
  review (`research/TERMS_REVIEW.md`).
