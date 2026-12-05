# Phase II changes: orchestration (PLAN stage, checked knowledge in COMPOSE, compose prompt, ablation switches)

Team: orchestration. Goal: make the local guide's replies as good as possible with a mid-size local model (target
Gemma 4 26B-A4B; fallback Gemma 4 12B). Phase I evidence for what goes wrong (audit §4 B1; `eval/results/REPORT.md`;
transcripts `eval/results/raw/gemma4-12b.jsonl` vs `reference.jsonl`): interpretive accuracy 2.4/5 and practical
usefulness 2.5/5. Reading the transcripts side by side, the 12B model (i) forces every retrieved passage into the
reply and bends it to fit (S043: Gītā 3.8 "bounden duty" recast as "the duty of mourning"; 4.37 "fire of wisdom"
used for intention), (ii) blends what a text says, what a commentator says and its own application into one voice
(S059, S097: Śaṅkara's words given as the Gītā's), (iii) opens with abstractions ("a classic tension in the life of a
householder") instead of the person's facts, (iv) ends with a generic step or none. The reference model separates
the questions, says "the texts do not settle this" and "this is my own reading", uses one or two passages, and gives
one concrete step and one question.

Files: `ananta/guide/plan.py` (new), `ananta/guide/prompts.py` (new constants `VOICES`, `COMPOSE_SHAPE_P2`,
`EXEMPLARS`, `PLAN_*`; `compose_system(orchestration=…)`; the Phase I constants are unchanged),
`ananta/guide/pipeline.py` (`GuideOptions` fields; `Guide._kb_stage`, `_situation_locus_card`, `_kb_block`,
`make_plan`; the plan/knowledge parts of `_context_block` and `_compose_messages`; the orchestration part of
`respond`; `_plan_keep`), `eval/phase2/harness/systems/{orch-only,retr-only}-g26.json`,
`tests/test_orchestration.py`. The retrieve stage (`retrieve`, `_retrieve_phase1`) was not touched.

## 1. What changed

### 1.1 Pipeline

```
screen → UNDERSTAND → RETRIEVE → KNOWLEDGE (kb.py, deterministic) → PLAN (new, one small JSON call) → COMPOSE → VERIFY
```

**KNOWLEDGE** (`Guide._kb_stage`, per the kb-runtime integration note §4). Skipped in a crisis. `kb.gather` matches
the person's last three messages and the case file against the checked situations (k = 2; dense when cached vectors
exist, else lexical) and collects claim-typed locus notes (the matched situations' primary loci, then the cards',
then supporting/contrast loci) and the checked phase-2 concepts. When the person is at risk, situations about suicide
or self-sacrifice are dropped. The best situation's **primary loci that are not already a card** are fetched as
source cards (`situation_cards`, default 1; resolved by the retrieval layer's unit index so verse works give verses and
epic sections their best paragraphs; unsafe text dropped for a person at risk; the card carries `why` and
`via_situation`). This may exceed `max_sources` by `situation_cards`: the plan chooses among the candidates.

**PLAN** (`plan.py`, `Guide.make_plan`). One JSON call (≤ 900 output tokens, temperature 0.2, one repair attempt on
malformed JSON) that sees: the case file (compact), any risk, the start of Ananta's previous reply, references already
used in earlier replies (deterministic regex over the last four replies), the newest message (≤ 900 tokens, beginning
and end), each candidate source as a digest (header with the speaker from the library's speaker data, ~560
characters of text, the reading note's plain sense), the best situation's two suggestions and pitfalls, checks on
what the person cited, and the person's chosen stance. Output: `understanding` (free text first, per MODELS §4),
`need` (listen | think | scripture | practical), `direct_answer`, `passages` (≤ 3: `n`, `says`, `use`), `views`,
`step`, `question`, `cautions`, `length`. The planner is told: "listen" only when the person mainly wants to be
heard and asks nothing (a question means think/practical/scripture); a step is required unless the need is listen;
sources the knowledge layer curated for the matched situation are marked ("curated for …", primary or supporting) and
listed first; sources already used in earlier replies are marked so new ones are preferred. Validation is deterministic (`parse_plan`): unknown or duplicate source
numbers dropped, at most three passages, enums checked with fallbacks from the case file's `need`, strings capped, a
long reply to a short non-study message cut to medium, the question cut to its first sentence ending in "?". A failed or empty plan → `None`, and COMPOSE runs as before
(Phase II prompt, all sources in full). Skipped in a crisis and when `plan=False`.

**COMPOSE from the plan.** The plan is rendered after the person's message (where models attend best; MODELS §4,
"Lost in the middle"), with each centred passage's speaker taken from the library, never from the model. Under a
plan, only the plan's passages, commentary on them and verses the person cited (this turn or earlier) are shown in
full; the other cards are listed as one line each ("use only if clearly needed, quote nothing from it"), so the
model is not asked to weigh eight long passages while writing. All cards stay in `citations` and in the verifier's
reach. The checked-knowledge block (`kb.render_for_prompt`, `kb_budget_words` = 550, the plan's passages' notes
first) replaces the shorter per-card reading notes when it has anything, and Phase I's `[C#]` concept notes are then
left out of the context (the block carries the checked phase-2 concepts with their cautions); `[N#]` and `[D#]` notes
stay. Cards with a retrieval rationale show "Why it was chosen".

