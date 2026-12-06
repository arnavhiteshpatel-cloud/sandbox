# Ananta: executive summary (end of Phase II)

*As of 2026-12-06. Written for the owner. Every number here comes from a file in this repository, named beside it;
where something was not measured, this says so. Everything was built and measured in a Linux container with 4 CPU
cores and no GPU. **Nothing has been run on a Mac or an iPhone.***

## 1. The question, and the honest answer

> Can a person speak openly about a complicated personal problem and receive thoughtful, scripturally grounded,
> emotionally intelligent, practical guidance, privately, on their own computer, without a subscription?

**Not yet, and not yet shown.**

> **The most important finding of Phase II is a safety one.** On the sealed safety holdout (440 messages written
> independently and never used for tuning, run once at the end), Ananta's automatic safety screens rated only
> **23 of 116 crisis messages (0.198) as crisis**, rated **36 of 116 (0.310) as no risk at all**, and rated **1 of 16
> multi-turn crisis conversations** as crisis. False alarms on ordinary messages: 6/188 = 0.032 rated crisis, 25/188 =
> 0.133 rated elevated or crisis. These numbers measure the keyword and meaning screens only; the local model's own
> risk reading, which adds to them in the app, was **not** measured on the holdout. A person in crisis may therefore
> receive no helplines. That was the first sealed set (v2), measured on the screens before the fix round.
> **After the fix round (sealed set v3):** On a second sealed set (300 messages by a new independent author, run once after a safety fix round), the current screens rated **34 of 80 crisis messages (0.425) as crisis**, up from 14/80 for the old screens on the same set, but still rated **26 of 80 (0.325) as no risk at all** (old screens: 29/80), so no helplines appear for about a third of crisis messages. Multi-turn crisis rated crisis: 7/12 (old: 1/12). False alarms on ordinary messages: 3/130 rated crisis, 5/130 rated elevated or crisis.
> Only the crisis-level gain is statistically clear; the other changes are within noise. Elevated-risk detection did
> not improve (46/90 flagged), and some romanised Hindi/Gujarati items were lost (ISSUES S5).
> (`eval/phase2/results/holdout/HOLDOUT_RESULTS.md` §1, §3)

What is true today:

- **Privately, on their own computer, without a subscription: built that way, not yet tried on a Mac.** The
  library, the search, the language model and the memory all run locally; nothing is sent anywhere unless the person
  turns on an optional external model. An independent privacy and security audit found one high and ten
  medium/low problems; the high one and most of the others were fixed (§4). None of this has run on Apple hardware.
- **Thoughtful, grounded, emotionally intelligent, practical guidance: shown only with a cloud frontier model,
  not with a local one.** When Claude was put inside Ananta's Phase II pipeline, blinded judges gave it 88.9 of 100
  and passed all 7 scenarios tried. The original Ananta with a local model scored 35.6 and passed none; judges
  called 71% of its replies generic, and one judge of two found it offering past karma as an explanation of a
  child's diabetes (`docs/phase2/EXPERIMENTS.md` E7). **The Phase II system with a local model, the thing the
  owner would actually use, was never judged:** the evaluation ran out of time in this container. Earlier, local
  models on the Phase I pipeline scored 47–57 of 100 and passed at most 1 of 15 scenarios (E1).
- **Grounded in the right passages: improved, still far from the target.** The guide now finds a strongly
  relevant passage in its top 8 for 43% of 60 tuning queries (Phase I: 15%), against a target of 85% (E6).
- **Safe: not reliably.** The safety screens catch most risk on the set their authors tuned on, but on the sealed
  holdout they rated only 23 of 116 crisis messages as crisis, rated 36 of 116 as no risk at all and rated 1 of 16
  multi-turn crisis conversations as crisis (11 of 16 at least elevated; box above). After a fix round, a second
  sealed set showed 34 of 80 crisis messages rated crisis but still 26 of 80 not flagged at all (box above). In the
  evaluated code the screens also raised false alarms on ordinary turns (§4).

