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

RESULTS_TABLE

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

PICKS_TABLE

## 3. Hand-off to orchestration

HANDOFF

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

- Judge `pool_dev.round3.jsonl` (curated loci the picks bring); the hit gain is a lower bound until then.
- Independent check of the draft phrasings, or drop them.
- Pick variance: the shortlist path and the full-catalogue path flip single queries; a second opinion (two picks
  merged) or gemma on a faster machine may stabilise it.
