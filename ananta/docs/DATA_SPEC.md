# Ananta data specification

Everything that is not source code lives in `ANANTA_HOME`
(macOS default `~/Library/Application Support/Ananta`, Linux `~/.local/share/ananta`):

```
raw/            untouched downloaded source files (cache; retained originals)
corpus/         normalized corpus — <edition_id>.jsonl.gz + <edition_id>.meta.json per edition
library.db      built SQLite scripture database (FTS5 + metadata), rebuilt by `ananta build`
vectors/        dense embeddings (float16 .npy + id map), rebuilt by `ananta embed`
user/user.db    PRIVATE user data (conversations, memory, notes, bookmarks, journal)
logs/
```

## Concepts

| Term | Meaning | Example id |
|---|---|---|
| **work** | a distinct original work in the bibliographic catalog | `bhagavad-gita`, `mahabharata`, `katha-upanishad` |
| **edition** | one concrete textual witness of a work from one source: original-language text, a translation, a commentary, a translation of a commentary, word meanings, or a modern summary | `bhagavad-gita.sa.supersite`, `bhagavad-gita.en.sivananda`, `bhagavad-gita.cm.sa.shankara`, `mahabharata.sa.dcs`, `mahabharata.en.ganguli` |
| **passage** | the smallest citable unit of an edition (verse, sūtra, prose paragraph, commentary on one verse) | `bhagavad-gita.sa.supersite:2.47` |
| **ref** | the reference of a passage inside its work, in the edition's `ref_system` | `2.47`, `5.33.p12` |

Editions of the same work that share a `ref_system` align automatically by `ref` (that is how a verse shows its
translations and commentaries side by side). Editions with different numbering (e.g. Ganguli's Mahābhārata follows
the Calcutta/vulgate sections, DCS follows the Pune critical edition) **must not** be presented as aligned; their
`ref_system` strings differ and the UI only cross-links them through explicit alignment tables.

## Edition metadata (`<edition_id>.meta.json`)

Defined by `ananta/corpus.py:Edition`. Required: `edition_id`, `work_id`, `title`, `lang` (ISO 639), `kind`
(`original | translation | commentary | commentary-translation | word-meanings | summary`), `source_id` (→
`catalog/sources.json`), `source_url`, `license` (as actually determined), `rights_class`
(`redistributable | personal-use | restricted`), `attribution`, `ref_system`. Commentaries need `commentary_on`
(work id). Also: `author`, `year`, `completeness` (`complete | partial | unknown`), `validated`,
`validation_notes`, `notes`, `ingester`, `stats` (written automatically).

Rights classes:
* `redistributable` — public-domain text, or an open license permitting redistribution.
* `personal-use` — may be downloaded, kept and indexed for the user's private study; not for redistribution
  (modern copyrighted translations/commentaries; sources whose terms are unclear).
* `restricted` — the user imported it under terms we cannot verify; shown with a warning, never exported.

## Passage records (`<edition_id>.jsonl.gz`, one JSON object per line, in reading order)

```json
{"pid": "bhagavad-gita.sa.supersite:2.47", "ref": "2.47", "ref_label": "Bhagavad Gītā 2.47",
 "path": ["Chapter 2 — Sankhya Yoga (...)", "Verse 47"], "seq": 93, "kind": "verse",
 "lang": "sa", "script": "Deva", "text": "कर्मण्येवाधिकारस्ते ...", "translit": "karmaṇyevādhikāraste ...",
 "extra": {"speaker": "श्रीभगवानुवाच", "alt_refs": {}, "lemmas": "...", "unsandhied": "..."}}
```

* `text` is the source text **as given** (NFC, whitespace tidied, line breaks kept). It is what gets quoted.
  Never "repair" a source with generated text. OCR/encoding damage is recorded in `extra.quality`, not fixed silently.
* `translit` is generated IAST for Indic scripts (`indic_transliteration`), for display and search only.
* `kind`: `verse | prose | commentary | heading | colophon | note | summary`.
* `extra.alt_refs` maps other numbering systems to this passage (e.g. Gītā 13.x in the 700-verse vulgate).
* `extra.lemmas` / `extra.unsandhied` (DCS) power lemma-aware Sanskrit search.
* Duplicate refs inside one edition are kept and disambiguated as `ref~2` with `extra.duplicate_of_ref`.

## Writing an ingester

```python
from ananta.corpus import Edition, EditionWriter, Passage
from ananta.ingest.fetch import get   # polite cached fetch (robots.txt, ≥1 s/host, raw/ cache)

e = Edition(edition_id="mahabharata.en.ganguli", work_id="mahabharata", title="...", lang="en",
            kind="translation", source_id="sacred-texts", source_url="https://sacred-texts.com/hin/maha/",
            license="Public domain (published 1883–1896)", rights_class="redistributable",
            attribution="Kisari Mohan Ganguli (tr.), 1883–1896; e-text: sacred-texts.com",
            ref_system="ganguli book.section.paragraph (Calcutta/vulgate sectioning)", author="K. M. Ganguli")
with EditionWriter(e) as w:
    w.add(Passage(ref="5.33.p1", text="...", path=["Book 5: Udyoga Parva", "Section XXXIII"],
                  ref_label="Mahābhārata (Ganguli) 5.33 ¶1", kind="prose"))
```

Ingesters live in `ananta/ingest/<source>.py`, expose `run() -> list[edition_id]`, and must be idempotent
(re-running reuses the `raw/` cache).

## Work ids

Work ids come from the bibliographic catalog (`catalog/works/*.jsonl`). Ingesters use the canonical ids already used
by existing ingesters where the same work exists (e.g. `mahabharata`, `ramayana-valmiki`, `rigveda-shakala`,
`bhagavata-purana`, `vishnu-purana`, `manusmriti`, `yoga-sutra`, `brahma-sutra`, `isha-upanishad`, …). See
`ananta/ingest/dcs.py` for the list of ids already in use.

## Search keys

`ananta/textutil.py:fold` maps Devanagari, IAST, Harvard-Kyoto and loose phonetic spellings to one ASCII key
(`कृष्ण`, `Kṛṣṇa`, `krishna` → `krsna`). The library database indexes:
* English and other modern-language text with FTS5 (porter, unicode61) for BM25 ranking;
* folded, space-free keys of Indic text (+ DCS lemmas) in an FTS5 trigram index for substring/phrase lookup that
  is robust to sandhi and spelling.

Search keys are never displayed or quoted.
