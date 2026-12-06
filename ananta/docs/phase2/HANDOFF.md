# Phase II hand-off: final state and how to resume

*Final state of the work in this container, 2026-12-06.* Read in this order: `docs/EXECUTIVE_SUMMARY.md` (where
things stand, in plain words), `LIMITATIONS.md` (what does not work or is not shown), `LEDGER.md` (decisions; the
closing entry is the last one), `ISSUES.md` (open defects), `EXPERIMENTS.md` (every measurement, including
failures, E1–E7), then `docs/phase2/changes/<team>.md` for any component you will touch.

## What is finished and what is not

| Part | State |
|---|---|
| Code (main tree) | Phase II pipeline (SAFETY → UNDERSTAND → RETRIEVE → KNOWLEDGE → PLAN → COMPOSE → VERIFY, with conversation memory and a paraphrase check), new retriever, safety v4, privacy/security fixes PS1–PS11 (PS6, PS8 partly; PS10 not fixed), voice, UI, macOS installer. Tested with a stand-in model in this Linux container; never run on a Mac |
| Library | Phase II build: 431 editions, 318 works, 714,197 passages (`/home/user/ananta-p2`; COVERAGE §0) |
| Retrieval evaluation | Done on dev split A (Hit@8 .433, harm .117; E6). Split B last scored on the previous library (E4b) |
| Conversation evaluation (7 systems, dev subset S) | **Not finished.** Judged: only `p1-ananta-g26` vs `ref-claude` on 7 scenarios (E7). Not run: `plain-g26`, `retr-only-g26`, `orch-only-g26`, `full-g26`, `full-g4-12b`. How to finish on a Mac: `FINISH_EVALUATION.md` |
| Sealed holdouts | Safety and retrieval run once 2026-12-06 (`eval/phase2/results/holdout/HOLDOUT_RESULTS.md`; retrieval is a lower bound, 86% unjudged, no pool round yet). Conversation holdout **not run** |
| Mac / iPhone | Nothing run on Apple hardware. `scripts/validate_mac.sh` produces the report a Mac owner can send back |
| Independent audits | `audit/BASELINE_AUDIT.md`, `audit/FINAL_PRIVACY_SECURITY_AUDIT.md` (with remediation), `audit/FINAL_CLAIMS_AUDIT.md` (with remediation) |

## Where things are

| What | Where |
|---|---|
| Phase I baseline | commit `9852f79`; frozen benchmark worktree `/home/user/ananta-bench` at `3986096` (only change: the benchmark-only `ANANTA_OLLAMA_OPTIONS` hook in `ananta/llm/client.py`, see EXPERIMENTS E1) |
| Frozen Phase II code used by the evaluation | `fed1fa6`, worktree `/home/user/ananta-p2code`. Fixes made later in the main tree (S2, S3, V2, PS1–PS11) are **not** in it, by design |
| Phase II library (library.db, vectors, models, Ollama models) | `/home/user/ananta-p2` (not in git; a Mac install builds its own) |
| Phase I library (development data home) | `/home/user/ananta-data` (still the Phase I build, 397 editions; holds Ollama, the CPU lock and orchestration runs) |
| Knowledge files (Claude-authored reading aids, checked independently) | `knowledge/loci/`, `knowledge/situations.part1–6.jsonl`, `knowledge/concept_relations.jsonl`, spec `knowledge/phase2/SPEC.md`, reviews `knowledge/phase2/review/` |
| Retrieval yardstick (graded qrels) | `eval/phase2/retrieval/` (`PROTOCOL.md`, `score.py`, `qrels_dev.jsonl`: 6,027 judgments) |
| Conversation evaluation sets | `eval/phase2/dev/` (open), `eval/phase2/holdout/` (locked: implementers never open it), `eval/phase2/holdout_safety/messages.jsonl` (sealed; sha256 in LEDGER) |
| Phase II harness | `eval/phase2/harness/` (`run.py` runs a system spec from `systems/`, `judge.py` packs, scores and selects transcripts); rubric `eval/RUBRIC.md` + `eval/phase2/RUBRIC_ADDENDUM.md` |
| Phase II results | `eval/phase2/results/` (`raw/`, `packets/`, `judgments/`, `scores/dev-S-p1ref.{json,md}`, uncherry-picked transcripts `scores/dev-S-p1ref.transcripts.md`) |
| Phase I benchmark (historical) | `eval/bench/` (`run_bench.py`, `judge_packets.py`), results `eval/results/` (incl. E1's `scores.g26-vs-g12.json`, `scores.q35-vs-g26.json`) |
| Model research and tiers | `docs/phase2/research/MODELS.md`, `config/model_tiers.json` |

## Running things in this container

- Tests: `cd /home/user/sandbox/ananta && ANANTA_HOME=/home/user/ananta-p2 PYTHONPATH=. flock /home/user/ananta-data/cpu.lock python3 -m pytest -q -p no:cacheprovider`
- Ollama: `/home/user/ananta-data/ollama/bin/ollama` (start command in EXPERIMENTS.md); one CPU-heavy job at a time:
  `flock /home/user/ananta-data/cpu.lock <cmd>`.
- A Phase II system run: `python3 eval/phase2/harness/run.py --system eval/phase2/harness/systems/<name>.json --set dev --subset S`
  (resumes by name; see FINISH_EVALUATION.md before changing a spec).
- A Phase I-pipeline model benchmark: `bash /home/user/ananta-data/bench_model.sh <label> <ollama tag> [num_ctx]`
  (15 scenarios, output in `/home/user/ananta-data/bench2/raw/<label>.jsonl`).

## What to do next (in order)

1. On a Mac with 24 GB or more: install, run `scripts/validate_mac.sh`, and record the report (replaces the
   estimates in HARDWARE_REPORT and settles ISSUES M1).
2. Finish the conversation evaluation there (`FINISH_EVALUATION.md`), above all `full-g26` (the Phase II system
   with the Mac's default model); judge all systems in one design.
3. Run the locked conversation holdout once, on the final systems. Pool and judge the retrieval holdout's unjudged
   items before quoting its score as more than a lower bound.
4. Have a mental-health professional review the safety texts and word lists (ISSUES S1; `changes/safety.md` §5).

## Not possible here

No Apple hardware: nothing has been run on a Mac or iPhone.
