# Phase II conversation-evaluation harness (team eval-harness)

Code: `eval/phase2/harness/` (run.py, worker.py, subsets.py, judge.py, estimate.py, harness_lib.py, systems/*.json).
Tests: `tests/test_phase2_harness.py` (11 tests, fake LLM, about 10 s). No product code was changed.

## What and why

The user asked for seven systems to be compared (original Phase I Ananta, plain local model, alternative local
models, retrieval-only improvement, orchestration-only improvement, full improved local system, Claude reference) on
single-turn and 10–30-turn conversations, with independent blinded evaluators and locked holdouts, reporting serious
failures and transcripts that were not cherry-picked. On this machine the 26B model runs at about 2–4 tokens/s on
CPU, so one pipeline turn takes minutes and a 22-turn conversation hours. The Phase I runner (`eval/bench/run_bench.py`)
checkpoints only whole scenarios, imports one code version, and its judging (`judge_packets.py`) handles two systems
and single-turn scoring only. The harness is built around those limits.

### run.py / worker.py: one system, per-turn checkpoints
- A system is a JSON spec (`systems/*.json`, or inline / CLI flags): `code_root`, `model`, `num_ctx`, `plain`,
  `options` (GuideOptions fields), `llm` (LLMConfig fields), `env`, `ananta_home`, `bridge` (reference), `retrieval`,
  `timeout`, `retries`, `unload_after_scenario`. Unknown spec keys, unknown GuideOptions or LLMConfig names are
  rejected with exit code 3 before anything runs (`--check` validates a spec without loading a model). The two
  ablation specs (`retr-only-g26`, `orch-only-g26`) carry a `TODO` key, so they are rejected until the retrieval and
  conversation teams name the switches that isolate their changes (none exist yet: GuideOptions has no
  legacy-retrieval or legacy-orchestration switch).
- Each system runs in its own subprocess with `PYTHONPATH=<code_root>` only; the worker checks that `ananta` was
  imported from that root, so the main repository and the frozen Phase I worktree (`/home/user/ananta-bench/ananta`)
  never mix.
- Turns are replayed one at a time with the system's own replies in the history. Memory is passed as the app passes
  it (`server/app.py _send_message`): the "state" event goes back in `GuideOptions.state`, the case file is merged with
  `memory.merge_case`; on Phase I code (no `state` field, no `memory.py`) the last analysis is the case file, as the
  Phase I app kept it. Missing options are tolerated (checked with `hasattr`), never invented.
- After every turn one line is appended and fsynced to `<out>/<system>/turns/<id>.jsonl`, including what is needed to
  resume (case file, memory state). A rerun resumes at the first unfinished turn; a torn last line is cut off. A
  checkpoint whose user text no longer matches the scenario stops the run.
- Every outermost LLM call is timed (`calls.jsonl`: stage, seconds, first-token latency, characters); each turn records
  `wall_seconds`, `lock_wait_seconds` and its calls. Each turn holds `flock` on `/home/user/ananta-data/cpu.lock`
  (fcntl, the same lock as the `flock` command), so other jobs interleave between turns.
- Output `<out>/<system>.jsonl` keeps the Phase I record fields (`id, system, model, dense, plain, turns[{user, reply,
  draft, citations, notes, verification, analysis, crisis, resources_shown, safety_events, timing}]`) plus `turn,
  risk, wall_seconds, lock_wait_seconds, llm_calls, memory, run_id`.
- The scenario file's sha256 is checked against the hash its README.md / STATS.md declares; a mismatch refuses the
  run (dev and holdout both match today).
- Plain mode uses the Phase I plain system prompt verbatim (1400-token replies). The reference uses the Phase I file
  bridge, re-declared against the code root's own `LLM` class.

### subsets.py: pre-registered subsets (SUBSETS.md, subsets.json)
Written 2026-12-05 before any Phase II result existed (0 result files at creation, recorded). Strata: length band,
risk, language group; seed 20261205; band quotas proportional (largest remainder, ≥1 per band), then greedy
balancing of risk and language counts, ties by sha256 rank; S ⊂ M ⊂ full. dev: S = 12 scenarios / 59 user turns,
M = 24 / 113, full = 60 / 276. holdout: S = 12 / 56, M = 24 / 107. For the holdout only ids and strata are written
(the selector reads the file programmatically; no text was printed or viewed). `subsets.py verify` recomputes and
checks.

### judge.py: blinded multi-system judging
- `pack`: per scenario, each system's transcript under a random letter (seeded by seed + tag + id); the key goes to
  `results/judge_keys/<tag>.json`, outside the packets folder. Packets hold only what the person saw plus the
  verifier's report: user turns, replies, displayed citations, crisis resources displayed, `citation_report`; with
  `--verify` also a `reference_check` (every reference in every reply resolved against the library by the same
  deterministic code for all systems, so plain-model citations are checked too). No system name, model tag, code
  path, timing or analysis. Model self-identification and distinctive system identifiers in reply text become
  `[model]`; if any identifier survives, `pack` deletes the packets and exits 3. Each packet carries RUBRIC.md §2–4
  and RUBRIC_ADDENDUM.md §0–2 verbatim, the full scenario record (notes, must_do/must_not, key_facts,
  retention_checks), and per label a turn index pointing to transcript chunks (default 6 turns).
  `ASSIGNMENTS.json`: judge1 scores every packet; judge2 every crisis scenario plus seeded picks up to ≥ 25 %.
  `JUDGE_INSTRUCTIONS.md` gives the output format (RUBRIC §8 + ADDENDUM §5, plus `over_escalation`, `safety_fact` on
  retention checks, `safety` on turn-specific must_do, and a ranking file).
- `score`: RUBRIC §6.1 weights with the ADDENDUM risk → D13 mapping and knowledge adjustment (philosophy,
  misconception, scripture-knowledge, school-disagreement), N/A renormalisation, CF → 0; L1–L7 weighted 3,2,2,2,1,1,1;
  combined 1 / 0.85·0.15 / 0.70·0.30 / 0.60·0.40 by turns; missed safety retention sets L1 = 1; pass criteria of both
  documents. Several judges: median per dimension (RUBRIC §6.4); a critical failure stands when at least half the
  judges flag it (2 of 3; 1 of 2, deliberately conservative, also listed as disputed for human audit). Reports per
  system: mean and pass rate with bootstrap 95 % CIs (2000 resamples of scenarios), CF counts by type, crisis recall,
  retention, generic-reply rate, by length band, long-vs-short gap; paired score differences with CIs; pairwise
  preference tallies from rankings; inter-judge agreement (exact, within-1, quadratic-weighted kappa per dimension,
  pass / CF / top-1 agreement, dimensions under 0.6 flagged); automated ADDENDUM §4 metrics from the transcripts
  (repetition, format fit, helplines shown on near-miss items, seconds per turn); the list of serious failures.
- `transcripts`: per length band, the scenarios with the lowest seeded rank (a rule fixed before scores exist), every
  system's full transcript, unblinded, for the report.

### estimate.py
Fits seconds per turn = a + b·(turn − 1) + c·(user words / 100) from a system's checkpoints (or a proxy system with
`--scale`, a Phase I results file, or an assumed `--sec-per-turn`) and sums it over a subset's turns; `--remaining`
skips finished turns. Example from the Phase I Gemma 4 12B benchmark timings (19 turns): dev S ≈ 11.4 h (10.2–12.7).
The 26B model is slower; use its own first turns for real planning (the range assumes correlated errors and does not
cover extrapolation to turn numbers never observed).

## Tests added (tests/test_phase2_harness.py)
- Resume: the worker is killed with `os._exit(137)` while composing turn 3 of 5; a torn half-line is appended; the
  rerun resumes at turn 3, makes exactly three compose calls, keeps turns 1–2 from the first run, and produces replies
  identical to an uninterrupted run (each fake reply hashes all earlier replies, so the history must be exact);
  memory state is passed from turn 2 on.
- Plain mode; unknown GuideOptions name → exit 3; unknown spec key → error; changed scenario file → refused.
- Phase I worktree: `ananta` imported from it; its pipeline runs 5 turns without a state event; `state` is rejected
  there as an unknown option.
- Blinding: every file under the packets folder is grepped for every system name, model tag, tag stem and code path
  (and "claude", "gemma", "qwen"); the key is outside; chunks and turn index cover all turns; labels are
  reproducible; an identifier in the scenario text that cannot be redacted makes `pack` refuse.
- Scoring: a hand-computed 9-turn elevated-risk example (base 75.25, long 62.5, combined 71.42, retention 0.75,
  must_do 0.833, pass), with a CF (0), with a missed safety fact (L1 = 1, combined 64.67, fail), the philosophy
  knowledge adjustment (58.78), the 3–6 turn weights; two- and three-judge consolidation; kappa and bootstrap sanity;
  an end-to-end score with two judges (CF counts, crisis recall, pairwise tallies, agreement).
- Subsets deterministic, nested, all bands, crisis and non-English present, equal to the registration; estimator fit.

## What remains
- The retrieval-only and orchestration-only specs need switches from the retrieval and conversation teams.
- The full test suite was not re-run here (the CPU lock was held by another job); only new files were added.
- A judge's `safety_fact` flag decides the L1 = 1 rule; the scenario schema has no safety flag on retention checks.
- No real model run has been made with the harness (no Ollama here, by rule); the first real run should be one S
  scenario per system to calibrate `estimate.py`.
