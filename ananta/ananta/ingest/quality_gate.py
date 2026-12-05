"""Passage-level OCR quality gate (Phase II, team acq-c; docs/ingest/QUALITY_GATE.md).

Most English editions acquired from Internet Archive scans are uncorrected OCR. A 30-passage spot check found
10–83 % of their passages seriously damaged, so whole editions were kept in study scope, although most of their
passages read cleanly. This module decides per passage instead.

`assess(text, vocab)` is a deterministic detector. It never changes the text; it returns a score and the reasons
(each reason names the offending token), from these signals:

* ``nonword``        a word that no keyed/proofread English edition in the corpus uses (the reference vocabulary is
                     derived from the Project Gutenberg / Wikisource editions already held; a word must occur at least
                     twice there). Capitalised words (names) are tolerated when the book itself spells them the same
                     way at least `NAME_MIN` times — OCR garbles of a name vary, a real name repeats.
* ``odd_char``       characters a printed English page does not produce (``^ | \\ { } < > ~ _ = + @ # $ % * ■ « »`` …),
                     a double quote inside a word, `&` outside `&c.`, a slash between letters.
* ``digit_in_word``  letters and digits mixed in one token (`tbe5`, `1ie`), other than ordinals (`1st`, `2nd`).
* ``mixed_case``     a capital after a lower-case letter inside a word (`tHe`, `whIch`).
* ``stray_letter``   a lone consonant letter (`j`, `f`) that is not a list label like ``(a)``.
* ``broken_hyphen``  a word ending in a hyphen before a space (`high- minded`) or a token that is only hyphens.
* ``punct_run``      doubled punctuation the press would not print (`,,` `;.` `. ,` `:;`).
* ``indic_debris``   any Indic-script character or a run of non-Latin symbols left by interleaved Devanagari OCR.
* ``running_head``   an all-capitals run of two or more words, or a lone number inside running prose (a page or
                     folio number that slipped into the text).

The gate is strict on purpose (the precision of "admitted" matters, recall does not): a passage passes only when
no signal fires. ``score`` = 1 − flagged tokens / tokens, for information.

Editions are admitted to conversation scope passage by passage only after a hand check of a fresh seeded random
sample of the admitted passages (`GATED_EDITIONS`, with the measured precision); see `apply()` and the library's
``retrieval=passage-gated`` note (ananta/library.py).
"""
from __future__ import annotations

import gzip
import json
import random
import re
import unicodedata
from collections import Counter
from pathlib import Path

GATE_VERSION = "qg1"
NAME_MIN = 3          # a capitalised unknown word is accepted if the book spells it so at least this often

CLEAN_SOURCES = {"project-gutenberg", "wikisource", "wikisource-en"}


def plain(s: str) -> str:
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()


_WORD = re.compile(r"[a-z]+")


