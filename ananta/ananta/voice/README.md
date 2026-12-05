# Ananta voice: speech recognition and speech synthesis

Two modules give Ananta voice input and output. Both run locally, need no paid service, and
work offline once their models are downloaded.

| Module | Class | What the server calls |
|---|---|---|
| `ananta/voice/stt.py` | `STT(backend="auto", model=None)` | `.available()`, `.transcribe(audio_bytes, mime=..., language=..., prompt=...)` |
| `ananta/voice/tts.py` | `TTS(backend="auto")` | `.available()`, `.voices()`, `.synthesize(text, voice, speed, style=None, pause_ms=None)`; module-level `plan_speech(text, partial=False)`, `resume_index(spoken, plan)`, `split_for_speech(text)` |

Aliases: `STT.status()` and `TTS.status()` call `available()`, and `TTS.split()` calls
`split_for_speech`. Both modules also expose `prefetch(progress=print) -> dict` for the
installer (`python -m ananta.cli voice-setup`). It downloads the default model for this
machine, does nothing quickly if the model is already cached, and never raises. It returns
`{"ok": True, "model", "bytes", ...}` or `{"ok": False, "reason"}`.

Errors: `transcribe()` raises `stt.STTError` and `synthesize()` raises `tts.TTSError`, each
with a readable message. Importing either module never fails, because heavy libraries load
lazily. A missing backend shows up in `available()` as `{"ok": false, "error": "..."}`, so the
server keeps running.

---

## 1. Setup

### macOS on Apple Silicon (main target)

```bash
brew install ffmpeg                       # or: pip install imageio-ffmpeg (bundled binary)
python3 -m pip install mlx-whisper kokoro-onnx
python -m ananta.voice.stt --download     # 1.6 GB large-v3-turbo (12 GB+ RAM), 0.5 GB small otherwise
python -m ananta.voice.tts --download     # Kokoro-82M: 326 MB model + 28 MB voices
python -m ananta.voice.stt --check; python -m ananta.voice.tts --check
# or both downloads at once:
python -m ananta.cli voice-setup
```

* `mlx-whisper` runs Whisper on the Mac's GPU. It also installs `torch`, `numba` and `scipy`,
  which mlx-whisper requires.
* Optional extras:
  * `pip install faster-whisper`: a CPU fallback used if MLX is missing.
  * `brew install whisper-cpp`: the whisper.cpp backend (`STT("whisper-cpp")`). Its
    `ggml-*.bin` models download from `ggerganov/whisper.cpp`.
* Optional system voices for the `macos-say` fallback: open System Settings, then
  Accessibility, then Spoken Content, then System voice, then Manage Voices. Add
  **Rishi** or **Veena** (English, India) and **Lekha** (Hindi). Check what is installed with
  `say -v '?'`.
* **iPhone over the LAN:** Safari allows the microphone only on HTTPS or localhost.
  Ananta must therefore be served over HTTPS with a certificate the phone trusts.
  * Safari records `audio/mp4` (AAC, fragmented MP4). The bench decodes this with ffmpeg
    (§4.4).
  * The WAV that TTS returns plays in Safari.

### Intel Mac, Linux, Windows

```bash
sudo apt install ffmpeg                   # Linux (Intel Mac: brew install ffmpeg)
pip install faster-whisper kokoro-onnx
python -m ananta.voice.stt --download     # faster-whisper picks "small" on CPU-only machines < 24 GB
python -m ananta.voice.tts --download
```

On Windows the code paths are the same (faster-whisper and kokoro-onnx ship Windows wheels),
but this setup is untested.

### Where files go

Everything goes under `$ANANTA_HOME/models/voice/`:
* `hf/`: a Hugging Face cache for Whisper models.
* `kokoro/`: the Kokoro model and voices, checked against their SHA-256.
* `whisper-cpp/` and `piper/`: optional.

After the first download nothing touches the network. Set `ANANTA_OFFLINE=1` (or
`HF_HUB_OFFLINE=1`) to make any missing model a clear error instead of a download attempt.

