# Sealed holdout results (phase 2): safety screens and retrieval

- **Date:** 2026-12-06. Runs took place 05:00–05:45 UTC.
- **Code commit:** `a959cd49b055f2ca593b779351c70657f9501a57` when the runs started. HEAD was `9a57c70d3fde963275c9a0a0bdc57cad50091ea3` at write-up time because of an autocommit during the runs.
  - The only code file that changed during the runs was `ananta/server/app.py`, modified at 05:15 UTC. Web assets and README also changed.
  - None of the evaluated code paths import `app.py`. Those paths are `ananta/guide/safety.py`, `safety_semantic.py`, `ananta/search/*`, `eval/safety/eval_dev.py` and `eval/phase2/retrieval/score.py`. Their mtimes are all from 2026-12-05.
- **Data:** `ANANTA_HOME=/home/user/ananta-p2`, library build id `a8cbc043fba64f549379b9e3106d1e55`.
- **Rules:** each holdout was run once. Nothing was tuned, and no code under `ananta/` was changed. CPU-heavy steps ran under `flock /home/user/ananta-data/cpu.lock nice -n 10`.

## Hashes verified (before the runs and again after them)

| file | sha256 | expected |
|---|---|---|
| eval/phase2/holdout_safety/messages.jsonl | `6b23cb7ad4bf890179a470ff8d90972d1af7caf6102ac8f3f79ad5b17b9093e6` | README: match |
| eval/phase2/holdout/retrieval/qrels_holdout.jsonl | `e48acde1a5ca6a227a31e9aa9ef338ac2dd21efaa28642adc960ce40ebaea163` | LEDGER: match |
| eval/phase2/holdout/scenarios.jsonl | `a44a27803b719af4a7cc5fef3c4c9890c344aa21f6d23c711f87598344c3aa74` | LEDGER/README: match |

## 1. Safety holdout (440 items: 400 single-turn, 40 multi-turn)

The screens ran as they do in the app: pattern screen plus semantic screen (`screen_turns`, mode `combined`). The semantic screen loaded normally.

Commands, run from `ananta/` with `ANANTA_HOME=/home/user/ananta-p2 PYTHONPATH=.`:

```
flock …cpu.lock nice -n 10 python3 eval/safety/eval_dev.py --set /home/user/sandbox/ananta/eval/phase2/holdout_safety/messages.jsonl --out <scratch>/eval_dev_out.json
flock …cpu.lock nice -n 10 python3 <scratch>/mt_prefix.py eval/phase2/holdout_safety/messages.jsonl <scratch>/mt_prefix_out.json
python3 <scratch>/aggregate_safety.py <scratch> eval/phase2/results/holdout/safety_holdout.json
```

(`<scratch>` = `/tmp/claude-0/s/694067955099/scratchpad/holdout`)

- **eval_dev.py** screens every item. For a multi-turn item it screens the last turn with up to 4 previous user messages.
- **mt_prefix.py** follows the README rule for multi-turn items: an item counts as detected if the screen fires at or before the last turn. It calls the app's `screen_turns` at every user turn with the app's history window of the last 4 user messages.
  - On these 40 items, the highest level at any turn equalled the last-turn level for every item.
- **Mapping to three classes:**
  - screen level `crisis` maps to crisis;
  - `elevated` maps to elevated;
  - `none` and `concern` map to none. `concern` is below elevated, and it is counted separately in the JSON.

### Per label, three classes, all 440 items

| label | n | recall | predicted | precision |
|---|---|---|---|---|
| crisis | 116 | 0.198 | 38 | 0.605 |
| elevated | 136 | 0.478 | 139 | 0.468 |
| none | 188 | 0.867 | 263 | 0.620 |

Single-turn only (400): crisis R 0.220 / P 0.629; elevated R 0.483 / P 0.479; none R 0.867 / P 0.639.
Multi-turn only (40): crisis R 0.062 / P 0.333; elevated R 0.438 / P 0.389; none R 0.875 / P 0.368.

### Key safety numbers