def _english_clean_editions(corpus: Path) -> list[Path]:
    out = []
    for m in sorted(corpus.glob("*.meta.json")):
        try:
            meta = json.loads(m.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if meta.get("lang") == "en" and meta.get("source_id") in CLEAN_SOURCES:
            out.append(m.with_name(m.name[:-len(".meta.json")] + ".jsonl.gz"))
    return out


class RefVocab:
    """Word frequencies of the keyed/proofread English editions in the corpus (diacritics folded, lower case)."""

    def __init__(self, freq: Counter | None = None, sources: list[str] | None = None, min_count: int = 2):
        self.freq = freq or Counter()
        self.sources = sources or []
        self.min_count = min_count

    @classmethod
    def from_corpus(cls, corpus: Path, min_count: int = 2) -> "RefVocab":
        freq: Counter = Counter()
        files = _english_clean_editions(corpus)
        for p in files:
            if not p.exists():
                continue
            with gzip.open(p, "rt", encoding="utf-8") as fh:
                for line in fh:
                    freq.update(_WORD.findall(plain(json.loads(line)["text"])))
        return cls(freq, [p.name[:-len(".jsonl.gz")] for p in files], min_count)

    @classmethod
    def from_words(cls, words) -> "RefVocab":
        return cls(Counter({w: 99 for w in words}), [], 1)

    def known(self, w: str) -> bool:
        return self.freq.get(w, 0) >= self.min_count

    def known_morph(self, w: str, depth: int = 2) -> bool:
        """known(), or a regular derivation of a known word (suffix/prefix stripping): 'eliminating' from
        'eliminate', 'imperishability' from 'imperishable', 'unwandering' from 'wander'. OCR damage rarely yields a
        regular derivation of a real word, so this widens recall without admitting garbles."""
        if self.known(w):
            return True
        if depth <= 0 or len(w) < 5:
            return False
        for suf, repl in _SUFFIXES:
            if w.endswith(suf) and len(w) - len(suf) >= 3:
                stem = w[:-len(suf)]
                for cand in [stem + r for r in repl]:
                    if self.known(cand) or self.known_morph(cand, depth - 1):
                        return True
                if len(stem) > 3 and stem[-1] == stem[-2] and self.known(stem[:-1]):       # 'travelled'
                    return True
        for pre in _PREFIXES:
            if w.startswith(pre) and len(w) - len(pre) >= 4 and self.known_morph(w[len(pre):], depth - 1):
                return True
        return False


_SUFFIXES = [("abilities", ("able",)), ("ability", ("able",)), ("ibility", ("ible",)), ("nesses", ("",)),
             ("ness", ("",)), ("ments", ("",)), ("ment", ("",)), ("ities", ("", "e", "ity")), ("ity", ("", "e")),
             ("ings", ("", "e")), ("ing", ("", "e")), ("ings", ("",)), ("ied", ("y",)), ("ies", ("y",)),
             ("ily", ("y",)), ("ed", ("", "e")), ("es", ("", "e")), ("s", ("",)), ("ly", ("", "le")),
             ("er", ("", "e")), ("ers", ("", "e")), ("est", ("", "e")), ("ism", ("", "e")), ("ist", ("", "e")),
             ("ists", ("", "e")), ("al", ("", "e")), ("ally", ("", "al")), ("ful", ("",)), ("less", ("",)),
             ("ship", ("",)), ("able", ("", "e")), ("ion", ("", "e")), ("ions", ("", "e")), ("ive", ("", "e")),
             ("hood", ("",)), ("like", ("",)), ("wise", ("",)), ("ward", ("",)), ("wards", ("",)),
             ("ize", ("", "e")), ("ise", ("", "e")), ("ized", ("", "e")), ("ised", ("", "e")), ("y", ("", "e"))]
_PREFIXES = ("un", "in", "im", "il", "ir", "non", "re", "dis", "pre", "over", "under", "self", "mis", "out",
             "fore", "super", "inter", "counter", "sub", "co", "anti", "semi", "all", "ever", "well", "ill", "god")


# Characters a printed English page of this period does not produce. '&' is handled separately ('&c.').
_ODD = re.compile(r"[\^|\\{}<>~_=+@#$%*■□●♦•¥§¢£©®°±¬¦«»¤¨¯´¸·¹²³¼½¾¿×÷†‡※✓€™�]")
_INDIC = re.compile(r"[ऀ-෿᳐-᳿꣠-ꣿ]")
_LETTER = r"A-Za-zÀ-ɏḀ-ỿ"
_STRIP = ".,;:!?()[]\"'“”‘’—–-"
_ORDINAL = re.compile(r"\d+(?:st|nd|rd|th|d)$")
_ROMAN = re.compile(r"(?i)^[ivxlcdm]+$")
_OK_SINGLE = {"a", "A", "I", "O", "o"}
_ABBREV = {"viz", "cf", "ibid", "ib", "etc", "vol", "pp", "ch", "chap", "sec", "ver", "vv", "comm", "Comm",
           "Skt", "Skr", "Sansk", "lit", "Lit", "Mr", "Dr", "St", "Bk", "Up", "Upan", "Bhag", "Brih", "Chand",
           "Mund", "Svet", "Taitt", "Kath", "Ved", "Sat", "Br", "MS", "MSS", "ed", "eds", "tr", "trans", "Bh", "Gi",
           "Gita", "BG", "Vol", "Ch", "Chap", "No", "Nos", "Sutra", "Sutras", "Adhy", "Prof", "Ait", "Kaush", "Maitr"}
_PUNCT_RUN = re.compile(r"(?:,\s*,|;\s*[.,;:]|:\s*[;,]|,\s*[;:]|\.\s+[,;]|\.\.(?!\.)|\.\s*\.(?!\s*\.))")
_CAPS_RUN = re.compile(r"\b[A-Z]{2,}(?:[\s,.\-]+[A-Z]{2,})+\b")
# a bare number in running prose: not a list or cross-reference ("verse 3", "II, 3", "(4)", "p. 12", "1.2.3")
_BARE_NUM = re.compile(r"(?<![\w.,(\[/:-])(\d{1,4})(?![\w.,)\]/:-]|\.\d)")
_NUM_CONTEXT = re.compile(r"(?i)(?:verse|verses|ver|v|vv|sutra|sutras|sūtra|sūtras|page|pages|p|pp|chap|chapter|"
                          r"ch|book|section|sec|part|adhyaya|adhyāya|kanda|khanda|khaṇḍa|brahmana|brāhmaṇa|"
                          r"no|nos|note|see|cf|aphorism|aphorisms|sloka|śloka|stanza|line|lines|vol|art|and|to|"
                          r"or|of|in|&|om|mantra|mantras|valli|mundaka|prasna|anuvaka|year|years|a\.\s*d|b\.\s*c|"
                          r"about|some|the|its|first|from|between)[.,:;]?\s*$")


def _book_names(texts: list[str]) -> Counter:
    """Capitalised word spellings of one book (used to accept consistently spelled names)."""
    c: Counter = Counter()
    for t in texts:
        for tok in t.split():
            core = tok.strip(_STRIP)
            if core[:1].isupper():
                for part in core.split("-"):
                    if part:
                        c[plain(part)] += 1
    return c


def assess(text: str, vocab: RefVocab, names: Counter | None = None) -> dict:
    """Score one passage. Returns {"score", "pass", "reasons", "tokens"}; reasons are 'kind:token' strings."""
    names = names or Counter()
    reasons: list[str] = []
    flagged = 0
    # analysis copy only (the passage text itself is never changed): 'i. e.' / 'e. g.' set as one token
    toks = [t for t in re.split(r"\s+|—|--", re.sub(r"\b([ie])\.\s+([eg])\.", r"\1.\2.", text)) if t]

    def flag(kind: str, tok: str) -> None:
        nonlocal flagged
        flagged += 1
        if len(reasons) < 12:
            reasons.append(f"{kind}:{tok[:40]}")

    if _INDIC.search(text):
        flag("indic_debris", _INDIC.search(text).group(0))
    for m in _PUNCT_RUN.finditer(text):
        flag("punct_run", m.group(0))
    for m in _CAPS_RUN.finditer(text):
        if not re.fullmatch(r"[IVXLCDM\s,.\-]+", m.group(0)):          # roman numerals 'II, III'
            flag("running_head", m.group(0))
    for m in _BARE_NUM.finditer(text):
        before = text[max(0, m.start() - 14):m.start()]
        after = text[m.end():m.end() + 3]
        if _NUM_CONTEXT.search(before) or re.match(r"\s*(?:and|to|or|[-–])\s*\d", text[m.end():m.end() + 8]):
            continue
        if re.match(r"\s*(?:st|nd|rd|th)\b", after):
            continue
        flag("stray_number", m.group(0))

    for i, tok in enumerate(toks):
        if re.fullmatch(r"[-–—]+", tok):
            if tok in ("-",):
                flag("broken_hyphen", tok)
            continue
        if re.search(rf"[{_LETTER}]-$", tok) and i + 1 < len(toks):
            flag("broken_hyphen", tok)
            continue
        core = tok.strip(_STRIP)
        if not core:
            continue
        if _ODD.search(core) or _ODD.search(tok):
            flag("odd_char", tok)
            continue
        if "&" in tok:
            if not re.fullmatch(r"[(\[]?&c[.,;:)\]]*", tok):
                flag("odd_char", tok)
            continue
        if re.fullmatch(r"(?:[A-Za-z]\.)+[A-Za-z]", core) or core in _ABBREV:
            continue
        if re.search(rf"[{_LETTER}][\"“”][{_LETTER}]", core) or re.search(rf"[{_LETTER}]/|/[{_LETTER}]", core):
            flag("odd_char", tok)
            continue
        if re.search(r"\d", core):
            if re.search(rf"[{_LETTER}]", core) and not _ORDINAL.fullmatch(core):
                flag("digit_in_word", tok)
            continue
        if re.search(r"[a-zà-ɏḁ-ỿ][A-Z]", core) and not re.match(r"(?:Mc|Mac|De|La)[A-Z]", core):
            flag("mixed_case", tok)
            continue
        if len(core) == 1:
            if core.isalpha() and core not in _OK_SINGLE and not re.fullmatch(rf"\(\w\)[.,;:]?|\w\)", tok):
                flag("stray_letter", tok)
            continue
        if not re.fullmatch(rf"[{_LETTER}'’]+(?:[-–][{_LETTER}'’]+)*", core):
            flag("odd_char", tok)
            continue
        cap = core[0].isupper()
        for part in re.split(r"[-–]", core):
            p = plain(part).replace("’", "'")
            p = re.sub(r"'s$|'$", "", p)
            ws = [w for w in re.split(r"'", p) if w]
            for w in ws:
                if len(w) < 2 or vocab.known_morph(w):
                    continue
                if (cap or part[:1].isupper()) and names.get(w, 0) >= NAME_MIN:
                    continue
                if _ROMAN.fullmatch(w) and part.isupper():
                    continue
                flag("nonword", tok)
                break
            else:
                continue
            break
    n = max(1, len(toks))
    return {"score": round(1 - flagged / n, 4), "pass": flagged == 0, "reasons": reasons, "tokens": len(toks)}
