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

GATE_VERSION = "qg3"
SHORT_MIN = 40        # a word of 1-2 letters must occur this often in the reference editions
SHORT3_MIN = 8        # a word of 3-4 letters this often (a rare short 'word' is usually OCR damage: 'arc', 'tbe')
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
        # short words must be common: a rare short 'word' in the reference ('une', 'aud') is usually OCR damage
        need = SHORT_MIN if len(w) <= 2 else (SHORT3_MIN if len(w) <= 4 else self.min_count)
        return self.freq.get(w, 0) >= max(need, self.min_count)

    def confusion(self, w: str) -> str | None:
        """A frequent reference word that `w` becomes by undoing one typical OCR letter confusion ('bom' -> 'born',
        'Udgltha' -> 'udgitha', 'Brahmawas' -> 'brahmanas'), when `w` itself is rare or unknown."""
        f = self.freq.get(w, 0)
        if f >= 40:
            return None
        for a, b in _CONFUSIONS:
            start = w.find(a)
            while start >= 0:
                v = w[:start] + b + w[start + len(a):]
                if self.freq.get(v, 0) >= max(50, 200 * f):
                    return v
                start = w.find(a, start + 1)
        return None

    def split_join(self, w: str) -> tuple[str, str] | None:
        """Two frequent words run together ('ofthe', 'Iam')."""
        for k in range(1, len(w)):
            a, b = w[:k], w[k:]
            if self.freq.get(a, 0) >= 1000 and self.freq.get(b, 0) >= 1000 and (len(a) > 1 or a in ("a", "i")):
                return a, b
        return None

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
            if pre in _PREFIX_BEFORE and w[len(pre):len(pre) + 1] not in _PREFIX_BEFORE[pre]:
                continue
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
             ("ize", ("", "e")), ("ise", ("", "e")), ("ized", ("", "e")), ("ised", ("", "e"))]
_PREFIX_BEFORE = {"im": "bmp", "il": "l", "ir": "r"}
# typical OCR letter confusions of these scans (read -> printed)
_CONFUSIONS = [("l", "i"), ("i", "l"), ("rn", "m"), ("m", "rn"), ("b", "h"), ("h", "b"), ("li", "h"), ("ii", "u"),
               ("ii", "n"), ("c", "e"), ("e", "c"), ("cl", "d"), ("w", "n"), ("tl", "ti"), ("f", "t"), ("t", "f"),
               ("o", "e"), ("e", "o"), ("a", "e"), ("u", "n"), ("n", "u"), ("s", "a"), ("a", "s"), ("d", "a"),
               ("a", "o"), ("o", "a"), ("j", "i"), ("y", "v"), ("v", "y"), ("u", "o")]
_PREFIXES = ("un", "in", "im", "il", "ir", "non", "re", "dis", "pre", "over", "under", "self", "mis", "out",
             "fore", "super", "inter", "counter", "sub", "co", "anti", "semi", "all", "ever", "well", "ill", "god")


# Characters a printed English page of this period does not produce. '&' is handled separately ('&c.').
_ODD = re.compile(r"[\^|\\{}<>~_=+@#$%*■□●♦•¥§¢£©®°±¬¦«»¤¨¯´¸·¹²³¼½¾¿×÷†‡※✓€™�]")
_NOISE_DIACRITIC = re.compile(r"[äåëöüÿãõèéìòùçÄÅËÖÜÉ]")
_INDIC = re.compile(r"[ऀ-෿᳐-᳿꣠-ꣿ]")
_LETTER = r"A-Za-zÀ-ɏḀ-ỿ"
_STRIP = ".,;:!?()[]\"'“”‘’—–-"
_ORDINAL = re.compile(r"\d+(?:st|nd|rd|th|d)$")
_ROMAN = re.compile(r"(?i)^[ivxlcdm]+$")
_OK_SINGLE = {"a", "A", "I", "O", "o"}
_ABBREV = {"viz", "cf", "ibid", "ib", "etc", "vol", "pp", "ch", "chap", "sec", "ver", "vv", "comm", "Comm",
           "Skt", "Skr", "Sansk", "lit", "Lit", "Mr", "Dr", "St", "Bk", "Up", "Upan", "Bhag", "Brih", "Chand",
           "Mund", "Svet", "Taitt", "Kath", "Ved", "Sat", "Br", "MS", "MSS", "ed", "eds", "tr", "trans", "Bh", "Gi",
           "Gita", "BG", "Vol", "Ch", "Chap", "No", "Nos", "Sutra", "Sutras", "Adhy", "Prof", "Ait", "Kaush", "Maitr", "Upa", "Bri", "Bṛ", "Chh", "Mand"}
