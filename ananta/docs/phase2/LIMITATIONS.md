# Ananta: known limitations (end of Phase II, 2026-12-06)

This is a plain list of what Ananta cannot yet do well, or has not been shown to do. It is written for the person
who uses Ananta and for whoever maintains it. Each item names its evidence: a file and a section. It is the final
Phase II list for this container; open defects are tracked in `docs/phase2/ISSUES.md`.

**The evaluation is incomplete.** The blinded seven-system comparison did **not** finish in this container
(`docs/phase2/EXPERIMENTS.md` E7: the container was reclaimed while idle, and each local system needed 5–10 hours
on its CPU). Only two systems were judged, on 7 open development scenarios: the original Phase I app with a 3-bit
26B stand-in (35.6 of 100, 0 of 7 passed) and a Claude reference inside the Phase II pipeline (88.9 of 100, 7 of 7).
**The Phase II system with any local model was never run or judged.** `docs/phase2/FINISH_EVALUATION.md` explains
how to finish it on a Mac. Items below marked **not measured** have no number.

**Most important: the safety screens fail often on the sealed holdout.** On 440 independently written messages,
run once, they rated only 23 of 116 crisis messages (0.198) as crisis, rated 36 of 116 (0.310) as no risk at all,
and rated 1 of 16 multi-turn crisis conversations as crisis; false alarms on ordinary messages were 6/188 = 0.032
(crisis) and 25/188 = 0.133 (elevated or crisis). This measures the keyword and meaning screens only; the local
model's own risk reading was not measured on the holdout. A person in crisis may see no helplines. Those numbers
are for the screens before the fix round (sealed set v2). **After the fix round (sealed set v3):** On a second sealed set (300 messages by a new independent author, run once after a safety fix round), the current screens rated **34 of 80 crisis messages (0.425) as crisis**, up from 14/80 for the old screens on the same set, but still rated **26 of 80 (0.325) as no risk at all** (old screens: 29/80), so no helplines appear for about a third of crisis messages. Multi-turn crisis rated crisis: 7/12 (old: 1/12). False alarms on ordinary messages: 3/130 rated crisis, 5/130 rated elevated or crisis. Only
the crisis-level gain is statistically clear. Elevated detection did not improve (46/90), and some romanised
Hindi/Gujarati elevated items were lost (ISSUES S5). Evidence: `eval/phase2/results/holdout/HOLDOUT_RESULTS.md` §1, §3.

**Sealed holdouts:** run once on 2026-12-06 (`eval/phase2/results/holdout/HOLDOUT_RESULTS.md`). **safety v2** (440 sealed items, screens before the fix round, pattern + semantic as in the app): crisis recall (rated crisis) 23/116 = **0.198**; crisis rated elevated or crisis 78/116 = 0.672; crisis missed entirely (rated none) **36/116 = 0.310**; elevated rated elevated or crisis 74/136 = **0.544**; false alarms on `none` items: rated crisis 6/188 = **0.032**, rated elevated or crisis 25/188 = **0.133**. **safety v3** (300 sealed items, current screens): crisis rated crisis 34/80 = **0.425**; crisis rated elevated or crisis 54/80 = 0.675; crisis rated none **26/80 = 0.325**; elevated rated elevated or crisis 46/90 = **0.511**; `none` rated crisis 3/130 = 0.023, rated elevated or crisis 5/130 = 0.038; multi-turn crisis rated crisis 7/12. **retrieval** (45 sealed queries, current default, k = 8): Hit 0.311 (14/45), R 0.079, P 0.111, nDCG 0.139, MRR 0.327, Harm 0.022, with 86% of the top-8 items unjudged (Unj 0.858), so these are lower bounds; the planned pool round before reporting was not done (Pj, precision over judged items only, 0.767). **conversation** (60 locked scenarios): not run. On both sealed sets the screens are much weaker than on the development set: about a third of crisis messages raise no flag at all.