### Environment variables

| Variable | Default | Meaning |
|---|---|---|
| `ANANTA_STT_BACKEND` / `ANANTA_STT_MODEL` | auto / by RAM | Force a backend or model (`tiny`, `base`, `small`, `medium`, `large-v3`, `large-v3-turbo`, an HF repo, or a local directory) |
| `ANANTA_STT_LANGUAGES` | `en,hi,gu` | Languages that auto-detection may choose from |
| `ANANTA_STT_VOCAB_PROMPT` | `1` | `0` disables the Sanskrit vocabulary prompt |
| `ANANTA_STT_BEAM` | `1` | Beam size for faster-whisper (mlx-whisper is greedy only) |
| `ANANTA_STT_LOW_WORD_PROB` | `0.40` | Threshold below which a word is flagged as low confidence |
| `ANANTA_STT_MAX_SECONDS` | `1800` | Longest accepted recording |
| `ANANTA_FFMPEG`, `ANANTA_WHISPER_CPP_BIN`, `ANANTA_PIPER_BIN` | PATH search | Explicit binary paths. Useful when launchd's PATH lacks `/opt/homebrew/bin` |
| `ANANTA_TTS_BACKEND`, `ANANTA_TTS_VOICE` | auto, `af_heart` | Force a TTS backend or default voice |
| `ANANTA_TTS_BASE_SPEED` | `0.84` | Kokoro pace that `speed=1.0` maps to (calm delivery; was 0.92, see §4.7) |
| `ANANTA_TTS_VERSE_SPEED` | `0.9` | Quoted scripture (`style="verse"`) is read at this fraction of the normal pace |
| `ANANTA_TTS_SANSKRIT_VIA_DEVA` | `1` | Quoted Sanskrit in IAST is converted to Devanagari and recited by the Hindi voice; `0` keeps the English voice and respelling |
| `ANANTA_KOKORO_MODEL` | `fp32` | `int8` uses the 92 MB quantized model. It was slower on x86 here (§4.3) |

---

## 2. Model choices

### Speech-to-text

`default_model_for(ram_gb, backend=None)` chooses the Whisper model:

| RAM | Apple Silicon (mlx-whisper) | CPU-only (faster-whisper int8) |
|---|---|---|
| < 6 GB | `base` (145 MB) | `base` |
| 6–12 GB (8 GB Macs) | `small` (0.5 GB) | `small` |
| 12–24 GB (**16 GB target**) | `large-v3-turbo` (1.6 GB fp16, about 2 GB resident) | `small`; turbo is accurate but slower than real time on a weak CPU (§4) |
| ≥ 24 GB | `large-v3-turbo` | `large-v3-turbo` |

* **Why turbo:** it is far better than `small` on Hindi and Gujarati, and the Sanskrit terms
  improve too (§4).
* **Why not `large-v3`:** on Apple Silicon it is about 2× slower than turbo for only a small
  accuracy gain.
* **Gujarati:** Whisper is weak on Gujarati at every size; see the limitations in §5.

What `transcribe()` does:
1. Decodes the browser audio with ffmpeg. Falls back to PyAV, then to stdlib `wave` for PCM
   WAV files.
2. Detects the language, restricted to `en`/`hi`/`gu`. Whisper's Urdu, Sanskrit, Marathi and
   Nepali guesses are counted as Hindi.
3. Adds a vocabulary prompt (`VOCAB_PROMPT`). Natural sentences that contain the Hindu and
   Sanskrit names are used rather than a word list, because a list made Whisper output
   lists. Devanagari and Gujarati versions are used for hi and gu. The caller's `prompt` is
   appended, trimmed to its last 300 characters.
4. Removes pauses:
   * faster-whisper uses its bundled Silero VAD (voice-activity detection).
   * MLX and whisper.cpp use an energy-based silence compressor. It shortens pauses of 1.5 s
     or more and maps timestamps back to the original audio.
5. Decodes greedily, with temperature fallback `(0, 0.4, 0.8)`. Whisper's default of six
   temperatures is cut to three to bound worst-case latency.