_PUNCT_RUN = re.compile(r"(?:!!|\.[!?]|''|\s[.,](?!\.)|[.!?;:,][’'\"”]\s+[!?.;:,]|[!?]\.|\s[.,;:]\s*\)|,\s*,|;\s*[.,;:]|:\s*[;,]|,\s*[;:]|\.\s+[,;]|\.\.(?!\.)|\.\s*\.(?!\s*\.))")
# a full stop or question mark followed by a lower-case word, or a full stop glued to the front of a word
_MISPLACED_STOP = re.compile(r"(?:\.\s+[a-z]|\?\s+[a-z(]|(?<=\s)\.[A-Za-z])")
# a capitalised function word straight after a lower-case word: an OCR'd capital ('which Is shot')
_CAP_FUNCTION = re.compile(r"\b[a-z]+ (?:Is|In|At|As|On|Of|Or|And|The|To|By|For|With|From|Be|If|An)\b(?! [A-Z])")
# 'I' where the page has '!': 'Come I Let', 'Naciketas I' at a line end, 'Brahman I "'
_I_FOR_BANG = re.compile(r"(?<=[A-Za-z]) I(?=\s*(?:$|\n|['\"’”]|\s[A-Z][a-z]))", re.M)
# a quotation mark standing alone between two lower-case words ("also ' find"), an OCR'd mark in the wrong place
_STRAY_QUOTE = re.compile(r"[a-z,;]\s+['‘’\"“”]\s+[a-z]")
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


def assess(text: str, vocab: RefVocab, names: Counter | None = None, kind: str | None = None) -> dict:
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
    head = text.lstrip(" '\"‘“([—–-")
    if re.match(r"[!?.,;:)\]]", text.lstrip()) or (kind in ("prose", "commentary", "note") and re.match(r"[a-z]", head)):
        flag("fragment_start", toks[0])                     # begins mid-sentence: split at a page break
    if text.count("(") != text.count(")") or text.count("[") != text.count("]"):
        flag("unbalanced", "()" if text.count("(") != text.count(")") else "[]")
    quotes = len(re.findall(r"\"", text)) + len(re.findall(rf"(?<![{_LETTER}])'|'(?![{_LETTER}])", text)) \
        - len(re.findall(rf"[{_LETTER}]s'(?=[\s,;.:!?)])", text))
    if quotes % 2:
        flag("unbalanced_quote", "'")
    tail = text.rstrip()
    if tail and re.search(rf"[{_LETTER}\d]$", tail) and len(toks) > 3:
        flag("unterminated", toks[-1])                      # ends mid-word/mid-phrase: truncated or misjoined
    for m in _MISPLACED_STOP.finditer(text):
        before = text[:m.start() + 1].split()[-1] if text[:m.start() + 1].split() else ""
        core = before.strip(_STRIP + ".")
        if m.group(0).startswith(".") and (core in _ABBREV or len(core) <= 1 or "&" in before
                                           or re.fullmatch(r"(?:[A-Za-z]\.)+[A-Za-z]?", before.rstrip(".,;:)"))
                                           or before.endswith("...")):
            continue
        flag("misplaced_stop", m.group(0))
    for line in text.split("\n"):
        for m in re.finditer(r"\b([A-Za-z]+) \1\b", line):
            if m.group(1).lower() not in ("that", "had", "is"):
                flag("repeated_word", m.group(0))
    for m in _CAP_FUNCTION.finditer(text):
        flag("misread_capital", m.group(0))                 # 'which Is shot', 'who In like manner'
    for m in _I_FOR_BANG.finditer(text):
        flag("misread_capital", m.group(0))                 # 'Come I Let us', 'O Naciketas I' ('!' read as 'I')
    for m in _STRAY_QUOTE.finditer(text):
        flag("stray_quote", m.group(0))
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

    prev = ""
    for i, tok in enumerate(toks):
        if tok == "/" or re.match(rf"[-–][{_LETTER}]", tok):
            flag("broken_hyphen" if tok != "/" else "odd_char", tok)
            continue
        if _NOISE_DIACRITIC.search(tok):
            flag("odd_char", tok)
            continue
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
            if (re.search(rf"[{_LETTER}/]", core) and not _ORDINAL.fullmatch(core)) or \
                    not re.fullmatch(r"[\d.,:;()\[\]–-]+", core):
                flag("digit_in_word", tok)
            continue
        if re.search(r"[a-zà-ɏḁ-ỿ][A-Z]", core) and not re.match(r"(?:Mc|Mac|De|La)[A-Z]", core):
            flag("mixed_case", tok)
            continue
        if len(core) == 1:
            if core.isalpha() and core not in _OK_SINGLE and not re.fullmatch(rf"\(\w\)[.,;:]?|\w\)", tok):
                flag("stray_letter", tok)
            continue
        if re.search(rf"[{_LETTER}]{{2}}-[{_LETTER}]-|-[b-zB-Z]$", core):
            flag("odd_char", tok)                                # 'Kui-a-grass': a garbled letter split off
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
                if len(w) >= 2 and vocab.freq.get(w, 0) < 40 and \
                        (vocab.confusion(w) or (not vocab.known(w) and vocab.split_join(w))):
                    flag("ocr_confusion", tok)                # 'bom' (born), 'Udgltha', 'Iam', 'ofthe'
                    break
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


