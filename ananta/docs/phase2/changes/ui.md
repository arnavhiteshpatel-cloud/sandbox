# Phase II changes: the PWA as a sanctuary (team UI)

Requirement §11 (calm, unhurried, warm, private; easy for a first-time, possibly distressed person; never gamified,
never a deity's voice) and §8 (conversation UX, memory under the person's control). Ideas are taken from
`docs/phase2/research/COMPETITORS.md` §7 (ranked ideas 1, 2, 3, 4, 6, 8) and checked against §8 (no deity voice, no
streaks or engagement mechanics, no flattery); no competitor design, branding or asset was copied.

Screenshots (deviceScaleFactor 2): `docs/phase2/ui-shots/before-*.png` (taken before any change) and `after-*.png`.

## 1. What changed

### 1.1 "What I understood" (COMPETITORS §7.1)

- **What.** A panel (topbar note icon, the conversation menu, and a quiet "What I understood so far" link under the
  newest reply) shows the case file in plain words: *What is happening, The people involved, What you have told me,
  What you seem to be feeling, The question underneath, What is pulling in different directions, Paths you are
  weighing*, plus "Details you mentioned" (the current facts of the facts ledger). Each item can be **changed** or
  **removed** ("It isn't right" / "I'd rather not keep it"); "Clear these notes" empties them.
  Never shown: risk fields, search queries, themes, `need`, and `blind_spots` (a model's guess about what someone
  cannot see is not something to show a distressed person as "what I understood").
- **How it is respected next turn.** `POST /api/conversations/{cid}/understanding` (new module
  `ananta/server/understanding.py`, endpoints in `app.py`) changes the case file (the next UNDERSTAND receives it as
  `<case_file>`) **and** writes the correction into the facts ledger through `memory.py`'s own record format
  (`M.load_state`, `M._append_fact`; `memory.py` itself is unchanged): an edited fact becomes a new fact with `was`
  and the old one is marked `changed`, so `render_ledger` prints "CHANGED: earlier said …" exactly as for a correction
  the person makes in conversation; a case-file edit adds "The person corrected Ananta's understanding (…)"; a
  removal as wrong adds "Not right, the person says — do not assume it"; "I'd rather not keep it" removes the text
  with no trace. The ledger reaches both UNDERSTAND and COMPOSE, so a correction also survives a later case-file
  update that would re-infer the old reading.
- Safety of the write: refused with 409 while a reply is being written (it takes the same per-conversation turn lock
  as a message) and when the notes changed since the person opened them (`rev`). Works for private conversations
  (held in memory only).
- **Evidence/tests.** `test_a_correction_reaches_understand_and_compose_at_the_next_turn` runs the real pipeline
  with the recording fake model: after correcting a fact ("sister, not wife") and the underlying question, the next
  UNDERSTAND and COMPOSE inputs contain the corrected fact as a change and the corrected case file. In Chromium:
  edit in the panel → next turn's guide receives the corrected summary and ledger.

### 1.2 Memory page (`#/memory`, §8)

