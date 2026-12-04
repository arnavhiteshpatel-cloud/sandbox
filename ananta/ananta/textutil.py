"""Unicode, script and transliteration utilities.

Two different "views" of a passage exist:
  * the stored text — exactly as the source gives it, only NFC-normalized and whitespace-tidied.
    This is what is shown and quoted. It is never rewritten.
  * search keys — aggressively folded ASCII forms used only for matching, so that
    Devanagari, IAST, Harvard-Kyoto and loose "phonetic" spellings (krishna / kṛṣṇa / कृष्ण)
    all meet. Search keys are never displayed.
"""
from __future__ import annotations

import re
import unicodedata

try:
    from indic_transliteration import sanscript
    from indic_transliteration.sanscript import transliterate as _tr
except Exception:  # pragma: no cover - optional at import time
    sanscript = None
    _tr = None

_WS = re.compile(r"[ \t ​]+")
_MANY_NL = re.compile(r"\n{3,}")


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def tidy(s: str) -> str:
    """NFC + collapse runs of spaces + trim; keeps line breaks (verse lines matter)."""
    s = nfc(s).replace("\r\n", "\n").replace("\r", "\n")
    s = "\n".join(_WS.sub(" ", line).strip() for line in s.split("\n"))
    s = _MANY_NL.sub("\n\n", s)
    return s.strip()


# --- script detection -----------------------------------------------------------------------
_SCRIPT_RANGES = {
    "Deva": (0x0900, 0x097F),
    "Beng": (0x0980, 0x09FF),
    "Guru": (0x0A00, 0x0A7F),
    "Gujr": (0x0A80, 0x0AFF),
    "Orya": (0x0B00, 0x0B7F),
    "Taml": (0x0B80, 0x0BFF),
    "Telu": (0x0C00, 0x0C7F),
    "Knda": (0x0C80, 0x0CFF),
    "Mlym": (0x0D00, 0x0D7F),
}


def detect_script(s: str) -> str:
    counts: dict[str, int] = {}
    latin = 0
    for ch in s:
        o = ord(ch)
        if ch.isascii():
            if ch.isalpha():
                latin += 1
            continue
        for name, (lo, hi) in _SCRIPT_RANGES.items():
            if lo <= o <= hi:
                counts[name] = counts.get(name, 0) + 1
                break
        else:
            if unicodedata.category(ch).startswith("L"):
                latin += 1  # IAST letters such as ā ṛ ś count as Latin
    if counts:
        best = max(counts, key=counts.get)
        if counts[best] >= latin * 0.3:
            return best
    return "Latn"


_SANSCRIPT_OF = {
    "Deva": "devanagari", "Beng": "bengali", "Gujr": "gujarati", "Guru": "gurmukhi",
    "Orya": "oriya", "Taml": "tamil", "Telu": "telugu", "Knda": "kannada", "Mlym": "malayalam",
}


def to_iast(s: str, script: str | None = None) -> str:
    """Transliterate Indic-script text to IAST. Latin text is returned unchanged."""
    script = script or detect_script(s)
    if script == "Latn" or _tr is None:
        return s
    scheme = _SANSCRIPT_OF.get(script)
    if not scheme:
        return s
    try:
        out = _tr(s, getattr(sanscript, scheme.upper()), sanscript.IAST)
    except Exception:
        return s
    # Devanagari danda / double danda come through; keep them as | and ||
    return nfc(out.replace("।", "|").replace("॥", "||"))


def hk_or_itrans_to_iast(s: str) -> str:
    """Best-effort: if a query looks like Harvard-Kyoto/ITRANS (capitals inside words), convert."""
    if _tr is None or not re.search(r"[a-z][AIURMHNST][a-z]?", s):
        return s
    try:
        return _tr(s, sanscript.HK, sanscript.IAST)
    except Exception:
        return s


# --- folding to a phonetic search key ---------------------------------------------------------
_FOLD_SEQ = [
    # order matters
    ("ksh", "ks"), ("x", "ks"), ("jny", "jn"), ("gny", "jn"), ("gy", "jn"), ("jñ", "jn"),
    ("chh", "c"), ("ch", "c"), ("sh", "s"), ("ee", "i"), ("oo", "u"), ("w", "v"),
]
_ASPIRATE = re.compile(r"([bcdgjkpt])h")
_RI = re.compile(r"ri(?=[^aeiou]|$)")
_REPEAT = re.compile(r"(.)\1+")
_NONALNUM = re.compile(r"[^a-z0-9 ]+")


def fold(s: str, keep_spaces: bool = True) -> str:
    """Fold any romanized or Indic-script string to a lossy ASCII phonetic key.

    Applied identically to stored text and to queries, so consistency (not linguistic
    correctness) is what matters. Examples:
      'Kṛṣṇa' -> 'krsna', 'krishna' -> 'krsna', 'कृष्ण' -> 'krsna'
      'karmaṇy evādhikāras te' -> 'karmany evadikaras te'
    """
    script = detect_script(s)
    if script != "Latn":
        s = to_iast(s, script)
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.replace("ṁ", "m").replace("ṃ", "m").replace("ḥ", "h")
    for a, b in _FOLD_SEQ:
        s = s.replace(a, b)
    s = _ASPIRATE.sub(r"\1", s)
    s = _RI.sub("r", s)
    s = _NONALNUM.sub(" ", s)
    s = _REPEAT.sub(r"\1", s)
    s = re.sub(r" +", " ", s).strip()
    if not keep_spaces:
        s = s.replace(" ", "")
    return s


def fold_nospace(s: str) -> str:
    return fold(s, keep_spaces=False)


# --- quote matching normalization -------------------------------------------------------------
_KEEP = ("L", "M", "N")     # letters, combining marks (Indic vowel signs, virama, nukta, anusvara), numbers


def quote_key(s: str) -> str:
    """Normalization for verifying that a quotation appears in a source passage: NFC, case-folded, with every
    character removed except letters, combining marks and numbers. Indic vowel signs and virama are marks and are
    kept, so "मा" and "मे" stay different. Spaces are removed, so use quote_words where word boundaries matter."""
    s = unicodedata.normalize("NFC", s or "").casefold()
    return "".join(c for c in s if unicodedata.category(c)[0] in _KEEP)


def quote_words(s: str) -> str:
    """Like quote_key, but keeps one space between words, so "in action" and "inaction" stay different."""
    s = unicodedata.normalize("NFC", s or "").casefold()
    s = "".join(c if unicodedata.category(c)[0] in _KEEP else " " for c in s)
    return " ".join(s.split())


def word_count(s: str) -> int:
    return len(re.findall(r"\w+", s, re.UNICODE))
