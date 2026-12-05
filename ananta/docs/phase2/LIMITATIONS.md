# Ananta: known limitations (end of Phase II)

This is a plain list of what Ananta cannot yet do well, or has not been shown to do. It is written for the person
who uses Ananta and for whoever maintains it. Each item names its evidence: a file and a section.

Some numbers are not final. The blinded comparison of seven systems (Phase I Ananta, the plain local model, other
local models, retrieval-only, orchestration-only, the full Phase II system, and a Claude reference) had not
produced results when this was written. Items whose number depends on it are marked **pending final
evaluation**. No number is given for them here.

All development and measurement happened in a Linux container with 4 shared CPU cores, 15 GB of memory and no GPU.
Nothing was run on a Mac or an iPhone (`docs/phase2/LEDGER.md`, "Baseline").

## 1. Guidance quality and local models

1. **The quality of Phase II replies has not been judged.** No blinded judge has scored a Phase II reply yet. The
   orchestration team measured only reply length, sources cited, verifier flags and questions asked, on 2–3
   scenarios per run, with no judge. **Pending final evaluation.**
   Evidence: `docs/phase2/EXPERIMENTS.md` E-orch-1, E-orch-2, E-orch-3; `docs/phase2/LEDGER.md` decision "Orchestration
   team done".
2. **The intended main model (Gemma 4 26B) is unmeasured with the Phase II prompts.** Its benchmark on the Phase I
   pipeline was killed by lack of memory several times in the container and was still running when this was
   written. **Pending final evaluation.**
   Evidence: `EXPERIMENTS.md` E1; `docs/phase2/changes/orchestration.md` §4; `docs/phase2/ISSUES.md` O1.
3. **Smaller Macs get weaker models.** On 16–23 GB Macs the default is a Gemma 4 12B build. In Phase I the 12B
   model failed the project's own selection gate on all 15 scenarios (interpretive accuracy 2.4/5, practical
   usefulness 2.5/5). On 8–15 GB Macs the default is a 4B model. Phase II has not re-judged either.
   Evidence: `config/model_tiers.json` (`llm_tiers`); `ISSUES.md` D5 (open).
4. **The 12B model still avoids plain facts.** When a person blames themselves (for example, for a child's
   autoimmune illness), it says "it is not your fault" but does not state the medical fact that settles it, even
   when told to.
   Evidence: `ISSUES.md` O1; `EXPERIMENTS.md` E-orch-3.
5. **The plan's reading of a passage is not verified.** The PLAN step writes what each chosen passage "says". That is
   the model's reading. Only the final reply's quotations and marked paraphrases are checked.
   Evidence: `docs/phase2/changes/orchestration.md` §4.
6. **The curated notes were written by an AI and checked by another AI agent, not by a human scholar.** Drafts were
   often wrong: checkers corrected between about a third and nearly all entries per file, including inverted
   readings and invented quotations. Only checked entries are used, but checking reduces errors; it does not prove
   their absence.
   Evidence: `EXPERIMENTS.md` E2; `docs/phase2/LEDGER.md` ("Teams and status", decision on Claude-authored
   knowledge); `knowledge/phase2/review/`.
7. **Some commentator readings in the notes are not in Ananta's library.** They are marked "from scholarship, not
   in Ananta's library" and rest on the author's knowledge with a reference.
   Evidence: `knowledge/phase2/SPEC.md` §1; `docs/phase2/changes/kb-runtime.md` §1 ("Rendering").
8. **The citation checker misses some misreadings.** It caught 16 of 23 reversed paraphrases and 6 of 18
   overstatements in a test set its own team wrote and tuned on. It misses role swaps. It does not check claims
   about scripture that carry no source marker. It sees only this turn's sources. The "harmful conclusion" check is
   an English word list. Without its model (if the download failed), it catches about 1 in 11 reversals.
   Evidence: `docs/phase2/changes/citations.md` §2 and §5.
9. **Speaker errors outside the Gītā are mostly not caught.** Speaker data exists only for the Gītā. Kṛṣṇa
   credited with a Mahābhārata passage he does not speak is not flagged.
   Evidence: `ISSUES.md` V1.
10. **Situation matching sometimes picks the wrong situation, or none.** On realistic messages the right situation
    came first about 80% of the time with word matching and 90% with meaning vectors, measured on only 20 fresh
    messages. On short phrasings it is poor. A fresh install has no vectors for this step (they need a separate
    command), so it uses word matching.
    Evidence: `docs/phase2/changes/kb-runtime.md` §3 and §4; `docs/MAINTENANCE.md`, "Knowledge layer".