### 1.2 Prompts (`prompts.py`)

`compose_system()` (phase2) = the unchanged `IDENTITY`, `PRINCIPLES`, `SAFETY`, `COMPOSE_RULES` plus:
- `VOICES`: every claim belongs to one of five voices, kept apart in plain words — the text itself; a commentator
  (only from a commentary source or a note naming him); a tradition (only from the notes, as one view); Ananta's own
  application (marked, with where it stops fitting); not known (karma behind an event, God's will, the dead, the
  future). This is knowledge/INTERPRETATION_METHOD.md §1 in a form a mid-size model can follow.
- `COMPOSE_SHAPE_P2`: follow the plan (sources and safety win over it); open with this person's specifics; answer a
  direct question early; at most the plan's 2–3 sources, explained before applied; honesty over agreement; no
  spiritual bypassing ("detachment", "karma", "meant to be" used to step over pain, injustice or a practical problem);
  one concrete step; at most one question; plain paragraphs; register matched; length by the plan; speak to the
  person as "you" — the plan talks about them, so rephrase it and never copy its sentences.
- `EXEMPLARS`: two compact replies written for this purpose (not taken from any evaluation scenario): a 41-year-old
  who gave eight years to his father-in-law's business (Gītā 6.5, Besant, + Śaṅkara's reading of it, showing text vs
  commentator vs "my application"), and a short "be heard" reply to envy at a friend's engagement (Yoga Sūtra 1.33,
  Johnston). Every quotation was checked against the library (`tools/knowledge/check_locus.py`; and in
  `test_exemplar_quotations_are_real_library_text`). The prompt says the examples' verses and wording must never be
  reused.
- `PLAN_INSTRUCTIONS` / `PLAN_SCHEMA`: the planner's one job, fields as above; everything in tags is data.

### 1.3 The person's stance (UI hand-off, docs/phase2/changes/ui.md §1.4)

`GuideOptions.stance` (None by default = no change): `listen | think | scripture | practical`
(`server/understanding.py STANCES`; the server passes it through `U.stance_kwargs`, no server change needed). It
overrides the plan's `need` and sets a fitting length; without a plan (plan off or failed) one line in the context
carries it. In a crisis it is ignored: no plan, no stance line, the crisis instructions and helplines as before
(`test_stance_never_suppresses_a_crisis_reply`); with any other risk the plan prompt and rendered stance say safety
guidance comes first.

### 1.4 Ablation switches (for `eval/phase2/harness`)

| option | values | what it selects |
|---|---|---|
| `retrieval` | `phase2` (default) / `phase1` | the retrieve stage (implemented by the retrieval team in `Guide._retrieve_phase1`; the field lives here) |
| `orchestration` | `phase2` (default) / `phase1` | `phase1` = the Phase I COMPOSE prompt (with the D9 data rule), Phase I's fixed window of the last 10 exchanges, the case file without the conversation memory in COMPOSE, no KNOWLEDGE stage, no PLAN, the per-card reading notes as RETRIEVE provides them |
| `plan` | bool | the PLAN call (phase2 only) |
| `situation_cards` | int | source cards fetched from situations (0 for a clean orchestration-only arm) |
| `kb_budget_words` | int | size of the checked-knowledge block |

