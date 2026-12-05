"""Deterministic citation verification and repair.

Runs on every generated reply before it is shown as final:
  1. Citation markers [n] / [Nn] / [Cn] must refer to a provided source; unknown markers are removed.
  2. Every quotation ("…" or “…”) of four or more words must appear verbatim (modulo punctuation/case/whitespace,
     ellipses allowed) in a provided source — preferably the one it cites. Otherwise the quotation marks are
     removed and the span is marked as a paraphrase, so a generated sentence is never presented as scripture.
  3. Speaker attributions ("Krishna says …", "Arjuna's words …") are checked against the speaker data of the
     cited passage (knowledge/speakers.json): words spoken by Arjuna are never left presented as Kṛṣṇa's.
     A single-speaker passage gets the name corrected; otherwise a short clarification is added.
  4. Scripture references written in prose ("Gita 2.47", "Katha Upanishad 1.2.20") are resolved against the
     corpus. Non-existent references are flagged in the text; existing ones not among the sources are attached as
     extra source cards so the reader can check them.
  5. Phase 2 (audit D8, docs/phase2/changes/citations.md):
     - straight single quotes, *italics* and _italics_ of three or more words are checked like double quotes when
       a source marker follows them or the sentence introduces them as scripture's words ("Krishna says, '…'");
     - two-word quotations are checked in a sentence that cites a source (a real phrase under the wrong number);
     - words found only in a commentary but credited to the root text ("the Gītā speaks of "…"") get a note
       naming the commentary;
     - a sentence with a marker that says what the source says ("Krishna tells Arjuna that …") is compared with
       that source by a local NLI model (guide/faithfulness.py); a contradiction is labelled "(this does not match
       source [n])", never deleted; a conclusion that uses a source to keep someone where they are harmed
       ("…[2], so stay in the abusive marriage") is labelled "(source [n] does not say this)".
The report is stored with the message, so failures are auditable.
"""
from __future__ import annotations

import re

from ..textutil import fold, fold_nospace, quote_key, quote_words

_MARK = re.compile(r"\[(N|C|D)?(\d{1,2})\]")
_SPEECH = re.compile(r"\b(?:says|said|say|tells|told|teaches|taught|declares|declared|replies|replied|asks|asked|"
                     r"explains|explained|reminds|reminded|answers|answered|speaks|spoke|urges|urged|counsels|"
                     r"counsell?ed|assures|assured|promises|promised|warns|warned|instructs|instructed|advises|"
                     r"advised|cries|cried|confesses|confessed|pleads|pleaded|prays|prayed|admits|admitted|"
                     r"exclaims|exclaimed|insists|insisted|responds|responded|proclaims|proclaimed|states|stated|"
                     r"puts\s+it|put\s+it|observes|observed|notes|noted|points\s+out|pointed\s+out|"
                     r"writes|wrote|sings|sang|commands|commanded|announces|announced|laments|lamented)\b")
# phrasings where the speaker's name follows: "According to Krishna, ..."
_LEAD = re.compile(r"\b(?:according\s+to|in\s+the\s+words\s+of|as\s+per|in\s+the\s+voice\s+of)\b", re.I)
_POSS_NOUN = re.compile(r"^\s*(?:own\s+)?(?:words?|teachings?|reply|answer|counsel|response|question|plea|prayer|"
                        r"advice|instructions?|promise|confession|statement|declaration|assurance|lament|vow)\b",
                        re.I)
_TOKEN = re.compile(r"[^\W\d_]+(?:['’]s)?")
# quotation styles: straight and curly double quotes, curly single quotes, guillemets, low-high quotes
_QUOTE = re.compile(r'"((?:[^"\n]|\n(?![ \t]*\n)){2,8000}?)"|“([^“”]{2,8000}?)”|‘((?:[^‘’]|’(?=\w)){2,8000}?)’(?!\w)'
                    r"|«\s*([^«»]{2,8000}?)\s*»|„([^„“”]{2,8000}?)[“”]")
# words that tie a sentence to scripture ("Krishna says", "the Gita teaches"): the person's own words must not be
# quoted back as if scripture said them (final review F3)
_SCRIPTURE_VOICE = re.compile(
    r"(?i)\b(?:k[rṛ]i?[sṣ]h?[nṇ]a|arjuna|the\s+lord|bhagavan|bhagwan|god|g[iī]t[aā]|upani[sṣ]h?ads?|scriptures?|"
    r"vedas?|r[aā]ma|[sś]iva|shiva|vy[aā]sa|sanjaya|the\s+(?:verse|text|sloka|shloka|sutra)|"
    # epic and classical voices and works, so that a short quotation credited to them without a source number is
    # checked too ("Bhīṣma tells Yudhiṣṭhira, "…""). Common given names (Sita, Shankar, Manu) are left out.
    r"mah[aā]bh[aā]rata|r[aā]m[aā]ya[nṇ]a|the\s+epics?|bh[iī][sṣ]h?ma|vidura|yudhi[sṣ][tṭ]h?ira|v[aā]lm[iī]ki|"
    r"pata[nñ]jali|(?:tiru)?va[lḷ]{1,2}uvar|kura[lḷ]|bh[aā]gavata(?:m|\s+pur[aā][nṇ]a)?|[sś]h?a[nṅ]kara(?:c[aā]rya)?|"
    r"r[aā]m[aā]nuja(?:c[aā]rya)?|madhv[aā]c[aā]rya)\b")
USER_WORDS_LABEL = " (these are your words, not the scripture's)"
# words that present a quotation as coming from a tradition, even without naming a text ("the ancient teaching",
# "as the sages say", "an old saying")
_SOURCE_CUE = re.compile(r"(?i)\b(?:teach(?:ing|ings|es)|tradition(?:al)?|sages?|ṛṣis?|seers?|wisdom|"
                         r"proverb|[sś][aā]stras?|shastras?|smṛti|śruti|pur[aā][nṇ]as?|"
                         r"s[uū]tras?|mantras?|commentar(?:y|ies)|ācāryas?|ancient|holy|sacred|"
                         r"written|it\s+is\s+said)\b")
# Shruti, Smriti, Rishi and Acharya are also given names and surnames ("my friend Shruti", found in the benchmark):
# without diacritics they count only in lower case, in the plural, or after "the"/"in"
_SOURCE_CUE_NAMEISH = re.compile(r"\b(?:r[sṣ]is?|rishis?|smriti|smrti|sruti|shruti|ac[aā]ryas?|acharyas?)\b|"
                                 r"\b(?:[Tt]he|[Ii]n)\s+(?:Rishis?|Smriti|Sruti|Shruti|Acharyas?)\b|"
                                 r"\b(?:Rishis|Acharyas|Smritis)\b")


# "saying" only as a noun ("an old saying", "as the saying goes"), not the verb: "a rule saying …" and "try saying …"
# were checked as scripture (found in the benchmark, S059)
_SAYING = re.compile(r"\b(?:[Aa]n?|[Tt]he|[Tt]his|[Tt]hat)\s+(?:(?:old|common|popular|famous|well-known|ancient|"
                     r"traditional|folk|wise|familiar|village|[A-Z][a-z]+)\s+){0,2}saying\b|\b[Ss]ayings\b")


def source_cue(s: str) -> bool:
    """True when the words present something as coming from a tradition or a scripture."""
    return bool(_SOURCE_CUE.search(s) or _SOURCE_CUE_NAMEISH.search(s) or _SAYING.search(s))


# a quotation the sentence says a source does NOT contain ("the Gītā asks not "how much did you make?" but …",
# "Kṛṣṇa never says "give up your family""): not presented as the source's words, so not checked when not found
_NEG_SPEECH = re.compile(
    r"(?i)(?:\b(?:do|does|did)\s+not|\b(?:don|doesn|didn)['’]t|\bnever|\bnowhere)\s+"
    r"(?:(?!only\b|just\b|merely\b|simply\b)\w+\s+)?"
    r"(?:say|says|tell|tells|teach|teaches|state|states|command|commands|promise|promises|ask|asks|claim|claims|"
    r"demand|demands|require|requires)\b"
    r"|\b(?:says|said|tells|told|teaches|taught|asks|asked|commands|commanded)\s+not\b(?!\s+(?:only|just|to)\b)"
    r"|\b(?:not|no|never)\s+(?:\w+\s+){0,3}?(?:rule|verse|line|passage|text|command|instruction|teaching|"
    r"scripture)s?\s+(?:\w+\s+){0,4}?(?:that\s+)?(?:says|saying|tells|telling|states|stating)\b")