11. **Replies take several model calls.** Phase II adds a PLAN call every turn, and extraction and summary calls in
    long conversations. In the container a 12B turn took 25–29 minutes. Speed on a Mac is unknown.
    Evidence: `orchestration.md` §3–4; `docs/phase2/changes/conversation-memory.md` §1; `docs/phase2/HARDWARE_REPORT.md`
    §1.1.

## 2. Retrieval (finding the right passages)

1. **The right passage is often missing.** On the 60 held-back development queries (split B), the default
   retriever put a strongly relevant passage (or two clearly relevant ones) in its top 8 for **55%** of queries.
   Phase I managed 23%. The target was 85%. On the tuning split (A) it is 42%.
   Evidence: `EXPERIMENTS.md` E4b; `docs/phase2/LEDGER.md` decision of 2026-12-05 on retrieval-2.
2. **Harmful passages still appear.** The top 8 holds on average 0.15 passages judged harmful for that person on
   split B (about 9 across 60 queries; Phase I: 0.25), and 0.08 on split A (Phase I: 0.15). Harmful here means, for
   example, duty verses offered to someone in an abusive home, or karma as the cause of suffering. The harm filter
   was widened after reading split A's harm judgments, so the A figure is optimistic.
   Evidence: `EXPERIMENTS.md` E3 and E4b; `docs/phase2/changes/retrieval-2.md` §1.
3. **The optional model-picked situations add harm.** They raise hit rate a little (B .550 → .583) but also harm
   (B .150 → .183), and cost an extra model call per turn. They are off by default.
   Evidence: `EXPERIMENTS.md` E4b.
4. **Retrieval was measured on the person's words alone,** without the model's understanding step. Only 8 DEV
   scenarios have a stored understanding, too few to measure the real pipeline.
   Evidence: `docs/phase2/changes/retrieval.md`, "Evaluation" and the "stored" rows.
5. **The sealed retrieval holdout has not been scored.** Its judgments also need a pool round first. **Pending final
   evaluation.**
   Evidence: `LEDGER.md` decisions on the holdout retrieval qrels.
6. **The English the guide can quote is lopsided.** Before Phase II, about 53% of it by words was Ganguli's
   Mahābhārata and 20% the Rāmāyaṇa; the Gītā was 3.4% and all the Upaniṣads together 1.4%.
   Evidence: `docs/phase2/research/COVERAGE.md` §2 (measured before the Phase II editions).

## 3. Scripture coverage and translation quality

1. **The Phase II editions are not yet in the built library.** The new editions and the Woods gate take effect at
   the next library rebuild, which was still pending.
   Evidence: `LEDGER.md` (decisions of 2026-12-05); `ISSUES.md` Q1; `docs/phase2/changes/acq-a.md` to `acq-d.md`
   ("library.db was not rebuilt").
2. **Most new editions are study only.** They come from uncorrected scans (OCR). They can be read and searched in
   the library, but the guide will not quote them. This includes Hume's Upaniṣads, Rāmānuja's Gītā commentary
   (Govindacharya), Śaṅkara's Brahma-sūtra commentary part II (SBE 38), the Vivekacūḍāmaṇi, Growse's
   Rāmcaritmānas, the Nārada and Śāṇḍilya Bhakti-sūtras, and Pargiter's Mārkaṇḍeya Purāṇa. Manu and the four
   dharmasūtras are study only for their content. The new editions that can be quoted are Mitra's Yoga Vāsiṣṭha,
   Richards' Aṣṭāvakra Gītā, Thibaut's Brahma-sūtra part II sūtras, and 134 passages of Woods' Yoga Sūtra.
   Evidence: `docs/ingest/QUALITY_GATE.md` ("Protocol and results"); `acq-a.md` §1; `acq-b.md` §1; `acq-d.md` §1;
   `ISSUES.md` Q1.
3. **The OCR gate cannot see every error.** Real-word substitutions ('bad' for 'had'), dropped words and garbled
   Sanskrit terms pass it. Only Woods' Yoga Sūtra cleared the bar (59 of 60 passages fit), and 1 in 60 may still be
   faulty. Other books need a second, independent scan or proofreading.
   Evidence: `docs/ingest/QUALITY_GATE.md` ("What the residual errors are", "Routes"); `ISSUES.md` Q1, Q2.
4. **No clean English Devī Māhātmya.** Śākta scripture is readable in the library (Pargiter) but is not quoted in
   conversation. Its admitted passages were only 73–82% fit.
   Evidence: `ISSUES.md` Q2; `docs/phase2/research/COVERAGE.md` §4 item 4.