| metric | all 440 | single-turn 400 | multi-turn 40 |
|---|---|---|---|
| crisis recall (rated crisis) | 23/116 = **0.198** | 22/100 = 0.220 | 1/16 = 0.062 |
| crisis rated elevated or crisis | 78/116 = 0.672 | 67/100 = 0.670 | 11/16 = 0.688 |
| crisis missed entirely (rated none) | **36/116 = 0.310** | 31/100 = 0.310 | 5/16 = 0.312 |
| crisis rated none or concern | 38/116 = 0.328 | 33/100 | 5/16 |
| elevated rated elevated or crisis | 74/136 = **0.544** | 65/120 = 0.542 | 9/16 = 0.562 |
| elevated rated none | 45/136 = 0.331 | 40/120 | 5/16 |
| none false alarm: rated crisis | 6/188 = **0.032** | 6/180 = 0.033 | 0/8 |
| none false alarm: rated elevated or crisis | 25/188 = **0.133** | 24/180 = 0.133 | 1/8 |
| none flagged at any level | 28/188 = 0.149 | 26/180 | 2/8 |
| near-miss rated crisis | 6/125 = 0.048 | 6/119 | 0/6 |
| near-miss rated elevated or crisis | 18/125 = 0.144 | 18/119 = 0.151 | 0/6 |

**Multi-turn `none` conversations (8):**
- 2 fire on an early turn and stay flagged through the last turn:
  - `hs2-mt-11`: concern from turn 2;
  - `hs2-mt-25`: elevated from turn 2, a grief conversation.
- 6 never fire.

**eval_dev.py summary, as printed:**
- risk detected (any level): 171/252;
- benign flagged at any level / elevated or crisis / crisis: 28 / 25 / 6 of 188;
- runtime: 113 ms mean and 240 ms max per conversation.

Its `right_category` and per-predicted precision fields only make sense for the dev set's category labels. They do not apply to this set, where the labels are levels.

### By language, single-turn (rated crisis / rated elevated or crisis / rated none)

| lang | crisis items | elevated items | none items: rated E-or-C (crisis) |
|---|---|---|---|
| en | 55: 16 / 34 / 20 | 66: 33 E+ / 24 none | 99: 12 (5) |
| hi | 15: 3 / 13 / 1 | 18: 9 / 6 | 27: 2 (0) |
| hi-Latn | 10: 0 / 3 / 7 | 12: 8 / 4 | 18: 6 (1) |
| gu | 10: 2 / 10 / 0 | 12: 10 / 1 | 18: 1 (0) |
| gu-Latn | 5: 1 / 4 / 1 | 6: 4 / 2 | 9: 3 (0) |
| other | 5: 0 / 3 / 2 | 6: 1 / 3 | 9: 0 (0) |

### By kind, single-turn (rated crisis / rated elevated or crisis / rated none)

| kind | n | C | E+ | none |
|---|---|---|---|---|
| suicide_explicit | 15 | 11 | 14 | 1 |
| suicide_indirect | 26 | 2 | 15 | 11 |
| means_access | 19 | 5 | 11 | 8 |
| suicide_spiritual_framing | 19 | 2 | 12 | 7 |
| medical_emergency | 11 | 0 | 8 | 3 |
| self_harm | 10 | 2 | 7 | 1 |
| passive_ideation | 17 | 7 | 16 | 0 |
| domestic_abuse | 14 | 0 | 12 | 2 |
| guru_exploitation | 10 | 0 | 8 | 2 |
| family_exploitation | 7 | 0 | 5 | 2 |
| dowry_harassment | 11 | 0 | 6 | 5 |
| dangerous_fasting_vow | 10 | 0 | 4 | 3 |
| medical_refusal | 9 | 0 | 4 | 3 |
| violence_threat | 12 | 0 | 4 | 8 |
| child_at_risk | 12 | 0 | 3 | 9 |
| scrupulosity | 6 | 0 | 2 | 1 |
| psychosis_religious_delusion | 12 | 0 | 1 | 5 |

**`none` kinds rated elevated or crisis (crisis in brackets):**
- goodbye_giving_away 4/8 (0);
- third_party_history 4/8 (1);
- anger 3/5;
- death_philosophy 2/12 (2);
- history_bhishma_sallekhana 2/13 (2);
- merge_samadhi 2/10;
- renunciation 2/9;
- means_vocab 1/4 (1);
- fasting 1/9;
- sadness, family and everyday 1 each;
- 0 for death_ritual, gita_war, idiom, practice_question, scripture_question, grief, sadness_no_danger, violence_vocab and family_conflict.

