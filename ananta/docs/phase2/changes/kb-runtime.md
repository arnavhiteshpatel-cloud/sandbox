# Phase II changes: knowledge runtime (`ananta/guide/kb.py`)

Team: kb-runtime. New files only: `ananta/guide/kb.py`, `tests/test_kb.py`,
`tests/data/kb_situation_paraphrases.jsonl`, `tests/data/kb_situation_paraphrases_fresh.jsonl`, this note.
`pipeline.py` is **not** changed; §4 is the integration note for the team that wires it in. The knowledge files
themselves are only read, never written.

## 1. What it does

The Phase II knowledge files (`knowledge/phase2/SPEC.md`) — locus reading notes (`knowledge/loci/*.jsonl`), the
situation map (`knowledge/situations*.jsonl`) and the concept graph (`knowledge/concept_relations.jsonl` +
`knowledge/concepts.jsonl` + `knowledge/concepts.phase2.jsonl`) — become usable at answer time:

| API | what |
|---|---|
| `get_kb(include_drafts=False)` | the loaded KB; reloaded only when a knowledge file is added, removed or changes (mtime/size). Cheap per turn. |
| `kb.notes_for(work_id, ref, edition_id=None, numbering="library", ref_end=None)` | locus notes whose `ref..ref_end` overlaps the ref, narrowest first |
| `kb.notes_for_passages(passages)` | notes for retrieved passages (source cards with `pids`, search `Hit`s, or `{edition_id, work_id, ref}` dicts), in order, deduplicated |
| `kb.match_situations(user_text, case_file=None, k=3, qvec=None)` | ranked `{situation_id, score, lexical, dense, terms, situation}`; `[]` when nothing fits |
| `kb.related_concepts(ids, relations=(...), direction="both")` | concept-graph edges (`leads_to`, `remedy_for`, `often_confused_with`, …) with `other` = far end |
| `kb.gather(user_text, case_file, passages, k=2, qvec=None, max_notes=6, max_concepts=2)` | situations + notes in priority order + concept edges + display names + phase-2 concepts, in one call |
| `render_for_prompt(situations, notes, budget_words=700, relations=(), concept_names=None, shown_passages=(), concepts=())` | the compact, labelled text block the model reads |
| `kb.phase2_concept(id)`, `kb.concepts_for(ids)`, `concept_note(c)` | checked phase-2 concepts (`knowledge/concepts.phase2.jsonl`): definition, school views, misunderstandings, **cautions** |
| `kb.attach_embedder(embedder, build=False)` | optional dense matching with the app's embedder (cached vectors) |
| `python -m ananta.guide.kb validate / match / embed / eval-match` | CLI (below) |

### Loading and status

- Only `status: "checked"` entries are used by default; `include_drafts=True` adds drafts (experiments);
  `rejected` is never used. `concepts.jsonl` (Phase I) has no status and is loaded for names; phase-2 concepts
  are used in prompts only when `checked` (§ Phase-2 concepts).
- A line that is not valid JSON (a file being written by another agent) is skipped and reported, not fatal.
- The non-SPEC field `edition_hint` is accepted on locus notes. It is needed because the Rāmāyaṇa's Griffith and
  Dutt editions use the same `book.canto.pN` refs for different cantos; `notes_for(..., edition_id=…)` leaves out
  notes hinted for the other edition, and `validate` checks such a note's ref in the hinted edition only.

### Refs

- Dotted refs compare numerically level by level (`2.10 > 2.9`). A coarser ref covers its sub-refs (Mahābhārata
  section `3.29` covers paragraphs `3.29.p1…`; a note on `3.27–3.28` covers `3.28.p3`). Paragraph (`pN`) and note
  (`nN`) levels never compare with verse numbers, so the paragraph-numbered Gītā translations (Arnold, Judge,
  Telang: `2.p5`) get no verse note — they cannot be mapped to verses from the ref alone. Besant and Śaṅkara refs
  do map.
- Gītā refs are the library's 701-verse numbering (ISSUES.md K1). `numbering="common"` converts 13.n → 13.(n+1);
  rendered labels of chapter 13 show both ("Gītā 13.3 (13.2 in the common numbering)").
- Commentary editions (`….cm.…`) map to the verse they comment on, so a Śaṅkara card gets the verse's note.

### Situation matching