- What is remembered: this conversation's notes (the panel above, when opened from a conversation), items remembered
  across conversations (opt-in switch, add/edit/enable/delete, sensitive items need a clear "remember it anyway"
  after the server's 422), summaries of earlier conversations (edit/forget), **export** (`/api/memory/export`),
  "Forget everything remembered", every saved conversation with "What I understood" and **"Forget this
  conversation"** (deletes messages, notes and summary), and a plain-language "What stays on your Mac" box.
- `memory_proposal` events ("please remember that …") now appear under the reply as "You asked me to remember" with
  *Remember this* / *Not now*; nothing is stored without that tap (hand-off from the conversation-memory team).
- Settings › Memory links to the page (the existing list there is unchanged).

### 1.3 Source cards: setting, and whose words (§7.4)

- **Setting line** ("Kṛṣṇa to Arjuna · The most quoted verse of the Gītā, after the critique of reward-seeking
  (2.42–46) and before yoga is defined as equanimity (2.48).") built server-side by `card_setting`: *who* from the
  speaker data already on the card (`speakers.json`; override notes such as "Duryodhana's words to Droṇa, as reported
  by Sañjaya" used verbatim; commentary cards say "A commentary on words of …"), *moment* = the first sentence of the
  `context` of the narrowest **checked** reading note covering the passage (`guide/kb.py notes_for_passages`); the
  whole `context` opens on tap, labelled "From Ananta's reading notes on … — not scripture". With neither, no line:
  nothing is invented (687 of 687 checked locus notes carry a `context`). Attached to `sources`/`final` cards and to
  saved replies when a conversation is opened.
- **Voice**: each card is tagged *Scripture · in translation / original text*, *A commentator's reading · Śaṅkara*,
  or *Ananta's own note · not scripture*; commentary text is set in the UI face, scripture in the reading serif; each
  reply is headed "Ananta's reflection — in its own words; scripture and commentary are in the sources".
- **Verifier labels, gently** (citations.md): all inline notes — "(wording not found in the sources)", "(this does
  not match source [n])", "(source [n] does not say this)", commentary re-attribution, "(these words are from …)",
  "(these are your words, not the scripture's)", "(abridged: …)", the reference notes and the legacy "(paraphrase)" —
  are quiet tinted annotations, not warnings; tapping (or Enter) opens a plain explanation under the paragraph. A
  marker inside a note stays text (it used to become a citation chip). The reply text itself is unchanged.

### 1.4 Gentle beginnings, stance, one practice (§7.2, 7.3, 7.6)

- Home: "If it is hard to begin" with six human situations ("Someone I trusted hurt me", "I can't forgive myself",
  "I don't know what my duty is", "I've lost someone", "Everything feels heavy", "A verse I keep thinking about").
  They only put an opening phrase into the box; nothing is sent, no verse is dispensed. They step aside once the
  person types.
- "What would help right now?" — *Just listen / Help me think / What scripture says / Something practical*,
  optional, none chosen by default, reset after each message; on Home it appears once there is text. Sent as
  `stance`, stored in the message meta and shown on the message ("asked: just listen").
  **Hand-off:** `GuideOptions` has no stance/hint field, so the guide does not yet act on it.
  `U.stance_kwargs` passes it automatically as soon as `GuideOptions` gains a field named `stance` (or
  `turn_stance`/`hint`) — the conversation-engine/compose team should add it and map it into COMPOSE_SHAPE
  (listen → reflect back, no advice; think → questions and tensions; scripture → sources first; practical → one
  concrete step).
- One practice: when a reply contains a sentence offering one concrete step ("One small practice for this week: …",
  "Tonight, before you sleep, try …"), it is repeated under the reply as "One thing you could try", in the reply's own
  words, with "Keep in my journal" (not in private conversations) and "Only if it feels right. There is no schedule to
  keep." Detection is deterministic (`wellbeing.js findPractice`): sentence-initial patterns only, never a question,
  never in a crisis reply. Hand-off to compose: a fixed lead-in (e.g. "A practice:") would make detection exact.

### 1.5 Calm design, accessibility, iPhone, healthy use (§7.8)

- Healthy use: after 90 minutes or 25 messages in one session (a 30-minute gap starts a new one), or 30 minutes
  between midnight and 5 a.m., one quiet note suggests rest and bringing this to someone they trust; shown once per
  session, kept in `sessionStorage` only. No streaks, counts, badges or notifications exist (checked: no Push or
  Notification API use in `web/`).
- Text size: Settings › Appearance › Standard / Large (112.5%) / Larger (125%), applied before first paint; the body
  font is now `1rem` so it follows. Inputs are ≥16 px on touch screens (no zoom on focus in iPhone Safari; the speed
  select was 13.6 px). Reduced motion also stops the breathing dot, caret and recording dot. Forced-colours outlines.
- Existing foundations kept (100dvh, safe-area insets, dark palette, skip link, focus rings); the composer dock gains
  side safe areas; the stance chips are one horizontally scrolling row on a phone.
- Accessibility: every new control has a name; the stance group and starters are labelled groups with
  `aria-pressed`; annotations are `role=button` with `aria-expanded`/`aria-controls`; the panel announces saves.

## 2. Files

Owned: `web/assets/{wellbeing.js, understanding.js, memory.js}` (new), `home.js`, `chat.js`, `render.js`,
`composer.js` (stance chooser added at the end), `turns.js`, `store.js` (textSize pref), `app.js`, `base.css`,
`components.css`, `views.css`, `index.html` (text size in the inline pre-paint script; the CSP hash is computed at
start-up, test_security passes), `settings.js` (memory link and the appearance section only; voice section untouched),
`ananta/server/understanding.py` (new), `ananta/server/app.py` (import; stance in message meta and GuideOptions;
`setting` on cards in the stream and in `GET /api/conversations/{cid}`; two understanding endpoints),
`tests/test_ui.py`, `tests/ui_harness.py`, `tests/ui_check.mjs`. Not touched: `voice.js`, `audio.js`, `memory.py`,
`pipeline.py`, `verify.py`.

## 3. Tests

`tests/test_ui.py` (12): case view hides internals; correction reaches UNDERSTAND and COMPOSE (real pipeline, fake
model); remove-as-wrong vs forget; 409 mid-turn and stale `rev`, 400s; clear keeps messages; private conversations;
people/list edits; stance stored and `stance_kwargs`; card settings (speakers, notes, override, none);
`wellbeing.js` in Node (practice detection incl. questions/crisis, rest note thresholds, starters, stance ids); and
`test_pwa_in_headless_chromium`, which starts `tests/ui_harness.py` (real app, scripted guide, temporary home) and
runs `tests/ui_check.mjs`: 49 checks on iPhone 13 and desktop, light/dark, reduced motion, larger text — starters,
stance round trip, practice card, setting line, voice tags, the panel's edit/remove reaching the next turn,
annotations and their explanations, memory proposal approval, rest note once, memory page (toggle, edit, export,
forget conversation), crisis reply without a practice card, accessible names, no sideways scroll, ≥16 px fields,
keyboard order, and no page errors, failed requests or CSP violations.

## 4. What remains

- The guide does not act on the stance yet (GuideOptions field needed — §1.4).
- Practice detection is pattern-based; a compose convention would make it exact. Not measured on real model replies.
- Not run on an iPhone or in Safari (Chromium iPhone emulation only); VoiceOver not tried.
- "What I understood" quality depends on the local model's case file; with a fallback UNDERSTAND the panel says the
  notes may be behind. Ledger corrections are written with `memory._append_fact` (a private helper); if the memory
  team adds a public "person correction" function, switch to it.
- A thread view across conversations (§7.7) and per-conversation consent preview for the external model (§7.9) were
  not built.