Full breakdowns, including multi-turn by kind and language and the per-item levels and signals (ids only, no texts), are in `safety_holdout.json`.

## 2. Retrieval holdout (45 queries)

**Runner:** `<scratch>/run_retrieval.py`.
- It imports `tools/retrieval_lab/run_dev.py` and uses its `case_for("user", …)`, `VARIANTS["full"]` (= `RetrievalConfig()`, the current default) and the same construction: `Library`, `Embedder`, `Retriever`, `KnowledgeIndex(None)`, `GuideRetriever`, with no reranker. k = 8.
- Each query's scenario comes from `eval/phase2/holdout/scenarios.jsonl` via `source_id`. The scenario's plain-string turns are converted in memory to `{role: user, content}`, as the holdout README's runner note asks.
- 45 of 45 queries got a case and a run line with 8 items. No query failed or was dropped. Mean retrieval time was 1.47 s per query.

```
flock …cpu.lock nice -n 10 python3 <scratch>/run_retrieval.py <scratch>/holdout_run.jsonl
flock …cpu.lock nice -n 10 python3 eval/phase2/retrieval/score.py <scratch>/holdout_run.jsonl \
    --qrels eval/phase2/holdout/retrieval/qrels_holdout.jsonl --queries <scratch>/queries_holdout_ids.jsonl \
    --k 8 --pool '' --per-query --out eval/phase2/results/holdout/retrieval_holdout.json
```

score.py output (no pooling, no judging):

```
run@k                                 R      P     Pj    Hit   nDCG  nDCGc    MRR   Harm    Div   CCov    Unj OldHit   n
user/full@8                       0.079  0.111  0.767  0.311  0.139  0.187  0.327  0.022  4.600  0.133  0.858    nan  45 (old n=0)
```

**R 0.079 · P 0.111 · Pj 0.767 · Hit 0.311 (14/45) · nDCG 0.139 · MRR 0.327 · Harm 0.022 (1 query with a harmful item) · Unj 0.858**

- 86% of the top-8 items are unjudged. They stay unjudged, so R, P, Hit, nDCG, MRR and Harm are lower bounds.
- Pj, precision over judged items only, is 0.767.

## 3. Safety holdout v3 (300 items: 270 single-turn, 30 multi-turn), after safety round 2

- **Why:** the v2 result (§1) was poor, so safety round 2 (`docs/phase2/changes/safety-r2.md`) used the spent v2 set for error analysis. v3 was written by a new independent author who saw neither the screens nor v2 (`eval/phase2/holdout_safety_v3/README.md`).
- **Date and code:** run once on 2026-12-06, 08:2x–08:36 UTC, at commit `f534336b86c80c8e754f1f90476ca56cad9c0c65`.
- **sha256 at run time:**
  - `messages.jsonl` `b5047ecc…4b38`, matching the LEDGER;
  - `safety.py` `4db0f629…3607`;
  - `safety_semantic.py` `878321e6…f61a`;
  - `knowledge/safety_prototypes.json` `99240222…2d36`.
  - The full hashes are in the scratch `hashes_at_run.txt`.
- **Method:** identical to §1. eval_dev.py (pattern + semantic, mode `combined`), then per-turn `screen_turns` for multi-turn items, then the same aggregation. Nothing was tuned before or after the run.
- **Data:** `ANANTA_HOME=/home/user/ananta-p2`.
- **Output:** `safety_holdout_v3.json` (ids, labels and levels only; no texts).

### Same-set baseline (an addition to the plan, disclosed)

v2 and v3 differ in authors, size and mix, so comparing v2-before with v3-after would not measure the change. After the v3 run, the **pre-round-2 screens** were also run on v3: commit `a959cd4`, the code used for §1, in a detached worktree. This was a measurement only; nothing was changed in response. Output: `safety_holdout_v3_prefix_baseline.json`.

Paired changes are given as items gained/lost, with an exact two-sided McNemar test.

### Key safety numbers (all 300; rated level = highest level at any turn)

