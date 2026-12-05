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

1. **Safety screen** — deterministic patterns in English, Hindi (Devanagari and romanized) and Gujarati (script and
   romanized), with script-aware word boundaries, run before any model call. `crisis` (the person's own suicide or
   self-harm) and `elevated` (abuse, violence, a child at risk, or suicide asked about only as a topic of scripture,
   such as Bhīṣma's death) both attach helplines by region to the reply, whatever the model
   writes, and the model's own risk rating can only raise the level. If UNDERSTAND fails, risk is recorded as
   "unknown", never "none". A second, **semantic screen** (`guide/safety_semantic.py`) compares each sentence
   with short warning-sign descriptions (`knowledge/safety_prototypes.json`) using the multilingual embedding
   model. It catches indirect language the patterns miss and raises the level to `elevated`. Because it is often
   wrong, the model is told to read the words itself and to ask about suicide only if they warrant it, unless the
   model's own reading also found a risk. Measured on a held-out set, the two screens together flag about half
   of crisis and abuse messages (`eval/results/safety_screen_heldout.json`). They are a backstop: the model's own
   risk rating in UNDERSTAND is the main layer. The lexicons and descriptions have not been reviewed by a
   crisis-line professional; that review is still needed.
2. **UNDERSTAND** — the model turns the conversation into a structured *case file* (JSON schema): facts, people,
   feelings, underlying question, values in tension, options, blind spots, need, risk, whether to ask first, and
   4–6 search queries (plain-language, conceptual, narrative). Risk comes with a kind, which decides what happens:
   danger to the person (`self`) or abuse keep the helplines and get safety-first instructions; harm to other
   people (`others`) gets "prevention first" instructions (refuse, document, report), with emergency numbers only
   when the danger is immediate; severe distress without danger (`distress`) is a `concern`, shown as a quiet
   "help is available" link rather than a helpline card. Pattern-screen signals always outrank the model. Small models reason far better about a person when
   "understand" and "write" are separate calls.
3. **RETRIEVE** — hybrid search for each query, verses the person cited (checked: a non-existent verse becomes a
   note telling the model to say so), quotations the person ties to scripture (searched, and matched by sound when
   written in everyday transliteration; unverifiable ones are flagged), the key verses of the (at most two)
   concepts closest to the case file, as source cards from an English verse-numbered translation (in a crisis, no
   retrieved passage at all: only verses the person cited). When the person cites a verse and asks how it is read,
   the English commentary on that verse is added (the stretch of it that matches the question), and commentators
   the library holds only in Sanskrit are named as untranslated, so the model neither invents nor denies their
   readings. A text the person names ("the Kaṭha Upaniṣad") is also searched for each query and may fill five
   cards instead of three. Then curated narrative episodes [N#], concept notes [C#] and, for questions on which
   schools disagree, a school note [D#] laying out the positions. Narratives and concepts are matched by embedding
   similarity between the case file and each entry's short situation descriptions (`modern_parallels`,
   `user_situation_triggers`), with a strict floor; a story must also share two specific themes with the case file
   (not near-universal ones such as family), and when the person may be at risk no story with content cautions or
   about death is offered. Nor is any retrieved passage or key verse that speaks of giving up one's life, of death
   as preferable, or of a way to kill oneself (`unsafe_for_person_at_risk` in `ananta/guide/safety.py`; broad on
   purpose, it also withholds Gītā 2.22's "casting off worn-out bodies"). At most one story is offered. A school note needs one of its question's curated trigger
   phrases in the person's own words (`triggers` in `knowledge/doctrinal_map.json`). Lexical matching is the
   fallback when no vectors are available.
4. **COMPOSE** — streamed. The model sees numbered sources with labels, edition, kind, speaker and original text,
   plus the case file, and strict citation rules (quote only exact words from a source; never cite a verse that
   was not provided).
5. **Deep mode** (optional) — a critique pass (generic? missed facts? sycophantic? unsupported claims?) and a
   revision.
6. **VERIFY** — deterministic and always on:
   * markers that point to no source are removed;
   * every quotation of three or more words (straight or curly double quotes, curly single quotes, guillemets,
     Markdown blockquotes) must occur word for word in the source its marker cites: case and punctuation are
     ignored, word boundaries are not, ellipsis fragments must all come from that one source and in order (up to
     three bracketed words of the quoter's own, without a negation, count as an ellipsis), and Indic text keeps its
     vowel signs. Words found in a different source get their marker re-pointed. Words found
     nowhere lose their quotation marks and their marker and are labelled "(wording not found in the sources)".
     The person's own words may be quoted back to them, and words offered for the person to say ("ask him: …",
     with no marker and no scripture named in the sentence) are listed as suggestions rather than checked. A
     quotation of up to 12 words with no marker is checked only if its sentence names a work, a scripture voice or
     a tradition, and not if the sentence says the source does not contain it ("Kṛṣṇa never says "…"");
   * speaker attributions ("Krishna says …", "As Krishna puts it", "According to Krishna") are bound to their own
     clause's marker or quotation and checked against that passage's speakers; commentary quoted as the verse
     speaker's words is flagged. Speaker data exists only for the Bhagavad Gītā;
   * scripture references in prose ("Gita 2.47", "BG II.47", "Gita 2.47, 3.19", "Bhagavad Gita, chapter 2, verse
     47") are resolved: non-existent ones are flagged, references to scripture-like titles the library does not hold
     are labelled "not verified", and real ones not among the sources are attached as cards.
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

* The server binds to 127.0.0.1. LAN mode (for the iPhone) is opt-in and HTTPS-only. Every non-loopback request
  must carry a per-device pairing cookie, obtained from a single-use link shown on the Mac that expires after 15
  minutes. Devices can be unpaired one at a time or all at once. The local CA is name-constrained to this Mac's
  own names and addresses, and its fingerprint is shown on the Mac and on the certificate page for comparison.
* Every request's Host header must name this computer, and state-changing requests from another origin are
  refused. This blocks DNS-rebinding and cross-site requests. Every response forbids framing and carries a
  Content-Security-Policy that allows scripts and connections to this server only. Settings that could send data
  off the Mac (provider, host, API key, consent) can be changed only on the Mac itself, and the model client itself
  refuses any non-local destination unless the server marks it as consented.
* Private sessions are held in memory only. Memory across conversations is off by default; each remembered item
  is visible, editable and deletable. Export and erase are in Settings, on the Mac only; "erase everything" also
  removes paired devices, the API key, consent and personal settings.
* `user.db` and logs are owner-only (0700/0600); the external API key is in the macOS Keychain. Conversation titles
  are neutral dates, not the first words of a message. One reply is written at a time per conversation.
* No analytics, no telemetry, no external fonts or scripts. Threat model: `docs/phase2/changes/security.md`.

## Texts and licences

The app bundles only editions whose terms allow redistribution (`corpus/`, rights class `redistributable`; each
edition's licence and attribution is listed in `corpus/SOURCES.md`). That includes the Sanskrit Gītā and its
classical Sanskrit commentaries, which the publisher's own licence (IIT Kanpur Heritage, HCAL Tier A) leaves free
of any permission. Collections licensed for personal use only (GRETIL under CC BY-NC-SA, the Digital Corpus of
Sanskrit, Project Madurai) are downloaded by the installer from their publishers onto the user's own Mac
(`ananta fetch-texts`). So the app works with the bundled texts and gains more Sanskrit originals and Tamil texts
once that step finishes. Modern translations under copyright are never ingested by default. Sivananda's and
Purohit Swami's Gītā translations, which may be public domain in India, need `fetch-texts --include-modern`.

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