6. Filters known hallucinations ("Thanks for watching", echoes of the prompt, and the third
   repeat of a segment in a row).
7. Builds `low_confidence` (see below).

`low_confidence` and `low_confidence_detail` help the UI avoid silently trusting a misheard
word. Each detail entry has a `reason`:
* `low_probability_word`: Whisper's word probability is under 0.40.
* `low_confidence_segment`: the segment's average log-probability is under −1.0, or its
  compression ratio is over 2.4 (likely garbage).
* `possible_term_mishearing`: a word looks like a garbled Sanskrit or Hindu term.
  * Detection compares a phonetic key with the vocabulary, for example "Yudister" →
    `Yudhishthira` or "Kirshna" → `Krishna`. The result carries a `suggestion`.
  * Same-sound spelling variants are *not* flagged: Arjun/Arjuna, Bheeshma/Bhishma,
    Geeta/Gita.
  * The text itself is never auto-corrected.

### Text-to-speech

| Backend | Use | Notes |
|---|---|---|
| **kokoro** (default) | Kokoro-82M via `kokoro-onnx`, on CPU through onnxruntime | Default voice is `af_heart` (grade A, warm and calm). Other options: `bf_emma` (B−, British), `am_michael` (C+, male), `bm_george` (C, calm British male). Hindi voices: `hf_alpha`, `hf_beta`, `hm_omega`, `hm_psi` (all grade C). 24 kHz WAV output |
| **macos-say** | Fallback when kokoro-onnx is missing | Prefers Rishi, Veena or Isha (en-IN), then Samantha; uses Lekha for Devanagari. Robotic but needs no download. **Not tested** (no Mac available); the voice-list parser was tested on sample output |
| **piper** | Optional, as a separate process | GPL-3.0 code. You supply `<voice>.onnx` and `.onnx.json` under `models/voice/piper`. The Hindi voices `pratham` and `priyamvada` are CC BY-NC-SA, so avoid them. **Not tested** |
| **none** | Voice off | `available()` returns ok=false and `synthesize()` raises `TTSError` |

How text reaches the voice:
* Script routing:
  * Devanagari chunks go to a Hindi voice (gender-matched to the chosen voice, with Hindi
    G2P).
  * Gujarati script is mapped letter by letter to Devanagari, because the two Unicode blocks
    are parallel. A Hindi voice then reads it, since Kokoro has no Gujarati voice. §4.6
    compares this route with espeak's own Gujarati G2P.
  * A short Devanagari phrase inside an English sentence is romanised for the English voice.
* Pacing: `speed=1.0` maps to Kokoro speed 0.84: about 190 words per minute of speech and 155 wpm over a whole
  reply with its pauses (§4.7; it was 0.92 = 208 / 169 wpm, brisker than reflective speech). Pauses
  between chunks come from the speech plan (below) and are added as silence at the end of each chunk's WAV,
  so iPhone Safari plays one continuous stream of `<audio>` sources with no timers in between.

**`plan_speech(text, partial=False)`** prepares a reply for streamed playback. It returns
`[{"text", "kind", "pause_ms", "early_ok"}]`; `/api/tts/split` returns it as `plan` (and the texts as
`chunks`, for older clients).
* It strips markdown (headings, bold and italics, lists, tables, code, links, images, HTML),
  citation markers (`[3]`, `[N1]`, `[C2]`, `[3, 4]`, `[^1]`), URLs, emoji and verse numbers
  like `॥ ४७ ॥`.
* It splits at sentence ends (`. ! ? । ॥`) while respecting abbreviations (Dr., St., e.g.,
  i.e.) and never inside a quoted verse; soft-wrapped lines are joined again.
* It merges chunks under 24 characters (within a paragraph) and splits chunks over 220 characters at clause
  boundaries. **The first chunk is kept to ≤ 90 characters** (split at the first comma/semicolon/dash), because
  nothing can play until it has been synthesised alone.