# ------------------------------------------------------------------------------------------ editions and units

# Sampling units: one OCR'd book each (its editions share scan, OCR engine and ingester, hence one defect process).
UNITS: dict[str, list[str]] = {
    "hume": ["aitareya-upanishad.en.hume", "brihadaranyaka-upanishad.en.hume", "chandogya-upanishad.en.hume",
             "isha-upanishad.en.hume", "katha-upanishad.en.hume", "kaushitaki-upanishad.en.hume",
             "kena-upanishad.en.hume", "maitrayaniya-upanishad.en.hume", "mandukya-upanishad.en.hume",
             "mundaka-upanishad.en.hume", "prashna-upanishad.en.hume", "shvetashvatara-upanishad.en.hume",
             "taittiriya-upanishad.en.hume"],
    "govindacharya-gita": ["bhagavad-gita.en.govindacharya"],
    "ramanuja-gita-bhashya": ["bhagavad-gita.cm.en.ramanuja-govindacharya"],
    "vivekachudamani": ["vivekachudamani.en.madhavananda"],
    "sbe38-commentary": ["brahma-sutra.cm.en.thibaut-shankara-sbe38"],
    "manu": ["manusmriti.en.buhler"],
    "narada-sturdy": ["narada-bhakti-sutra.en.sturdy", "narada-bhakti-sutra.cm.en.sturdy"],
    "shandilya-cowell": ["shandilya-bhakti-sutra.en.cowell", "shandilya-bhakti-sutra.cm.en.svapneshvara-cowell"],
    "growse": ["ramcharitmanas.en.growse"],
    # Woods 1914: one book, but the three layers are set in three type sizes and OCR differently -> three units
    "woods-sutra": ["yoga-sutra.en.woods"],
    "woods-vyasa": ["yoga-sutra.cm.en.vyasa-woods"],
    "woods-vacaspati": ["yoga-sutra.cm.en.vacaspati-woods"],
    # acq-d: Pargiter 1904 (one scan; the Devī Māhātmya is sampled on its own because it is the priority text)
    "pargiter-devi": ["devi-mahatmya.en.pargiter"],
    "pargiter-markandeya": ["markandeya-purana.en.pargiter"],
    # acq-d: Bühler, SBE 2 + 14 (one scan, one compositor and OCR run for all four dharmasūtras)
    "buhler-dharmasutras": ["apastamba-dharmasutra.en.buhler", "gautama-dharmasutra.en.buhler",
                            "vasishtha-dharmasutra.en.buhler", "baudhayana-dharmasutra.en.buhler"],
}

