# Passage-level OCR quality gate (`ananta/ingest/quality_gate.py`)

Team acq-c, Phase II. This gate decides scope passage by passage instead of edition by edition. It never changes a
passage's text.

## Why

Most English editions taken from Internet Archive scans are uncorrected OCR. The acquisition teams' 30-passage spot
checks found 10–83 % of passages seriously damaged, so they put whole editions in study scope. Yet most passages
of an edition such as Hume's Upaniṣads read cleanly. The gate tries to keep the clean passages and drop the damaged
ones.

## The detector (`assess`)

The detector is deterministic. It returns `{"score", "pass", "reasons", "tokens"}`, and each reason has the form
`kind:offending-token`. A passage passes only when no signal fires. `score` is 1 − flagged tokens / tokens and is
for information only.

| reason | what it catches (examples from the corpus) |
|---|---|
| `nonword` | a word that is not in the reference vocabulary and is not a regular derivation of a word in it |
| `ocr_confusion` | a rare or unknown word that becomes a frequent reference word when one typical OCR confusion is undone (`bom`→born, `Udgltha`→udgitha, `Brahmawas`→brahmanas, `tlie`), or two frequent words run together (`ofthe`, `Iam`) |
| `odd_char` | `^ \| \\ { } < > ~ _ = + @ # $ % * • ■ « »`, `''` used as a quotation mark, `&` outside `&c.`, a slash, a diacritic that transliteration never uses (`énd`, `pürva`), a garbled letter split off a compound (`Kui-a-grass`) |
| `digit_in_word` | letters and digits mixed (`fo0d`, `0/`) |
| `mixed_case` | `tHe`, `wTong` |
| `stray_letter` | a lone consonant (`j`, `f`) that is not a list label |
| `broken_hyphen` | `high- minded`, `the -One`, `Self -effulgent` |
| `punct_run` | `,,` `;.` `!!` `.!` `Arjuna.!` and a space before `.` or `,` |
| `misplaced_stop` | a full stop or question mark followed by a lower-case word (`At all. times`), or `.the` |
| `stray_quote`, `unbalanced_quote` | a quotation mark standing alone between lower-case words, or an odd number of quotation marks in the passage |
| `unbalanced` | unpaired `( )` or `[ ]` |
| `misread_capital` | `which Is shot`, `who In like manner`, and `I` where the page has `!` (`Come I Let us`, `O Naciketas I`) |
| `repeated_word` | `or or` on one line |
| `indic_debris` | any Indic-script character left by interleaved Devanagari OCR |
| `running_head` | a run of two or more all-capital words |
| `stray_number` | a bare number in running prose (a page number or footnote mark) |
| `unterminated`, `fragment_start` | a passage that ends mid-phrase, or a prose/commentary passage that starts mid-sentence or with punctuation |

**Reference vocabulary.** This is the word list of every English edition in the corpus whose `source_id` is
`project-gutenberg`, `wikisource` or `wikisource-en`: 39 editions and about 65,600 word types. Diacritics are folded
and the words are lower-cased. A word counts as known when it occurs at least twice. Short words must be more
common: at least 8 times for 3–4 letters and at least 40 times for 1–2 letters. Rare short "words" in the reference
are usually OCR damage in the PG texts themselves (`aud` 8, `tbe` 3).

**Derivations.** Words formed from known words by suffix or prefix rules are accepted (`eliminating`,
`imperishability`, `unwandering`). The confusion check runs first, so a garble is not accepted as a derivation.

**Names.** A capitalised word outside the reference vocabulary is accepted when the book spells it the same way at
least 3 times. A real name repeats, while OCR garbles of a name vary. The confusion check still applies, so a
systematic garble such as `Brahmawas` (40 times in Manu) is caught.

**Scope of the measurement.** Kinds `note`, `heading`, `colophon` and `summary` never enter retrieval chunks
(`library._chunks_for`). They are gated and annotated, but they are not sampled.

## Annotation (`apply`)

`python -m ananta.ingest.quality_gate apply [unit…]` writes the following, without changing any text:
* `extra.quality.gate = {"version", "pass", "score", "reasons"}` on every passage. Existing `extra.quality` keys
  are kept.