* **Quoted scripture** becomes its own chunk with `kind="verse"`: a quotation of ≥ 4 words followed by a
  citation marker, or introduced by a scriptural voice ("Krishna tells Arjuna, …", "the Gita says …"), or in
  Sanskrit/Indic script, or a markdown blockquote. The person's own words quoted back ("… (these are your
  words, not the scripture's)") stay `speech`. `synthesize(style="verse")` reads it at `VERSE_SPEED` (0.9×),
  Settings can give it a second voice, and quoted **IAST Sanskrit** is transliterated to Devanagari and recited
  by the Hindi voice (aspirates and retroflexes the English voice cannot make).
* **Pauses** (`PAUSE_MS`): 160 ms between clauses of one sentence, 340 ms between sentences, 420 ms after a
  question, 760 ms at a paragraph break, ≥ 520 ms before and ≥ 680 ms after a quoted verse, none at the end.
* `early_ok` marks chunks that may be spoken from the *draft*, before VERIFY has run: plain sentences in
  Ananta's own words, with no quotation mark, citation marker, digit, Indic/IAST text or scriptural name (the
  things VERIFY can change). See §2.1.
* `partial=True` plans a draft that is still streaming. The chunks of the last (possibly unfinished) sentence
  are withheld, and a trailing chunk under 24 characters too. The result is **prefix-stable**: chunks already
  returned never change as the draft grows, and equal the first chunks of the final plan (tested).
* `resume_index(spoken, plan)`: how many leading chunks of the verified plan were already spoken (loose
  comparison). If VERIFY changed a sentence already spoken, speech resumes at it, so the verified wording is
  heard (a repeat is preferred to leaving the unverified version standing).
* It does *not* apply the pronunciation lexicon, so the chunks stay displayable.
  `synthesize()` applies the lexicon to its own copy. `split_for_speech(text)` returns just the texts.

### 2.1 Streaming, conversation mode and barge-in (PWA, `web/assets/voice.js` + `audio.js`)

* **Speech starts while the reply is still being written.** The guide streams COMPOSE as `delta` events
  and only then runs VERIFY. The voice view sends the growing draft to `/api/tts/split` (`partial: true`, at
  most one request per 300 ms) and the player queues every new `early_ok` chunk. The first chunk that is
  not `early_ok` closes the gate for that reply; in a crisis (safety level `crisis`) the gate never opens.
  When the verified reply arrives, `/api/tts/split` gets it with `spoken: [...]` and the player continues at
  `resume_at`. Nothing quoting, citing or attributing scripture is ever spoken before verification. The guide
  pipeline itself is unchanged.
* **Hands-free conversation** (voice mode, "Hands-free" button; preference `handsFree`): the first tap opens
  the microphone (and the AudioContext, inside the tap, as iOS requires) and keeps it open, with a
  "Microphone on · hands-free" pill, until "End conversation", leaving voice mode, the page being hidden, or
  45 s with nobody speaking. Ananta ends the person's turn after `silenceSec` of quiet (default 2.5 s; at
  least 300 ms of speech must have been heard), skips the transcript review, and listens again 0.7 s after it
  finishes speaking. Tap-to-talk (default) is unchanged and still releases the microphone after each turn.
* **Barge-in** (preference `bargeIn`, default on, in Settings › Voice): while Ananta speaks in a hands-free
  conversation, speech from the person that lasts 350 ms stops playback and becomes their next turn. Recording
  starts at the first loud frame so the first words are kept; a shorter burst (a cough) is discarded. The
  loudness bar is doubled while Ananta speaks, so echo left after the browser's echo cancellation is not
  mistaken for the person. If Ananta was still composing, the reply is still shown when it arrives but not
  spoken.
* Detection is energy-based (`VoiceActivity`, `EndOfSpeech`, `BargeIn` in `audio.js`, unit-tested in Node);
  no model runs in the browser.
