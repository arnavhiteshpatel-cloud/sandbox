# Maintenance and troubleshooting

The installer copies the program to `~/Library/Application Support/Ananta/app` and runs it from there. All commands
below run from that folder (`cd ~/Library/Application\ Support/Ananta/app`). Each one starts with
`.venv/bin/python -m ananta.cli`, which is written as `ananta …` below.

## First aid: `ananta doctor`

This command checks every part of the app and tells you what to do for any failure:

- the data folder
- the corpus
- the library database
- the meaning-search index, and whether it matches the library
- that Ollama is running and the model is downloaded
- the voice modules
- the iPhone certificate
- the login service

## Common problems

| Symptom | Cause and fix |
|---|---|
| The browser can't connect to 127.0.0.1:8765 | Check the service with `ananta service status`. To restart it, run `ananta service install`. The log is at `~/Library/Application Support/Ananta/logs/server.log`. |
| "The language model is not available" | Ollama isn't running. Open the Ollama app, or check that `curl localhost:11434/api/version` responds. If the model is missing, run `ananta model pull`. |
| Replies are very slow | The model is too large for this Mac, or something else is using the memory. Choose a smaller model in Settings or run `ananta model use <tag>`. The tiers are listed in `config/model_tiers.json`. On 8 GB Macs, close other heavy apps. |
| Search by meaning finds nothing; word search works | The index is missing or stale (doctor reports it). Run `ananta embed`. It only embeds what changed. |
| The iPhone shows "not paired" | Open the pairing link or QR from the Mac again. Each pairing link sets a cookie on that phone only. |
| No microphone on iPhone | The page must be the **https** address, and the certificate must be trusted under Settings › General › About › Certificate Trust Settings. |
| The iPhone can't reach the Mac | Both must be on the same Wi-Fi, and the Mac must be awake. Allow "python" in macOS Firewall if asked. The Mac's address can change; run `ananta cert` after a network change (serve also does this automatically). |
| Voice says it is unavailable | Run `ananta voice-setup` while online, then read the messages. Text conversation still works. |

## Updating

Download and unzip the new version anywhere, and run its **Install Ananta.command**. It copies the new program
over the installed one (keeping its Python environment). It is safe to re-run: it updates the libraries, copies any new texts, and rebuilds the library and
meaning-search index only when something changed. Your conversations and settings live in
`~/Library/Application Support/Ananta/user/` and are never touched by updates.

## Adding texts

1. Write or run an ingester (`ananta/ingest/*.py`; the format is in `docs/DATA_SPEC.md`).
   - Each edition needs provenance, a licence and a rights class.
   - Never generate or "repair" scripture text with an AI model.
2. Run `python -m ananta.validate`. It checks structure against canonical outlines where these are known.
3. Run `ananta build`, which takes about a minute, then `ananta embed`, which is incremental.
4. If the text should be quoted in conversations, check that its edition's `retrieval` scope is
   `conversation`. Translations and commentaries in English get it by default.
5. Add or update the work in `catalog/works/*.jsonl`, so the catalog shows it as acquired.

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
- `ananta cert` prints the certificate authority's SHA-256 fingerprint. Before trusting the certificate on the
  iPhone, compare it with the fingerprint shown there (Settings › General › VPN & Device Management › the Ananta
  profile › More Details).

## Backups and privacy

- **Export.** Settings › Privacy › Export saves all conversations, memory, notes, bookmarks and journal entries as
  JSON.
- **Erase.** Settings › Privacy › Erase everything removes all personal data. It requires typing ERASE.
- **What is private.** Private sessions are never written to disk. Memory is off unless you turn it on.
- **Backups.** Time Machine backs up `~/Library/Application Support/Ananta/user/` like any other folder. Exclude
  it if you prefer.

## Knowledge files

The guide's curated notes live in `knowledge/`. They are hand-written and every source in them is checked against
the library, so edit them by hand and keep that check.

- **`doctrinal_map.json`** holds where the schools differ on a question. A note is shown only when one of the
  question's `triggers` appears in the person's own words. Triggers are whole words or phrases, not prefixes; a
  trailing `*` matches any ending (`reincarnat*`). Longer phrases and repeated matches win ties. Do not add a
  trigger that is common in ordinary speech: "honest" once matched "honestly" in unrelated questions.
