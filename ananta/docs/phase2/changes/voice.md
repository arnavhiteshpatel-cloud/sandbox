# Phase II changes: natural voice

Team: voice. Requirement §10 "natural voice": speaking with Ananta should feel natural, calm and unhurried, fully
local and free, on Apple Silicon. **Everything here was built and measured in the Linux container (x86 CPU,
shared and heavily loaded). Nothing was run on a Mac or an iPhone.** Where a number is given, the place it was
measured is stated.

Files: `ananta/voice/tts.py`, `ananta/voice/README.md`, `web/assets/audio.js`, `web/assets/voice.js`, the voice
section of `web/assets/settings.js`, the `/api/tts` and `/api/tts/split` endpoints in `ananta/server/app.py`.
The guide pipeline is unchanged.

Tests: `tests/test_voice.py` (44 tests, text and server side, no model loaded) and `tests/test_voice_js.py`
(5 tests: `audio.js` run in Node with stubbed browser APIs, against the real `plan_speech`; skipped without
`node`). Run `PYTHONPATH=. python -m pytest -q tests/test_voice.py tests/test_voice_js.py`.

## 1. What changed

### 1.1 Pronunciation (speech copy only; displayed text is never changed)

- **Verse references spoken as words**: "BG 2.47" → "Bhagavad Gita, chapter two, verse forty-seven"; "18:66"
  (colon form), "Kaṭha Upaniṣad 1.2.20" (any "… Upaniṣad / Sūtra / Purāṇa / Saṃhitā" → chapter, section,
  verse), "verse 2.47" → "verse forty-seven of chapter two", and a **bare "2.47"** after "(", "in", "see", "at",
  "from", "cf." → "chapter two, verse forty-seven". Decimals before units ("2.5 hours", "3.5%") are left alone.
  *Why:* espeak read "In 2.47" as "two point four seven", and "18:66" as "eighteen: sixty-six" (measured on
  the phonemizer output before the change).
- **Brackets**: parentheses and stray square brackets become commas (a light aside) instead of being run on.
- **Lexicon**: +45 IAST entries (Bhagavān, Vidura, Droṇa, Prahlāda, Sāvitrī, śraddhā, vairāgya, sthitaprajña,
  saṃnyāsa, māyā, līlā, …) and +60 Kokoro IPA overrides; a test checks every IPA symbol against Kokoro's own
  vocabulary (an unknown symbol is dropped silently).
- **Generic IAST respelling**: an IAST word in neither lexicon now also loses its aspirates (ph→p, th→t, dh→d,
  bh→b, kh→k, gh→g). *Why:* "phaleṣu" was spoken "*f*aleshu", "rājadharma" as "raja-d-harma".
  Only words that carried diacritics are respelled; English words ("adhesive", "though") are untouched (tested).
- **Compounds** ending in dharma/karma/yoga/jnana/bhakti are split ("rājadharma" → "raja dharma").
- **Quoted Sanskrit in IAST** (`style="verse"`, e.g. "karmaṇy evādhikāras te mā phaleṣu kadācana") is
  transliterated to Devanagari (`indic_transliteration`, already a dependency) and recited by the Hindi voice,
  whose letter-to-sound rules have aspirated and retroflex consonants. `ANANTA_TTS_SANSKRIT_VIA_DEVA=0` turns
  this off. *Not listened to by a person* (no audio output here); see §3.

### 1.2 Prosody and pacing

- **`plan_speech(text, partial=False)`** replaces the internals of `split_for_speech` (which still returns the
  texts). Each chunk carries `kind` (`speech` | `verse`), `pause_ms`, `early_ok`.
- **Quoted scripture is its own chunk** (`verse`): a quotation of ≥ 4 words followed by a citation marker, or
  introduced by a scriptural voice, or in Indic script/IAST, or a blockquote, or a Devanagari/Gujarati paragraph
  inside an English reply. The person's own words quoted back (VERIFY's "(these are your words, not the
  scripture's)") stay `speech`. Sentence splitting never cuts inside a quoted verse.
- **Pauses**: 160 ms between clauses, 340 ms between sentences, 420 ms after a question, 760 ms at a paragraph
  break, ≥ 520 ms before and ≥ 680 ms after a quoted verse. They are appended as silence to each chunk's WAV
  (`pause_ms` on `/api/tts`), not timers, so iOS keeps one continuous playback chain. Before: a fixed 120 ms
  after every chunk.
- **Verse style**: `style="verse"` reads at 0.9× (`ANANTA_TTS_VERSE_SPEED`). Settings › Voice › "Voice for
  quoted scripture" can give verses a second voice (UI preference `verseVoice`).
- **Slower default rate**: `CALM_BASE_SPEED` 0.92 → **0.84**. *Evidence* (Linux CPU, Kokoro af_heart): at 0.92,
  208 words per minute of speech, 169 wpm over a whole planned reply with its pauses; at 0.84, 193 / **155 wpm**,
  in the range of calm, reflective speech. The Settings speed slider (0.8–1.3×) still multiplies this.
- Soft-wrapped prose lines are rejoined; markdown lines (headings, bullets, table rows) stay sentences of their
  own; merging of short chunks no longer crosses paragraph breaks.

### 1.3 Latency: speaking while the reply is written

- The guide streams COMPOSE as `delta` events, then runs VERIFY. Voice mode now sends the growing draft to
  `/api/tts/split` with `partial: true` (≤ 1 request per 300 ms) and speaks each new chunk marked `early_ok`.
