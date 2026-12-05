"""Text-to-speech for Ananta (local, offline after the first model download).

Backends
--------
* ``kokoro``     Kokoro-82M (Apache-2.0 weights) via ``kokoro-onnx`` (MIT) on onnxruntime CPU.
                 English voices (US/UK) plus four Hindi voices.  Default.
* ``macos-say``  The built-in macOS ``say`` command (system voices such as Rishi / Veena for
                 Indian English and Lekha for Hindi, if installed).  Zero install, robotic.
* ``piper``      Optional: a ``piper`` CLI (piper-tts, GPL-3.0 code, run as a separate process)
                 with ``*.onnx`` voices you place under ``$ANANTA_HOME/models/voice/piper``.
                 Check each voice's MODEL_CARD: several Indian voices are non-commercial.
* ``none``       Voice output disabled.
* ``auto``       kokoro if ``kokoro_onnx`` is importable, else macos-say on macOS, else piper,
                 else none.

What is spoken is a *speech copy* of the text: markdown and citation markers ([3], [N1], [C2])
are removed, verse references ("BG 2.47") are expanded ("Bhagavad Gita, chapter 2, verse 47"),
and Sanskrit in IAST is rewritten through a small pronunciation lexicon ("Kṛṣṇa" -> "Krishna",
"Gītā" -> "Geeta", "Upaniṣad" -> "Upanishad").  For Kokoro, a second, phoneme-level lexicon
(IPA) fixes words its English G2P (espeak-ng) gets wrong, e.g. "Gita" (not "Jeeta"),
"Upanishad" (not "You-panishad"), "Yudhishthira" (no "th" as in "thin").  The displayed text is
never modified: callers keep their own copy.

Devanagari text is spoken with a Hindi voice (Kokoro ``hf_alpha``/``hm_omega``, or macOS
``Lekha``).  Kokoro has no Gujarati voice; Gujarati script is converted letter-for-letter to
Devanagari and read by the Hindi voice (intelligible, Hindi-accented; see README).

Output is 16-bit PCM WAV (``audio/wav``), which Safari, Chrome and Firefox all play.

CLI::

    python -m ananta.voice.tts --check
    python -m ananta.voice.tts --download
    python -m ananta.voice.tts --say "Krishna speaks to Arjuna in the Bhagavad Gītā 2.47" -o out.wav
"""
from __future__ import annotations

import hashlib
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
import urllib.request
import wave
from pathlib import Path
from typing import Any, Callable

log = logging.getLogger("ananta.voice.tts")

# Kokoro speaks briskly at 1.0; Ananta's "normal" pace is calmer.  The speed the caller passes (1.0 = normal) is
# multiplied by this.  Measured (Phase II, eval in docs/phase2/changes/voice.md): at 0.92 af_heart read 208 words
# per minute of speech (169 wpm over a whole reply with pauses), brisker than unhurried, reflective speech
# (~150 wpm).  0.84 gives about 190 / 155 wpm.
CALM_BASE_SPEED = float(os.environ.get("ANANTA_TTS_BASE_SPEED", "0.84"))
SAY_BASE_WPM = 165
TAIL_PAUSE_S = 0.12  # silence appended to each chunk so streamed sentences don't run together
DEFAULT_KOKORO_VOICE = "af_heart"
DEFAULT_KOKORO_HINDI_VOICE = {"f": "hf_alpha", "m": "hm_omega"}

_KOKORO_RELEASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
_KOKORO_FILES = {
    # name: (sha256, approx bytes)
    "kokoro-v1.0.onnx": ("7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5", 325532387),
    "kokoro-v1.0.int8.onnx": ("6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb", 92361271),
    "voices-v1.0.bin": ("bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d", 28214398),
}

# Voices worth offering in Ananta (grades from hexgrad/Kokoro-82M VOICES.md).
_KOKORO_VOICE_NOTES = {
    "af_heart": ("Heart", "en-US", "female", "Grade A. Warm and calm; Ananta default."),
    "af_bella": ("Bella", "en-US", "female", "Grade A-. Brighter, more animated."),
    "af_nicole": ("Nicole", "en-US", "female", "Grade B-. Soft, breathy, close-mic."),
    "bf_emma": ("Emma", "en-GB", "female", "Grade B-. Measured British voice."),
    "af_aoede": ("Aoede", "en-US", "female", "Grade C+."),
    "af_kore": ("Kore", "en-US", "female", "Grade C+."),
    "af_sarah": ("Sarah", "en-US", "female", "Grade C+."),
    "am_michael": ("Michael", "en-US", "male", "Grade C+. Best-rated US male voice."),
    "am_fenrir": ("Fenrir", "en-US", "male", "Grade C+. Deeper."),
    "am_puck": ("Puck", "en-US", "male", "Grade C+."),
    "bm_george": ("George", "en-GB", "male", "Grade C. Calm British male."),
    "bm_fable": ("Fable", "en-GB", "male", "Grade C."),
    "bm_lewis": ("Lewis", "en-GB", "male", "Grade D+."),
    "bf_isabella": ("Isabella", "en-GB", "female", "Grade C."),
    "hf_alpha": ("Alpha (Hindi)", "hi", "female", "Grade C. Reads Devanagari; also used for Gujarati."),
    "hf_beta": ("Beta (Hindi)", "hi", "female", "Grade C."),
    "hm_omega": ("Omega (Hindi)", "hi", "male", "Grade C."),
    "hm_psi": ("Psi (Hindi)", "hi", "male", "Grade C."),
}

# A short list offered first in Settings: (summary shown in the menu).
RECOMMENDED_VOICES = {
    "af_heart": "warm and calm (default)",
    "bf_emma": "measured, British",
    "am_michael": "gentle, male",
    "bm_george": "calm, British, male",
    "hf_alpha": "Indian accent (Hindi voice reading English)",
    "hm_omega": "Indian accent, male (Hindi voice reading English)",
}

_SAY_PREFERRED_EN = ("Rishi", "Veena", "Isha", "Samantha", "Daniel", "Karen", "Moira", "Alex")
_SAY_PREFERRED_HI = ("Lekha", "Kiyara", "Neel")
_SAY_NOVELTY = {"Albert", "Bad News", "Bahh", "Bells", "Boing", "Bubbles", "Cellos", "Good News",
                "Jester", "Organ", "Superstar", "Trinoids", "Whisper", "Wobble", "Zarvox", "Junior",
                "Ralph", "Fred", "Kathy", "Deranged", "Hysterical", "Pipe Organ"}


class TTSError(RuntimeError):
    """Raised for any synthesis failure (backend missing, model missing, bad input)."""


# ============================================================================================
# Text -> speech copy
# ============================================================================================
_CITATION_RE = re.compile(
    r"\s?\[\^?(?:[A-Za-z]{0,3}\d+[a-z]?)(?:\s*[,;–\-]\s*[A-Za-z]{0,3}\d+[a-z]?)*\]")
_FOOTNOTE_RE = re.compile(r"\[\^[^\]]+\]")
_URL_RE = re.compile(r"https?://\S+|www\.\S+")
_EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF☀-➿️‍]")


def strip_markup(text: str) -> str:
    """Remove markdown, HTML, citation markers and URLs, keeping the words to be spoken."""
    t = text.replace("\r\n", "\n")
    t = re.sub(r"```.*?```", " ", t, flags=re.S)            # code blocks
    t = re.sub(r"<[^>\n]{1,200}>", " ", t)                    # html tags
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)               # images
    t = re.sub(r"\[([^\]]+)\]\((?:[^)]*)\)", r"\1", t)        # links -> text
    t = _FOOTNOTE_RE.sub("", t)
    t = _CITATION_RE.sub("", t)                               # [3] [N1] [C2] [3, 4] [N1-N3]
    t = _URL_RE.sub(" ", t)
    t = re.sub(r"`([^`]*)`", r"\1", t)                        # inline code
    lines = []
    for line in t.split("\n"):
        s = line.strip()
        if re.fullmatch(r"[-*_=]{3,}", s) or re.fullmatch(r"\|?\s*:?-{2,}.*", s):
            lines.append("")                                  # rules, table separators
            continue
        s = re.sub(r"^#{1,6}\s*", "", s)                      # headings
        s = re.sub(r"^>\s?", "", s)                           # quotes
        s = re.sub(r"^(?:[-*+•]|\d{1,3}[.)])\s+", "", s)       # list bullets / numbers
        if s.startswith("|") or s.count(" | ") >= 1:
            s = ", ".join(c.strip() for c in s.strip("|").split("|") if c.strip())
            s = s + "." if s and not s.endswith((".", "!", "?")) else s
        if s and re.search(r"[\w)\]\"'’”]$", s) and (line.lstrip().startswith(("#", "-", "*", "+", "•"))
                                                    or re.match(r"\s*\d{1,3}[.)]\s", line)):
            s += "."                                          # headings / bullets end a sentence
        lines.append(s)
    t = "\n".join(lines)
    t = re.sub(r"(\*\*|__)(.+?)\1", r"\2", t)
    t = re.sub(r"(?<![\w*])[*_](?!\s)(.+?)(?<!\s)[*_](?![\w*])", r"\1", t)
    t = t.replace("*", "")
    t = _EMOJI_RE.sub("", t)
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r" +([,.;:!?])", r"\1", t)
    return t.strip()


