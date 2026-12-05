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
   Knowledge status filter: `ANANTA_KNOWLEDGE_STATUS` (default `draft,checked`).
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
  (knowledge + units, incremental; ~30 min single core for units on first build). Without them the retriever falls
  back to lexical situation matching and no verse search.
- Lab: `tools/retrieval_lab/run_dev.py --variants legacy,full --modes user,oracle,stored` (all variants in `VARIANTS`).

## Evaluation (DEV only; no LLM)

Scored with `eval/phase2/retrieval/score.py` at k=8 on the merged qrels (`qrels_dev.jsonl` + `batches/`; never
edited). Modes: **user** = the person's words only (the case-file fields absent); **stored** = the stored UNDERSTAND
outputs in `eval/results/raw/*.jsonl` (only 8 DEV scenarios have one: n=3 in A, 5 in B); **oracle** = the scenario's
underlying_question added (upper-bound, labelled). Splits: A = D001–D060 (tuning), B = D061–D120 (confirmation),
CAL = D001–D012 (the calibration queries, the only ones with a low unjudged fraction). Columns: R recall of grade≥2
units, P precision@8, Pj precision among judged, Hit (a grade-3 unit or two grade-2 units in top 8), nDCG, MRR,
Harm (mean harmful items per query), Div (distinct works), Unj (unjudged fraction). Latency: mean / p90 seconds per
query for the retrieve stage, warm, CPU, under the shared lock; RSS = peak process memory incl. the e5 model.

**Caveat.** Unjudged fractions are 0.80–0.90 outside CAL: most of what the new retriever returns has not been judged,
so R/P/Hit are lower bounds and comparisons between variants that return different things are noisy. All unjudged
loci are written to `eval/phase2/retrieval/pool_dev.round2.jsonl` for the next judging round. Tuning was by variant
families on split A only (no per-query rules); B was not looked at until the configuration was fixed.

RESULTS_TABLES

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
- Residual harm on DEV: a forgiveness passage (MBh 3.29) offered in an abuse-adjacent case is not caught by any
  hazard; flagging it would need a caution on its locus note (knowledge team).
- Sealed TEST/holdout not run (not opened).
