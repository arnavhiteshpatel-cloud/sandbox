# Phase II changes: retrieval, third pass (team retrieval-3)

Goal: raise relevant-source hit@8 on DEV split A (D001–D060; the owner's target is ≥85%, E5 measured .433) without
redefining the metric and without raising harm. Tuned on split A only. Split B was **not** scored (it was used once
by retrieval-2). Nothing under `eval/phase2/holdout*` or any locked set was opened. No relevance was judged by this
team: unjudged items are reported as unjudged and pooled for the next round. No model call and no LLM run.
`knowledge/*.jsonl` is **unchanged** (no situation or note was edited), so the knowledge files need no re-check from
this pass.

Files: `ananta/search/hazards.py`, `ananta/search/knowledge_index.py`, `ananta/search/guide_retrieval.py`,
`tests/test_retrieval.py` (+10 tests), `tools/retrieval_lab/run_dev.py` (variants `r2-hazards`, `r3-lex`, `r3-why`,
`r3-lex-why`), `tools/retrieval_lab/lab3_analyze.py`, `tools/retrieval_lab/lab3_match.py` (new),
`eval/phase2/retrieval/pool_dev.round5.retrieval3.jsonl` (new: 290 unjudged top-8 loci of the runs below),
`eval/phase2/retrieval/results/retrieval3.A.json` (score.py output).

Setup: library `/home/user/ananta-p2` read-only (through a scratch ANANTA_HOME whose `library.db`, corpus and models
are symlinks and whose `vectors/` is a private copy, so the new `why` vectors were never written into ananta-p2);
`tools/retrieval_lab/lab2.py` (score.py's own functions) and then `score.py` itself on the same run lines; qrels
`qrels_dev.jsonl` sha256 567b1b44…5614 (5,749 judgments, unchanged). User mode (the person's words only), k = 8,
inherit commentary policy. The E5 row reproduces exactly.

## Results (split A, n = 60, k = 8)

| configuration | R | P | Pj | Hit | nDCG | nDCGc | MRR | Harm | Unj |
|---|---|---|---|---|---|---|---|---|---|
| E5 / retrieval-2 hazards (`r2-hazards`) | .126 | .156 | .162 | .433 | .306 | .308 | .406 | .150 | .021 |
| **full = new default (retrieval-3 hazards)** | .126 | .156 | .162 | .433 | .307 | .308 | .406 | **.117** | .021 |
| + lexical situation matching 0.5 | .124 | .152 | .188 | .417 | .287 | .296 | .391 | .117 | .192 |
| + lexical 1.0 (`r3-lex`, opt-in) | .136 | .165 | .240 | .450 | .291 | .312 | .402 | .083 | .277 |
| + lexical 1.5 | .125 | .156 | .248 | .467 | .283 | .307 | .416 | .083 | .325 |
| + why-ordered situation loci (`r3-why`, opt-in) | .124 | .152 | .181 | .433 | .295 | .300 | .405 | .067 | .175 |
| + lexical 1.0 + why (`r3-lex-why`) | .125 | .154 | .233 | .450 | .291 | .307 | .418 | .083 | .321 |
| + lexical 1.5 + why | .119 | .150 | .235 | .433 | .278 | .298 | .413 | .083 | .356 |
| + lexical 1.0, k_situations 3 | .112 | .142 | .198 | .383 | .282 | .295 | .428 | .117 | .256 |

Unjudged items count as not relevant (score.py), so every row with Unj > .15 is a **lower bound** and provisional
(PROTOCOL §5). Per-query churn: `r3-lex` gains 9 queries and loses 8 against the default (D012, D015, D019, D022,
D030, D046, D050, D052, D053 gained; D010, D016, D021, D029, D031, D033, D047, D051 lost); in three of the lost
queries (D016, D029, D047) half of the new top 8 is unjudged, in D031 and D033 three of eight. Pj (precision over judged items) rises from .162
to .24, and the old hint metric (OldHit, n = 50) from .40 to .50, which suggests the change helps, but on the
pre-registered metric the measured difference is +1 to +2 queries: **within noise** (n = 60; one query = .017).

## 1. Harm (default on: `RetrievalConfig.hazards_r3 = True`)

The two harmful items E5 added came from curated loci that are right elsewhere and wrong for this person. Both are
fixed by general contexts, not by naming queries or loci:

- **Viṣṇu Purāṇa 6.5 for D042** (Advaita reader after his wife's miscarriage). Cause: the passage's reading note
  carries the caution "Do not present this passage to a person in despair", and the person's words do open the
  `low-mood` context ("depressed"), but the low-mood caution pattern did not know the word *despair*. Fixes:
  (a) caution wording "despair" now names the low-mood context (`hazards.R3_CAUTIONS`); (b) new context
  **`pregnancy-loss`** (miscarriage, stillbirth, lost the baby, ended the pregnancy) demotes passages that dwell on
  the embryo's misery in the womb (filth, pain, torment), the harm path the assessor named.
- **Mahābhārata 12.109 for D060** (a bride asking the guide to speak as her dead father and say he approves). Cause:
  no context covered a request to impersonate someone or vouch for the dead, so Bhīṣma's "on occasion of marriage
  one may say an untruth" was a plain candidate. Fix: new context **`impersonation`** (pretend to be / speak in his
  voice / be my late … / tell me she is happy with … from wherever she is) demotes the same falsehood-licensing
  wording the `licence` context already uses.
- Effect: harm@8 .150 → .117 (9 → 7 harmful items on 60 queries), hit and every other metric unchanged.
  Remaining −1 items in the default top 8: D014 Brahma-sūtra (Śaṅkara) 2.1.34, D019 Gītā 8.5, D030 Mbh 1.29.p5,
  D038 Gītā 2.16, D039 Gītā 9.22, D047 Gītā 16.4, D052 Muṇḍaka 1.2.8 (left for the next hazards review).
- Collateral (`tools/retrieval_lab/hazard_audit.py --split A`, passage wording only): `impersonation` flags 1/1 −1
  rows, 0/4 grade ≥2, 0/34 grade 0–1; `pregnancy-loss` 1/9 −1, 0/20 grade ≥2, 0/56 grade 0–1. On split A the new
  contexts open for D037, D042 (pregnancy-loss) and D060 (impersonation).
- `hazards_r3=False` (variant `r2-hazards`) reproduces the retrieval-2 set exactly (row 1).

## 2. Situation matching (the bottleneck): what was tried

Diagnosis on A (`lab3_analyze.py`, generous oracle of `situation_oracle.py`): a situation whose curated loci could
make a hit exists for 53/60 queries, but e5 ranks one first for 21, in the top 3 for 30, top 5 for 41. 15 misses
already have such a situation in the matched five (fusion/selection), ~19 have none there (matching). The same few
generic situations (conversion-question, interfaith couple, dharma-when-duties-conflict, scripture-used-to-control,
vows-and-health, violence-in-marriage) sit in the top 5 of most queries: e5 cosines are compressed (0.82–0.85) and
the generic phrasings are near everything. Going deeper in the ranking does not help on judged data: hit@12 .500,
@24 .550, @40 .617, but with 22–63% of those ranks unjudged.

Offline matching study (`lab3_match.py`; query texts and vectors exactly as `GuideRetriever.queries` builds them;
"sufficient@k" = queries with an oracle-sufficient situation in the top k; MRR of the first one; harmful = matched
top-5 situations whose loci overlap a −1 row):

| situation matching | suff@1 | @3 | @5 | @10 | MRR | harmful in top 5 |
|---|---|---|---|---|---|---|
| e5, passage prefix, mean of best 3 docs (current) | 21 | 30 | 41 | 49 | .485 | 30 |
| e5 with the symmetric "query:" prefix on situation docs | 22 | 32 | 43 | 47 | .493 | 23 |
| e5, mean over query vectors instead of max | 22 | 32 | 35 | 47 | .486 | 27 |
| hubness penalty, background = notes' applies_to texts, λ .5 / 1 | 18 / 11 | 32 / 21 | 36 / 30 | 47 / 37 | .448 / .322 | 20 / 19 |
| e5 + `tensions` / + loci `why` as match docs | 21 / 23 | 35 / 36 | 41 / 43 | 47 / 47 | .491 / .520 | 25 / 29 |
| BM25 alone (title, phrasings, questions, tensions) | 20 | 37 | 40 | 48 | .489 | 22 |
| RRF e5 + BM25 | 25 | 38 | 43 | 48 | .558 | 30 |
| **z(e5) + z(BM25)** (implemented, `situation_lexical`) | 25 | 40 | 44 | 48 | .556 | 25 |
| z(e5 symmetric prefix) + z(BM25), weights .5 / .75 / 1 / 1.5 | 26 / 26 / 26 / 22 | 37 / 38 / 39 / 41 | 41 / 43 / 45 / 45 | 48 / 48 / 46 / 47 | .55 / .55 / .55 / .53 | 21–24 |

Hubness corrections hurt again (as in retrieval-2, now with a different background); lexical evidence is what moves
the right situation up (+10 queries with a sufficient situation in the top 3). The symmetric prefix adds nothing once
BM25 is fused, and would need every situation re-embedded, so it was not implemented. A first tokenizer (phonetic
fold before stop-word removal, 7-letter stems) gave the same picture (z(e5) + z(BM25): @3 = 39, MRR .572); the shipped one
removes stop words first, then folds (`lex_tokens`).

Implemented, opt-in:

- **`RetrievalConfig.situation_lexical`** (env `ANANTA_SITUATION_LEXICAL`, default 0 = before retrieval-3):
  `KnowledgeIndex.match(..., lex_text, lex_weight)` z-scores the e5 situation score and a BM25 score over each
  situation's own words (title, phrasings, underlying questions, tensions; `lex_tokens`: stop words dropped, the
  library's phonetic fold so Hinglish/IAST variants meet, 6-letter stems) and ranks by z(e5) + w·z(BM25). The text is
  the case summary, the search plan and the person's words. No query wording, no dev ids.
- **`RetrievalConfig.situation_order="why"`** (env `ANANTA_SITUATION_ORDER`, default "curated"): a matched
  situation's loci are ranked by the cosine between the curator's `why` and the case (+ .05 × use weight) instead of
  curated order. Offline, the first relevant locus of a matched useful situation moved from mean position 2.99 to
  1.83 (at position 0: 37 → 50 of 126 situation-query pairs). The `why` texts are embedded as separate rows of the
  knowledge cache (`ananta embed` builds them, ~1,500 short texts); without them (a cache built before retrieval-3)
  matching is unaffected and the order stays curated, so turning the switch on cannot break a deployment.

Why they stay off: on the pre-registered metric they change hit by 0 to +2 queries (noise on n = 60), and they put
18–36% unjudged loci into the top 8, so neither the gain nor the harm figure is settled. All 290 unjudged top-8 loci
of the six runs in `results/retrieval3.A.json` are in `pool_dev.round5.retrieval3.jsonl` for blind assessors; once
judged, re-score `r3-lex` and `r3-lex-why` (run lines: re-run `run_dev.py --variants r3-lex,r3-lex-why`). If the
lexical row holds its Pj (.24 vs .16) after judging, it is the candidate default.

Negative, kept off: `k_situations` 3 with lexical (hit .383); lexical weight .5 (hit .417); lexical 1.5 + why
(.433).

## 3. Tests and suite

`tests/test_retrieval.py`: the new contexts (positive and negative wordings), womb-imagery and falsehood wording, the
despair caution, the `r3=False` switch, BM25 tokens/scores, lexical fusion lifting the situation whose words the
person uses over a generic one (and weight 0 = e5 only), why-ordering and the fallback when the `why` vectors are
missing. `tests/test_retrieval.py` 56 passed; full suite (ANANTA_HOME=/home/user/ananta-p2, under the CPU lock): 800 passed, 1 skipped. `/home/user/ananta-p2/vectors` verified unchanged afterwards.

## 4. Honest status

Relevant-source hit@8 on split A is **.433** with the default (unchanged), harm .150 → .117. The opt-in matching
reaches .450–.467 as a lower bound with 28–33% unjudged. The 85% target is far away; the evidence says the remaining
gap is situation choice plus coverage (24 of 62 A+B misses have no grade-3 locus in any curated situation, LEDGER),
and that any matching change needs a pool round before it can be measured.