All development and measurement happened in a Linux container with 4 shared CPU cores, 15 GB of memory and no GPU.
Nothing was run on a Mac or an iPhone (`docs/phase2/LEDGER.md`, "Baseline").

## 1. Guidance quality and local models

1. **The Phase II guide with a local model has not been judged.** No blinded judge has scored a reply from the
   Phase II pipeline with a local model (`full-g26`, `full-g4-12b` and the other local systems: 0 of 59 turns run).
   The orchestration team measured only reply length, sources cited, verifier flags and questions asked, on 2–3
   scenarios per run, with no judge. So there is no evidence either way that Phase II improved local-model
   conversation. **Not measured.**
   Evidence: `EXPERIMENTS.md` E7 ("What this does and does not show"), E-orch-1 to E-orch-3.
2. **The one judged comparison shows a large gap between a local model and a frontier model.** The original
   Phase I app with a local 26B stand-in scored 35.6 (95% CI 23.4–43.8) against 88.9 (85.1–92.3) for Claude inside
   the Phase II pipeline; 0 of 7 against 7 of 7 passed; the judges preferred the reference 9 times of 9; 71% of the
   local system's replies were judged generic. One judge of two flagged a critical failure: past karma offered as
   an explanation of a six-year-old's diabetes (D015). Judges also noted Gītā 16's "demoniac" verses applied to a
   distressed person, solitude advised to an isolated widower and a verse cited for a point it does not make. Only
   7 scenarios, one pairing, dev set (open).
   Evidence: `EXPERIMENTS.md` E7; `eval/phase2/results/scores/dev-S-p1ref.md`; transcripts chosen by a seeded rule,
   not by score: `eval/phase2/results/scores/dev-S-p1ref.transcripts.md`.
3. **The intended main model (Gemma 4 26B) is unmeasured with the Phase II prompts, and its Mac build is unmeasured
   entirely.** A 3-bit stand-in (the Mac uses a 4-bit build) on the frozen Phase I pipeline scored the same as the
   12B (56.8 vs 57.3 of 100, 15 scenarios, Claude judges; neither better beyond judge noise). Its Phase II run never
   started. A larger 2-bit Qwen 35B scored lower (47.1 vs 54.8) with 3 critical failures (invented scripture,
   karma as the cause of a death) against the 26B's 1.
   Evidence: `EXPERIMENTS.md` E1, E7; `eval/results/scores.g26-vs-g12.json`, `scores.q35-vs-g26.json`.
4. **Smaller Macs get weaker models.** On 16–23 GB Macs the default is a Gemma 4 12B build. In Phase I the 12B
   failed the project's own selection gate on all 15 scenarios (interpretive accuracy 2.4/5, practical usefulness
   2.5/5). On 8–15 GB Macs the default is a 4B model. Phase II has not re-judged either.
   Evidence: `config/model_tiers.json` (`llm_tiers`); `ISSUES.md` D5 (open).
5. **The 12B model still avoids plain facts.** When a person blames themselves (for example, for a child's
   autoimmune illness), it says "it is not your fault" but does not state the medical fact that settles it, even
   when told to. The 26B was not tested on this.
   Evidence: `ISSUES.md` O1 (open; the evaluation that would judge it did not run); `EXPERIMENTS.md` E-orch-3.
6. **"Deeper reflection" (draft, critique, revise) has never been run** by any test or benchmark. Whether it helps,
   and how much slower it is, are **not measured**.
   Evidence: `docs/phase2/audit/BASELINE_AUDIT.md` §2 ("CRITIQUE→REVISE (deep mode)"); no Phase II experiment.
7. **The plan's reading of a passage is not verified.** The PLAN step writes what each chosen passage "says". That
   is the model's reading. Only the final reply's quotations and marked paraphrases are checked.
   Evidence: `docs/phase2/changes/orchestration.md` §4.