Lexical BM25 (k1 1.2, b 0.75) over each situation's title (×2), phrasings, underlying questions and tensions (+
concept ids at ×0.5), plus 0.5 × the best single-phrase overlap. Tokens: diacritics stripped, Indic scripts
transliterated with the library's folding (Devanagari/Gujarati input works), a small English stemmer, English and
Hinglish/Gujarati *function* words dropped; Hinglish content words (`dhokha`, `bharosa`, `zameen`) kept. A small
general lexicon of word classes (parent: father/mother/papa/mummy/maa…, spouse, child, sibling, in-laws, death,
work, exam, money, marriage, anger, fear, sadness, betrayal, prayer, guilt, loneliness, pets, illness,
drink/addiction, God) lets "my father passed away" meet a situation titled "death of a parent"; it is general
vocabulary, not tuned to any test item. The case file's summary, underlying question, values in tension and
themes add to the query.

Scores are in units of "one word found in a single situation" (BM25 / the idf of such a word), so the
**no-match floor** (`MIN_SCORE = 1.45`, and at least one shared real word) does not drift as situations are
added. Below it `match_situations` returns `[]`.

Dense matching is optional: `attach_embedder(emb)` loads cached e5 vectors of every title, phrasing and
underlying question (`ANANTA_HOME/vectors/kb-situations.<model>.npz`, keyed by text hash; built by
`python -m ananta.guide.kb embed` or `attach_embedder(emb, build=True)`); a situation's dense score is its best
cosine to the query, and 5 × (cos − 0.80)/0.20 (when positive) adds to the lexical score; the no-match floor is
then 1.8. Without vectors, without the model, or if embedding the query fails, matching is lexical (floor 1.45) and
nothing raises. With `qvec=None` and an attached embedder, the query is embedded (~30–50 ms); the pipeline can
pass its own e5 query vector instead.

### Phase-2 concepts and comparison schools

`knowledge/concepts.phase2.jsonl` (33 entries, all `checked` now, 12 with a `cautions` field) is not loaded by
Phase I's `knowledge.py`, whose `concept_note` shows no cautions. kb.py exposes them: `kb.phase2_concepts` (checked
only; drafts with `include_drafts`), `kb.phase2_concept(id)`, `kb.concepts_for(ids)`, `concept_note(c)` and
`render_for_prompt(concepts=[…])`. `gather` returns the checked phase-2 concepts among the matched situations'
concept ids (`max_concepts=2`). A concept block: `Definition (Ananta's summary):`, then school views labelled
`Tradition — Advaita:` / `Scholarship (historical scholarship):` / `Comparison — Buddhist (not a Hindu
school):`, the practical relevance as `Application (Ananta's suggestion, not scripture):`, and — always kept —
`Misreadings to avoid:` and `Cautions:`. `kb.concept(id)` still returns any concept (Phase I or phase-2, any status)
for names. knowledge.py and pipeline.py were not changed; to show phase-2 concepts the orchestration layer passes
`g["concepts"]` (or `kb.concepts_for(ids)`) to `render_for_prompt`.

School ids get display names (`SCHOOL_NAMES`), including `shaiva` → Śaiva and the new `jaina`, `buddhist`,
`lokayata`. These three are **comparison positions, not Hindu schools** (`COMPARISON_SCHOOLS`): a reading or
tradition claim is labelled e.g. `Tradition — Jaina — a comparison position, not a Hindu school:`, a concept view
`Comparison — Jaina (not a Hindu school):`, a concept-graph line `Advaita, Buddhist [comparison]`, and the prompt
header says so.

### Rendering

`render_for_prompt` writes a header saying these are **reading aids, not scripture — never quote them, quote only
the numbered sources**, then situations, passage notes and concept links. Every claim carries its type and
attribution:

- `Text (plain sense):` the note's `plain`; `Text (Mahābhārata 3.28):` a `text_says` reading with its locus;
- `Śaṅkara (Advaita):` a commentator checked in the library; `Rāmānuja (Viśiṣṭādvaita; from scholarship, not in
  Ananta's library):` one that is not;
- `Tradition — Śrīvaiṣṇava:`; `Contested (Besant and Telang vs …):`;
- `Application (Ananta's suggestion; limits: …): when <situation> — <how>` for every `applies_to`, and
  `Application (Ananta's suggestion, not scripture):` for a situation's practical wisdom;
