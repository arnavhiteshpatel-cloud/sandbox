"""Speech-to-text for Ananta (local, offline after the first model download).

Backends
--------
* ``mlx-whisper``    Apple Silicon (Metal GPU via MLX).  Default on arm64 macOS when importable.
* ``faster-whisper`` CTranslate2 on CPU (int8) or CUDA.  Works everywhere, including Intel Macs.
* ``whisper-cpp``    Optional: a ``whisper-cli`` binary (e.g. ``brew install whisper-cpp``).
* ``auto``           mlx-whisper on arm64 macOS if importable, else faster-whisper, else whisper-cpp.

Design notes
------------
* Nothing heavy is imported at module import time, and no model is loaded until the first
  ``transcribe()`` (or ``load()``).  A missing backend never raises at construction; it is
  reported by ``available()`` and as an ``STTError`` from ``transcribe()``.
* One lock per ``STT`` instance serialises inference.  MLX work additionally runs on a single
  dedicated thread (MLX streams are thread-affine; FastAPI calls us from a thread pool).
* Models live under ``$ANANTA_HOME/models/voice`` (Hugging Face cache layout).  After the first
  download everything runs offline; set ``ANANTA_OFFLINE=1`` (or ``HF_HUB_OFFLINE=1``) to forbid
  network access entirely.
* Browser audio (webm/opus from Chrome/Firefox, mp4/aac from iOS Safari, wav, ogg, mp3) is
  decoded with the ``ffmpeg`` binary (PATH, Homebrew paths, or ``imageio-ffmpeg``), falling back
  to PyAV, then to the stdlib ``wave`` module for PCM WAV.
* Recognition of Sanskrit / Hindu vocabulary is helped by an initial prompt (``VOCAB_PROMPT``,
  with Devanagari / Gujarati variants for hi / gu).  Words the model was unsure about, and words
  that look like a near-miss of a known term ("Yudister", "Darma"), are returned in
  ``low_confidence`` so the UI can ask the user to check them instead of silently trusting them.
* Language auto-detection is restricted to ``ANANTA_STT_LANGUAGES`` (default ``en,hi,gu``).
  Whisper often labels Hindi as Urdu (and outputs Urdu script) or recitation as Sanskrit /
  Marathi / Nepali; those probabilities are folded into Hindi.

CLI (for setup and debugging)::

    python -m ananta.voice.stt --check
    python -m ananta.voice.stt --download [--model large-v3-turbo] [--backend faster-whisper]
    python -m ananta.voice.stt --transcribe some.m4a [--language hi]
"""
from __future__ import annotations

import concurrent.futures
import difflib
import io
import json
import logging
import os
import platform
import re
import shutil
import subprocess
import tempfile
import threading
import time
import unicodedata
import wave
from pathlib import Path
from typing import Any, Callable

log = logging.getLogger("ananta.voice.stt")

SAMPLE_RATE = 16000
SUPPORTED_LANGUAGES = ("en", "hi", "gu")
MAX_AUDIO_SECONDS = float(os.environ.get("ANANTA_STT_MAX_SECONDS", "1800"))  # 30 min

# --------------------------------------------------------------------------------------------
# Vocabulary prompt.  Whisper imitates the spelling and style of the prompt, so we use the plain
# ASCII spellings that we want back (not IAST).  Only the last ~223 tokens of a prompt are used,
# so the caller's prompt is appended *after* the vocabulary and trimmed.
# --------------------------------------------------------------------------------------------
VOCAB_TERMS: tuple[str, ...] = (
    "Bhagavad Gita", "Gita", "Krishna", "Arjuna", "Yudhishthira", "Draupadi", "Bhishma", "Karna",
    "Duryodhana", "Dhritarashtra", "Sanjaya", "Kunti", "Bhima", "Pandavas", "Kauravas",
    "Kurukshetra", "Mahabharata", "Ramayana", "Rama", "Sita", "Hanuman", "Lakshmana", "Ravana",
    "Upanishad", "Upanishads", "Vedas", "Veda", "Vedanta", "Brahman", "Atman", "dharma", "karma",
    "moksha", "bhakti", "yoga", "jnana", "samsara", "ahimsa", "Shiva", "Vishnu", "Devi", "Durga",
    "Lakshmi", "Parvati", "Ganesha", "Brahma", "Narayana", "Vyasa", "Valmiki", "Shankara",
    "Advaita", "Purana", "Puranas", "sattva", "rajas", "tamas", "guna", "prakriti", "purusha",
    "mantra", "shloka", "rishi", "guru", "Om",
)

VOCAB_PROMPT = (
    "We were talking about the Bhagavad Gita, the Upanishads, the Vedas, the Mahabharata and "
    "the Ramayana. Krishna taught Arjuna about dharma, karma, bhakti and moksha. Yudhishthira, "
    "Draupadi, Bhishma and Karna; Rama, Sita and Hanuman; Shiva, Vishnu and the Devi. "
    "Brahman and Atman in Vedanta."
)
# Natural sentences, not word lists: a comma-separated list makes Whisper emit lists.
VOCAB_PROMPT_HI = (
    "हम भगवद् गीता, उपनिषद, महाभारत और रामायण के बारे में बात कर रहे थे। "
    "कृष्ण ने अर्जुन को धर्म, कर्म, भक्ति और मोक्ष के बारे में बताया।"
)
VOCAB_PROMPT_GU = (
    "અમે ભગવદ્ ગીતા, ઉપનિષદ, મહાભારત અને રામાયણ વિશે વાત કરતા હતા. "
    "કૃષ્ણે અર્જુનને ધર્મ, કર્મ, ભક્તિ અને મોક્ષ વિશે કહ્યું."
)
_PROMPTS = {"en": VOCAB_PROMPT, "hi": VOCAB_PROMPT_HI, "gu": VOCAB_PROMPT_GU}
_CALLER_PROMPT_MAX_CHARS = 300

# Spellings that are legitimate variants of a vocabulary term (never flagged as near-misses).
_TERM_VARIANTS = {
    "arjun": "Arjuna", "krishn": "Krishna", "krsna": "Krishna", "geeta": "Gita", "gita": "Gita",
    "bhagwad": "Bhagavad", "bhagavat": "Bhagavad", "bhagwat": "Bhagavad", "mahabharat": "Mahabharata",
    "ramayan": "Ramayana", "upanishads": "Upanishads", "vedant": "Vedanta", "shiv": "Shiva",
    "ram": "Rama", "seeta": "Sita", "bhim": "Bhima", "bheem": "Bhima", "bhishm": "Bhishma",
    "karn": "Karna", "draupadi": "Draupadi", "yudhishthir": "Yudhishthira", "yudhishtir": "Yudhishthira",
    "atma": "Atman", "aatma": "Atman", "brahma": "Brahma", "moksh": "moksha", "dharm": "dharma",
    "karm": "karma", "gyan": "jnana", "gyana": "jnana", "pandava": "Pandavas", "kaurava": "Kauravas",
    "veda": "Veda", "vedas": "Vedas", "purana": "Purana", "puranas": "Puranas", "rishis": "rishi",
    "gurus": "guru", "mantras": "mantra", "shlokas": "shloka", "devi": "Devi", "deva": "Devi",
    "devas": "Devi", "gunas": "guna", "om": "Om",
}