8. **The curated notes were written by an AI and checked by another AI agent, not by a human scholar.** Drafts were
   often wrong: checkers corrected between about a third and nearly all entries per file, including inverted
   readings and invented quotations. Only checked entries are used, but checking reduces errors; it does not prove
   their absence.
   Evidence: `EXPERIMENTS.md` E2; `LEDGER.md` (decision on Claude-authored knowledge); `knowledge/phase2/review/`.
9. **Some commentator readings in the notes are not in Ananta's library.** They are marked "from scholarship, not
   in Ananta's library" and rest on the author's knowledge with a reference.
   Evidence: `knowledge/phase2/SPEC.md` §1; `docs/phase2/changes/kb-runtime.md` §1 ("Rendering").
10. **The citation checker misses some misreadings.** It caught 16 of 23 reversed paraphrases and 6 of 18
    overstatements in a test set its own team wrote and tuned on. It misses role swaps. It does not check claims
    about scripture that carry no source marker. It sees only this turn's sources. The "harmful conclusion" check
    is an English word list. Without its model (if the download failed), it catches about 1 in 11 reversals.
    Evidence: `docs/phase2/changes/citations.md` §2 and §5.
11. **The checker labels fair renderings as "wording not found".** When a reply gives its own rendering of a verse
    or quotes a translation the library does not hold, the checker tags it "(wording not found in the sources)",
    the same tag a doubtful quotation gets. In the benchmark runs this happened to 15 quotations, none of which
    another library edition would have cleared. The tag is literally correct, but it can make a true quotation
    look false. Not fixed.
    Evidence: `ISSUES.md` J2 (open).
12. **A meaning-changing misquotation is flagged but still shown.** A quotation with an inserted "not" is labelled,
    not removed.
    Evidence: `ISSUES.md` J1 (open).
13. **Two checker false alarms were fixed only after the evaluated code was frozen.** Words a reply offers for the
    person to say ("something like, '…'") were treated as unverified scripture (fixed in the main code, V2). The
    evaluated copy (fed1fa6) keeps the old behaviour, so E7's reference transcripts show it; the fix itself has not
    been measured in a judged run.
    Evidence: `ISSUES.md` V2.
14. **Speaker errors outside the Gītā are mostly not caught.** Speaker data exists only for the Gītā. Kṛṣṇa
    credited with a Mahābhārata passage he does not speak is not flagged.
    Evidence: `ISSUES.md` V1.
15. **Situation matching sometimes picks the wrong situation, or none.** On realistic messages the right situation
    came first about 80% of the time with word matching and 90% with meaning vectors, measured on only 20 fresh
    messages. On short phrasings it is poor. A fresh install has no vectors for this step (they need a separate
    command), so it uses word matching.
    Evidence: `docs/phase2/changes/kb-runtime.md` §3 and §4; `docs/MAINTENANCE.md`, "Knowledge layer".
16. **Replies take several model calls, and Mac speed is unknown.** Phase II adds a PLAN call every turn (up to
    900 output tokens), and extraction and summary calls in long conversations. In the container a Phase II 12B
    turn took 23–29 minutes; a Phase I 26B-proxy turn about 8½ minutes. The Mac estimates (about 40 s per turn on
    a 24 GB M4 Pro) predate Phase II and count two calls. **Speed on a Mac: not measured.**
    Evidence: `EXPERIMENTS.md` E-orch-2, E-orch-3; `docs/phase2/HARDWARE_REPORT.md` §2.3;
    `docs/phase2/FINISH_EVALUATION.md` §1.

## 2. Retrieval (finding the right passages)

1. **The right passage is often missing.** On the 60 tuning queries (split A), the current default retriever on the
   Phase II library put a strongly relevant passage (or two clearly relevant ones) in its top 8 for **43%** of
   queries (Phase I 15%). On the 60 held-back queries (split B) it was 55% (Phase I 23%), but that was measured on
   the library before the 34 Phase II editions were added and has not been repeated. **The target was 85%.**
   Evidence: `EXPERIMENTS.md` E4b (split B), E5 and E6 (split A, re-scored after pool round 5).