* `stats.quality_gate` in the meta.
* A `[quality gate …]` summary in the meta `notes`.

`apply` writes to both `corpus/` and `$ANANTA_HOME/corpus/`. An edition gets the note `retrieval=passage-gated`
in place of `retrieval=study` only when all of these hold:
* its sampling unit (one OCR'd book, or one type size of a book, as for Woods) has a recorded hand check of at
  least 97 % precision for the current `GATE_VERSION`;
* nothing else keeps it in study scope (`STUDY_FOR_CONTENT`);
* `REF_CONSUMERS_HONOUR_GATE` is `True`, which means the ref-based passage pickers below honour the per-passage
  gate. It is `True` since 2026-12-05 (issue Q1): the lookups below call `library.passage_in_conversation` or
  `passage_admitted`, and `Guide._source_card` drops any rejected passage. Set it back to `False` if a new ref-based
  lookup is added without that check.

`python -m ananta.ingest.quality_gate report` is a dry run. **Re-running an edition's ingester drops the
annotation and the note. The edition then falls back to study scope until `apply` is run again.**

## Library mechanism (`ananta/library.py`)

* `_retrieval_scope` is unchanged. A passage-gated edition no longer carries `retrieval=study`, so it is in
  conversation scope at edition level.
* `build()`: for an edition whose notes carry `retrieval=passage-gated`, retrieval chunks are built only from runs
  of consecutive passages that passed. A chunk never spans a rejected passage. Every passage stays in `passages`
  and in `fts_passages`, readable and searchable.
* `passage_admitted(p)` and `passage_in_conversation(edition, p)` are helpers for consumers that pick passages by
  ref rather than through chunks.

### For the retrieval team (ananta/search, ananta/guide; not changed here)

Chunk-based retrieval (BM25, dense, `Retriever.search`) sees only admitted text. Five places select passages by ref
or neighbourhood and check only `edition.retrieval == "conversation"`:
* `search/units.py` `units()` (UNIT_EDITIONS) and `_english_passages`;
* `guide/pipeline.py` lines ~459, ~567 and ~671;
* `Library.neighbours` context.

Before any edition is passage-gated, these places should also call `library.passage_in_conversation(ed, p)`.
Otherwise a rejected passage of a gated edition could be quoted when a person cites its ref (Woods 3.19 reads
`npon a presented-idea`). Done 2026-12-05 (issue Q1): the five places honour the gate, `REF_CONSUMERS_HONOUR_GATE` is `True`, and
`apply woods-sutra` gated `yoga-sutra.en.woods` (134 passing sūtras admitted). It takes effect at the next library build.

## Hand-check standard

A passage is **fit to quote to a person** when a careful reader sees no OCR damage. Any one of the following makes
a passage **unfit**:
* a garbled or misspelt word, including a garbled Sanskrit term (`Hihkara`, `Udgltha`);
* a real-word substitution (`or` for `of`, `da` for `do`, `became` for `because`, `Is` for `is`);
* a dropped word (`reflected a mirror`);
* a stray symbol, quotation mark or hyphen;
* a full stop where the sentence plainly goes on;
* `I` for `!`;
* a passage cut off mid-phrase, or a stray fragment.

The following do not make a passage unfit:
* the period's spacing before `; : ! ?` and inside `( )`;
* consistently missing diacritics;
* archaic spelling;
* a verse that ends with `,` or `;` because the sentence continues in the next verse, as it does in the original.

Ref alignment is not judged. The ingesters validated it.

## Protocol and results

The detector was calibrated on seeded samples of several units:
* samples drawn with seeds 1–3;
* the qg1 sample (seed 20261206);
* the qg2 sample (seed 20261207).

Each later round held out every passage read in an earlier round. All samples and judgments are in
`$ANANTA_HOME/logs/acq_c/<unit>.<round>.json` and `.judgments.json`.

Precision is the share of admitted passages judged fit. Recall is the share of all fit passages that were admitted.
Recall uses the 20 rejected passages per unit, weighted by population.

| unit (editions) | admitted / chunkable (qg3) | validated with | precision of admitted | recall | decision |
|---|---|---|---|---|---|
| Manu (`manusmriti.en.buhler`) | 1327 / 2649 | qg3, seed 20261208 | **60/60 = 1.00** (also 58/58 under qg3 on the qg2 sample) | 0.83 | passes; **stays study for content** (acq-b: dharmaśāstra, not quoted as guidance) |
| Vivekacūḍāmaṇi | 197 / 567 | qg2, seed 20261207 | 56/60 = 0.933 (qg3 on that sample at best 53/56 = 0.946) | 0.83 | study |
| Hume, 13 Upaniṣads | 254 / 1662 | qg2 | 51/60 = 0.85 (qg3 at best 50/56 = 0.89) | ≈1.0 | study |
| Nārada (Sturdy, both editions) | 78 / 202 | qg2 | 21/24 = 0.875 (all remaining after hold-out) | – | study |
| Śāṇḍilya (Cowell, both editions) | 76 / 623 | qg2 | 30/33 = 0.909 | – | study |
| Govindacharya Gītā (verses) | 205 / 697 | qg1 calibration only | 22/35 = 0.63 under qg1; about 0.87 under qg3 | – | study |
| Rāmānuja Gītā-bhāṣya | 14 / 606 | – | not validated (2 % pass) | – | study |
| SBE 38 commentary | 60 / 879 | – | not validated (≥4/16 damaged in calibration) | – | study |
| Growse | 12 / 972 | – | not validated (1 % pass) | – | study |
| Woods sūtras (`yoga-sutra.en.woods`) | 134 / 194 | qg3, seed 20261208, after an 80-passage calibration round | **59/60 = 0.983** | 0.86 | **passage-gated** (134 sūtras in conversation scope since 2026-12-05) |
| Woods, Vyāsa's Comment | 102 / 300 | qg3, seed 20261208 | 48/52 = 0.923 (all unread admitted passages) | – | study |
| Woods, Vācaspati's Explanation | 23 / 303 | – | not validated (8 % pass) | – | study |
| Pargiter, Devī Māhātmya (`devi-mahatmya.en.pargiter`, acq-d) | 69 / 378 | qg3, seed 20261209 | 49/60 = 0.817 | – | study |
| Pargiter, Mārkaṇḍeya Purāṇa (`markandeya-purana.en.pargiter`, acq-d) | 604 / 3407 | qg3, seed 20261209 | 44/60 = 0.733 (real-word substitutions: 'bad'/had, 'hit'/his, 'hound'/bound) | – | study |
| Bühler, four dharmasūtras (`*-dharmasutra.en.buhler`, acq-d) | 2854 / 4584 | qg3, seed 20261209 | 55/60 = 0.917 | – | study; **stays study for content** (as Manu) |

**What the residual errors are.** The damage left in passages that pass is undetectable from the text alone:
* real-word substitutions;
* dropped words;
* a full stop for a comma at a verse-line end (Hume);
* consistently garbled Sanskrit terms.

A dictionary-based detector cannot reach 97 % on these scans. In Hume and Madhavananda the precision ceiling is
about 0.90–0.95. Woods' sūtras clear the target because they are short and set in large, clean type. The one
fault in the sample was a dash read as a hyphen. In Woods' Comment the remaining faults are layer errors
(Vācaspati's sentences filed as Vyāsa's), which a text-only gate cannot see.

**Routes to the texts the user needs:**
* A second, independent OCR of the same book. Two OCRs can be collated deterministically, and a word is kept only
  where both readings agree.
* Proofreading.
* For Hume: the 1931 2nd edition becomes public domain in the US on 2027-01-01. IA copies of that edition may have
  better OCR, but it must first be added to the acquisition plan.

## Tests

`tests/test_quality_gate.py` covers:
* every reason;
* that clean text passes;
* that the text is unchanged;
* `apply` notes and idempotence;
* the decisions;
* seeded sampling and hold-out;
* the hold for `REF_CONSUMERS_HONOUR_GATE`;
* that every recorded validation matches its own counts;
* a library build in which a gated edition's chunks skip the rejected passage.