# ---- verse references --------------------------------------------------------------------
_WORK_NAMES = {
    "bg": "Bhagavad Gita", "bhg": "Bhagavad Gita", "gita": "Gita", "gītā": "Gita",
    "bhagavad gita": "Bhagavad Gita", "bhagavad gītā": "Bhagavad Gita",
    "mbh": "Mahabharata", "mahabharata": "Mahabharata", "mahābhārata": "Mahabharata",
    "ram": "Ramayana", "ramayana": "Ramayana", "rāmāyaṇa": "Ramayana",
    "rv": "Rig Veda", "rig veda": "Rig Veda", "rigveda": "Rig Veda", "ṛgveda": "Rig Veda",
    "ys": "Yoga Sutras", "yoga sutras": "Yoga Sutras", "yoga sūtra": "Yoga Sutras",
    "bhp": "Bhagavata Purana", "sb": "Bhagavata Purana",
}
_REF_RE = re.compile(
    r"\b(BG|BhG|Bh\.?G\.?|Bhagavad\s+G[iī]t[aā]|G[iī]t[aā]|MBh|Mah[aā]bh[aā]rata|Ram|R[aā]m[aā]ya[nṇ]a|"
    r"RV|Rig\s?[Vv]eda|Rigveda|Ṛgveda|YS|Yoga\s+S[uū]tras?|BhP|SB)\.?\s+"
    r"(\d{1,3})[.:](\d{1,3})(?:[.:](\d{1,3}))?(?:\s*[-–]\s*(\d{1,3}))?\b")
# Any other named work: "Kaṭha Upaniṣad 1.2.20", "Brahma Sūtra 1.1.1", "Bhāgavata Purāṇa 10.14.8"
_NAMED_REF_RE = re.compile(
    r"\b((?:[A-ZĀĪŪŚṢṚ][\ẁ-ͯāīūṛṝḷṅñṭḍṇśṣṃṁḥ-]*\s+){1,3}"
    r"(?:Upani[sṣ]h?ad|S[uū]tras?|Pur[aā][nṇ]a|Sm[rṛ]ti|Sa[mṃ]hit[aā]|G[iī]t[aā]|Ved[aā]))\s+"
    r"(\d{1,3})[.:](\d{1,3})(?:[.:](\d{1,3}))?(?:\s*[-–]\s*(\d{1,3}))?\b")
# A bare "2.47" / "18:66" counts as chapter and verse only where the sentence points at a verse:
# "(2.47)", "in 2.47", "see 18.66", "verse 2.47".  Decimals ("2.5 hours", "3.5%") are left alone.
_BARE_REF_RE = re.compile(
    r"(?:(?<=\()|(?<=\b[Ii]n\s)|(?<=\b[Ss]ee\s)|(?<=\b[Aa]t\s)|(?<=\b[Ff]rom\s)|(?<=\bcf\.\s)|(?<=\b[Cc]f\s))"
    r"(\d{1,2})[.:](\d{1,3})(?:\s*[-–]\s*(\d{1,3}))?"
    r"(?![\d.:]?\d)(?!\s*(?:%|percent|per\s?cent|hours?|hrs?|minutes?|mins?|seconds?|years?|months?|weeks?|days?|"
    r"times|am|pm|a\.m|p\.m|kg|km|miles?|lakh|crore|million|billion|°))")

_ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
         "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
_TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]


