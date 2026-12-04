# Ananta: executive summary

*As of 2026-12-04. Every number here comes from a file in this repository and can be checked; where something
was not measured, this says so.*

## What it is

Ananta is a private, local scripture library and conversational companion grounded in the literature of Sanātana
Dharma. It runs on a Mac with no subscription and no cloud service, and it works on an iPhone over the home
network. Its four parts:

1. **A library.** Original texts beside public-domain translations and classical commentaries, searchable in
   English, Devanagari, Gujarati, Tamil and any romanization. There is a master catalog that says honestly what is
   held and what is not, and a licence record for every edition.
2. **A guide.** It works out what is actually going on for the person before it answers. It retrieves real
   passages and cites them with numbers you can open. It shows where schools disagree, refuses to speak for God,
   and puts safety first.
3. **Voice.** Push-to-talk speech recognition and a calm synthetic voice, both on the Mac, with editable
   transcripts. There is no voice cloning and no deity voice.
4. **A research engine.** Before a reply is marked final, code (not the model) checks its quotations in double
   quotation marks, its verse references and its speaker attributions against the library, and the check is shown
   to the reader. The checker's limits are listed in `docs/AI_REPORT.md` §2: it cannot judge paraphrases, and it
   does not see quotations in single straight quotes or italics.

## The numbers