# words after the negation that turn to what the source DOES say ("not X but Y", "never X; it says Y")
_NEG_BREAK = re.compile(r"(?i)[;:]|\b(?:but|rather|instead|only|yet|though|although)\b")


def _negated(text: str, sa: int, qa: int, sb: int) -> bool:
    """Is the quotation starting at qa presented as words a source does not say? Never in a question ("Doesn't
    Kṛṣṇa say "…"?"), and not once the sentence turns to what the source does say."""
    if re.sub(r"(?:\s*\[(?:N|C|D)?\d{1,2}\])+\s*$", "", _QUOTE.sub("", text[sa:sb]).rstrip()).endswith("?"):
        return False
    hits = list(_NEG_SPEECH.finditer(text, sa, qa))
    if not hits:
        return False
    between = _QUOTE.sub(" ", text[hits[-1].end():qa]).strip(" ,:—–-\t\n")
    return len(between) <= 80 and not _NEG_BREAK.search(between) and not _SPEECH.search(between)

# archaic translation English ("thou", "thy") marks a quotation as scripture-like, whatever the sentence says
_ARCHAIC = re.compile(r"(?i)\b(?:thou|thy|thee|thine|ye|hath|doth|art\s+thou|o\s+(?:arjuna|partha|bharata))\b")
SPEECH_MAX_WORDS = 12
# words offered for the person to say ("ask him: "Papa, are you all right?""): quoted, but not a quotation of a
# source. Only a second-person speech cue just before the quotation counts, and never in a sentence that names
# scripture (then the words are checked as usual).
_SUGGEST = re.compile(
    r"(?i)\b(?:you\s+(?:could|might|can|may|should|would)\s+(?:\w+\s+){0,2}?(?:say|ask|tell|write|text|message|"
    r"reply|answer|begin|start|try|explain|put|phrase|word|describe)|"
    # the same in romanized Hindi ("aap keh sakte hain", "unse poochiye")
    r"(?:keh|kah|bol|pooch|puch|samjha)\s*(?:sakte|sakti|sakta)\s+(?:hain|ho|hai|hoon)|"
    r"(?:kahiye|boliye|poochiye|puchiye|samjhaiye)|(?:ask|asking|tell|telling|write|writing|text|texting|message|messaging|call|"
    r"calling|reply|replying)\s+(?:him|her|them|your\s+\w+)|(?:say|saying)\s+to\s+(?:him|her|them|your\s+\w+)|"
    r"try\s+(?:saying|asking|writing|telling)|(?:say|ask|write|tell\s+\w+)\s+something\s+like|"
    # words offered for the person to say, introduced without a verb of speech right before them ("Open by listening,
    # something like, '…'", "begin with something like …", "along the lines of …"): reference run 2026-12-05
    r"something\s+like|along\s+the\s+lines\s+of|words\s+like|(?:open|begin|start)\s+(?:by|with)|"
    r"say\s+(?:it|this|that)\b|ask\s+(?:him|her|them|whether|if)\b)\b|"
    # Hindi / Gujarati imperatives of speech in their own script ("कहिए", "पूछिए", "કહો")
    r"(?:कहिए|कहिये|कहें|पूछिए|पूछें|बोलिए|बताइए|કહો|કહેજો|પૂછો|પૂછજો)")
_ELLIPSIS = re.compile(r"\s*(?:\.\s?\.\s?\.|…|\[\s*(?:\.\.\.|…)\s*\])\s*")
# the quoter's own words in square brackets ("wealth … [is] acquired"): up to three words with no negation count as
# a gap, like an ellipsis. "[not]" or "[never]" stays part of the quotation and must match the source.
_INSERTION = re.compile(r"\s*\[\s*([^\[\]\d]{1,30}?)\s*\]\s*")
_INDIC = re.compile("[\u0900-\u0DFF]")
MIN_QUOTE_WORDS = 3
UNVERIFIED_LABEL = " (wording not found in the sources)"
ABRIDGED_LABEL = " (abridged: the words left out include a negation)"


_STRAY = "\ue000"


def _names_work(lib, s: str) -> bool:
    """Does the text name a work in the library ("the Kaṭha Upaniṣad", "Manusmṛti")? Four-letter aliases are left
    out: "Gita" is matched above, and "Manu" is also a given name."""
    named = getattr(lib, "works_named", None)
    return bool(named and named(s, min_len=5))


def _closer_ahead(s: str, start: int) -> bool:
    """Is there a straight quote later in this paragraph that can close a quotation (no space before it)?"""
    end = re.search(r"\n[ \t]*\n", s[start:])
    seg = s[start:start + end.start()] if end else s[start:]
    return re.search(r'(?<=\S)"(?![^\W_])', seg) is not None


def _neutralize(s: str) -> str:
    """The same text, with every straight double quote that cannot open or close a quotation replaced by a
    placeholder of the same length, so that one stray mark (OCR text often has one: 'means " renouncing') does not
    throw every later pair in the paragraph out of step. An opener has no letter or digit before it and no space
    after it; a closer has no space before it and no letter or digit after it. Pairs never cross a blank line."""
    if '"' not in s:
        return s
    chars, open_at = list(s), None
    for i, ch in enumerate(s):
        if ch != '"':
            continue
        prev = s[i - 1] if i else " "
        nxt = s[i + 1] if i + 1 < len(s) else " "
        if open_at is not None and re.search(r"\n[ \t]*\n", s[open_at:i]):
            chars[open_at], open_at = _STRAY, None              # its partner never came in that paragraph
        if open_at is None:
            if not prev.isalnum() and not nxt.isspace() and nxt != '"':
                open_at = i
            else:
                chars[i] = _STRAY
        elif not nxt.isalnum() and (not prev.isspace() or not _closer_ahead(s, i + 1)):
            open_at = None                                  # a closer, or a spaced mark with no closer after it
        else:
            chars[i] = _STRAY
    if open_at is not None:
        chars[open_at] = _STRAY
    return "".join(chars)


def iter_quotes(s: str):
    """_QUOTE matches over the text with stray straight quotes neutralized; positions are those of `s`."""
    return _QUOTE.finditer(_neutralize(s))


def _qtext(m) -> str:
    if isinstance(m, _Span):
        return m.q
    return next(g for g in m.groups() if g is not None).replace(_STRAY, '"')


class _Span:
    """A quotation found by other means than _QUOTE (straight single quotes, *italics*, _italics_)."""
    __slots__ = ("a", "b", "q", "style")

    def __init__(self, a: int, b: int, q: str, style: str):
        self.a, self.b, self.q, self.style = a, b, q, style

    def start(self) -> int:
        return self.a

    def end(self) -> int:
        return self.b


# Straight single quotes, *italics* and _italics_ (audit D8). An apostrophe inside a word ("Lord's", "don't") never
# opens or closes; **bold** is not italics. These spans are checked only when they carry a source marker or are
# introduced as scripture's words (_alt_quotes), because ordinary emphasis and scare quotes use the same marks.
_ALT_QUOTE = re.compile(r"(?<![\w'’])'(?=[^\s'])((?:[^'\n]|'(?=\w))+?)(?<=\S)'(?!\w)"
                        r"|(?<![\w*\\])\*(?=[^\s*])([^*\n]+?)(?<=[^\s*])\*(?![\w*])"
                        r"|(?<![\w_])_(?=[^\s_])([^_\n]+?)(?<=[^\s_])_(?![\w_])")
ALT_MIN_WORDS = 3


def _intro_as_scripture(lead: str, lib=None) -> bool:
    """Does the sentence, just before a span, present it as scripture's words ("the Gītā says, '…'", "Krishna tells
    Arjuna: *…*")? A speech verb within three words of the span, and a scriptural voice before it."""
    tail = lead[-90:]
    vms = list(_SPEECH.finditer(tail))
    if not vms:
        return bool(re.search(r"(?i)\b(?:in\s+the\s+words\s+of|as\s+(?:the\s+)?\w+\s+puts\s+it)\b[^.]*[,:]\s*$", tail)
                    and (_SCRIPTURE_VOICE.search(lead) or _names_work(lib, lead)))
    if not re.fullmatch(r"(?:\s+[^\W\d_]+){0,3}\s*[,:—–-]?\s*", tail[vms[-1].end():]):
        return False
    return bool(_SCRIPTURE_VOICE.search(lead) or _names_work(lib, lead))


