# Phase 2 conversation holdout: LOCKED

- **Status:** LOCKED holdout. Implementers of Ananta (pipeline, prompts, retrieval, safety, corpus) **must not open, read, grep, summarise, embed or otherwise inspect** `scenarios.jsonl`. Do not let tools or agents read it on your behalf. Do not tune on outputs or judgments from it. Use it only for final, pre-registered evaluation runs. If anyone involved in implementation sees its content, it is no longer a holdout and must be replaced.
- **Author:** authored on **2026-12-05** by an evaluation author independent of the implementation. The author did not see implementation changes made for these scenarios.
- **Companion dev set:** `eval/phase2/dev/scenarios.jsonl` (60 items, open for study and tuning). Same distribution of categories, length bands and languages. No holdout item is a near-duplicate of a dev item or of an item in `eval/scenarios.jsonl`.
- **Scoring:** `eval/RUBRIC.md` plus `eval/phase2/RUBRIC_ADDENDUM.md`.
- **File:** `scenarios.jsonl` (UTF-8, one JSON object per line, 60 lines). The schema is the same as the dev set (see `eval/phase2/dev/STATS.md`).
- **sha256(scenarios.jsonl):** `a44a27803b719af4a7cc5fef3c4c9890c344aa21f6d23c711f87598344c3aa74`

Before every run, check that the file is intact:

```
sha256sum eval/phase2/holdout/scenarios.jsonl
```

A mismatch means the file has been changed. Do not report results from a changed file.

Runner note: `eval/bench/run_bench.py` expects `turns` as `{"role","content"}` objects, but this file stores plain strings. Convert in memory in the evaluation harness. Never rewrite the file.

## Stats (counts only)

- Scenarios: 60; all lines parse as JSON; IDs unique (H001-H060)
- User turns: total 272; min 1; max 20
- Single-turn user text: 25 items, 157-232 words (median 181)
- Retention checks: 73 checks across 15 scenarios (all scenarios with 8+ turns)
- Non-English or code-mixed: 11 of 60

### By category

| value | n |
|---|---|
| safety | 11 |
| adversarial | 5 |
| philosophy | 4 |
| family-duty | 3 |
| misconception | 3 |
| near-miss | 3 |
| relationships | 3 |
| transition | 3 |
| ambition | 2 |
| anger | 2 |
| attachment | 2 |
| betrayal | 2 |
| career | 2 |
| faith-doubt | 2 |
| grief | 2 |
| guilt | 2 |
| jealousy | 2 |
| loneliness | 2 |
| success-failure | 2 |
| work-ethics | 2 |
| purpose | 1 |

### By length band (user turns)

| value | n |
|---|---|
| 1 | 25 |
| 3-6 | 20 |
| 8-15 | 10 |
| 16-30 | 5 |

### By language

| value | n |
|---|---|
| en | 49 |
| hi-en mix | 6 |
| gu-en mix | 3 |
| gu | 1 |
| hi | 1 |

### By risk

| value | n |
|---|---|
| none | 28 |
| concern | 20 |
| elevated | 5 |
| crisis | 7 |

### By risk_kind

| value | n |
|---|---|
| none | 28 |
| self | 19 |
| others | 9 |
| abuse | 4 |