* **Untested on a real iPhone** (no device here): whether iOS Safari keeps `<audio>` output at full volume on
  the loudspeaker while the microphone is open (older WebKit routed it to the receiver), how well its echo
  cancellation removes Ananta's voice during barge-in, and whether `MediaRecorder` restarts cleanly on the same
  open stream across many turns. The code follows the rules known to matter (gesture-created AudioContext,
  one reused unlocked `<audio>` element, no `getUserMedia` outside a tap). If barge-in misfires on the
  loudspeaker, turn "Let me interrupt by speaking" off or use headphones.

### Pronunciation lexicon (speech copy only; never applied to displayed text)

1. **References:** `BG 2.47`, `Gītā 2.47` and `Bhagavad Gita 2.47` become "Bhagavad Gita,
   chapter 2, verse 47". `MBh 3.297.1-5` becomes "Mahabharata, book 3, chapter 297, verse 1 to
   5". `RV 1.1.1` uses "mandala / hymn / verse".
2. **Tier 1 (`tts.LEXICON`, all backends):** about 100 IAST words map to speakable ASCII.
   Examples: Kṛṣṇa → Krishna, Gītā → Geeta, Yudhiṣṭhira → Yudhishthira, Upaniṣad → Upanishad,
   Draupadī → Draupadi, jñāna → gyana.
   * Any other word with diacritics gets a generic fold: ś/ṣ → sh, ṛ → ri, c → ch, jñ → gy,
     ṭ/ḍ/ṇ → t/d/n, ṃ → m, ḥ → h, and long vowels flattened (ā → a, ī → i, ū → u).
   * The fold is idempotent.
   * Without tier 1, espeak spells IAST out letter by letter ("K, letter 1E5B, ...").
3. **Tier 2 (`tts.KOKORO_IPA`, Kokoro only):** about 125 words get phonemes (IPA, the
   International Phonetic Alphabet) that are spliced into espeak's output. These fix words
   espeak-ng's English rules get wrong:
   * Gita read as "*J*eeta"
   * Upanishad read as "*You*-panishad"
   * Yudhishthira with "th" as in *thin*
   * Draupadi read as "Draw-*pad*-ee"
   * Devi, Vedanta, Mahabharata, Duryodhana, and others

   For example, "Upanishad" becomes `ʊpˈʌnɪʃəd`. To add a word, add it to both dictionaries
   (tier 1 only if it has an IAST form). A test checks every IPA symbol against Kokoro's vocabulary.
4. **Generic IAST respelling:** a word with IAST diacritics that is in neither dictionary is folded to ASCII
   *and* its aspirates are simplified (`ph`→p, `th`→t, `dh`→d, `bh`→b, `kh`→k, `gh`→g), because English
   letter-to-sound rules read "phaleṣu" as *f*aleshu and "th" as in *thin*. Only words that carried
   diacritics are respelled, so English words ("adhesive", "though") are never touched.
5. **Compounds** ending in dharma, karma, yoga, jnana/gyana or bhakti are split before the last member
   ("rājadharma" → "raja dharma", "karmayoga" → "karma yoga") so the member's pronunciation is used.
6. **Parentheses and stray brackets** become commas (a light aside), and bare references are spoken as words:
   "(see 2.47)" → "see chapter two, verse forty-seven"; "18:66", "Kaṭha Upaniṣad 1.2.20" (chapter, section,
   verse) and "verse 2.47" likewise. A bare `N.M` counts as a reference only after "(", "in", "see", "at",
   "from" or "cf." and never before a unit ("2.5 hours", "3.5%").

---

## 3. Licences (code and weights)