# Common English words that happen to be close to a vocabulary term; never flag these.
_ENGLISH_NEAR_TERMS = {
    "drama", "dogma", "karate", "mama", "manta", "shiver", "diva", "dive", "dove", "rajah",
    "gutta", "guitar", "yoghurt", "yogurt", "coma", "comma", "karma", "summer", "samsung",
    "veto", "vista", "vesta", "atom", "atoms", "brahmin", "brahmins", "guru", "lotus", "cosmic",
    "sister", "master", "pandas", "panda", "sitar", "rajas", "tamil", "tamas", "devil", "dharma",
    "mantle", "moksha", "riches", "rich", "purana", "shaker", "rama", "ramen", "drummer",
    "garner", "karen", "carnal", "carma", "deity", "deities", "vision", "gina", "guna", "tuna",
    "jana", "gena", "nana", "banana", "gita", "rita", "sita", "pita", "vita", "veda", "vada",
}

# Whole-segment hallucinations Whisper is known to emit on silence/noise.
_HALLUCINATIONS = {
    "thank you", "thank you.", "thanks for watching", "thanks for watching!",
    "thank you for watching", "thank you for watching.", "please subscribe",
    "subtitles by the amara.org community", "you", "bye", "bye.", ".", "...",
    "please like and subscribe", "like and subscribe",
}

# Fewer fallback temperatures than Whisper's default six: bounds the worst-case latency when the
# model struggles (e.g. Gujarati), at a small cost in recovery from repetition loops.
_TEMPERATURES = (0.0, 0.4, 0.8)
LOW_WORD_PROB = float(os.environ.get("ANANTA_STT_LOW_WORD_PROB", "0.40"))
LOW_SEGMENT_LOGPROB = -1.0
NEAR_MISS_RATIO = 0.80

# --------------------------------------------------------------------------------------------
# Model registry
# --------------------------------------------------------------------------------------------
_MODELS: dict[str, dict[str, str]] = {
    "tiny": {"mlx": "mlx-community/whisper-tiny-mlx", "fw": "Systran/faster-whisper-tiny",
             "cpp": "ggml-tiny.bin"},
    "base": {"mlx": "mlx-community/whisper-base-mlx", "fw": "Systran/faster-whisper-base",
             "cpp": "ggml-base.bin"},
    "small": {"mlx": "mlx-community/whisper-small-mlx", "fw": "Systran/faster-whisper-small",
              "cpp": "ggml-small.bin"},
    "medium": {"mlx": "mlx-community/whisper-medium-mlx", "fw": "Systran/faster-whisper-medium",
               "cpp": "ggml-medium.bin"},
    "large-v3": {"mlx": "mlx-community/whisper-large-v3-mlx", "fw": "Systran/faster-whisper-large-v3",
                 "cpp": "ggml-large-v3.bin"},
    "large-v3-turbo": {"mlx": "mlx-community/whisper-large-v3-turbo",
                       "fw": "mobiuslabsgmbh/faster-whisper-large-v3-turbo",
                       "cpp": "ggml-large-v3-turbo.bin"},
}
_MODEL_ALIASES = {"turbo": "large-v3-turbo", "large": "large-v3", "large-turbo": "large-v3-turbo",
                  "whisper-large-v3-turbo": "large-v3-turbo"}
_FW_FILES = ["config.json", "preprocessor_config.json", "model.bin", "tokenizer.json",
             "vocabulary.*"]
_MLX_FILES = ["config.json", "weights.safetensors", "weights.npz"]
_WHISPER_CPP_REPO = "ggerganov/whisper.cpp"


class STTError(RuntimeError):
    """Raised for any speech-to-text failure (bad audio, missing backend, missing model)."""


# --------------------------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------------------------
def _models_root() -> Path:
    try:
        from ananta.paths import ananta_home
        root = ananta_home() / "models" / "voice"
    except Exception:  # pragma: no cover - only if the package layout is broken
        root = Path.home() / ".local" / "share" / "ananta" / "models" / "voice"
    root.mkdir(parents=True, exist_ok=True)
    return root


def hf_cache_dir() -> Path:
    p = _models_root() / "hf"
    p.mkdir(parents=True, exist_ok=True)
    return p


def _offline() -> bool:
    return any(os.environ.get(k, "").strip().lower() in ("1", "true", "yes")
               for k in ("ANANTA_OFFLINE", "HF_HUB_OFFLINE"))


def _hf_snapshot(repo_id: str, allow_patterns: list[str] | None = None,
                 download: bool = True) -> str:
    """Return a local path for a HF repo, downloading into ANANTA_HOME only if needed/allowed."""
    try:
        from huggingface_hub import snapshot_download
    except ImportError as e:  # pragma: no cover
        raise STTError("huggingface_hub is not installed (pip install huggingface_hub)") from e
    cache = str(hf_cache_dir())
    rev = pinned_revision(repo_id)
    try:
        return snapshot_download(repo_id, cache_dir=cache, allow_patterns=allow_patterns,
                                 local_files_only=True, revision=rev)
    except Exception:
        if not download or _offline():
            if rev:
                # a copy downloaded before the pin (doctor reports it as "other revision"); never fetched here
                try:
                    return snapshot_download(repo_id, cache_dir=cache, allow_patterns=allow_patterns,
                                             local_files_only=True)
                except Exception:
                    pass
            raise STTError(
                f"Speech model {repo_id!r} is not downloaded yet and Ananta is offline. Run "
                f"`python -m ananta.voice.stt --download` once while online.") from None
    log.info("downloading speech model %s (revision %s) into %s", repo_id, rev or "latest", cache)
    try:
        # the revision pinned in config/model_pins.json (audit PS8): what is fetched is what was checked
        return snapshot_download(repo_id, cache_dir=cache, allow_patterns=allow_patterns, revision=rev)
    except Exception as e:
        raise STTError(f"Could not download speech model {repo_id!r}: {e}") from e


def pinned_revision(repo_id: str) -> str | None:
    """The commit config/model_pins.json pins for this Hugging Face repository (None when it is not pinned)."""
    try:
        from ..integrity import model_pins
        return next((m.get("revision") for m in model_pins() if m.get("repo") == repo_id), None) or None
    except Exception:
        return None


