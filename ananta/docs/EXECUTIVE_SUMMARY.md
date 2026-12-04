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
4. **A research engine.** Every quotation and verse reference in a reply is checked by code against the library
   before the reply is marked final, and the check is shown to the reader.

## The numbers

⟨FILLED IN BELOW ONCE THE FINAL BUILD AND BENCHMARK COMPLETE⟩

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
  quotation could pass the checker when it should not). All have been fixed and are covered by regression tests in
  `tests/test_audit.py`. The fixes are listed in the audit's addendum.

## Honest limits

⟨FILLED IN BELOW⟩