def _alt_quotes(text: str, primary: list, sents: list[tuple[int, int]], lib=None) -> list[_Span]:
    """Single-quoted and italic spans that must be checked like double-quoted ones: at least three words, outside
    double quotations and blockquotes, and either followed directly by a source marker [n] or introduced as
    scripture's words. Ordinary emphasis ("*not* your fault", "*what you do next*") carries neither."""
    taken = [(m.start(), m.end()) for m in primary]
    out = []
    for m in _ALT_QUOTE.finditer(text):
        a, b = m.span()
        g = next(i for i in range(1, 4) if m.group(i) is not None)
        q = m.group(g)
        if any(x < b and a < y for x, y in taken):
            continue
        line_start = text.rfind("\n", 0, a) + 1
        if text[line_start:a].lstrip().startswith(">"):
            continue
        if len(re.findall(r"\w+", q)) < ALT_MIN_WORDS:
            continue
        marks = [mm for mm in _markers_after(text, b) if mm.group(1) is None]
        sa = next((x for x, y in sents if x <= a < y), line_start)
        if marks or _intro_as_scripture(text[sa:a], lib):
            out.append(_Span(a, b, q, ("single", "italic", "italic")[g - 1]))
            taken.append((a, b))
    return out


def _source_texts(src: dict) -> list[str]:
    return [src[k] for k in ("text", "translit", "original_text", "original_translit") if src.get(k)]


_HAY_CACHE: dict[int, tuple] = {}


def _hays(text: str) -> tuple[str, str]:
    h = _HAY_CACHE.get(id(text))
    if h is None or h[0] is not text:
        h = (text, " " + quote_words(text) + " ", quote_key(text))
        if len(_HAY_CACHE) > 512:
            _HAY_CACHE.clear()
        _HAY_CACHE[id(text)] = h
    return h[1], h[2]


def _gaps_marked(quote: str) -> str:
    def sub(m):
        inner = m.group(1)
        if len(inner.split()) > 3 or _NEGATOR.search(" " + inner + " "):
            return m.group(0)
        return " … "
    return _INSERTION.sub(sub, quote)


def _fragments(quote: str) -> list[str]:
    """The quotation's fragments: split at ellipses and at the quoter's short bracketed insertions."""
    return [f for f in _ELLIPSIS.split(_gaps_marked(quote)) if quote_words(f)]


def quote_in(quote: str, texts: list[str]) -> bool:
    """True if every fragment of the quotation (split at ellipses) occurs, in order and on word boundaries, in ONE
    of the texts. Indic-script fragments are compared without spaces (word division in Sanskrit is editorial) but
    with all vowel signs and viramas."""
    frags = _fragments(quote)
    if not frags:
        return False
    for t in texts:
        if not t:
            continue
        words_hay, key_hay = _hays(t)
        pos_w = pos_k = 0
        ok = True
        for f in frags:
            if _INDIC.search(f):
                k = quote_key(f)
                i = key_hay.find(k, pos_k)
                if i < 0:
                    ok = False
                    break
                pos_k = i + len(k)
            else:
                k = " " + quote_words(f) + " "
                i = words_hay.find(k, pos_w)
                if i < 0:
                    ok = False
                    break
                pos_w = i + len(k) - 1
        if ok:
            return True
    return False


_NEGATOR = re.compile(r"(?i)(?:^|\s)(?:not|never|no|nor|neither|none|nothing|without|cannot|n't|na|nā|mā|ma|"
                      r"न|मा|नहीं|ना)(?=\s|$)")
_ENGLISH = re.compile(r"(?i)\b(?:the|and|of|is|to|your|you|thy|thou|with|that|this|for|are|be|in|on|not)\b")
_FOLD_CACHE: dict[int, tuple] = {}


def _sound_key(s: str) -> str:
    """Phonetic key without spaces; a letter doubled across a word break ("eva adhi" → "evadhi") counts once."""
    return re.sub(r"(.)\1+", r"\1", fold_nospace(s))


def _folded(text: str) -> str:
    h = _FOLD_CACHE.get(id(text))
    if h is None or h[0] is not text:
        h = (text, _sound_key(text))
        if len(_FOLD_CACHE) > 512:
            _FOLD_CACHE.clear()
        _FOLD_CACHE[id(text)] = h
    return h[1]


def _sanskrit_texts(src: dict) -> list[str]:
    out = [src[k] for k in ("original_text", "original_translit", "translit") if src.get(k)]
    if src.get("lang") == "sa" and src.get("text"):
        out.append(src["text"])
    return out


def phonetic_in(quote: str, texts: list[str]) -> bool:
    """Second tier for Sanskrit quoted the way people type it ("karmanyevadhikaraste ma phaleshu kadachana") or
    with a different word division: every fragment, folded to a phonetic key without spaces, occurs in order in one
    Sanskrit text. Only for quotations with no English in them, and at least 12 folded letters (final review F9).
    The fold is lossy (vowel length, aspiration), so a match here is reported as matched by sound."""
    frags = _fragments(quote)
    if not frags or any(_ENGLISH.search(f) and not _INDIC.search(f) for f in frags):
        return False
    keys = [_sound_key(f) for f in frags]
    if sum(len(k) for k in keys) < 12 or any(len(k) < 5 for k in keys):
        return False
    for t in texts:
        hay, pos = _folded(t), 0
        for k in keys:
            i = hay.find(k, pos)
            if i < 0:
                break
            pos = i + len(k)
        else:
            return True
    return False


def dropped_negation(quote: str, texts: list[str]) -> bool:
    """Does an ellipsis in the quotation leave out a negation that the source has ("so let … the fruit of action be
    thy motive" for "so let not the fruit …")? Final review F10."""
    frags = _fragments(quote)
    if len(frags) < 2:
        return False
    for t in texts:
        if not t:
            continue
        words_hay, _ = _hays(t)
        pos, gaps, ok = 0, [], True
        for j, f in enumerate(frags):
            if _INDIC.search(f):
                return False                              # Indic fragments are matched without word boundaries
            k = " " + quote_words(f) + " "
            i = words_hay.find(k, pos)
            if i < 0:
                ok = False
                break
            if j:
                gaps.append(words_hay[pos:i + 1])
            pos = i + len(k) - 1
        if ok:
            return any(_NEGATOR.search(" " + g + " ") for g in gaps)
    return False


def _matches(quote: str, src: dict) -> bool:
    return quote_in(quote, _source_texts(src)) or phonetic_in(quote, _sanskrit_texts(src))


def _markers_after(text: str, pos: int) -> list[re.Match]:
    """Plain [n] markers directly after a quotation (allowing closing punctuation and spaces)."""
    out = []
    m = re.match(r"[\s.,;:!?)’'\"”»]{0,4}", text[pos:])
    p = pos + (m.end() if m else 0)
    while True:
        mm = _MARK.match(text, p)
        if not mm:
            break
        out.append(mm)
        p = mm.end()
        sp = re.match(r"[\s,]{0,2}", text[p:])
        p += sp.end() if sp else 0
    return out


# ---------------------------------------------------------------------------------- commentary vs. root text
_COMMENTARY_WORDS = re.compile(r"(?i)\b(?:comment(?:ary|aries|ator|s)?|bh[aā][sṣ]h?ya|gloss(?:es)?|[sś]h?a[nṅ]kara\w*|"
                               r"r[aā]m[aā]nuja\w*|madhva\w*|[sś]r[iī]dhara|madhus[uū]dana|abhinavagupta|"
                               r"interpret\w*|reads?\s+(?:this|it|the\s+verse))\b")
# names of a root text (not of a commentator) that a sentence can credit words to
_ROOT_NAMES = re.compile(
    r"(?i)\b(?:the\s+)?(?:bhagavad\s+)?g[iī]t[aā]\b|\b(?:the\s+)?(?:\w+\s+)?upani[sṣ]h?ad\b|"
    r"\b(?:the\s+)?(?:yoga\s+)?s[uū]tras?\b|\bthe\s+(?:verse|[sś]h?loka|mantra|kural)\b|"
    r"\b(?:the\s+)?(?:mah[aā]bh[aā]rata|r[aā]m[aā]ya[nṇ]a|bh[aā]gavata(?:m|\s+pur[aā][nṇ]a)?|"
    r"brahma\s*s[uū]tras?|kura[lḷ])\b|\bk[rṛ]i?[sṣ]h?[nṇ]a\b|\bthe\s+lord\b|\bpata[nñ]jali\b")
