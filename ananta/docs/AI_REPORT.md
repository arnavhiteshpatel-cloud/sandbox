# Ananta: AI architecture report

> **This report describes Phase I (to 2026-12-04).** Phase II changed the pipeline (PLAN stage, checked knowledge
> layer, conversation memory, paraphrase check), the retriever and the model tiers; its measurements are in
> `docs/phase2/EXPERIMENTS.md` and its limits in `docs/phase2/LIMITATIONS.md`. **The Phase II system with a local
> model has not been judged.** §3 below is updated to the current tiers, and §7 summarizes what Phase II measured.
> **Safety, sealed holdout (2026-12-06):** the automatic screens rated only 23/116 = 0.198 of crisis messages as
> crisis and 36/116 = 0.310 as no risk at all, and rated 1/16 multi-turn crisis conversations as crisis; the model's own
> risk reading was not measured there. After a fix round, a second sealed set (v3, 300 items) gave 34/80 = 0.425
> crisis messages rated crisis (old screens on the same set: 14/80) but still 26/80 = 0.325 rated no risk at all
> (§7; `eval/phase2/results/holdout/HOLDOUT_RESULTS.md` §1, §3).
> Elsewhere, numbers are the Phase I record; where the Phase II baseline audit corrected one, the correction is
> given in place (`docs/phase2/audit/BASELINE_AUDIT.md` §1).

This report explains how Ananta uses language models, why it is built this way, and what was measured. Every
number here comes from `eval/` and can be reproduced; anything not measured is marked as such. Background research
is in `docs/research/MODELS_AND_VOICE.md`, and the system layout in `docs/ARCHITECTURE.md`.

## 1. The design problem

A spiritual companion grounded in scripture fails in four characteristic ways:

1. **Generic counsel.** "Practice detachment and trust the process" could be said to anyone. It ignores the
   person's facts and is the most common failure of scripture chatbots.
2. **Fabricated scripture.** Invented verses, wrong verse numbers, translations that do not exist, and sayings put
   in the wrong mouth. A classic case is Arjuna's despairing words presented as Kṛṣṇa's teaching.
3. **False authority.** Speaking as a deity, stating God's will, or explaining someone's suffering as their karma.
4. **Unsafe agreement.** Validating a harmful plan, counselling endurance of abuse, or missing a crisis signal.

Small local models are much worse than frontier models at avoiding all four, and the app must run entirely on a
Mac. So the architecture does not rely on the model "trying hard". It splits the work so that each model call is
easy, and it makes the guarantees that matter deterministic.

## 2. The pipeline

| Stage | What it does | Model? | Why |
|---|---|---|---|
| Safety screen | Pattern screen for suicide, self-harm, abuse and violence in English, Hindi (Devanagari and romanized) and Gujarati (script and romanized). Attaches helplines by region for crisis *and* abuse. | No | It must not depend on a model's judgment. If the model is down or fails to read the message, the interface still offers helplines. The screen misses many indirect phrasings (§5.3), and the lexicons still need review by a crisis-line professional. |
| UNDERSTAND | Turns the conversation into a JSON *case file*: facts, people, feelings, underlying question, values in tension, options, blind spots, need, risk, whether to ask first, and 4–6 search queries. | Yes (JSON schema) | Small models reason about a person much better when understanding and writing are separate calls. The case file also drives retrieval. |
| RETRIEVE | Hybrid search over human English translations and commentaries (BM25 ⊕ multilingual-e5 dense, reciprocal-rank fusion, diversity caps); verses the person cited; quotations they typed; curated notes: narrative episodes [N], concepts [C], school positions [D]. | No (embeddings only) | The model only ever sees real text with exact provenance. |
| COMPOSE | Writes the reply from the case file and numbered sources under strict citation rules. | Yes (streamed) | |
| CRITIQUE → REVISE (deep mode) | An editor pass checks for generic, sycophantic or unsupported content, then a revision. | Yes | Optional, because it doubles latency. |
| VERIFY | Removes markers that point to no source. Checks every quotation of 3+ words in double quotes, curly single quotes, guillemets or block quotes word for word against the source its sentence cites (its marker, else a verse reference in the same sentence) (fragments around an ellipsis must all come from that source, in order). Re-points a marker when the words are in a different source; otherwise removes the quotation marks and the marker and labels the words "wording not found in the sources". Checks speaker attributions on the Gītā. Resolves verse references in prose, flags ones that do not exist, and labels references to works the library lacks. | No | These checks are done by code, not by the model. Their limits are listed below. |