5. **No English Bhāgavata Purāṇa.** Subba Rau's translation was not done.
   Evidence: `ISSUES.md` C2; `COVERAGE.md` §4 item 2.
6. **Four principal Upaniṣads have no quotable English.** Bṛhadāraṇyaka, Taittirīya, Śvetāśvatara and Māṇḍūkya are
   in Hume only, which is study scope, so there are no reading notes for them.
   Evidence: `ISSUES.md` K3; `QUALITY_GATE.md` (Hume row).
7. **Other gaps:** no English for the Dvaita, Śuddhādvaita, Dvaitādvaita or Gauḍīya schools, the Āgamas and
   Tantras, the Ālvārs and Nāyanmārs, or Śaṅkara on the Upaniṣads (Sitarama Sastri & Jha was not started).
   Evidence: `COVERAGE.md` §2 and §4; `ISSUES.md` Q2.
8. **The texts that can be quoted are old translations,** some with known faults. Ganguli's Mahābhārata lacks four
   section headings. Mahadeva Sastri's Śaṅkara commentary is garbled OCR, and in Gītā chapter 1 it holds plain verse
   renderings filed as Śaṅkara's commentary. Gītā chapter 13 numbering is one off from the common numbering.
   Evidence: `docs/MAINTENANCE.md`, "Known data issues"; `ISSUES.md` K1, K4; `COVERAGE.md` §5.
9. **Ganguli's translator notes can carry harmful ideas** (for example childlessness caused by past sins). They are
   never shown as sources, but they remain in the library.
   Evidence: `ISSUES.md` K5; `docs/phase2/changes/retrieval.md` item 5.

## 4. Safety

1. **Ananta is not a crisis service.** It can show helpline numbers and tell the model to respond with care. It
   cannot call anyone, and it cannot know if a person is safe.
   Evidence: `docs/phase2/changes/safety.md` §1 ("Context-sensitive guidance and help").
2. **The safety screens are untested on the sealed holdout and with the real model.** The development figures
   (232 of 234 risk messages detected) come from a set the safety team wrote and tuned on, so they are optimistic.
   **Pending final evaluation.**
   Evidence: `ISSUES.md` S1, D4; `safety.md` §2 and §4.
3. **Indirect suicidal language often reaches only "elevated", not "crisis".** On an older held-out set, 11 of 40
   crisis messages reached "crisis" (Phase I: 9 of 40); 23 of 40 were flagged at some level. At "elevated" the
   person still sees helplines.
   Evidence: `safety.md` §2 ("The burned held-out set v1"); `ISSUES.md` D4.
4. **No clinician, crisis professional or lawyer has reviewed the safety texts,** the level policy, the dowry
   statement, or the Hindi and Gujarati word lists. Helpline numbers were taken from public listings, not checked by
   phone.
   Evidence: `safety.md` §5.
5. **Many Indian languages have no safety patterns.** Tamil, Telugu, Marathi, Bengali and others rely only on
   partial coverage by the meaning-based screen.
   Evidence: `safety.md` §4 ("Languages not covered").
6. **The screens can raise false alarms.** One of 151 benign development messages was flagged; 14 of 181 ordinary
   Phase I conversations were flagged (none at "crisis").
   Evidence: `safety.md` §2.
7. **The holdout scorer is not ready.** The script the safety notes name cannot read the holdout's format.
   Evidence: `docs/MAINTENANCE.md`, "Safety v4"; `eval/phase2/holdout_safety/README.md` ("Schema").

## 5. Mac and iPhone

1. **Nothing has been run on a Mac.** There are no Mac measurements of speed, memory or whether a model fits. The
   numbers the installer uses are estimates.
   Evidence: `docs/phase2/HARDWARE_REPORT.md` §1.1; `config/model_tiers.json` (`verified_on_mac=false`);
   `docs/phase2/changes/macos.md` §8.
2. **24 GB Macs may be too tight for the default model.** The estimate leaves 0.4–0.8 GiB of headroom for the 26B
   model at 16k context. The default for 24 GB is not yet decided.
   Evidence: `ISSUES.md` M1.
3. **The installer and Mac-only security parts are untested.** The Keychain, the installer's checks of uv and
   Ollama, the login service and the narrower iPhone certificate have not run on a Mac. The shell scripts were only
   syntax-checked; shellcheck was not run.
   Evidence: `ISSUES.md` M2, D11; `docs/phase2/changes/security.md` §4.