# Hand-check results of the validation samples (filled from logs/acq_c/<unit>.validation.json; see QUALITY_GATE.md).
# precision = admitted passages judged fit to quote / admitted passages checked. An edition is passage-gated into
# conversation scope only when its unit's precision >= TARGET_PRECISION and nothing else keeps it in study scope.
TARGET_PRECISION = 0.97
# Samples and judgments: logs/acq_c/<unit>.<round>.json (+ .judgments.json); the standard is in QUALITY_GATE.md.
VALIDATION: dict[str, dict] = {
    "manu": {"gate": "qg3", "seed": 20261208, "precision": 1.0, "n_admitted_checked": 60, "n_admitted_fit": 60,
             "n_rejected_checked": 20, "n_rejected_fit": 4, "recall": 0.83,
             "note": "also 58/58 under qg3 on the qg2 sample"},
    "hume": {"gate": "qg2", "seed": 20261207, "precision": 0.85, "n_admitted_checked": 60, "n_admitted_fit": 51,
             "n_rejected_checked": 20, "n_rejected_fit": 0, "recall": 1.0,
             "note": "qg3 on the same sample at best 50/56 (0.89): '!' read as 'I' is caught, but full stops for "
                     "commas at verse-line ends and garbled terms ('Hihkara') are not detectable"},
    "vivekachudamani": {"gate": "qg2", "seed": 20261207, "precision": 0.933, "n_admitted_checked": 60,
                        "n_admitted_fit": 56, "n_rejected_checked": 20, "n_rejected_fit": 2, "recall": 0.83,
                        "note": "qg3 on the same sample at best 53/56 (0.946); residual: dropped words ('reflected "
                                "a mirror'), 'to exists', stray punctuation"},
    "narada-sturdy": {"gate": "qg2", "seed": 20261207, "precision": 0.875, "n_admitted_checked": 24,
                      "n_admitted_fit": 21, "note": "all remaining admitted passages after hold-out; qg3 the same"},
    "shandilya-cowell": {"gate": "qg2", "seed": 20261207, "precision": 0.909, "n_admitted_checked": 33,
                         "n_admitted_fit": 30, "note": "all remaining admitted passages after hold-out; qg3 the same"},
    "govindacharya-gita": {"gate": "qg1", "seed": 20261206, "precision": 0.629, "n_admitted_checked": 35,
                           "n_admitted_fit": 22, "note": "calibration only; qg3 still leaves real-word and "
                                                         "truncation errors (~0.87 on that sample); not validated"},
    "ramanuja-gita-bhashya": {"gate": "qg1", "precision": None, "note": "14 of 606 passages pass; not validated"},
    "sbe38-commentary": {"gate": "qg1", "precision": None, "note": "60 of 879 pass; >=4/16 defective in calibration"},
    "growse": {"gate": "qg1", "precision": None, "note": "12 of 972 pass; not validated"},
    "woods-sutra": {"gate": "qg3", "seed": 20261208, "precision": 0.983, "n_admitted_checked": 60,
                    "n_admitted_fit": 59, "n_rejected_checked": 20, "n_rejected_fit": 7, "recall": 0.86,
                    "note": "after a calibration round of 80 (held out); the one unfit passage is 2.41 ending "
                            "'self-' (a dash read as a hyphen)"},
    "woods-vyasa": {"gate": "qg3", "seed": 20261208, "precision": 0.923, "n_admitted_checked": 52,
                    "n_admitted_fit": 48, "note": "all admitted passages not read in calibration; 3 of the 4 faults "
                                                  "were segmentation errors fixed afterwards, one is Vācaspati's text "
                                                  "filed as Vyāsa (a layer error the gate cannot see)"},
    # acq-d (samples and judgments: logs/acq_d/<unit>.qg3-validation[.judgments].json, seed 20261209)
    "pargiter-devi": {"gate": "qg3", "seed": 20261209, "precision": 0.817, "n_admitted_checked": 60,
                      "n_admitted_fit": 49, "note": "60 of the 69 admitted passages; faults: '0 thou', 'Reverenoe', "
                                                    "'A suras', 'month' for 'mouth', 'band' for 'hand', 'ait'"},
    "pargiter-markandeya": {"gate": "qg3", "seed": 20261209, "precision": 0.733, "n_admitted_checked": 60,
                            "n_admitted_fit": 44, "note": "real-word OCR substitutions the gate cannot see ('bad' "
                                                          "for 'had', 'hit' for 'his', 'hound' for 'bound', 'Tama'), "
                                                          "'1 am', 'Purina'"},
    "buhler-dharmasutras": {"gate": "qg3", "seed": 20261209, "precision": 0.917, "n_admitted_checked": 60,
                            "n_admitted_fit": 55, "note": "italic-transliteration debris ('(.Sudra', 'Grzhya-stitra', "
                                                          "'Brahmarca') and one lost full stop; study scope for "
                                                          "content in any case (STUDY_FOR_CONTENT)"},
    "woods-vacaspati": {"gate": "qg3", "precision": None,
                        "note": "23 of 303 pass (spaced full stops, « » marks, foot-notes interleaved); not validated"},
}
# editions kept in study scope for reasons other than OCR (the gate is still recorded on their passages)
STUDY_FOR_CONTENT: dict[str, str] = {
    "manusmriti.en.buhler": "dharmaśāstra kept out of guidance by acq-b's content decision (caste and gender "
                            "prescriptions to be contextualised, not quoted as guidance); its passages pass the gate "
                            "at precision 1.0 (60/60), so removing this entry admits them",
}
# acq-d: the four dharmasūtras in Bühler's SBE 2/14 carry the same content reasons as Manu (varṇa and gender rules,
# penances, punishments); they stay in study scope whatever their OCR precision.
for _eid in ("apastamba-dharmasutra.en.buhler", "gautama-dharmasutra.en.buhler", "vasishtha-dharmasutra.en.buhler",
             "baudhayana-dharmasutra.en.buhler"):
    STUDY_FOR_CONTENT[_eid] = ("dharmasūtra kept out of guidance for the reasons acq-b gave for Manu (varṇa and "
                               "gender prescriptions, penances and punishments to be contextualised, not quoted as "
                               "guidance)")

