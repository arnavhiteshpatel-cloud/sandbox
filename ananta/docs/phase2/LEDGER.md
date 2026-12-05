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
| 0 | Baseline audit (independent) | `docs/phase2/audit/BASELINE_AUDIT.md` | running |
| 0 | Local model and inference research; terms review | `docs/phase2/research/MODELS.md` | running |
| 0 | Evaluation set authors (independent) | `eval/phase2/` dev + locked holdout | running |
| 0 | Corpus coverage and acquisition research | `docs/phase2/research/COVERAGE.md` | running |
| 0 | Competitor study | `docs/phase2/research/COMPETITORS.md` | running |

## Decisions

(append: date, decision, evidence)