def number_words(n: int) -> str:
    """0..999 in English words ("47" -> "forty-seven"); larger numbers are returned as digits."""
    if n < 0 or n > 999:
        return str(n)
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + ("-" + _ONES[n % 10] if n % 10 else "")
    rest = n % 100
    return _ONES[n // 100] + " hundred" + (" and " + number_words(rest) if rest else "")


def _nw(s: str | None) -> str:
    return number_words(int(s)) if s else ""


def _cv(a: str, b: str, c: str | None, end: str | None, units=("chapter", "verse"),
        units3=("chapter", "section", "verse")) -> str:
    if c:
        s = f"{units3[0]} {_nw(a)}, {units3[1]} {_nw(b)}, {units3[2]} {_nw(c)}"
    else:
        s = f"{units[0]} {_nw(a)}, {units[1]} {_nw(b)}"
    return s + (f" to {_nw(end)}" if end else "")


def expand_references(text: str) -> str:
    """Spell out verse references for the ear: "BG 2.47" -> "Bhagavad Gita, chapter two, verse forty-seven"."""
    def rep(m: re.Match) -> str:
        key = re.sub(r"\s+", " ", m.group(1).replace(".", "")).lower()
        name = _WORK_NAMES.get(key) or _WORK_NAMES.get(_ascii_fold(key)) or m.group(1)
        a, b, c, end = m.group(2), m.group(3), m.group(4), m.group(5)
        if name == "Rig Veda":
            return f"{name}, " + _cv(a, b, c, end, units3=("mandala", "hymn", "verse"))
        if name == "Yoga Sutras" and not c:
            return f"{name}, " + _cv(a, b, c, end, units=("chapter", "sutra"))
        if name == "Bhagavata Purana":
            return f"{name}, " + _cv(a, b, c, end, units3=("book", "chapter", "verse"))
        return f"{name}, " + _cv(a, b, c, end, units3=("book", "chapter", "verse"))
    text = _REF_RE.sub(rep, text)
    text = _NAMED_REF_RE.sub(lambda m: f"{m.group(1).strip()}, " + _cv(*m.group(2, 3, 4, 5)), text)
    # "verse 2.47" / "verses 2.47-48" with no work name
    text = re.sub(r"\b([Vv]erses?|[Ss]hlokas?|[Ś]lokas?)\s+(\d{1,3})[.:](\d{1,3})(?:\s*[-–]\s*(\d{1,3}))?\b",
                  lambda m: f"{m.group(1).lower()} {_nw(m.group(3))}"
                  + (f" to {_nw(m.group(4))}" if m.group(4) else "") + f" of chapter {_nw(m.group(2))}", text)
    text = _BARE_REF_RE.sub(lambda m: _cv(m.group(1), m.group(2), None, m.group(3)), text)
    return text


def soften_brackets(text: str) -> str:
    """Parentheses and leftover square brackets become commas, so they are heard as a light aside rather than
    read as symbols or run on without a breath."""
    t = re.sub(r"\s*[(\[]\s*([^()\[\]\n]{1,240}?)\s*[)\]]", r", \1,", text)
    t = re.sub(r"[()\[\]{}]", " ", t)
    t = re.sub(r",\s*([,.;:!?])", r"\1", t)
    t = re.sub(r"^\s*,\s*", "", t)
    return re.sub(r"\s+,", ",", t)


# ---- IAST / Sanskrit pronunciation lexicon --------------------------------------------------
# Tier 1 (all backends): IAST and common spellings -> plain speakable ASCII.  Applied only to the
# speech copy.  Keys are matched case-insensitively on word boundaries; the replacement keeps the
# capitalisation of the first letter.
LEXICON: dict[str, str] = {
    "kṛṣṇa": "Krishna", "krsna": "Krishna", "kṛṣṇā": "Krishna",
    "gītā": "Geeta", "bhagavadgītā": "Bhagavad Geeta",
    "bhagavad": "Bhagavad", "bhāgavata": "Bhaagavata",
    "yudhiṣṭhira": "Yudhishthira", "upaniṣad": "Upanishad", "upaniṣads": "Upanishads",
    "upaniṣadic": "Upanishadic", "draupadī": "Draupadi", "bhīṣma": "Bheeshma",
    "bhīma": "Bheema", "karṇa": "Karna", "kuntī": "Kunti", "arjuna": "Arjuna",
    "duryodhana": "Duryodhana", "dhṛtarāṣṭra": "Dhritarashtra", "saṃjaya": "Sanjaya",
    "sañjaya": "Sanjaya", "pāṇḍava": "Pandava", "pāṇḍavas": "Pandavas", "pāṇḍavāḥ": "Pandavas",
    "kaurava": "Kaurava", "kurukṣetra": "Kurukshetra", "mahābhārata": "Mahabharata",
    "rāmāyaṇa": "Ramayana", "rāma": "Rama", "sītā": "Seeta", "hanumān": "Hanuman",
    "lakṣmaṇa": "Lakshmana", "rāvaṇa": "Ravana", "vālmīki": "Valmiki", "vyāsa": "Vyasa",
    "śiva": "Shiva", "śaiva": "Shaiva", "viṣṇu": "Vishnu", "vaiṣṇava": "Vaishnava",
    "devī": "Devi", "durgā": "Durga", "lakṣmī": "Lakshmi", "pārvatī": "Parvati",
    "gaṇeśa": "Ganesha", "brahmā": "Brahma", "nārāyaṇa": "Narayana", "śrī": "Shree",
    "śrīmad": "Shreemad", "ātman": "Atman", "ātmā": "Atma", "mokṣa": "moksha",
    "saṃsāra": "samsara", "ahiṃsā": "ahimsa", "ṛṣi": "rishi", "ṛṣis": "rishis",
    "ṛgveda": "Rigveda", "ṛg": "Rig", "śaṅkara": "Shankara", "śaṅkarācārya": "Shankaracharya",
    "rāmānuja": "Ramanuja", "patañjali": "Patanjali", "īśvara": "Ishvara", "prakṛti": "prakriti",
    "puruṣa": "purusha", "guṇa": "guna", "guṇas": "gunas", "jñāna": "gyana", "vedānta": "Vedanta",
    "sāṃkhya": "Sankhya", "śāstra": "shastra", "śāstras": "shastras", "śloka": "shloka",
    "ślokas": "shlokas", "oṃ": "Om", "oṁ": "Om", "kāma": "kama", "artha": "artha",
    "svadharma": "svadharma", "niṣkāma": "nishkama", "yajña": "yagya", "tapas": "tapas",
    "brāhmaṇa": "Brahmana", "kṣatriya": "Kshatriya", "vaiśya": "Vaishya", "śūdra": "Shudra",
    "purāṇa": "Purana", "purāṇas": "Puranas", "smṛti": "smriti", "śruti": "shruti",
    "nāsadīya": "Nasadiya", "gāyatrī": "Gayatri", "naciketas": "Nachiketa", "yama": "Yama",
    "kaṭha": "Katha", "īśa": "Isha", "chāndogya": "Chandogya", "bṛhadāraṇyaka": "Brihadaranyaka",
    "māṇḍūkya": "Mandukya", "muṇḍaka": "Mundaka", "taittirīya": "Taittiriya",
    "kṛṣṇadvaipāyana": "Krishna Dvaipayana", "rādhā": "Radha", "yaśodā": "Yashoda",
    # added in Phase II: terms and names that recur in Ananta's replies
    "bhagavān": "Bhagavan", "bhagavan": "Bhagavan", "īśvara's": "Ishvara's", "vidura": "Vidura",
    "droṇa": "Drona", "droṇācārya": "Dronacharya", "abhimanyu": "Abhimanyu", "śakuni": "Shakuni",
    "gāndhārī": "Gandhari", "nārada": "Narada", "prahlāda": "Prahlada", "dhruva": "Dhruva",
    "sāvitrī": "Savitri", "satyavān": "Satyavan", "damayantī": "Damayanti", "ekalavya": "Ekalavya",
    "śabarī": "Shabari", "vibhīṣaṇa": "Vibhishana", "mīrābāī": "Meerabai", "mīrā": "Meera",
    "tulasīdāsa": "Tulsidas", "tulsīdās": "Tulsidas", "kabīr": "Kabir", "vivekānanda": "Vivekananda",
    "sthitaprajña": "sthitapragya", "vairāgya": "vairagya", "abhyāsa": "abhyasa", "śraddhā": "shraddha",
    "prasāda": "prasada", "sevā": "seva", "ahaṃkāra": "ahankara", "ahaṅkāra": "ahankara", "prāṇa": "prana",
    "samādhi": "samadhi", "dhyāna": "dhyana", "pūjā": "pooja", "kīrtana": "kirtana", "sādhanā": "sadhana",
    "karmayoga": "karma yoga", "karma-yoga": "karma yoga", "bhaktiyoga": "bhakti yoga",
    "jñānayoga": "gyana yoga", "svadharme": "svadharme", "kṣetra": "kshetra", "kṣetrajña": "kshetragya",
    "tyāga": "tyaga", "saṃnyāsa": "sannyasa", "sannyāsa": "sannyasa", "lokasaṃgraha": "loka sangraha",
    "sattva": "sattva", "rajas": "rajas", "māyā": "maya", "līlā": "leela", "nirvāṇa": "nirvana",
    "vāsanā": "vasana", "saṃskāra": "samskara", "saṃskāras": "samskaras", "anāsakti": "anasakti",
}

# Tier 2 (Kokoro only): phonemes (espeak-style IPA) for words espeak-ng mispronounces.
# Matched on the tier-1 output, case-insensitively, whole words, optional possessive 's.
KOKORO_IPA: dict[str, str] = {
    "gita": "ɡˈiːtɑː", "geeta": "ɡˈiːtɑː", "gitas": "ɡˈiːtɑːz",
    "bhagavad": "bˈʌɡəvəd", "bhagwad": "bˈʌɡəvəd", "bhaagavata": "bˈɑːɡəvətə",
    "bhagavata": "bˈɑːɡəvətə", "shreemad": "ʃɹˈiːməd", "shrimad": "ʃɹˈiːməd",
    "upanishad": "ʊpˈʌnɪʃəd", "upanishads": "ʊpˈʌnɪʃədz", "upanishadic": "ʊpˌʌnɪʃˈædɪk",
    "yudhishthira": "jʊdˈɪʃtɪɾə", "yudhishtira": "jʊdˈɪʃtɪɾə", "draupadi": "dɹˈaʊpədiː",
    "mahabharata": "məhˌɑːbˈɑːɹətə", "mahabharat": "məhˌɑːbˈɑːɹət",
    "ramayana": "ɹɑːmˈɑːjənə", "ramayan": "ɹɑːmˈɑːjən",
    "devi": "dˈeɪviː", "vedanta": "veɪdˈɑːntə", "vedantic": "veɪdˈɑːntɪk",
    "veda": "vˈeɪdə", "vedas": "vˈeɪdəz", "vedic": "vˈeɪdɪk", "rigveda": "ɹˈɪɡveɪdə",
    "atman": "ˈɑːtmən", "atma": "ˈɑːtmɑː", "moksha": "mˈoʊkʃə",
    "duryodhana": "dʊɹjˈoʊdənə", "dhritarashtra": "dɹˌɪtəɹˈɑːʃtɹə",
    "kurukshetra": "kˌʊɹʊkʃˈeɪtɹə", "pandava": "pˈɑːndəvə", "pandavas": "pˈɑːndəvəz",
    "kaurava": "kˈaʊɹəvə", "kauravas": "kˈaʊɹəvəz", "bheeshma": "bˈiːʃmə", "bhishma": "bˈiːʃmə",
    "bheema": "bˈiːmə", "bhima": "bˈiːmə", "hanuman": "hˈʌnʊmɑːn", "seeta": "sˈiːtɑː",
    "sita": "sˈiːtɑː", "lakshmana": "lˈʌkʃmənə", "lakshmi": "lˈʌkʃmiː", "parvati": "pˈɑːɹvətiː",
    "ganesha": "ɡəˈneɪʃə", "samsara": "sʌmsˈɑːɹə", "ahimsa": "əhˈɪmsɑː", "rishi": "ɹˈɪʃiː",
    "rishis": "ɹˈɪʃiːz", "shankara": "ʃˈʌŋkəɹə", "shankaracharya": "ʃˌʌŋkəɹɑːtʃˈɑːɹjə",
    "ramanuja": "ɹɑːmˈɑːnʊdʒə", "patanjali": "pətˈʌndʒəliː", "ishvara": "ˈiːʃvəɹə",
    "prakriti": "pɹˈʌkɹɪtiː", "purusha": "pˈʊɹʊʃə", "guna": "ɡˈʊnə", "gunas": "ɡˈʊnəz",
    "sattva": "sˈʌtvə", "rajas": "ɹˈʌdʒəs", "tamas": "tˈʌməs", "gyana": "ɡjˈɑːnə",
    "jnana": "ɡjˈɑːnə", "vyasa": "vjˈɑːsə", "valmiki": "vɑːlmˈiːkiː", "om": "ˈoʊm",
    "durga": "dˈʊɹɡɑː", "sanjaya": "sˈʌndʒəjə", "karna": "kˈʌɹnə", "kunti": "kˈʊntiː",
    "gandhari": "ɡɑːndˈɑːɹiː", "narada": "nˈɑːɹədə", "sadhana": "sˈɑːdənə", "guru": "ɡˈʊɹuː",
    "narayana": "nɑːɹˈɑːjənə", "vasudeva": "vˌɑːsʊdˈeɪvə", "radha": "ɹˈɑːdɑː",
    "yashoda": "jəʃˈoʊdɑː", "govinda": "ɡoʊvˈɪndə", "purana": "pʊɾˈɑːnə", "puranas": "pʊɾˈɑːnəz",
    "shruti": "ʃɹˈʊtiː", "smriti": "smɹˈɪtiː", "advaita": "ədvˈaɪtə", "dvaita": "dvˈaɪtə",
    "sankhya": "sˈɑːŋkjə", "samkhya": "sˈɑːŋkjə", "gayatri": "ɡˈɑːjətɹiː", "kali": "kˈɑːliː",
    "shakti": "ʃˈʌktiː", "nachiketa": "nˌʌtʃɪkˈeɪtɑː", "chandogya": "tʃɑːndˈoʊɡjə",
    "brihadaranyaka": "bɹˌɪhədˈɑːɹənjəkə", "taittiriya": "tˌaɪtɪɾˈiːjə", "katha": "kˈʌtə",
    "mandukya": "mɑːndˈuːkjə", "mundaka": "mˈʊndəkə", "isha": "ˈiːʃɑː", "shiva": "ʃˈɪvə",
    "vishnu": "vˈɪʃnuː", "krishna": "kɹˈɪʃnə", "arjuna": "ˈɑːɹdʒʊnə", "brahman": "bɹˈʌhmən",
    "brahma": "bɹˈʌhmɑː", "brahmana": "bɹˈɑːhmənə", "dharma": "dˈʌɹmə", "karma": "kˈʌɹmə",
    "bhakti": "bˈʌktiː", "yoga": "jˈoʊɡə", "shloka": "ʃlˈoʊkə", "shlokas": "ʃlˈoʊkəz",
    "mantra": "mˈʌntɹə", "mantras": "mˈʌntɹəz", "kshatriya": "kʃˈʌtɹɪjə", "shree": "ʃɹˈiː",
    "sri": "ʃɹˈiː", "yagya": "jˈʌɡjə", "nishkama": "nˈɪʃkɑːmə", "svadharma": "svədˈʌɹmə",
    "rama": "ɹˈɑːmə", "ravana": "ɹˈɑːvənə", "draupadi's": "dɹˈaʊpədiːz",
    # added in Phase II (espeak-ng en-us read these with English spelling rules)
    "bhagavan": "bˈʌɡəvɑːn", "bhagwan": "bˈʌɡvɑːn", "vidura": "vˈɪdʊɾə", "drona": "dɹˈoʊnə",
    "dronacharya": "dɹˌoʊnɑːtʃˈɑːɹjə", "abhimanyu": "ˌʌbɪmˈʌnjuː", "shakuni": "ʃˈʌkʊniː",
    "prahlada": "pɹəhlˈɑːdə", "savitri": "sˈɑːvɪtɹiː", "damayanti": "dˌʌməjˈʌntiː",
    "vibhishana": "vɪbˈiːʃənə", "vivekananda": "vˌɪveɪkˈɑːnəndə", "tulsidas": "tˈʊlsiːdɑːs",
    "sthitapragya": "stˌɪtəpɹˈʌɡjə", "vairagya": "vaɪɹˈɑːɡjə", "abhyasa": "əbjˈɑːsə",
    "shraddha": "ʃɹˈʌddɑː", "prasada": "pɹəsˈɑːdə", "prasad": "pɹəsˈɑːd", "seva": "sˈeɪvɑː",
    "ahankara": "əhˈʌŋkɑːɹə", "prana": "pɹˈɑːnə", "samadhi": "səmˈɑːdiː", "dhyana": "djˈɑːnə",
    "kirtana": "kˈiːɹtənə", "kirtan": "kˈiːɹtən", "sannyasa": "sənjˈɑːsə", "sannyasi": "sənjˈɑːsiː",
    "tyaga": "tjˈɑːɡə", "kshetra": "kʃˈeɪtɹə", "kshetragya": "kʃˌeɪtɹəɡjˈʌ", "leela": "lˈiːlɑː",
    "lila": "lˈiːlɑː", "maya": "mˈɑːjɑː", "vasana": "vˈɑːsənɑː", "vasanas": "vˈɑːsənɑːz",
    "samskara": "səmskˈɑːɹə", "samskaras": "səmskˈɑːɹəz", "anasakti": "ˌʌnɑːsˈʌktiː",
    "sangraha": "sˈʌŋɡɹəhə", "dharmic": "dˈʌɹmɪk", "karmic": "kˈʌɹmɪk", "sadhu": "sˈɑːduː",
    "swami": "swˈɑːmiː", "shastra": "ʃˈɑːstɹə", "shastras": "ʃˈɑːstɹəz", "rishikesh": "ɹˈɪʃiːkeɪʃ",
    "arjuna's": "ˈɑːɹdʒʊnəz", "krishna's": "kɹˈɪʃnəz", "satsang": "sˈʌtsʌŋ", "japa": "dʒˈʌpə",
    "upasana": "ʊpˈɑːsənə", "buddhi": "bˈʊddiː", "manas": "mˈʌnəs", "chitta": "tʃˈɪttə",
}

# Sanskrit compounds written as one word ("rajadharma", "karmayoga") are split before their last member so the
# member is found in the lexicons ("raja dharma").  Only these endings are split; no English word ends in them.
_COMPOUND_RE = re.compile(r"\b([A-Za-z]{3,}?)(dharma|karma|yoga|jnana|gyana|bhakti)\b")

_IAST_CHARS = "āīūṛṝḷḹṅñṭḍṇśṣṃṁḥĀĪŪṚṜḶṄÑṬḌṆŚṢṂṀḤ"
_IAST_GENERIC = [
    ("jñ", "gy"), ("Jñ", "Gy"), ("kṣ", "ksh"), ("Kṣ", "Ksh"), ("ś", "sh"), ("Ś", "Sh"),
    ("ṣ", "sh"), ("Ṣ", "Sh"), ("ṛ", "ri"), ("Ṛ", "Ri"), ("ṝ", "ree"), ("Ṝ", "Ree"),
    ("ḷ", "li"), ("ḹ", "lee"), ("ā", "a"), ("Ā", "A"), ("ī", "i"), ("Ī", "I"),
    ("ū", "u"), ("Ū", "U"), ("ṭ", "t"), ("Ṭ", "T"), ("ḍ", "d"), ("Ḍ", "D"), ("ṇ", "n"),
    ("Ṇ", "N"), ("ñ", "n"), ("Ñ", "N"), ("ṅ", "n"), ("Ṅ", "N"), ("ṃ", "m"), ("ṁ", "m"),
    ("Ṃ", "M"), ("Ṁ", "M"), ("ḥ", "h"), ("Ḥ", "H"), ("ē", "e"), ("ō", "o"),
]


def _ascii_fold(s: str) -> str:
    for a, b in _IAST_GENERIC:
        s = s.replace(a, b)
    return s


def _match_case(src: str, rep: str) -> str:
    if src[:1].isupper() and rep[:1].islower():
        return rep[:1].upper() + rep[1:]
    return rep


_LEX_RE = re.compile(r"(?<![\w])(" + "|".join(sorted(map(re.escape, LEXICON), key=len, reverse=True))
                     + r")(?![\w])", re.I)
_IAST_WORD_RE = re.compile(r"[\w'’]*[" + _IAST_CHARS + r"][\w'’]*")


def apply_lexicon(text: str) -> str:
    """Rewrite IAST / Sanskrit spellings into speakable ASCII (speech copy only).

    Idempotent: applying it twice gives the same result.
    """
    t = unicodedata.normalize("NFC", text)
    t = _LEX_RE.sub(lambda m: _match_case(m.group(0), LEXICON[m.group(0).lower()]), t)

    def generic(m: re.Match) -> str:
        w = m.group(0)
        w = re.sub(r"c(?!h)", "ch", w)          # IAST c = "ch" (only in words with diacritics)
        w = re.sub(r"C(?!h)", "Ch", w)
        w = _ascii_fold(w)
        tail = ""
        cm = _COMPOUND_RE.fullmatch(w)
        if cm and w.lower() not in KOKORO_IPA:
            w, tail = cm.group(1), " " + cm.group(2)
        # English spelling rules read Sanskrit aspirates wrongly ("ph" as f, "th" as in "thin", "dh"/"bh" split
        # across syllables); an English voice has no aspiration, so the plain consonant is the closest sound.
        # Only words that carried IAST diacritics (certainly Sanskrit) are respelled this way.
        return re.sub(r"([PpTtDdBbKkGg])h", r"\1", w) + tail
    t = _IAST_WORD_RE.sub(generic, t)

    def compound(m: re.Match) -> str:
        if m.group(0).lower() in KOKORO_IPA or m.group(0).lower() in LEXICON:
            return m.group(0)
        return m.group(1) + " " + m.group(2)
    return _COMPOUND_RE.sub(compound, t)


# ---- Indic scripts --------------------------------------------------------------------------
def _script_counts(text: str) -> dict[str, int]:
    c = {"deva": 0, "gujr": 0, "latin": 0}
    for ch in text:
        o = ord(ch)
        if 0x0900 <= o <= 0x097F or 0xA8E0 <= o <= 0xA8FF:
            c["deva"] += 1
        elif 0x0A80 <= o <= 0x0AFF:
            c["gujr"] += 1
        elif ch.isalpha() and o < 0x0250:
            c["latin"] += 1
    return c


def dominant_script(text: str) -> str:
    c = _script_counts(text)
    best = max(c, key=c.get)
    return best if c[best] > 0 else "latin"


def gujarati_to_devanagari(text: str) -> str:
    """Letter-for-letter Gujarati -> Devanagari (the two Unicode blocks are parallel)."""
    out = []
    for ch in text:
        o = ord(ch)
        if 0x0A80 <= o <= 0x0AFF:
            d = chr(o - 0x0180)
            out.append(d if unicodedata.name(d, "") else ch)
        else:
            out.append(ch)
    return "".join(out)


_DEVA_CONS = {
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "n", "च": "ch", "छ": "chh", "ज": "j",
    "झ": "jh", "ञ": "n", "ट": "t", "ठ": "th", "ड": "d", "ढ": "dh", "ण": "n", "त": "t",
    "थ": "th", "द": "d", "ध": "dh", "न": "n", "प": "p", "फ": "ph", "ब": "b", "भ": "bh",
    "म": "m", "य": "y", "र": "r", "ल": "l", "ळ": "l", "व": "v", "श": "sh", "ष": "sh",
    "स": "s", "ह": "h", "क़": "q", "ख़": "kh", "ग़": "g", "ज़": "z", "ड़": "r", "ढ़": "rh", "फ़": "f",
}
_DEVA_VOW = {"अ": "a", "आ": "aa", "इ": "i", "ई": "ee", "उ": "u", "ऊ": "oo", "ऋ": "ri", "ए": "e",
             "ऐ": "ai", "ओ": "o", "औ": "au", "ॐ": "om"}
_DEVA_MATRA = {"ा": "aa", "ि": "i", "ी": "ee", "ु": "u", "ू": "oo", "ृ": "ri", "े": "e", "ै": "ai",
               "ो": "o", "ौ": "au", "ॅ": "e", "ॉ": "o"}


def devanagari_to_latin(text: str) -> str:
    """Rough, speakable romanisation of Devanagari (for English voices only)."""
    text = unicodedata.normalize("NFC", gujarati_to_devanagari(text))
    out: list[str] = []
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if nxt == "़" and ch + nxt in _DEVA_CONS:
            ch, i = ch + nxt, i + 1
            nxt = text[i + 1] if i + 1 < n else ""
        if ch in _DEVA_CONS:
            out.append(_DEVA_CONS[ch])
            if nxt == "्":
                i += 2
                continue
            if nxt in _DEVA_MATRA:
                out.append(_DEVA_MATRA[nxt])
                i += 2
                continue
            # inherent vowel, dropped at word end (schwa deletion)
            nn = text[i + 1] if i + 1 < n else ""
            if nn and (nn in _DEVA_CONS or nn in "ंँः"):
                out.append("a")
            elif nn and not nn.isspace() and nn not in "।॥,.!?;:":
                out.append("a")
            i += 1
            continue
        if ch in _DEVA_VOW:
            out.append(_DEVA_VOW[ch])
        elif ch in "ंँ":
            out.append("n")
        elif ch == "ः":
            out.append("h")
        elif ch in "।॥":
            out.append(".")
        elif "०" <= ch <= "९":
            out.append(str(ord(ch) - ord("०")))
        elif ch in ("ऽ", "़", "्"):
            pass
        else:
            out.append(ch)
        i += 1
    s = "".join(out)
    s = re.sub(r"\.(\s*\d+\s*\.)+", ".", s)  # ॥ ४७ ॥ verse numbers
    return s


_ENGLISH_STOP = {"the", "and", "of", "to", "is", "in", "that", "you", "your", "a", "an", "for", "not", "be", "who",
                 "his", "he", "it", "with", "on", "are", "as", "by", "this", "or", "from", "all", "one", "what"}
# Quoted Sanskrit written in IAST ("karmaṇy evādhikāras te …") is converted to Devanagari and read by the Hindi
# voice, whose letter-to-sound rules know aspirated and retroflex consonants.  ANANTA_TTS_SANSKRIT_VIA_DEVA=0
# keeps it with the English voice (via the respelling lexicon).
SANSKRIT_VIA_DEVANAGARI = os.environ.get("ANANTA_TTS_SANSKRIT_VIA_DEVA", "1").strip() not in ("0", "false", "no")


def is_iast_sanskrit(text: str) -> bool:
    """True for a line of Sanskrit in IAST (not an English sentence that mentions a Sanskrit word or two)."""
    words = re.findall(r"[^\W\d_]+", unicodedata.normalize("NFC", text))
    if len(words) < 2 or _script_counts(text)["deva"] + _script_counts(text)["gujr"]:
        return False
    iast = sum(1 for w in words if any(ch in _IAST_CHARS for ch in w))
    stop = sum(1 for w in words if w.lower() in _ENGLISH_STOP)
    return iast >= 2 and iast / len(words) >= 0.34 and stop <= max(1, len(words) // 8)


def iast_to_devanagari(text: str) -> str:
    try:
        from indic_transliteration import sanscript
    except Exception:            # optional dependency: keep the IAST (the lexicon respells it)
        return text
    t = unicodedata.normalize("NFC", text).lower()
    t = re.sub(r"[“”\"‘’«»]", "", t)
    return sanscript.transliterate(t, sanscript.IAST, sanscript.DEVANAGARI)


def _strip_verse_numbers(text: str) -> str:
    return re.sub(r"[।॥]\s*[०-९\d]+\s*[।॥]", "।", text)


def speech_text(text: str, latin_only: bool = True) -> str:
    """The full speech-copy pipeline for an English voice."""
    t = strip_markup(text)
    t = expand_references(t)
    t = soften_brackets(t)
    t = apply_lexicon(t)
    if latin_only and _script_counts(t)["deva"] + _script_counts(t)["gujr"]:
        t = re.sub(r"[ऀ-ॿ઀-૿][ऀ-ॿ઀-૿\s।॥०-९]*",
                   lambda m: devanagari_to_latin(m.group(0)) + " ", t)
    t = re.sub(r"\s+", " ", t)
    return re.sub(r" +([,.;:!?])", r"\1", t).strip()


# ---- planning speech: chunks, pauses, quoted scripture ---------------------------------------
_ABBREV = {"e.g", "i.e", "etc", "vs", "dr", "mr", "mrs", "ms", "st", "sri", "shri", "ch", "v",
           "vv", "cf", "no", "vol", "pp", "p", "ca", "approx", "fig", "lit", "skt", "trans"}
_MIN_CHUNK = 24
_MAX_CHUNK = 220
# The first chunk of a reply is kept short so the voice starts sooner (it is synthesised alone, before
# anything else can play).
_FIRST_CHUNK_MAX = 90

# Silence after a chunk, in milliseconds.  Calm and unhurried, but not slow: a breath between clauses, a
# fuller pause between sentences, a longer one at a paragraph break, and space around quoted scripture so it is
# heard as a quotation rather than as Ananta's own words.
PAUSE_MS = {"clause": 160, "sentence": 340, "question": 420, "paragraph": 760,
            "before_verse": 520, "after_verse": 680, "end": 0}
# Quoted scripture is read a little slower than Ananta's own words (multiplies the speed).
VERSE_SPEED = float(os.environ.get("ANANTA_TTS_VERSE_SPEED", "0.9"))

_MARK, _VQ_OPEN, _VQ_CLOSE = "", "", ""   # private-use sentinels, never in real text
_QUOTE_SPAN_RE = re.compile(r'“([^“”\n]{2,800}?)”|"([^"\n]{2,800}?)"|«\s*([^«»\n]{2,800}?)\s*»|„([^„“”\n]{2,800}?)[“”]')
_INDIC_OR_IAST_RE = re.compile("[ऀ-ॿ઀-૿]|[" + "āīūṛṝḷṅñṭḍṇśṣḥṃṁĀĪŪṚṢŚ" + "]")
_USER_WORDS_RE = re.compile(r"^[\s,.;:" + _MARK + r"]*\(?\s*these are your words", re.I)
# Words that tie a quotation to scripture (a compact copy of the guide's own check, so the voice module stays
# importable on its own).
_SCRIPTURE_VOICE_RE = re.compile(
    r"(?i)\b(?:k[rṛ]i?[sṣ]h?[nṇ]a|arjuna|the\s+lord|bhagavan|bhagwan|god|g[iī]t[aā]|upani[sṣ]h?ads?|scriptures?|"
    r"vedas?|r[aā]ma|[sś]iva|shiva|vy[aā]sa|sanjaya|the\s+(?:verse|text|sloka|shloka|sutra|teaching)|"
    r"mah[aā]bh[aā]rata|r[aā]m[aā]ya[nṇ]a|the\s+epics?|bh[iī][sṣ]h?ma|vidura|yudhi[sṣ][tṭ]h?ira|v[aā]lm[iī]ki|"
    r"pata[nñ]jali|bh[aā]gavata(?:m|\s+pur[aā][nṇ]a)?|[sś]h?a[nṅ]kara(?:c[aā]rya)?|r[aā]m[aā]nuja|kabir|"
    r"tulsidas|m[iī]r[aā])\b")
_OPEN_QUOTE_RE = re.compile(r"[\"“«„]|(?:^|\s)[‘']")
_SENT_END_RE = re.compile(r"[.!?।॥…]+[\"'”’)\]" + _VQ_CLOSE + _MARK + r"]*(?=\s|$)")


def _mark_quotes(para: str) -> str:
    """Wrap quoted scripture in sentinels; keep a trace (_MARK) of each citation marker."""
    t = _CITATION_RE.sub(_MARK, _FOOTNOTE_RE.sub("", para))

    def q(m: re.Match) -> str:
        body = next(g for g in m.groups() if g is not None)
        after = t[m.end():m.end() + 80]
        if _USER_WORDS_RE.match(after):                      # the person's own words, quoted back
            return m.group(0)
        lead = re.split(r"[.!?]\s", t[max(0, m.start() - 200):m.start()])[-1]
        words = len(re.findall(r"\w+", body))
        cited = bool(re.match(r"[\s,.;:!?]*" + _MARK, after)) or body.rstrip(" .,;").endswith(_MARK)
        indic = bool(_INDIC_OR_IAST_RE.search(body))
        if (words >= 4 and (cited or indic or _SCRIPTURE_VOICE_RE.search(lead))) or (indic and words >= 2):
            return _VQ_OPEN + body.strip() + _VQ_CLOSE
        return m.group(0)
    return _QUOTE_SPAN_RE.sub(q, t)


def _sentences(para: str) -> list[str]:
    """Split a paragraph at sentence ends, respecting abbreviations, initials and quoted verses."""
    out: list[str] = []
    pos = 0
    for m in _SENT_END_RE.finditer(para):
        if m.group(0).startswith(".") and not m.group(0).startswith(".."):
            word = re.search(r"(\S+)$", para[pos:m.start()])
            w = word.group(1).lower().strip("(") if word else ""
            if w in _ABBREV or re.fullmatch(r"[A-Za-z]", w):
                continue
        before = para[:m.start()]
        if before.count(_VQ_OPEN) > before.count(_VQ_CLOSE) and _VQ_CLOSE not in m.group(0):
            continue                                          # inside a quoted verse: keep it whole
        s = para[pos:m.end()].strip()
        if s:
            out.append(s)
        pos = m.end()
    rest = para[pos:].strip()
    if rest:
        out.append(rest)
    return out


def _early_ok(raw: str) -> bool:
    """May this piece of a *draft* be spoken before the reply has been verified?

    Only plain sentences in Ananta's own voice: no quotation, citation marker, number or verse reference,
    Sanskrit/Indic text, or naming of scripture or its speakers.  Verification can change exactly those things
    (it removes unverifiable quotation marks, corrects speaker attributions, drops unknown markers, flags
    non-existent references), so they always wait for the verified text."""
    return not (_MARK in raw or _VQ_OPEN in raw or _OPEN_QUOTE_RE.search(raw) or re.search(r"\d", raw)
                or _INDIC_OR_IAST_RE.search(raw) or _SCRIPTURE_VOICE_RE.search(raw))


def _clean_piece(s: str) -> str:
    s = s.replace(_MARK, "").replace(_VQ_OPEN, "").replace(_VQ_CLOSE, "")
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r" +([,.;:!?])", r"\1", s).strip()
    return s.strip(" ,;") if not re.search(r"\w", s[-1:] or "") else s


def plan_speech(text: str, partial: bool = False) -> list[dict]:
    """Plan a reply for streamed speech: a list of ``{"text", "kind", "pause_ms", "early_ok"}``.

    * ``text`` is display-ready (markdown and citation markers removed; the pronunciation lexicon is applied
      later, by ``synthesize``).
    * ``kind`` is ``"verse"`` for quoted scripture (a quotation followed by a citation marker, or introduced by
      a scriptural voice, or in Sanskrit/Indic script, or a blockquote), else ``"speech"``.
    * ``pause_ms`` is the silence to leave after the chunk.
    * ``early_ok`` marks chunks that may be spoken from the streamed draft before verification (``_early_ok``).

    ``partial=True`` is for a draft that is still streaming: chunks of the last (possibly unfinished) sentence
    are withheld, and so is a trailing short chunk that could still merge with what follows.  The plan of a
    growing draft is therefore prefix-stable: chunks once returned keep their text as more text arrives.
    """
    if not text or not text.strip():
        return []
    raw = text.replace("\r\n", "\n")
    raw = re.sub(r"```.*?```", " ", raw, flags=re.S)
    paras = [p for p in re.split(r"\n\s*\n", raw) if p.strip()]
    # pieces: (raw_text, kind, sentence_id, paragraph_id, piece_index_in_sentence)
    pieces: list[list] = []
    sid = 0
    scripts = [dominant_script(p) for p in paras]
    latin_reply = scripts.count("latin") > len(scripts) - scripts.count("latin")
    for pi, para in enumerate(paras):
        lines = [ln for ln in para.split("\n") if ln.strip()]
        is_block = lines and all(ln.lstrip().startswith(">") for ln in lines)
        # a paragraph in Devanagari/Gujarati inside an English reply is a quoted verse
        is_block = is_block or (latin_reply and dominant_script(para) in ("deva", "gujr")
                                and _VQ_OPEN not in para and len(para.split()) >= 2)
        if is_block:
            body = " ".join(re.sub(r"^\s*>\s?", "", ln) for ln in lines)
            marked = _mark_quotes(body)
            if len(re.findall(r"\w+", body)) >= 4 and _VQ_OPEN not in marked:
                marked = _VQ_OPEN + marked.strip() + _VQ_CLOSE
            para_lines = [marked]
        else:
            # every markdown line (heading, bullet, table row) ends a sentence of its own; soft-wrapped prose
            # lines are joined again
            joined: list[str] = []
            for ln in lines:
                structural = re.match(r"\s*(?:#{1,6}\s|[-*+•]\s|\d{1,3}[.)]\s|\||>)", ln)
                if joined and not structural and not joined[-1].startswith("\0"):
                    joined[-1] += " " + ln.strip()
                else:
                    joined.append(("\0" if structural else "") + ln)
            para_lines = [_mark_quotes(ln.lstrip("\0")) for ln in joined]
        for ln in para_lines:
            t = strip_markup(ln)
            t = _strip_verse_numbers(t)
            if not t:
                continue
            for sent in _sentences(t):
                segs = [s for s in re.split("(" + _VQ_OPEN + ".*?" + _VQ_CLOSE + ")", sent) if s.strip()]
                k = 0
                for seg in segs:
                    kind = "verse" if seg.startswith(_VQ_OPEN) else "speech"
                    clean = _clean_piece(seg)
                    if not re.search(r"\w", clean):
                        continue                                      # stray punctuation after a quotation
                    parts = _split_long(clean) if len(clean) > _MAX_CHUNK else [clean]
                    early = kind == "speech" and _early_ok(seg)
                    for part in parts:
                        pieces.append([part, kind, sid, pi, k, early])
                        k += 1
                sid += 1
    if partial and pieces:
        last = pieces[-1][2]
        pieces = [p for p in pieces if p[2] != last]
    # merge short speech chunks forward, within a paragraph
    merged: list[list] = []
    for p in pieces:
        prev = merged[-1] if merged else None
        if prev and prev[1] == p[1] == "speech" and prev[3] == p[3] and len(prev[0]) < _MIN_CHUNK \
                and len(prev[0]) + len(p[0]) + 1 <= _MAX_CHUNK and dominant_script(prev[0]) == dominant_script(p[0]):
            prev[0] = prev[0] + " " + p[0]
            prev[2], prev[4], prev[5] = p[2], p[4], prev[5] and p[5]
        else:
            merged.append(list(p))
    if partial and merged and len(merged[-1][0]) < _MIN_CHUNK:
        merged.pop()
    # a short first chunk: speech begins after one clause, not one long sentence
    if merged and merged[0][1] == "speech" and len(merged[0][0]) > _FIRST_CHUNK_MAX:
        first = merged[0][0]
        cut = None
        for m in re.finditer(r"[,;:—–]\s+", first):
            if 20 <= m.start() <= _FIRST_CHUNK_MAX and len(first) - m.end() >= 12:
                cut = m
                break
        if cut:
            a, b = first[:cut.end()].strip(), first[cut.end():].strip()
            merged[0:1] = [[a, "speech", merged[0][2], merged[0][3], -1, merged[0][5]],
                           [b] + merged[0][1:]]
    out: list[dict] = []
    for i, (t, kind, s_id, p_id, _k, early) in enumerate(merged):
        nxt = merged[i + 1] if i + 1 < len(merged) else None
        if nxt is None:
            pause = PAUSE_MS["end"] if not partial else PAUSE_MS["sentence"]
        elif nxt[3] != p_id:
            pause = PAUSE_MS["paragraph"]
        elif nxt[2] != s_id:
            pause = PAUSE_MS["question"] if t.rstrip("\"'”’) ").endswith("?") else PAUSE_MS["sentence"]
        else:
            pause = PAUSE_MS["clause"]
        if nxt is not None and nxt[1] == "verse" and kind != "verse":
            pause = max(pause, PAUSE_MS["before_verse"])
        if kind == "verse" and (nxt is None or nxt[1] != "verse"):
            pause = max(pause, PAUSE_MS["after_verse"] if nxt is not None else 0)
        if re.search(r"\w", t):
            out.append({"text": t, "kind": kind, "pause_ms": pause, "early_ok": bool(early)})
    return out


def _norm_for_match(s: str) -> str:
    return re.sub(r"[^\w]+", " ", unicodedata.normalize("NFC", s).lower()).strip()


def resume_index(spoken: list[str], plan: list[dict]) -> int:
    """How many leading chunks of the verified ``plan`` were already spoken from the draft.

    The longest common prefix, compared loosely (case, punctuation).  If verification changed a sentence that
    was already spoken, speech resumes at that sentence, so the verified wording is heard."""
    n = 0
    for said, c in zip(spoken or [], plan):
        if _norm_for_match(said) != _norm_for_match(c["text"]):
            break
        n += 1
    return n


def split_for_speech(text: str) -> list[str]:
    """Split a reply into sentence/phrase chunks for streaming TTS (the texts of ``plan_speech``).

    Markdown, citation markers ([3], [N1], [C2]) and URLs are removed.  Very short sentences are
    merged with the next one and very long ones are split at clause boundaries, so each chunk
    is ~1-15 s of speech.  The pronunciation lexicon is *not* applied here (``synthesize``
    applies it), so chunks remain readable if the UI displays them.
    """
    return [c["text"] for c in plan_speech(text)]


def _split_long(sent: str) -> list[str]:
    pieces = re.split(r"(?<=[;:—–])\s+|(?<=,)\s+(?=(?:and|but|or|so|yet|for|because|which|who|"
                      r"while|when|where|as|though|although)\b)", sent)
    out: list[str] = []
    for p in pieces:
        p = p.strip()
        if not p:
            continue
        while len(p) > _MAX_CHUNK:
            cut = p.rfind(", ", 0, _MAX_CHUNK)
            if cut < _MIN_CHUNK:
                cut = p.rfind(" ", 0, _MAX_CHUNK)
            if cut <= 0:
                break
            out.append(p[: cut + 1].strip())
            p = p[cut + 1:].strip()
        if out and len(out[-1]) + len(p) + 1 <= _MAX_CHUNK and len(p) < _MIN_CHUNK * 2:
            out[-1] += " " + p
        else:
            out.append(p)
    return out


# ============================================================================================
# Audio helpers
# ============================================================================================
def _wav_bytes(samples, sr: int) -> bytes:
    import numpy as np
    pcm = (np.clip(np.asarray(samples, dtype=np.float32), -1.0, 1.0) * 32767).astype("<i2")
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    return buf.getvalue()


def append_silence(wav: bytes, ms: int) -> bytes:
    """Append ``ms`` milliseconds of silence to a PCM WAV (any rate / width / channel count)."""
    if ms <= 0:
        return wav
    try:
        with wave.open(io.BytesIO(wav), "rb") as r:
            params = r.getparams()
            frames = r.readframes(r.getnframes())
    except (wave.Error, EOFError):
        return wav
    pad = b"\x00" * (int(params.framerate * ms / 1000) * params.sampwidth * params.nchannels)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(params.nchannels)
        w.setsampwidth(params.sampwidth)
        w.setframerate(params.framerate)
        w.writeframes(frames + pad)
    return buf.getvalue()


def _models_root() -> Path:
    try:
        from ananta.paths import ananta_home
        root = ananta_home() / "models" / "voice"
    except Exception:  # pragma: no cover
        root = Path.home() / ".local" / "share" / "ananta" / "models" / "voice"
    root.mkdir(parents=True, exist_ok=True)
    return root


def _offline() -> bool:
    return any(os.environ.get(k, "").strip().lower() in ("1", "true", "yes")
               for k in ("ANANTA_OFFLINE", "HF_HUB_OFFLINE"))


def _module_available(name: str) -> bool:
    import importlib.util
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


# ============================================================================================
# Backends
# ============================================================================================
class _Backend:
    name = "?"

    def check(self) -> str | None:
        raise NotImplementedError

    def voices(self) -> list[dict]:
        return []

    def default_voice(self) -> str | None:
        return None

    def synth(self, text: str, voice: str | None, speed: float) -> tuple[bytes, str]:
        raise NotImplementedError


class _Kokoro(_Backend):
    name = "kokoro"

    def __init__(self):
        self.dir = _models_root() / "kokoro"
        variant = os.environ.get("ANANTA_KOKORO_MODEL", "fp32").lower()
        self.model_file = "kokoro-v1.0.int8.onnx" if variant in ("int8", "q8") else "kokoro-v1.0.onnx"
        self._k = None
        self._load_lock = threading.Lock()

    def files_present(self) -> bool:
        return (self.dir / self.model_file).is_file() and (self.dir / "voices-v1.0.bin").is_file()

    def check(self) -> str | None:
        if not _module_available("kokoro_onnx"):
            return "kokoro-onnx is not installed (pip install kokoro-onnx)"
        if not self.files_present() and _offline():
            return f"Kokoro model files missing in {self.dir} and offline mode is on"
        return None

    def download(self, progress: Callable[[str], Any] | None = None) -> int:
        self.dir.mkdir(parents=True, exist_ok=True)
        total = 0
        for name in (self.model_file, "voices-v1.0.bin"):
            dest = self.dir / name
            sha, size = _KOKORO_FILES[name]
            if dest.is_file() and dest.stat().st_size == size:
                total += size
                continue
            if _offline():
                raise TTSError(f"{name} is missing and offline mode is on")
            if progress:
                progress(f"downloading {name} ({size/1e6:.0f} MB)")
            tmp = dest.with_suffix(dest.suffix + ".part")
            try:
                with urllib.request.urlopen(_KOKORO_RELEASE + name, timeout=60) as r, open(tmp, "wb") as f:
                    shutil.copyfileobj(r, f, length=1 << 20)
            except Exception as e:
                tmp.unlink(missing_ok=True)
                raise TTSError(f"could not download {name}: {e}") from e
            if _sha256(tmp) != sha:
                tmp.unlink(missing_ok=True)
                raise TTSError(f"checksum mismatch for {name}")
            tmp.replace(dest)
            total += size
        return total

    def _get(self):
        if self._k is not None:
            return self._k
        with self._load_lock:
            if self._k is None:
                if not self.files_present():
                    self.download(lambda m: log.info(m))
                from kokoro_onnx import Kokoro
                self._k = Kokoro(str(self.dir / self.model_file), str(self.dir / "voices-v1.0.bin"))
        return self._k

    def voices(self) -> list[dict]:
        names = list(_KOKORO_VOICE_NOTES)
        if self._k is not None:
            try:
                have = set(self._k.voices.files)
                names = [n for n in names if n in have]
            except Exception:
                pass
        out = []
        for vid in names:
            nm, lang, gender, notes = _KOKORO_VOICE_NOTES[vid]
            v = {"id": vid, "name": nm, "lang": lang, "gender": gender, "backend": self.name,
                 "notes": notes, "default": vid == DEFAULT_KOKORO_VOICE}
            if vid in RECOMMENDED_VOICES:
                v["recommended"] = True
                v["summary"] = RECOMMENDED_VOICES[vid]
            out.append(v)
        return out

    def default_voice(self) -> str:
        return os.environ.get("ANANTA_TTS_VOICE", DEFAULT_KOKORO_VOICE)

    # ---- phonemes with the Sanskrit IPA lexicon spliced in --------------------------------
    _IPA_RE = re.compile(r"(?<![\w'])(" + "|".join(sorted(map(re.escape, KOKORO_IPA), key=len, reverse=True))
                         + r")('s|’s)?(?![\w])", re.I)

    def english_phonemes(self, text: str, lang: str) -> str:
        k = self._get()
        out: list[str] = []
        pos = 0
        for m in self._IPA_RE.finditer(text):
            before = text[pos:m.start()]
            if before.strip():
                ph = k.tokenizer.phonemize(before, lang)
                out.append((" " if before[:1].isspace() else "") + ph + (" " if before[-1:].isspace() else ""))
            elif before:
                out.append(" ")
            ipa = KOKORO_IPA[m.group(1).lower()]
            if m.group(2):
                ipa += "z"
            out.append(ipa)
            pos = m.end()
        rest = text[pos:]
        if rest.strip():
            ph = k.tokenizer.phonemize(rest, lang)
            out.append((" " if rest[:1].isspace() else "") + ph)
        ph = "".join(out)
        ph = re.sub(r"\s+([,.;:!?])", r"\1", ph)
        return re.sub(r"\s+", " ", ph).strip()

    def synth(self, text: str, voice: str | None, speed: float, tail_s: float = TAIL_PAUSE_S) -> tuple[bytes, str]:
        import numpy as np
        k = self._get()
        voice = voice or self.default_voice()
        if voice not in k.voices.files:  # e.g. a macOS voice name saved in settings
            log.warning("unknown Kokoro voice %r; using %s", voice, DEFAULT_KOKORO_VOICE)
            voice = DEFAULT_KOKORO_VOICE
        speed = max(0.5, min(2.0, speed * CALM_BASE_SPEED))
        script = dominant_script(text)
        if script in ("deva", "gujr"):
            t = strip_markup(_strip_verse_numbers(text))
            if script == "gujr":
                t = gujarati_to_devanagari(t)
            # Latin words inside Hindi text are left for espeak-hi to read.
            hv = voice if voice.startswith("h") else DEFAULT_KOKORO_HINDI_VOICE[
                "m" if voice[1:2] == "m" else "f"]
            samples, sr = k.create(t, voice=hv, speed=speed, lang="hi")
        else:
            t = speech_text(text)
            if not t:
                raise TTSError("nothing to speak after removing markup")
            lang = "en-gb" if voice.startswith("b") else "en-us"
            if voice.startswith("h"):
                lang = "en-us"  # Hindi voice asked to read English: use English phonemes
            ph = self.english_phonemes(t, lang)
            samples, sr = k.create(ph, voice=voice, speed=speed, is_phonemes=True)
        samples = np.concatenate([samples, np.zeros(int(sr * max(0.0, tail_s)), dtype=np.float32)])
        return _wav_bytes(samples, sr), "audio/wav"


class _MacSay(_Backend):
    name = "macos-say"

    def __init__(self):
        self._voices: list[dict] | None = None

    def check(self) -> str | None:
        if platform.system() != "Darwin" or not shutil.which("say"):
            return "macOS `say` is only available on macOS"
        return None

    @staticmethod
    def parse_voice_list(out: str) -> list[dict]:
        vs = []
        for line in out.splitlines():
            m = re.match(r"^(.+?)\s+([a-z]{2,3}[_-][A-Za-z0-9]{2,4})\s+#\s?(.*)$", line.rstrip())
            if not m:
                continue
            name, loc, sample = m.group(1).strip(), m.group(2), m.group(3)
            vs.append({"id": name, "name": name, "lang": loc.replace("_", "-"), "backend": "macos-say",
                       "notes": sample[:80]})
        return vs

    def voices(self) -> list[dict]:
        if self._voices is None:
            try:
                out = subprocess.run(["say", "-v", "?"], capture_output=True, text=True, timeout=10).stdout
            except Exception:
                out = ""
            allv = [v for v in self.parse_voice_list(out) if v["id"].split(" (")[0] not in _SAY_NOVELTY]
            rel = [v for v in allv if v["lang"].split("-")[0] in ("en", "hi", "gu")]
            self._voices = rel or allv
        return self._voices

    def _pick(self, prefs, lang_prefix) -> str | None:
        vs = self.voices()
        names = {v["id"]: v for v in vs}
        for p in prefs:
            if p in names:
                return p
        for v in vs:
            if v["lang"].startswith(lang_prefix):
                return v["id"]
        return None

    def default_voice(self) -> str | None:
        return os.environ.get("ANANTA_TTS_VOICE") or self._pick(_SAY_PREFERRED_EN, "en-IN") or \
            self._pick((), "en")

    def synth(self, text: str, voice: str | None, speed: float) -> tuple[bytes, str]:
        script = dominant_script(text)
        hindi_voice = self._pick(_SAY_PREFERRED_HI, "hi")
        if script in ("deva", "gujr") and hindi_voice:
            t = strip_markup(_strip_verse_numbers(text))
            if script == "gujr":
                t = gujarati_to_devanagari(t)
            voice = hindi_voice
        else:
            t = speech_text(text)
            voice = voice or self.default_voice()
        if not t:
            raise TTSError("nothing to speak after removing markup")
        rate = int(SAY_BASE_WPM * max(0.5, min(2.0, speed)))
        with tempfile.TemporaryDirectory(prefix="ananta-say-") as td:
            src, dst = os.path.join(td, "in.txt"), os.path.join(td, "out.wav")
            Path(src).write_text(t, encoding="utf-8")
            cmd = ["say", "-r", str(rate), "-o", dst, "--file-format=WAVE", "--data-format=LEI16@22050",
                   "-f", src]
            if voice:
                cmd[1:1] = ["-v", voice]
            proc = subprocess.run(cmd, capture_output=True, timeout=120)
            if proc.returncode != 0 or not os.path.exists(dst):
                raise TTSError("say failed: " + proc.stderr.decode("utf-8", "replace")[-200:])
            return Path(dst).read_bytes(), "audio/wav"


class _Piper(_Backend):
    name = "piper"

    def __init__(self):
        self.dir = _models_root() / "piper"
        self.bin = os.environ.get("ANANTA_PIPER_BIN") or shutil.which("piper")

    def _models(self) -> dict[str, Path]:
        if not self.dir.is_dir():
            return {}
        return {p.name[:-5]: p for p in sorted(self.dir.glob("*.onnx"))
                if Path(str(p) + ".json").is_file()}

    def check(self) -> str | None:
        if not self.bin:
            return "piper CLI not found (pip install piper-tts, or set ANANTA_PIPER_BIN)"
        if not self._models():
            return f"no Piper voices in {self.dir} (download <voice>.onnx + .onnx.json)"
        return None

    def voices(self) -> list[dict]:
        out = []
        for vid, p in self._models().items():
            try:
                cfg = json.loads(Path(str(p) + ".json").read_text(encoding="utf-8"))
                lang = (cfg.get("language") or {}).get("code", vid.split("-")[0])
            except Exception:
                lang = vid.split("-")[0]
            out.append({"id": vid, "name": vid, "lang": lang.replace("_", "-"), "backend": "piper",
                        "notes": "Check this voice's MODEL_CARD licence before sharing audio."})
        return out

    def default_voice(self) -> str | None:
        ms = self._models()
        env = os.environ.get("ANANTA_TTS_VOICE")
        if env in ms:
            return env
        return next((v for v in ms if v.startswith("en")), next(iter(ms), None))

    def synth(self, text: str, voice: str | None, speed: float) -> tuple[bytes, str]:
        ms = self._models()
        script = dominant_script(text)
        if script in ("deva", "gujr"):
            want = "gu" if script == "gujr" else "hi"
            cand = next((v for v in ms if v.startswith(want)), None)
            if cand:
                voice, t = cand, strip_markup(text)
            else:
                t = speech_text(text)
        else:
            t = speech_text(text)
        voice = voice if voice in ms else self.default_voice()
        if not voice:
            raise TTSError("no Piper voice installed")
        with tempfile.TemporaryDirectory(prefix="ananta-piper-") as td:
            dst = os.path.join(td, "out.wav")
            cmd = [self.bin, "-m", str(ms[voice]), "-f", dst,
                   "--length-scale", f"{1.0 / max(0.5, min(2.0, speed * CALM_BASE_SPEED)):.3f}"]
            proc = subprocess.run(cmd, input=t.encode("utf-8"), capture_output=True, timeout=120)
            if proc.returncode != 0 or not os.path.exists(dst):
                cmd[cmd.index("--length-scale")] = "--length_scale"  # older piper CLI spelling
                proc = subprocess.run(cmd, input=t.encode("utf-8"), capture_output=True, timeout=120)
            if proc.returncode != 0 or not os.path.exists(dst):
                raise TTSError("piper failed: " + proc.stderr.decode("utf-8", "replace")[-200:])
            return Path(dst).read_bytes(), "audio/wav"


class _NoTTS(_Backend):
    name = "none"

    def check(self) -> str | None:
        return "voice output is disabled (TTS backend 'none')"

    def synth(self, text, voice, speed):
        raise TTSError("voice output is disabled")


_BACKENDS = {"kokoro": _Kokoro, "macos-say": _MacSay, "piper": _Piper, "none": _NoTTS}


def _auto_backend() -> str:
    if _module_available("kokoro_onnx"):
        return "kokoro"
    if platform.system() == "Darwin" and shutil.which("say"):
        return "macos-say"
    if _Piper().check() is None:
        return "piper"
    return "none"


# ============================================================================================
# Public class
# ============================================================================================
class TTS:
    """Text-to-speech front end used by the Ananta server."""

    split_for_speech = staticmethod(split_for_speech)
    split = staticmethod(split_for_speech)
    plan = staticmethod(plan_speech)

    def __init__(self, backend: str = "auto"):
        backend = (backend or "auto").strip().lower()
        if backend == "auto":
            backend = os.environ.get("ANANTA_TTS_BACKEND", "auto").strip().lower()
        if backend == "auto":
            backend = _auto_backend()
        backend = {"say": "macos-say", "mac": "macos-say", "kokoro-onnx": "kokoro",
                   "off": "none", "disabled": "none"}.get(backend, backend)
        self.backend = backend
        cls = _BACKENDS.get(backend)
        self._impl: _Backend | None = cls() if cls else None
        self._lock = threading.Lock()
        self._error: str | None = None

    def available(self) -> dict:
        res: dict[str, Any] = {"ok": False, "backend": self.backend, "error": None, "voice": None}
        if self._impl is None:
            res["error"] = f"unknown TTS backend {self.backend!r} (use one of {sorted(_BACKENDS)})"
            return res
        err = self._impl.check() or self._error
        if err:
            res["error"] = err
            return res
        res["voice"] = self._impl.default_voice()
        if isinstance(self._impl, _Kokoro):
            res["model"] = self._impl.model_file
            res["downloaded"] = self._impl.files_present()
            res["speed_base"] = CALM_BASE_SPEED
        res["ok"] = True
        return res

    status = available

    def voices(self) -> list[dict]:
        if self._impl is None or self._impl.check():
            return []
        try:
            return self._impl.voices()
        except Exception as e:  # never break the status endpoint
            log.warning("listing voices failed: %s", e)
            return []

    def synthesize(self, text: str, voice: str | None = None, speed: float = 1.0, style: str | None = None,
                   pause_ms: int | None = None) -> tuple[bytes, str]:
        """Return (audio bytes, mime).  Raises TTSError with a readable message on failure.

        ``style="verse"`` reads quoted scripture a little slower (``VERSE_SPEED``).  ``pause_ms`` sets the
        silence after the speech (from ``plan_speech``); without it a short default tail is added."""
        if self._impl is None:
            raise TTSError(f"unknown TTS backend {self.backend!r}")
        err = self._impl.check()
        if err:
            raise TTSError(err)
        if not text or not text.strip():
            raise TTSError("empty text")
        try:
            speed = float(speed or 1.0)
        except (TypeError, ValueError):
            speed = 1.0
        if style == "verse":
            speed *= VERSE_SPEED
            if SANSKRIT_VIA_DEVANAGARI and is_iast_sanskrit(text):
                text = iast_to_devanagari(text)       # recited with Hindi phonology (aspirates, retroflexes)
        with self._lock:
            try:
                if pause_ms is None:
                    return self._impl.synth(text, voice, speed)
                pause_ms = max(0, min(3000, int(pause_ms)))
                if isinstance(self._impl, _Kokoro):
                    audio, mime = self._impl.synth(text, voice, speed, tail_s=0.0)
                else:
                    audio, mime = self._impl.synth(text, voice, speed)
                return (append_silence(audio, pause_ms) if mime == "audio/wav" else audio), mime
            except TTSError:
                raise
            except Exception as e:
                log.exception("synthesis failed")
                raise TTSError(f"{self.backend} synthesis failed: {type(e).__name__}: {e}") from e


# ============================================================================================
# Prefetch (installer) and CLI
# ============================================================================================
def prefetch(progress: Callable[[str], Any] = print) -> dict:
    """Download/cache the default TTS model for offline use.  Idempotent; never raises."""
    try:
        backend = _auto_backend() if os.environ.get("ANANTA_TTS_BACKEND", "auto") == "auto" \
            else os.environ["ANANTA_TTS_BACKEND"]
        if backend == "kokoro" or _module_available("kokoro_onnx"):
            k = _Kokoro()
            if not _module_available("kokoro_onnx"):
                return {"ok": False, "reason": "kokoro-onnx is not installed (pip install kokoro-onnx)"}
            cached = k.files_present()
            n = k.download(progress)
            progress(f"Kokoro TTS ready ({n/1e6:.0f} MB in {k.dir})" + (" [already cached]" if cached else ""))
            return {"ok": True, "backend": "kokoro", "model": k.model_file, "bytes": n,
                    "path": str(k.dir), "cached": cached}
        if backend == "macos-say":
            return {"ok": True, "backend": "macos-say", "model": "system voices", "bytes": 0,
                    "note": "kokoro-onnx not installed; using macOS say (no download needed)"}
        return {"ok": False, "reason": "no TTS backend available (pip install kokoro-onnx)"}
    except Exception as e:
        return {"ok": False, "reason": f"{type(e).__name__}: {e}"}


def _main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="python -m ananta.voice.tts")
    ap.add_argument("--backend", default="auto")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--download", action="store_true")
    ap.add_argument("--voices", action="store_true")
    ap.add_argument("--say", metavar="TEXT")
    ap.add_argument("--voice", default=None)
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("-o", "--out", default="ananta-tts.wav")
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    if a.download:
        print(json.dumps(prefetch(), indent=1))
    tts = TTS(a.backend)
    if a.voices:
        print(json.dumps(tts.voices(), indent=1, ensure_ascii=False))
    if a.say:
        t0 = time.time()
        audio, mime = tts.synthesize(a.say, a.voice, a.speed)
        Path(a.out).write_bytes(audio)
        print(f"wrote {a.out} ({mime}, {len(audio)} bytes) in {time.time()-t0:.2f}s")
        print("spoken as:", speech_text(a.say))
    if a.check or not (a.download or a.voices or a.say):
        print(json.dumps(tts.available(), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