- **`narratives.jsonl`** holds the stories. A story is offered only if it is close in meaning and shares at least
  two specific themes with the person's situation. Broad themes such as family, duty-conflict or compassion do not
  count (`_GENERIC_THEMES` in `ananta/guide/knowledge.py`). A story with `content_cautions`, or with the themes
  death or self-sacrifice, is never offered to someone at risk.
- **`concepts.jsonl`** holds the concepts. `key_loci` lists a concept's key verses. The guide shows one as a source
  only if its work and the English translation share a numbering (`_locus_card` in `ananta/guide/pipeline.py`).
  Other loci are skipped without a warning, so check that a new locus appears.
- After editing, run `ananta embed` to update the story and concept vectors. It re-embeds only the entries whose
  text changed. Then run `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_audit.py` and
  `python eval/retrieval/eval_pipeline_retrieval.py` to see whether the notes still match the scenarios they
  should, and no others.

## Tests and evaluation

- **Tests.** `PYTHONPATH=. .venv/bin/python -m pytest -q tests` runs the regression tests:
  - text folding, the safety screen, reference resolution, the citation verifier and speaker attribution;
  - the API, including Host/Origin checks, consent, pairing, export and delete;
  - the independent audit's tests (`tests/test_audit.py`).
- **Safety screen.** `python eval/safety/eval_screen.py` compares the screen with the scenario authors' labels.
  `--heldout` scores the pattern screen alone on the held-out set; `python eval/safety/eval_heldout.py --out …`
  scores the pattern and semantic screens, alone and combined. Change the screens only with a professional's
  review, and measure again on fresh held-out messages: once a set has been used to tune, it is no longer
  held out.
- **Retrieval evaluation.** Run `python eval/retrieval/eval_retrieval.py`.
- **Conversation benchmark.** Run `python eval/bench/run_bench.py --system <label> --model <ollama tag> --ids …`,
  then judge it with the rubric in `eval/RUBRIC.md`. `eval/bench/judge_packets.py` builds blinded packets and
  scores them.

## Known data issues

These are known and left unrepaired, because a source must never be "fixed" with generated text. Fix them only
from a better scan or transcription, and record the change in the edition's `meta.json`.

- **Ganguli's Mahābhārata** (`mahabharata.en.ganguli`) has no sections numbered 2.67, 7.54, 7.55 or 7.189. The
  headings are missing from the Project Gutenberg e-text itself; their text is probably merged into the preceding
  section (2.66, 7.53, 7.188), which is flagged in `extra.quality`. A reference to one of these numbers is
  reported as "not found" by the checker. See `logs/gutenberg_epics_report.json` from a build for all numbering
  notes.
- **Mahadeva Sastri's 1901 translation of Śaṅkara's Gītā commentary** comes from Internet Archive OCR. Some
  passages are garbled: broken words, running heads in the text, and Sanskrit in mangled transliteration. A
  quotation from a garbled passage can fail the checker even when the model copied it faithfully.
- **Two ids for the Rāmāyaṇa.** Narrative notes use `valmiki-ramayana`; the corpus uses `ramayana-valmiki`.
  `catalog/crosswalk.json` maps them, so nothing visible breaks, but new data should use `ramayana-valmiki`.
- **Verse numbering differs between editions** (for example Ganguli's sectioning against the critical edition).
  The reader aligns editions only where they share a reference system; see `docs/DATA_SPEC.md`.

## Where things are

| Path | What |
|---|---|
| `~/Library/Application Support/Ananta/corpus/` | Texts: one `.jsonl.gz` and one `.meta.json` per edition |
| `…/library.db` | Search database, rebuilt by `ananta build` |
| `…/vectors/` | Meaning-search index |
| `…/user/user.db` | Your private data |
| `…/models/` | Embedding, reranker and speech models |
| `…/tls/` | iPhone certificate authority and server certificate (`ca.key` never leaves the Mac) |
| `…/logs/` | Server and install logs |
| `~/Library/LaunchAgents/org.ananta.server.plist` | Login service |

**Uninstall:** double-click `Uninstall Ananta.command`. It asks before deleting your data.