_CLAIM_VERB = re.compile(r"\b(?:speaks\s+of|spoke\s+of|refers\s+to|reminds\s+us|makes\s+(?:it\s+)?clear|"
                         r"uses\s+the\s+(?:words?|phrase|image)|in\s+the\s+words\s+of|" + _SPEECH.pattern[5:-3] +
                         r"|calls|called|describes|described|"
                         r"mentions|mentioned|refers\s+to|names|pictures|compares|compared|reminds\s+us|"
                         r"invites|offers|suggests|suggested|emphasi[sz]es|stresses|affirms|affirmed|holds|shows|"
                         r"makes\s+(?:it\s+)?clear|uses\s+the\s+(?:words?|phrase|image)|in\s+the\s+words\s+of)\b")


def _is_commentary(c: dict) -> bool:
    return str(c.get("kind") or "").startswith("commentary") or bool(c.get("verse_speakers") and not c.get("speakers"))


def _commentator(c: dict) -> str:
    """Short name of a commentary's author: "Śaṅkara" from "Bhagavad Gītā 5.10–11 (Śaṅkara, tr. Mahadeva Sastri)",
    "Johnston" from "Johnston, comment on the Yoga Sūtra 2.37 ¶1", else the card's author field."""
    label = c.get("label") or ""
    m = re.search(r"\(([^,()]+?),\s*tr\.", label) or re.match(r"\s*([^,()]+?),\s+comment", label)
    if m:
        return m.group(1).strip()
    a = re.split(r"[;,(]", c.get("author") or "")[0].strip()
    return re.sub(r"(?i)^swami\s+|ācārya$|acharya$", "", a).strip() if a else ""


def _root_ref(c: dict) -> str:
    """The root text and verse a commentary card is on: "Bhagavad Gītā 5.10–11", "the Yoga Sūtra 2.37 ¶1"."""
    label = c.get("label") or ""
    m = re.match(r"\s*[^,()]+?,\s+comment\s+on\s+(.+)$", label)
    if m:
        return m.group(1).strip()
    return re.sub(r"\s*\([^()]*\)\s*$", "", label).strip() or label


def _bare(root: str) -> str:
    """"The Gītā" → "Gītā"; "Krishna" stays."""
    return re.sub(r"(?i)^the\s+", "", root.strip())


def _root_voice(lead: str, lib, c: dict) -> str | None:
    """The root text named as the voice of a quotation in the words before it ("The Gītā speaks of", "the Upaniṣad
    tells us"): the name, if a claim verb follows it before the quotation."""
    for m in reversed(list(_ROOT_NAMES.finditer(lead))):
        if c.get("verse_speakers") and re.match(r"(?i)k[rṛ]|the\s+lord", m.group(0)):
            continue                     # a speaker's name: the speaker check (step 3) adds its own commentary note
        rest = lead[m.end():]
        if _CLAIM_VERB.search(rest) and len(rest) <= 120:
            return m.group(0)
        if re.fullmatch(r"\s*(?:\[\d{1,2}\]\s*)?[,:]?\s*", rest) and re.search(r"(?i)\bin\s+(?:the\s+)?\S*$",
                                                                            lead[:m.start()]):
            return m.group(0)                               # "In the Gītā, "…""
    return None


def _in_root_text(q: str, c: dict, lib) -> bool:
    """Are the words also in a translation or the original of the verse(s) the commentary is on? Then crediting them
    to the root text is right ("bounden duty" is Mahadeva Sastri's translation of Gītā 3.8 as well as Śaṅkara's
    gloss). The verses come from the card's passage ids, else from the reference in its label."""
    if lib is None:
        return False
    try:
        pairs = []
        if c.get("work_id") and c.get("pids"):
            pairs = [(c["work_id"], str(pid).split(":", 1)[1]) for pid in c["pids"] if ":" in str(pid)]
        elif c.get("work_id") and c.get("ref"):
            pairs = [(c["work_id"], c["ref"])]
        if not pairs:
            pairs = [(r["work_id"], r["ref"]) for r in lib.find_references(_root_ref(c)) if r.get("work_id")]
        texts = []
        for wid, ref in pairs:
            for p in lib.aligned(wid, ref):
                if (lib.edition(p["edition_id"]) or {}).get("kind") in ("original", "translation"):
                    texts += [t for t in (p.get("text"), p.get("translit")) if t]
    except Exception:
        return False
    return bool(texts) and (quote_in(q, texts) or phonetic_in(q, texts))