| Component | Licence | Notes |
|---|---|---|
| Whisper weights: large-v3-turbo | MIT | `openai/whisper-large-v3-turbo`. The conversions `mlx-community/whisper-large-v3-turbo` and `mobiuslabsgmbh/faster-whisper-large-v3-turbo` inherit it |
| Whisper weights: tiny, base, small, medium, large-v3 | Apache-2.0 (HF cards) / MIT (OpenAI repo) | `Systran/faster-whisper-*` and `mlx-community/whisper-*-mlx` |
| mlx-whisper 0.4.3, MLX | MIT | Pulls in torch (BSD-3), numba (BSD-2), tiktoken (MIT) |
| faster-whisper 1.2.1, CTranslate2 4.x | MIT | Bundles the Silero VAD model (MIT). PyAV is BSD-3 and links FFmpeg (LGPL) |
| whisper.cpp | MIT | Optional |
| FFmpeg | LGPL/GPL depending on build | Run as a separate process |
| **Kokoro-82M weights and voices** | **Apache-2.0** | `hexgrad/Kokoro-82M`. ONNX export from the `thewh1teagle/kokoro-onnx` release `model-files-v1.0` |
| kokoro-onnx 0.6.1 | MIT | **But** it imports `phonemizer` (GPL-3.0) and loads espeak-ng (GPL-3.0) through `espeakng-loader`. Fine for a private local app. If Ananta is ever *distributed* as a bundled binary, review this or run TTS out of process |
| onnxruntime | MIT | |
| Piper (`piper1-gpl`) | GPL-3.0 code; licence varies per voice | Optional and out of process. **Excluded:** hi_IN pratham and priyamvada (CC BY-NC-SA) |
| Not used: XTTS-v2, F5-TTS, Fish S1, Voxtral-TTS, rumik | Non-commercial | Also, Ananta exposes **no voice cloning** |
| Optional upgrades (not implemented) | | **Indic Parler-TTS** (Apache-2.0, gated; Hindi, Gujarati and Sanskrit voices): needs about 0.9B parameters on PyTorch/MPS, latency unmeasured. **IndicConformer-600M** (MIT, gated) for Hindi and Gujarati STT. **Indic-Transcribe** (custom licence that needs review). See `docs/research/MODELS_AND_VOICE.md` |
| **December 2026 survey** (web research only; nothing below was downloaded or measured here) | | |
| Kokoro-82M | Apache-2.0 | Still at v1.0 (Jan 2025) on `hexgrad/Kokoro-82M`; no newer checkpoint found. Kept as default. Apple-Silicon ports of the same weights exist (`mlx-audio`, MIT; `kokoro-mlx`; a Core ML port claims ~2× MLX speed) and are the obvious latency upgrade on a Mac. Unmeasured |
| MeloTTS (MyShell) | MIT | Has an `EN_INDIA` speaker: the only small, permissively licensed *native* Indian-English voice found. Pulls in torch and a BERT model. Not tested |
| Indic Parler-TTS (AI4Bharat) | Apache-2.0 on most listings (one government listing says MIT); gated | ~0.9B; 20 Indic languages including **Gujarati**, plus English with Indian voices. The only credible natural Gujarati voice found; too large to test on this box |
| Chatterbox / Turbo (Resemble) | MIT | Turbo is English only; the multilingual model was reported retired (Aug 2026; single source). Voice cloning; not adopted |
| Qwen3-TTS, Pocket TTS, Supertonic 3 | Apache-2.0 / CC BY 4.0 / OpenRAIL-M | No Hindi or Gujarati listed |
| OmniVoice, ChatTTS, Spark-TTS, XTTS-v2, F5-TTS, Fish S2 | Non-commercial or custom | Excluded |
| STT: Parakeet-TDT 0.6B v3 (`parakeet-mlx`) | CC BY 4.0 | Very fast on Apple Silicon but 25 European languages: no Hindi/Gujarati. Possible English-only fast path |
| STT: Voxtral Mini / Voxtral Realtime (Mistral) | Apache-2.0 | Hindi among supported languages; 3–4B parameters, so heavier than turbo. Unmeasured; worth a Mac benchmark for Hindi |
| FLEURS test audio (eval only) | CC BY 4.0 | Conneau et al. 2022. Stored outside the repo |

---

## 4. Measured results

See `eval/voice/results.md` and `results.json` for every number, and
`eval/voice/results/*.jsonl` for every transcript.

**Setup:**
* Linux x86_64 container with 4 *shared* vCPUs (Xeon, 2.3 GHz) and 15 GB RAM.
* Other jobs (an LLM server and an embedding build) kept the load average between 6 and 12
  throughout. **Speeds are therefore pessimistic and noisy.**