GATED_NOTE = "retrieval=passage-gated"

# library.build honours the gate for retrieval chunks, but five places pick passages by ref and check only the
# edition's scope (search/units.py units() and _english_passages; guide/pipeline.py ~459, ~567, ~671 — owned by the
# retrieval and guide teams). Until they call library.passage_in_conversation, an edition that qualifies is held in
# study scope, because a rejected passage could otherwise be quoted when a person cites its ref. Set True once they do
# and re-run `python -m ananta.ingest.quality_gate apply`.
REF_CONSUMERS_HONOUR_GATE = False


def unit_of(edition_id: str) -> str | None:
    return next((u for u, eds in UNITS.items() if edition_id in eds), None)


def _read(path: Path) -> list[dict]:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def assess_rows(rows: list[dict], vocab: RefVocab) -> list[dict]:
    names = _book_names([r["text"] for r in rows])
    return [assess(r["text"], vocab, names, r.get("kind")) for r in rows]


def gate_record(a: dict) -> dict:
    return {"version": GATE_VERSION, "pass": a["pass"], "score": a["score"], "reasons": a["reasons"]}


def annotate(rows: list[dict], vocab: RefVocab) -> list[dict]:
    """Return the rows with extra.quality.gate set (text and every other field unchanged)."""
    out = []
    for r, a in zip(rows, assess_rows(rows, vocab)):
        r = dict(r)
        extra = dict(r.get("extra") or {})
        q = extra.get("quality")
        q = dict(q) if isinstance(q, dict) else ({} if q is None else {"note": q})
        q["gate"] = gate_record(a)
        extra["quality"] = q
        r["extra"] = extra
        out.append(r)
    return out