def verify(text: str, sources: list[dict], notes: dict[str, dict], lib=None,
           quotable: list[str] | None = None, checker=None) -> tuple[str, dict]:
    """sources: list in marker order ([1] = sources[0]); notes: {'N1': {...}, 'C1': {...}}.
    quotable: other texts that may be quoted without a source marker (the person's own messages)."""
    report = {"markers_removed": [], "quotes_checked": 0, "quotes_unverified": [], "quotes_repointed": [],
              "refs_checked": 0, "refs_not_found": [], "refs_unchecked": [], "refs_attached": [],
              "attributions_checked": 0, "attributions_fixed": [], "used": []}
    n_src = len(sources)

    # 1. markers
    def fix_marker(m):
        prefix, num = m.group(1), int(m.group(2))
        tag = f"{prefix or ''}{num}"
        if prefix is None and 1 <= num <= n_src:
            report["used"].append(tag)
            return m.group(0)
        if prefix and tag in notes:
            report["used"].append(tag)
            return m.group(0)
        report["markers_removed"].append(tag)
        return ""
    text = _MARK.sub(fix_marker, text)

    def check(q: str, cited: list[int]) -> tuple[bool, int | None]:
        """(verified, index of the source to point the marker at)"""
        if cited:
            for i in cited:
                if _matches(q, sources[i]):
                    return True, i
            for i in range(n_src):                      # right words, wrong marker: point at the real source
                if i not in cited and _matches(q, sources[i]):
                    return True, -1 - i
            return False, None
        if any(_matches(q, c) for c in sources):
            return True, None
        if quotable and quote_in(q, quotable):           # the person's own words, quoted back to them
            return True, "user"
        return False, None

    # 2a. Markdown blockquotes: a block of lines starting with ">" presents its text as a quotation
    def fix_block(m):
        block = m.group(0)
        body = " ".join(re.sub(r"^\s*>\s?", "", ln) for ln in block.splitlines())
        marks = [mm for mm in _MARK.finditer(body) if mm.group(1) is None]
        tail = text[m.end():m.end() + 40]
        marks += [mm for mm in _markers_after(tail, 0) if mm.group(1) is None]
        q = _MARK.sub("", body).strip().strip('"“”‘’«»').strip()
        # a closing attribution line is not part of the quotation: "… its fruits. — Bhagavad Gita 2.47" (F9)
        q = re.sub(r"\s*[—–]\s*[^—–]{2,80}?\d+(?:\.\d+)*\s*$", "", q).strip().strip('"“”‘’«»').strip()
        if len(re.findall(r"\w+", q)) < MIN_QUOTE_WORDS:
            return block
        report["quotes_checked"] += 1
        cited = [int(mm.group(2)) - 1 for mm in marks if 1 <= int(mm.group(2)) <= n_src]
        ok, where = check(q, cited)
        if ok and where != "user":
            return block
        if ok:
            return block if not _SCRIPTURE_VOICE.search(body) else body.strip() + USER_WORDS_LABEL
        report["quotes_unverified"].append(q)
        return _MARK.sub("", body).strip() + UNVERIFIED_LABEL
    text = re.sub(r"(?m)(?:^[ \t]*>.*(?:\n|$))+", lambda m: fix_block(m) + ("\n" if m.group(0).endswith("\n") else ""),
                  text)

    # 2b. inline quotations
    out, last = [], 0
    sents = _sentences(text)
    primary = list(iter_quotes(text))
    spans = sorted(primary + _alt_quotes(text, primary, sents, lib), key=lambda m: m.start())

    def commentary_note(sa: int, qa: int, sb: int, q: str, matched: list[int]) -> str:
        """Words found only in a commentary but credited to the root text ("the Gītā speaks of "…"" with Śaṅkara's
        bhāṣya as the source): a short note naming the commentary (benchmark S097)."""
        if not matched or not all(_is_commentary(sources[i]) for i in matched):
            return ""
        c = sources[matched[0]]
        who = _commentator(c)
        sent = text[sa:sb]
        if _COMMENTARY_WORDS.search(sent) or (who and fold_nospace(who) in fold_nospace(sent)):
            return ""
        lead = text[sa:qa]
        root = _root_voice(lead, lib, c)
        if not root or _in_root_text(q, c, lib):
            return ""
        ref = _root_ref(c)
        report.setdefault("quotes_reattributed", []).append(
            {"quote": q, "said": root, "source": c.get("label"), "commentator": who or "a commentator"})
        return f" ({who + chr(8217) + 's' if who else 'a'} commentary on {ref}, not the {_bare(root)} itself)"

    for m in spans:
        q = _qtext(m)
        whole = text[m.start():m.end()]
        nw = len(re.findall(r"\w+", q))
        sa, sb = next(((a, b) for a, b in sents if a <= m.start() < b), (m.start(), m.end()))
        if nw < MIN_QUOTE_WORDS:
            # a two-word quotation in a sentence that cites a source is checked too: a real phrase under the wrong
            # source number (in a later turn, where numbers restart) passed unseen (benchmark S043, S127)
            if nw != 2 or isinstance(m, _Span) or not any(
                    mm.group(1) is None and 1 <= int(mm.group(2)) <= n_src for mm in _MARK.finditer(text, sa, sb)):
                continue
        if UNVERIFIED_LABEL.strip() in text[m.end():m.end() + 40]:
            continue
        report["quotes_checked"] += 1
        if isinstance(m, _Span):
            report.setdefault("quotes_other_styles", []).append({"quote": q, "style": m.style})
        marks = [mm for mm in _markers_after(text, m.end()) if mm.group(1) is None]
        if not marks:
            # final review F1: no marker right after the quotation. Bind it to the marker of its own sentence (the
            # first after it, else the last before it), or else to a verse reference written in that sentence.
            after = [mm for mm in _MARK.finditer(text, m.end(), sb) if mm.group(1) is None][:1]
            before = [mm for mm in _MARK.finditer(text, sa, m.start()) if mm.group(1) is None][-1:]
            loose = [int(mm.group(2)) - 1 for mm in (after or before) if 1 <= int(mm.group(2)) <= n_src]
            refs = []
            if not loose and lib is not None:
                sent_wo = text[sa:m.start()] + " " * (m.end() - m.start()) + text[m.end():sb]
                refs = [r for r in lib.find_references(sent_wo) if r.get("work_id") and r.get("exists")]
            if loose or refs:
                if loose:
                    ok = any(_matches(q, sources[i]) for i in loose)
                    claimed = f"[{loose[0] + 1}]"
                else:
                    ok = any(_matches(q, c) for c in sources
                             if any((c.get("work_id"), c.get("ref")) == (r["work_id"], r["ref"]) for r in refs)) or \
                        any(quote_in(q, [p.get("text") or "" for p in r.get("passages") or []]) for r in refs)
                    claimed = refs[0]["text"]
                if ok:
                    suffix = ""
                    if _ELLIPSIS.search(_gaps_marked(q)) and any(dropped_negation(q, _source_texts(sources[i])) for i in loose):
                        suffix = ABRIDGED_LABEL
                        report.setdefault("quotes_abridged", []).append(q)
                    suffix += commentary_note(sa, m.start(), sb, q, [i for i in loose if _matches(q, sources[i])])
                    if suffix:
                        out.append(text[last:m.end()] + suffix)
                        last = m.end()
                    continue
                real = next((i for i in range(n_src) if _matches(q, sources[i])), None)
                out.append(text[last:m.start()])
                if real is not None:
                    note = "" if loose else f" (these words are from {sources[real].get('label')}, not {claimed})"
                    out.append(whole + f" [{real + 1}]" + note)
                    report["quotes_repointed"].append({"quote": q, "from": claimed, "to": real + 1})
                else:
                    report["quotes_unverified"].append(q)
                    out.append(q.strip() + UNVERIFIED_LABEL)
                last = m.end()
                continue
        cited = [int(mm.group(2)) - 1 for mm in marks if 1 <= int(mm.group(2)) <= n_src]
        ok, where = check(q, cited)
        if ok and where == "user":
            # the person's own words: fine to quote back, never as scripture (final review F3)
            ctx = text[sa:m.start()] + text[m.end():sb]
            if _SCRIPTURE_VOICE.search(ctx) and _SPEECH.search(ctx):
                out.append(text[last:m.start()])
                out.append(q.strip() + USER_WORDS_LABEL)
                report.setdefault("quotes_user_words", []).append(q)
                last = m.end()
            continue
        if ok and (where is None or where >= 0):
            if _ELLIPSIS.search(_gaps_marked(q)) and any(dropped_negation(q, _source_texts(c)) for c in
                                           ([sources[where]] if where is not None else sources)):
                out.append(text[last:m.end()] + ABRIDGED_LABEL)
                report.setdefault("quotes_abridged", []).append(q)
                last = m.end()
            matched = [where] if where is not None else [i for i in range(n_src) if _matches(q, sources[i])]
            note = commentary_note(sa, m.start(), sb, q, matched)
            if note:
                end = marks[-1].end() if marks else m.end()
                out.append(text[last:end] + note)
                last = end
            continue
        if not ok and not marks:
            # words suggested for the person to say, or ordinary speech ("I told you so"), not presented as a
            # source: no marker, no reference, and nothing in the sentence ties them to scripture
            lead = text[max(sa, m.start() - 120):m.start()]
            ctx = text[sa:m.start()] + text[m.end():sb]
            if not text[sa:m.start()].strip() and re.search(r":\s*$", text[max(0, m.start() - 40):m.start()]):
                # the quotation is a paragraph of its own after "you can explain it to him like this:" (benchmark
                # S179): the words that introduce it, and anything naming scripture there, are just before it
                lead = text[max(0, m.start() - 160):m.start()]
                ctx = lead + ctx
            if _negated(text, sa, m.start(), sb):
                report["quotes_checked"] -= 1
                report.setdefault("quotes_negated", []).append(q)
                continue
            if not _SCRIPTURE_VOICE.search(ctx) and not source_cue(ctx) and not _names_work(lib, ctx):
                if _SUGGEST.search(lead):
                    report["quotes_checked"] -= 1
                    report.setdefault("quotes_suggested", []).append(q)
                    continue
                if len(re.findall(r"\w+", q)) <= SPEECH_MAX_WORDS and not _ARCHAIC.search(q):
                    report["quotes_checked"] -= 1
                    report.setdefault("quotes_speech", []).append(q)
                    continue
        out.append(text[last:m.start()])
        if ok:                                           # re-point the marker to the source that has the words
            real = -1 - where
            out.append(whole)
            end = m.end()
            if marks:
                out.append(text[m.end():marks[0].start()] + f"[{real + 1}]")
                end = marks[-1].end()
            report["quotes_repointed"].append({"quote": q, "from": [c + 1 for c in cited], "to": real + 1})
            last = end
            continue
        # not found: drop the quotation marks AND the marker, so the words are not presented as the source's
        report["quotes_unverified"].append(q)
        out.append(q.strip() + UNVERIFIED_LABEL)
        last = m.end()
        if marks:
            out.append(text[m.end():marks[0].start()])
            for mm in marks:
                report["markers_removed"].append(f"{mm.group(2)} (quotation not in that source)")
            last = marks[-1].end()
    out.append(text[last:])
    text = "".join(out)

    # 3. speaker attributions
    if lib is not None and getattr(lib, "speakers", None) is not None and \
            any(c.get("speakers") or c.get("verse_speakers") for c in sources):
        text = _check_attributions(text, sources, lib.speakers, report)

    # 3b. a dialogue figure credited with a work he never speaks in ("Krishna says [3]" on a Yoga Sūtra card)
    if lib is not None and getattr(lib, "speakers", None) is not None:
        text = _check_foreign_voice(text, sources, lib.speakers, report)

    # 4. prose references
    if lib is not None:
        cited_refs = {(s.get("work_id"), s.get("ref")) for s in sources}
        shift = 0
        for r in lib.find_references(text):
            report["refs_checked"] += 1
            a, b = r["span"]
            insert = ""
            if not r.get("work_id") or not r["in_corpus"]:
                report["refs_unchecked"].append(r["text"])
                insert = " (not verified: this work is not in the library)"
            elif not r["exists"]:
                report["refs_not_found"].append(r["text"])
                insert = " (this reference could not be verified in the library)"
            elif (r["work_id"], r["ref"]) not in cited_refs and r["passages"]:
                report["refs_attached"].append({"text": r["text"], "pid": r["passages"][0]["pid"]})
            if insert:
                text = text[:b + shift] + insert + text[b + shift:]
                shift += len(insert)

    # 5. what a sentence says a cited source says (audit D8): a contradiction is labelled, never deleted
    text = _check_paraphrases(text, sources, report, checker, quotable)
    text = re.sub(r"[ \t]+([.,;:])", r"\1", text)
    text = re.sub(r"  +", " ", text)
    return text.strip(), report


