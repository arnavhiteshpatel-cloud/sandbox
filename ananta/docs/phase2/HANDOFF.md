# Phase II hand-off: how to resume

Read in this order: `LEDGER.md` (status, decisions), `ISSUES.md` (open defects), `EXPERIMENTS.md` (what was tried,
including failures), then `docs/phase2/changes/<team>.md` for any component you will touch.

## Where things are

| What | Where |
|---|---|
| Phase I baseline | commit `9852f79`; frozen benchmark worktree `/home/user/ananta-bench` at `3986096` (only change: the benchmark-only `ANANTA_OLLAMA_OPTIONS` hook in `ananta/llm/client.py`, see EXPERIMENTS E1) |
| Data home (library.db, models, Ollama) | `/home/user/ananta-data` (not in git; rebuilt by the installer on a Mac) |
| Knowledge files (Claude-authored reading aids, checked independently) | `knowledge/loci/`, `knowledge/situations*.jsonl`, `knowledge/concept_relations.jsonl`, spec `knowledge/phase2/SPEC.md`, reviews `knowledge/phase2/review/` |
| Retrieval yardstick (graded qrels) | `eval/phase2/retrieval/` (`PROTOCOL.md`, `score.py`) |
| Conversation evaluation sets | `eval/phase2/dev/` (open), `eval/phase2/holdout/` (locked: implementers never open it), `eval/phase2/holdout_safety/messages.jsonl` (sealed; sha256 in LEDGER) |
| Benchmark harness | `eval/bench/run_bench.py`, judging `eval/bench/judge_packets.py`, rubric `eval/bench/RUBRIC.md` |
| Model research and tiers | `docs/phase2/research/MODELS.md`, `config/model_tiers.json` |

## Running things in this container

- `cd /home/user/sandbox/ananta && ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. python3 -m pytest -q tests`
- Ollama: `/home/user/ananta-data/ollama/bin/ollama` (start command in EXPERIMENTS.md); one CPU-heavy job at a time:
  `flock /home/user/ananta-data/cpu.lock <cmd>`.
- One model benchmark: `bash /home/user/ananta-data/bench_model.sh <label> <ollama tag> [num_ctx]` (15 scenarios,
  output in `/home/user/ananta-data/bench2/raw/<label>.jsonl`).

## Not possible here

No Apple hardware: nothing has been run on a Mac or iPhone. The hardware-validation script produces the report a
user can run on their own Mac.