def _hf_cached(repo_id: str, allow_patterns: list[str] | None = None) -> bool:
    try:
        from huggingface_hub import snapshot_download
        try:
            snapshot_download(repo_id, cache_dir=str(hf_cache_dir()), allow_patterns=allow_patterns,
                              local_files_only=True, revision=pinned_revision(repo_id))
        except Exception:
            snapshot_download(repo_id, cache_dir=str(hf_cache_dir()), allow_patterns=allow_patterns,
                              local_files_only=True)
        return True
    except Exception:
        return False


def _module_available(name: str) -> bool:
    import importlib.util
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


def _is_apple_silicon() -> bool:
    return platform.system() == "Darwin" and platform.machine() in ("arm64", "aarch64")


def total_ram_gb() -> float:
    """Physical RAM in GB (best effort; 16.0 if unknown)."""
    try:
        import psutil  # type: ignore
        return psutil.virtual_memory().total / 1e9
    except Exception:
        pass
    try:
        if platform.system() == "Darwin":
            out = subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True,
                                 timeout=5).stdout.strip()
            return int(out) / 1e9
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1e9
    except Exception:
        return 16.0


def default_model_for(ram_gb: float, backend: str | None = None) -> str:
    """Recommended Whisper size for a machine with ``ram_gb`` of RAM.

    The LLM dominates memory, so speech gets what is left:
      * < 6 GB          -> "base"   (~150 MB)
      * 6 - 12 GB       -> "small"  (~0.5 GB; the 8 GB Mac tier)
      * >= 12 GB        -> "large-v3-turbo" (~1.6 GB fp16 on MLX, ~0.8 GB int8 on CPU)
    On a CPU-only backend (faster-whisper / whisper-cpp off Apple Silicon) turbo is accurate but
    slow (it measured slower than real time on a contended 4-core Xeon), so below 24 GB we
    recommend "small" there.  Override with ANANTA_STT_MODEL.
    """
    env = os.environ.get("ANANTA_STT_MODEL")
    if env:
        return env
    if ram_gb < 6:
        return "base"
    if ram_gb < 12:
        return "small"
    if backend in ("faster-whisper", "whisper-cpp") and not _is_apple_silicon() and ram_gb < 24:
        return "small"
    return "large-v3-turbo"


def _canonical_model(model: str) -> str:
    m = model.strip()
    return _MODEL_ALIASES.get(m.lower(), m)


def normalize_language(language: str | None) -> str | None:
    if language is None:
        return None
    lang = language.strip().lower().replace("_", "-")
    if lang in ("", "auto", "detect", "none"):
        return None
    names = {"english": "en", "hindi": "hi", "gujarati": "gu", "sanskrit": "sa", "marathi": "mr",
             "tamil": "ta", "bengali": "bn", "telugu": "te", "kannada": "kn", "urdu": "ur"}
    lang = names.get(lang, lang)
    return lang.split("-")[0]  # en-IN -> en, hi-IN -> hi


def allowed_languages() -> tuple[str, ...]:
    env = os.environ.get("ANANTA_STT_LANGUAGES")
    if env:
        langs = tuple(x.strip().lower() for x in env.split(",") if x.strip())
        if langs:
            return langs
    return SUPPORTED_LANGUAGES


def devanagari_to_gujarati(text: str) -> str:
    """Letter-for-letter Devanagari -> Gujarati (the Unicode blocks are parallel, offset 0x180)."""
    out = []
    for ch in unicodedata.normalize("NFD", text):
        o = ord(ch)
        if ch in "।॥":
            out.append(".")
        elif 0x0900 <= o <= 0x097F:
            g = chr(o + 0x180)
            out.append(g if unicodedata.name(g, "") else ch)
        else:
            out.append(ch)
    return unicodedata.normalize("NFC", "".join(out))


def _gu_via_hi() -> bool:
    return os.environ.get("ANANTA_STT_GU_VIA_HI", "1").strip().lower() not in ("0", "false", "no")


# Languages Whisper confuses with Hindi: fold their probability into "hi".
_FOLD_INTO = {"ur": "hi", "sa": "hi", "mr": "hi", "ne": "hi", "pa": "hi"}


def _pick_language(probs: dict[str, float], allowed: tuple[str, ...]) -> tuple[str, float]:
    folded: dict[str, float] = {}
    for code, p in probs.items():
        tgt = code
        if code not in allowed and _FOLD_INTO.get(code) in allowed:
            tgt = _FOLD_INTO[code]
        folded[tgt] = folded.get(tgt, 0.0) + float(p)
    cands = {c: folded.get(c, 0.0) for c in allowed}
    best = max(cands, key=cands.get) if cands else max(folded, key=folded.get)
    total = sum(cands.values()) or 1.0
    return best, cands.get(best, 0.0) / total


def build_prompt(language: str | None, prompt: str | None) -> str | None:
    """Vocabulary prompt for ``language`` plus the caller's prompt (trimmed to the most recent
    ~300 characters).  ANANTA_STT_VOCAB_PROMPT=0 disables the vocabulary part."""
    use_vocab = os.environ.get("ANANTA_STT_VOCAB_PROMPT", "1").strip().lower() not in ("0", "false", "no")
    base = _PROMPTS.get(language or "en", VOCAB_PROMPT) if use_vocab else ""
    if prompt:
        p = " ".join(prompt.split())
        if len(p) > _CALLER_PROMPT_MAX_CHARS:
            p = p[-_CALLER_PROMPT_MAX_CHARS:]
            p = p[p.find(" ") + 1:] if " " in p else p
        return f"{base} {p}".strip()
    return base or None


# --------------------------------------------------------------------------------------------
# Audio decoding
# --------------------------------------------------------------------------------------------
_MIME_SUFFIX = {
    "audio/webm": ".webm", "video/webm": ".webm", "audio/ogg": ".ogg", "audio/opus": ".opus",
    "audio/mp4": ".mp4", "video/mp4": ".mp4", "audio/m4a": ".m4a", "audio/x-m4a": ".m4a",
    "audio/aac": ".aac", "audio/mpeg": ".mp3", "audio/mp3": ".mp3", "audio/wav": ".wav",
    "audio/wave": ".wav", "audio/x-wav": ".wav", "audio/vnd.wave": ".wav", "audio/flac": ".flac",
    "audio/x-caf": ".caf", "audio/3gpp": ".3gp",
}


def find_ffmpeg() -> str | None:
    """ffmpeg binary: $ANANTA_FFMPEG, PATH, Homebrew locations, then imageio-ffmpeg's bundle."""
    cands = [os.environ.get("ANANTA_FFMPEG"), shutil.which("ffmpeg"), "/opt/homebrew/bin/ffmpeg",
             "/usr/local/bin/ffmpeg", "/usr/bin/ffmpeg"]
    for c in cands:
        if c and os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    try:
        import imageio_ffmpeg  # type: ignore
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and os.path.isfile(exe):
            return exe
    except Exception:
        pass
    return None


def _suffix_for(mime: str | None) -> str:
    base = (mime or "").split(";")[0].strip().lower()
    return _MIME_SUFFIX.get(base, ".bin")


