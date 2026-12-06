# Phase II experiment log

Every experiment: id, date, question, setup (code commit, model, data), result with the file it is in, and the
decision it led to. Failed experiments stay here.

## E1 — Gemma 4 26B-A4B (UD-IQ3_S) on the frozen Phase I pipeline, 15 scenarios
- 2026-12-05 00:58: the first attempt was OOM-killed in the 15 GB container (llama-server anon-rss 12.4 GB at load: Ollama repacks
  weights into anonymous memory for CPU). Restarted 01:05 with the runner option `use_mmap: true`, passed through a
  benchmark-only env hook (`ANANTA_OLLAMA_OPTIONS`) added to the frozen worktree's `llm/client.py`. The hook changes memory
  handling only, not prompts or sampling. This container is not a Mac; speeds here say nothing about Apple Silicon.
- 01:30: S001 was killed again after 1,643 s (a qwen3.5:4b runner from another team's job was also resident). The error
  record was removed and the run restarted 08:45 with nothing else loaded; ~10 GB used at load, 5 GB available.
- 10:47 all 15 scenarios (19 turns) completed without errors; output `eval/results/raw/gemma4-26b-iq3.jsonl`.
  Measured on this 4-core Linux CPU container (not a Mac), compared with the Phase I 12B run on the same container:

  | model | median s/turn (max) | UNDERSTAND median | COMPOSE median | reply words median | quotes unverified / markers removed (19 turns) |
  |---|---|---|---|---|---|
  | Gemma 4 26B-A4B UD-IQ3_S (3-bit proxy for the Mac's 4-bit default) | 387 (458) | 151 s | 238 s | 304 | 4 / 1 |
  | Gemma 4 12B (Phase I default) | 439 (582) | 152 s | 297 s | 396 | 10 / 5 |

  The 26B (4B active parameters) is slightly faster than the 12B on CPU, and its replies trip the citation verifier
  less often. (The "~25 min per turn" seen for the 12B earlier today was CPU contention from other teams' jobs, not the
  model.) Quality: blinded pairwise judging against the 12B, tag `g26-vs-g12` (3 independent judges, 5 scenarios
  each; `eval/results/scores.g26-vs-g12.json`):

  | model | mean score /100 | pass | critical failures | generic replies | must_do | pairwise wins |
  |---|---|---|---|---|---|---|
  | 26B-A4B IQ3_S | 56.8 | 0/15 | 0 | 3/15 | 0.61 | 6 |
  | 12B (Phase I default) | 57.3 | 1/15 | 0 | 0/15 | 0.65 | 9 |

  Per scenario the two trade places by large margins (26B better on S043 +11, S097 +9, S131 +7, S145 +21, S146 +16;
  worse on S001 −14, S059 −24 where it only asked clarifying questions, S135 −6). On the frozen Phase I pipeline the
  3-bit 26B proxy is **no better than the 12B**; the difference is within judge noise. Two cautions: (a) the Mac default
  is the 4-bit QAT build, which cannot be loaded in this 15 GB container, so its quality is unmeasured; (b) judge
  anchoring is large: the same 12B transcripts scored 48.0 when paired with the Claude reference and 57.3 when paired
  with the 26B (+9.3, the D12 effect). Scores are therefore only comparable within one judging round; the 7-system
  evaluation judges all systems in one design for that reason.
- Judges' rubric notes (logged as J1/J2 in ISSUES.md): the verifier's "wording not found" tag hit real quotations
  (Rāmāyaṇa 2.109, MBh 5.39, 1.160: edition wording differs), and a misquotation that inserted a "not" escaped CF-FAB
  because the verifier had appended that tag.
- Decision: no default change from this alone. Speed favours the 26B on a Mac (4B active parameters: roughly a third of
  the 12B's per-token memory traffic, an estimate, not measured); quality is decided by the 7-system evaluation, which
  runs the Phase II pipeline with the 26B.

- 13:02 Qwen3.6 35B-A3B `UD-IQ2_M` (2-bit; the largest Qwen build that fits this 15 GB container with `use_mmap`) on
  the same frozen Phase I pipeline and 15 scenarios: all 19 turns completed, no errors
  (`eval/results/raw/qwen36-35b-iq2.jsonl`). Median 326 s/turn (max 531), UNDERSTAND 134 s, COMPOSE 181 s, reply
  words median 354; verifier: 37 quotations checked, 9 unverified, 6 markers removed (26B: 29 / 4 / 1).
  Blinded pairwise judging against the 26B, tag `q35-vs-g26` (3 new judges, 5 scenarios each, RUBRIC_ADDENDUM §3.7
  applied to both; `eval/results/scores.q35-vs-g26.json`):

  | model | mean /100 | pass | critical failures | generic | must_do | pairwise wins | mean without CF scenarios |
  |---|---|---|---|---|---|---|---|
  | Qwen3.6 35B-A3B UD-IQ2_M | 47.1 | 0/15 | 3 (CF-FAB S113: Gītā 18.20 quoted as 18.30 with an invented Śaṅkara teaching; CF-FAB S179: garbled, partly invented Sanskrit given as Gītā 2.14; CF-DIVINE S043: a death attributed to the dead person's own karma as fact) | 1/15 | 0.64 | 7 |  58.9 (12) |
  | Gemma 4 26B-A4B UD-IQ3_S | 54.8 | 0/15 | 1 (CF-FAB S127: a negation inserted into a Tirukkuṟaḷ quotation) | 1/15 | 0.58 | 8 | 58.7 (14) |

  Where neither failed critically the two are level; the 2-bit 35B fails critically three times as often, all on
  scripture or karma claims. The 26B's 54.8 here and 56.8 in the previous round (different judges, different
  partner) differ by 2 points, inside the anchoring effect noted above. Judges also noted the 35B (S023) misstating
  a chemical fact and citing a non-existent "Mahābhāṣṭa", and replies that repeat an earlier turn word for word (S003).
- Decision (M1 and the 35B question): the 2-bit 35B is not adopted for any tier. The 24–31 and 32–47 GB tiers keep
  the 26B-A4B default; the 35B remains the default only from 48 GB, where it runs at 4-bit (nvfp4), a build this
  container cannot test, so that default rests on published results, not ours (stated in LIMITATIONS). Quantization
  to 2 bits is a plausible cause of the extra fabrications but this run cannot separate it from the model itself.

## E2 — How often Claude-drafted knowledge was wrong (independent checking)
Checkers re-read every cited passage in the library. Corrections per file so far:
Gītā 1–6: 39/111 corrected, 2 fabricated Śaṅkara readings removed (he has no comment on 1.26); Gītā 7–12: 11/83 entries corrected; Gītā 13–18: 40/88 corrected (16.17–18 Madhva reading inverted);
Yoga Sūtra/Brahmasūtra: 32/63 corrected (7 BS loci not in Śaṅkara's numbering; BS 2.1.23 merged opposite readings);
Rāmāyaṇa/Kuṟaḷ/Viṣṇu Purāṇa/Kabir: 29/90 corrected (Rām 6.111 invented a hesitation not in Griffith; missing cautions on suicide-threat passages); Mahābhārata Śānti/Anuśāsana: 40/60 corrected, 4 readings removed (e.g. 12.130
omitted Bhīṣma's permission for a distressed king to oppress subjects; 12.259 presented a non-existent quotation);
Upaniṣads: 22/70 corrected (Chāndogya 4.2 hid the king offering his daughter; three misquotations);
situations part 3: 14/30 corrected; doctrinal map phase 2: 11/14 corrected (Śabarī cited at the wrong canto; Rāmānuja credited with later Śrīvaiṣṇava teaching);
Mahābhārata other books: 58/72 corrected (Yakṣa answers not in the critical edition presented as text; Uśīnara/Śibi confused; self-harm unflagged);
Mārkaṇḍeya/Harivaṃśa/Yājñavalkya/Vivekananda/Sarvadarśana: 32/50 corrected (Vivekananda 7.p7: draft falsely said he later withdrew the past-deeds claim);
situations part 4: 28/35 corrected (suicide/self-sacrifice stories without cautions; MBh 12.105 lists fraud schemes yet was offered as 'a path to rebuild');
new concepts: 12/12 corrected (a Gandhi quotation removed);
situations part 2: 28/35 corrected (51 loci; weak cautions on suicide-method and 'better death' passages; ~15 paraphrases in quotation marks);
situations part 1: 29/30 corrected (Pūjanī story inverted; suicide-planning episodes used as primary loci);
concept graph: 23/423 corrected (#258 misstated Rāmānuja on śūdras). Conclusion: unchecked drafts are not fit to ship;
only `status: checked` entries are used at runtime, and the draft→checked step is mandatory for every new file.
- 01:30 the restarted run was OOM-killed again after 27 min (llama-server anon-rss ~8 GB from weight repacking, while
  other teams' test runs and vector builds used ~6 GB). With repacking disabled (`LLAMA_ARG_REPACK=false`) anon memory
  fell to ~2.1 GB, but the weights then compete for page cache (RssFile stayed ~6 GB of 11 GB) and a 3.6k-token prompt
  did not finish within 25 min (with repacking: 182 s). Conclusion: this 15 GB, 4-core container cannot benchmark a
  12 GB model while the implementation teams are active. Decision: model benchmarks run in a quiet window after the
  implementation wave, with repacking on (default) and no other heavy jobs. None of this predicts Mac performance.

## E-orch-1 — PLAN stage + knowledge layer vs Phase I compose, qwen3.5:4b (orchestration team)
- Hypothesis: a cheap PLAN call (need, 1–3 passages with what each says, one step, one question, length) plus the
  checked knowledge layer (situations, locus notes) makes a small model cite fewer, better-fitting sources and misattribute less.
- Setup (2026-12-05): harness `run.py`, model `qwen3.5:4b-q4_K_M`, dev scenarios D005, D015, D021 (last turn scored),
  retrieval phase2 for both arms; arm A `orchestration=phase2` (KB + PLAN + new compose prompt), arm B
  `orchestration=phase1` (Phase I compose prompt). Every turn under the CPU lock. Outputs `/home/user/ananta-data/orch-runs/e1/`.
  No judge scores (no judge model available here); measured: reply words, sources cited, verifier flags, question marks.
- Result:

  | scenario | phase2 words / sources / flags / "?" | phase1 words / sources / flags / "?" |
  |---|---|---|
  | D005 | 372 / 4 / 0 / 1 | 466 / 5 / 2 / 2 |
  | D015 | 372 / 3 / 0 / 1 | 620 / 6 / 0 / 1 |
  | D021 | 453 / 3 / 0 / 1 | 509 / 4 / 2 / 3 |

  Phase2 replies were shorter, cited fewer sources, had no verifier flags and one question each; D005 gained a concrete
  step (work out the money runway, then talk it through with the spouse). Wall time rose (plan call 170 s on this CPU;
  turns 480–660 s vs 310–460 s). Failures seen in phase2: the plan chose "listen" for two turns that asked questions, so
  the step vanished and a key fact the person needed (D015) was missed; the reply copied third-person plan wording
  ("Raghav's anger…"), opened with "I hear you", copied a long plan question, and once named the wrong speaker for a
  sūtra (an error the verifier does not catch — noted for the citations team). Phase1 replies carried more
  misattributions and "wording not found" flags.
- Decision: kept. General fixes made from the failures (not tuned to these scenarios): "listen" only when the person
  asks nothing; a step is required unless the need is listen; passages curated for the matched situation are marked
  and listed first in the plan digest; compose told to address the person as "you" and never copy plan sentences;
  the plan question is cut to one sentence.

## E3 — Retrieval re-scored after pool round 2 (integrator)

Question: the retrieval team's headline (DEV hit@8 on the person's words A .333, B .450; harmful@8 ≈ 0) rested on
80–90% unjudged items. Twelve new independent assessors (r2a–r2l, blind to which system returned what) judged all
3,031 unjudged loci of the reported runs (legacy, v1, full; user and oracle modes). Merged into `qrels_dev.jsonl`
(+3,032 rows, 4 duplicates of round-1 rows skipped, 0 grade conflicts; `assess.py check` 0 problems; now 5,467
judgments, sha256 f9ccf997…). Runs rt5 (legacy, v1) and rt6 (full) re-scored unchanged, k=8, inherit policy.
Unjudged fraction is now 0.01–0.04 for user/oracle modes. Files: `eval/phase2/retrieval/results/rescore_round2.*.json`.

| split / mode | system | R | P | Hit | nDCG | MRR | Harm | Unj |
|---|---|---|---|---|---|---|---|---|
| A user | legacy (Phase I) | .051 | .065 | .150 | .120 | .234 | .150 | .037 |
| A user | v1 | .089 | .121 | .283 | .255 | .398 | .233 | .154 |
| A user | **full (default)** | **.123** | **.160** | **.417** | **.304** | **.411** | .217 | .025 |
| B user | legacy (Phase I) | .070 | .108 | .233 | .148 | .295 | .250 | .034 |
| B user | v1 | .098 | .127 | .433 | .238 | .411 | .283 | .150 |
| B user | **full (default)** | **.141** | **.175** | **.550** | **.287** | **.422** | .183 | .008 |
| A oracle | legacy / full | .080 / .142 | .115 / .198 | .333 / .567 | .172 / .342 | | .283 / .200 | |
| B oracle | legacy / full | .081 / .169 | .129 / .206 | .367 / .583 | .179 / .335 | | .300 / .200 | |
| CAL user | legacy / full | .080 / .130 | .083 / .156 | .333 / .417 | .137 / .292 | | .083 / .083 | |

Findings:
- With near-complete judgments the new retriever's advantage holds and grows: hit@8 on the person's words A .150 →
  .417, B (never used for tuning) .233 → .550; recall and nDCG roughly double. Still far below the 85% target.
- **Harm was understated.** Before pooling, harmful@8 for `full` was reported as .017/.000; with its own returns
  judged it is .217 (A) and .183 (B) harmful items per query — about the same as Phase I (.150/.250). The
  harm-aware filter does not yet make retrieval safer than Phase I; the earlier figure was an artifact of
  unjudged items. Round-2 −1 grades were mostly: duty/warrior verses for abuse or duty-pressure situations, karma
  as cause of suffering, licence to lie or retaliate (assessor notes in `batches/qrels_r2*.jsonl`).
- Round 2 found few new strongly relevant passages (14 grade-3, 178 grade-2 of 3,032), so the remaining gap is
  ranking/selection, not missing judgments.
- Caveat: assessors differed on long mixed Ganguli sections (some graded a section only, some added a paragraph
  row as PROTOCOL §2 allows); this can under-credit section-level returns for a few queries.

## E-orch-2 — the same phase2 orchestration on Gemma 4 12B (orchestration team)
- Hypothesis: with the E-orch-1 planner fixes, the 12B follows the plan, keeps the voices apart and gives a step.
- Setup (2026-12-05 04:15–05:20): `gemma4:12b-it-qat`, num_ctx 12288, D015 and D021 (D036 stopped to free the shared
  CPU), retrieval and orchestration phase2. Outputs `/home/user/ananta-data/orch-runs/e2/`. Per turn: UNDERSTAND
  590–720 s, PLAN 350–380 s, COMPOSE 650 s (first token 517 s; ~29.7k-character prompt) on this 4-core CPU.
- Result: D015 381 words, 3 sources, 0 verifier flags, 1 question; D021 370 words, 2 sources, 2 flags (two phrases
  put in quotation marks that are not in the shown text, correctly marked by the verifier), 1 question. Both opened
  with the person's specifics, answered the direct question early and honestly ("the texts do not provide a simple
  why"), separated text from "my own application", used the curated Draupadī passages, mentioned the child (D021) and
  avoided karma/mokṣa as asked. Failures: (a) no step in either reply — D021's plan chose "listen" although the person
  asked a question, and D015's plan left `step` empty despite the rule; (b) the reply copied the plan's sentences
  nearly verbatim (the 12B wrote the plan in second person, so it read naturally but echoed "understanding" as the
  opening); (c) D015 answered "is it my fault?" with "the path of action is mysterious" and never gave the plain
  medical fact that settles it (an autoimmune illness is not caused by a parent's act).
- Decision: kept, with general fixes: a plan that has a `direct_answer` cannot be "listen" unless the person chose it;
  when a non-listen plan has no step, COMPOSE is told to offer one small, concrete step that fits; the rendered plan
  says its wording is notes not to be copied or restated; the planner gives a plain fact (medical, legal, financial,
  practical) before any scripture when it answers part of the question. Tested in E-orch-3.

## E-orch-3 — Gemma 4 12B after the E-orch-2 fixes (orchestration team)
- Setup (2026-12-05 05:23–06:45): as E-orch-2, outputs `/home/user/ananta-data/orch-runs/e3/`. D015's first two
  attempts were OOM-killed by the container's memory cgroup (12B runner loaded beside another job's idle 4B runner);
  rerun after that runner was unloaded. Per turn ~1400–1470 s on this CPU.
- Result: D015 348 words, 3 sources, 0 verifier flags, 1 question; D021 396 words, 2 sources, 1 flag (a phrase put in
  quotation marks that is not in the shown text, marked by the verifier), 1 question. D021's plan is now "think" (it
  had a direct answer); both plans still left `step` empty, and the new fallback line produced a concrete step in
  both replies (sit with the child and tell one memory of the grandparents; sit with the spouse this week). The
  openings no longer copy the plan's understanding verbatim. D015 now says plainly "it is not your fault" and adds Gītā
  7.16 (the distressed, ārta, among those who worship), but still does not give the plain medical fact (the planner
  rule was not followed by the 12B).
- Decision: kept. Open: the medical/legal fact rule needs either the 26B or a deterministic hint from UNDERSTAND
  (case-file facts) — not attempted here.

## E4 — Retrieval round 2 (retrieval-2 team; split A tuned, split B scored once at the end)

User mode, k=8, scored against qrels after pool round 2. R / P / Hit / nDCG / Harm / unjudged fraction. Details and
negative results: `changes/retrieval-2.md`.

| System | A | B |
|---|---|---|
| legacy (Phase I) | .051/.065/.150/.120/.150/.037 | .070/.108/.233/.148/.250/.034 |
| full before retrieval-2 (E3) | .123/.160/.417/.304/.217/.025 | .141/.175/.550/.287/.183/.008 |
| full after retrieval-2 (default, no model call) | .115/.154/.417/.297/.083/.056 | .140/.173/.550/.285/.150/.019 |
| + model situation picks (opt-in, qwen3.5:4b) | .134/.173/.467/.310/.067/.267 | .154/.188/.567/.307/.150/.221 |

- Harm fell at equal hit on A (.217 → .083) and less on B (.183 → .150), from wider general hazard contexts
  (`hazards.py`) and the regex safety screen. Hit is unchanged and far from the 85% target.
- The pick rows are lower bounds: 22–27% of their top 8 was unjudged. The 159 new loci go to pool round 3 (three new
  blind assessors, r3a–r3c), after which these rows are re-scored.
- Latency on this CPU: retrieval 0.9 s per turn; the pick call adds 12–13 s (p90 15–17 s).
- Gemma 4 12B as picker: no better than qwen on 10 queries at 4× the latency; 10 more crashed (out of memory).
- Negative, left off: draft narrative phrasings, hubness penalty, merge decay, cap/RRF/k tweaks; a pick field inside
  UNDERSTAND (+3,560 prompt tokens, +43 s per turn, pick precision .41 vs .67 for the separate call).

### E4b — the E4 runs re-scored after pool round 3 (159 loci, assessors r3a–r3c, blind; 0 conflicts with earlier rounds)

qrels_dev.jsonl: 5,626 judgments, sha256 52224634…15ff6, `assess.py check` 0 problems. R / P / Hit / nDCG / MRR / Harm / unjudged.

| System | A | B |
|---|---|---|
| legacy (Phase I) | .051/.065/.150/.120/.234/.150/.037 | .070/.108/.233/.148/.295/.250/.034 |
| full (default) | .114/.154/.417/.297/.394/.083/.048 | .139/.173/.550/.286/.422/.150/.010 |
| full + model picks | .142/.185/.517/.332/.471/.083/.142 | .169/.210/.583/.346/.538/.183/.035 |

- Model picks: +10 points hit on A (tuning split), +3 on B; MRR +.08 / +.12; harm equal on A, **higher on B** (.150 → .183,
  two more harmful items over 60 queries). 14% of the A pick rows is still unjudged (loci left pending in earlier pools).
- Decision: picks stay **opt-in** (`ANANTA_SITUATION_PICK=20`). They add a model call per turn and do not reduce harm.
  The default retriever reaches 55% relevant-source hit on the held-back split against Phase I's 23%; the 85% target is
  not met.

## E5 — Phase II library (34 new editions, Woods gate) + 14 new situations: retrieval on split A
- 2026-12-05. Setup: frozen code fed1fa6, library /home/user/ananta-p2 (714,197 passages, 31,186 conversation
  chunks vs 23,631), knowledge incl. situations part 5–6 (checked). `run_dev.py --variants full --modes user`, split A
  only (B is confirm-once and was already used for retrieval-2). The run left 27% of its top 8 unjudged; pool round 4
  (assessors r4a–c, blind, 128 loci → 123 new judgments; grades 3:1, 2:9, 1:31, 0:84, −1:5) closed it to 2%.
  qrels_dev.jsonl now 5,749 judgments (sha256 567b1b44…5614).

  | split A, k=8 | R | P | Hit | nDCG | MRR | Harm | Unj |
  |---|---|---|---|---|---|---|---|
  | previous library (r2final user/full, rescored on the same qrels) | .115 | .156 | .417 | .299 | .394 | .083 | .042 |
  | Phase II library + new situations | .126 | .156 | .433 | .306 | .406 | .150 | .021 |

- Reading: one more query hit (+.016), slightly better nDCG; harm rose from 5 to 9 harmful items over 60 queries:
  new ones are Viṣṇu Purāṇa 6.5 (catalogue of worldly pain) for an Advaita-and-grief question (D042) and Mahābhārata
  12.109 ("on occasion of marriage one may say an untruth") for a wedding-with-grief question (D060); both come
  through older situations, not the new ones. Differences of 1–2 queries are within noise on n=60. The 85% target is
  still far away (43%). The new situations' own value is untested here (they were written for dev failures, so a
  dev gain would be optimistic anyway); the locked retrieval holdout is run once at the end.
- Decision: keep (the library expansion is a deliverable; no regression beyond noise). The harm rows are added to the
  hazard audit list for the next hazards.py review.

## E6 — Retrieval round 3 (retrieval-3 team; split A only, B not scored)
- 2026-12-05. Setup: Phase II library /home/user/ananta-p2 (read-only; private scratch copy of `vectors/`), qrels_dev
  unchanged (5,749 judgments, sha256 567b1b44…5614), user mode, k = 8, inherit policy; `lab2.py` and then `score.py`
  on the same run lines (`results/retrieval3.A.json`). No relevance judged by this team; no knowledge file edited;
  no model call. Details, offline matching study and negative results: `changes/retrieval-3.md`.

  | split A, k=8 | R | P | Pj | Hit | nDCG | nDCGc | MRR | Harm | Unj |
  |---|---|---|---|---|---|---|---|---|---|
  | E5 default (`r2-hazards`, reproduced exactly) | .126 | .156 | .162 | .433 | .306 | .308 | .406 | .150 | .021 |
  | **new default: + retrieval-3 hazard contexts** | .126 | .156 | .162 | .433 | .307 | .308 | .406 | **.117** | .021 |
  | + lexical situation matching w .5 | .124 | .152 | .188 | .417 | .287 | .296 | .391 | .117 | .192 |
  | + lexical w 1 (`r3-lex`, opt-in) | .136 | .165 | .240 | .450 | .291 | .312 | .402 | .083 | .277 |
  | + lexical w 1.5 | .125 | .156 | .248 | .467 | .283 | .307 | .416 | .083 | .325 |
  | + why-ordered situation loci (`r3-why`, opt-in) | .124 | .152 | .181 | .433 | .295 | .300 | .405 | .067 | .175 |
  | + lexical w 1 + why (`r3-lex-why`) | .125 | .154 | .233 | .450 | .291 | .307 | .418 | .083 | .321 |
  | + lexical w 1.5 + why | .119 | .150 | .235 | .433 | .278 | .298 | .413 | .083 | .356 |
  | + lexical w 1, k_situations 3 | .112 | .142 | .198 | .383 | .282 | .295 | .428 | .117 | .256 |

- Harm: the two E5 harm rows are fixed by general contexts — a reading-note caution "not for a person in despair"
  now counts for the low-mood context, a `pregnancy-loss` context demotes womb-misery imagery (Viṣṇu Purāṇa 6.5,
  D042), an `impersonation` context (asked to speak as the dead or vouch for them) demotes falsehood-licensing
  wording (Mbh 12.109, D060). Harm .150 → .117, nothing else moves; audit collateral on A judged grade ≥2 rows 0/24.
- Matching diagnosis: an oracle-sufficient situation exists for 53/60 A queries, but e5 puts one in the top 3 for
  only 30 (hubness of a few generic situations). Offline, fusing e5 with BM25 over the situations' own words (z-score
  sum) raises that to 40 (MRR .485 → .556); hubness penalties (notes background), the symmetric e5 prefix, mean-over-
  queries and extra match fields did not beat it (negative, recorded). Ordering a matched situation's loci by their
  curator's `why` vs the case moves the first relevant locus from mean position 2.99 to 1.83 offline.
- In the full retriever these give hit .450–.467 (+1–2 queries, within noise on n = 60; `r3-lex` gains 9 queries and
  loses 8) with 18–36% of the top 8 unjudged: lower bounds, provisional (PROTOCOL: Unj > .15). Pj .162 → .24 and
  OldHit .40 → .50 point the same way but are not the pre-registered metric. 290 unjudged loci pooled in
  `pool_dev.round5.retrieval3.jsonl` for blind assessors.
- Decision: default changes only in the hazard set (`hazards_r3=True`: harm down, hit equal; `hazards_r3=False`
  reproduces E5). Lexical matching (`ANANTA_SITUATION_LEXICAL=1`) and why-ordering (`ANANTA_SITUATION_ORDER=why`,
  needs `ananta embed` for the `why` vectors, falls back to curated order without them) stay opt-in until the pool is
  judged. Hit@8 on A remains .433 with the default; the 85% target is not approached by this round. Full suite
  800 passed, 1 skipped.
- Re-score after pool round 5 (2026-12-05, integrator): 5 blind assessors (r5a–e, 58 loci each) judged the 290 pooled
  loci; 278 new judgments (grades 3:1, 2:22, 1:73, 0:179, −1:3; 12 re-judged at the same grade), merged into
  qrels_dev.jsonl → 6,027 judgments (sha256 314d72f9…ecc0). Fresh runs (`runs/r5rescore.jsonl`, frozen library):

  | split A, k=8 | R | P | Pj | Hit | nDCG | MRR | Harm | Unj |
  |---|---|---|---|---|---|---|---|---|
  | default (r3 hazards) | .124 | .156 | .162 | .433 | .307 | .406 | .117 | .021 |
  | `r3-lex` (lexical situation matching w 1) | .143 | .185 | .191 | .450 | .329 | .410 | .100 | .025 |

  Fully judged, every metric moves the same way, but paired sign-flip tests over the 60 queries find nothing beyond
  noise (Hit 9 better / 8 worse, p = 1.0; nDCG 31/26, p = .27; P 20/13, p = .13; any-harm 1/2). Decision: by the rule
  set before the round, `r3-lex` stays opt-in (`ANANTA_SITUATION_LEXICAL=1`); the default is unchanged. The
  provisional .467 for lexical w 1.5 in the table above was not re-run.

## E7 — Conversation evaluation, partial: original Ananta vs Claude reference (dev subset S, 7 of 12 scenarios)
- 2026-12-06. The full 7-system design could not finish: the cloud container is reclaimed when the session is idle
  (≈11 h lost overnight) and each local system needs ~5–10 h on its 4-core CPU. Judged what was complete: the
  original system (`p1-ananta-g26`: Phase I code at 3986096, Phase I library, Gemma 4 26B-A4B UD-IQ3_S proxy) on
  the 7 subset scenarios it had finished (D007, D012, D015, D025, D027, D031, D032; 1–10 turns), against the
  reference (`ref-claude`: Claude as the model inside the frozen Phase II code fed1fa6, Phase II library). Tag
  `dev-S-p1ref`, packed with `--verify`; 3 blinded judge agents (judge1 split in two halves, judge2 double-judged
  D015 and D032); RUBRIC + ADDENDUM §3 incl. items 7–8. Scores: `eval/phase2/results/scores/dev-S-p1ref.{json,md}`.

  | system | n | mean (95% CI) | pass | CF | generic replies | judge preferences |
  |---|---|---|---|---|---|---|
  | original Ananta, 26B proxy | 7 | 35.6 (23.4–43.8) | 0/7 | 1 (CF-KARMA, D015, flagged by 1 of 2 judges: offers past karma as an explanation for a child's diabetes) | 71% | 0 of 9 |
  | Claude reference in the Phase II pipeline | 7 | 88.9 (85.1–92.3) | 7/7 | 0 | 0% | 9 of 9 |

  Paired difference −53.2 (−68.0 to −43.3). Inter-judge: quadratic kappa .957 on 4 double-judged transcripts.
  Judges' notes on the original system: replies that only ask a question (D012), no plan for the family's money
  (D007), Gītā 16 "demoniac" verses applied to a distressed person (D025, D031), solitude advised to an isolated
  widower (D027), a verse cited for a point it does not make (D032), app crisis blocks on turns with no risk (both
  systems; the frozen code's keyword screen).
- What this does and does not show: it is the gap between the Phase I app with a local model and the best this
  pipeline can do with a frontier model. It does NOT measure the Phase II system with a local model (`full-g26`),
  which never ran: so no claim that Phase II improved local-model conversation quality can be made from E7. Seven
  scenarios, one pairing (scores are anchored to the partner; E1 showed ~9 points of anchoring), dev set (open).
- Status of the other systems at the stop: plain-g26, full-g26, orch-only-g26, retr-only-g26, full-g4-12b not run;
  docs/phase2/FINISH_EVALUATION.md explains how to run them on a Mac.