def decision(edition_id: str) -> tuple[bool, str]:
    """(admit passages to conversation scope?, reason) from the recorded validation of the edition's unit."""
    unit = unit_of(edition_id)
    v = VALIDATION.get(unit or "")
    if not v:
        return False, "no hand-checked validation sample"
    if edition_id in STUDY_FOR_CONTENT:
        return False, STUDY_FOR_CONTENT[edition_id]
    p = v.get("precision")
    if p is None or p < TARGET_PRECISION:
        return False, (f"hand-checked precision of admitted passages {p} (gate {v.get('gate')}, "
                       f"n={v.get('n_admitted_checked')}) below target {TARGET_PRECISION}")
    if v.get("gate") != GATE_VERSION:
        return False, f"validated only for gate {v.get('gate')}"
    if not REF_CONSUMERS_HONOUR_GATE:
        return False, (f"qualifies (precision {p}, n={v.get('n_admitted_checked')}, >= {TARGET_PRECISION}) but held in "
                       f"study until the ref-based consumers honour passage_in_conversation (QUALITY_GATE.md)")
    return True, f"precision {p} (n={v.get('n_admitted_checked')}) >= {TARGET_PRECISION}"


def _gate_notes(notes: str, admit: bool, summary: str) -> str:
    notes = re.sub(r"\s*\[quality gate [^\]]*\]", "", notes or "")
    if admit:
        notes = notes.replace("retrieval=study", GATED_NOTE)
        if GATED_NOTE not in notes:
            notes = (notes + " " + GATED_NOTE).strip()
    else:
        notes = notes.replace(GATED_NOTE, "retrieval=study")
    return f"{notes} [quality gate {GATE_VERSION}: {summary}]".strip()


def apply(edition_ids: list[str], corpus_dirs: list[Path], vocab: RefVocab, write: bool = True) -> dict:
    """Annotate every passage of the editions with extra.quality.gate and set the edition's scope note.
    The same result is written to every corpus directory that holds the edition (repo corpus/ and ANANTA_HOME)."""
    report = {}
    for eid in edition_ids:
        dirs = [d for d in corpus_dirs if (d / f"{eid}.jsonl.gz").exists()]
        if not dirs:
            continue
        rows = annotate(_read(dirs[0] / f"{eid}.jsonl.gz"), vocab)
        n_pass = sum(1 for r in rows if r["extra"]["quality"]["gate"]["pass"])
        admit, why = decision(eid)
        summary = (f"{n_pass}/{len(rows)} passages pass the OCR-defect detector; "
                   + (f"passing passages are in conversation scope ({why})" if admit
                      else f"edition stays study-only ({why})"))
        report[eid] = {"passages": len(rows), "pass": n_pass, "admit": admit, "why": why}
        if not write:
            continue
        payload = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8")
        for d in dirs:
            meta_p = d / f"{eid}.meta.json"
            meta = json.loads(meta_p.read_text(encoding="utf-8"))
            meta["notes"] = _gate_notes(meta.get("notes") or "", admit, summary)
            stats = dict(meta.get("stats") or {})
            stats["quality_gate"] = {"version": GATE_VERSION, "passages": len(rows), "pass": n_pass,
                                     "admitted_to_conversation": admit, "unit": unit_of(eid),
                                     "validation": VALIDATION.get(unit_of(eid) or "")}
            meta["stats"] = stats
            tmp = d / f"{eid}.jsonl.gz.tmp"
            with gzip.GzipFile(tmp, "wb", mtime=0) as fh:
                fh.write(payload)
            tmp.replace(d / f"{eid}.jsonl.gz")
            meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return report


# ------------------------------------------------------------------------------------------ validation samples

# kinds the library never puts into retrieval chunks (ananta/library.py:_chunks_for); not sampled
NON_RETRIEVAL_KINDS = {"note", "heading", "colophon", "summary"}
# Fresh seed for each validation round. The detector was calibrated on samples drawn with seeds 1-3, then on the
# qg1 sample (seed 20261206, logs/acq_c/<unit>.qg1-calibration.json) and the qg2 sample (seed 20261207,
# <unit>.qg2-validation.json); passages read in an earlier round are held out of later ones.
VALIDATION_SEED = 20261208