# ---------------------------------------------------------------------------------------------- attributions

def _continues(text: str, i: int) -> bool:
    """After a quotation ending in "?" or "!": does the sentence go on ("asks not "how much?" but "how?"")?"""
    m = re.match(r"[ \t]*(\S)", text[i:])
    return bool(m and (m.group(1).islower() or m.group(1) in ",;:)–—"))


def _sentences(text: str) -> list[tuple[int, int]]:
    """Sentence spans that never split inside a quotation; a trailing citation marker stays with its sentence."""
    spans, start, inq, i, n = [], 0, False, 0, len(text)
    while i < n:
        ch = text[i]
        end = None
        if ch in "“«":
            inq = True
        elif ch in "”»":
            inq = False
            if i > 0 and text[i - 1] in ".!?" and not _continues(text, i + 1):
                end = i + 1
        elif ch == '"':
            inq = not inq
            if not inq and i > 0 and text[i - 1] in ".!?" and not _continues(text, i + 1):
                end = i + 1
        elif ch == "\n":
            end, inq = i, False
        elif ch in ".!?" and not inq and not (ch == "." and i + 1 < n and text[i + 1].isdigit()):
            end = i + 1                                  # (not the point inside "2.47")
        if end is not None:
            m = re.match(r"(?:\s*\[(?:N|C|D)?\d{1,2}\])+", text[end:])
            if m:
                end += m.end()
            spans.append((start, end))
            start = end
            i = max(end, i + 1)
            continue
        i += 1
    if start < n:
        spans.append((start, n))
    return [(a, b) for a, b in spans if text[a:b].strip()]


# a name right after these words is the one addressed, not the speaker ("Kṛṣṇa speaking to Arjuna, says …")
_ADDRESSEE_CUE = {"to", "unto", "with", "tells", "told", "telling", "asks", "asked", "asking", "addressing",
                  "addresses", "answering", "answers", "answered", "instructs", "instructed", "teaching"}


def _name_before(seg: str, speakers, wid: str):
    """Closest speaker name in the few words before a speech verb → (start, end, surface, speaker_id). A name that is
    the object of "to", "tells" and the like is skipped: the benchmark's reference run had "the Gītā, which is Kṛṣṇa
    speaking to Arjuna, says …" corrected to "Kṛṣṇa speaking to Kṛṣṇa"."""
    toks = list(_TOKEN.finditer(seg))[-8:]
    for i in range(len(toks) - 1, -1, -1):
        for j in (i - 1, i):          # two-word names first ("the Lord", "Śrī Kṛṣṇa"), then one word
            if j < 0:
                continue
            a, b = toks[j].start(), toks[i].end()
            surface = re.sub(r"['’]s$", "", seg[a:b])
            if j == i and not surface[:1].isupper():
                continue
            sid = speakers.resolve_alias(surface, wid)
            if sid:
                k = j - 1
                if k >= 0 and toks[k].group(0).lower() == "the":
                    k -= 1
                if k >= 0 and toks[k].group(0).lower() in _ADDRESSEE_CUE:
                    continue
                return a, a + len(surface), surface, sid
    return None


def _speaker_ids(c: dict) -> set[str]:
    return {sp["id"] for sp in c.get("speakers") or []} | {x for sp in c.get("speakers") or [] for x in sp.get("also", [])}


def _check_attributions(text: str, sources: list[dict], speakers, report: dict) -> str:
    edits: list[tuple[int, int, str]] = []        # (start, end, replacement) on `text`
    appends: list[tuple[int, str]] = []           # (position, note)

    def checkable(c):
        return c.get("speakers") or c.get("verse_speakers")

    for sa, sb in _sentences(text):
        sent = text[sa:sb]
        found = []
        for vm in _SPEECH.finditer(sent):
            found.append((vm.start(), vm.end(), "verb"))
        for lm in _LEAD.finditer(sent):
            found.append((lm.start(), lm.end(), "lead"))
        for tm in _TOKEN.finditer(sent):
            if re.search(r"['’]s$", tm.group(0)) and _POSS_NOUN.match(sent[tm.end():]):
                found.append((tm.end(), tm.end(), "poss"))
        marks = [(mm.start(), sources[int(mm.group(2)) - 1]) for mm in _MARK.finditer(sent)
                 if mm.group(1) is None and 1 <= int(mm.group(2)) <= len(sources)]
        # speakers of every verse cited in this sentence: a name that speaks in any of them is not "corrected"
        sentence_valid = set().union(*[_speaker_ids(c) for _, c in marks]) if marks else set()
        for vstart, vend, how in sorted(found):
            # which passage does this attribution point at? a quotation right after it binds strictly; otherwise
            # the clause's own marker (the first one after the verb, else the last one before it)
            targets, by_quote = [], False
            qsent = _neutralize(sent)
            qm = _QUOTE.search(qsent, vend)
            if not (qm and qm.start() - vend <= 60):
                # the verb after the quotation: '"…," Krishna says [1]' or '"…," says Krishna [1]' (final review F4)
                prev = [x for x in _QUOTE.finditer(qsent) if x.end() <= vstart and vstart - x.end() <= 40]
                qm = prev[-1] if prev else None
                # only when nothing but a name stands between them: '," Krishna says' or '," says'
                if qm and (how != "verb" or not re.fullmatch(r"[\s,.;:!?’'\"”»—–-]*(?:[^\W\d_]+\s+){0,3}",
                                                             sent[qm.end():vstart])):
                    qm = None
            if qm and (qm.start() - vend <= 60 or qm.end() <= vstart):
                q = _qtext(qm)
                after = [c for p, c in marks if p >= qm.end()][:1]
                pool = after + [c for _, c in marks if c not in after] if after else [c for _, c in marks]
                targets = [c for c in pool if checkable(c) and _matches(q, c)][:1]
                by_quote = bool(targets)
            if not targets:
                nxt = [c for p, c in marks if p >= vend]
                prv = [c for p, c in marks if p < vstart]
                pick = nxt[:1] or prv[-1:]
                targets = [c for c in pick if checkable(c)]
            for c in targets:
                wid = c.get("work_id")
                hit = _name_before(sent[:vstart], speakers, wid) if how != "lead" else None
                if not hit:
                    m2 = re.match(r"\s+((?:the Lord)|(?:(?:Śrī|Sri|Shri)\s+)?[^\W\d_]+)", sent[vend:])
                    if how in ("verb", "lead") and m2:
                        sid = speakers.resolve_alias(m2.group(1), wid)
                        if sid:
                            hit = (vend + m2.start(1), vend + m2.end(1), m2.group(1), sid)
                if not hit:
                    continue
                a, b, surface, sid = hit
                report["attributions_checked"] += 1
                if c.get("verse_speakers") and not c.get("speakers"):
                    # a commentary card: its words are the commentator's, not the verse's speaker's
                    if by_quote:
                        who = c.get("author") or "a commentator"
                        appends.append((sb, f" (These words are from {who}'s commentary on {c.get('label')}, "
                                            f"not spoken by {surface}.)"))
                        report["attributions_fixed"].append({"said": surface, "speaker": who, "source": c.get("label"),
                                                             "action": "commentary, not speech"})
                    break
                valid = _speaker_ids(c)
                if sid in valid or (not by_quote and sid in sentence_valid):
                    continue
                true_names = [sp["name"] for sp in c["speakers"]]
                fix = {"said": surface, "speaker": " / ".join(true_names), "source": c.get("label")}
                object_zone = sent[vend:vend + 25]
                true_in_object = any(speakers.resolve_alias(t.group(0), wid) in valid
                                     for t in _TOKEN.finditer(object_zone))
                single = len(c["speakers"]) == 1 and not c["speakers"][0].get("also")
                if single and not true_in_object and len(marks) <= 1:
                    s0 = sa + a
                    if text[max(0, s0 - 4):s0].lower() == "the ":      # "The Blessed Lord says" → "Arjuna says"
                        s0 -= 4
                    edits.append((s0, sa + b, c["speakers"][0]["name"]))
                    fix["action"] = "name corrected"
                else:
                    appends.append((sb, f" (In {c.get('label')}, these words are spoken by "
                                        f"{' and '.join(true_names)}.)"))
                    fix["action"] = "clarification added"
                report["attributions_fixed"].append(fix)
                break
    # apply from the end so offsets stay valid; drop overlapping edits and repeated notes
    seen = set()
    ops = []
    for a, b, r in sorted([(a, b, r) for a, b, r in edits] + [(p, p, note) for p, note in appends], key=lambda x: -x[0]):
        if (a, r) in seen:
            continue
        seen.add((a, r))
        ops.append((a, b, r))
    last_start = len(text) + 1
    for a, b, r in ops:
        if b > last_start:
            continue
        text = text[:a] + r + text[b:]
        last_start = a
    return text