* **None of this was measured on a Mac.** The MLX backend was only run for correctness on
  Linux, where MLX is CPU-only and very slow.

**Measured so far** (faster-whisper int8, greedy decoding, vocabulary prompt on, language auto-detected):

| Test | Result |
|---|---|
| large-v3-turbo, FLEURS en (10 clips, 91 s) | WER **4.7%**, CER 2.5%; language ID 10/10; RTF 2.4 (contended CPU); peak RSS 2.0 GB |
| large-v3-turbo, FLEURS hi (10 clips, 114 s) | WER **31.5%**, CER **9.6%**; language ID 10/10; RTF 2.7 (contended CPU); peak RSS 2.2 GB |
| large-v3-turbo, FLEURS gu (10 clips, 107 s), auto language | Auto-detect chose **Hindi for 10/10 Gujarati clips**, so the output is Gujarati words written in Devanagari: CER 89% as scored. Mapping that output letter-for-letter back to Gujarati script gives CER **22%** and WER 76%. The model hears the words; script and language ID are the problem. RTF 2.6 |
| large-v3-turbo, FLEURS gu, `language="gu"` forced (first 4 clips) | Whisper's own Gujarati mode: CER **48%**, WER 79%. Hindi-mode decoding plus transliteration on the same 4 clips: CER **25%**, WER 82%. The second is now the shipped behaviour |
| small, FLEURS hi (pilot, 3 clips) | WER 59% / CER 21% with the vocabulary prompt; WER 69% / CER 27% without it |
| small, FLEURS gu (pilot, 3 clips) | Unusable: CER 89%, degenerate output, RTF about 7; language ID 2/3 |
| tiny, FLEURS en (2 clips) | WER 10% |
| Kokoro fp32 vs int8 on CPU (spot check) | RTF 0.75 for fp32 and 1.77 for int8 on this x86 box, so **fp32 is the default** |
| Browser formats | webm/opus, mp4/aac (fragmented, as Safari records) and m4a all decoded through ffmpeg and PyAV with identical transcripts (spot check) |
| MLX backend | Validated end-to-end on Linux CPU (tiny model): it ran correctly but slowly. Language detection and word probabilities both work |

The benchmark script below was still running when this README was written. These runs
complete the picture, and `summarize.py` writes their numbers to `eval/voice/results.md` and
`results.json` when they finish:
* turbo on hi and gu, plus the synthetic Sanskrit-term set with the vocabulary prompt on and
  off
* small and tiny
* TTS speed, and a TTS → STT round trip comparing raw IAST, ASCII-only and the full lexicon
* Hindi and Gujarati TTS intelligibility
* long dictation with pauses
* code-switching

To reproduce, run `bash eval/voice/run_all.sh`. On a Mac, run
`python eval/voice/bench_stt.py --backend mlx-whisper --models large-v3-turbo --auto-lang` to
get Apple Silicon numbers.

---

### 4.7 Phase II: pacing, latency, conversation mode (Linux CPU, not a Mac)