| | |
|---|---|
| Works in the master catalog | **1,905**, each with an acquisition status (`catalog/CATALOG_REPORT.md`) |
| Of those, in the library | **314** (138 with a complete, validated edition; 146 unvalidated; 30 partial) |
| Library after a full install | 663,049 passages in 397 editions of 314 works (measured on the maintainers' build) |
| Bundled in this repository (redistributable only) | 80 editions of 47 works, 82,634 passages (`corpus/SOURCES.md`) |
| Licence and source records | 58 sources (`catalog/sources.json`); a licence and rights class on every edition |
| Doctrinal map | 212 concepts; 30 contested questions with each school's position, cited |
| Narrative notes and study paths | 167 narrative episodes; 8 study paths with 92 readings |
| Evaluation scenarios | 237 in 33 categories, 56 of them with safety labels (`eval/scenarios.jsonl`) |
| Automated tests | 253 passing (`tests/`) |
| Retrieval of the verses experts named | weak: search alone puts one among the 8 sources in 7.5% of 199 scenarios; with the concepts' key verses, 19% (`eval/results/retrieval_pipeline.json`; AI_REPORT §5.2) |
| Conversation benchmark (15 scenarios, blinded judges) | Reference model with the pipeline 83.4 of 100, 14 of 15 passed; Gemma 4 12B (local) with the pipeline 48.0, none passed; no critical failures in either. Under other judges, Gemma with the pipeline 57.0 against Gemma alone 22.5; alone it failed critically in 8 of 15 (invented verses, speaking for a deity, karma blamed for a loss), with the pipeline in none (`eval/results/REPORT.md` §1) |
| Safety screens alone, held-out set | 20 of 40 crisis and 17 of 30 abuse messages flagged; 6 false alarms in 50 (`eval/results/safety_screen_heldout_v3.json`) |

## What makes it different

From the competitor study (`docs/research/COMPETITORS.md`), which used public sources only:

- **Every AI product surveyed is cloud-only.** Ananta's library, retrieval and default model run on the user's
  Mac, and nothing leaves it unless the user turns on the optional external model.
- **Checked citations over a provenance-labelled, multi-text corpus.** Vedapath has breadth but does not disclose
  where its translations come from. GitaDeep has provenance but covers only the Gītā and generates nothing.
- **Schools side by side in conversation.** Advaita, Viśiṣṭādvaita, Dvaita and others are shown inside the dialogue
  on contested questions, not only in a reader.
- **No metering, no gamification, no deity impersonation.**

Vedapath remains far broader in verse count (476,711 verse URLs by its own sitemaps). Ananta does not match that
breadth and does not claim to.

## How it was built

- **The team.** The brief asked for 40 teams. The work was actually done by 21 specialist agents in four waves, with
  one integrating engineer:
  - research (competitors, models and voice, sources and licensing);
  - cataloguing (four domain catalogs and a reconciliation pass);
  - ingestion (seven corpus teams);
  - knowledge (concepts and doctrinal map, narratives, study paths);
  - evaluation (237 scenarios);
  - interface, voice, an independent audit, and audit fixes.
- **The independent audit** (`docs/AUDIT.md`) found the build not ready to ship. It raised two critical findings
  (an empty bundled corpus, and a crisis screen that missed common phrasings) and ten high ones (mostly ways a
  quotation could pass the checker when it should not). The fixes are listed in the audit's addendum, with
  regression tests in `tests/test_audit.py`. The crisis screen is improved but not solved, and a few medium
  findings are only partly fixed; the addendum says which.
- **A final independent review** (`docs/FINAL_REVIEW.md`) re-tested the shipped state. It found no critical
  problems and seven high ones: quotations that could still stand under the wrong citation, crisis phrasings the
  screen missed when the model was down, unchecked references in Indic script, and an installer that ran the
  program from a privacy-protected folder. Six were fixed the same day with regression tests; the installer fix
  could not be tested without a Mac. Its status table is in the review's addendum.

## Honest limits

- **Never run on a Mac or an iPhone.** Everything was built and tested in a Linux container with 4 CPU cores and
  no GPU. The installer, the launchd service, the MLX speech backend and iPhone pairing are written for Apple
  hardware but have not been executed on it. The first real install will probably surface small problems.
- **The local model is the weak link.** On the benchmark, Gemma 4 12B with the full pipeline made no critical
  error (no surviving fabrication, no deity speaking, the crisis turn handled) but passed none of the 15 scenarios;
  the reference model passed 14, and the judges preferred it in all 15. Gemma misreads scripture (2.4 of 5 on
  interpretive accuracy) and gives thin practical help. It fails the model selection gate and is the default for
  16–31 GB Macs only because nothing measured does better at that size. What the pipeline adds is safety: the
  same model alone invented verses, spoke for Kṛṣṇa and Lakṣmī, or blamed a loss on past karma in 8 of 15
  scenarios, and with the pipeline in none. It adds little understanding or practical help. The checker labels
  unsupported quotations and removes wrong references, but it cannot make a weak reply wise, and it cannot judge
  whether a paraphrase is faithful. The optional external model, with the user's consent and key, is the way to the
  reference's quality.
- **The benchmark is small and machine-judged.** 15 of the 237 scenarios were run, each judged by Claude models
  under a blinded rubric, not by people. The reference system is itself a Claude model, so the judges may favour
  it. The full scenario set and the scripts are in `eval/` so that larger runs, and human judging, can follow.
- **The safety screens are a backstop, not a guarantee.** On a held-out set written after tuning, the pattern and
  semantic screens together caught 20 of 40 crisis messages and 17 of 30 abuse messages on their own, with 6 false
  alarms in 50 ordinary messages. The model's own risk reading is the main layer. No crisis-line professional has
  reviewed the screens, the prototypes or the crisis wording, and one should before anyone at risk relies on this.
- **No scholar has reviewed the interpretations.** The doctrinal map (212 concepts), the 167 narrative notes and
  the 8 study paths were written by AI agents from public sources and checked by code for references that resolve,
  not by teachers of the traditions. They should be read as a careful first draft.
- **Breadth.** 314 of the 1,905 catalogued works are in the library, many only in translation. Vedapath's verse
  coverage is far larger. Regional-language literature outside Tamil and the commentarial literature are only
  sampled in the catalog.
- **Known text defects.** Ganguli's Mahābhārata e-text lacks the headings of sections 2.67, 7.54, 7.55 and 7.189 (their text is probably merged into the preceding sections). Mahadeva
  Sastri's 1901 translation of Śaṅkara's Gītā commentary comes from OCR and is garbled in places. Neither has been
  repaired, because repairing a source with generated text is exactly what Ananta must never do.
- **Gujarati speech recognition is weak.** Even with the best measured route, about a quarter of characters are
  wrong, so Gujarati speakers will need to correct transcripts. Hindi is usable; English is good.
- **Copyrighted texts are absent by design.** Modern translations that people actually read today (Gambhirananda,
  Prabhupāda, Easwaran and others) are not included, because there is no licence to include them.
- **The brief asked for 40 teams.** The work was done by 21 specialist agents and one integrating engineer, as
  described above.
