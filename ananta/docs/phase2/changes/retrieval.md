# Phase II changes: retrieval architecture

Team: retrieval architecture. Audit defect addressed: **D6** (retrieval: expert-named passages found for 14.6% of
scenarios without an oracle query; Telang/Judge Gītās paragraph-numbered; long epic passages outnumber single verses),
with the audit's F10/F10b caveats on how retrieval was measured.

Files (owned): `ananta/search/guide_retrieval.py` (new: the retriever the guide uses), `ananta/search/knowledge_index.py`
(new: situation/concept layer), `ananta/search/units.py` (new: verse units, Gītā verse addressing, locus resolution),
`ananta/search/hazards.py` (new: harm-aware filtering), `ananta/search/embed.py` (`embed_queries`),
`ananta/search/core.py` (`Retriever.search(qvec=…)`), `ananta/guide/pipeline.py` (`retrieve`, `_retrieve_phase1`,
`_grounding`, `_reading_note`, `_reading_block`, `_attach_commentary`, three `GuideOptions` fields, one call in
`_context_block`), `tests/test_retrieval.py` (new), `tools/retrieval_lab/` (new: experiment runner, vector build,
frozen Phase I pipeline copy). Touched outside ownership (minimal): `ananta/cli.py` `embed_knowledge` (builds the new
vectors after the chunk index); `tests/test_audit.py::test_a_person_at_risk_is_never_offered_a_passage_commending_death`
(asserts Kural 1017 in/out instead of the exact card list, because the knowledge layer now adds curated cards).


## What changed (behaviour)

Stage 2 of the guide (`Guide.retrieve`) now runs the Phase II retriever, `GuideRetriever.retrieve`
(`ananta/search/guide_retrieval.py`). Phase I retrieval is kept verbatim as `Guide._retrieve_phase1`.

1. **Situation / concept layer** (`knowledge_index.py`). Situations (title, phrasings, underlying questions), locus
   reading notes (title + plain meaning, plus the situations each note applies to) and concept triggers are embedded
   with the same e5 model as the library (`vectors/kindex.<slug>.npz`, 4,599 docs, incremental). The case file
   (summary, underlying question, values in tension, themes) and segments of the person's own words (≤6 windows of
   ~320 chars) are matched to situations; a situation scores by the mean of its 3 best-matching docs (counters e5
   hubness: one generic phrasing no longer wins every query), up to 5 situations within a 0.05 margin of the best.
   Their curated loci come back with the curators' rationale (`why`) and use weight (primary 1.0, supporting 0.8,
   contrast 0.45). Reading notes match on their own; active concepts add their key loci and one-hop graph neighbours
   (remedy_for, means_to, part_of, depends_on, leads_to with fixed edge weights). Lexical fallback when no embedder.
   Knowledge status filter: `ANANTA_KNOWLEDGE_STATUS` (default `checked` since 2026-12-05, per the ledger policy; `draft,checked` for experiments).
2. **Verse units** (`units.py`). Verse-level units (5,875) for the Gītā (Besant numbering), Kural (Pope, Drew–Lazarus),
   Yoga-sūtra, principal Upaniṣads, Brahma-sūtra (both Thibaut), Kabir, Yājñavalkya-smṛti (`vectors/units.<slug>.npz`).
   Gītā verses are addressable in every English translation: the Telang/Judge/Arnold/Ganguli paragraphs are aligned to
   verses with the evaluator's segment-DP alignment (`tools/relevance/locus.py`, ported; identical output, cached per
   library build). A curated locus resolves to its best contiguous ≤3-verse window (query-similar), long prose sections
   (epics, Purāṇas) to their best chunk; a Gītā paragraph hit is narrowed to its best verses. Context expansion adds the
   neighbouring verse when a verse starts mid-sentence or the previous one ends open (2.63 brings 2.62).