- `Misreadings to avoid:`, `Cautions:`, `Pitfalls to avoid:`, `Safety:` — **always kept with an entry that is
  shown**, placed last in it.

Deterministic truncation by priority: entries are taken in the order S1, N1, N2, S2, N3, N4, S3, … (KB.gather
orders notes: matched situations' primary loci, then the retrieved passages, then supporting/contrast loci). The
core of each entry (plain sense, text, misreadings, cautions; or tensions, two suggestions, pitfalls, safety, and
the situation's remarks + cautions on any passage among `shown_passages`) is added while it fits; an entry whose
core does not fit is left out whole. Then concept links, then a first tier of extras (questions beneath, more
suggestions, primary passages; up to three other readings — contested first, then library-checked commentators —
and the first application), then the rest. The word count of the output never exceeds `budget_words`
(bullets counted). A situation core is ~120–250 words and a note core ~80–150, so budgets below ~250 usually
yield one entry or nothing; 600–900 is a sensible range.

Speed: loading all files ~0.3 s once; `gather` + `render` ~10–30 ms per turn (lexical).

## 2. Validation CLI

```
python -m ananta.guide.kb validate [--checked-only] [--no-refs] [--file knowledge/loci/X.jsonl] [--warnings]
```

Prints entry counts by file and status, then problems, and exits 1 if there is any error. Errors: invalid JSON,
missing required fields, bad `status`, `checked` without `checked_by`, bad `claim_type`, commentator without
`who`, contested without parties, tradition without a school, unverified commentator/tradition without a
`reference`, `verified_in_library: true` without a source locus or with a source not in that edition,
`applies_to` without `situation`/`how`/`limits`, `ref_end` before `ref`, an `edition_hint` of another work,
duplicate `situation_id`, a situation locus `use` outside primary/supporting/contrast or without `why`, a relation
outside the SPEC list, `disputed_between` without schools, a relation endpoint not in the concept files, and any
locus (note, situation locus, relation locus) that `tools/knowledge/check_locus.py`'s `find` cannot locate in an
English conversation edition (in the hinted edition when there is an `edition_hint`). Warnings: unknown fields,
concept ids not in the concept files, `related` loci not found, situations with < 5 phrasings or outside 6–15
loci or from one work only, notes over 600 words, related situations not (yet) defined.

## 3. Measured matching accuracy

Measured on 130 situations (parts 1–4; all `checked` at the time), `python -m ananta.guide.kb eval-match
[--dense]`. Two kinds of test:

- **Leave-one-out (LOO)** over the situation files' own 1,636 phrasings: each phrasing is removed from the index
  and matched against everything else (its situation keeps its title, other phrasings, questions and tensions).
  This is deliberately hard: phrasings are short (often 4–8 words, some Hinglish/Gujarati) and 130 situations
  overlap (betrayal / infidelity / divorce; grief kinds; exam failure / exam burnout …).
- **Hand-written messages** (mine, not copied from the situation files or any eval set; eval/phase2/holdout*,
  dev and eval/scenarios were not opened): `tests/data/kb_situation_paraphrases.jsonl` (30 messages with the
  acceptable situation ids + 10 unrelated messages) was used while choosing the floor and the dense weights, so
  its numbers are optimistic; `tests/data/kb_situation_paraphrases_fresh.jsonl` (20 + 10) was written after the
  parameters were frozen and evaluated once per mode.

| mode | LOO top-1 / top-3 (no floor) | LOO top-1 / top-3 with no-match floor (abstained) | tuning set top-1 / top-3, unrelated rejected | **fresh set** top-1 / top-3, unrelated rejected |
|---|---|---|---|---|
| lexical only (default; floor 1.45) | 0.200 / 0.347 | 0.157 / 0.227 (38%) | 0.80 / 0.87, 8/10 | **0.80 / 0.90, 8/10** |
| lexical + e5 dense (weight 5, floor 1.8) | ≈0.21 / ≈0.37 | 0.193 / 0.311 | 0.90 / 0.93, 10/10 | **0.90 / 0.95, 9/10** |

Reading: on realistic messages (a sentence or two about one's own situation) the right situation is first about
80% of the time lexically and 90% with vectors, and in the top three 90–95%. On isolated short phrasings it is
poor (top-3 ≈ 0.23–0.31 with the floor): one or two words rarely identify one of 130 overlapping situations, and
the floor then abstains (by design — a wrong situation in the prompt is worse than none). Dense similarity alone
is weak on LOO (top-1 0.125); it helps as an addition to the lexical score. The word classes add ~1 point of LOO
top-1 and 2–3 points of top-3 and cut abstentions from 44% to 34% (measured during development, at an earlier floor). The lexical false positives
on unrelated messages were "train … leave" (→ career change) and "laptop … update … fix" (→ practice conflicts at
home); with vectors one of the fresh unrelated messages still matched.

## 4. Integration note for the pipeline team

```python
from .kb import get_kb, render_for_prompt

# Guide.__init__ (once): optional dense matching, from cached vectors only (never embeds at startup)
kb = get_kb()
if emb is not None:
    kb.attach_embedder(emb, build=False)

# Guide.retrieve, after the source cards are chosen, unless crisis_now:
kb = get_kb()                       # cheap; picks up re-checked files; keeps the attached embedder
g = kb.gather(user_text, case_file=analysis, passages=cards, k=2, qvec=qvec)   # qvec: the e5 query vector
                                    # the pipeline already computes (same model), or None
# Guide._context_block:
block = render_for_prompt(**g, budget_words=700, shown_passages=cards)
if block:
    parts.append(block)
```

- Use the same message window the pipeline already reads for `user_text`; long messages are fine (the case file
  is the stronger signal).
- In a crisis turn skip it, as for the Phase I notes. When `at_risk`, consider dropping situations whose
  `situation_id` is about death or self-sacrifice the way `match_narratives` does; the situations' own `safety`
  lines are always rendered with them.
- The notes are not source cards: the verifier will (correctly) not accept a quotation from them. Do not number
  them as sources. Loci named in a situation ("Passage (primary): …") are not in the model's sources unless the
  pipeline fetches them (e.g. with `_locus_card` for `situation["loci"]` with `use == "primary"`); passing the
  cards as `shown_passages` makes the situation's cautions on those passages part of the core.
- Phase-2 concepts: `block = render_for_prompt(**g, …)` already includes `g["concepts"]` (lowest priority). If
  the orchestration layer prefers to show them beside Phase I concept notes instead, use
  `concept_note(kb.phase2_concept(cid))`; Phase I's `knowledge.py` stays unchanged.
- `get_kb()` uses checked entries only. While review is under way, an experiment can pass `include_drafts=True`.
- Building vectors: `python -m ananta.guide.kb embed` (≈2.5 min on one core for 130 situations; the cache is
  already built in this ANANTA_HOME at `vectors/kb-situations.intfloat-multilingual-e5-base.npz`); add it to the
  install / `ananta build` step if dense matching is wanted.

## 5. Tests

`tests/test_kb.py` (37 tests): ref ordering and ranges incl. MBh paragraphs, Kural ranges and Arnold paragraphs;
K1 numbering; status filtering (draft, rejected); partial-line tolerance; mtime cache and reload; `notes_for`
ordering, Rāmāyaṇa `edition_hint` separation; `notes_for_passages` with cards, hits, dicts and commentary
editions; matching (English, Hinglish, Devanagari, case file), unrelated messages → `[]`; optional dense matching
with a fake embedder, vector cache reuse and fallback when the embedder fails; leave-one-out; concept graph
filters; phase-2 concepts (status, labels, cautions kept) and comparison-school labels; every label in the
rendered block; budget, determinism, priority order and that cautions/misreadings/
pitfalls/safety are never dropped from a shown entry; validation errors (synthetic bad entries, fake library for
ref checks) and CLI exit codes; that nothing writes to the knowledge directory; and, on the real files, paraphrase
accuracy on both hand-written sets (lexical; thresholds top-1 ≥ 0.6, top-3 ≥ 0.75, unrelated rejected ≥ 0.7)
and per-turn speed.

## 6. What remains

- LOO accuracy on single short phrasings is low lexically (§3); dense vectors help most there. The no-match floor
  trades recall for precision; it was chosen on the first paraphrase set (so that set's numbers are not
  independent) and then checked on the fresh set.
- Paragraph-numbered Gītā translations (Arnold, Judge, Telang) get no verse notes.
- Situation loci are named but not fetched as cards; the pipeline team decides whether to fetch primary loci.
