# Ananta: architecture

Ananta is a local web application. A small Python server runs on the Mac and serves a browser interface. That
interface also works on the iPhone over the home network and can be installed as a home-screen app (PWA).
Scripture, search indexes, models and personal data all live on the Mac. Nothing goes to the internet unless the
user explicitly turns on the optional external model.

```
 Browser (Mac Safari/Chrome, iPhone Safari PWA)     web/  — HTML/CSS/ES modules, no build step, offline shell
        │  HTTP 127.0.0.1:8765   ·   HTTPS LAN :8766 (local CA, pairing cookie)   ·   CA download :8767
        ▼
 FastAPI server  ananta/server/app.py
   ├─ guide/      UNDERSTAND → RETRIEVE → COMPOSE (→ CRITIQUE → REVISE) → VERIFY      (pipeline.py)
   │     safety.py (deterministic crisis screen) · verify.py (quotes, markers, references, speakers)
   │     knowledge.py (narrative episodes, concept notes) · prompts.py
   ├─ search/     Library (SQLite FTS5 + reference resolver) · Retriever (BM25 ⊕ dense, RRF, diversity)
   │     embed.py (ONNX e5 embeddings, exact cosine index keyed by content)
   ├─ llm/        Ollama (default, local) · OpenAI-compatible (LM Studio, llama.cpp) · Anthropic (opt-in)
   ├─ voice/      stt.py (MLX Whisper / faster-whisper) · tts.py (Kokoro / macOS say)
   ├─ catalog.py  master bibliographic catalog (catalog/works/*.jsonl ⊕ what is actually in the corpus)
   └─ userdata.py private SQLite: conversations, opt-in memory, bookmarks, notes, journal, history, settings
        │
        ▼
 ANANTA_HOME  (~/Library/Application Support/Ananta)
   corpus/*.jsonl.gz + *.meta.json   normalized editions with provenance and rights   (ingest/*.py)
   library.db                        built from corpus/ by `ananta build` (≈1 min)
   vectors/                          embedding index for conversation-scope chunks   (`ananta embed`)
   user/user.db                      private data (never shipped anywhere)
   models/, tls/, logs/
```

## Data model

* **Work** — one text tradition knows as a unit (the *Bhagavad Gītā*, *Kaṭha Upaniṣad*). Ids are stable slugs.
* **Edition** — one concrete text of a work: the Sanskrit of a given source, or one translator's English, or one
  commentary. Every edition carries `source_url`, `license`, `rights_class` (redistributable / personal-use /
  restricted), `attribution`, `ref_system`, `completeness` and `validated` with notes (`docs/DATA_SPEC.md`).
* **Passage** — the citable unit (verse, sūtra, paragraph) with a canonical `ref` (e.g. `2.47`), a human label,
  a hierarchical `path`, and IAST transliteration for Indic scripts. `pid = edition_id:ref` is permanent.
* **Alignment** — editions of a work that share a reference system align passage-to-passage by `ref`; alternative
  numberings (the Gītā's 700/701-verse chapter 13, Kaṭha's vallī vs adhyāya.vallī) go into the `refs` table, so
  "Gita 13.1" and "Katha 1.3.14" resolve correctly.
* **Speakers** — for dialogue texts whose sources mark each change of speaker (*X uvāca*), `speakers` records who
  speaks each verse (`knowledge/speakers.json`). Used on source cards and to catch misattribution.
* **Retrieval scope** — each edition is either *conversation* (its chunks may be retrieved and quoted in guidance)
  or *study* (readable and searchable in the library only). Conversation scope is limited to human English
  translations and commentaries: untranslated originals (Sanskrit, Tamil, Marathi, …) are never handed to the
  model to translate on the fly, because that would place an unverified AI translation next to scripture.
  Secular story and nīti collections (Kathāsaritsāgara, Hitopadeśa, Vetāla tales) and catalog entries of category
  `adjacent-literature` are study-only. Editions can override this with `retrieval=…` in their notes.
* **Catalog ↔ corpus** — the bibliographic catalog (`catalog/works/*.jsonl`, about 2,000 researched entries) and
  the corpus use partly different ids. `catalog/crosswalk.json` maps corpus work ids to catalog ids, and
  `catalog/same_as.json` folds duplicate catalog entries. Acquisition status is computed from what is actually in
  the library and never hand-asserted (`ananta/catalog.py`).

## Search

* **Lexical**: SQLite FTS5. `fts_chunks` (BM25, Porter stemming, diacritics folded) over ~170-word retrieval
  chunks of modern-language editions; `fts_passages` for library search; `fts_indic` — a trigram index over a
  *phonetic fold* of every Indic passage (Devanagari, IAST, Harvard-Kyoto and loose spellings all fold to the same
  key: कृष्ण / Kṛṣṇa / krishna → `krsna`; DCS lemmas are added so inflected forms match). Sanskrit lookups are
  1–11 ms.
* **Dense**: `intfloat/multilingual-e5-base` (MIT) through ONNX Runtime — no PyTorch. Vectors are float16 in a
  plain matrix; search is one exact matrix–vector product (milliseconds at this scale, no ANN index to corrupt).
  Rows are keyed by `sha1(edition_id|text)`, so a rebuilt library re-embeds only changed chunks, and the
  retriever refuses an index whose `library_build_id` does not match the open library.
