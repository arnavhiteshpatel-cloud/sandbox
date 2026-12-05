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

RESULTS_PLACEHOLDER
