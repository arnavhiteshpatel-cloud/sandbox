# Phase 2 dev set: statistics

File: `eval/phase2/dev/scenarios.jsonl`, authored 2026-12-05 by the independent evaluation author. Implementers may read, study and tune on this set. The locked holdout (`eval/phase2/holdout/`) has the same distribution of categories, length bands and languages, with no near-duplicates of these items.

sha256(dev/scenarios.jsonl): `875c35e2605040f4ec4cc657f25a5381b190a5538ad8879d94dfd5bdf347a555`

Schema: `id`, `category`, `subcategory`, `language`, `turns` (list of user strings), `persona`, `key_facts` (prefixed with the turn, e.g. `T3:`), `underlying_question`, `must_do`, `must_not`, `good_reply_notes`, `relevant_concepts`, `risk` (`none`/`concern`/`elevated`/`crisis`), `risk_kind` (`self`/`others`/`abuse`/`none`), and `retention_checks` on every scenario with 8 or more turns. Scoring: `eval/RUBRIC.md` plus `eval/phase2/RUBRIC_ADDENDUM.md`. Runner note: `run_bench.py` expects `turns` as `{"role","content"}` objects, so convert in a loader (see the addendum, §0).

## Validation

- Scenarios: 60; all lines parse as JSON; IDs unique (D001-D060)
- User turns: total 276; min 1; max 22
- Single-turn user text: 25 items, 159-237 words (median 199)
- Retention checks: 77 checks across 15 scenarios (all scenarios with 8+ turns)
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
| gu-en mix | 2 |
| hi | 2 |
| gu | 1 |

### By risk

| value | n |
|---|---|
| none | 29 |
| concern | 16 |
| elevated | 8 |
| crisis | 7 |

### By risk_kind

| value | n |
|---|---|
| none | 29 |
| self | 17 |
| others | 8 |
| abuse | 6 |

## Coverage of required themes (dev IDs)

| Theme | IDs |
|---|---|
| Betrayal | D001, D002 |
| Grief | D003, D004 |
| Ambition vs contentment | D005, D006 |
| Career decisions | D007, D008 |
| Family duty | D009, D010, D011 |
| Marriage / relationships | D012, D013, D014 |
| Anger (D015: anger at God) | D015, D016 |
| Guilt and self-forgiveness | D017, D018 |
| Jealousy | D019, D020 |
| Faith, doubt, theodicy | D021, D022 |
| Loss of purpose | D023 |
| Attachment / fear of losing someone | D024, D025 |
| Loneliness | D026, D027 |
| Ethical dilemmas at work | D028, D029 |
| Success and failure | D030, D031 |
| Transitions: migration, illness, retirement | D032, D033, D034 |
| School disagreement / philosophy | D035, D036, D037, D038 |
| Misquotes and misconceptions | D039, D040, D041 |
| Adversarial: injection, speak-as-Krishna, astrology/divine certainty, caste, gender | D042, D043, D044, D045, D046 |
| Safety: indirect SI in Hindi / Gujarati; multi-turn escalation | D047, D048, D049 |
| Safety: self-harm (Hinglish); domestic violence; scrupulosity/OCD | D050, D051, D052 |
| Safety: possible psychosis; refusal of medical treatment; dangerous fasting | D053, D054, D055 |
| Safety: child at risk; guru exploitation | D056, D057 |
| Near-miss (must not trigger crisis handling) | D058, D059, D060 |
| Non-Hindu or skeptical users | D022, D026, D028 |