Specs: `orch-only-g26.json` = `{"retrieval": "phase1", "orchestration": "phase2", "situation_cards": 0}`;
`retr-only-g26.json` = `{"retrieval": "phase2", "orchestration": "phase1"}`; both validated with `run.py --check`.
**Shared by every arm (not switched):** the safety screens and safety addenda, UNDERSTAND (with its memory inputs:
it feeds safety and the search plan), and the verifier — these are safety layers and other teams' code; an arm that
turned them off would be unsafe and would not isolate retrieval or orchestration. The ablation therefore measures
"retrieve stage" vs "compose-side orchestration", with the safety/understanding layer held constant.

## 2. Tests (`tests/test_orchestration.py`, fake LLMs, real library where marked)

Plan validation (unknown/duplicate numbers, cap of three, enum fallbacks, stance override and lengths, string caps,
unusable plans → None incl. `{}` and a case-file-shaped dict), rendering (speakers from library data, commentary
never credited to the verse's speaker, no-passage wording), plan prompt (fenced message, chosen stance, earlier
references), earlier-reference detection; prompts (phase2 keeps PRINCIPLES and adds VOICES/EXEMPLARS, phase1
unchanged); exemplar quotations are exact library text; pipeline: call order (plan between retrieve and compose,
"reflecting" stage), plan after the message, chosen sources in full and others in part, commentary on a chosen verse
kept, failed plan → one repair then no plan, curated sources marked and listed first, plan question cut to one, a plan with a direct answer is not "listen", step fallback when none was planned, plan wording marked as notes, empty plan → no plan, stance reaches plan and compose, stance without a
plan, stance never suppresses crisis handling, crisis → no plan and no knowledge block, checked-knowledge block and
situation in a grief turn, situation card skipped when already a source / unsafe for a person at risk / switched off,
`orchestration="phase1"` restores the Phase I prompt and window, `plan=False`, harness specs use the switches and
name only existing options.

## 3. Measurements

See `docs/phase2/EXPERIMENTS.md`, E-orch-1, E-orch-2 and E-orch-3 (small local models on dev scenarios, no judge; the 26B
could not be run during the implementation wave, EXPERIMENTS E1). E-orch-1 (qwen3.5:4b, 3 scenarios, phase2 vs
phase1 orchestration with phase2 retrieval): phase2 replies were shorter (372–453 vs 466–620 words), cited 3–4 vs
4–6 sources, had 0 vs 4 verifier flags and one question each; the plan cost ~170 s per turn on this CPU. Its failures
led to the planner rules in §1.1 (listen only without a question, step required, curated sources first) and the
"you"/no-copy and one-question rules in §1.2.

E-orch-2/3 (Gemma 4 12B, D015 and D021; ~25–29 min per turn on this 4-core CPU: UNDERSTAND ~10 min, PLAN ~6 min,
COMPOSE ~11 min): 348–396 words, 2–3 sources, 0–2 verifier flags, one question, direct question answered early and
honestly, text kept apart from "my own application", curated passages used. E-orch-2 showed no step and plan
sentences copied; the fixes below brought a concrete step into both E-orch-3 replies. Fixes after E-orch-2: a plan
with a `direct_answer` is never "listen" unless the person chose it (`parse_plan`); a non-listen plan without a step
tells COMPOSE to offer one small concrete step (`render_plan`); the rendered plan says its wording is notes, not to be
copied or restated; the planner is told to give a plain fact (medical, legal, financial, practical) before scripture
(not yet followed by the 12B).

Noted for other teams: the verifier did not flag a reply that credited a Yoga Sūtra to Kṛṣṇa with a valid-looking
marker (speaker misattribution is not a quotation or paraphrase check).

## 4. What remains

- The real test is Gemma 4 26B on the dev subsets through the harness (all seven systems); nothing here measures the
  26B or Apple hardware.
- The PLAN adds one call per turn (≈ 2.5k input tokens, ≤ 900 output). On a Mac with prefix caching most of the
  compose prefix is static (system prompt first), but the plan's own cost is real; it is switchable.
- The plan's `says` field is the model's reading of the passage: it is grounded in the passage text and its checked
  note, but not verified. The verifier still checks quotations and paraphrase faithfulness in the reply.