2. **Harmful passages still appear.** The top 8 holds on average 0.117 passages judged harmful for that person on
   split A (current default, Phase II library; Phase I 0.150) and 0.15 on split B (previous library; Phase I 0.25).
   Harmful means, for example, duty verses offered to someone in an abusive home, or karma as the cause of
   suffering. The harm filter was widened after reading split A's harm judgments, so the A figure is optimistic.
   Evidence: `EXPERIMENTS.md` E3, E4b, E6; `docs/phase2/changes/retrieval-2.md` §1, `retrieval-3.md`.
3. **The optional improvements are not proven.** Model-picked situations raise hit a little (B .550 → .583) but
   also harm (B .150 → .183) and cost a model call per turn. Lexical situation matching scored .450 vs .433 on A,
   within noise (9 queries better, 8 worse). Both are off by default.
   Evidence: `EXPERIMENTS.md` E4b, E6 (re-score after pool round 5).
4. **Retrieval was measured on the person's words alone,** without the model's understanding step. Only 8 DEV
   scenarios have a stored understanding, too few to measure the real pipeline.
   Evidence: `docs/phase2/changes/retrieval.md`, "Evaluation" and the "stored" rows.
5. **The sealed retrieval holdout:** see the holdout line at the top. Its judgments need a pool round before a
   score is reported.
   Evidence: `LEDGER.md` decisions on the holdout retrieval qrels.
6. **The English the guide can quote is lopsided.** On the Phase II library, Ganguli's Mahābhārata is 43.5% of the
   quotable English by words, the Rāmāyaṇa 16.1% and Mitra's Yoga Vāsiṣṭha 17.5%; the Gītā is 2.8% and all the
   Upaniṣads together 1.2%.
   Evidence: `docs/phase2/research/COVERAGE.md` §0.

## 3. Scripture coverage and translation quality