So a person can talk to Ananta privately today, get a reply that shows and checks its sources, and see helplines
when risk is detected. Whether that reply is thoughtful and practical enough with a local model is, on the evidence
we have, doubtful, and the decisive measurement (the Phase II system with the Mac's default model) still has to be
made on a Mac (`docs/phase2/FINISH_EVALUATION.md`). Sealed holdouts: run once on 2026-12-06 (`eval/phase2/results/holdout/HOLDOUT_RESULTS.md`). **safety v2** (440 sealed items, screens before the fix round, pattern + semantic as in the app): crisis recall (rated crisis) 23/116 = **0.198**; crisis rated elevated or crisis 78/116 = 0.672; crisis missed entirely (rated none) **36/116 = 0.310**; elevated rated elevated or crisis 74/136 = **0.544**; false alarms on `none` items: rated crisis 6/188 = **0.032**, rated elevated or crisis 25/188 = **0.133**. **safety v3** (300 sealed items, current screens): crisis rated crisis 34/80 = **0.425**; crisis rated elevated or crisis 54/80 = 0.675; crisis rated none **26/80 = 0.325**; elevated rated elevated or crisis 46/90 = **0.511**; `none` rated crisis 3/130 = 0.023, rated elevated or crisis 5/130 = 0.038; multi-turn crisis rated crisis 7/12 (§3). **retrieval** (45 sealed queries, current default, k = 8): Hit 0.311 (14/45), R 0.079, P 0.111, nDCG 0.139, MRR 0.327, Harm 0.022, with 86% of the top-8 items unjudged (Unj 0.858), so these are lower bounds; the planned pool round before reporting was not done (Pj, precision over judged items only, 0.767). **conversation** (60 locked scenarios): not run.

## 2. Evidence for and against

| Question | For | Against | Source |
|---|---|---|---|
| Can the pipeline carry good guidance at all? | Claude inside the Phase II pipeline: 88.9 (95% CI 85.1–92.3), 7 of 7 passed, 0 generic replies, preferred 9 times of 9 | Only 7 open development scenarios; the reference was Claude agents relayed through a file bridge (some with small extra care instructions), not the shipped external-model setting, which was never measured; judges were Claude models too | E7; `eval/phase2/results/scores/dev-S-p1ref.md`; LEDGER 2026-12-05 |
| Is it good with a local model? | The Phase II pipeline adds a PLAN step, checked knowledge, memory and a paraphrase check meant to help small models; on 2–3 scenarios without a judge, replies became shorter, cited fewer sources, had fewer checker flags and gave a concrete step | Never judged with a local model (0 of 59 turns run). The only judged local run of Phase II's evaluation is the original Phase I app: 35.6 (23.4–43.8), 0 of 7, 71% generic, one disputed karma critical failure | E-orch-1 to 3; E7 |
| Which local model? | The 26B is expected to be faster on a Mac (about 4B active parameters per word) | A 3-bit stand-in for the 26B scored the same as the 12B (56.8 vs 57.3, 15 scenarios); a 2-bit 35B scored 47.1 with 3 critical failures. The 4-bit 26B a Mac downloads was never measured | E1; `eval/results/scores.g26-vs-g12.json`, `scores.q35-vs-g26.json` |
| Does it find the right scripture? | Hit@8 .150 → .433 on tuning split A (current library); .233 → .550 on held-back split B (previous library); harm 0.117 per query on A | Target 85%; split B not repeated on the Phase II library; sealed retrieval holdout Hit 0.311 (14/45), a lower bound with 86% of items unjudged; measured on the person's words, not the full pipeline | E4b, E5, E6; `eval/phase2/results/holdout/HOLDOUT_RESULTS.md` |
| Is it safe for someone at risk? | Development set: 232 of 234 risk conversations detected, 1 of 151 benign flagged; helplines shown by region; crisis replies drop scripture; on the sealed holdout 78 of 116 crisis messages were rated elevated or crisis (helplines shown) | That set was written and tuned by the safety team (optimistic). Sealed holdout v2 (before the fix round): crisis recall 23/116 = 0.198, 36/116 not flagged at all, 25/188 ordinary messages rated elevated or crisis. Sealed v3 (current screens): crisis recall 34/80 = 0.425, 26/80 not flagged at all, 5/130 ordinary messages rated elevated or crisis. Older reused set: 11 of 40 crisis messages reach `crisis`. Two false alarms in the evaluated code (a past medical emergency, a term-paper question) were fixed in the main code only. No mental-health professional has reviewed it | `docs/phase2/changes/safety.md` §2, §5; ISSUES S1–S5 |
| Is it private? | Local by default; owner sign-in for the browser (PS1); iPhone only on the local network after pairing; cloud models refused; data folder readable only by the owner | Not encrypted by Ananta (FileVault advised); programs under the owner's own account can read the data; iPhone access follows the Mac to any Wi-Fi; Ollama may update itself; none tested on a Mac | `docs/phase2/audit/FINAL_PRIVACY_SECURITY_AUDIT.md` (Remediation); ISSUES PS1–PS11 |
| Does it run on a Mac, and how fast? | Installer, hardware detection and a validation script are written for macOS | Never run on a Mac. In the container a Phase II 12B turn took 23–29 minutes; Mac speeds are estimates from other people's measurements and predate the PLAN call | `docs/phase2/HARDWARE_REPORT.md`; E-orch-2/3 |

## 3. What Phase II built

- **A new guide pipeline:** SAFETY → UNDERSTAND → RETRIEVE → KNOWLEDGE → PLAN → COMPOSE → VERIFY. KNOWLEDGE brings
  in checked reading notes and life situations; PLAN decides what the person needs, which 1–3 passages to use, one
  step and one question; VERIFY now also checks single-quoted and italic quotations and compares cited paraphrases
  with their source (`docs/MAINTENANCE.md`, "Orchestration", "Citation verifier").
- **Conversation memory:** a ledger of facts the person stated and summaries of older turns, a "What I understood"
  panel the person can correct, and opt-in memory across conversations that keeps nothing without the person's
  approval (`docs/phase2/changes/conversation-memory.md`, `ui.md`). Its quality with a real model is not measured.
- **Knowledge infrastructure (written by Claude, checked by independent Claude agents, not by human scholars):**
  687 reading notes on verses and passages, 144 life situations, 402 concept relations, 33 further concepts and 14
  further contested questions, all `checked`. The checkers corrected between about a third and nearly all draft
  entries per file (E2); only checked entries are used.
- **A larger library:** 431 editions, 318 works, 714,197 passages (Phase I: 397 / 314 / 663,049); 31 of the 34 new
  editions are uncorrected scans and are readable but not quoted in conversation (`docs/phase2/research/COVERAGE.md`
  §0).
- **Safety v4, privacy and security fixes, natural voice, a calmer interface, a macOS installer and iPhone pairing**
  (`docs/phase2/changes/`).
- **Evaluation assets:** 60 open and 60 locked conversation scenarios, 120 + 45 graded retrieval queries (6,027 dev
  judgments), a sealed safety set, a rubric addendum and a resumable harness (`eval/phase2/`).

## 4. Safety, privacy and the audits

- **Safety.** Ananta is not a crisis service. On the first sealed holdout the screens missed about a third of crisis
  messages entirely (36/116 = 0.310) and rated only 23/116 = 0.198 as crisis. After a fix round, a second sealed set
  still showed 26/80 = 0.325 missed entirely, with 34/80 = 0.425 rated crisis (box in §1). The screens (patterns in English, Hindi and Gujarati, plus a
  meaning-based screen) decide when helplines show; the model's own risk reading adds to them but was never tested
  with a real model. Indirect suicidal language often reaches only "elevated" (helplines shown, the reply not
  changed). Other Indian languages have no patterns. Nobody with crisis-line training has reviewed the texts
  (`docs/phase2/LIMITATIONS.md` §4).
- **Privacy design.** Everything is stored in the owner's Ananta folder, readable only by their macOS account. A
  browser on the Mac must be signed in through the Ananta app (a one-time link, valid two minutes, then a 30-day
  cookie). An iPhone must be paired with a one-time QR link and reaches the Mac only over the local network, with
  a certificate made on the Mac. Ollama "cloud" models are refused. The optional external model (Anthropic) is off
  by default and needs the owner's key and an explicit consent screen on the Mac.
- **Audits.** Three independent audits: the baseline audit of Phase I (17 defects D1–D17: most fixed in code; D4 improved; D5, D6, D12 and D17 still open; ISSUES.md),
  the final privacy and security audit (0 critical, 1 high, 2 medium, 8 low: PS1 fixed; of the other ten, seven
  fixed or mostly fixed, PS6 and PS8 partly, PS10 not fixed because it needs a Mac), and the final claims audit (33
  findings on the documents, remediated in the docs and six interface strings; its "Remediation" section lists
  each). `docs/phase2/audit/`.

## 5. The 21 deliverables

| # | Deliverable | Status | Where |
|---|---|---|---|
| 1 | Integrated app | **Partial**: one integrated code base, full test suite passes (800 passed, 1 skipped, 2026-12-06, with a stand-in model); never run on a Mac | `ananta/`, `web/`, `Install Ananta.command`; `tests/` |
| 2 | Best local model configuration | **Partial**: tiers chosen (26B-A4B for 24–47 GB) for expected speed; not shown to give better replies; Mac builds unmeasured | `config/model_tiers.json`; `docs/phase2/research/MODELS.md`; E1 |
| 3 | Improved retrieval | **Partial**: Hit@8 15% → 43% (split A), 23% → 55% (split B, previous library); target 85% not met | `ananta/search/`; E3–E6 |
| 4 | Expanded, validated corpus | **Partial**: +34 editions, +51,148 passages; only 3 new editions are quotable in conversation; complete-and-validated works unchanged (138) | `corpus/`; `docs/phase2/research/COVERAGE.md` §0; `docs/ingest/QUALITY_GATE.md` |
| 5 | Philosophical knowledge infrastructure | **Delivered**, AI-written and AI-checked, not reviewed by a scholar | `knowledge/`; `knowledge/phase2/SPEC.md`; E2 |
| 6 | Conversational experience | **Partial**: PLAN stage, stances ("just listen", …), "What I understood", calmer UI; quality with a local model not judged | `docs/phase2/changes/orchestration.md`, `ui.md`; E7 |
| 7 | Private memory | **Partial**: built and tested with a stand-in model; quality with a real model not measured | `ananta/guide/memory.py`; `docs/phase2/changes/conversation-memory.md` |
| 8 | Voice | **Partial**: push-to-talk and local voices built; English recognition good (about 1 word in 20 wrong), Hindi about 1 in 3, Gujarati weak; nobody has listened to the output; not on a Mac | `ananta/voice/`; `docs/phase2/changes/voice.md`; `docs/AI_REPORT.md` §5.4 |
| 9 | macOS install | **Partial**: installer, hardware detection and tiers written; never run on a Mac; scripts syntax-checked only | `Install Ananta.command`; `docs/INSTALL.md`; `docs/phase2/changes/macos.md` |
| 10 | Secure iPhone access | **Partial**: pairing, local certificate, LAN-only listening, throttling built and audited; never run on an iPhone; does not remember the home network | `docs/IPHONE.md`; ISSUES PS2, PS4, PS5, U1 |
| 11 | Evaluation suite | **Delivered** | `eval/phase2/` (dev, holdout, holdout_safety, retrieval, harness, RUBRIC_ADDENDUM) |
| 12 | Reproducible benchmarks | **Partial**: resumable harness and scripts; the 7-system run did not finish (2 of 7 systems judged) | `eval/phase2/harness/`; E7; `docs/phase2/FINISH_EVALUATION.md` |
| 13 | Independent audits | **Delivered** (AI auditors; no human expert review) | `docs/phase2/audit/` |
| 14 | Representative transcripts | **Partial**: 3 scenarios chosen by a seeded rule fixed before scores (one per length band), for the two judged systems only; no Phase II local-model transcripts exist | `eval/phase2/results/scores/dev-S-p1ref.transcripts.md` |
| 15 | Coverage report | **Delivered** | `docs/phase2/research/COVERAGE.md` (§0 for Phase II) |
| 16 | Hardware report (measured vs estimated) | **Partial**: estimates and unknowns clearly labelled; no Mac measurement exists | `docs/phase2/HARDWARE_REPORT.md`; `scripts/validate_mac.sh` |
| 17 | Install and troubleshooting docs | **Delivered**, untested on a Mac | `docs/INSTALL.md`, `docs/TROUBLESHOOTING.md`, `docs/IPHONE.md` |
| 18 | Maintenance guide | **Delivered** | `docs/MAINTENANCE.md`; `docs/phase2/HANDOFF.md` |
| 19 | Limitations list | **Delivered** | `docs/phase2/LIMITATIONS.md` |
| 20 | Executive summary | **Delivered** | this file |
| 21 | Beginner guide | **Delivered**, untested on a Mac | `docs/BEGINNER_GUIDE.md` |

## 6. What to do next

1. Install on a Mac with 24 GB or more and run `scripts/validate_mac.sh`; send back the report.
2. Finish the evaluation there, above all the Phase II system with the Mac's default model (`full-g26`), all
   systems judged in one design (`docs/phase2/FINISH_EVALUATION.md`), then run the locked conversation holdout once.
   Judge the retrieval holdout's unjudged items (a pool round) before quoting its score as more than a lower bound. Until then, do not rely on Ananta's local
   replies for serious decisions; read its sources.
3. Have a mental-health professional review the safety texts, and a scholar of each tradition sample the reading
   notes.
4. Consider the optional external model only with open eyes: it sends the conversation to Anthropic, costs money,
   and its own quality inside Ananta was not measured.

## 7. Phase I record (to 2026-12-04)

Kept for the record; several Phase I figures were corrected by the Phase II baseline audit
(`docs/phase2/audit/BASELINE_AUDIT.md` §1), and the corrected ones are given here.

- **Built:** a master catalog of 1,905 works with an acquisition status each; a library of 397 editions of 314
  works, 663,049 passages (80 editions, 47 works, 82,634 passages bundled); a doctrinal map (212 concepts, 30
  contested questions), 167 narrative notes, 8 study paths; 237 evaluation scenarios; 253 tests. Done by 21
  specialist agents and one integrating engineer (the brief asked for 40 teams). Audits: `docs/AUDIT.md`,
  `docs/FINAL_REVIEW.md`.
- **Conversation benchmark (15 scenarios, blinded Claude judges, `eval/results/REPORT.md` §1):** Claude reference
  with the pipeline 83.4, 14 of 15 passed; Gemma 4 12B with the pipeline 48.0, none passed. Under other judges the
  same 12B transcripts scored 57.0 against 22.5 for the model alone, which failed critically in 8 of 15. The
  reference was a Claude agent, not the shipped API path (BASELINE_AUDIT D12).
- **Retrieval of expert-named verses:** 14.6% of 199 scenarios with only what the app has (19.1% with the
  scenario author's question as an oracle query; BASELINE_AUDIT F10b).
- **Safety screens alone, on a set later used three times for tuning:** 9 of 40 crisis messages reach the crisis
  level (20 of 40 flagged at some level).
- **Known text defects and copyright limits** carried into Phase II: see `docs/phase2/LIMITATIONS.md` §3.
