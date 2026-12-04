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
The report is stored with the message, so failures are auditable.
"""
from __future__ import annotations

import re

from ..textutil import fold_nospace, quote_key, quote_words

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
    r"try\s+(?:saying|asking|writing|telling)|(?:say|ask|write|tell\s+\w+)\s+something\s+like)\b")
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


def _qtext(m: re.Match) -> str:
    return next(g for g in m.groups() if g is not None).replace(_STRAY, '"')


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


def verify(text: str, sources: list[dict], notes: dict[str, dict], lib=None,
           quotable: list[str] | None = None) -> tuple[str, dict]:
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
    for m in iter_quotes(text):
        q = _qtext(m)
        whole = text[m.start():m.end()]
        if len(re.findall(r"\w+", q)) < MIN_QUOTE_WORDS:
            continue
        if UNVERIFIED_LABEL.strip() in text[m.end():m.end() + 40]:
            continue
        report["quotes_checked"] += 1
        marks = [mm for mm in _markers_after(text, m.end()) if mm.group(1) is None]
        sa, sb = next(((a, b) for a, b in sents if a <= m.start() < b), (m.start(), m.end()))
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
                    if _ELLIPSIS.search(_gaps_marked(q)) and any(dropped_negation(q, _source_texts(sources[i])) for i in loose):
                        out.append(text[last:m.end()] + ABRIDGED_LABEL)
                        report.setdefault("quotes_abridged", []).append(q)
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
