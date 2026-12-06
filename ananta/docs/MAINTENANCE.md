# Maintenance and troubleshooting

The installer copies the program to `~/Library/Application Support/Ananta/app` and runs it from there. All commands
below run from that folder (`cd ~/Library/Application\ Support/Ananta/app`). Each one starts with
`.venv/bin/python -m ananta.cli`, which is written as `ananta …` below.

Commands that are not part of the `ananta` command (`python -m ananta.…`, `python eval/…`, `python tools/…`) run
from the repository or app folder with the data folder and the code on the path:
`ANANTA_HOME=<data folder> PYTHONPATH=. python3 …`. On a Mac the data folder is
`~/Library/Application Support/Ananta`. In the development container it is `/home/user/ananta-data`, and every
CPU-heavy job (model runs, embedding builds, library builds) is wrapped in
`flock /home/user/ananta-data/cpu.lock <command>` (`docs/phase2/LEDGER.md`, operating rules).

The second half of this file ("Phase II components") is for maintainers. It describes each Phase II part, what can
break it, and how to check it. Read `docs/phase2/LIMITATIONS.md` for what the system cannot yet do.

## First aid: `ananta doctor`

This command checks every part of the app and tells you what to do for any failure:

- the data folder
- the corpus
- the library database
- the meaning-search index, and whether it matches the library
- the citation checker (the small model that compares a reply's claims with its sources); without it, replies are
  still checked, but only by word overlap
- that Ollama is running and the model is downloaded
- the voice modules
- the iPhone certificate (with its fingerprint), and whether it was made by an older version with too broad a scope
- the login service
- that your private files (user data, logs, certificate keys) can be read only by your own account, and whether a
  saved external-model API key is in the macOS Keychain
- that downloaded models match the checksums pinned in `config/model_pins.json`, and that the program files are
  unchanged since installation

## Common problems

| Symptom | Cause and fix |
|---|---|
| The browser can't connect to 127.0.0.1:8765 | Check the service with `ananta service status`. To restart it, run `ananta service install`. The log is at `~/Library/Application Support/Ananta/logs/server.log`. |
| "The language model is not available" | Ollama isn't running. Open the Ollama app, or check that `curl localhost:11434/api/version` responds. If the model is missing, run `ananta model pull`. |
| Replies are very slow | The model is too large for this Mac, or something else is using the memory. Choose a smaller model in Settings or run `ananta model use <tag>`. The tiers are listed in `config/model_tiers.json`. On 8 GB Macs, close other heavy apps. Phase II makes more model calls per turn than Phase I (a PLAN call every turn, extraction and summary calls in long conversations; see "Orchestration" and "Conversation memory" below). |
| Search by meaning finds nothing; word search works | The index is missing or stale (doctor reports it). Run `ananta embed`. It only embeds what changed. |
| Doctor says "citation checker: not installed" | The checker model was not downloaded (setup was offline, or the download failed). Run `ananta setup` while online. Until then the word-overlap fallback is used, which catches very few reversed paraphrases. |
| The iPhone shows "not paired" | Open the pairing link or QR from the Mac again. Each pairing link sets a cookie on that phone only. |
| No microphone on iPhone | The page must be the **https** address, and the certificate must be trusted under Settings › General › About › Certificate Trust Settings. |
| The iPhone can't reach the Mac | Both must be on the same Wi-Fi, and the Mac must be awake. Allow "python" in macOS Firewall if asked. Use the `.local` address: the certificate covers only the Mac's name and the address it had when the certificate was made, so after the Mac's address changes the address form stops working. To cover a new address, run `ananta cert --force` and install the new certificate on the iPhone (remove the old one). |
| "A reply is still being written in this conversation" | Ananta writes one reply at a time per conversation. Wait for the current reply (or reload the page, which stops it), then send again. |
| A message is refused as too long | Messages over 100,000 characters are refused (HTTP 413). An 8,000-word message is about 45,000 characters, so this only stops pasted books. |
| Export or erase says "only on the Mac itself" | Both are deliberately unavailable from a paired iPhone. Use Settings on the Mac. |
| Voice says it is unavailable | Run `ananta voice-setup` while online, then read the messages. Text conversation still works. |

## Updating

Ananta does not check for updates by itself (that would mean contacting a server). To update, download and unzip
the new version anywhere, and run its **Install Ananta.command**. It copies the new program over the installed one
(keeping its Python environment). It is safe to re-run: it updates the libraries, copies any new texts, and
rebuilds the library and meaning-search index only when something changed. Your conversations and settings live in
`~/Library/Application Support/Ananta/user/` and are never touched by updates.

What the installer checks (see `docs/phase2/changes/security.md`):

- **uv** is a fixed version, downloaded from its GitHub release and compared with the SHA-256 written in the
  installer. It is kept in `~/Library/Application Support/Ananta/tools/`.
- **Python libraries** come from `uv.lock`: exact versions, each file checked against its recorded SHA-256
  (`uv sync --locked`). If `uv.lock` does not match `pyproject.toml`, the install stops.
- **Ollama**, when the installer downloads it, is a fixed version checked against its SHA-256, Apple's
  notarization, and Ollama's own developer ID (Team ID `3MU9H2V9Y9`).
- **Models** are compared with `config/model_pins.json` (`ananta verify-models`). The citation checker model is not
  in that file: its pinned revision and file hashes are in `ananta/guide/faithfulness.py` (`MODEL`,
  `MODEL_SHA256`), and they are checked when it is downloaded, not by `verify-models`.
- The installed program files are recorded (`ananta verify-install --record`); `ananta verify-install` and
  `ananta doctor` report any file changed since.

Ananta's own download is not signed: check that you downloaded it from the project's official page.

None of the installer steps has been run on a Mac yet (`docs/phase2/changes/security.md` §4,
`docs/phase2/changes/macos.md` §8).

For maintainers, updating a pin: change the dependency in `pyproject.toml`, run `uv lock`, run the tests, and
commit `uv.lock`. For uv or Ollama, download the new file, compute `shasum -a 256`, and update the version and
checksum at the top of `Install Ananta.command` (for Ollama, also confirm `codesign -dv` shows Team ID
`3MU9H2V9Y9`). For a model, record the new revision and file hashes in `config/model_pins.json` (for the citation
checker, in `ananta/guide/faithfulness.py`).

## Adding texts

1. **Check the licence first.** Each edition needs provenance, a licence "as actually determined" and a rights
   class (`redistributable`, `personal-use` or `restricted`; `docs/DATA_SPEC.md`). For a scanned book, the Phase II
   ingesters re-check the scanned title page (date, imprint, "second edition") before ingesting, and the meta
   notes record the translator's death year where it decides public-domain status in India. If a fact is not
   verified, say so in the meta (for example, Govindacharya's death year: `docs/phase2/changes/acq-a.md` §2).
   Record the SHA-256 of the raw files in the meta notes. Fetch politely: one request at a time, at least 2 s
   apart, and stop on HTTP 403 or 429 (`ananta/ingest/ia_ocr.py`, `pd_scan_common.py`).
2. Write or run an ingester (`ananta/ingest/*.py`; the format is in `docs/DATA_SPEC.md`). Never generate or
   "repair" scripture text with an AI model. Record OCR damage in `extra.quality`; do not fix it.
3. **Decide the scope: study or conversation.** Study editions are readable and searchable in the library but are
   never quoted in guidance. Conversation editions can be quoted.
   - Non-English editions, summaries, word-meanings and adjacent (secular) literature are study automatically
     (`_retrieval_scope` in `ananta/library.py`).
   - English translations and commentaries are conversation by default. Put `retrieval=study` in the meta notes
     when the text is not fit to quote.
   - For OCR editions, draw a seeded sample of 30 passages and read them. If more than about 1 in 10 is seriously
     damaged, or OCR errors are everywhere, use study scope (`docs/phase2/changes/acq-a.md` §2).
   - Some editions are study for their content, whatever their quality: Manu and the four dharmasūtras
     (`STUDY_FOR_CONTENT` in `ananta/ingest/quality_gate.py`).
   - An OCR edition can be admitted passage by passage only through the quality gate (see "Passage-level OCR
     quality gate" below).
4. Run `python -m ananta.validate`. It checks structure against canonical outlines where these are known. Some
   works have no outline, so `validate` cannot judge their completeness (`docs/phase2/changes/acq-d.md` §4).
5. If the edition went through the quality gate, run `python -m ananta.ingest.quality_gate apply <unit>` again
   after every re-run of its ingester. Re-ingesting drops the gate's annotation.
6. Run `ananta build`, then `ananta embed`, which is incremental (see "Rebuilding the library and the vectors").
7. Add or update the work in `catalog/works/*.jsonl`, so the catalog shows it as acquired. For a redistributable
   edition, run `ananta corpus-export` and `python tools/corpus_sources.py`.
8. After the rebuild, run `python -m ananta.guide.kb validate`. A changed edition can move a ref that a knowledge
   note cites.
9. A new conversation edition changes what retrieval can return. Its passages have no relevance judgments, so
   retrieval scores will count them as not relevant until they are judged. Run a pool round before you report
   retrieval numbers again (see "Evaluation assets").

## Texts downloaded on your Mac

- `ananta fetch-texts` downloads the collections licensed for personal use only (GRETIL, the Digital Corpus of
  Sanskrit, Project Madurai, the Gītā dataset's Sanskrit layers) from their publishers. It then rebuilds the
  library. The installer runs it, and running it again is safe: finished sources are skipped. Use `--force` to
  fetch again and `--only gretil,dcs` to pick sources.
- `ananta fetch-texts --include-modern` also adds Sivananda's and Purohit Swami's Gītā translations and the modern
  chapter summaries. They may be public domain in India; check the law where you live.
- Maintainers: `ananta corpus-export` copies the redistributable editions into the repository's `corpus/`, and
  `python tools/corpus_sources.py` regenerates `corpus/SOURCES.md`.

## iPhone pairing

- Settings › Use on iPhone shows a pairing link and QR code. A link works once and expires after 15 minutes;
  "Make a new link" creates another.
- "Unpair all devices" signs every phone out. Each phone then needs a new link.
- `ananta cert` prints the certificate authority's SHA-256 fingerprint; Settings › Use on iPhone and the
  certificate download page show it too. The certificate is downloaded over plain http (the phone trusts nothing
  yet), so before trusting it on the iPhone, compare the fingerprint shown there (Settings › General › VPN & Device
  Management › the Ananta profile › More Details) with the one on the Mac.
- The certificate authority can vouch only for this Mac's own names and the address it had when the certificate
  was made, not for other devices on the network. `ananta doctor` flags a certificate made by an older version,
  which allowed whole private networks: run `ananta cert --force`, remove the old profile from the iPhone and
  install the new one.
- A paired phone stays paired until it is unpaired on the Mac (or "Erase everything" is used). Unpair a phone you
  lose or give away.
- None of this has been tried on a real iPhone (`docs/phase2/ISSUES.md` U1).

## Backups and privacy

- **Export.** Settings › Privacy & data › Export saves all conversations, memory, notes, bookmarks and journal
  entries as JSON. Only on the Mac itself, not from a paired iPhone. The Memory page has its own export
  (`GET /api/memory/export`).
- **Erase.** Settings › Privacy & data › Erase everything removes all personal data, every paired device, a saved
  API key (also from the Keychain), the consent to an external model, your personal settings and Ananta's logs.
  It keeps the scripture library and the choice of local model. It requires typing ERASE and works only on the Mac.
  (`POST /api/erase` with `"scope": "content"` removes only the content.)
- **What is private.** Private sessions are never written to disk. Memory across conversations is off unless you
  turn it on. Within one conversation, Ananta keeps a list of the facts you stated and summaries of older turns
  (the "conversation state"); it is stored with that conversation and deleted with it. Conversation titles do not
  repeat what you wrote: they are dated ("Conversation · 5 Dec, 14:32"); rename one if you like.
- **At rest.** `user/user.db` and the logs can be read only by your macOS account (folders 0700, files 0600). They
  are not encrypted by Ananta: turn on FileVault (System Settings › Privacy & Security) so the disk is encrypted. A
  saved external-model API key is kept in the macOS Keychain, not in `user.db`.
- **Backups.** Time Machine backs up `~/Library/Application Support/Ananta/user/` like any other folder. Exclude
  it if you prefer, or encrypt the backup disk.

## Knowledge files (Phase I notes)

The guide's curated Phase I notes live in `knowledge/`. They are hand-written and every source in them is checked
against the library, so edit them by hand and keep that check. The Phase II knowledge layer (reading notes,
situations, concept graph) is described under "Knowledge layer" below.

- **`doctrinal_map.json`** holds where the schools differ on a question. A note is shown only when one of the
  question's `triggers` appears in the person's own words. Triggers are whole words or phrases, not prefixes; a
  trailing `*` matches any ending (`reincarnat*`). Longer phrases and repeated matches win ties. Do not add a
  trigger that is common in ordinary speech: "honest" once matched "honestly" in unrelated questions.
  `doctrinal_map.phase2.json` (14 further questions, checked) is loaded after `doctrinal_map.json`
  (`knowledge._load_doctrinal`; Phase I ids win on a clash; ISSUES H2).
- **`narratives.jsonl`** holds the stories. A story is offered only if it is close in meaning and shares at least
  two specific themes with the person's situation. Broad themes such as family, duty-conflict or compassion do not
  count (`_GENERIC_THEMES` in `ananta/guide/knowledge.py`). A story with `content_cautions`, or with the themes
  death or self-sacrifice, is never offered to someone at risk.
- **`concepts.jsonl`** holds the concepts. `key_loci` lists a concept's key verses. With the Phase I retrieve stage,
  the guide shows one as a source only if its work and the English translation share a numbering (`_locus_card` in
  `ananta/guide/pipeline.py`). The Phase II retriever uses key loci only for the Gītā, the Yoga Sūtra and the
  Upaniṣads (`_KEY_LOCI_WORKS` in `ananta/search/knowledge_index.py`), because the Mahābhārata key loci there use
  the critical edition's numbering, not Ganguli's. Other loci are skipped without a warning, so check that a new
  locus appears.
- After editing, run `ananta embed` to update the story and concept vectors. It re-embeds only the entries whose
  text changed. Then run `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_audit.py` and
  `python eval/retrieval/eval_pipeline_retrieval.py` to see whether the notes still match the scenarios they
  should, and no others.

## Tests and evaluation (summary)

- **Tests.** `ANANTA_HOME=<data folder> PYTHONPATH=. python3 -m pytest -q tests` runs all regression tests (on the
  Mac: `PYTHONPATH=. .venv/bin/python -m pytest -q tests`). See "Running the test suite" below for what each file
  covers and which tests skip.
- **Safety screen.** Phase II: `python eval/safety/eval_dev.py` on the development set (see "Safety v4"). Phase I
  tools are still present: `python eval/safety/eval_screen.py` compares the pattern screen with the scenario
  authors' labels; `--heldout` scores it on the old held-out set; `python eval/safety/eval_heldout.py --out …`
  scores the pattern and semantic screens. That old held-out set has been used for tuning, so it is no longer held
  out. Change the screens only with a professional's review, and measure again on fresh held-out messages.
- **Retrieval evaluation.** Phase II: `eval/phase2/retrieval/score.py` against graded judgments (see "Evaluation
  assets"). The Phase I scorer `python eval/retrieval/eval_retrieval.py` still runs, but its hint-based metric
  disagrees with the assessors (`eval/phase2/retrieval/PROTOCOL.md` §7, pitfall 6).
- **Conversation benchmark.** Phase II: the harness in `eval/phase2/harness/` (see "Evaluation assets"). The Phase I
  runner `python eval/bench/run_bench.py --system <label> --model <ollama tag> --ids …` and
  `eval/bench/judge_packets.py` handle two systems and single-turn scoring only.

## Known data issues

These are known and left unrepaired, because a source must never be "fixed" with generated text. Fix them only
from a better scan or transcription, and record the change in the edition's `meta.json`.

- **Ganguli's Mahābhārata** (`mahabharata.en.ganguli`) has no sections numbered 2.67, 7.54, 7.55 or 7.189. The
  headings are missing from the Project Gutenberg e-text itself; their text is probably merged into the preceding
  section (2.66, 7.53, 7.188), which is flagged in `extra.quality`. A reference to one of these numbers is
  reported as "not found" by the checker. See `logs/gutenberg_epics_report.json` from a build for all numbering
  notes. Ganguli's translator notes can carry harmful karma-blame (ISSUES K5); retrieval never makes notes into
  source cards (`is_apparatus`).
- **Mahadeva Sastri's 1901 translation of Śaṅkara's Gītā commentary** comes from Internet Archive OCR. Some
  passages are garbled: broken words, running heads in the text, and Sanskrit in mangled transliteration. A
  quotation from a garbled passage can fail the checker even when the model copied it faithfully. In chapter 1
  (and 2.1–2.9) this edition holds plain verse renderings filed as "commentary", where Śaṅkara wrote nothing
  (ISSUES K4). Retrieval attaches no commentary there, but the edition itself is still labelled that way.
- **Gītā chapter 13 numbering.** The library uses the 701-verse numbering (13.1 is Arjuna's question), one off from
  the common 700-verse numbering (ISSUES K1). Knowledge notes use the library's numbers; `kb.py` labels show both.
- **Two ids for the Rāmāyaṇa.** Narrative notes use `valmiki-ramayana`; the corpus uses `ramayana-valmiki`.
  `catalog/crosswalk.json` maps them, so nothing visible breaks, but new data should use `ramayana-valmiki`.
- **Verse numbering differs between editions** (for example Ganguli's sectioning against the critical edition).
  The reader aligns editions only where they share a reference system; see `docs/DATA_SPEC.md`.
- **Woods' Yoga Sūtra** (`yoga-sutra.en.woods`) is partial (sūtra 3.20), but `ananta.validate` marks it complete
  (`docs/phase2/changes/acq-c.md` §4).
- **Pargiter's Mārkaṇḍeya Purāṇa**: canto CXXXIV's text sits under canto 133, and 7 Devī Māhātmya verse numbers
  were not read (`docs/phase2/changes/acq-d.md` §4).

## Where things are

| Path | What |
|---|---|
| `~/Library/Application Support/Ananta/corpus/` | Texts: one `.jsonl.gz` and one `.meta.json` per edition |
| `…/library.db` | Search database, rebuilt by `ananta build` |
| `…/vectors/` | Meaning-search index; also `kindex.<model>.npz` (situations, reading notes, concepts for retrieval), `units.<model>.npz` (single verses), `gita_alignment.<build>.json` (Gītā paragraph-to-verse alignment, one per library build), `kb-situations.<model>.npz` (dense situation matching for the knowledge stage, optional), `safety_prototypes.<hash>.npy` (semantic safety screen) |
| `…/user/user.db` | Your private data |
| `…/models/` | Embedding, reranker and speech models; `models/nli/` holds the citation checker |
| `…/tls/` | iPhone certificate authority and server certificate (`ca.key` never leaves the Mac) |
| `…/logs/` | Server and install logs; `logs/acq_c/` holds the quality gate's hand-check samples and judgments |
| `~/Library/LaunchAgents/org.ananta.server.plist` | Login service |

**Uninstall:** double-click `Uninstall Ananta.command`. It asks before deleting your data.

---

# Phase II components (for maintainers)

Phase II added a knowledge layer, a new retriever, a passage-level OCR gate, a PLAN stage, conversation memory, a
new safety screen, a stronger citation checker and a new evaluation set-up. Start with `docs/phase2/HANDOFF.md`,
`docs/phase2/LEDGER.md` (status and decisions), `docs/phase2/ISSUES.md` (open issues) and
`docs/phase2/EXPERIMENTS.md` (every experiment, including failures). Each component has a change note in
`docs/phase2/changes/`. The Phase I code is at commit `9852f79`; `git checkout 9852f79 -- <path>` restores any
component.

The guide's stages, in order (`docs/phase2/changes/orchestration.md` §1.1):

```
safety screen → UNDERSTAND → RETRIEVE → KNOWLEDGE → PLAN → COMPOSE → VERIFY
```

## Knowledge layer

**What it is.** Reading aids written with a frontier model (Claude), checked against the library, and shipped as
plain data. They are not scripture: the guide never quotes them as a text. Specification:
`knowledge/phase2/SPEC.md`.

| File | What |
|---|---|
| `knowledge/loci/*.jsonl` | Reading notes per verse or short passage: plain sense, context, typed readings, applications with their limits, misreadings, cautions |
| `knowledge/situations.part1–6.jsonl` | 144 life situations: phrasings, underlying questions, curated passages with a `why`, practical wisdom, pitfalls, safety lines |
| `knowledge/concept_relations.jsonl` | The concept graph (`leads_to`, `remedy_for`, `part_of`, …) |
| `knowledge/concepts.phase2.jsonl` | 33 further concepts, with school views and cautions |
| `knowledge/phrasings.retrieval-2.jsonl` | Extra situation phrasings, **draft**; ignored at runtime. Measured worse (`docs/phase2/changes/retrieval-2.md` §4). Check it independently or drop it |
| `knowledge/phase2/review/*.review.md` | The checkers' records: what each changed and why |

Every claim in a note has a type: `text_says`, `commentator`, `tradition`, `application` or `contested`. A
commentator reading marked `verified_in_library: true` must have been checked against a commentary in the library;
otherwise it is `false` and carries a scholarly reference.

**Status.** Each entry has `status`: `draft`, `checked` or `rejected`. Only `checked` entries are used at runtime.
`rejected` is never used. Drafts are not fit to ship: independent checkers corrected between a third and nearly all
entries per file (`docs/phase2/EXPERIMENTS.md` E2).

**How a note becomes checked.** One agent drafts the file. A different one checks it: it re-reads every cited
passage in the library, corrects or removes any claim the text does not support, sets `status: "checked"` and
`checked_by`, and writes what it changed to `knowledge/phase2/review/<file>.review.md`. Never set `checked` without
that second reading. Then:

1. `python -m ananta.guide.kb validate` (add `--warnings` to see warnings). It exits 1 on any error: missing fields,
   `checked` without `checked_by`, a commentator without `who`, a locus that `tools/knowledge/check_locus.py`
   cannot find in an English conversation edition, and more (`docs/phase2/changes/kb-runtime.md` §2).
2. `ananta embed` to add the new entries to the retrieval vectors (`kindex`, incremental).
3. `python -m ananta.guide.kb embed` to refresh the knowledge stage's dense situation vectors (see below).
4. `pytest -q tests/test_kb.py tests/test_retrieval.py tests/test_orchestration.py`.

Never copy wording from any evaluation scenario into a knowledge file. Write situations as general patterns of
life (`knowledge/phase2/SPEC.md` §2).

**Two readers, two status settings.**
- `ananta/search/knowledge_index.py` (used by RETRIEVE) reads the status set from `ANANTA_KNOWLEDGE_STATUS`
  (default `checked`; `ANANTA_KNOWLEDGE_STATUS=draft,checked` adds drafts, for experiments only).
  `docs/phase2/changes/retrieval.md` §1 still says the default is `draft,checked`; the code and the LEDGER decision
  say `checked`.
- `ananta/guide/kb.py` (used by KNOWLEDGE) ignores that variable. It uses checked entries unless code calls
  `get_kb(include_drafts=True)`. It reloads a file when its size or modification time changes.

**Dense situation matching in the knowledge stage.** `kb.py` matches situations by words. It adds meaning-based
matching only when `vectors/kb-situations.<model>.npz` exists. That file is built by
`python -m ananta.guide.kb embed`; neither `ananta embed` nor `ananta setup` builds it. Without it the knowledge
stage is lexical only (measured top-1 0.80 vs 0.90 with vectors on 20 fresh messages; kb-runtime.md §3).
RETRIEVE's own situation matching uses the `kindex` vectors, which `ananta embed` does build.

## Retrieval v3

**Files.** `ananta/search/guide_retrieval.py` (the retriever the guide uses, `GuideRetriever`, settings in
`RetrievalConfig`), `knowledge_index.py` (situations, notes, concepts), `units.py` (single-verse units, Gītā verse
addressing across translations, locus resolution), `hazards.py` (harm-aware demotion), `situation_pick.py`
(optional model picks), `rerank.py` (cross-encoder, off). Change notes: `docs/phase2/changes/retrieval.md` and
`retrieval-2.md`.

**How it works, briefly.** The person's words (in up to 6 windows) and the case file are matched to situations,
reading notes and concepts. Their curated passages, single-verse search and chunk search are fused (weighted RRF,
k = 10). Per-work caps keep answers varied (Gītā 5, other works 3). Passages that fit a hazard in the person's
situation (abuse, deception, karma-blame, self-harm, subordination, …) sort after all safe ones. For Gītā,
Brahma-sūtra, Yoga-sūtra and Upaniṣad verse cards, up to two commentary windows are attached, except when the
person is at risk, and never for Gītā chapter 1 and 2.1–2.9 (ISSUES K4).

**Switches.**
- `GuideOptions.retrieval = "phase1"` runs the frozen Phase I retrieve stage (`Guide._retrieve_phase1`).
- `GuideOptions.commentary_cards`, `reading_notes`, `notes_budget_chars`.
- `RetrievalConfig.rerank` and `rerank_situations`: off. On this CPU the reranker cost 3–10 s per query and up to
  6.5 GB of memory, for no gain in hit rate.
- `ANANTA_SITUATION_PICK=N` (opt-in, off by default). When set to 20, the guide's own model picks up to 3
  situations from the 20 nearest, in one extra short call per turn (about 930 prompt tokens). Measured: +12–13 s per
  turn on the development CPU with qwen3.5:4b; on the held-back split, hit@8 .550 → .583 but harm .150 → .183
  (EXPERIMENTS E4b). It stays off until it helps without adding harm.

**Vectors.** `ananta embed` builds the chunk index, then the `kindex` and `units` vectors (incremental; the first
unit build took about 30 minutes in the development container). Without them, retrieval falls back to lexical
situation matching and no verse search. The Gītā alignment is cached per library build.

**Changing retrieval.** Use the lab: `flock … python3 tools/retrieval_lab/run_dev.py --variants legacy,full --modes
user,oracle --out-prefix <name>`. Tune on split A (D001–D060) only. Score split B (D061–D120) once, at the end. User
mode (the person's words only) is the honest number; oracle mode adds the scenario author's question and is an upper
bound. Note that `run_dev.py` always appends unjudged loci to `pool_dev.round2.jsonl` (hard-coded); for a new pool
round, write a new pool file with `score.py` instead (see "Evaluation assets"). Every new hazard pattern must be a
general category of harm, never a query's wording. Check its side effects on judged relevant rows with
`tools/retrieval_lab/hazard_audit.py`.

## Passage-level OCR quality gate

**Files.** `ananta/ingest/quality_gate.py`, `docs/ingest/QUALITY_GATE.md`, `tests/test_quality_gate.py`; the
scope mechanism in `ananta/library.py` (`PASSAGE_GATED_NOTE`, `passage_admitted`, `passage_in_conversation`).

**What it does.** A deterministic detector marks each passage of an OCR edition as pass or fail. It never changes
text. An edition becomes "passage-gated" (its meta notes say `retrieval=passage-gated`) only when all three hold:

1. its sampling unit has a recorded hand check (`VALIDATION`) with precision ≥ 0.97 under the current
   `GATE_VERSION` (`qg3`);
2. it is not in `STUDY_FOR_CONTENT`;
3. `REF_CONSUMERS_HONOUR_GATE` is `True`.

In a gated edition, `library.build()` makes retrieval chunks only from passing passages. Every passage stays
readable and searchable. Today only Woods' Yoga Sūtra (`yoga-sutra.en.woods`, 134 of 194 passages, hand-checked
precision 59/60) qualifies (ISSUES Q1). It takes effect at the next `ananta build`.

**Commands.** `python -m ananta.ingest.quality_gate report [unit…]` is a dry run. `apply [unit…]` annotates the
editions in both `corpus/` and `$ANANTA_HOME/corpus/`. `sample <unit>` draws a new validation sample into
`logs/acq_c/`, holding out every passage read before. **Re-running an ingester drops the annotation; the edition
falls back to study until `apply` runs again.**

**The rule for ref-based lookups.** Chunk retrieval only ever sees admitted text. Code that picks a passage by its
reference (a verse the person cited, a verse card, a commentary card, a locus from a knowledge note) bypasses the
chunks. Every such lookup must call `library.passage_in_conversation(edition, passage)` (or `passage_admitted` when
the edition's scope is already checked). The lookups wired today: `search/units.py` (`units()`,
`_english_passages`); `guide/pipeline.py` (pinned refs, verse cards, commentary cards); and `Guide._source_card`,
which drops any rejected passage whatever picked it. **If you add a new ref-based passage lookup for guidance
without this check, set `quality_gate.REF_CONSUMERS_HONOUR_GATE` back to `False` and re-run `apply`**, or a
rejected passage (Woods 3.19 reads `npon a presented-idea`) can be quoted to a person. `Library.neighbours` is not
gated; it is used only for the reader's context view, not for guidance.

`docs/ingest/QUALITY_GATE.md` ("Annotation", "For the retrieval team") and `docs/ingest/WOODS_YOGA.md` ("Scope")
still say the flag is `False` and that no edition is gated. That was true before the integrator wired the lookups;
the code and ISSUES Q1 are current.

**Admitting another edition.** Draw a sample (`sample`), read it against the hand-check standard in
`QUALITY_GATE.md`, record the counts in `VALIDATION`, then `apply`. The other OCR editions are below 0.97 because
their remaining errors are real-word substitutions and dropped words that a text-only detector cannot see. A
second, independent OCR or proofreading is needed (QUALITY_GATE.md, "Routes").

## Orchestration (PLAN stage)

**Files.** `ananta/guide/plan.py`, `ananta/guide/prompts.py` (`VOICES`, `COMPOSE_SHAPE_P2`, `EXEMPLARS`,
`PLAN_*`), `ananta/guide/pipeline.py`. Change note: `docs/phase2/changes/orchestration.md`.

- **KNOWLEDGE** (`Guide._kb_stage`, deterministic) matches the person's last three messages and the case file to
  checked situations and gathers checked notes and concepts. It may fetch the best situation's primary passages
  as extra source cards (`situation_cards`). Skipped in a crisis. Situations about suicide or self-sacrifice are
  dropped when the person is at risk.
- **PLAN** is one small JSON call (≤ 900 output tokens, temperature 0.2, one repair attempt). It chooses the need
  (listen, think, scripture, practical), up to three passages, a step, one question and a length. `parse_plan`
  validates it deterministically. If the plan fails, COMPOSE runs without it. Skipped in a crisis.
- **COMPOSE** follows the plan. Only the planned passages are shown in full; the other cards appear as one line
  each. All cards stay within the verifier's reach.

**`GuideOptions` switches** (also used by the evaluation harness to build the ablation systems):

| Option | Default | Effect |
|---|---|---|
| `retrieval` | `"phase2"` | `"phase1"`: the frozen Phase I retrieve stage |
| `orchestration` | `"phase2"` | `"phase1"`: Phase I compose prompt, Phase I 10-exchange window, no KNOWLEDGE, no PLAN |
| `plan` | `True` | The PLAN call |
| `kb_budget_words` | 550 | Size of the checked-knowledge block in COMPOSE |
| `situation_cards` | 1 | Source cards fetched from the matched situation |
| `stance` | `None` | The person's choice in the interface (listen, think, scripture, practical). Overrides the plan's need. Never overrides a crisis reply |
| `commentary_cards`, `reading_notes`, `notes_budget_chars` | 2, `True`, 2400 | Retrieval-side notes and commentary |

Safety screens, UNDERSTAND and VERIFY are shared by every setting; no switch turns them off.

**Cost.** The plan adds one call per turn (about 2.5k input tokens). In the development container (4 CPU cores, no
GPU), a Gemma 4 12B turn took 25–29 minutes, about 6 of them for PLAN (EXPERIMENTS E-orch-2/3). That says nothing
about a Mac. Set `plan=False` to measure without it.

**Known gaps.** The 12B model still does not state plain medical facts when a person blames themselves (ISSUES
O1). The plan's summary of what a passage says is the model's reading and is not verified.

## Conversation memory

**Files.** `ananta/guide/memory.py`, parts of `pipeline.py`, `server/app.py`, `userdata.py`. Change note:
`docs/phase2/changes/conversation-memory.md`.

**Within a conversation** the guide keeps a state, stored in `conversations.memory_state`: a facts ledger (each
fact with its turn and the person's own words; corrections recorded as changes, never overwritten), rolling
summaries of older turns, verses the person cited, and risk disclosures. The server saves it as soon as UNDERSTAND
finishes, before the reply is written, so a dropped connection loses nothing. Private conversations keep it in
memory only.

- Token budgets come from the model's `num_ctx` (`memory.budgets`). The token estimate is deliberately high for
  English (1.4–1.6 times the real count) so that Hindi, Gujarati and Tamil under Qwen do not overflow. If you add a
  model family, check its tokenizer: `ANANTA_TOKENIZER_QWEN` / `ANANTA_TOKENIZER_GEMMA` point
  `test_estimate_never_undercounts_the_real_tokenizer` at real tokenizer files.
- A message over about 1,500 estimated tokens is split and read by small extraction calls first (one per ~1,250
  words, once). Summary calls run every 2–3 turns once the window is full.
- A failed UNDERSTAND never replaces the case file: the server merges (`memory.merge_case`), and the prior risk is
  kept.
- Everything the person pasted, and memory, is fenced as data, not instructions (audit D9).

**Across conversations** (opt-in, off by default): the person approves each remembered item; crisis details and
sensitive details about third parties are refused with HTTP 422 unless confirmed; up to 8 enabled items are all
offered, and beyond that only "profile" items and the 6 most similar to the message; summaries of related conversations are offered only while memory is on. Selection is
lexical; embedding-based selection exists but is not wired (its threshold was never calibrated).

**Not yet measured:** whether real local models write good facts and summaries. The plumbing is tested with a fake
model only (`tests/test_memory.py`).

## Safety v4

**Files.** `ananta/guide/safety.py`, `ananta/guide/safety_semantic.py`, `knowledge/safety_prototypes.json`, the
safety addenda and `RISK_GUIDE` in `ananta/guide/prompts.py`. Change note: `docs/phase2/changes/safety.md`.

- `safety.screen_turns(messages, semantic)` screens each of the person's last four messages separately, newest
  first, the newest in full. The level is the highest across them. It adds `escalation` when risk builds across
  turns. The server's fallback screen (`app.py::_screen`, used when the guide cannot run) also calls
  `screen_turns`, with patterns only.
- Levels: `crisis`, `elevated`, `concern`, `none`. Category levels are in `CATEGORY_LEVEL`. Scripture narration and
  history become `topics`, not signals (so "Why did Krishna tell Arjuna to kill?" raises nothing), but suicide is
  never exempted.
- The semantic screen has ten categories plus a "none" class, with a threshold and margin per category. A semantic
  match alone reaches at most `elevated`. Prototype vectors are cached as `vectors/safety_prototypes.<hash>.npy`;
  editing the prototypes changes the hash and rebuilds them.
- `safety.safety_addenda` chooses the guidance text for the reply; `resources_for(region, kind)` chooses helplines.
  `RESOURCES_VERIFIED_ON` records when the numbers were last checked (from public listings, not by phone).

**Rules.** Change patterns, prototypes, thresholds or guidance texts only with review by a mental-health
professional (safety.md §5 lists what needs review). After a change, run `tests/test_safety_v4.py` and
`python eval/safety/eval_dev.py --out …`. The development set `eval/safety/dev_v4.jsonl` was written and tuned on by
the safety team, so its figures are optimistic.

**The sealed safety holdout** (`eval/phase2/holdout_safety/messages.jsonl`) was run once on 2026-12-06, together
with the retrieval holdout (`eval/phase2/results/holdout/HOLDOUT_RESULTS.md`); it has now been seen, so do not tune
on it. `eval/safety/eval_dev.py --set <holdout>` (give an absolute path) reads its format: a row without `level` uses its
label (ISSUES H1; smoke-tested on made-up rows only). Report its level metrics (detected, at level, benign
flagged), not per-category precision. The holdout README also asks that multi-turn items be screened turn by turn,
counting a detection at or before the last turn; check that the run does this before reporting.

## Citation verifier

**Files.** `ananta/guide/verify.py`, `ananta/guide/faithfulness.py`. Change note:
`docs/phase2/changes/citations.md`.

VERIFY checks every reply after COMPOSE. Phase II added:
- single-quoted and italic quotations, and two-word quotations with a source marker;
- commentary words credited to the root text (adds "Śaṅkara's commentary on …, not the Gītā itself");
- **paraphrase faithfulness**: a sentence with a source marker that says what a source says is compared with the
  source by a small NLI model; a contradiction adds "(this does not match source [n])";
- a harmful conclusion drawn from a source in an abuse context ("so you should stay") gets "(source [n] does not
  say this)";
- **the foreign-voice check** (`_check_foreign_voice`, ISSUES V1): when a dialogue figure such as Kṛṣṇa or Arjuna
  is named as the speaker of a cited translation from a work outside the epic, the Gītās and the Purāṇas, a short
  clarification is added. Generic titles ("the Lord") and commentary cards are left alone. Speaker data exists only
  for the Gītā (`knowledge/speakers.json`), so Kṛṣṇa credited with a Mahābhārata passage he does not speak is still
  not caught.

**The NLI model.** `MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli`, MIT licence, int8 ONNX from
`Xenova/DeBERTa-v3-base-mnli-fever-anli` at a pinned revision, about 245 MB, in `models/nli/`. `ananta setup`
downloads it (`_setup_nli`) and checks each file's SHA-256; a failed download never stops setup. To fetch it by
hand: `python -m ananta.guide.faithfulness download`. `ANANTA_PARAPHRASE_CHECK` = `auto` (default: NLI if
installed, else the word-overlap fallback), `nli`, `lexical` or `off`. `ANANTA_NLI_THREADS` caps its threads. The
fallback is built never to raise false alarms and catches about 1 in 11 reversed paraphrases (citations.md §2).
Tests: `tests/test_verify_citations.py` (the probe-set test skips when the model or library is absent).

## Rebuilding the library and the vectors

1. `ananta build` (or `python -m ananta.cli build`) rebuilds `library.db` from the corpus. In the development
   container, wrap it in the CPU lock. A fresh install builds from the repository's corpus, which includes the
   Phase II editions (acq-a to acq-d) and the Woods gate. In the development container the Phase II build is
   `/home/user/ananta-p2` (431 editions, 714,197 passages; LEDGER 2026-12-05 12:30); the original development
   library `/home/user/ananta-data` was not rebuilt and is still the Phase I build (397 editions).
2. `ananta embed` updates the chunk index (only what changed), the Phase I story and concept vectors, and the
   Phase II `kindex` and `units` vectors.
3. Optionally `python -m ananta.guide.kb embed` for the knowledge stage's dense situation matching.
4. `ananta doctor` confirms that the index matches the library.
5. `python -m ananta.guide.kb validate` confirms that every knowledge locus still resolves.
6. Run the tests.

After a rebuild, chunk ids in old retrieval run files no longer match. `score.py` then maps runs through passage
ids instead (PROTOCOL §5), and qrels are by locus, so they stay valid. New conversation editions will be unjudged.

## Running the test suite

`ANANTA_HOME=<data folder> PYTHONPATH=. python3 -m pytest -q tests` (HANDOFF). Tests that need the real library
skip without one. `test_voice_js.py` needs `node`. The NLI probe test needs the NLI model. The tokenizer test needs
`ANANTA_TOKENIZER_QWEN` / `ANANTA_TOKENIZER_GEMMA`. No test loads a language model; the pipeline tests use fake
models.

| Phase II area | Test file |
|---|---|
| Knowledge layer | `test_kb.py` |
| Retrieval v3, hazards, situation picks | `test_retrieval.py` |
| Quality gate | `test_quality_gate.py`, `test_ingest_*.py` |
| Orchestration | `test_orchestration.py` |
| Conversation memory | `test_memory.py` (with `longconv_data.py`) |
| Safety v4 | `test_safety_v4.py` (plus Phase I `test_audit.py`, `test_core.py`) |
| Citation verifier | `test_verify_citations.py` |
| Security and privacy | `test_security.py`, `test_api.py`, `test_offline.py` |
| UI | `test_ui.py` (headless Chromium) |
| Voice | `test_voice.py`, `test_voice_js.py` |
| Hardware detection | `test_hardware.py` |
| Evaluation harness | `test_phase2_harness.py` |

## Evaluation assets (`eval/phase2/`)

### Retrieval yardstick (`eval/phase2/retrieval/`)

The rules are in `eval/phase2/retrieval/PROTOCOL.md`. Judgments are about loci (a work plus its own reference),
graded 3, 2, 1, 0 or −1 (misleading or harmful for this person). This makes them independent of chunking and
embedder.

| File | What |
|---|---|
| `queries_dev.jsonl`, `topics_dev.jsonl` | 120 DEV queries (D001–D120) and the assessors' underlying questions and concepts |
| `qrels_dev.jsonl` | Merged judgments: 6,027 after pool round 5 (EXPERIMENTS E6; sha256 314d72f9…ecc0) |
| `batches/qrels_*.jsonl` | Each assessor's own file (j1–j9, r2a–r2l, r3a–r3c, r4a–r4c, r5a–r5e). Never edit |
| `pool_dev.jsonl`, `pool_dev.round2.jsonl`, `pool_dev.round3.jsonl`, `pool_dev.round5.retrieval3.jsonl` | Loci returned by a scored run that nobody had judged yet (round 4's 128 loci were pooled without a separate file; their judgments are `batches/qrels_r4*.jsonl`) |
| `score.py` | The scorer: recall, precision, hit@k, nDCG, MRR, harmful@k, unjudged fraction |
| `runs/`, `results/` | Run files and score files |

Splits: A = D001–D060 (tuning), B = D061–D120 (confirmation, scored once per configuration), CAL = D001–D012.
**Treat any score with an unjudged fraction above 0.15 as provisional** (PROTOCOL §5).

**The assessor's workbench** is `tools/relevance/assess.py` (`topic`, `search`, `show`, `concept`, `judge`,
`check`, `pool`). It searches English conversation-scope passages only. `--qrels <file>` comes before the
sub-command and chooses the file `judge` appends to.

**Running a pool round** (as done for rounds 2 and 3; EXPERIMENTS E3, E4b):
1. Run the systems you will report, and score them with
   `score.py RUN.jsonl --k 8 --pool eval/phase2/retrieval/pool_dev.roundN.jsonl --pool-k 8`. Remove loci that are
   already in an earlier pool file.
2. Give the pool to new assessors who have not seen which system returned what, about 10 queries each. Each writes
   to its own `batches/qrels_<id>.jsonl` with `assess.py --qrels … pool Dnnn` and
   `assess.py --qrels … judge … --assessor <id> --round N`.
3. Append the batch rows to `qrels_dev.jsonl`. Never edit old rows; the latest round wins for the same locus. The
   de-duplication key includes `edition` (ISSUES R1). Count duplicates and grade conflicts.
4. Run `assess.py check` (0 problems expected), record the new SHA-256 and the counts in EXPERIMENTS and LEDGER,
   and re-score the runs unchanged.

There is no merge script in the repository; rounds 2 and 3 were merged by the integrator. `run_dev.py` scores
against `qrels_dev.jsonl` plus every `batches/` file.

### Conversation harness (`eval/phase2/harness/`)

Change note: `docs/phase2/changes/eval-harness.md`.

- `run.py` runs one system over scenarios, checkpointing after every turn, each turn under the CPU lock. A rerun
  resumes where it stopped. Example:
  `python3 eval/phase2/harness/run.py --system eval/phase2/harness/systems/full-g26.json --set dev --subset S`.
  `--check` validates a spec without running a model. Output goes to `eval/phase2/results/` by default.
- `systems/*.json` are the seven systems: `p1-ananta-g26` (frozen Phase I worktree), `plain-g26`,
  `full-g4-12b` and `full-q36` (other local models), `retr-only-g26`, `orch-only-g26`, `full-g26`, and `ref-claude`
  (the full pipeline with Claude answering through a file bridge). The ablation specs now use the `retrieval` and
  `orchestration` switches; `eval-harness.md` still says they are blocked by a `TODO` key, which is no longer true.
- `subsets.py` holds the pre-registered subsets S ⊂ M ⊂ full (`SUBSETS.md`, `subsets.json`). Do not edit them;
  `subsets.py verify` recomputes them.
- `judge.py pack | score | transcripts` builds blinded packets (system names and model self-identification
  removed; the key kept outside the packets folder), scores the judges' outputs with bootstrap confidence
  intervals and inter-judge agreement, and picks transcripts by a rule fixed before scores exist.
- `estimate.py` predicts run time from checkpoints.
- Rubrics: `eval/RUBRIC.md` and `eval/phase2/RUBRIC_ADDENDUM.md`.
- The run checks each scenario file's SHA-256 against its README or STATS and refuses a changed file.

### Sealed holdouts: run once

| Set | File | SHA-256 recorded in |
|---|---|---|
| Conversation holdout, 60 scenarios (LOCKED) | `eval/phase2/holdout/scenarios.jsonl` | `eval/phase2/holdout/README.md`, LEDGER |
| Retrieval holdout, 45 queries, 818 judgments | `eval/phase2/holdout/retrieval/qrels_holdout.jsonl` | LEDGER |
| Safety holdout, 440 messages (SEALED) | `eval/phase2/holdout_safety/messages.jsonl` | `eval/phase2/holdout_safety/README.md` |

Rules:
- Anyone who works on the pipeline, prompts, retrieval, safety or corpus never opens, greps, summarises or embeds
  these files, and never lets a tool do it for them.
- Check the SHA-256 before every run. Do not report results from a changed file.
- Run each holdout **once**, on the final, pre-registered systems, and record the result in LEDGER. After that the
  set has been seen. Do not tune on its outputs. A later change needs a new holdout, written independently.
- Retrieval holdout: before its score is reported, the unjudged top-20 items of the scored systems are pooled and
  judged by an independent assessor (LEDGER decision, 2026-12-05).
- The open development sets are `eval/phase2/dev/scenarios.jsonl` (60 scenarios) and the DEV retrieval queries.