- **Safety of early speech**: `early_ok` is true only for plain sentences in Ananta's own words: no quotation
  mark, citation marker, digit, Indic/IAST text or scriptural name/voice. Those are exactly what VERIFY can change
  (unverifiable quotes, markers, attributions, references). The first non-`early_ok` chunk closes the gate for
  that reply; in a crisis the gate never opens. When the verified reply arrives the client sends it with
  `spoken: [...]` and the server returns `resume_at` (longest common prefix, loose comparison): speech continues
  from there, and a sentence VERIFY changed after it was spoken is spoken again in its verified form.
- **Prefix stability** (tested over every 7-character prefix of a sample reply): chunks released from a partial
  draft never change and equal the first chunks of the final plan, because the last (possibly unfinished)
  sentence and a trailing short chunk are withheld.
- **The first chunk is capped at 90 characters** (split at the first comma/semicolon/dash), since it must be
  synthesised alone before anything plays: a 154-character first paragraph took 8.4 s to synthesise here, a
  43-character chunk 2.25 s (Linux CPU, 1 thread, load ~16).
- Measured end to end in headless Chrome (fake guide streaming at ~12 words/s, fake TTS): **speech began 1.6 s
  after the message was sent**, versus 6.6 s for the full reply in the same run (the old start point), with no
  scripture spoken before verification.

### 1.4 Hands-free conversation and barge-in (`voice.js`, `audio.js`)

- Voice mode has a "Hands-free" button (preference `handsFree`, off by default). The first tap opens the
  microphone and the AudioContext inside the gesture (iOS) and keeps them open, shown by a "Microphone on ·
  hands-free" pill, until "End conversation", leaving the view, the page being hidden, or 45 s of nobody
  speaking. End of speech: `silenceSec` of quiet (default 2.5 s, Settings) after ≥ 300 ms of speech. The
  transcript review is skipped in hands-free mode. Ananta listens again 0.7 s after speaking.
- **Barge-in** (Settings › "Let me interrupt by speaking", default on): 350 ms of the person's speech while
  Ananta speaks stops playback; recording starts at the first loud frame, so the first words are kept; shorter
  bursts are discarded. The loudness bar is doubled during playback (echo left after echo cancellation). An
  interrupted reply is still shown, not spoken. Barge-in stays armed while the player waits for the verified
  part of a reply that has already started speaking.
- Tap-to-talk (default) is unchanged and still releases the microphone after every turn.
- Detection is energy-based (`VoiceActivity`, `EndOfSpeech`, `BargeIn`): pure classes, unit-tested in Node.

### 1.5 Voices in Settings

- `/api/voice/status` voices carry `recommended` and `summary`; Settings lists a "Recommended" group first:
  af_heart (warm, calm, default), bf_emma, am_michael, bm_george, and **hf_alpha / hm_omega as Indian-accented
  English** (Kokoro's Hindi voices reading English phonemes; Kokoro has no en-IN voice). *Evidence*: whisper-small
  round trip on 4 reply sentences, WER 1.5 % (hf_alpha), 0 % (hm_omega), 1.5 % (af_heart): as intelligible as the
  default. Their quality grade is C (Kokoro's own grading), and nobody here has listened to them.
- Settings also gets "Voice for quoted scripture" and the barge-in switch. Rate control already existed.

### 1.6 Server endpoints (voice only)

- `POST /api/tts` accepts optional `style` (`speech` | `verse`) and `pause_ms` (0–3000; invalid values ignored).
- `POST /api/tts/split` accepts `partial` and `spoken`; returns `plan` and `resume_at` besides `chunks`.
  Older clients keep working (they read `chunks`).

## 2. Model research (December 2026; web search, nothing large downloaded)

Kept: **Kokoro-82M** (Apache-2.0; still v1.0, no newer checkpoint on `hexgrad/Kokoro-82M`) and **mlx-whisper
large-v3-turbo** (MIT). Candidates recorded in `ananta/voice/README.md` §3 with licences: Kokoro on MLX/Core ML
(same weights; the obvious Mac latency upgrade), MeloTTS `EN_INDIA` (MIT; native Indian English, heavy deps),
Indic Parler-TTS (Apache-2.0 per most listings, gated, ~0.9B; the only credible Gujarati voice), Parakeet v3
(CC BY 4.0, no Hindi) and Voxtral Mini/Realtime (Apache-2.0, Hindi) for STT. Non-commercial models excluded.
None of these was measured; the sources disagree in places (noted in the README).

## 3. What was not done / not verified

- **No Mac, no iPhone.** Kokoro and Whisper speed on Apple Silicon are unmeasured. On iPhone Safari, untested:
  loudspeaker volume while the microphone is open, echo cancellation during barge-in, many MediaRecorder turns on
  one open stream, and autoplay after a long silence. The code follows the known rules (gesture-created
  AudioContext, one unlocked `<audio>` element reused, no `getUserMedia` outside a tap).
- **Nobody listened to the audio.** Pronunciation changes were checked on phoneme strings and by Whisper round
  trips only. The Devanagari route for IAST verses should be checked by ear by a Sanskrit/Hindi speaker.
- The Chrome run used a synthetic microphone file (tones with a syllable envelope), not a person.
- Chat view (`chat.js`, not owned) still calls `player().speak(plainText(text))`, which strips citation markers
  before planning, so there a quotation is recognised as scripture only by its lead-in or script; voice mode
  passes the raw reply.

## 4. Reproduce

- Unit tests: as above.
- Speaking rate / synthesis timing / Indian-accent round trip: single-thread script used for the numbers above
  (Kokoro session with `intra_op_num_threads=1`, faster-whisper small `cpu_threads=1`); kept with the run notes,
  not in the repo. The numbers are in `ananta/voice/README.md` §4.7.
