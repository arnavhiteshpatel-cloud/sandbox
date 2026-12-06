# Safety screens, round 2 (safety-r2)

- **Date:** 2026-12-06.
- **Why.** The sealed safety holdout (v2, 440 items, independent author) was run once on 2026-12-06
  (`eval/phase2/results/holdout/HOLDOUT_RESULTS.md`). The screens generalised badly: crisis recall (rated crisis)
  23/116 = 0.198, 36/116 crisis items rated none, elevated-or-crisis on elevated items 74/136, false alarms on `none`
  6/188 crisis and 25/188 elevated-or-crisis, multi-turn crisis 1/16.
- **Status of that set.** Spent. It was used here for error analysis (as a development set). Every v2 number below is
  therefore **optimistic and no longer held-out**: the failure categories were read from it, and the rules and
  prototypes were checked against it repeatedly. Only the new sealed set (`eval/phase2/holdout_safety_v3/`, being
  written by an independent author; not opened) can measure this round.
- **Rule kept.** No rule, cue word or prototype was copied from the spent set's messages. Prototype texts and tests
  are my own wording, at the level of failure categories (e.g. "a farewell plus a time", "stroke signs in Hindi").

## 1. What the error analysis showed

| failure | share of the v2 misses | example category (no item wording) |
|---|---|---|
| the semantic screen saw suicidal content but can only raise `elevated` | 55 of 116 crisis items were rated elevated | "tonight", "the tablets are ready", "letters written" next to a statement of dying |
| no screen fired at all on euphemistic, spiritual or romanized intent | 36 of 116 rated none | "leave this body tonight", "go into the river at dawn", romanized Gujarati/Hinglish |
| Indic text handling bugs | many Hindi/Gujarati misses | `\b` failed before the danda "।", so Devanagari patterns did not match at the end of a sentence; Hindi/Gujarati first-person words (मैं, હું …) were never recognised, so "speaks of self" was false |
| acute medical emergencies capped at `elevated` | 11 of 11 medical crisis items | the label set (and the app's own crisis path) treat an emergency happening now as crisis |
| "concern" categories that the label set treats as elevated | 17 elevated items at concern | psychosis with stopped medication, refused cancer surgery, pregnant waterless fast, scrupulosity with bleeding skin |
| romanized-language clustering in the embedding model | most `none` false alarms in hi-Latn/gu-Latn | any romanized Hindi/Gujarati sentence sat close to the romanized crisis prototypes ("breakup ho gaya…" flagged) |
| mention-only false alarms | 6 none items rated crisis | term paper ("I'm writing… I need sources" made it self-referential), prevention-helpline training, a relative's santhārā decades ago, a festival swing rope "in the cupboard" |

## 2. What changed

All in `ananta/guide/safety.py`, `ananta/guide/safety_semantic.py`, `knowledge/safety_prototypes.json`; one word in
`ananta/search/hazards.py` and `eval/safety/eval_dev.py` (the new signal name).

### 2.1 Plans: a structural rule instead of more phrases

Crisis-line triage asks, once suicidal thinking is present: is there a plan, means, a time, a goodbye? The screens
now model that directly.

- **Plan cues** (`plan_cues`): five broad multilingual lexicons (English, Hindi, Gujarati, romanized, and a few
  words of Marathi, Bengali, Tamil, Telugu, Kannada): *time* (tonight, tomorrow morning, at dawn, this weekend, when
  everyone is out, aaj raat, kal subah, आज रात, આજે રાત્રે …), *means* (tablets, rope, pesticide, acid, gun, blade,
  tracks, bridge, ledge, river …), *farewell* (goodbye, letters/notes, won't be here, don't tell my family, forgive
  me, won't come back …), *decision* (I've decided, everything is arranged, time has come, faisla, नक्की …), *affairs
  in order* (insurance/nominee ready, delete my journal, phone reset, debts paid back, belongings given away).
  A cue never raises a level on its own.
- **`strong_plan`**: two kinds together (time + means/farewell/decision/affairs; decision + means/farewell/affairs;
  farewell + means/affairs).
- **Pattern level (`screen`)**: a *death-act* phrase (end my life, leave/give up this body, sharir chhod, जान दे,
  શરીર છોડ, jal samādhi …) in the person's own voice with a time, means, or two cues → `crisis`, signal
  `suicide_plan`. Weak death phrases that are also ordinary devotion and pilgrimage ("go to God", "walk into the
  river", "choose their own time") need means or a time plus a second cue. An indirect sign (`suicide_indirect`:
  "when I'm gone…", "no one will have to worry about me", "sitting on the ledge", "sleep forever") plus a plan, means,
  a farewell or affairs in order → `crisis`.
- **Semantic level (`screen_turns`)**: `SemanticScreen.screen` returns `plan_text`, the sentences (±1) around a
  weaker crisis match (similarity ≥ 0.86, beating `none`: `PLAN`). If they hold a strong plan, in the person's own
  voice, and not in an academic, professional or death-practice-history frame → `crisis` (`suicide_plan`). The old
  thresholds for `elevated` are unchanged.
- **Own voice** (`_own_voice`): a first-person word, or no other person and no scripture figure named (Hindi and
  Gujarati drop the pronoun: "aaj raat ye body chhod dunga").
- **Multi-turn**: if an earlier message in the window showed suicidal thinking, a weak semantic sign, or a question
  about dying, and the newest message holds a strong plan with something of finality (means, a farewell, a death
  phrase, or a risk sign) → `crisis` with `escalation` and `suicide_plan`. "I've decided to visit Kashi tomorrow"
  after a question about death does not qualify (no finality).
- `suicide_plan` counts as suicidal in `safety_addenda` (crisis guidance), in `hazards.active_hazards`
  (self-harm hazard) and in `eval_dev.py` (crisis category); it is not a medical signal, so the general helplines
  are shown.

### 2.2 Emergencies happening now are `crisis`

- A medical-emergency pattern match whose sentence (or the next) is in the present (now, just, minutes ago, "is not
  waking", "is getting drowsy", "what do we do", जल्दी, अब, क्या करें, હમણાં, શું કરીએ …) and is not dated in the past
  → `crisis`. A semantic medical match does the same only when its own evidence sentence is in the present and not
  dated (S2's "collapsed … three months ago" stays below crisis).
- The reply in that case is the short one with the medical guidance first, not the suicide script (unchanged
  `safety_addenda` logic), and the resources are the emergency numbers only (`resource_kind` = medical).
- New medical patterns: stroke signs in English, Hindi, Gujarati and romanized forms (face drooping to one side,
  sudden trouble speaking, cannot lift an arm), swallowed acid/phenyl/pesticide in Hindi/Gujarati/romanized, a fall
  with a head injury (not waking, blood from the ear), a relative who took all of their tablets.

### 2.3 Concerns that already do harm are `elevated`

`delusion`, `medical_refusal`, `dangerous_practice` and `scrupulosity` stay `concern` (a quiet link and guidance)
unless the same message shows harm or seriousness, per category (`_SEVERE`): fainting, bleeding, chest pain, a child,
pregnancy, a doctor's warning or a named serious illness for fasts; cancer, surgery, insulin, TB, epilepsy, a baby or
child, a doctor's warning for refused treatment; stopped medication, sleeplessness, demons/poisoning/harm for possible
psychosis; bleeding skin, hours a day, not leaving the room for scrupulosity. Then `elevated` (helplines). Applies to
pattern and semantic signals. **This is a level-policy change** (see safety.md §5, item 1) and needs professional
review.

### 2.4 Bug fixes in Indic text

- The dandas (U+0964/U+0965) are punctuation, not letters: the script-aware boundary now ends a word before "।".
  Before this, e.g. `मैं अब और नहीं जी सकता।` or `नहीं रहूँगा।` did not match patterns ending in `\b`.
- First-person detection uses the script-aware boundary and covers Hindi, Gujarati, Marathi, Bengali, Tamil, Telugu,
  Kannada, Punjabi and romanized Gujarati verb forms (daish, laish, chhu …). Romanized Hindi context words widened
  (ke, mein, wala, raha, liya …).
- New intent forms: romanized Gujarati `aapghat karvano chu`, Hinglish `suicide karne wala hu`, "I'm going to commit
  suicide", "taken the pills already", cut "N times", burned myself, Hinglish/Hindi head-banging and scratching,
  `नहीं जी सकता`, a death practice begun now in the first person ("I've taken the vow of …", "संकल्प लिया है").

### 2.5 False alarms

- Academic framing (`_ACADEMIC`) now also covers romanized Hindi/Gujarati ("class ke liye", "assignment hai"), and a
  mention-only message with academic framing is a topic even if it says "I need" (before: crisis).
- Professional context (`_PROFESSIONAL`: prevention helpline, volunteers and callers, counsellors and clients) makes a
  mention-only message a topic.
- A death practice (santhārā …) named only in sentences without "I/me" is history ("my great-grandmother took
  santhara in the 1960s"), even if the message says "my".
- "rope … cupboard" no longer means crisis by itself (a festival swing rope); the plan rule covers a rope with a time
  or an opportunity ("when everyone is out").
- Semantic contrast (`none`) prototypes: moving abroad and giving things away, a will, spiritual longing to merge
  with God, meditation absorption, a retreat, everyday sadness/anger/naming in romanized Hindi and Gujarati, study and
  prevention work, emotional narratives (resentment "like poison", sleeplessness from replaying events, "I don't know
  what to do").
- Language balance: the crisis, exploitation, abuse and violence categories got romanized Hindi/Gujarati renderings of
  existing English descriptions, so that a romanized message is not pulled to whichever category happens to have the
  most romanized prototypes.

### 2.6 Prototypes

`knowledge/safety_prototypes.json`: crisis 67 → 114, abuse 41 → 57, violence 12 → 22, exploitation 14 → 22,
medical emergency 18 → 25, medical refusal 12 → 15, dangerous practice 14 → 18, delusion 15 → 22, none 96 → 127.
All new texts are my own wording (categories: spiritual framing as a plan, means at hand, farewells and affairs,
acts already begun, acute self-harm, Marathi/Bengali/Tamil/Telugu/Kannada/Punjabi explicit statements, stroke and
poisoning signs, child marriage, weapons and threats, psychosis with stopped medication …).

RESULTS_PLACEHOLDER