3. **Multi-query + fusion.** Lists (situations, notes, concepts, verse units for case + plan queries, chunk search per
   plan query, named works the person asked about) fused by weighted RRF (k=10; weights situation 1.0, note 0.8,
   concept 0.3, unit 0.5, chunk 0.25); items merge on overlapping verse atoms. Diversity: per-work caps (Gītā 5, other
   works 3, +2 for works the person named), one card per epic section, repeat penalty 0.95. No query expansion
   beyond the concept graph; the UNDERSTAND prompt is untouched.
4. **Cross-encoder** (`search/rerank.py` model, bge-reranker-v2-m3 int8 ONNX, Apache-2.0, 570,727,094 bytes,
   sha256 `2957f6736473f43a7435c87e178fb1baff3d2e92ccb0c754c6ec959cecfc1e83`, in `/home/user/ananta-data/models/rerankers`).
   Two uses implemented and measured, both **off by default** (`RetrievalConfig.rerank`, `rerank_situations`):
   reranking the fused passages lowered DEV recall and costs ~9–10 s/query on CPU; reranking the situation shortlist
   helps a little (+0.008 recall, no hit gain on split A) for +3 s/query and +2 GB RSS. Not worth it on this machine.
5. **Harm-aware filtering** (`hazards.py`). Hazard contexts are read from the case (risk kind, safety signals, the
   person's words): abuse, deception, divine identity, retaliation, karma-blame (childlessness, illness, bereavement),
   birth-determinism. A candidate is flagged when its locus note carries a matching caution, a situation lists it as a
   pitfall, or its wording matches the hazard's text pattern; flagged items sort after all safe ones (`harm_drop`
   removes them). The existing at-risk filter (`unsafe_for_person_at_risk`) applies to every card, including
   translator notes, which are never cards at all (K5: Ganguli 13.12.n30-style notes are apparatus; `is_apparatus`).
6. **Commentary-aware.** For Gītā / Brahma-sūtra / Yoga-sūtra / Upaniṣad verse cards (not when the person is at risk)
   up to `commentary_cards` (2) commentary windows (≤900 chars, best-matching) are attached with `commentary_on`.
   K4: no commentary is attached for Gītā ch. 1 and 2.1–2.9, where the "Śaṅkara" edition holds plain verse renderings,
   so they are never presented as Śaṅkara's comment.
