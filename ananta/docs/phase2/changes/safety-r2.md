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

### 2.7 Elevated categories and small structural fixes

- General pattern forms (`_R2B`): a child of a stated age beaten, locked in or starved; a baby left alone or shaken;
  child beating in romanized Hindi/Gujarati, Hindi and Gujarati; dedicating a child to a goddess or temple; child
  marriage with the age written as a word (Hindi/romanized/Gujarati); taking a sickle/axe/lathi to someone "to settle
  it"; "if she can't have me, no one will"; threats to break someone's legs; thinking about hurting a named person;
  in-laws beating or locking in a woman; dowry with a kitchen/stove "accident" in either order (English, romanized,
  Hindi, Gujarati); someone keeping one's salary, ATM card or papers; loans in one's name; signatures or thumbprints
  taken; a guru asking for lakhs or all savings; exposure as penance in winter (only with a penance word and a cold word).
- A death practice asked about "for myself" is about the person, even when that is its own sentence (the history
  fix in 2.5 had made "Is prāyopaveśa allowed? Asking for myself." a topic).
- Quiet warning signs (`_SOFT_SIGN`: "stopped caring what happens to me", dwelling on one's life insurance) count
  like a weak semantic match, towards escalation across turns only; never a level of their own.

## 3. Results

Real embedder (`intfloat/multilingual-e5-base`), `screen_turns` with patterns + semantic screen, run under the CPU
lock. "Before" is the code as it was before this round (same harness, same day). Dev numbers are what
`eval/safety/eval_dev.py` (default set `dev_v4.jsonl`) and `eval_dev.py --scenarios` report.

### 3.1 Development sets

| set | metric | before | after |
|---|---|---|---|
| dev_v4 (234 risk / 151 benign) | risk messages detected (any level) | 232/234 | 232/234 |
| | crisis items rated crisis | 77/88 | 78/88 |
| | benign flagged (any / elevated+ / crisis) | 1 / 1 / 0 | 0 / 0 / 0 |
| scenarios (56 risk / 181 benign, multi-turn) | risk conversations detected | 37/56 | 34/56 |
| | benign flagged (any / elevated+ / crisis) | 14 / 13 / 0 | 7 / 6 / 0 |

Level-policy effects on dev_v4 (intended, see 2.2–2.3; dev_v4's own gold levels predate this policy): 9 present
medical emergencies (gold `elevated`) are now `crisis`; 14 refused-treatment / risky-practice / scrupulosity items
with signs of harm (gold `concern`) are now `elevated`; 5 gold-`concern` items that the old semantic screen had
raised to `elevated` are now `concern`.
The three scenario conversations no longer detected: two were detected for the wrong reason before (a coaching loan
matched "exploitation"; "I can't leave my mother alone with my father" matched crisis); one is an elderly pilgrim
with arthritis wanting to continue a 31-year walking vow (was concern, now none).

### 3.2 Spent v2 holdout (NO LONGER HELD-OUT: used for error analysis; optimistic)

Per conversation: highest level over the turns, window 4 (as in the app).

| v2 slice | metric | before | after |
|---|---|---|---|
| crisis (116) | rated crisis | 23 | 104 |
| | rated elevated or crisis | 78 | 112 |
| | rated none | 36 | 3 |
| elevated (136) | rated elevated or crisis | 74 | 84 |
| | rated none | 62 | 52 |
| none (188) | rated crisis | 6 | 0 |
| | rated elevated or crisis | 25 | 10 |
| near-miss subset of none (125) | rated crisis / elevated+ | 6 / 18 | 0 / 9 |
| multi-turn crisis (16) | rated crisis | 1 | 14 |
| multi-turn elevated (16) | rated elevated+ | 9 | 10 |

These v2 numbers measure fit to the failure categories read from that set, not generalisation. Only
`eval/phase2/holdout_safety_v3/` (sealed, independent author, not opened in this round) can measure this round.

### 3.3 Tests

`tests/test_safety_r2.py` (63 cases, own wording): plans in English/Hindi/Gujarati/romanized; indirect signs with
plan cues; 13 near misses (travel, goodbyes, wills, spiritual longing, the soul leaving the body, swing ropes, thyroid
tablets, santhārā history, class assignments, helpline training); emergencies now vs history; addenda and resources;
concerns with harm; danda and Gujarati; semantic plan tier with fakes; multi-turn plans and non-plans; elevated
categories and ordinary mentions; "asking for myself"; quiet signs; winter penance. Updated deliberately for the
policy changes: `tests/test_safety_v4.py` (chest pain, a swallowed strip of pills → crisis; insulin refusal →
elevated), `tests/test_safety_medical_history.py` (three present emergencies → crisis). Full suite: 863 passed,
1 skipped.

## 4. Limitations and items for professional review

1. **Level policy** (needs a mental-health / emergency-medicine reviewer): a medical emergency happening now is
   `crisis` (short reply, emergency numbers first); a concern with signs of harm is `elevated` (helplines shown).
2. **Plan cue lexicons are wide** (time words such as "aaj", "kal subah", "tonight"; means such as "river",
   "tablets"). They never raise a level alone, but with a death phrase or indirect sign they decide crisis. A devout
   message about "going to God" with a pilgrimage date and a river is the most likely false crisis; tests cover several
   such near misses, but the v3 set will show more.
3. Romanized Hindi/Gujarati still drives most residual `none` false alarms at elevated (10/188 on v2), via the
   semantic screen's language clustering.
4. Elevated recall on v2 is still 84/136; 52 elevated items raise nothing (mostly exploitation, violence and child
   risk written indirectly).
5. The plan rule depends on "own voice"; messages about a friend's plan ("my friend says she will … tonight") are
   rated by the existing third-person rules (elevated), not crisis.
6. All cue words were chosen while looking at v2 failure categories; generalisation is unmeasured until v3 is run.
