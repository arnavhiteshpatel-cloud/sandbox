# Corpus acquisition C: phase 2 changes (team acq-c)

Task 1 was passage-level OCR quality gating in place of edition-level scope. Task 2 was plan item #7, Woods'
*Yoga-System of Patañjali*. Task 3 (#15 Bühler dharmasūtras, #6 Pargiter Mārkaṇḍeya, #9 Sitarama Sastri & Jha)
was **not started**: there was no time. `library.db` was **not** rebuilt; the integrator rebuilds it.

## 1. Passage-level quality gate (`ananta/ingest/quality_gate.py`, `docs/ingest/QUALITY_GATE.md`)

**What changed**
* **The detector.** A new deterministic OCR-defect detector, gate version `qg3`:
  * It checks words against a reference vocabulary of the corpus' 39 proofread PG/Wikisource English editions,
    with derivations, a book-names rule and OCR-confusion and split-join checks.
  * It applies about 20 typographic rules (stray marks and numbers, `I` for `!`, broken hyphens, unbalanced
    brackets and quotes, running heads, Indic debris, and so on).
  * It never changes text.
* **Annotation.** Every passage of 26 OCR editions now carries `extra.quality.gate = {version, pass, score,
  reasons}`. Each meta carries `stats.quality_gate` and a `[quality gate …]` note. Both copies were written
  (`corpus/` and `$ANANTA_HOME/corpus/`).
* **`ananta/library.py`** (scope mechanism only):
  * New `PASSAGE_GATED_NOTE`, `passage_gated(meta)`, `passage_admitted(p)` and `passage_in_conversation(ed, p)`.
  * In `build()`, an edition whose notes carry `retrieval=passage-gated` gets retrieval chunks only from runs of
    consecutive passing passages.
  * `_retrieval_scope` is unchanged. Editions without the note behave exactly as before.
* **Decision rule.** An edition becomes passage-gated only when all of these hold:
  * its unit's hand-checked precision is ≥ 0.97 under the current gate version;
  * it is not held for content (`STUDY_FOR_CONTENT`);
  * `REF_CONSUMERS_HONOUR_GATE` is `True`.

**Why the extra flag.** Chunk retrieval honours the gate. But five places pick passages by ref and check only the
edition's scope:
* `search/units.py` `units()` and `_english_passages`;
* `guide/pipeline.py` ~459, ~567 and ~671.

These files are owned by the retrieval and guide teams and were not changed. Without the flag, a rejected passage
could be quoted when a person cites its ref. The flag is `False`, so nothing is gated yet.
**Follow-up for those teams:** add `library.passage_in_conversation(ed, p)` in those places, set the flag, then run
`python -m ananta.ingest.quality_gate apply`.

**Evidence** (seeded samples, calibration rounds held out, all in `$ANANTA_HOME/logs/acq_c/`). "Passing" means the
passages that pass the gate.

| unit | passing / all passages | precision of passing passages (hand check) | recall | scope |
|---|---|---|---|---|
| Woods sūtras | 134/194 | **59/60 = 0.983** | 0.86 | qualifies; held (flag) |
| Manu (Bühler) | 1327/2649 | **60/60 = 1.00** | 0.83 | study for content (acq-b) |
| Vivekacūḍāmaṇi | 247/900 | 56/60 = 0.93 | 0.83 | study |
| Śāṇḍilya (2 eds) | 76/623 | 30/33 = 0.91 | – | study |
| Nārada (2 eds) | 78/202 | 21/24 = 0.875 | – | study |
| Hume (13 eds) | 254/1662 | 51/60 = 0.85 | ≈1.0 | study |
| Woods Vyāsa | 102/300 | 48/52 = 0.92 | – | study |
| Govindacharya Gītā | 205/697 | 22/35 = 0.63 (calibration) | – | study |
| Rāmānuja bhāṣya, SBE 38 commentary, Growse, Woods Vācaspati | 1–9 % pass | not validated | – | study |

What is left in passing passages is real-word substitutions, dropped words and periods for commas. A text-only
detector cannot see these, so the hand-checked precision of these scans stays below the 97 % target.

## 2. Woods, *Yoga-System of Patañjali* (`ananta/ingest/woods_yoga.py`, `docs/ingest/WOODS_YOGA.md`)

Source: IA `yogasystemofpata00wooduoft` (1914, NOT_IN_COPYRIGHT; Woods died in 1935). Only `_djvu.txt` and
`_djvu.xml` are cached.

The layers are separated by type size from the XML line boxes. A sūtra start is confirmed against Woods' own
synopsis.

| edition | passages | refs | scope |
|---|---|---|---|
| `yoga-sutra.en.woods` | 194 | 194/195 (3.20 not set as a sūtra; Woods' note) | study; qualifies for gating (0.983) |
| `yoga-sutra.cm.en.vyasa-woods` | 300 | `p.s.p<n>` | study (0.92) |
| `yoga-sutra.cm.en.vacaspati-woods` | 303 | `p.s.p<n>` | study (8 % pass) |

Cross-checks:
* the sūtra is echoed in Vācaspati for 149/194;
* the wording agrees with the synopsis for 179/194.

Catalog: an IA source was added to `yoga-sutra`, `yoga-sutra-vyasa-bhashya` and `tattvavaisharadi`.
`corpus/SOURCES.md` was regenerated.

## 3. Tests
* `tests/test_quality_gate.py` (37 tests):
  * every reason; text unchanged;
  * apply notes and idempotence; decisions, including the consumer hold; recorded validations;
  * seeded sampling and hold-out;
  * a library build that skips the rejected passages.
* `tests/test_ingest_woods_yoga.py` (8 tests) uses a synthetic `_djvu.xml`.
* Woods editions and annotated editions were loaded with `library.build` into a temporary `ANANTA_HOME`. Woods'
  commentaries are linked with `commentary_on`. The extra annotation survives into `passages`.

## 4. What remains / caveats
* Re-running any ingester drops its gate annotation. Run `quality_gate apply` afterwards.
* `ananta.validate` re-marks `yoga-sutra.en.woods` as `complete`, but it is `partial` (3.20).
* Reaching 97 % on Hume, Madhavananda, Govindacharya and the Woods Comment needs a second independent OCR to
  collate, or proofreading.
* Task 3 items not started.