def validation_sample(unit: str, corpus: Path, vocab: RefVocab, n_admitted: int = 60, n_rejected: int = 20,
                      seed: int = VALIDATION_SEED, exclude: set[str] | None = None) -> dict:
    """Seeded random sample of a unit's admitted and rejected passages for the hand check. Passages read during
    calibration (`exclude`) are held out."""
    exclude = exclude or set()
    adm, rej = [], []
    for eid in UNITS[unit]:
        p = corpus / f"{eid}.jsonl.gz"
        if not p.exists():
            continue
        rows = _read(p)
        for r, a in zip(rows, assess_rows(rows, vocab)):
            if r.get("kind") in NON_RETRIEVAL_KINDS or r["pid"] in exclude:
                continue
            (adm if a["pass"] else rej).append({"pid": r["pid"], "kind": r.get("kind"), "text": r["text"],
                                                "reasons": a["reasons"]})
    rnd = random.Random(f"{seed}:{unit}")
    return {"unit": unit, "seed": seed, "gate_version": GATE_VERSION, "n_admitted": len(adm),
            "n_rejected": len(rej), "admitted": rnd.sample(adm, min(n_admitted, len(adm))),
            "rejected": rnd.sample(rej, min(n_rejected, len(rej)))}


def estimate(n_adm: int, n_rej: int, adm_fit: int, adm_checked: int, rej_fit: int, rej_checked: int) -> dict:
    """Precision of 'admitted', and recall = admitted fit passages / all fit passages (both strata weighted by
    their population)."""
    prec = adm_fit / adm_checked if adm_checked else None
    fit_adm = (prec or 0) * n_adm
    fit_rej = (rej_fit / rej_checked) * n_rej if rej_checked else 0.0
    recall = fit_adm / (fit_adm + fit_rej) if (fit_adm + fit_rej) else None
    return {"precision": None if prec is None else round(prec, 4), "recall": None if recall is None else round(recall, 3),
            "n_admitted_checked": adm_checked, "n_admitted_fit": adm_fit, "n_rejected_checked": rej_checked,
            "n_rejected_fit": rej_fit, "admitted": n_adm, "rejected": n_rej}


def main(argv: list[str] | None = None) -> None:
    import argparse
    from ..paths import REPO_ROOT, corpus_dir, logs_dir
    ap = argparse.ArgumentParser(description="passage-level OCR quality gate")
    ap.add_argument("cmd", choices=["apply", "sample", "report"])
    ap.add_argument("units", nargs="*", help="sampling units (default: all)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    units = a.units or list(UNITS)
    vocab = RefVocab.from_corpus(corpus_dir())
    dirs = [REPO_ROOT / "corpus", corpus_dir()]
    if a.cmd in ("apply", "report"):
        eds = [e for u in units for e in UNITS[u]]
        for eid, r in apply(eds, dirs, vocab, write=(a.cmd == "apply" and not a.dry_run)).items():
            print(f"{eid}: {r['pass']}/{r['passages']} pass; {'CONVERSATION (gated)' if r['admit'] else 'study'}"
                  f" — {r['why']}")
    else:
        out = logs_dir() / "acq_c"
        out.mkdir(parents=True, exist_ok=True)
        for u in units:
            seen = set()
            for cal in sorted(out.glob(f"{u}.qg*-*.json")):     # earlier calibration / validation samples
                if cal.name.endswith(".judgments.json"):
                    continue
                c = json.loads(cal.read_text(encoding="utf-8"))
                seen |= {p["pid"] for p in c["admitted"] + c["rejected"]}
            s = validation_sample(u, corpus_dir(), vocab, exclude=seen)
            s["held_out_calibration_passages"] = len(seen)
            (out / f"{u}.sample.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"{u}: admitted {s['n_admitted']}, rejected {s['n_rejected']} -> {out / (u + '.sample.json')}")


if __name__ == "__main__":
    main()