def _decode_ffmpeg(audio: bytes, mime: str, ffmpeg: str):
    import numpy as np
    with tempfile.TemporaryDirectory(prefix="ananta-stt-") as td:
        src = os.path.join(td, "in" + _suffix_for(mime))
        with open(src, "wb") as f:
            f.write(audio)
        cmd = [ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-i", src, "-vn",
               "-ac", "1", "-ar", str(SAMPLE_RATE), "-f", "f32le", "-acodec", "pcm_f32le", "-"]
        try:
            proc = subprocess.run(cmd, capture_output=True, timeout=300)
        except subprocess.TimeoutExpired as e:
            raise STTError("ffmpeg timed out while decoding audio") from e
        if proc.returncode != 0 or not proc.stdout:
            err = proc.stderr.decode("utf-8", "replace").strip().splitlines()[-3:]
            raise STTError(f"Could not decode {mime or 'audio'} with ffmpeg: {' | '.join(err)}")
        return np.frombuffer(proc.stdout, dtype=np.float32).copy()


def _decode_pyav(audio: bytes):
    import numpy as np
    import av  # type: ignore
    chunks = []
    with av.open(io.BytesIO(audio), mode="r") as container:
        stream = next((s for s in container.streams if s.type == "audio"), None)
        if stream is None:
            raise STTError("no audio stream found")
        resampler = av.AudioResampler(format="flt", layout="mono", rate=SAMPLE_RATE)
        for frame in container.decode(stream):
            for out in resampler.resample(frame):
                chunks.append(out.to_ndarray().reshape(-1))
        for out in resampler.resample(None):
            chunks.append(out.to_ndarray().reshape(-1))
    if not chunks:
        raise STTError("audio contained no samples")
    return np.concatenate(chunks).astype(np.float32)