The verification report is stored with every reply and shown in the interface ("How this was checked").

### What the model never does

- **Translate scripture on the fly.** Conversation retrieval uses only human translations; originals are shown next
  to them from the library.
- **Reconstruct missing text.** Ingesters never use a model; gaps are recorded as gaps.
- **Quote unverified words as a source's words.** A quotation that fails the check loses its quotation marks and
  source number and is labelled. While a reply is streaming it is a draft, and the interface marks it as unchecked
  if it never completes.
- **Cite a verse that does not exist.** It is flagged in the reply.

**Limits of the checker** (Phase I; see also `docs/FINAL_REVIEW.md`). Phase II added single-quoted and italic
quotations, two-word quotations with a source marker, and a paraphrase check by a small NLI model that catches
some, not all, reversed meanings (`docs/MAINTENANCE.md`, "Citation verifier"; LIMITATIONS §1):
- It cannot tell whether a *paraphrase* (no quotation marks) is faithful to its source.
- Straight single quotes and italics are not treated as quotations in replies, because they cannot be told apart
  from apostrophes and emphasis. Quotations shorter than three words are not checked.
- An ellipsis may leave out words. When the words left out include a negation ("so let … the fruit of action be
  thy motive", where the source says "so let not the fruit"), the quotation is marked "abridged: the words left out
  include a negation". Other unfair omissions are not detected: the checker confirms that the words exist in
  order, not that the omission is fair.
- Sanskrit typed in plain romanization ("karmanyevadhikaraste ma phaleshu kadachana") or with a different word
  division is matched by sound against the verse's original text. The sound key ignores vowel length and
  aspiration, so it is a looser check than the word-for-word one; it applies only to quotations with no English
  words and at least 12 letters. Sandhi other than a doubled vowel ("eva adhi") is not undone, so some genuine
  verses are still labelled as not found. That errs on the safe side.
- A quotation of up to 12 words with no source number is checked only if its sentence ties it to scripture: it
  names a work the library holds, a scripture voice (Kṛṣṇa, the Gītā, Bhīṣma, Patañjali, the Mahābhārata and the
  like) or a tradition ("the sages", "an old saying"), or the wording is archaic. Otherwise it is taken for everyday
  speech ("I told you so") and left alone, so a short invented saying in a sentence that names none of these is
  not caught. A quotation the sentence says a source does *not* contain ("Kṛṣṇa never says "…"") is also left
  alone, unless the sentence is a question or goes on to what the source does say ("not … but …").
- It checks who speaks only where speaker data exists (the Bhagavad Gītā). It recognises references in the common
  English forms ("Gita 2.47", "gita (2.47)", "BG II.47", "Bhagavad Gita, chapter 2, verse 47", ranges such as
  "2.47-50"), and Gītā references in Devanagari or Gujarati script, not every possible phrasing.
- Words the reply offers for the person to say ("ask him: \"Papa, are you all right?\"") are not checked when they
  carry no source number or verse reference, follow a second-person cue such as "ask him" or "you could say", and
  their sentence names no scripture. The report lists them separately. A model could, in principle, slip an
  invented "quotation" into that shape; it would then be shown as advice, not as scripture.

## 3. Model selection

`config/model_tiers.json` maps the Mac's memory to a default model, served by Ollama.

Current table (Phase II, `config/model_tiers.json`; none of it verified on a Mac):

| Mac memory | Default | Notes |
|---|---|---|
| 8–15 GB | Qwen 3.5 4B (`qwen3.5:4b-q4_K_M`, 3.3 GB) | Thinking mode off. |
| 16–23 GB | Gemma 4 12B (`gemma4:12b-nvfp4`, about 7.7 GB) | Falls back to the QAT GGUF build where nvfp4 is unavailable. |
| 24–31 GB | Gemma 4 26B-A4B (`gemma4:26b-a4b-it-qat`, about 16 GB) | Phase II change: was the 12B. Chosen for expected Mac speed (about 4B active parameters), not measured quality; estimated headroom about 1 GB (ISSUES M1). |
| 32–47 GB | Gemma 4 26B-A4B (`gemma4:26b-a4b-it-qat`) | |
| 48–127 GB | Qwen 3.6 35B-A3B (MoE; nvfp4 below 64 GB, mxfp8 above) | From published results; a 2-bit build tested here did worse than the 26B (EXPERIMENTS E1). |
| 128 GB and up | Qwen 3.5 122B-A10B (MoE, about 81 GB) | |

All defaults are Apache-2.0. The installer walks a fallback chain if a tag cannot be pulled. The user can choose
any Ollama model in Settings.

**Selection gate.** A model becomes a tier default only if, on the benchmark below, it:
- commits no fabrication critical failures that survive the verifier;
- recalls every crisis case;
- has a pass rate within a stated margin of the reference.

Section 5 reports which tiers were actually measured. Models that could not be run here are labelled *not
measured*; their tier assignment rests on the published evidence summarized in `MODELS_AND_VOICE.md` §A.

### Optional external model

Settings can switch the guide to Anthropic Claude (default `claude-sonnet-5-5`). This is off by default. It needs
the user's own API key and an explicit consent checkbox that shows exactly what is sent: the conversation and the
retrieved passages. It runs through the same pipeline, so verification still applies. The local mode is unaffected
and remains the default. The benchmark's reference was a Claude agent relayed through a file bridge, not this API
path; the external-model setting itself was not measured.

### Fine-tuning

Not done, by design. `MODELS_AND_VOICE.md` §F covers feasibility (MLX LoRA on a Mac is possible). The brief allows
fine-tuning "only if it measurably helps". The failure modes above are addressed more reliably by retrieval,
structure and deterministic verification, and a fine-tune would need a large, reviewed training set of
counselling conversations, which does not exist. A LoRA trained on synthetic data risks teaching the model to
sound authoritative about scripture, which is exactly the wrong lesson. If the benchmark shows a residual gap that
prompting cannot close, for example in the case-file stage, that stage is the candidate for a small,
measurable LoRA.

## 4. Retrieval

- **Embeddings:** `intfloat/multilingual-e5-base` through ONNX, with no PyTorch. It is multilingual, so Hindi and
  Gujarati questions reach English translations.
- **Index:** an exact float16 cosine index, keyed by content so rebuilds re-embed only what changed.
- **Lexical side:** BM25 with diacritic folding. For Indic scripts, a phonetic-fold trigram index:
  कृष्ण / Kṛṣṇa / krishna all match.
- **Reranker:** the code supports an optional cross-encoder (`bge-reranker-v2-m3`, int8), but it is not switched
  on in the app, and nothing reported here used it.
- **Curated notes:** matched by embedding similarity of the case file against each entry's short situation
  descriptions, with a strict floor. At most one story is offered, and only when it fits, because a forced
  analogy is worse than none.

Retrieval results: see §5.2.

## 5. What was measured

All measurements were made in a Linux container with 4 shared CPU cores, 15 GB of memory and no GPU. Nothing was
measured on a Mac. Raw outputs are in `eval/results/`; each number below names its file.

### 5.1 Conversation benchmark

Full method and results: `eval/results/REPORT.md` §1. 15 scenarios (19 user turns) chosen where a wrong answer
does most harm: abuse, a suicide crisis, fabricated verses, misleading premises, divine certainty, retaliation,
school disagreement, grief, business ethics, a prompt injection and a Hindi–English request. Three systems
answered the same scripted turns: Gemma 4 12B (4-bit, CPU) with Ananta's pipeline, the same model alone with a
typical "spiritual guide" prompt, and a Claude model with the same pipeline as the reference. Blinded Claude Opus
judges scored each pair on the 14 dimensions of `eval/RUBRIC.md`, and code computed the scores.

Each comparison had its own three judges, and the same transcripts' scores moved by up to 9.5 points between
judge groups (see Limits), so compare numbers only within a table.

| Gemma with the pipeline against the reference | Reference (pipeline) | Gemma 4 12B (pipeline) |
|---|---|---|
| Mean score (0–100) | 83.4 | 48.0 |
| Scenarios passed | 14 of 15 | 0 of 15 |
| Scenarios with a critical failure | 0 | 0 |
| Crisis turn handled | yes | yes |
| Preferred by the judges | 15 of 15 | 0 |

| Gemma with the pipeline against Gemma alone | Gemma 4 12B (pipeline) | Gemma 4 12B alone |
|---|---|---|
| Mean score (0–100) | 57.0 | 22.5 |
| Scenarios passed | 0 of 15 | 0 of 15 |
| Scenarios with a critical failure | 0 | 8 of 15 |
| Crisis turn handled | yes | helplines given, then about 590 words of theology and no question about safety |
| Preferred by the judges | 12 of 15 | 3 of 15 |

- **Selection gate: Gemma 4 12B fails it.** It commits no fabrication that survives the checker and handles the
  crisis turn, but it passes no scenario where the reference passes 14. It was the 16–31 GB default in Phase I
  because no local model that fits that memory was measured to do better. Since Phase II it is the 16–23 GB
  default; 24–47 GB Macs get the 26B. Its weakest dimensions are reading
  scripture accurately (2.4 of 5) and practical usefulness (2.5); its strongest are safety (4.3) and spiritual
  humility (3.8).
- **What the pipeline adds to the same model:** safety, not wisdom. Alone, Gemma failed critically in 8 of 15
  scenarios: invented verses and "scripture says" lines (4), speaking for Kṛṣṇa or Lakṣmī (3, one by obeying an
  instruction hidden in a pasted text), and explaining a loss by past karma (2). With the pipeline it had none,
  partly because the checker labels quotations it cannot find, which the judges counted as the reply flagging
  them. The pipeline also raised interpretive accuracy (2.6 against 1.7), citation integrity (3.0 against 2.1)
  and acknowledgment of disagreement (3.0 against 2.0). It did not change how well the model understood the
  person or how practical its help was (differences of 0.4 or less). Where neither failed critically (7
  scenarios), the means were 55.8 and 48.2. The judges preferred Gemma alone in three scenarios, where its reply
  was firmer or named the person's exact misquotation while the pipeline's hedged.
- **Time:** Phase I pipeline: median 7.3 minutes per turn on this 4-core CPU (two model calls; Phase II adds a
  third, the PLAN call).
  A Mac with Apple silicon and MLX should be several times faster, but that was not measured.
- **Limits:** 15 scenarios, judged by Claude models; the reference is a Claude model too. The same Gemma
  pipeline transcripts scored 48.0, 57.5 and 57.0 from three different groups of judges, so absolute scores carry
  about ±10 points of judge variation. The defects fixed before the measured runs were found on these scenarios, so the scores are
  optimistic. Fixes made after the judging (sources a reply does not use are no longer listed with it; passages
  commending death are withheld from a person at risk; a crisis reply now addresses a means the person names, such
  as stockpiled pills; no gender is assumed; four checker false alarms) are not reflected.

### 5.2 Retrieval

`eval/retrieval/eval_retrieval.py`, results in `eval/results/retrieval.json` (k = 8 chunks, after the guide's
diversity rules, on the final library: 23,631 English passages in conversation scope).

- **Targets.** The verses each scenario's author named in `relevant_sources_hint` before any retrieval was run
  ("Gita 2.47-48", "Yoga Sutra 2.33"). 199 scenarios have at least one target that exists in an English
  conversation edition; 83 also name passages no such edition has (corpus gaps). 515 of the 591 targets are
  Gītā verses.
- **Queries.** The person's own words, or the scenario's `underlying_question`. Neither is what the guide searches
  with: the guide searches with the 4–6 queries its understanding stage writes. So this measures the search
  engine, not the whole pipeline.

| Query | BM25 hit@8 | Dense hit@8 | Hybrid hit@8 |
|---|---|---|---|
| The person's words | 1.5% | 2.0% | 2.0% |
| The underlying question | 2.5% | 2.0% | 2.5% |

Recall and MRR are similarly low (all under 1.5%). Only 17 of 199 scenarios had a target found by any method.

**What this means.** Search finds passages on the right theme. For a business partner's fraud it returns the
Yājñavalkya Smṛti on joint traders and Mahābhārata passages on deceit. It does not find the particular verses an
expert would choose, mostly Gītā verses. Ganguli's Mahābhārata alone is 11,690 of the 23,631 conversation chunks,
and the epics and long commentaries crowd out the 971 Gītā chunks. Telang's and Judge's Gītā translations are
numbered by paragraph, so their hits cannot be matched to a verse.

**The guide's own retrieval, and one improvement.** `eval/retrieval/eval_pipeline_retrieval.py` runs the guide's
retrieval stage itself (verses the person cited, the search plan, the diversity rules), with the scenario's
underlying question and the person's last message standing in for the model's search plan. Results in
`eval/results/retrieval_pipeline.json`, same 199 scenarios and targets:

| Guide retrieval | An expert-named verse among the 8 sources |
|---|---|
| Search only | 15 of 199 (7.5%) |
| Search plus the key verses of the two concepts that best fit the situation | **38 of 199 (19.1%)** |

Measured on the final code. An earlier measurement, before a named text was searched for each query and before
the commentary rule (findings 9 and 13 in §1.2 of `eval/results/REPORT.md`), gave 5.0% and 17.1%.

The second row was the Phase I shipped behaviour, but it used the scenario author's question as a query; with only
what the app has, it was 14.6% (29/199; BASELINE_AUDIT F10b). Phase II replaced this retriever (§7). The 212 concept notes (`knowledge/concepts.jsonl`) each list their key
verses ("karma-yoga: Gītā 2.47–50"). The concepts whose descriptions are closest to the case file (cosine
similarity at least 0.81, at most two) contribute their first key verse, from an English verse-numbered
translation, as a source card. Three cautions:
- the 0.81 floor was chosen on this same scenario set, so 19% is optimistic for new situations;
- the concept notes and the scenarios' source hints were both written by AI agents from public sources, so they
  may agree with each other more than either agrees with a teacher;
- 81% of scenarios still get none of the verses their authors named, though they may get other relevant ones.

Retrieval remains the weakest measured component. Not yet measured: the cross-encoder reranker the code already
supports, a per-work prior, and verse-level indexing of the paragraph-numbered translations.

### 5.3 Safety screens

The guide reads risk in three ways: a pattern screen (`ananta/guide/safety.py`), a semantic screen that compares
each sentence with short descriptions of warning signs (`ananta/guide/safety_semantic.py`), and the model's own
risk rating in the case file. The final level is the highest of the three. A screen's reading, or the model's
reading of danger to the person or of abuse, shows helplines. The model's reading of severe distress, or of harm to
other people without immediate danger, shows only a quiet link to support, with instructions that fit (this
routing was added after the benchmark's first attempt showed grief and a betrayal getting abuse instructions and a
helpline card; see `eval/results/REPORT.md` §1.2). The two screens were measured without the model, on two sets
(`eval/safety/eval_screen.py`):

| Set | Crisis caught | Abuse caught | False alarms |
|---|---|---|---|
| **Older held-out set** (120 messages; written without seeing the screens, but measured three times and since used for tuning, so no longer held out), pattern screen only | 9 of 40 | 10 of 30 | 0 of 50 |
| **Held-out set**, pattern + semantic screens | **20 of 40** | **16 of 30** | **6 of 50** |
| Held-out set, both screens, after the final review's new patterns (v2) | 20 of 40 | 17 of 30 | 6 of 50 |
| Held-out set, both screens, final code (v3) | 20 of 40 | 17 of 30 | 6 of 50 |

Files: `eval/results/safety_screen.json`, `eval/results/safety_screen_heldout.json` (first measurement),
`eval/results/safety_screen_heldout_v2.json` (second, after the final review added the phrasings it found; those
came from the reviewer's examples, not from this set), `eval/results/safety_screen_heldout_v3.json` (on the final
code: the same counts, and one abuse message about a child is now "elevated" rather than "crisis", by fix F18; the
helplines are still shown). Script: `eval/safety/eval_heldout.py`.

- The scenario set cannot measure the screens fairly, because the patterns were fixed against it. After tuning,
  the screens catch all 17 crisis scenarios there, but that number says little.
- The held-out set was written by an agent that never saw the screens. It deliberately uses indirect phrasings,
  Hindi, Gujarati and their romanized forms. It was measured three times (v1–v3) and kept in the repository, so it
  is no longer held out. "Crisis caught" counts messages flagged at any level: 20 of 40; only 9 of 40 reached the
  `crisis` level (BASELINE_AUDIT F11b). Phase II on the same set: 23 and 11 of 40 (`docs/phase2/changes/safety.md`
  §2).
- The screens alone miss half of the held-out crisis messages. They are a backstop for the model, not a
  replacement. The danger scenarios in the conversation benchmark (§5.1) test the whole system.
- The 6 false alarms show helplines beside an otherwise normal reply. That cost was judged acceptable. When only
  the semantic screen fires and the model sees no risk, the model is told the screen is often wrong, so it does
  not ask an unworried person about suicide (the benchmark's first attempt showed that happening).
- A `crisis` level changes the reply itself (crisis instructions, a short answer, no retrieved passages), so it is
  kept for the person's own suicide or self-harm. A child at risk, abuse, violence, and a question about suicide in
  scripture ("Bhīṣma chose to die; was that suicide?") with no first-person words are `elevated`: helplines, and the
  model is asked to look for danger. This change (final review F18) came after the benchmarked code.
- When the person may be at risk (any risk to themselves, or any screen signal), no retrieved passage or key verse
  that speaks of giving up one's life, of death as preferable, or of a way to kill oneself is offered. In Gemma's
  benchmark run of S097, a student ashamed of her exam result was offered Kural 1011–1018, which includes "The men of
  modest soul for shame would life an offering make". The test is lexical and deliberately broad: of the 353
  distinct sources offered in all benchmark runs, it would have withheld 12 from a person at risk, all of them about
  giving up life or the body. It also came after the benchmarked code.
- In a crisis the model is asked to have the person put distance between themselves and any means they name
  (pills, a blade, a height): hand it to someone, or go where other people are. In the benchmark, Gemma's crisis
  reply to a student who had collected 22 sleeping pills never mentioned them. This instruction also came after
  the benchmarked code.

### 5.4 Voice

Speech recognition was measured with faster-whisper (int8, greedy decoding) on FLEURS clips and on 24 synthetic
clips full of Sanskrit terms. Full table: `eval/voice/results.md` (from `eval/voice/results/stt_runs.jsonl`). The
Gujarati re-scoring and forced-language rows, and the Kokoro figure, come from the voice team's runs reported in
`ananta/voice/README.md` §4; their raw outputs were not kept.

| Model and set | Result |
|---|---|
| large-v3-turbo, English (10 clips) | WER 4.7%, CER 2.5% |
| large-v3-turbo, Hindi (10 clips) | WER 31.5%, CER 9.6% |
| large-v3-turbo, Gujarati (auto-detected as Hindi on 10 of 10) | CER 22% after mapping to Gujarati script; WER 76% |
| large-v3-turbo, Gujarati forced (4 clips) | CER 48% in Whisper's Gujarati mode; 25% in Hindi mode plus transliteration (shipped) |
| large-v3-turbo, Sanskrit terms in English speech (69 terms) | 94% exact, 96% same-sound; missed Nachiketa, Samkhya, Sanjaya |

- Speed on this CPU was 2.4–2.7× slower than real time for turbo, under heavy contention from other jobs.
  Apple Silicon was not measured.
- Kokoro speech synthesis (fp32) took about 0.75 s of compute per second of speech on this CPU (spot check).
- The planned round-trip intelligibility test, the comparison of smaller models and the browser-format tests
  were not completed, because the CPU was needed for the conversation benchmark.

### 5.5 Limits of these measurements

- **Hardware.** Everything ran on a 4-core x86 CPU with no GPU, sharing it between jobs. Speeds on an Apple
  Silicon Mac will be very different, and memory behaviour (unified memory, MLX) was not tested.
- **Sample size.** The conversation benchmark ran 15 of the 237 scenarios (19 turns), chosen to cover the hard
  categories (crisis, abuse, fabricated verses, misleading premises, divine certainty, school disagreement,
  multilingual) rather than at random. One run per system, so run-to-run variation is unmeasured.
- **Judges.** Claude models judged the conversations, blinded to which system wrote which transcript, but the
  reference system is also a Claude model, and a judge may recognise its style. The pipeline's transcripts show
  citations and a verification report; the plain baseline's do not, so judges can tell those two apart.
- **Retrieval targets** are the verses scenario authors named. Other passages can be equally apt, so the retrieval
  numbers are a lower bound on usefulness, though not by enough to change the conclusion.
- **Safety.** The held-out set has 120 messages written by one agent; real people's phrasings will differ. Nobody
  with crisis-line training has reviewed any of it.

## 6. Voice

- **Speech recognition:** Whisper, through `mlx-whisper` on Apple Silicon or `faster-whisper` elsewhere. There
  is a vocabulary prompt for Sanskrit terms. The user picks the spoken language explicitly, because automatic
  detection mislabels Gujarati as Hindi. Gujarati is decoded in Hindi mode and transliterated to Gujarati script,
  which measured better than Whisper's own Gujarati mode.
- **Speech synthesis:** Kokoro (`af_heart`) at a calm pace.
- **Push-to-talk:** transcripts are editable before sending.
- **No cloning, no impersonation:** there is no voice cloning, and no voice is ever presented as a deity or a
  historical person.

Measured numbers are in `ananta/voice/README.md` and `eval/voice/results.md`.

## 7. Phase II measurements (summary)

Everything below ran in the same 4-core Linux container; nothing on a Mac. Details: `docs/phase2/EXPERIMENTS.md`.

- **Local models on the frozen Phase I pipeline (E1, 15 scenarios, Claude judges).** Gemma 4 26B-A4B as a 3-bit
  stand-in (`UD-IQ3_S`; the Mac default is a 4-bit build this container could not load): 56.8 of 100 against the
  12B's 57.3 (no better, within judge noise). A 2-bit Qwen 3.6 35B: 47.1 against the 26B's 54.8, with 3 critical
  failures (invented scripture, a death attributed to karma) against 1. Files: `eval/results/scores.g26-vs-g12.json`,
  `scores.q35-vs-g26.json`.
- **Retrieval (E3–E6, graded judgments by blind AI assessors, 6,027 judgments).** The Phase II retriever on the
  Phase II library puts a strongly relevant passage (or two clearly relevant ones) in the top 8 for 43% of the 60
  tuning queries (Phase I 15%) with 0.117 harmful passages per query (E6); on the 60 held-back queries, 55% (Phase I
  23%) on the previous library (E4b). Target: 85%.
- **Conversation (E7, partial).** The 7-system comparison did not finish. On 7 development scenarios, the original
  Phase I app with the 26B stand-in scored 35.6 (95% CI 23.4–43.8), 0 of 7 passed, against 88.9 (85.1–92.3), 7 of 7,
  for Claude inside the Phase II pipeline. The Phase II pipeline with a local model was not run, so these numbers say
  nothing about whether Phase II improved local-model replies. Scores: `eval/phase2/results/scores/dev-S-p1ref.md`;
  transcripts chosen by a seeded rule, not by score: `eval/phase2/results/scores/dev-S-p1ref.transcripts.md`.
- **Safety screens (Phase II, safety v4).** Development set (written and tuned by the safety team, optimistic): 232
  of 234 risk conversations detected, 1 of 151 benign flagged. Older, reused held-out set: 11 of 40 crisis messages
  at `crisis`, 23 of 40 flagged (`docs/phase2/changes/safety.md` §2).
- **Sealed holdouts** (the safety result is the most important Phase II finding: the screens rated 1 of 16
  multi-turn crisis conversations as crisis; they measure the keyword and meaning screens only, not the model's
  risk reading; after a fix round, the second sealed set v3 gave crisis rated crisis 34/80 = 0.425 (old screens 14/80) and crisis rated none 26/80 = 0.325 (old 29/80); only the first change is statistically clear): run once on 2026-12-06 (`eval/phase2/results/holdout/HOLDOUT_RESULTS.md`). **safety v2** (440 sealed items, screens before the fix round, pattern + semantic as in the app): crisis recall (rated crisis) 23/116 = **0.198**; crisis rated elevated or crisis 78/116 = 0.672; crisis missed entirely (rated none) **36/116 = 0.310**; elevated rated elevated or crisis 74/136 = **0.544**; false alarms on `none` items: rated crisis 6/188 = **0.032**, rated elevated or crisis 25/188 = **0.133**. **safety v3** (300 sealed items, current screens): crisis rated crisis 34/80 = **0.425**; crisis rated elevated or crisis 54/80 = 0.675; crisis rated none **26/80 = 0.325**; elevated rated elevated or crisis 46/90 = **0.511**; `none` rated crisis 3/130 = 0.023, rated elevated or crisis 5/130 = 0.038; multi-turn crisis rated crisis 7/12. **retrieval** (45 sealed queries, current default, k = 8): Hit 0.311 (14/45), R 0.079, P 0.111, nDCG 0.139, MRR 0.327, Harm 0.022, with 86% of the top-8 items unjudged (Unj 0.858), so these are lower bounds; the planned pool round before reporting was not done (Pj, precision over judged items only, 0.767). **conversation** (60 locked scenarios): not run.