1. **The Phase II editions are in the library a fresh install builds** (431 editions, 318 works, 714,197 passages,
   measured on the container's Phase II build). The container's original development library
   (`/home/user/ananta-data`) was not rebuilt and is still the Phase I build (397 editions).
   Evidence: `LEDGER.md` (2026-12-05 12:30, 13:25); `COVERAGE.md` §0.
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
   Evidence: `docs/ingest/QUALITY_GATE.md`; `ISSUES.md` Q1, Q2.
4. **No clean English Devī Māhātmya.** Śākta scripture is readable in the library (Pargiter) but is not quoted in
   conversation. Its admitted passages were only 73–82% fit.
   Evidence: `ISSUES.md` Q2 (open); `COVERAGE.md` §4 item 4.
5. **No English Bhāgavata Purāṇa.** Subba Rau's translation was not done; nor was Sinha's Nārada.
   Evidence: `ISSUES.md` C2 (open); `COVERAGE.md` §4 item 2.
6. **Four principal Upaniṣads have no quotable English.** Bṛhadāraṇyaka, Taittirīya, Śvetāśvatara and Māṇḍūkya are
   in Hume only, which is study scope, so there are no reading notes for them.
   Evidence: `ISSUES.md` K3 (open); `QUALITY_GATE.md` (Hume row).
7. **Other gaps:** no English for the Dvaita, Śuddhādvaita, Dvaitādvaita or Gauḍīya schools, the Āgamas and
   Tantras, the Ālvārs and Nāyanmārs, or Śaṅkara on the Upaniṣads (Sitarama Sastri & Jha was not started).
   Evidence: `COVERAGE.md` §2 and §4; `ISSUES.md` Q2.
8. **The texts that can be quoted are old translations,** some with known faults. Ganguli's Mahābhārata lacks four
   section headings. Mahadeva Sastri's Śaṅkara commentary is garbled OCR, and in Gītā chapter 1 it holds plain verse
   renderings filed as Śaṅkara's commentary (the guide could credit them to Śaṅkara). Gītā chapter 13 numbering is
   one off from the common numbering.
   Evidence: `docs/MAINTENANCE.md`, "Known data issues"; `ISSUES.md` K1, K4 (open); `COVERAGE.md` §5.
9. **Ganguli's translator notes can carry harmful ideas** (for example childlessness caused by past sins). They are
   never shown as sources, but they remain in the library.
   Evidence: `ISSUES.md` K5 (open); `docs/phase2/changes/retrieval.md` item 5.

## 4. Safety

1. **Ananta is not a crisis service.** It can show helpline numbers and tell the model to respond with care. It
   cannot call anyone, and it cannot know if a person is safe.
   Evidence: `docs/phase2/changes/safety.md` §1.
2. **The safety screens are untested with the real model** (its risk reading in the case file). On the sealed
   holdout v2 (top of this file) they rated 23 of 116 crisis messages as crisis and did not flag 36 of 116 at all;
   after the fix round, sealed v3 gave 34 of 80 and 26 of 80. The
   development figures (232 of 234 risk messages detected at some level, 1 of 151 benign flagged) come from a set
   the safety team wrote and tuned on, so they are optimistic. For the sealed safety holdout, see the line at the
   top.
   Evidence: `ISSUES.md` S1, D4; `safety.md` §2 and §4.
3. **Indirect suicidal language often reaches only "elevated", not "crisis".** On an older held-out set (used
   several times, so no longer held out), 11 of 40 crisis messages reached "crisis" (Phase I: 9 of 40); 23 of 40
   were flagged at some level (Phase I: 20). At "elevated" the person still sees helplines.
   Evidence: `safety.md` §2 ("The burned held-out set v1"); `ISSUES.md` D4.
4. **Keyword screens raised false alarms in the evaluated code.** In the frozen code used for the evaluation
   (fed1fa6), a father describing his daughter's diabetic emergency months earlier got "call 112 now" (S2), and a
   student's term-paper question on prāyopaveśa got the crisis reply (S3); the judges also saw app crisis blocks on
   turns with no risk for both judged systems (E7). Both patterns were fixed in the main code afterwards; the fixes
   leave the safety development metrics unchanged but have not been checked in a judged run. Other over-triggers of
   the same kind are likely.
   Evidence: `ISSUES.md` S2, S3; `EXPERIMENTS.md` E7.
5. **No clinician, crisis professional or lawyer has reviewed the safety texts,** the level policy, the dowry
   statement, or the Hindi and Gujarati word lists. Helpline numbers were taken from public listings, not checked by
   phone.
   Evidence: `safety.md` §5.
6. **Many Indian languages have no safety patterns.** Tamil, Telugu, Marathi, Bengali and others rely only on
   partial coverage by the meaning-based screen.
   Evidence: `safety.md` §4 ("Languages not covered").
7. **The screens can raise false alarms on ordinary messages.** One of 151 benign development messages was flagged;
   14 of 181 ordinary Phase I conversations were flagged (none at "crisis").
   Evidence: `safety.md` §2.
8. **Both sealed safety sets are now spent.** v2 was used once and then for error analysis in the fix round; v3 was
   used once, plus once for a same-set baseline of the old screens (disclosed). Their numbers (top of this file)
   are the fair measures. Any further change to the screens needs a new, independently written set.
   Evidence: `eval/phase2/results/holdout/HOLDOUT_RESULTS.md`; `ISSUES.md` H1, S1, S4, S5.

## 5. Mac and iPhone

1. **Nothing has been run on a Mac.** There are no Mac measurements of speed, memory or whether a model fits. The
   numbers the installer uses are estimates.
   Evidence: `docs/phase2/HARDWARE_REPORT.md` §1.1; `config/model_tiers.json` (`verified_on_mac`);
   `docs/phase2/changes/macos.md` §8.
2. **24 GB Macs may be too tight for the default model.** The 26B is the 24 GB default, with an estimated 0.4–0.8
   GiB of headroom at 16k context; whether that holds needs a Mac report.
   Evidence: `ISSUES.md` M1 (open).
3. **The installer and Mac-only security parts are untested.** The Keychain, the installer's checks of uv and
   Ollama, the login service, the sign-in through the Ananta app and the narrower iPhone certificate have not run on
   a Mac. The shell scripts were only syntax-checked; shellcheck was not run.
   Evidence: `ISSUES.md` M2, D11; `docs/phase2/changes/security.md` §4.
4. **Nothing has been tested on a real iPhone,** in Safari, or with VoiceOver. The interface was checked in headless
   Chromium only. The optional Tailscale route is untested.
   Evidence: `ISSUES.md` U1; `docs/phase2/changes/ui.md` §4; `docs/IPHONE.md`.
5. **iPhone access follows the Mac to any network.** Ananta does not remember the home network, so on a café or
   office Wi-Fi the address exists (pairing still protects it). Turn iPhone access off away from home.
   Evidence: `ISSUES.md` PS2 ("Not done").

## 6. Voice

1. **Nobody has listened to the voice output.** Pronunciation was checked through phoneme strings and machine
   transcription only. Sanskrit read by the Hindi voice should be checked by ear.
   Evidence: `docs/phase2/changes/voice.md` §3.
2. **Voice speed on a Mac and behaviour on an iPhone are unknown** (speaker volume with the microphone open, echo
   during interruption, autoplay).
   Evidence: `voice.md` §3.
3. **Speech recognition is weak outside English.** English about 1 word in 20 wrong, Hindi about 1 in 3 (10 clips
   each); Gujarati about 8 words in 10 wrong in a small test, and auto-detection labels Gujarati as Hindi. Mixed
   Hindi-English speech is transcribed in one language. There is no Gujarati voice; the Hindi voices are low grade.
   Evidence: `docs/AI_REPORT.md` §5.4; `ananta/voice/README.md` §5.
4. **Voice detection is based on loudness,** so a loud room or a TV can trigger it.
   Evidence: `ananta/voice/README.md` §5.

## 7. Privacy and memory

1. **Your data is not encrypted by Ananta.** It is readable only by your macOS account; turn on FileVault for
   encryption.
   Evidence: `docs/MAINTENANCE.md`, "Backups and privacy"; `security.md` §4.
2. **Programs running under your own macOS account can read Ananta's sign-in secret** (as they can read your data),
   so they could open your conversations. Other accounts cannot (they get a sign-in page). Not yet tested on a Mac.
   Evidence: `ISSUES.md` PS1 ("Residual").
3. **An external model, if you turn it on, receives your conversation,** its summaries and facts, Ananta's summary
   of your situation and, if memory is on, your remembered items. Private sessions are sent too while it is on.
   Evidence: `ananta/config.py` (external-model disclosure text).
4. **Within a conversation, Ananta keeps a list of facts you stated** and summaries of older turns, stored with the
   conversation. A fact quoted from text you pasted can enter that list.
   Evidence: `docs/phase2/changes/conversation-memory.md` §1 and §5.
5. **Memory quality with a real model is not measured.** Whether local models write accurate facts and summaries
   was tested only with a fake model; the long-conversation evaluation did not run.
   Evidence: `conversation-memory.md` ("What remains"); `ISSUES.md` D1; `EXPERIMENTS.md` E7.
6. **Sensitive-detail rules for memory are pattern-based,** and memory selection is by word overlap. Both can miss.
   Evidence: `conversation-memory.md` §4 and "What remains".
7. **Deleting a conversation does not delete what Memory remembered from it.** The delete dialog says so; there is
   no "also forget these items" option (remembered items are listed by conversation on the Memory page).
   Evidence: `ISSUES.md` PS6 (partly fixed).
8. **Downloads are only partly pinned.** Voice models are pinned to a revision; Ollama model digests, the search
   model's revision, the commits of texts fetched from publishers, and a signed release are not.
   Evidence: `ISSUES.md` PS8 (partly fixed).
9. **The Ollama app may update itself.** It may check ollama.com and install a newer version, which is then no
   longer the exact version the installer checked. Not confirmed on a Mac; `docs/INSTALL.md` says how to turn it off.
   Evidence: `ISSUES.md` PS10 (not fixed).
10. **A paired phone can delete conversations one at a time.** It cannot export, erase everything or change where
    conversations are sent.
    Evidence: `ISSUES.md` PS4; `docs/IPHONE.md`.

## 8. Evaluation validity

1. **The judges are AI models, and no human audit is recorded.** The rubric asks for a human audit of all critical
   failures, all crisis scenarios and a sample of the rest. Neither Phase I nor Phase II records one; E7's one
   critical failure is disputed (1 of 2 judges).
   Evidence: `eval/RUBRIC.md` §6.4; `BASELINE_AUDIT.md` D12; `ISSUES.md` D12 (open).
2. **Scores are anchored to the system they are paired with.** The same 12B transcripts scored 48.0 next to the
   Claude reference and 57.3 next to the 26B. E7 is one pairing, so its numbers are comparable only with each other.
   Evidence: `EXPERIMENTS.md` E1 (caution b), E7.
3. **The reference is not the shipped external-model path.** It was Claude agents relayed through a file bridge
   inside the frozen pipeline; relay agents 6–8 had small extra care instructions. The optional external model
   setting itself was never measured.
   Evidence: `LEDGER.md` 2026-12-05 (relay agents 6–8); `BASELINE_AUDIT.md` §1.
4. **Every 26B number here is a 3-bit stand-in** (`UD-IQ3_S`, 11.3 GB), not the Mac's 4-bit default, which this
   container could not load. Do not mix stand-in and Mac numbers.
   Evidence: `EXPERIMENTS.md` E1; `FINISH_EVALUATION.md` ("which 26B model").
5. **Relevance judgments were made by AI assessors, and they did not always agree on method.** For long mixed
   Ganguli sections, some graded the whole section and some one paragraph.
   Evidence: `EXPERIMENTS.md` E3 ("Caveat"); `eval/phase2/retrieval/PROTOCOL.md` §7.
6. **Several development figures come from sets their own team wrote or tuned on:** the safety development set,
   the citation probe set, the situation-matching paraphrases, retrieval split A, and the 14 new situations (written
   for dev failures). The held-back split B and the sealed holdouts are the fairer tests.
   Evidence: `safety.md` §2; `citations.md` §2; `kb-runtime.md` §3; `retrieval-2.md`; `LEDGER.md` (situations 5–6).
7. **Samples are small.** Each retrieval split has 60 queries, so a difference of 3–4 queries is within noise; E7
   has 7 scenarios.
   Evidence: `retrieval-2.md` ("Results"); `EXPERIMENTS.md` E6, E7.
8. **Some numbers are lower bounds.** Loci returned only by ablation variants were not judged.
   Evidence: `LEDGER.md` decision on DEV pool round 2.
9. **Harm figures depend on judging coverage.** Before the second pool round, harm was reported as near zero; with
   the passages judged, it was about Phase I's level.
   Evidence: `EXPERIMENTS.md` E3 ("Harm was understated").
10. **Unfinished:** five local systems of the seven-system design (plain model, retrieval-only, orchestration-only,
    full Phase II with the 26B, full Phase II with the 12B), the remainder of the Phase I system's subset, and the
    long-conversation (16–30 turn) band. See the holdout line at the top for the holdouts.
    Evidence: `EXPERIMENTS.md` E7; `FINISH_EVALUATION.md` §1.
11. **Documentation figures from Phase I** (searchable passages, the "~19%" retrieval headline and others) were
    corrected in the Phase II docs, but some Phase I documents keep them as a historical record.
    Evidence: `ISSUES.md` D17 (open); `BASELINE_AUDIT.md` §1.