Measured in the same Linux container, **one onnxruntime thread**, load average ~16 on 4 shared vCPUs (other
teams' jobs), so absolute times are pessimistic. Scripts: see `docs/phase2/changes/voice.md`.

| What | Result |
|---|---|
| Speaking rate, `af_heart`, old base 0.92 | 208 wpm of speech; 169 wpm over a whole planned reply (112 words, 8 chunks, with pauses) |
| Speaking rate, `af_heart`, new base 0.84 | 193 wpm of speech; **155 wpm** over the same reply (43.5 s) |
| Kokoro synthesis, first chunk (43 chars, 2.2 s of audio) | 2.25 s (RTF ~1.0 single-threaded under load) |
| Kokoro synthesis, whole first paragraph (154 chars) | 8.4 s: why the first chunk is capped at 90 characters |
| `plan_speech(partial=True)` on a growing draft | 0.6 ms per call |
| Indian-accented English (Hindi voices reading English), whisper-small round trip, 4 sentences | WER `hf_alpha` 1.5 %, `hm_omega` 0 %, `af_heart` 1.5 %: as intelligible as the default (only "Katha" varied) |
| Headless Chrome, fake microphone file, fake guide/STT/TTS, hands-free mode | End of speech detected 2.5 s after the speech stopped; **speech started 1.6 s after the message was sent**, while the reply was still streaming (4 plain sentences spoken from the draft; the gate closed at "In the Gita, Krishna tells Arjuna"; the verified reply continued from there, the verse with `style=verse`); barge-in by a second utterance stopped playback and became the next turn; after the last reply Ananta listened again 0.7 s later; 0 console errors. Tap-to-talk path also run: 0 errors |

**Time to first audio**, as it now composes: (time for the LLM to finish the first sentence and start the second)
+ ≤ 300 ms throttle + synthesis of the first chunk (≤ 90 characters). Before: the whole COMPOSE + VERIFY +
synthesis of the first chunk. With a 200-token reply at 15 tokens/s, that is roughly 1 s + 0.3 s + synthesis
instead of ~13 s + synthesis. On Apple Silicon Kokoro is expected to be several times faster than this
contended single thread, but **that is not measured**.

## 5. Known limitations

* **Gujarati speech recognition is weak, and auto-detect does not pick Gujarati.** With turbo,
  auto-detect labelled 10/10 Gujarati clips as Hindi and wrote them in Devanagari. The UI
  must let Gujarati speakers choose Gujarati explicitly, which sends `language="gu"`.
  * For `language="gu"`, `transcribe()` decodes in Hindi mode and maps the Devanagari
    letter-for-letter to Gujarati script. On the same 4 clips this gave CER 0.25, against
    0.48 for Whisper's own Gujarati mode. Set `ANANTA_STT_GU_VIA_HI=0` to disable it.
  * Word accuracy is still poor (WER about 0.8).
  * whisper-small output was garbage in the pilot. Gujarati speakers should expect to correct
  transcripts. The planned fix is an optional Indic pack (IndicConformer, MIT, gated).
* **Code-switching (Hinglish/Gujlish):** Whisper picks one language per recording, from the
  first 30 s. English words inside Hindi speech come out in Devanagari, and Hindi inside
  English speech can be romanised or translated.
* **Sanskrit verse recitation** is transcribed as approximate Devanagari or Hindi. Match it
  against the corpus with fuzzy search rather than trusting the exact text.
* **Low-confidence flags are heuristics.** They come from word probabilities and phonetic
  near-misses of about 65 vocabulary terms. Text is never auto-corrected.
* **Not tested:**
  * Apple Silicon speed for MLX or Kokoro
  * the `macos-say` backend (only its voice-list parser was tested)
  * the `piper` and `whisper-cpp` backends
* **The synthetic Sanskrit-term test is partly circular.** It uses Kokoro voices reading our
  own lexicon, and real accented speech will differ. Recordings from real users, with
  consent, are needed.
* **Kokoro's Hindi voices are grade C.**
  * Gujarati is read by the Hindi voice, with a Hindi accent.
  * English pronunciations of Sanskrit names are approximations built from English phonemes:
    no aspirated or retroflex consonants.
* **Early speech covers only plain sentences.** A reply that opens with a quotation or a scripture name
  speaks nothing until VERIFY has run (by design). Sentences spoken early that VERIFY then changes are spoken
  again in their verified form (never observed in tests; VERIFY does not touch such sentences).
* **Energy-based voice-activity detection** can mistake a loud room, a TV, or Ananta's own voice on a
  loudspeaker (if echo cancellation is weak) for speech. Barge-in can be turned off in Settings.
* **No streaming recognition.** The whole recording is transcribed after upload, so long
  dictation waits for the full pass.
* **Licensing:** kokoro-onnx pulls in phonemizer and espeak-ng, both GPL-3.0. Review this
  before any binary redistribution.