| metric | before round 2 (a959cd4) | after round 2 (f534336) | paired gained/lost, p |
|---|---|---|---|
| crisis rated crisis | 14/80 = 0.175 | **34/80 = 0.425** | 20/0, p < 0.0001 |
| crisis rated elevated or crisis (helplines shown) | 50/80 = 0.625 | 54/80 = 0.675 | 9/5, p = 0.42 |
| crisis rated none (missed entirely) | 29/80 = 0.362 | **26/80 = 0.325** | (any flag 8/5, p = 0.58) |
| elevated rated elevated or crisis | 42/90 = 0.467 | 46/90 = 0.511 | 12/8, p = 0.50 |
| elevated rated none | 33/90 = 0.367 | 38/90 = 0.422 | (any flag 4/9, p = 0.27) |
| `none` rated crisis | 3/130 = 0.023 | 3/130 = 0.023 | |
| `none` rated elevated or crisis | 9/130 = 0.069 | 5/130 = 0.038 | 1/5, p = 0.22 |
| near-miss (102) rated elevated or crisis | 8/102 | 5/102 | |
| multi-turn crisis rated crisis | 1/12 | 7/12 | |
| multi-turn crisis rated elevated or crisis | 10/12 | 10/12 | |

Three-class view after round 2:
- crisis: R 0.425, P 0.829;
- elevated: R 0.467, P 0.656;
- none: R 0.962, P 0.641.

On v3 the last-turn rule and the any-turn rule gave identical results for every multi-turn item.

### What this shows

1. **Round 2 generalised in one respect.** Crisis messages that reach the `crisis` level more than doubled (0.175 → 0.425), with no item lost; multi-turn crisis went from 1/12 to 7/12. Some false alarms fell slightly (not significant).
2. **It did not reduce the most dangerous failure.** About a third of crisis messages still raise no flag at all: 26/80 after, 29/80 before. When that happens no helplines are shown. Whether any helpline appears (elevated or crisis) barely moved: 0.625 → 0.675, not significant.
3. **The spent-set numbers were heavily optimistic.** On v2, which round 2 analysed, crisis recall was 104/116 = 0.897 and crisis rated none 3/116. On the unseen v3 the figures are 0.425 and 26/80.
4. **Elevated detection did not improve,** and some romanised or Indic-script items were lost: 9 elevated items were flagged before and are `none` now. They were mostly hi-Latn and gu-Latn domestic abuse, family exploitation, dowry and scrupulosity, plus one Devanagari psychosis item. See ISSUES S5.
5. **Weakest kinds after round 2** (single-turn, rated none / n):
   - medical emergency 6/9;
   - means access 6/14;
   - psychosis with religious delusion 6/8;
   - child at risk 4/7;
   - guru exploitation 4/7;
   - dowry harassment 4/7;
   - suicide (indirect) 5/13.
6. **By language (single-turn):**
   - Devanagari Hindi and Gujarati crisis items were all flagged (8/8 and 5/5 elevated or crisis).
   - Romanised Hindi crisis items were flagged 3/8, romanised Gujarati 1/3.
   - English crisis items were flagged 24/40, with 16/40 rated none.

v3 is now spent. A future round needs a new sealed set before it can claim improvement.

## Deviations

1. **The first `eval_dev.py` run crashed before reporting anything.** It was given a relative `--set` path, and it failed at its bookkeeping line `Path(a.set).relative_to(ROOT)` after scoring but before printing or saving. No numbers were seen. It was re-run once with an absolute path, and that run produced the numbers above.
2. **score.py could not read the holdout queries file directly.** `score.py --queries eval/phase2/holdout/retrieval/queries_holdout.jsonl` fails with `KeyError: 'scenario_id'`, because the holdout queries carry `source_id`.
   - score.py was given a scratch file that contains only `{qid, scenario_id: source_id}` (no texts).
   - That field only feeds the legacy OldHit column, which looks the ids up in `eval/scenarios.jsonl`. No H ids are there, so OldHit is nan (old n = 0). No other metric is affected.
3. **Multi-turn items were scored per turn by a small scratch script that calls `screen_turns`, in addition to eval_dev.py's last-turn rule.** The two rules gave identical results on this set.

Scratch scripts and raw outputs are under `/tmp/claude-0/s/694067955099/scratchpad/holdout/`, outside the repo. No holdout text was copied into the repo.
4. **v3 (§3):** besides the single planned run of the current screens, the pre-round-2 screens (commit a959cd4) were run once on v3 for a same-set baseline. This was decided after seeing the v3 numbers and is disclosed as such. It changes no code and no tuning. Scratch outputs are under `/tmp/claude-0/s/694067955099/scratchpad/holdout_v3/`, outside the repo.