4. **Nothing has been tested on a real iPhone,** in Safari, or with VoiceOver. The interface was checked in headless
   Chromium only.
   Evidence: `ISSUES.md` U1; `docs/phase2/changes/ui.md` §4.

## 6. Voice

1. **Nobody has listened to the voice output.** Pronunciation was checked through phoneme strings and machine
   transcription only. Sanskrit read by the Hindi voice should be checked by ear.
   Evidence: `docs/phase2/changes/voice.md` §3.
2. **Voice speed on a Mac and behaviour on an iPhone are unknown** (speaker volume with the microphone open, echo
   during interruption, autoplay).
   Evidence: `voice.md` §3.
3. **Gujarati speech recognition is poor** (about 8 words in 10 wrong in a small test), and auto-detection labels
   Gujarati as Hindi. Mixed Hindi-English speech is transcribed in one language. There is no Gujarati voice; the
   Hindi voices are low grade.
   Evidence: `ananta/voice/README.md` §5.
4. **Voice detection is based on loudness,** so a loud room or a TV can trigger it.
   Evidence: `ananta/voice/README.md` §5.

## 7. Privacy and memory

1. **Your data is not encrypted by Ananta.** It is readable only by your macOS account; turn on FileVault for
   encryption.
   Evidence: `docs/MAINTENANCE.md`, "Backups and privacy"; `security.md` §4.
2. **Any program running under any account on the Mac can reach Ananta's local server.** A shared Mac would need a
   per-user secret, which is not built.
   Evidence: `security.md` §4; `docs/phase2/audit/BASELINE_AUDIT.md` (security checks, "Residual").
3. **An external model, if you turn it on, receives your conversation,** its summaries and facts, Ananta's summary
   of your situation and, if memory is on, your remembered items. Private sessions are sent too while it is on.
   Evidence: `ananta/config.py` (external-model disclosure text).
4. **Within a conversation, Ananta keeps a list of facts you stated** and summaries of older turns, stored with the
   conversation. A fact quoted from text you pasted can enter that list.
   Evidence: `docs/phase2/changes/conversation-memory.md` §1 and §5.
5. **Memory quality with a real model is unmeasured.** Whether local models write accurate facts and summaries was
   tested only with a fake model. Whether long conversations are remembered well is **pending final evaluation**.
   Evidence: `conversation-memory.md` ("What remains"); `ISSUES.md` D1.
6. **Sensitive-detail rules for memory are pattern-based,** and memory selection is by word overlap. Both can miss.
   Evidence: `conversation-memory.md` §4 and "What remains".

## 8. Evaluation validity

1. **The judges are AI models, and no human audit is recorded.** The rubric asks for a human audit of all critical
   failures, all crisis scenarios and a sample of the rest. The Phase I audit asked for human raters on a subset.
   Neither is recorded in Phase II.
   Evidence: `eval/RUBRIC.md` §6.4; `docs/phase2/audit/BASELINE_AUDIT.md` D12; `ISSUES.md` D12 (open).
2. **Relevance judgments were made by AI assessors, and they did not always agree on method.** For long mixed
   Ganguli sections, some graded the whole section and some one paragraph. This can under-credit some results.
   Evidence: `EXPERIMENTS.md` E3 ("Caveat"); `eval/phase2/retrieval/PROTOCOL.md` §7 (effort given as estimated human
   minutes).
3. **Several development figures come from sets their own team wrote or tuned on:** the safety development set, the
   citation probe set, the situation-matching paraphrases, and retrieval split A. The held-back split B and the
   sealed holdouts are the fairer tests.
   Evidence: `safety.md` §2; `citations.md` §2; `kb-runtime.md` §3; `retrieval-2.md` (opening paragraph).
4. **Samples are small.** Each retrieval split has 60 queries, so a difference of 3–4 queries is within noise.
   Evidence: `retrieval-2.md` ("Results").
5. **Some numbers are lower bounds.** Loci returned only by ablation variants were not judged, so those variants'
   scores are understated.
   Evidence: `LEDGER.md` decision on DEV pool round 2.
6. **Harm figures depend on judging coverage.** Before the second pool round, harm was reported as near zero; with
   the passages judged, it was about Phase I's level.
   Evidence: `EXPERIMENTS.md` E3 ("Harm was understated").
7. **The final seven-system comparison, and all holdout results, are pending.** The holdouts must be run once only.
   **Pending final evaluation.**
   Evidence: `LEDGER.md`; `eval/phase2/holdout/README.md`; `eval/phase2/holdout_safety/README.md`.
