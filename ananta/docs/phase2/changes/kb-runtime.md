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
| `kb.gather(user_text, case_file, passages, k=2, qvec=None, max_notes=6)` | situations + notes in priority order + concept edges + display names, in one call |
| `render_for_prompt(situations, notes, budget_words=700, relations=(), concept_names=None, shown_passages=())` | the compact, labelled text block the model reads |
| `kb.attach_embedder(embedder, build=False)` | optional dense matching with the app's embedder (cached vectors) |
| `python -m ananta.guide.kb validate / match / embed / eval-match` | CLI (below) |

### Loading and status

- Only `status: "checked"` entries are used by default; `include_drafts=True` adds drafts (experiments);
  `rejected` is never used. `concepts*.jsonl` carry no status and are always loaded.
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
cosine to the query, and the part above `DENSE_FLOOR` adds to the lexical score. Without vectors, without the
model, or if embedding the query fails, matching is lexical and nothing raises.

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

RESULTS_PLACEHOLDER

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
- `get_kb()` uses checked entries only. While review is under way, an experiment can pass `include_drafts=True`.
- Building vectors: `python -m ananta.guide.kb embed` (single-threaded it takes a few minutes); add it to the
  install / `ananta build` step if dense matching is wanted.

## 5. Tests

`tests/test_kb.py` (38 tests): ref ordering and ranges incl. MBh paragraphs, Kural ranges and Arnold paragraphs;
K1 numbering; status filtering (draft, rejected); partial-line tolerance; mtime cache and reload; `notes_for`
ordering, Rāmāyaṇa `edition_hint` separation; `notes_for_passages` with cards, hits, dicts and commentary
editions; matching (English, Hinglish, Devanagari, case file), unrelated messages → `[]`; optional dense matching
with a fake embedder, vector cache reuse and fallback when the embedder fails; leave-one-out; concept graph
filters; every label in the rendered block; budget, determinism, priority order and that cautions/misreadings/
pitfalls/safety are never dropped from a shown entry; validation errors (synthetic bad entries, fake library for
ref checks) and CLI exit codes; that nothing writes to the knowledge directory; and, on the real files, paraphrase
accuracy and per-turn speed.

## 6. What remains

- LOO accuracy on single short phrasings is low lexically (§3); dense vectors help most there. The no-match floor
  trades recall for precision; it was chosen on the first paraphrase set (so that set's numbers are not
  independent) and then checked on the fresh set.
- Paragraph-numbered Gītā translations (Arnold, Judge, Telang) get no verse notes.
- Situation loci are named but not fetched as cards; the pipeline team decides whether to fetch primary loci.