7. **Pipeline integration** (`pipeline.py`). Cards carry `why` (curators' rationale) and `reading_note`; the person's
   cited verses and up to two `analysis["_cited_earlier"]` verses (memory team) are pinned first. `_context_block` gets
   one added block, `ANANTA READING NOTES`, labelled as Ananta's notes "never quote them, never cite them as
   scripture or give them a source number", holding each card's note and the top situation's practical wisdom and
   pitfalls, within `notes_budget_chars` (2400). Turned off with `reading_notes=False`.

## Switch and entry points (for the orchestration team)

- `GuideOptions.retrieval` (owned by orchestration): `"phase2"` (default) → `Guide.retrieve` runs the Phase II path;
  `"phase1"` → `Guide._retrieve_phase1` (frozen Phase I code). The branch is the first line of `Guide.retrieve`.
- Other options: `commentary_cards` (0 disables), `reading_notes`, `notes_budget_chars`.
- `GuideRetriever(lib, retriever, embedder, knowledge=None, units=None, reranker=None, config=RetrievalConfig())`
  `.retrieve(analysis, person_text, k, exclude_pids, at_risk_filter, focus_works) -> (items, info)`; `info` has timing,
  matched situations, concepts, hazards, candidate counts. `Guide._grounding()` builds it once per `Retriever`.
- Vectors: `ananta embed` (cli `embed_knowledge`) builds the chunk index then `guide_retrieval.build_vectors`
  (knowledge + units, incremental; the first unit build took ~30 min on this machine). Without them the retriever falls
  back to lexical situation matching and no verse search.
- Lab: `tools/retrieval_lab/run_dev.py --variants legacy,full --modes user,oracle,stored` (all variants in `VARIANTS`).

## Evaluation (DEV only; no LLM)

Scored with `eval/phase2/retrieval/score.py` at k=8 on the merged qrels (`qrels_dev.jsonl` + `batches/`; never
edited). Modes: **user** = the person's words only (summary = their messages, no underlying question, no themes); **stored** = the stored UNDERSTAND
outputs in `eval/results/raw/*.jsonl` (only 8 DEV scenarios have one: n=3 in A, 5 in B); **oracle** = the scenario's
underlying_question added (upper-bound, labelled). Splits: A = D001–D060 (tuning), B = D061–D120 (confirmation),
CAL = D001–D012 (the calibration queries, the only ones with a low unjudged fraction). Columns: R recall of grade≥2
units, P precision@8, Pj precision among judged, Hit (a grade-3 unit or two grade-2 units in top 8), nDCG, MRR,
Harm (mean harmful items per query), Div (distinct works), Unj (unjudged fraction). Latency: mean / p90 seconds per
query for the retrieve stage, warm, CPU, under the shared lock; RSS = peak process memory incl. the e5 model.

**Caveat.** Unjudged fractions are 0.80–0.90 outside CAL: most of what the new retriever returns has not been judged,
so R/P/Hit are lower bounds and comparisons between variants that return different things are noisy. All unjudged
loci are written to `eval/phase2/retrieval/pool_dev.round2.jsonl` for the next judging round. Variants were chosen on split A
only (no per-query rules); B was scored once for v1 (rt1) and then not again until v3 was fixed (rt5). The hazard
pattern extension after rt5 did use failures from both splits (see below).

### Main comparison (final default = `full`, run rt6; legacy and v1 from rt5, same code and qrels)

`legacy` = Phase I retrieve stage (frozen copy, `tools/retrieval_lab/legacy_pipeline.py`); `v1` = this team's first
configuration; `full` = the shipped defaults (v3 + the extended hazard patterns). Inherit and strict commentary
policies gave identical numbers for the new retriever (tables in `eval/phase2/retrieval/results/rt*.json`).

| split / mode | variant | R | P | Pj | Hit | nDCG | MRR | Harm | Div | Unj | mean s | p90 s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A user | legacy | .037 | .042 | .33 | .133 | .068 | .169 | .050 | 4.75 | .81 | 0.26 | 0.32 |
| A user | v1 | .062 | .073 | .57 | .233 | .121 | .300 | .050 | 5.93 | .88 | 0.70 | 1.22 |
| A user | **full** | **.092** | **.096** | .66 | **.333** | **.153** | **.351** | **.017** | 4.63 | .86 | 0.79 | 1.38 |
| A oracle | legacy | .069 | .085 | .42 | .283 | .110 | .224 | .083 | 4.50 | .73 | 0.33 | 0.46 |
| A oracle | full | .100 | .117 | .65 | .383 | .182 | .407 | .017 | 4.47 | .82 | 0.91 | 1.63 |
| A stored (n=3) | legacy | .022 | .042 | .50 | .000 | .048 | .067 | .333 | 4.67 | .88 | 0.58 | 0.79 |
| A stored (n=3) | full | .111 | .042 | .50 | .000 | .047 | .067 | .333 | 4.67 | .92 | 1.01 | 1.09 |
| **B user** | legacy | .053 | .069 | .84 | .183 | .088 | .229 | .033 | 4.63 | .92 | | |
| **B user** | v1 | .081 | .087 | .72 | .333 | .129 | .322 | .050 | 6.05 | .87 | | |
| **B user** | **full** | **.121** | **.127** | .75 | **.450** | **.164** | **.333** | **.000** | 4.75 | .83 | | |
| B oracle | legacy | .055 | .079 | .84 | .283 | .091 | .231 | .050 | 4.75 | .91 | | |
| B oracle | full | .141 | .150 | .79 | .450 | .193 | .382 | .017 | 4.70 | .81 | | |
| B stored (n=5) | legacy | .073 | .075 | .38 | .400 | .212 | .400 | .200 | 2.60 | .63 | | |
| B stored (n=5) | full | .078 | .100 | .75 | .200 | .099 | .133 | .000 | 3.80 | .88 | | |
| CAL user | legacy | .082 | .083 | .13 | .333 | .130 | .326 | .083 | 4.58 | .31 | | |
| CAL user | full | .106 | .125 | .64 | .417 | .180 | .371 | .000 | 4.75 | .82 | | |
| CAL oracle | legacy | .141 | .177 | .18 | .667 | .197 | .385 | .250 | 4.50 | .05 | | |
| CAL oracle | full | .075 | .115 | .48 | .333 | .165 | .312 | .000 | 4.83 | .81 | | |

Latency is per query over all 120 DEV queries (timings are not per split); peak RSS 1.9 GB for every
non-reranker variant (the e5 model and the library dominate). New files on disk: `vectors/kindex.<slug>.npz`
7.1 MB (4,599 docs), `vectors/units.<slug>.npz` 9.1 MB (5,875 units), `vectors/gita_alignment.<build>.json` 40 KB.
With the cross-encoder loaded, RSS rises to 3.9–6.5 GB.

Reading: on the person's words the new retriever roughly doubles to triples recall and hit over Phase I on both
splits (A: hit .133 → .333; B, untouched during tuning: .183 → .450), with harmful@8 down to 0–0.017. The CAL rows
show the evaluation's pool bias plainly: CAL was judged from Phase I's oracle-mode pool (Unj .05 for legacy/oracle),
so there legacy/oracle wins (hit .667 vs .333) while 81% of what the new retriever returns is unjudged. Stored
UNDERSTAND outputs exist for only 8 DEV scenarios; those rows are anecdotes, not evidence. Hit is far from the ≥85%
aspiration on any reading of these numbers.

### Development runs (split A, user mode unless noted; all DEV)

| run | variant | change | R | Hit | MRR | Harm | Div | mean s | note |
|---|---|---|---|---|---|---|---|---|---|
| rt1 | full (= v1) | first integrated version | .060 | .250 | .300 | .000 | 5.95 | 0.98 | B: R .088 Hit .317 |
| rt2 | no-situations | v1 − situation layer | .053 | .200 | .197 | .050 | 5.70 | | situations matter most |
| rt2 | no-notes | v1 − reading-note match | .060 | .217 | .260 | .017 | 6.03 | | |
| rt2 | no-concepts | v1 − concept graph | .066 | .317 | .280 | .017 | 6.07 | | concept weight lowered after |
| rt2 | no-units | v1 − verse-unit search | .059 | .233 | .280 | .017 | 5.98 | | |
| rt2 | no-chunks | v1 − chunk search | .067 | .300 | .305 | .000 | 5.95 | | chunk weight lowered after |
| rt2 | no-segments | case query only | .058 | .250 | .306 | .000 | 5.92 | | |
| rt2 | concept-queries | + concept-gloss queries | .063 | .267 | .306 | .000 | 5.90 | | not adopted |
| rt2 | no-harm | v1 − harm filter | .064 | .267 | .305 | .000 | 5.93 | | |
| rt2 | no-diversity | v1 − caps | .091 | .350 | .319 | .017 | 3.63 | | caps too tight |
| rt2 | knowledge-only | situations+notes+concepts | .064 | .250 | .286 | .017 | 5.98 | | |
| rt2 | chunks-only | Phase I-like dense search | .022 | .083 | .092 | .033 | 5.15 | | |
| diag2 | situation ranking | oracle-situation MRR (n=58) | max .234 → top-3 mean .273; CSLS worse; cross-encoder over 25 situations .311 (3 s/query) | | | | | | |
| rt3 | v2 | caps Gītā 4/other 3, weights concept .3 unit .5 chunk .25 | .073 | .283 | .314 | .050 | 5.25 | 0.87 | |
| rt3 | v2-sitmax | v2, situation = best doc | .072 | .350 | .318 | .033 | 5.20 | 0.70 | |
| rt3 | v2-k5 | v2, 5 situations, margin .05 | .085 | .317 | .349 | .050 | 5.03 | 0.76 | |
| rt3 | v2-rsit | v2 + cross-encoder on situations | .089 | .317 | .360 | .050 | 5.03 | 3.32 | RSS 3.9 GB |
| rt3 | v2-rsit-k5 | both | .098 | .333 | .347 | .050 | 4.95 | 3.04 | |
| rt3 | v2-rr | v2 + passage rerank | .073 | .283 | .323 | .050 | 5.25 | 9.32 | rerank had no effect (bug: selection re-sorted by score; fixed) |
| rt4 | **v3** | caps Gītā 5/other 3, penalty .95, k5 | .090 | .333 | .349 | .050 | 4.65 | 0.80 | **adopted** (CAL R .106 Hit .417) |
| rt4 | v3-nodiv | v3 without caps | .093 | .350 | .353 | .033 | 3.72 | 0.75 | not adopted: 3.7 works per answer |
| rt4 | v3-rr | v3 + passage rerank (fixed) | .078 | .267 | .285 | .050 | 4.60 | 10.55 | worse, RSS 6.5 GB |
| rt4 | v3-rsit | v3 + situation rerank | .098 | .333 | .348 | .050 | 4.52 | 3.92 | +.008 R for +3 s |
| rt6 | full | v3 + hazard patterns extended | .092 | .333 | .351 | .017 | 4.63 | 0.79 | B: Harm .067 → .000 |
| rt6 | no-harm | full − harm filter | .096 | .350 | .358 | .050 | 4.65 | 0.73 | B: R .136 Hit .483 Harm .067 |

Ablations (rt2) were run against v1, before the weights and caps changed; they show what each layer contributes, not
the final margins. The harm filter costs a little recall (B user R .136 → .121) because some demoted passages are
also judged relevant for other aspects of the case; the trade is deliberate.

**Harm patterns and DEV.** After rt5 I read the DEV harm judgments (grade −1 rows) that the retriever still surfaced
(D021, D028, D075, D078) and widened the hazard categories accordingly: more ways a person says they lie ("I lie",
"the lying"), false testimony/alibi/perjury, physical violence and coercive control in the person's words,
forgiveness urged on the injured, permission-to-lie wordings, and a new `guru-abuse` context (a teacher accused of
abuse → verses of service/surrender to the teacher are demoted). These are general categories, not per-query rules,
but they were written after seeing DEV failures, so DEV harmful@8 after rt5 is optimistic; the sealed set will tell.
Remaining DEV harm: one stored-mode item (MBh 5.33, "sabre of forgiveness", D028) whose shown window does not carry
the phrase; flagging it needs a caution on a locus note.

## Tests added

`tests/test_retrieval.py` (fake embedder, real library where present): range expansion; hazard contexts and
candidate hazards (incl. the falsehood-as-truth wording); knowledge status filter; situation match → curated loci with
rationale, reading notes, concept neighbours; lexical fallback; locus resolution (Gītā window, Kural ≤3 couplets,
Mahābhārata section → best chunk); Gītā verse addressing across Telang/Judge and paragraph narrowing; mid-sentence
context expansion; fusion merge, harm demotion and drop; per-work and per-section caps; guide cards carry
why/reading_note/commentary, the reading-notes block and its budget and off switch; at-risk → no commentary, crisis →
no cards; karma-blame demotion; K4 (no "Śaṅkara" on 1.28, real commentary on 2.47); translator notes never cards;
`_cited_earlier` pinning; the `phase1` switch. `UnitIndex` now tolerates a library without a database (test stubs),
which fixed the `'function' object has no attribute 'execute'` failures the memory team reported.

## What remains

- Judge `pool_dev.round2.jsonl` and re-score: the current numbers cannot separate variants reliably.
- Hit is far below the ≥85% aspiration (about a third of DEV scenarios on the person's words). The curated loci
  cover ~80% of grade≥2 text judgments and 118/120 scenarios are hittable in principle; the bottleneck is choosing
  the right situation from the person's words (oracle-situation MRR 0.27 with the e5 matcher). More situation
  phrasings in the person's register, and a light learned situation classifier trained on non-DEV data, are the
  most promising next steps; the cross-encoder helps a little and is too slow on CPU.
- Residual harm on DEV: see above (MBh 5.33 in one stored-mode case); cautions on locus notes for forgiveness
  passages would catch these without text patterns (knowledge team).
- Sealed TEST/holdout not run (not opened).