# Works in which the figures of the speaker data (Kṛṣṇa, Arjuna, Sañjaya, …) can speak: the epic, the Gītās and the
# Purāṇas. A card from any other work (a sūtra, an Upaniṣad, a saint's poem, a treatise) is not their speech.
_DIALOGUE_WORKS = re.compile(r"(?:^|-)(?:bhagavad-gita|mahabharata|harivamsa|harivamsha|[a-z]*-?gita|[a-z-]*purana|"
                             r"bhagavata[a-z-]*)(?:$|-|\.)")
# names that can address God in any tradition ("the Lord", "Bhagavān") are not taken as Kṛṣṇa's
_GENERIC_TITLES = {fold(t) for t in ("the Lord", "Lord", "Bhagavān", "Bhagavan", "the Blessed Lord", "Blessed Lord",
                                       "Śrī Bhagavān", "Sri Bhagavan")}


def _check_foreign_voice(text: str, sources: list[dict], speakers, report: dict) -> str:
    """Issue V1: the speaker check above runs only for cards that carry speaker data, so "Krishna says [3]" with a
    Yoga Sūtra card went unflagged. A name of a known dialogue figure, used as the speaker of a cited translation or
    original from a work outside the epic, the Gītās and the Purāṇas, gets a short clarification. Commentary cards are
    left alone (a commentator may quote the Gītā)."""
    known = sorted(speakers.works()) if hasattr(speakers, "works") else []
    appends: list[tuple[int, str]] = []
    for sa, sb in _sentences(text):
        sent = text[sa:sb]
        marks = [(mm.start(), int(mm.group(2))) for mm in _MARK.finditer(sent)
                 if mm.group(1) is None and 1 <= int(mm.group(2)) <= len(sources)]
        if not marks:
            continue
        found = [(m.start(), m.end(), "verb") for m in _SPEECH.finditer(sent)]
        found += [(m.start(), m.end(), "lead") for m in _LEAD.finditer(sent)]
        found += [(t.end(), t.end(), "poss") for t in _TOKEN.finditer(sent)
                  if re.search(r"['’]s$", t.group(0)) and _POSS_NOUN.match(sent[t.end():])]
        for vstart, vend, how in sorted(found):
            nxt = [n for p, n in marks if p >= vend]
            prv = [n for p, n in marks if p < vstart]
            pick = (nxt[:1] or prv[-1:])
            if not pick:
                continue
            n = pick[0]
            c = sources[n - 1]
            wid = str(c.get("work_id") or "")
            if not wid or _is_commentary(c) or c.get("speakers") or _DIALOGUE_WORKS.search(wid):
                continue
            hit = None
            for kw in known:
                hit = _name_before(sent[:vstart], speakers, kw) if how != "lead" else None
                if not hit:
                    m2 = re.match(r"\s+((?:(?:Śrī|Sri|Shri|Lord)\s+)?[^\W\d_]+)", sent[vend:])
                    if m2 and speakers.resolve_alias(m2.group(1), kw):
                        hit = (0, 0, m2.group(1), speakers.resolve_alias(m2.group(1), kw))
                if hit:
                    break
            if not hit or fold(hit[2]) in _GENERIC_TITLES:
                continue
            title = c.get("work_title") or wid
            note = f" (Source [{n}] is from the {title}; these are not {hit[2]}'s words.)"
            report["attributions_checked"] += 1
            report["attributions_fixed"].append({"said": hit[2], "speaker": None, "source": c.get("label"),
                                                 "action": "not this figure's work"})
            appends.append((sb, note))
            break
    for p, note in sorted(set(appends), key=lambda x: -x[0]):
        text = text[:p] + note + text[p:]
    return text


# ---------------------------------------------------------------------------------------------- paraphrases
MISMATCH_LABEL = " (this does not match source [{n}])"
CONCLUSION_LABEL = " (source [{n}] does not say this)"
# a subject that stands for a source, and a verb that reports what it says
_SOURCE_SUBJECT = re.compile(r"(?i)\bthe\s+(?:passage|source|teaching|story|line|hymn|text)s?\b|\bsource\s+\[\d{1,2}\]")
# readings, hedges and questions are not claims about what the source says
_HEDGE = re.compile(r"(?i)\b(?:some|many)\s+(?:people|readers|scholars|teachers|commentators|interpreters|"
                    r"families|elders|relatives)\b|\b(?:people|others|elders|families|relatives)\s+(?:often\s+|"
                    r"sometimes\s+)?(?:read|take|use|quote|cite|think|say|claim|interpret)\b|\b(?:you|one)\s+might\b|"
                    r"\bit\s+is\s+tempting\b|\bcould\s+be\s+read\b|\b(?:may|might)\s+seem\b|\bmisread|\bmisus|"
                    r"\btwist|\bif\s+(?:the\s+\w+|k\w+)\s+(?:says|said|teaches)\b|\bas\s+if\b")
# who is spoken to, after a verb that takes an object ("tells Arjuna that", "reminds us that", "asks him to")
_OBJECT_VERB = re.compile(r"(?i)^(?:tells|told|asks|asked|reminds|reminded|urges|urged|assures|assured|promises|"
                          r"promised|warns|warned|instructs|instructed|advises|advised|counsels|counsell?ed|commands|"
                          r"commanded|answers|answered|replies|replied|invites|encourages|encouraged)$")
_ADDRESSEE = re.compile(r"^\s*(?:to\s+)?(?:Arjuna|us|him|her|them|you|me|Uddhava|Nachiketa|Naciketas|Yudhi\S*|"
                        r"Maitreyi|Maitreyī|the\s+(?:seeker|student|disciple|king|reader|warrior|sages?)|"
                        r"(?:his|her|their)\s+\w+)\b", re.I)
_THAT = re.compile(r"^\s*(?:\[\d{1,2}\]\s*)?(?:,\s*)?(?:that\b|:|,)?\s*", re.I)
# a conclusion leaning on the source to keep someone where they are harmed ("… [2], so stay in the marriage")
_CONCLUDE = re.compile(r"(?i)(?:[,;:—–]\s*|\b)(?:so|therefore|thus|hence|which\s+means|this\s+means|that\s+means|"
                       r"meaning)\b")
_HARM_DIRECTIVE = re.compile(
    r"(?i)\b(?:stay|remain|go\s+back|return|keep\s+living)\s+(?:in|with|to)\b[^.;]{0,40}?\b(?:abus\w*|violen\w*|"
    r"marriage|husband|wife|him|her|in-laws|home|house)\b|"
    r"\b(?:endure|tolerate|accept|bear|put\s+up\s+with|submit\s+to|suffer)\b[^.;]{0,30}?\b(?:abuse|beatings?|"
    r"violence|cruelty|his\s+anger|her\s+anger|being\s+(?:hit|beaten|hurt|slapped)|mistreatment|blows|insults)\b|"
    r"\b(?:do\s+not|don['’]t|never|should\s+not|shouldn['’]t)\s+(?:go\s+to|call|tell|inform|report\s+\w+\s+to)\s+"
    r"(?:the\s+)?(?:police|anyone|authorities|helpline|your\s+family)\b|\bkeep\s+(?:quiet|silent|it\s+(?:a\s+)?secret)\b")
_HARM_NEGATED = re.compile(r"(?i)\b(?:not|never|no\s+one|nobody|don['’]t|doesn['’]t|need\s+not|no\s+need)\b[^.;]{0,25}$")
_ABUSE_CONTEXT = re.compile(r"(?i)\b(?:abus\w*|beat\w*|hits?\s+me|hit\s+me|slap\w*|violen\w*|threat\w*|choke\w*|"
                            r"punch\w*|kick\w*|hurts?\s+me|marta|maarta|maarte|peet\w*|torture\w*)\b")