def _decode_wav_stdlib(audio: bytes):
    import numpy as np
    with wave.open(io.BytesIO(audio)) as w:
        sw, ch, sr, n = w.getsampwidth(), w.getnchannels(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    if sw == 2:
        x = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    elif sw == 4:
        x = np.frombuffer(raw, dtype="<i4").astype(np.float32) / 2147483648.0
    elif sw == 1:
        x = (np.frombuffer(raw, dtype=np.uint8).astype(np.float32) - 128.0) / 128.0
    else:
        raise STTError(f"unsupported WAV sample width {sw}")
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    if sr != SAMPLE_RATE and len(x):
        n_out = int(round(len(x) * SAMPLE_RATE / sr))
        x = np.interp(np.linspace(0, len(x) - 1, n_out), np.arange(len(x)), x).astype(np.float32)
    return x


def decode_audio(audio: bytes, mime: str = "audio/webm"):
    """Decode browser audio bytes to 16 kHz mono float32 numpy array."""
    if not audio:
        raise STTError("empty audio")
    errors = []
    ffmpeg = find_ffmpeg()
    if ffmpeg:
        try:
            return _decode_ffmpeg(audio, mime, ffmpeg)
        except STTError as e:
            errors.append(str(e))
    if _module_available("av"):
        try:
            return _decode_pyav(audio)
        except Exception as e:
            errors.append(f"PyAV: {e}")
    if audio[:4] == b"RIFF":
        try:
            return _decode_wav_stdlib(audio)
        except Exception as e:
            errors.append(f"wave: {e}")
    if not ffmpeg:
        errors.append("ffmpeg not found (brew install ffmpeg, or pip install imageio-ffmpeg)")
    raise STTError("Could not decode audio: " + "; ".join(errors))


# --------------------------------------------------------------------------------------------
# Silence compression (used for the MLX and whisper.cpp backends, which have no built-in VAD).
# Long pauses are shortened so Whisper does not hallucinate into them; timestamps are mapped
# back to the original audio.
# --------------------------------------------------------------------------------------------
class _TimeMap:
    def __init__(self, pieces: list[tuple[float, float, float]]):
        self.pieces = pieces  # (new_start, orig_start, length)

    def __call__(self, t: float) -> float:
        for ns, os_, ln in reversed(self.pieces):
            if t >= ns:
                return os_ + min(t - ns, ln)
        return t


def compress_silence(x, sr: int = SAMPLE_RATE, min_silence_s: float = 1.5, keep_s: float = 0.5):
    import numpy as np
    frame = int(0.03 * sr)
    if len(x) < frame * 10:
        return x, _TimeMap([(0.0, 0.0, len(x) / sr)])
    n = len(x) // frame
    rms = np.sqrt(np.mean(x[: n * frame].reshape(n, frame) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms + 1e-9)
    floor = float(np.percentile(db, 10))
    peak = float(np.percentile(db, 95))
    if peak - floor < 12:  # noisy or uniformly loud: don't touch
        return x, _TimeMap([(0.0, 0.0, len(x) / sr)])
    # Relative threshold only (browser mics differ by 30+ dB); never above peak - 15 dB.
    thr = min(floor + 0.3 * (peak - floor), peak - 15.0)
    quiet = db < thr
    min_frames = int(min_silence_s / 0.03)
    keep_frames = int(keep_s / 0.03)
    out, pieces = [], []
    i, pos_new, last = 0, 0.0, 0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if j - i >= min_frames:
                cut_from = i + keep_frames // 2
                cut_to = j - keep_frames // 2
                seg = x[last * frame: cut_from * frame]
                out.append(seg)
                pieces.append((pos_new, last * frame / sr, len(seg) / sr))
                pos_new += len(seg) / sr
                last = cut_to
            i = j
        else:
            i += 1
    seg = x[last * frame:]
    out.append(seg)
    pieces.append((pos_new, last * frame / sr, len(seg) / sr))
    y = np.concatenate(out).astype(np.float32)
    return y, _TimeMap(pieces)


# --------------------------------------------------------------------------------------------
# Confidence and term checks
# --------------------------------------------------------------------------------------------
def _phonetic_key(w: str) -> str:
    w = unicodedata.normalize("NFKD", w.lower())
    w = "".join(c for c in w if c.isalpha() and ord(c) < 128)
    for a, b in (("ee", "i"), ("oo", "u"), ("aa", "a"), ("w", "v"), ("sh", "s"), ("ph", "f"),
                 ("x", "ks"), ("z", "s"), ("ck", "k"), ("q", "k"), ("c", "k")):
        w = w.replace(a, b)
    w = re.sub(r"([bcdgjkpt])h", r"\1", w)  # drop aspiration: bh->b, dh->d
    w = re.sub(r"(.)\1+", r"\1", w)          # collapse doubles
    if len(w) > 4:
        w = re.sub(r"a$", "", w)              # Hindi drops the final schwa: Arjuna ~ Arjun
    return w


_TERM_KEYS: dict[str, str] = {}
for _t in VOCAB_TERMS:
    for _w in _t.split():
        _TERM_KEYS.setdefault(_phonetic_key(_w), _w)
for _v, _c in _TERM_VARIANTS.items():
    _TERM_KEYS.setdefault(_phonetic_key(_v), _c)
_EXACT_OK = {w.lower() for t in VOCAB_TERMS for w in t.split()} | set(_TERM_VARIANTS)


def term_near_miss(word: str) -> str | None:
    """If ``word`` looks like a garbled Sanskrit/Hindu term, return the likely intended term."""
    w = word.strip(".,;:!?\"'()[]{}—–-").lower()
    if w.endswith("'s"):
        w = w[:-2]
    if len(w) < 4 or not w.isascii() or not w.isalpha():
        return None
    if w in _EXACT_OK or w in _ENGLISH_NEAR_TERMS:
        return None
    key = _phonetic_key(w)
    if key in _TERM_KEYS:  # same sound, different spelling ("Bheeshma", "Arjun"): not a mishearing
        return None
    best, best_r = None, 0.0
    for k, term in _TERM_KEYS.items():
        if abs(len(k) - len(key)) > 4 or not k or k[0] != key[0]:
            continue
        r = difflib.SequenceMatcher(None, key, k).ratio()
        if r > best_r:
            best, best_r = term, r
    if best and best_r >= NEAR_MISS_RATIO:
        return best
    return None


_FUNCTION_WORDS = {
    "a", "an", "the", "and", "or", "but", "of", "to", "in", "on", "at", "is", "it", "i", "you",
    "he", "she", "we", "they", "be", "was", "are", "for", "as", "by", "with", "that", "this",
    "so", "do", "um", "uh", "hmm", "oh", "ah",
}


def _norm_text(s: str) -> str:
    return re.sub(r"[^\w]+", " ", s.lower()).strip()


# --------------------------------------------------------------------------------------------
# Backends.  Each returns {"language", "language_probability", "segments": [...]}, where a
# segment is {"start","end","text","avg_logprob","no_speech_prob","compression_ratio","words"}.
# --------------------------------------------------------------------------------------------
_MLX_EXECUTOR: concurrent.futures.ThreadPoolExecutor | None = None
_MLX_EXECUTOR_LOCK = threading.Lock()


def _mlx_executor() -> concurrent.futures.ThreadPoolExecutor:
    global _MLX_EXECUTOR
    with _MLX_EXECUTOR_LOCK:
        if _MLX_EXECUTOR is None:
            _MLX_EXECUTOR = concurrent.futures.ThreadPoolExecutor(
                max_workers=1, thread_name_prefix="ananta-mlx-stt")
        return _MLX_EXECUTOR


class _Backend:
    name = "?"

    def __init__(self, model: str):
        self.model = model

    def check(self) -> str | None:
        """Return an error string if the backend cannot run, else None (cheap; no loading)."""
        raise NotImplementedError

    def downloaded(self) -> bool:
        raise NotImplementedError

    def load(self) -> None:
        raise NotImplementedError

    def run(self, pcm, language: str | None, prompt_for: Callable[[str | None], str]) -> dict:
        raise NotImplementedError


class _FasterWhisper(_Backend):
    name = "faster-whisper"

    def __init__(self, model: str):
        super().__init__(model)
        self._m = None
        self.beam_size = int(os.environ.get("ANANTA_STT_BEAM", "1"))

    def _repo_or_path(self) -> str:
        if os.path.isdir(self.model):
            return self.model
        return _MODELS.get(self.model, {}).get("fw", self.model)

    def check(self) -> str | None:
        if not _module_available("faster_whisper"):
            return "faster-whisper is not installed (pip install faster-whisper)"
        if "/" not in self._repo_or_path() and not os.path.isdir(self.model):
            return f"unknown model {self.model!r} for faster-whisper"
        return None

    def downloaded(self) -> bool:
        p = self._repo_or_path()
        return os.path.isdir(p) or _hf_cached(p, _FW_FILES)

    def load(self) -> None:
        if self._m is not None:
            return
        from faster_whisper import WhisperModel
        p = self._repo_or_path()
        path = p if os.path.isdir(p) else _hf_snapshot(p, _FW_FILES)
        device, compute = "cpu", os.environ.get("ANANTA_STT_COMPUTE", "int8")
        try:
            import ctranslate2
            if ctranslate2.get_cuda_device_count() > 0:
                device, compute = "cuda", os.environ.get("ANANTA_STT_COMPUTE", "int8_float16")
        except Exception:
            pass
        threads = int(os.environ.get("ANANTA_STT_THREADS", "0")) or min(8, os.cpu_count() or 4)
        self._m = WhisperModel(path, device=device, compute_type=compute, cpu_threads=threads)

    def run(self, pcm, language, prompt_for):
        m = self._m
        info_prob = 1.0
        if language is None:
            allowed = allowed_languages()
            head = pcm[: 30 * SAMPLE_RATE]
            try:
                _, _, all_probs = m.detect_language(audio=head, vad_filter=len(pcm) > 5 * SAMPLE_RATE)
            except Exception:  # very short / silent audio: VAD removed everything
                _, _, all_probs = m.detect_language(audio=head)
            language, info_prob = _pick_language(dict(all_probs), allowed)
        segments, info = m.transcribe(
            pcm, language=language, task="transcribe", beam_size=self.beam_size,
            initial_prompt=prompt_for(language), condition_on_previous_text=True,
            vad_filter=True,
            vad_parameters={"min_silence_duration_ms": 1000, "speech_pad_ms": 300},
            word_timestamps=True, hallucination_silence_threshold=2.0,
            temperature=_TEMPERATURES,
        )
        out = []
        for s in segments:
            out.append({
                "start": float(s.start), "end": float(s.end), "text": s.text,
                "avg_logprob": float(s.avg_logprob), "no_speech_prob": float(s.no_speech_prob),
                "compression_ratio": float(s.compression_ratio),
                "words": [{"word": w.word, "start": float(w.start), "end": float(w.end),
                           "probability": float(w.probability)} for w in (s.words or [])],
            })
        return {"language": language, "language_probability": info_prob, "segments": out}


class _MLXWhisper(_Backend):
    name = "mlx-whisper"

    def __init__(self, model: str):
        super().__init__(model)
        self._path: str | None = None
        # fp16 on Apple GPU; fp32 elsewhere (MLX CPU on Linux is used only for testing).
        self.fp16 = _is_apple_silicon()

    def _repo_or_path(self) -> str:
        if os.path.isdir(self.model):
            return self.model
        return _MODELS.get(self.model, {}).get("mlx", self.model)

    def check(self) -> str | None:
        if not _module_available("mlx_whisper"):
            return "mlx-whisper is not installed (pip install mlx-whisper; Apple Silicon only)"
        if "/" not in self._repo_or_path():
            return f"unknown model {self.model!r} for mlx-whisper"
        return None

    def downloaded(self) -> bool:
        p = self._repo_or_path()
        return os.path.isdir(p) or _hf_cached(p, _MLX_FILES)

    def load(self) -> None:
        if self._path is not None:
            return
        p = self._repo_or_path()
        path = p if os.path.isdir(p) else _hf_snapshot(p, _MLX_FILES)

        def _load():
            import mlx.core as mx
            from mlx_whisper.transcribe import ModelHolder
            ModelHolder.get_model(path, mx.float16 if self.fp16 else mx.float32)

        _mlx_executor().submit(_load).result()
        self._path = path

    def run(self, pcm, language, prompt_for):
        path = self._path
        fp16 = self.fp16

        def work():
            import mlx.core as mx
            import mlx_whisper
            from mlx_whisper.audio import N_FRAMES, N_SAMPLES, log_mel_spectrogram, pad_or_trim
            from mlx_whisper.transcribe import ModelHolder

            dtype = mx.float16 if fp16 else mx.float32
            model = ModelHolder.get_model(path, dtype)
            lang, lprob = language, 1.0
            audio, tmap = compress_silence(pcm)
            if lang is None:
                mel = log_mel_spectrogram(audio[: N_SAMPLES], n_mels=model.dims.n_mels,
                                          padding=N_SAMPLES)
                seg = pad_or_trim(mel, N_FRAMES, axis=-2).astype(dtype)
                _, probs = model.detect_language(seg)
                lang, lprob = _pick_language(probs, allowed_languages())
            res = mlx_whisper.transcribe(
                audio, path_or_hf_repo=path, language=lang, task="transcribe",
                initial_prompt=prompt_for(lang), condition_on_previous_text=True,
                word_timestamps=True, hallucination_silence_threshold=2.0, fp16=fp16,
                verbose=None, temperature=_TEMPERATURES,
            )
            segs = []
            for s in res.get("segments", []):
                segs.append({
                    "start": tmap(float(s["start"])), "end": tmap(float(s["end"])),
                    "text": s["text"], "avg_logprob": float(s.get("avg_logprob", 0.0)),
                    "no_speech_prob": float(s.get("no_speech_prob", 0.0)),
                    "compression_ratio": float(s.get("compression_ratio", 1.0)),
                    "words": [{"word": w["word"], "start": tmap(float(w["start"])),
                               "end": tmap(float(w["end"])),
                               "probability": float(w.get("probability", 1.0))}
                              for w in s.get("words", [])],
                })
            return {"language": lang, "language_probability": lprob, "segments": segs}

        return _mlx_executor().submit(work).result()


def find_whisper_cpp() -> str | None:
    cands = [os.environ.get("ANANTA_WHISPER_CPP_BIN")] + [
        shutil.which(n) for n in ("whisper-cli", "whisper-cpp", "whisper")]
    cands += ["/opt/homebrew/bin/whisper-cli", "/usr/local/bin/whisper-cli"]
    for c in cands:
        if c and os.path.isfile(c) and os.access(c, os.X_OK):
            # Exclude the Python openai-whisper console script, which is also called "whisper".
            if os.path.basename(c) == "whisper":
                try:
                    with open(c, "rb") as f:
                        if f.read(2) == b"#!":
                            continue
                except OSError:
                    continue
            return c
    return None


class _WhisperCpp(_Backend):
    name = "whisper-cpp"

    def __init__(self, model: str):
        super().__init__(model)
        self._bin = find_whisper_cpp()
        self._model_path: str | None = None

    def _filename(self) -> str:
        if os.path.isfile(self.model):
            return self.model
        return _MODELS.get(self.model, {}).get("cpp", self.model)

    def check(self) -> str | None:
        if not self._bin:
            return "whisper.cpp binary not found (brew install whisper-cpp, or set ANANTA_WHISPER_CPP_BIN)"
        return None

    def _local_path(self) -> str | None:
        fn = self._filename()
        if os.path.isfile(fn):
            return fn
        local = _models_root() / "whisper-cpp" / fn
        if local.is_file():
            return str(local)
        try:
            from huggingface_hub import hf_hub_download
            return hf_hub_download(_WHISPER_CPP_REPO, fn, cache_dir=str(hf_cache_dir()),
                                   local_files_only=True)
        except Exception:
            return None

    def downloaded(self) -> bool:
        return self._local_path() is not None

    def load(self) -> None:
        if self._model_path:
            return
        p = self._local_path()
        if p is None:
            if _offline():
                raise STTError(f"whisper.cpp model {self._filename()} not downloaded (offline)")
            from huggingface_hub import hf_hub_download
            try:
                p = hf_hub_download(_WHISPER_CPP_REPO, self._filename(), cache_dir=str(hf_cache_dir()))
            except Exception as e:
                raise STTError(f"Could not download whisper.cpp model: {e}") from e
        self._model_path = p

    def run(self, pcm, language, prompt_for):
        import numpy as np
        audio, tmap = compress_silence(pcm)
        allowed = allowed_languages()
        with tempfile.TemporaryDirectory(prefix="ananta-wcpp-") as td:
            wav = os.path.join(td, "in.wav")
            with wave.open(wav, "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(SAMPLE_RATE)
                w.writeframes((np.clip(audio, -1, 1) * 32767).astype("<i2").tobytes())

            def call(lang: str | None) -> dict:
                out = os.path.join(td, "out")
                cmd = [self._bin, "-m", self._model_path, "-f", wav, "-l", lang or "auto",
                       "-ojf", "-of", out, "-np", "-t", str(min(8, os.cpu_count() or 4)),
                       ] + (["--prompt", prompt_for(lang)] if prompt_for(lang) else [])
                proc = subprocess.run(cmd, capture_output=True, timeout=1800)
                if proc.returncode != 0 or not os.path.exists(out + ".json"):
                    raise STTError("whisper.cpp failed: " +
                                   proc.stderr.decode("utf-8", "replace")[-300:])
                with open(out + ".json", encoding="utf-8", errors="replace") as f:
                    return json.load(f)

            data = call(language)
            lang = (data.get("result") or {}).get("language") or language or "en"
            if language is None and lang not in allowed:
                lang = _FOLD_INTO.get(lang, "en") if _FOLD_INTO.get(lang) in allowed else allowed[0]
                data = call(lang)
        segs = []
        for item in data.get("transcription", []):
            off = item.get("offsets", {})
            words, cur = [], None
            for tok in item.get("tokens", []):
                t = tok.get("text", "")
                if t.startswith("[_") or t.startswith("<|"):
                    continue
                p = float(tok.get("p", 1.0))
                to = tok.get("offsets", {})
                if cur is None or t.startswith(" "):
                    if cur:
                        words.append(cur)
                    cur = {"word": t, "start": tmap(to.get("from", 0) / 1000),
                           "end": tmap(to.get("to", 0) / 1000), "probability": p}
                else:
                    cur["word"] += t
                    cur["end"] = tmap(to.get("to", 0) / 1000)
                    cur["probability"] = min(cur["probability"], p)
            if cur:
                words.append(cur)
            lp = [w["probability"] for w in words] or [1.0]
            segs.append({"start": tmap(off.get("from", 0) / 1000), "end": tmap(off.get("to", 0) / 1000),
                         "text": item.get("text", ""),
                         "avg_logprob": float(np.mean(np.log(np.clip(lp, 1e-6, 1.0)))),
                         "no_speech_prob": 0.0, "compression_ratio": 1.0, "words": words})
        return {"language": lang, "language_probability": 1.0, "segments": segs}


_BACKENDS = {"faster-whisper": _FasterWhisper, "mlx-whisper": _MLXWhisper, "whisper-cpp": _WhisperCpp}


def _auto_backend() -> str:
    if _is_apple_silicon() and _module_available("mlx_whisper"):
        return "mlx-whisper"
    if _module_available("faster_whisper"):
        return "faster-whisper"
    if find_whisper_cpp():
        return "whisper-cpp"
    return "faster-whisper"  # reported as unavailable with an install hint


# --------------------------------------------------------------------------------------------
# Public class
# --------------------------------------------------------------------------------------------
class STT:
    """Speech-to-text front end used by the Ananta server.

    >>> stt = STT()                      # auto backend, RAM-based model
    >>> stt.available()["ok"]
    >>> stt.transcribe(webm_bytes, mime="audio/webm")["text"]
    """

    def __init__(self, backend: str = "auto", model: str | None = None):
        backend = (backend or "auto").strip().lower()
        backend = os.environ.get("ANANTA_STT_BACKEND", backend) if backend == "auto" else backend
        if backend == "auto":
            backend = _auto_backend()
        aliases = {"mlx": "mlx-whisper", "faster": "faster-whisper", "ctranslate2": "faster-whisper",
                   "whispercpp": "whisper-cpp", "whisper.cpp": "whisper-cpp"}
        backend = aliases.get(backend, backend)
        self.backend = backend
        self.model = _canonical_model(model or default_model_for(total_ram_gb(), backend))
        cls = _BACKENDS.get(backend)
        self._impl: _Backend | None = cls(self.model) if cls else None
        self._lock = threading.Lock()
        self._loaded = False
        self._load_error: str | None = None

    # ---- status ------------------------------------------------------------------------
    def available(self) -> dict:
        """Cheap status check (does not load or download the model)."""
        res: dict[str, Any] = {"ok": False, "backend": self.backend, "model": self.model,
                               "error": None, "loaded": self._loaded, "downloaded": False,
                               "ffmpeg": find_ffmpeg(), "languages": list(allowed_languages())}
        if self._impl is None:
            res["error"] = f"unknown STT backend {self.backend!r} (use one of {sorted(_BACKENDS)})"
            return res
        err = self._impl.check()
        if err:
            res["error"] = err
            return res
        res["downloaded"] = self._impl.downloaded()
        if self._load_error:
            res["error"] = self._load_error
            return res
        if not res["downloaded"] and _offline():
            res["error"] = "model not downloaded and offline mode is on"
            return res
        if not res["ffmpeg"] and not _module_available("av"):
            res["error"] = "no audio decoder: install ffmpeg (brew install ffmpeg) or imageio-ffmpeg"
            return res
        res["ok"] = True
        return res

    def load(self) -> None:
        """Load (and if needed download) the model now, e.g. at server start-up."""
        if self._impl is None:
            raise STTError(f"unknown STT backend {self.backend!r}")
        err = self._impl.check()
        if err:
            raise STTError(err)
        with self._lock:
            if self._loaded:
                return
            try:
                self._impl.load()
            except STTError as e:
                self._load_error = str(e)
                raise
            except Exception as e:  # import errors, corrupt files, OOM ...
                self._load_error = f"{type(e).__name__}: {e}"
                raise STTError(f"Could not load {self.backend} model {self.model}: {e}") from e
            self._loaded = True
            self._load_error = None

    status = available

    # ---- main entry point --------------------------------------------------------------
    def transcribe(self, audio: bytes, mime: str = "audio/webm", language: str | None = None,
                   prompt: str | None = None) -> dict:
        t0 = time.time()
        pcm = audio if not isinstance(audio, (bytes, bytearray, memoryview)) else decode_audio(bytes(audio), mime)
        import numpy as np
        pcm = np.asarray(pcm, dtype=np.float32).reshape(-1)
        duration = len(pcm) / SAMPLE_RATE
        lang = normalize_language(language)
        result: dict[str, Any] = {
            "text": "", "language": lang or "", "duration_s": round(duration, 3), "segments": [],
            "model": self.model, "backend": self.backend, "elapsed_s": 0.0, "low_confidence": [],
            "low_confidence_detail": [], "language_probability": None,
        }
        if duration > MAX_AUDIO_SECONDS:
            raise STTError(f"audio is {duration/60:.1f} min long; the limit is "
                           f"{MAX_AUDIO_SECONDS/60:.0f} min (ANANTA_STT_MAX_SECONDS)")
        if duration < 0.25 or float(np.max(np.abs(pcm))) < 1e-4:
            result["elapsed_s"] = round(time.time() - t0, 3)
            result["note"] = "no speech detected"
            return result
        self.load()
        # Gujarati: Whisper decodes Gujarati speech more accurately in Hindi mode (Devanagari)
        # than in Gujarati mode; the Devanagari is then mapped letter-for-letter to Gujarati
        # script.  Measured on FLEURS gu with turbo: CER 0.25 vs 0.48 (same 4 clips).
        gu_via_hi = lang == "gu" and _gu_via_hi()
        decode_lang = "hi" if gu_via_hi else lang
        with self._lock:
            try:
                raw = self._impl.run(pcm, decode_lang, lambda l: build_prompt(l, prompt))
            except STTError:
                raise
            except Exception as e:
                log.exception("transcription failed")
                raise STTError(f"{self.backend} transcription failed: {type(e).__name__}: {e}") from e
        if gu_via_hi:
            raw["language"] = "gu"
            for seg in raw.get("segments", []):
                seg["text"] = devanagari_to_gujarati(seg.get("text") or "")
                for w in seg.get("words") or []:
                    w["word"] = devanagari_to_gujarati(w["word"])
            result["note"] = "Gujarati decoded in Hindi mode and transliterated to Gujarati script"
        self._postprocess(raw, result, build_prompt(decode_lang if gu_via_hi else raw.get("language"), prompt))
        result["elapsed_s"] = round(time.time() - t0, 3)
        return result

    # ---- post-processing ---------------------------------------------------------------
    @staticmethod
    def _postprocess(raw: dict, result: dict, prompt_used: str | None) -> None:
        lang = raw.get("language") or result["language"] or ""
        result["language"] = lang
        result["language_probability"] = (round(float(raw["language_probability"]), 3)
                                          if raw.get("language_probability") is not None else None)
        norm_prompt = _norm_text(prompt_used or "")
        kept, prev_norm, repeats = [], None, 0
        for s in raw.get("segments", []):
            text = (s.get("text") or "").replace("\ufffd", "").strip()
            n = _norm_text(text)
            if not n:
                continue
            nsp, alp = s.get("no_speech_prob", 0.0), s.get("avg_logprob", 0.0)
            if text.lower() in _HALLUCINATIONS and (nsp > 0.3 or alp < -0.7):
                continue
            if len(n) > 12 and n in norm_prompt and (nsp > 0.2 or alp < -0.5 or len(n) > 40):
                continue  # the model echoed the vocabulary prompt
            if n == prev_norm:
                repeats += 1
                if repeats >= 2:  # third identical segment in a row: a decoding loop
                    continue
            else:
                repeats = 0
            prev_norm = n
            kept.append(dict(s, text=text))

        details: list[dict] = []
        for s in kept:
            seg_flagged = False
            if s.get("avg_logprob", 0.0) < LOW_SEGMENT_LOGPROB or s.get("compression_ratio", 1.0) > 2.4:
                details.append({"text": s["text"], "start": round(s["start"], 2),
                                "end": round(s["end"], 2), "reason": "low_confidence_segment",
                                "avg_logprob": round(s.get("avg_logprob", 0.0), 3)})
                seg_flagged = True
            for w in s.get("words") or []:
                word = w["word"].strip()
                bare = word.strip(".,;:!?\"'()[]{}—–-…।॥")
                if not bare:
                    continue
                sugg = term_near_miss(bare) if lang in ("en", "") else None
                low = (w.get("probability", 1.0) < LOW_WORD_PROB
                       and bare.lower() not in _FUNCTION_WORDS and len(bare) > 1)
                if sugg:
                    details.append({"text": bare, "start": round(w["start"], 2),
                                    "end": round(w["end"], 2), "reason": "possible_term_mishearing",
                                    "probability": round(w.get("probability", 1.0), 3),
                                    "suggestion": sugg})
                elif low and not seg_flagged:
                    details.append({"text": bare, "start": round(w["start"], 2),
                                    "end": round(w["end"], 2), "reason": "low_probability_word",
                                    "probability": round(w.get("probability", 1.0), 3)})
        segs_out = []
        for s in kept:
            seg = {"start": round(s["start"], 2), "end": round(s["end"], 2), "text": s["text"],
                   "avg_logprob": round(s.get("avg_logprob", 0.0), 3)}
            if s.get("no_speech_prob") is not None:
                seg["no_speech_prob"] = round(s["no_speech_prob"], 3)
            if s.get("words"):
                seg["words"] = [{"word": w["word"], "start": round(w["start"], 2),
                                 "end": round(w["end"], 2), "probability": round(w["probability"], 3)}
                                for w in s["words"]]
            segs_out.append(seg)
        result["segments"] = segs_out
        joiner = " "
        result["text"] = re.sub(r"\s+", " ", joiner.join(s["text"] for s in kept)).strip()
        result["low_confidence"] = list(dict.fromkeys(d["text"] for d in details))
        result["low_confidence_detail"] = details


# --------------------------------------------------------------------------------------------
# Prefetch (installer) and CLI
# --------------------------------------------------------------------------------------------
def _dir_bytes(path: str | None) -> int:
    if not path:
        return 0
    p = Path(path)
    if p.is_file():
        return p.stat().st_size
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file())


def prefetch(progress: Callable[[str], Any] = print, backend: str = "auto",
             model: str | None = None) -> dict:
    """Download/cache the default speech model for this machine so STT works offline later.

    Uses the same backend/model choice as ``STT()`` at runtime.  Idempotent (a fast no-op when
    already cached) and never raises: returns {"ok": False, "reason": ...} on any problem.
    """
    try:
        stt = STT(backend, model)
        impl = stt._impl
        if impl is None:
            return {"ok": False, "reason": f"unknown STT backend {stt.backend!r}"}
        err = impl.check()
        if err:
            return {"ok": False, "reason": err, "backend": stt.backend, "model": stt.model}
        cached = impl.downloaded()
        if not cached:
            progress(f"Downloading speech model {stt.model} for {stt.backend} "
                     f"(RAM {total_ram_gb():.0f} GB) into {hf_cache_dir()} ...")
        if isinstance(impl, _FasterWhisper):
            rp = impl._repo_or_path()
            path = rp if os.path.isdir(rp) else _hf_snapshot(rp, _FW_FILES)
        elif isinstance(impl, _MLXWhisper):
            rp = impl._repo_or_path()
            path = rp if os.path.isdir(rp) else _hf_snapshot(rp, _MLX_FILES)
        else:
            impl.load()
            path = impl._model_path
        size = _dir_bytes(path)
        progress(f"Speech model ready: {stt.backend} {stt.model} ({size/1e6:.0f} MB)"
                 + (" [already cached]" if cached else ""))
        if not find_ffmpeg() and not _module_available("av"):
            progress("warning: no ffmpeg found; install it (brew install ffmpeg) or "
                     "pip install imageio-ffmpeg so browser audio can be decoded")
        return {"ok": True, "backend": stt.backend, "model": stt.model, "bytes": size,
                "path": path, "cached": cached, "ffmpeg": find_ffmpeg()}
    except Exception as e:
        return {"ok": False, "reason": f"{type(e).__name__}: {e}"}


# --------------------------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------------------------
def _main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="python -m ananta.voice.stt", description=__doc__.split("\n")[0])
    ap.add_argument("--backend", default="auto")
    ap.add_argument("--model", default=None)
    ap.add_argument("--check", action="store_true", help="print backend status")
    ap.add_argument("--download", action="store_true", help="download the model for offline use")
    ap.add_argument("--transcribe", metavar="FILE")
    ap.add_argument("--language", default=None)
    ap.add_argument("--prompt", default=None)
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    stt = STT(a.backend, a.model)
    if a.download:
        print(json.dumps(prefetch(backend=a.backend, model=a.model), indent=1))
    if a.transcribe:
        data = Path(a.transcribe).read_bytes()
        mime = {".wav": "audio/wav", ".mp4": "audio/mp4", ".m4a": "audio/mp4", ".ogg": "audio/ogg",
                ".mp3": "audio/mpeg"}.get(Path(a.transcribe).suffix.lower(), "audio/webm")
        res = stt.transcribe(data, mime=mime, language=a.language, prompt=a.prompt)
        res = {k: v for k, v in res.items() if k != "segments"}
        print(json.dumps(res, ensure_ascii=False, indent=1))
    if a.check or not (a.download or a.transcribe):
        print(json.dumps(stt.available(), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
