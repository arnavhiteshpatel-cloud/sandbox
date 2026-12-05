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

# Kokoro speaks fairly briskly at 1.0; Ananta's "normal" pace is a little calmer.  The speed the
# caller passes (1.0 = normal) is multiplied by this.
CALM_BASE_SPEED = float(os.environ.get("ANANTA_TTS_BASE_SPEED", "0.92"))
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
        # English spelling rules read Sanskrit aspirates wrongly ("ph" as f, "th" as in "thin", "dh"/"bh" split
        # across syllables); an English voice has no aspiration, so the plain consonant is the closest sound.
        # Only words that carried IAST diacritics (certainly Sanskrit) are respelled this way.
        return re.sub(r"([PpTtDdBbKkGg])h", r"\1", w)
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


def _strip_verse_numbers(text: str) -> str:
    return re.sub(r"[।॥]\s*[०-९\d]+\s*[।॥]", "।", text)


def speech_text(text: str, latin_only: bool = True) -> str:
    """The full speech-copy pipeline for an English voice."""
    t = strip_markup(text)
    t = expand_references(t)
    t = apply_lexicon(t)
    if latin_only and _script_counts(t)["deva"] + _script_counts(t)["gujr"]:
        t = re.sub(r"[ऀ-ॿ઀-૿][ऀ-ॿ઀-૿\s।॥०-९]*",
                   lambda m: devanagari_to_latin(m.group(0)) + " ", t)
    t = re.sub(r"\s+", " ", t)
    return re.sub(r" +([,.;:!?])", r"\1", t).strip()


# ---- splitting for streamed playback --------------------------------------------------------
_ABBREV = {"e.g", "i.e", "etc", "vs", "dr", "mr", "mrs", "ms", "st", "sri", "shri", "ch", "v",
           "vv", "cf", "no", "vol", "pp", "p", "ca", "approx", "fig", "lit", "skt", "trans"}
_MIN_CHUNK = 24
_MAX_CHUNK = 220


def split_for_speech(text: str) -> list[str]:
    """Split a reply into sentence/phrase chunks for streaming TTS.

    Markdown, citation markers ([3], [N1], [C2]) and URLs are removed.  Very short sentences are
    merged with the next one and very long ones are split at clause boundaries, so each chunk
    is ~1-15 s of speech.  The pronunciation lexicon is *not* applied here (``synthesize``
    applies it), so chunks remain readable if the UI displays them.
    """
    if not text or not text.strip():
        return []
    t = strip_markup(text)
    t = _strip_verse_numbers(t)
    parts: list[str] = []
    for para in re.split(r"\n\s*\n|\n", t):
        para = para.strip()
        if not para:
            continue
        tokens = re.split(r"(?<=[.!?।॥…])(?:[\"'”’)\]]*)\s+", para)
        # re-join false splits after abbreviations / initials / verse numbers
        merged: list[str] = []
        for tok in tokens:
            if merged:
                prev = merged[-1]
                last = re.search(r"(\S+)\.$", prev)
                if last and (last.group(1).lower().strip("(") in _ABBREV
                             or re.fullmatch(r"[A-Z]", last.group(1))):
                    merged[-1] = prev + " " + tok
                    continue
            merged.append(tok)
        for sent in merged:
            sent = sent.strip()
            if not sent:
                continue
            if len(sent) > _MAX_CHUNK:
                for piece in _split_long(sent):
                    parts.append(piece)
                continue
            parts.append(sent)
    # merge short chunks forward
    out: list[str] = []
    for p in parts:
        if out and (len(out[-1]) < _MIN_CHUNK) and len(out[-1]) + len(p) + 1 <= _MAX_CHUNK \
                and dominant_script(out[-1]) == dominant_script(p):
            out[-1] = out[-1] + " " + p
        else:
            out.append(p)
    return [o for o in out if re.search(r"\w", o)]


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
            out.append({"id": vid, "name": nm, "lang": lang, "gender": gender, "backend": self.name,
                        "notes": notes, "default": vid == DEFAULT_KOKORO_VOICE})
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

    def synth(self, text: str, voice: str | None, speed: float) -> tuple[bytes, str]:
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
        samples = np.concatenate([samples, np.zeros(int(sr * TAIL_PAUSE_S), dtype=np.float32)])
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

    def synthesize(self, text: str, voice: str | None = None, speed: float = 1.0) -> tuple[bytes, str]:
        """Return (audio bytes, mime).  Raises TTSError with a readable message on failure."""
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
        with self._lock:
            try:
                return self._impl.synth(text, voice, speed)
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