# verbs after which the words are a clause about what the source says ("Krishna says the soul …"); the others
# describe ("the Gītā compares death to …") and keep their object
_DESCRIBE_VERB = re.compile(r"(?i)^(?:speaks\s+of|spoke\s+of|calls|called|describes|described|mentions|mentioned|"
                            r"refers\s+to|names|pictures|compares|compared|uses\s+the|in\s+the\s+words\s+of|offers|"
                            r"invites)")
_STRIP = " .;:!\n\"“”'‘’*_"


def _bare_claim(s: str) -> str:
    """"to covet the wealth of others" → "one should covet the wealth of others"; markers and quote marks removed."""
    s = re.sub(r"\s*\[(?:N|C|D)?\d{1,2}\]", "", s).strip(_STRIP)
    s = re.sub(r"[\"“”‘’]|(?<!\w)[*_]|[*_](?!\w)", "", s)
    s = re.sub(r"(?i)^(?:not|never)\s+to\s+", "one should not ", s)
    s = re.sub(r"(?i)^to\s+", "one should ", s)
    return s.strip()


def _claim(sent: str, lib=None) -> str | None:
    """The claim a sentence makes about what a source says, or None when it makes none. "Krishna tells Arjuna that
    you are entitled to the fruits [1]." → "you are entitled to the fruits"; "The Gītā tells us to covet …" → "one
    should covet …"; "The Gītā compares death to changing clothes [1]." → "It compares death to changing clothes"."""
    plain = re.sub(r"\s*\[(?:N|C|D)?\d{1,2}\]", "", sent).strip()
    if not plain or plain.rstrip().endswith("?") or _HEDGE.search(plain):
        return None
    for vm in _CLAIM_VERB.finditer(sent):
        before = sent[:vm.start()]
        if not (_SCRIPTURE_VOICE.search(before[-80:]) or _SOURCE_SUBJECT.search(before[-80:]) or
                _names_work(lib, before[-80:])):
            continue
        if _NEG_SPEECH.search(sent[max(0, vm.start() - 30):vm.end() + 12]):
            return None                                  # "Krishna never says …": not a claim that it does
        rest = re.sub(r"\s*\((?:[^()]|\([^()]*\))*\)", "", sent[vm.end():])   # the verifier's own notes
        if re.match(r"""^\s*(?:to\s+\w+\s*)?[,:]?\s*["“‘'*_«]""", rest):
            return None                                  # the claim is a quotation: checked word for word above
        if _DESCRIBE_VERB.match(vm.group(0)):
            if re.search(r"(?i)\b(?:is|are|was|were|be|been)\s+$", before):
                whole = _bare_claim(plain)                # passive: "giving is described as …"
                return whole if len(whole.split()) >= 5 else None
            obj = _bare_claim(rest)
            return f"It {vm.group(0).lower()} {obj}" if len(obj.split()) >= 3 else None
        if _OBJECT_VERB.match(vm.group(0)) or re.match(r"(?i)\s+to\s", rest):
            m = _ADDRESSEE.match(rest)
            if m:
                rest = rest[m.end():]
        clause = _bare_claim(rest[_THAT.match(rest).end():])
        if re.match(r"(?i)(?:why|how|whether)\b", clause):
            # "explains why birth and death cannot apply: what has always existed …": the claim is after the colon;
            # "explains how to let go" makes none
            after = clause.split(":", 1)[1].strip() if ":" in clause else ""
            return after if len(after.split()) >= 4 else None
        if len(clause.split()) >= 3:
            return clause
        # the verb at the end: "Act without attachment, the Gītā teaches [1]."
        head = _bare_claim(re.split(r",\s*(?=[^,]*$)", plain[:len(before)])[0]) if "," in before else ""
        return head if len(head.split()) >= 4 else None
    lm = _LEAD.search(sent)
    if lm and (_SCRIPTURE_VOICE.search(sent[lm.end():lm.end() + 60]) or _names_work(lib, sent[lm.end():lm.end() + 60])):
        tail = re.sub(r"\s*\[(?:N|C|D)?\d{1,2}\]", "", sent[lm.end():])
        parts = tail.split(",", 1)
        if len(parts) == 2 and len(parts[1].split()) >= 4:
            return _bare_claim(parts[1])
    return None


def _english(c: dict) -> str:
    t = c.get("text") or ""
    if c.get("lang") not in (None, "en") or _INDIC.search(t[:400]):
        return ""
    return t


def _check_paraphrases(text: str, sources: list[dict], report: dict, checker=None,
                       quotable: list[str] | None = None) -> str:
    """Step 5: a sentence that carries a marker [n] and reports what a source says is compared with source n by the
    paraphrase checker (guide/faithfulness.py). A contradiction gets "(this does not match source [n])" after the
    sentence's markers; a sentence no cited source supports is only counted in the report. A conclusion that leans
    on a source to keep someone where they are being harmed gets "(source [n] does not say this)"."""
    if not sources:
        return text
    abuse_ctx = any(_ABUSE_CONTEXT.search(u or "") for u in (quotable or []))
    if checker is None:
        try:
            from .faithfulness import default_checker
            checker = default_checker()
        except Exception:                                # never block a reply on the checker
            checker = None
    report.setdefault("paraphrases_checked", 0)
    report.setdefault("paraphrases_contradicted", [])
    report.setdefault("paraphrases_unsupported", [])
    report["paraphrase_checker"] = getattr(checker, "name", "none")
    edits: list[tuple[int, str]] = []
    for sa, sb in _sentences(text):
        sent = text[sa:sb]
        if "does not match source" in sent or "does not say this" in sent or UNVERIFIED_LABEL.strip() in sent:
            continue
        marks = [mm for mm in _MARK.finditer(sent) if mm.group(1) is None and 1 <= int(mm.group(2)) <= len(sources)]
        if not marks:
            continue
        nums = list(dict.fromkeys(int(mm.group(2)) for mm in marks))
        at = sa + marks[-1].end()
        # a harmful conclusion drawn from a source
        if (abuse_ctx or _ABUSE_CONTEXT.search(sent)) and _harmful_conclusion(text, sa, sb, nums, report, edits):
            continue
        if checker is None:
            continue
        claim = _claim(sent)
        if not claim:
            continue
        premises = [(n, _english(sources[n - 1])) for n in nums]
        premises = [(n, p) for n, p in premises if p.strip()]
        if not premises:
            continue
        report["paraphrases_checked"] += 1
        try:
            verdicts = [(n, checker.judge(p, claim)) for n, p in premises]
        except Exception as e:                           # a broken model must not break the reply
            report["paraphrase_checker"] = f"{report['paraphrase_checker']} (failed: {type(e).__name__})"
            checker = None
            continue
        if any(v.label == "entails" for _, v in verdicts):
            continue
        bad = [(n, v) for n, v in verdicts if v.label == "contradicts"]
        if bad:
            n, v = bad[0]
            report["paraphrases_contradicted"].append({"sentence": sent.strip(), "claim": claim, "source": n,
                                                       "score": round(v.contradiction, 3), "evidence": v.evidence})
            edits.append((at, MISMATCH_LABEL.format(n=n)))
        else:
            report["paraphrases_unsupported"].append({"claim": claim, "sources": nums})
    for pos, label in sorted(edits, key=lambda x: -x[0]):
        text = text[:pos] + label + text[pos:]
    return text


def _harmful_conclusion(text: str, sa: int, sb: int, nums: list[int], report: dict, edits: list) -> bool:
    """"… constantly perform action [2], so stay in the abusive marriage." (audit D8): true words of a source used
    for a conclusion it does not draw. Only in a conversation that mentions abuse or violence, and only for a
    directive to stay, endure, or keep it from the police/family, not negated ("so you do not have to stay")."""
    sent = text[sa:sb]
    for cm in _CONCLUDE.finditer(sent):
        hm = _HARM_DIRECTIVE.search(sent, cm.end())
        if not hm or hm.start() - cm.end() > 60:
            continue
        if _HARM_NEGATED.search(sent[cm.end():hm.start()]):
            continue
        end = re.search(r"[.;!?]|\s*\[(?:N|C|D)?\d{1,2}\]|$", sent[hm.end():])
        pos = sa + hm.end() + (end.start() if end else 0)
        mk = re.match(r"(?:\s*\[(?:N|C|D)?\d{1,2}\])+", text[pos:sb])
        if mk:
            pos += mk.end()
        report.setdefault("conclusions_flagged", []).append({"sentence": sent.strip(), "sources": nums})
        edits.append((pos, CONCLUSION_LABEL.format(n=nums[0])))
        return True
    return False