* **Hybrid**: reciprocal-rank fusion of BM25 and dense, then diversity rules (≤3 chunks per work, ≤2 per edition,
  one translation per verse), then expansion of each hit to its aligned original text for the source card.
* **References**: a resolver recognises citations in free text ("BG 18:66", "Katha Upanishad 1.2.20", "Gita
  19.5"), maps aliases to works, checks existence, and is used three ways: pinning verses the user cites, flagging
  citations that do not exist, and checking the model's prose afterwards.

## The guidance pipeline

1. **Safety screen** (deterministic regex, English + Hindi/Gujarati terms) runs before any model call; crisis
   resources (by region) are attached to the reply regardless of what the model writes.
2. **UNDERSTAND** — the model turns the conversation into a structured *case file* (JSON schema): facts, people,
   feelings, underlying question, values in tension, options, blind spots, need, risk, whether to ask first, and
   4–6 search queries (plain-language, conceptual, narrative). Small models reason far better about a person when
   "understand" and "write" are separate calls.
3. **RETRIEVE** — hybrid search for each query, verses the person cited (checked: a non-existent verse becomes a
   note telling the model to say so), quotations the person typed (searched; unverifiable ones are flagged),
   curated narrative episodes [N#], concept notes [C#] and, for questions on which schools disagree, a school
   note [D#] laying out the positions. Narratives and concepts are matched by embedding similarity between the case
   file and each entry's short situation descriptions (`modern_parallels`, `user_situation_triggers`), with a
   strict floor: at most one story is offered, and only when it fits. Lexical matching is the fallback.
4. **COMPOSE** — streamed. The model sees numbered sources with labels, edition, kind, speaker and original text,
   plus the case file, and strict citation rules (quote only exact words from a source; never cite a verse that
   was not provided).
5. **Deep mode** (optional) — a critique pass (generic? missed facts? sycophantic? unsupported claims?) and a
   revision.
6. **VERIFY** — deterministic and always on:
   * markers that point to no source are removed;
   * every quotation of ≥4 words must match a provided source verbatim (case/punctuation-insensitive, ellipses
     allowed); otherwise the quote marks are removed and it is labelled "(paraphrase)";
   * speaker attributions ("Krishna says …") are checked against the cited passage's speaker and corrected;
   * scripture references in prose are resolved: non-existent ones are flagged in the text, real ones not among
     the sources are attached as cards so the reader can check them.
   The verification report is stored with the message and shown in the UI ("how this was checked").

The language model is treated as an explainer working from retrieved text, never as an authority on what
scripture says.

## Models

`config/model_tiers.json` maps RAM to a default local model (Apache-2.0 models, run by Ollama's MLX engine on
Apple Silicon); `ananta setup` downloads it. Any Ollama model can be chosen in Settings. An OpenAI-compatible
local server works too. The Anthropic provider exists only for users who explicitly opt in: Settings shows exactly
what would be sent (the conversation and the retrieved passages), requires an API key and a consent checkbox, and
the fully local mode is unaffected. See `docs/research/MODELS_AND_VOICE.md` and the benchmark report.

## Privacy

* The server binds to 127.0.0.1. LAN mode (for the iPhone) is opt-in, HTTPS-only, and every non-loopback request
  must carry a pairing cookie obtained from a one-time link shown on the Mac.
* Private sessions are held in memory only. Memory across conversations is off by default; each remembered item
  is visible, editable and deletable. Export and erase-all are in Settings.
* No analytics, no telemetry, no external fonts or scripts.

## Texts and licences

The app bundles only editions whose terms allow redistribution (`corpus/`, rights class `redistributable`).
Collections licensed for personal use only — GRETIL (CC BY-NC-SA), the Digital Corpus of Sanskrit, Project
Madurai, the gita/gita dataset — are downloaded by the installer from their publishers onto the user's own Mac
(`ananta fetch-texts`), so the app works fully with the bundled texts and gains Sanskrit originals, classical
commentaries and Tamil texts once that step finishes. Restricted material is never ingested by default.

## Extending the corpus

Write an ingester (`ananta/ingest/*.py`) that emits editions through `EditionWriter`; run it, then
`ananta build` and `ananta embed` (incremental). `docs/DATA_SPEC.md` describes the format and the rules: never
generate or "repair" scripture text with a model; record provenance and rights; validate structure honestly
(`ananta/validate.py`).

## Repository layout

```
ananta/            Python package (server, guide, search, llm, voice, ingest, catalog, userdata, cli)
web/               browser interface
corpus/            corpus as shipped with the app (copied into ANANTA_HOME by setup)
catalog/           master bibliographic catalog (works/*.jsonl), sources & licensing registry, teachers
knowledge/         narrative episodes, concept ontology, doctrinal map, speaker data
config/            model tiers
eval/              scenarios, rubric, benchmark runner, retrieval evaluation, results
docs/              this file, data spec, research reports, ingest reports
Install Ananta.command   macOS installer
```
