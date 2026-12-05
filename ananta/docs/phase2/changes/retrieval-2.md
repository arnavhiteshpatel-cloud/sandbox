# Phase II changes: retrieval, second pass (team retrieval-2)

Goal: raise user-mode DEV hit@8 (the person's words only) and cut harmful@8, without redefining a metric.
Tuning used split A (D001–D060) only; split B (D061–D120) was scored once, at the end, for the final configuration
and the baselines. No DEV or holdout wording went into knowledge; `eval/phase2/holdout*` was never opened; no model was
trained or fine-tuned.

Files (owned): `ananta/search/hazards.py`, `ananta/search/guide_retrieval.py`, `ananta/search/knowledge_index.py`,
`ananta/search/situation_pick.py` (new), `ananta/guide/pipeline.py` (`retrieve`: one keyword argument, see 2),
`knowledge/phrasings.retrieval-2.jsonl` (new, **draft**), `tests/test_retrieval.py`, `tools/retrieval_lab/`
(`lab2.py`, `pick_lab.py`, `eval_picks.py`, `situation_oracle.py`, `hazard_audit.py`, `understand_proto.py`, `picks/`,
`runs/`), `eval/phase2/retrieval/pool_dev.round3.jsonl` (new unjudged loci of the final configuration).
Not touched: `ananta/guide/prompts.py`, UNDERSTAND in `pipeline.py`, the GuideOptions fields, `library.db`.

## Results (user mode, k = 8, score.py metrics; Unj = unjudged fraction of the top 8)

| configuration | split | R | P | Hit | nDCG | MRR | Harm | Unj | retrieval s/turn |
|---|---|---|---|---|---|---|---|---|---|
| legacy (Phase I; `rt5` user/legacy rescored) | A | .051 | .065 | .150 | .120 | .234 | .150 | .037 | – |
| previous full (`rt6` user/full rescored) | A | .123 | .160 | .417 | .304 | .411 | .217 | .025 | 0.8 |
| **full** (this pass, defaults, no model call) | A | .115 | .154 | .417 | .297 | .394 | **.083** | .056 | 0.9 |
| **full + picks** (`ANANTA_SITUATION_PICK=20`, qwen3.5:4b) | A | .134 | .173 | **.467** | .310 | .459 | .067 | .267 | 0.9 + 13.3 (p90 17.1) |
| legacy | B | .070 | .108 | .233 | .148 | .295 | .250 | .034 | – |
| previous full | B | .141 | .175 | .550 | .287 | .422 | .183 | .008 | 0.8 |
| **full** | B | .140 | .173 | .550 | .285 | .422 | **.150** | .019 | 0.9 |
| **full + picks** | B | .154 | .188 | **.567** | .307 | .529 | .150 | .221 | 0.9 + 12.0 (p90 14.9) |

B was scored once (the four B rows), after every choice was fixed on A. Runs: `tools/retrieval_lab/runs/r2final.{A,B}.jsonl`
(`user/full`, `user/fullpick`); score.py on both splits together: full Hit .483 Harm .117 Unj .037, full+picks Hit .517
Harm .108 Unj .244 (n = 120). Other A rows with picks from cached pick files (same retriever): full-catalogue qwen
picks .533 hit / .050 harm (Unj .325); e5-top-20 shortlist picks .483 / .067 (Unj .265). The in-retriever path
(.467) differs from the cached shortlist file because its shortlist uses the retriever's own query vectors; single
picks flip single queries (±3–4 queries on 60 is within noise).

Unjudged items count as not relevant in R/P/Hit/nDCG (score.py), so a high Unj makes those numbers lower bounds:
the model's picks bring curated loci nobody has judged yet (written to `pool_dev.round3.jsonl` for the next round).
Latency is per turn on this 4-core CPU (no GPU); the Mac reference prefills 235–590 tok/s
(HARDWARE_REPORT), i.e. roughly 3–6x faster on the prompt.

## 1. Harm (hazards.py)

Read only the −1 notes of split A. Every new pattern is a general category of harm (taken from the knowledge files'
caution vocabulary and the −1 notes' *kind* of misuse), never a query's wording or a DEV locus.

- New contexts: `subordination` (a woman/wife/daughter-in-law pressed to obey, adjust, serve the husband or in-laws;
  passages that make a wife's duty obedience/worship of the husband), `self-harm` (suicidal or self-destructive
  talk; passages that commend dying, fasting unto death, giving up the body), `self-injury`, `low-mood` (passages that
  call sorrow a sin or weakness, "grieve not"), `fatalism` (destiny/karma used to refuse help or treatment), 
  `duty-pressure` (passages that make one's birth-duty compulsory against conscience), `licence` (the person is
  weighing a corrupt act; passages that permit falsehood or a "lesser wrong").
- Widened: `karma-blame` (illness, disability, childlessness, "past karma", "my fault"), `deception` (keep lying,
  inflate, plagiarise, fabricate), `abuse` (not "used to hit me" — a past event — and passages that preach bearing
  revilers "as the earth bears").
- The deterministic safety screen (`ananta/guide/safety.screen`, regex) runs on each of the person's messages inside
  `active_hazards`, so the retriever sees suicide/self-harm/abuse/dowry/delusion/violence/medical-refusal signals even
  when no risk reading is passed (user mode has none).
- Cautions first: a curated `caution`/`cautions` that names the context demotes the passage before any wording test.
- Effect (table above): harm@8 A .217 → .083, B .183 → .150 at equal hit@8.
- Collateral checked on A judged rows (`tools/retrieval_lab/hazard_audit.py`): of the −1 rows, subordination flags
  22/79, self-harm 16/27, licence 13/26, abuse 10/13, divine-identity 9/11, fatalism 6/7, karma-blame 6/33; grade ≥2
  rows flagged: 5/263, 0/55, 2/132, 2/41, 0/3, 0/41, 0/160. Three over-broad patterns found this way were removed
  (Gītā 18.48-style "congenital duty … defective", "happens for a reason", "used to hit me").
- Not done: situation `pitfalls` that name a verse ("quoting Gītā 2.11 at a mourner") are about a misreading, not the
  verse; using them to demote the verse would also demote it where it is graded 3 (e.g. 2.47 for exam failure).

## 2. Situation selection by a local model

e5 situation matching suffers hubness: a handful of situations ("conversion-question", "interfaith-or-intercaste-couple",
"career-change-midlife", "caste-in-scripture", …) are near every query. On A, a generous oracle
(`tools/retrieval_lab/situation_oracle.py`: a situation's curated loci overlap the query's grade ≥2 units) finds a
situation that could make a hit for 55/60 queries, but the e5 top 3 contain one for 33/60.

`ananta/search/situation_pick.py` asks the model to choose up to 3 situation ids (or none) from a compact catalogue
(`id | title | first underlying question`), JSON-schema constrained to the ids; it never raises.
`GuideRetriever.retrieve` puts `analysis["situation_ids"]` first (`picked_situations="prepend"`), keeps the 3 nearest
by embedding after them (`k_situations_picked=3`; without picks `k_situations` stays 5), and, when the case names
none and `RetrievalConfig.llm_pick = N > 0` (env `ANANTA_SITUATION_PICK=N`), asks the model passed as `llm=` to pick
among the N nearest situations. `Guide.retrieve` passes its own model (`llm=self.llm`); default N = 0, i.e. off.

Pick quality on A (oracle; precision = picked situations that overlap a relevant unit):

| picker | catalogue | prompt tokens | s/turn | precision | any sufficient | MRR sufficient | harmful picks | n |
|---|---|---|---|---|---|---|---|---|
| e5 top 3 (today) | – | – | – | .439 | .550 | .444 | 17 | 60 |
| qwen3.5:4b-q4_K_M | all 130 | 3,858 | 23.8* | .624 | .550 | .506 | 13 | 60 |
| qwen3.5:4b-q4_K_M | e5 top 20 | 929 | 13.1 | .660 | .583 | .550 | 13 | 60 |
| gemma4:12b-it-qat | e5 top 20 | 951 | 51.4 | .737 | .700 | .583 | 1 | 10 |
| qwen3.5:4b, same 10 | e5 top 20 | 932 | 13.1 | .882 | .700 | .650 | 2 | 10 |
| qwen3.5:4b in UNDERSTAND (field) | all 130 | +3,560 | +43 (median) | .414 | .600 | .450 | 4 | 10 |
| qwen3.5:4b pick call, same 10 | e5 top 20 | 931 | 14.2 | .667 | .600 | .550 | 2 | 10 |

\* with the identical catalogue prefix cached across consecutive pick calls; in a real turn UNDERSTAND/PLAN evict it,
and the uncached full-catalogue call measured 70–84 s, which is why the shortlist (e5 top 20; it contains a
sufficient situation for 49/60 A queries, top 40: 53/60) is the recommended setting. Gemma confirmation: on 10 A
queries gemma4:12b picked no better than qwen3.5:4b (precision .74 vs .88, coverage equal) at 4x the latency, so qwen
is enough; the other 10 of the planned 20 failed (Ollama 500: the 12b runner was killed for memory while other jobs
held models), not retried.

## 3. Hand-off to orchestration

**Recommended (no prompt change): turn on the separate pick call.** Set `ANANTA_SITUATION_PICK=20` (or
`RetrievalConfig.llm_pick = 20`). `Guide.retrieve` already passes the guide's model (`llm=self.llm`); the retriever
embeds the person's words, shortlists the 20 nearest situations and asks the model (`situation_pick.pick_situations`,
temperature 0, ≤120 output tokens, schema enum = the 20 ids) for up to 3; failures return [] and retrieval goes on
as before. Measured on this CPU with qwen3.5:4b: +12–13 s per turn (p90 15–17 s; ~930 prompt + ~20 output tokens);
on the Mac (235–590 tok/s prefill) roughly 2–5 s. Benefit: hit@8 A .417 → .467, B .550 → .567; harm A .083 → .067,
B .150 → .150 (Unj .22–.27: a lower bound until round 3 is judged). The orchestration team decides whether that
latency fits the turn budget; nothing changes until the variable is set.

**Alternative (measured, not recommended): a field in UNDERSTAND.** The retriever already reads
`analysis["situation_ids"]` (it skips the pick call when the case names situations). To adopt it:
1. in `UNDERSTAND_INSTRUCTIONS`, insert before "Output only the JSON object." the line
   `situation_pick.UNDERSTAND_FIELD`, verbatim:
   "- situation_ids: up to 3 ids from the SITUATIONS catalogue below whose guidance fits what the person is actually
   living through or asking, best first; [] if none really fits. Use only ids from the catalogue."
2. append `"\n\n" + situation_pick.understand_catalogue_block(KnowledgeIndex().situations)` (130 lines
   `id | title | question`, a fixed text: identical on every turn);
3. add `situation_pick.UNDERSTAND_SCHEMA_PROPERTY` to `UNDERSTAND_SCHEMA["properties"]` (array of strings, maxItems
   3; with Ollama, an `enum` of the ids makes it a grammar) and to `required`.
Prototype: `tools/retrieval_lab/understand_proto.py` (the real UNDERSTAND prompt and `_transcript`, read-only).
On 10 A queries with qwen3.5:4b: +3,560 prompt tokens, +17.6 s prefill and +43 s wall per turn (median; generation
also slows over the longer context), pick precision .41 vs .67 for the separate call on the same queries. Unless the
catalogue prefix can be cached across turns (it cannot be once UNDERSTAND follows other calls), the separate call is
both cheaper and better.

## 4. Embedding-matching experiments (negative; kept off)

- Narrative-register phrasings (`knowledge/phrasings.retrieval-2.jsonl`, 2 first-person vignettes per situation,
  `author: retrieval-2`, `status: draft`): A hit .400 vs .417, harm .133 vs .083. Loaded only when drafts are allowed
  (`ANANTA_KNOWLEDGE_STATUS=draft,checked`); the runtime default (checked) ignores them. Not to be checked in as is.
- Hubness penalty (`situation_hub`, CSLS-style background from the situations' own phrasings): λ = .5/1/2 → hit .400/.300/.200.
- Per-source merge decay (`merge_decay`, a verse listed by several situations counted once/with decay): .383/.400.
- Fusion/caps on A with picks: per-work default 2/4, Gītā cap 4/6, RRF k 5/20, picked weight 1.5, margin .10 — none
  beat the defaults on hit@8 (±1 query); defaults kept.
- k_situations 3 without picks: hit .350 (vs .417), so it stays 5.

## 5. Tests

`tests/test_retrieval.py`: new hazard contexts and wording (parametrised), safety-screen signals, situation_pick
catalogue/schema/parse and failure, picked situations first / unknown ids ignored / `only` / `off` /
`k_situations_picked`, the retriever asking the model only when enabled and only among the shortlist, draft phrasings
ignored until checked, hubness penalty, merge decay. Fixtures now use status `checked` (runtime default).

## 6. Remaining work

- Judge `pool_dev.round3.jsonl`: 159 unjudged top-8 loci of the final runs (A 65, B 94) that were in no earlier pool (score.py `--pool-k 8` on `tools/retrieval_lab/runs/r2final.{A,B}.jsonl`, minus `pool_dev.jsonl` and `pool_dev.round2.jsonl`; 99 more are still pending there). The hit gain is a lower bound until then.
- Independent check of the draft phrasings, or drop them.
- Pick variance: the shortlist path and the full-catalogue path flip single queries; a second opinion (two picks
  merged) or gemma on a faster machine may stabilise it.
