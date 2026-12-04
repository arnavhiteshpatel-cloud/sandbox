"""Public-domain English translations of the Bhagavad Gītā, aligned to the corpus' 701-verse refs.

Editions (see docs/ingest/GITA_PD_ENGLISH.md for sources, counts and validation results):

  bhagavad-gita.en.besant             Annie Besant, The Bhagavad-Gita, 4th ed., G. A. Natesan, Madras, 1922
                                       (English Wikisource, proofread transcription)
  bhagavad-gita.en.swarupananda       Swami Swarupananda, Advaita Ashrama, 4th ed. 1926 (1st ed. 1909)
                                       (Internet Archive DLI scan in.ernet.dli.2015.20768, uncorrected OCR; the 1909
                                       first edition, in.ernet.dli.2015.386852, is used only as an alignment witness)
  bhagavad-gita.en.mahadeva-sastri    A. Mahadeva Sastri's rendering of the verses, from "The Bhagavad-Gita with
                                       the commentary of Sri Sankaracharya", 2nd ed., Mysore 1901 (IA OCR)
  bhagavad-gita.cm.en.shankara-mahadeva-sastri
                                       the same book: Sastri's English translation of Śaṅkara's Gītā-bhāṣya
  bhagavad-gita.en.telang             K. T. Telang, SBE vol. 8 (1882) — continuous prose, NOT verse-numbered:
                                       one passage per printed paragraph (ref "<chapter>.p<n>")
  bhagavad-gita.en.judge              W. Q. Judge's recension (1890; 10th ed. 1920) — continuous prose, NOT
                                       verse-numbered: one passage per paragraph (ref "<chapter>.p<n>")

Edwin Arnold's Song Celestial (PG #2388) is already produced as bhagavad-gita.en.arnold by
`ananta.ingest.sacred_vedic` (stanza passages, not verse-aligned) and is deliberately not rewritten here.

Rules followed here (non-negotiable): every character of `text` comes from the printed source as transcribed
(Wikisource) or OCR'd (Internet Archive) or keyed (Project Gutenberg). Only mechanical cleanup is applied:
page headers/footers and running heads removed, end-of-line hyphenation joined, footnote markers removed
(footnotes go to `extra.footnotes`), whitespace normalised. OCR errors are NOT corrected; suspicious tokens are
listed in `extra.quality`. Verse alignment is only claimed where the source prints verse numbers; it is then
checked against the canonical per-chapter counts and against the Sanskrit of `bhagavad-gita.sa.supersite`.

All downloads go through `ananta.ingest.fetch.get` (robots.txt, per-host spacing, raw/ cache), so re-runs are
offline and idempotent. Wikisource is read as `/wiki/<Title>?action=render` (robots.txt disallows `/w/`).
"""
from __future__ import annotations

import gzip
import json
import re
import time
import unicodedata
import urllib.parse
from dataclasses import dataclass, field

import httpx

from ..corpus import Edition, EditionWriter, Passage
from ..paths import corpus_dir
from ..textutil import fold
from .fetch import BlockedError, get

WORK = "bhagavad-gita"
INGESTER = "ananta.ingest.gita_pd_english"
REF_SYSTEM = "chapter.verse (701-verse numbering; ch.13 offset +1 vs 700-verse)"
CANON = [47, 72, 43, 42, 29, 47, 30, 28, 34, 42, 55, 20, 35, 27, 20, 24, 28, 78]   # 701-verse numbering
SANSKRIT_EDITION = "bhagavad-gita.sa.supersite"

IA_INTERVAL = 1.5
WS_INTERVAL = 3.0
PG_INTERVAL = 2.0

DEV_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
ORD = ["FIRST", "SECOND", "THIRD", "FOURTH", "FIFTH", "SIXTH", "SEVENTH", "EIGHTH", "NINTH", "TENTH",
       "ELEVENTH", "TWELFTH", "THIRTEENTH", "FOURTEENTH", "FIFTEENTH", "SIXTEENTH", "SEVENTEENTH", "EIGHTEENTH"]


def alt_refs(ch: int, v: int) -> dict:
    """Same convention as gita_dataset: 701-verse 13.N is 13.(N-1) in the 700-verse vulgate."""
    if ch == 13:
        return {"700-verse": f"13.{v - 1}"} if v >= 2 else {"700-verse": None}
    return {}


def roman(n: int) -> str:
    out = []
    for val, sym in ((10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= val:
            out.append(sym)
            n -= val
    return "".join(out)


# ------------------------------------------------------------------------------------------ fetching

def _get(url: str, min_interval: float, tries: int = 5) -> str:
    """fetch.get with an extra exponential back-off on rate limiting (HTTP 429/5xx). Never retries a block."""
    for k in range(tries):
        try:
            return get(url, min_interval=min_interval)
        except BlockedError:
            raise
        except httpx.HTTPStatusError as ex:
            if ex.response.status_code in (429, 500, 502, 503, 504) and k < tries - 1:
                time.sleep(15 * 2 ** k)
                continue
            raise
        except RuntimeError as ex:   # fetch.get gave up after its own short 429/503 retries
            if "failed to fetch" in str(ex) and k < tries - 1:
                time.sleep(15 * 2 ** k)
                continue
            raise
    raise RuntimeError(f"could not fetch {url}")


def ws_url(title: str) -> str:
    t = re.sub(r"\s+", "_", title.strip())
    t = t.replace("?", "%3F").replace("&", "%26").replace("#", "%23").replace('"', "%22")
    return f"https://en.wikisource.org/wiki/{t}?action=render"


def ia_item(ident: str, fname: str, title_page_must_contain: str, max_year: int = 1929) -> tuple[str, str, dict]:
    """Return (url, text, metadata) of an Internet Archive full-text file, after checking the item's
    publication date (metadata) and that the scanned title page carries the expected imprint year."""
    meta = json.loads(_get(f"https://archive.org/metadata/{ident}", IA_INTERVAL))["metadata"]
    years = [int(y) for y in re.findall(r"\b(1[5-9]\d\d|20\d\d)\b", str(meta.get("date", "")) + " "
                                         + str(meta.get("year", "")))]
    if not years or min(years) > max_year:
        raise ValueError(f"IA item {ident}: publication date {meta.get('date')!r} not before {max_year + 1}")
    url = f"https://archive.org/download/{ident}/{urllib.parse.quote(fname)}"
    text = _get(url, IA_INTERVAL)
    if title_page_must_contain not in re.sub(r"\s+", " ", text[:8000]):
        raise ValueError(f"IA item {ident}: title page does not show {title_page_must_contain!r}")
    return url, text, meta


# ------------------------------------------------------------------------------------------ text helpers

_NONWORD = re.compile(r"[^A-Za-zÀ-ɏḀ-ỿ'’\-]")


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def join_lines(lines: list[str]) -> str:
    """Unwrap a hard-wrapped OCR paragraph: join end-of-line hyphenation ("estab-\\nlished" -> "established")
    when the next line starts with a lower-case letter, otherwise join with a space."""
    out = ""
    for ln in (x.strip() for x in lines):
        if not ln:
            continue
        if not out:
            out = ln
        elif re.search(r"[A-Za-z]-$", out) and re.match(r"[a-z]", ln):
            out = out[:-1] + ln
        elif out.endswith("—") or out.endswith("--"):
            out += ln
        else:
            out += " " + ln
    return re.sub(r"[ \t]+", " ", out).strip()


def norm_words(s: str) -> list[str]:
    return re.findall(r"[a-z]+", fold(s).lower())


@dataclass
class Verse:
    ch: int
    v: int
    text: str
    speaker: str | None = None
    footnotes: list = field(default_factory=list)
    extra: dict = field(default_factory=dict)


# ------------------------------------------------------------------------------------------ vocabulary
# A token list from proofread/keyed texts (Besant on Wikisource, Arnold on PG) used only to *flag* OCR tokens that
# are probably damaged (extra.quality.suspect_tokens). Nothing is ever replaced.

_VOCAB: set[str] = set()


def plain(s: str) -> str:
    """Lower-case ASCII letters only (diacritics dropped): 'Pârtha' -> 'partha'."""
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()


def vocab_add(text: str) -> None:
    _VOCAB.update(re.findall(r"[a-z]+", plain(text)))


def suspect_tokens(text: str) -> list[str]:
    bad = []
    for tok in text.split():
        core = tok.strip(".,;:!?()[]\"'“”‘’—-")
        if not core:
            continue
        if _NONWORD.search(core) and not re.fullmatch(r"[\wÀ-ɏḀ-ỿ'’\-]+", core):
            bad.append(tok)
            continue
        words = re.findall(r"[a-z]+", plain(core))
        if _VOCAB and any(w not in _VOCAB and len(w) > 1 for w in words):
            bad.append(tok)
        elif re.fullmatch(r"[A-Za-z]", core) and core not in ("a", "A", "I", "O"):
            bad.append(tok)
    return bad


def quality(text: str, base: dict | None = None) -> dict:
    q = dict(base or {})
    sus = suspect_tokens(text)
    if sus:
        q["suspect_tokens"] = sus[:40]
    return q


# ================================================================================ Besant, 4th ed. 1922 (Wikisource)

BESANT_INDEX = "Bhagavad-Gita (Besant 4th)"
_SPEAKER_EN = re.compile(r"^(?:The\s+)?[A-Z][\w\s\.âîûÂÎÛ\-]{1,40}\s+said\s*[:;.]?$")


def _besant_chapter(html: str, ch: int) -> tuple[list[Verse], list[str], list[str]]:
    """Return (verses, colophon paragraphs, issues) of one Discourse page (rendered HTML)."""
    from bs4 import BeautifulSoup, NavigableString, Tag

    soup = BeautifulSoup(html, "html.parser")
    for t in soup.select("style, link, script, div.ws-noexport, div.wst-header, div.ws-header, "
                         "span.pagenum-inner"):
        t.decompose()
    notes = {}
    for li in soup.select("ol.references li"):
        rt = li.select_one("span.reference-text")
        if li.get("id") and rt:
            notes[li["id"]] = re.sub(r"\s+", " ", rt.get_text(" ")).strip()
    for ol in soup.select("ol.references, div.mw-references-wrap"):
        ol.decompose()
    # footnote markers -> private-use sentinels (kept out of the verse text, notes go to extra.footnotes)
    for sup in soup.select("sup.reference"):
        a = sup.find("a")
        key = (a.get("href", "") if a else "").lstrip("#")
        sup.replace_with(NavigableString(f"\ue000{key}\ue001"))
    for br in soup.find_all("br"):
        br.replace_with(NavigableString("\n"))
    for pn in soup.select("span.ws-pagenum"):
        pn.replace_with(NavigableString(f"\ue002{pn.get('data-page-number', '')}|{pn.get('data-page-quality', '')}\ue003"))

    verses: list[Verse] = []
    colophon: list[str] = []
    issues: list[str] = []
    cur: dict | None = None          # verse being collected
    pending_sa: list[str] = []       # first half of a long Sanskrit verse (number printed after the second half)
    page, pq = None, None
    pages_seen: list[tuple[str, str]] = []

    def take_pages(s: str) -> str:
        nonlocal page, pq
        for m in re.finditer(r"\ue002([^|\ue003]*)\|([^\ue003]*)\ue003", s):
            page, pq = m.group(1), m.group(2)
            pages_seen.append((page, pq))
        return re.sub(r"\ue002[^\ue003]*\ue003", "", s)

    def flush():
        nonlocal cur
        if cur is None:
            return
        paras = [p for p in cur["en"] if p]
        if not paras:
            issues.append(f"{ch}.{cur['v']}: no English text")
        else:
            fns, out = [], []
            for p in paras:
                def fn(m):
                    key = m.group(1)
                    before = re.sub(r"\ue000[^\ue001]*\ue001", "", p[:m.start()]).rstrip()
                    anchor = re.findall(r"[\w\-âîûÂÎÛ]+[\W]*$", before)
                    fns.append({"after": anchor[0].strip() if anchor else "", "text": notes.get(key, "")})
                    return ""
                out.append(re.sub(r"\ue000([^\ue001]*)\ue001", fn, p))
            text = "\n".join(re.sub(r" +([,.;:!?])", r"\1", re.sub(r"[ \t]+", " ", x)).strip() for x in out)
            # a line break inside a prose sentence (next line starts lower-case) is a transclusion artifact;
            # verse lines of the trishtubh passages (ch. 11) all start with a capital and are kept
            text = re.sub(r"\n(?=[a-z])", " ", text)
            missing = [f for f in fns if not f["text"]]
            if missing:
                issues.append(f"{ch}.{cur['v']}: footnote text not found for {len(missing)} marker(s)")
            verses.append(Verse(ch, cur["v"], text, cur.get("speaker"), fns,
                                {"source_page": cur.get("page"), "wikisource_page_quality": cur.get("pq"),
                                 "printed_number": cur.get("printed")}))
        cur = None

    body = soup.select_one("div.mw-parser-output") or soup
    for el in body.find_all(["div", "p"]):
        if not isinstance(el, Tag):
            continue
        if el.name == "div" and "wst-lang" in (el.get("class") or []) and el.get("lang") == "sa":
            sa = take_pages(el.get_text("\n")).translate(DEV_DIGITS)
            nums = re.findall(r"॥\s*(\d+)\s*॥", sa)
            if re.search(r"इति\s+श्रीमद्भगवद्गीता", sa):
                flush()
                cur = None
                continue
            if not nums:
                pending_sa.append(sa)
                continue
            flush()
            n = int(nums[-1])
            cur = {"v": n, "en": [], "page": page, "pq": pq}
            pending_sa = []
            continue
        if el.name != "p" or el.find_parent("div", class_="wst-lang"):
            continue
        raw = take_pages(el.get_text("")).replace("\u200b", "")
        txt = "\n".join(x for x in (re.sub(r"[ \t\u00a0]+", " ", ln).strip() for ln in raw.split("\n")) if x)
        if not txt:
            continue
        deva = sum(1 for c in txt if "\u0900" <= c <= "\u097f")
        if deva > 0.5 * sum(1 for c in txt if c.isalpha()):
            # a Sanskrit line marked up as an ordinary paragraph (e.g. the first half of 1.28)
            nums = re.findall(r"\u0965\s*(\d+)\s*\u0965", txt.translate(DEV_DIGITS))
            if nums:
                flush()
                cur = {"v": int(nums[-1]), "en": [], "page": page, "pq": pq}
            continue
        if cur is None:
            if verses and re.match(r"^Thus\b|^[A-Z][A-Z \-—.,]+\.?$", txt):
                colophon.append(re.sub(r"\ue000[^\ue001]*\ue001", "", txt))
            continue
        m = re.search(r"\((\d+)\)?\s*$|\((\d+)\s*$|(\d+)\)\s*$", txt)
        fl = el.select_one("span.wst-floatright")
        if fl is not None:
            printed = re.sub(r"\s+", "", fl.get_text(""))
            txt = re.sub(r"\s*" + re.escape(printed) + r"\s*$", "", txt) if printed else txt
            cur["printed"] = printed
        elif m:
            txt = txt[:m.start()].rstrip()
        if _SPEAKER_EN.match(txt) and not cur["en"]:
            cur["speaker"] = txt.rstrip(":;. ")
            continue
        cur["en"].append(txt)
    flush()
    for v in verses:
        p = v.extra.get("printed_number")
        if p is not None and p.strip("()") != str(v.v):
            issues.append(f"{ch}.{v.v}: printed English verse marker {p!r} differs from the Sanskrit verse "
                          f"number {v.v} (Sanskrit number used)")
    return verses, colophon, issues


def parse_besant() -> tuple[dict, list, dict]:
    raw = _get(ws_url(BESANT_INDEX), WS_INTERVAL)   # contents page (also proves the work exists)
    verses, issues, colophons = {}, [], {}
    for ch in range(1, 19):
        html = _get(ws_url(f"{BESANT_INDEX}/Discourse {ch}"), WS_INTERVAL)
        vs, col, iss = _besant_chapter(html, ch)
        issues += iss
        colophons[ch] = col
        for v in vs:
            if (ch, v.v) in verses:
                issues.append(f"{ch}.{v.v}: duplicate verse number")
            verses[(ch, v.v)] = v
    return verses, issues, {"colophons": colophons, "index_html_len": len(raw)}


# ================================================================================ OCR helpers (Internet Archive)

_HEAD_WORDS = re.compile(r"(?i)S[RH]?[IL]?MAD|BHAGAVAD.?G[IÍ]TA|B[IU]AGAVAD|CHAPTER|C[IH]{1,2}APTER|DIS\.|DISCOURSE|"
                         r"SANKHYA|YOGA|KNOWLEDGE|ACTION|RENUNCIATION|MEDITATION|DEVOTION|GUNAS|KSHETRA|SPIRIT|"
                         r"DIVINE|SHRADDHA|LIBERATION|IMPERISHABLE|KINGLY|GLORY|UNIVERSAL|WAY|ARJUNA|GITA")


def is_running_head(line: str) -> bool:
    """Running heads / page numbers of the scanned books, e.g. '48 SRIMAD-BHAGAVAD-GITA [Chap. 2.',
    '45-47 | THE WAY OF KNOWLEDGE 49', '1-3] THIRTEENTH CHAPTER 253', '44 — 4^J SANKHYA-YOGA. 53'."""
    s = line.strip()
    if not s:
        return False
    if re.fullmatch(r"[\W\d]{1,7}|[\divxlcIVXLC\W]{1,8}", s):        # bare page number / roman numeral
        return True
    if re.fullmatch(r"\[?\s*Ch[au]p\.?\s*[IVXLivxl\dUH]{1,5}\.?\s*\]?", s):     # '[Chap. II'
        return True
    if len(s) > 75:
        return False
    letters = [c for c in s if c.isalpha()]
    if not letters:
        return False
    upper = sum(c.isupper() for c in letters) / len(letters)
    if _HEAD_WORDS.search(s) and upper > 0.6 and (re.search(r"\d", s) or re.search(r"[\[\]|]", s)):
        return True
    if _HEAD_WORDS.search(s) and upper > 0.85 and len(s) < 48 and not re.search(r"[.,;:]\s*$", s):
        return True                    # running head split onto its own line ('SHRIMAD-BHAGAVAD-GITA')
    if re.match(r"^[\dSs$lIiOo\-–—,. ]{1,10}\s*[\]|\)}JI1]\s*[A-Z—\-]", s) and upper > 0.7:
        return True
    return False


@dataclass
class Para:
    i: int             # index in the paragraph list
    line: int          # first line number (0-based) in the OCR file
    lines: list[str]

    @property
    def text(self) -> str:
        return " ".join(x.strip() for x in self.lines)


def ocr_paragraphs(text: str, start: int = 0, end: int | None = None, keep=None) -> list[Para]:
    lines = text.split("\n")
    end = len(lines) if end is None else end
    out: list[Para] = []
    buf, first = [], None
    for n in range(start, end):
        ln = lines[n].rstrip()
        if is_running_head(ln) and not (keep and keep(ln)):
            ln = ""                                  # treated as a paragraph break
        if ln.strip():
            if not buf:
                first = n
            buf.append(ln)
        elif buf:
            out.append(Para(len(out), first, buf))
            buf = []
    if buf:
        out.append(Para(len(out), first, buf))
    return out


def n_deva(s: str) -> int:
    return sum(1 for c in s if "ऀ" <= c <= "ॿ")


def n_alpha(s: str) -> int:
    return sum(1 for c in s if c.isalpha())


# --- Sanskrit anchors: recognise which Gītā verse a block of OCR'd Devanagari belongs to ----------------------

_SA_INDEX: dict | None = None


def _sa_key(s: str) -> str:
    s = "".join(c if ("ऀ" <= c <= "ॿ" or c.isspace()) else " " for c in s)
    s = re.sub(r"[।॥०-९]", " ", s)
    return fold(s, keep_spaces=False)


def _grams(k: str, n: int = 3) -> set[str]:
    return {k[i:i + n] for i in range(len(k) - n + 1)}


def sanskrit_index() -> dict:
    """{(ch, v): trigram set} from the corpus' Sanskrit edition (written by gita_dataset)."""
    global _SA_INDEX
    if _SA_INDEX is None:
        p = corpus_dir() / f"{SANSKRIT_EDITION}.jsonl.gz"
        if not p.exists():
            raise FileNotFoundError(f"{p} missing: run ananta.ingest.gita_dataset first")
        idx = {}
        with gzip.open(p, "rt", encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                c, v = map(int, r["ref"].split("."))
                t = re.sub(r"^\s*\S+\s+उवाच|^\s*श्री\s*भगवानुवाच", "", r["text"])   # speaker formula is not distinctive
                idx[(c, v)] = (_grams(_sa_key(t)), r["text"])
        _SA_INDEX = idx
    return _SA_INDEX


ORDER = [(c, v) for c in range(1, 19) for v in range(1, CANON[c - 1] + 1)]
POS = {cv: k for k, cv in enumerate(ORDER)}


def anchor_chain(paras: list[Para], min_c: float = 0.34, top: int = 4) -> dict[int, list[tuple[int, float]]]:
    """Find a monotone chain of (paragraph, verse) anchors: for every paragraph with Devanagari, the verses whose
    trigrams it contains best (containment = |V∩P|/|V|); then the heaviest chain that is increasing in verse order
    and non-decreasing in paragraph order (one paragraph may hold several consecutive verses).
    Returns {paragraph index: [(verse position, score), ...]}."""
    idx = sanskrit_index()
    keys = list(idx)
    cands = []        # (para i, verse pos g, score)
    for p in paras:
        if n_deva(p.text) < 12:
            continue
        g = _grams(_sa_key(p.text))
        if len(g) < 10:
            continue
        scored = []
        for cv in keys:
            vg = idx[cv][0]
            if not vg:
                continue
            c = len(vg & g) / len(vg)
            if c >= min_c:
                scored.append((c, cv))
        scored.sort(reverse=True)
        for c, cv in scored[:top]:
            cands.append((p.i, POS[cv], c))
    cands.sort(key=lambda x: (x[1], x[0]))
    # weighted longest chain: increasing verse position, non-decreasing paragraph
    n = len(cands)
    best = [0.0] * n
    prev = [-1] * n
    import bisect
    # O(n^2) is fine for a few thousand candidates
    for j in range(n):
        ij, gj, sj = cands[j]
        best[j] = sj
        for k in range(j - 1, -1, -1):
            ik, gk, sk = cands[k]
            if gk < gj and ik <= ij and best[k] + sj > best[j]:
                best[j] = best[k] + sj
                prev[j] = k
    if not n:
        return {}
    j = max(range(n), key=lambda x: best[x])
    out: dict[int, list] = {}
    while j >= 0:
        i, g, s = cands[j]
        out.setdefault(i, []).append((g, s))
        j = prev[j]
    for i in out:
        out[i].sort()
    return out


# ================================================================================ Swarupananda (Advaita Ashrama)

_SPEAKER_OCR = re.compile(r"^\W{0,3}((?:The\s+)?(?:Blessed\s+Lord|Lord|Arjuna|San\s?jay\s?a|Dhritar[aá]shtra|Dhritarastra|"
                          r"Bhagavan|Shri\s+Bhagavan|Sri\s+Bhagavan)\s+said)\s*[:;.,]?\s*", re.I)
_COMMENT_START = re.compile(r"^\s*[\[{|(]|^\s*[lL1I]\s+[A-Z]")


def _is_english(p: Para) -> bool:
    t = p.text
    return n_deva(t) == 0 and n_alpha(t) >= 3


def _english_run(paras: list[Para], k: int) -> list[Para]:
    """The translation paragraph at k plus continuation paragraphs split off by a page break."""
    run = [paras[k]]
    while k + 1 < len(paras):
        last = join_lines(run[-1].lines)
        if re.search(r"[.!?”\"')\]]\s*$", last) or last.endswith(":") and len(run) > 1:
            break
        nxt = paras[k + 1]
        if not _is_english(nxt) or _COMMENT_START.match(nxt.text) or _SPEAKER_OCR.match(nxt.text):
            break
        k += 1
        run.append(nxt)
    return run


def swarupananda_units(text: str) -> tuple[dict, list[str]]:
    """Segment one OCR'd Advaita Ashrama Swarupananda edition into verse translations.

    Every verse is printed as: Sanskrit śloka, a roman verse marker ('II. 47.'), a word-for-word gloss
    (Devanagari interleaved with English), the speaker formula, the English rendering, and optional comments in
    [ ]. The English rendering is the first English-only paragraph after the Devanagari of the gloss. The verse it
    belongs to comes from the Sanskrit anchors (anchor_chain); a rendering found in a stretch whose own Sanskrit
    was not recognised is assigned to the missing verse(s) in order, and flagged. Returns
    ({verse position: {...}}, issues)."""
    paras = ocr_paragraphs(text)
    anchors = anchor_chain(paras)
    issues = []
    # verse group current at each paragraph
    cur_of = {}
    cur = None
    for p in paras:
        if p.i in anchors:
            cur = max(g for g, _ in anchors[p.i])
        cur_of[p.i] = cur
    anchored = sorted({g for v in anchors.values() for g, _ in v})
    first_anchor = {}
    for i in sorted(anchors):
        for g, _ in anchors[i]:
            first_anchor.setdefault(g, i)
    # translation candidates: first substantial English paragraph after Devanagari (gloss)
    seen_deva = False
    pge: list[tuple[int, list[Para], str | None]] = []     # (paragraph index, run, speaker)
    k = 0
    pending_speaker = None
    while k < len(paras):
        p = paras[k]
        t = p.text
        if n_deva(t) > 0:
            seen_deva = True
            pending_speaker = None
            k += 1
            continue
        if not seen_deva:
            k += 1
            continue
        m = _SPEAKER_OCR.match(t)
        if m and n_alpha(t[m.end():]) < 3:
            pending_speaker = m.group(1)
            k += 1
            continue
        if n_alpha(t) < 12 or (_COMMENT_START.match(t) and not m):
            k += 1
            continue
        run = _english_run(paras, k)
        pge.append((k, run, pending_speaker))
        pending_speaker = None
        seen_deva = False
        k = run[-1].i + 1
    cands = []
    for k, run, spk in pge:
        body = join_lines([ln for q in run for ln in q.lines])
        m = _SPEAKER_OCR.match(body)
        if m and not spk:
            spk, body = m.group(1), body[m.end():].strip()
        cands.append({"para": k, "line": paras[k].line, "lines": [ln for q in run for ln in q.lines],
                      "text": body, "speaker": spk, "anchor": cur_of.get(k)})
    return cands, issues, paras, anchors


def _norm_for_match(s: str) -> str:
    return " ".join(norm_words(s))


_MARK = re.compile(r"^\W{0,2}([IVXLivxlHnUJ1|]{1,6})\s*[.,\-*;:]+\*?\s*[-—]?\s*([\dIlSsOoiTCJ|](?: ?[\dIlSsOoiTCJ|])?)"
                   r"(?:\s*[-–—.,]\s*([\dIlSsOoiTCJ|]{1,2}))?\s*[.,\-;:]?\W{0,2}$")
_NUMFIX = str.maketrans({"I": "1", "l": "1", "i": "1", "|": "1", "T": "1", "S": "5", "s": "8", "O": "0", "o": "0",
                         "C": "0", "J": "3"})


def _roman_ocr(r: str) -> str:
    r = r.upper().replace("|", "I").replace("1", "I").replace("L", "I").replace("J", "I").replace("H", "II")
    r = r.replace("U", "II")
    return r.replace("N", "II")


def _edit(a: str, b: str) -> int:
    d = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prev, d[0] = d[0], i
        for j, cb in enumerate(b, 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (ca != cb))
    return d[-1]


def _marker(line: str, ch: int):
    """Parse a printed verse marker ('II. 47.', 'XIII. 2-4.') of chapter ch; None if the line is not one."""
    s = line.strip()
    if len(s) > 16:
        return None
    m = _MARK.match(s)
    if not m:
        return None
    r = _roman_ocr(m.group(1))
    if _edit(r, roman(ch)) > (1 if len(roman(ch)) <= 3 else 2):
        return None
    x = m.group(2).replace(" ", "").translate(_NUMFIX)
    y = (m.group(3) or "").translate(_NUMFIX)
    return (int(x) if x.isdigit() else None), (int(y) if y.isdigit() else None)


def _clean_ratio(text: str) -> float:
    toks = text.split()
    if not toks:
        return 0.0
    ok = 0
    for t in toks:
        core = t.strip("()[]“”\"‘’'.,;:!?—-")
        if re.fullmatch(r"[A-Za-z][a-z'’\-]*|[A-Z][A-Za-z'’\-]*", core or "x") and (
                not _VOCAB or all(w in _VOCAB for w in re.findall(r"[a-z]+", plain(core))) or core[:1].isupper()):
            ok += 1
        elif not core and re.fullmatch(r"[—\-–.,;:!?()\[\]“”\"]+", t):
            ok += 1
    return ok / len(toks)


def _chapter_colophons(lines: list[str]) -> dict[int, int]:
    """Line index of each chapter's closing colophon ('The end of the third chapter, designated ...')."""
    out = {}
    words = {w.lower(): i + 1 for i, w in enumerate(ORD)}
    words.update({"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8})
    for i, ln in enumerate(lines):
        s = ln.strip()
        m = re.search(r"(?i)\bend\W+of\W+(?:the\W+)?(?:chapter\W+)?(\w+)(?:\W+chapter)?\W+desig", s) or \
            re.search(r"(?i)^\W*(\w+)\W+chapter\W+desig", s)
        if m and m.group(1).lower() in words:
            c = words[m.group(1).lower()]
            if c not in out and all(v < i for v in out.values()):
                out[c] = i
    return out


CLEAN_MIN = 0.75
_GARBAGE_TOK = re.compile(r"[\^*%$#@|<>{}=+~_\\/\d]|[a-z][A-Z]")


def _run_quality(body: str, nxt: str, after_speaker: bool, first: bool) -> float:
    """How much a candidate looks like the English rendering rather than a fragment of the word-for-word gloss
    or of the bracketed notes: renderings are whole sentences, mostly free of OCR debris, come first after the
    gloss and are followed by a [note] or the next śloka; notes end in ']' or gloss one word ('Grieves — ...')."""
    toks = body.split()
    garbage = sum(1 for t in toks if _GARBAGE_TOK.search(t))
    q = min(10.0, len(toks) / 3)
    q += 15 if re.search(r"[.!?”\"')]\s*$", body) else 0
    q += 10 if (not nxt or _COMMENT_START.match(nxt) or _clean_ratio(nxt) < CLEAN_MIN) else 0
    q += 10 if after_speaker else 0
    q += 8 if first else 0
    sus = len(suspect_tokens(body))
    q -= min(30.0, 60.0 * garbage / max(1, len(toks)) + 80.0 * sus / max(1, len(toks)))
    if "]" in body[-6:] or body.rstrip().endswith("]"):
        q -= 30
    if re.match(r"^\W*[A-Z][\w\-’']*(?:\s+[\w\-’']+){0,3}\s*(?:—|-{1,2}|:)\s", body):
        q -= 25
    return q


def marker_units(text: str) -> tuple[list[dict], list[str]]:
    """Segment an OCR'd Swarupananda edition whose Devanagari did not survive OCR (the 1926 4th edition) into
    verse units, using the printed verse markers ('II. 47.') that follow every śloka. Within a unit the English
    rendering is the first clean paragraph after the word-for-word gloss (gloss lines are full of OCR debris
    where the Devanagari was). Marker numbers that OCR garbled are restored from the sequence and flagged."""
    lines = text.split("\n")
    col = _chapter_colophons(lines)
    issues = []
    if sorted(col) != list(range(1, 19)):
        issues.append(f"chapter colophons found only for {sorted(col)}")
    # chapter 1 starts at the first verse marker that is followed by a speaker formula ('Dhritarashtra said')
    start1 = next(i for i, ln in enumerate(lines) if _MARK.match(ln.strip()) and len(ln.strip()) <= 14
                  and any(re.search(r"\bsaid\b", x) for x in lines[i + 1:i + 6]))
    units = []
    for c in range(1, 19):
        a = start1 if c == 1 else col[c - 1] + 1
        b = col[c]
        marks = []
        for i in range(a, b):
            mk = _marker(lines[i], c)
            if mk:
                marks.append((i, mk[0], mk[1], lines[i].strip()))
        expect = 1
        last = CANON[c - 1] - (1 if c == 13 else 0)      # Swarupananda numbers ch. 13 in the 700-verse way
        if c == 13:
            # the extra opening verse (Arjuna's question) is printed unnumbered: its unit runs from the chapter
            # start to the marker of 'XIII. 1.'
            marks.insert(0, (a, 0, None, "(unnumbered)"))
            expect = 0
        accepted = []
        for k, (i, x, y, s) in enumerate(marks):
            nxt = marks[k + 1][1] if k + 1 < len(marks) else None
            flag, lost = None, []
            if x == expect:
                vs = list(range(x, (y if y and y >= x else x) + 1))
            elif x is not None and expect < x <= expect + 15 and (
                    nxt is None or x < nxt <= x + 3 or (x - expect <= 6 and (nxt is None or nxt > x))):
                lost = list(range(expect, x))          # their markers did not survive OCR
                vs = list(range(x, (y if y and y >= x else x) + 1))
            elif nxt is not None and (nxt == expect + 1 or (x is None and nxt == expect + 1)):
                vs, flag = [expect], f"printed marker {s!r} misread; verse number from the sequence"
            elif x is None and y is not None and y > expect and (nxt is None or nxt == y + 1):
                vs, flag = list(range(expect, y + 1)), f"printed marker {s!r} misread; range from the sequence"
            else:
                continue                                  # not a verse marker (stray OCR line)
            if vs[-1] > last:
                break
            if lost and accepted:
                accepted[-1]["swallowed"] = lost
            elif lost:
                issues.append(f"{c}: no marker for verse(s) {lost}")
            accepted.append({"ch": c, "vs": vs, "start": i, "marker": s, "flag": flag, "swallowed": []})
            expect = vs[-1] + 1
        for k, u in enumerate(accepted):
            u["end"] = accepted[k + 1]["start"] if k + 1 < len(accepted) else b
        if accepted and accepted[0]["start"] > a + 3:
            units.append({"ch": c, "vs": [], "start": a, "end": accepted[0]["start"], "marker": None,
                          "flag": None, "swallowed": []})
        units += accepted
        if expect != last + 1:
            issues.append(f"{c}: markers end at {expect - 1}, expected {last}")
            if accepted and expect <= last:
                accepted[-1]["swallowed"] = accepted[-1]["swallowed"] + list(range(expect, last + 1))
    # English renderings inside each unit: clean English paragraphs that begin with a capitalised word (gloss
    # fragments begin with the debris of a Devanagari word) and follow the gloss
    for u in units:
        paras = ocr_paragraphs(text, u["start"] + 1, u["end"])
        u["runs"] = []
        seen_gloss = True                 # a marker line is always followed by the gloss
        speaker = None
        k = 0
        while k < len(paras):
            p = paras[k]
            t = join_lines(p.lines)
            m = _SPEAKER_OCR.match(t)
            cr = _clean_ratio(t)
            words = len(t.split())
            if m and n_alpha(t[m.end():]) < 3:
                speaker = m.group(1)
                k += 1
                continue
            tok0 = re.sub(r"^[\W_]+", "", t.split()[0]) if t.split() else ""
            cap = bool(re.fullmatch(r"[A-Z][A-Za-z]?[a-z]+[,;:!?.]?|[AIO][,!]?", tok0))
            if (words >= 5 and cr >= CLEAN_MIN and not _COMMENT_START.match(t)
                    and (cap or re.match(r"^\s*[—\-“\"‘']\s*[A-Z]", t))):
                run = _english_run(paras, k)
                lines_ = [ln for q in run for ln in q.lines]
                body = join_lines(lines_)
                m2 = _SPEAKER_OCR.match(body)
                spk = speaker
                if m2:
                    spk, body = m2.group(1), body[m2.end():].strip()
                nxt = paras[run[-1].i + 1].text if run[-1].i + 1 < len(paras) else ""
                q = _run_quality(body, nxt, bool(spk), False)
                # layout: the rendering is set as a solid paragraph; the gloss as separate one-line paragraphs
                mean_lines = sum(len(x.lines) for x in run) / len(run)
                if len(run) >= 3 and mean_lines < 1.6:
                    q -= 20
                elif len(run) <= 2 and any(len(x.lines) >= 2 for x in run):
                    q += 20
                u["runs"].append({"text": body, "lines": lines_, "line": run[0].line, "speaker": spk,
                                  "first": not u["runs"], "quality": q})
                speaker = None
                seen_gloss = False
                k = run[-1].i + 1
                continue
            if len(p.lines) >= 2 and n_alpha(t) >= 30 and n_deva(t) == 0 and not _COMMENT_START.match(t):
                # too damaged for the rules above: a candidate only if the 1909 witness confirms it
                u["runs"].append({"text": join_lines(p.lines), "lines": list(p.lines), "line": p.line,
                                  "speaker": None, "first": False, "quality": 0.0, "weak": True})
            if cr < CLEAN_MIN or n_alpha(t) < 12 or not cap:
                seen_gloss = True          # gloss / Sanskrit debris
            k += 1
    # ch. 13: Swarupananda numbers it in the 700-verse way -> 701-verse refs
    for u in units:
        if u["ch"] == 13:
            u["vs"] = [v + 1 for v in u["vs"]]
            u["swallowed"] = [v + 1 for v in u["swallowed"]]
    return units, issues


def witness_1909(text: str) -> dict[int, list[str]]:
    """English renderings of the 1909 first edition keyed by verse position, using its Sanskrit anchors: the first
    rendering after a recognised śloka belongs to it; further renderings before the next recognised śloka go to
    the unrecognised verses in between, in order."""
    cands, _, paras, anchors = swarupananda_units(text)
    aset = {g for v in anchors.values() for g, _ in v}
    by: dict[int, list] = {}
    for c in cands:
        if c["anchor"] is not None:
            by.setdefault(c["anchor"], []).append(c)
    out: dict[int, list[str]] = {}
    for g, cs in by.items():
        out.setdefault(g, []).append(cs[0]["text"])
        nxt = g + 1
        for c in cs[1:]:
            if nxt in aset or nxt >= len(ORDER):
                break
            out.setdefault(nxt, []).append(c["text"])
            nxt += 1
    return out


def assign_renderings(units: list[dict], w09: dict[int, list[str]]) -> tuple[dict, list[str]]:
    """Choose, chapter by chapter, one 1926 rendering per verse (or one per printed verse group) by dynamic
    programming over two independent kinds of evidence: the printed verse marker of the 1926 unit the rendering
    sits in, and its similarity to the 1909 rendering that the 1909 Sanskrit anchors attribute to the verse."""
    from rapidfuzz import fuzz
    issues = []
    result = {}
    for c in range(1, 19):
        items = []
        for u in units:
            if u["ch"] != c:
                continue
            uvs = set(u["vs"]) | set(u["swallowed"])
            for r in u["runs"]:
                items.append(dict(r, unit_vs=uvs, printed=set(u["vs"]), group=len(u["vs"]) > 1,
                                  marker=u["marker"], marker_flag=u["flag"]))
        N = CANON[c - 1]
        K = len(items)
        norm_items = [_norm_for_match(it["text"]) for it in items]

        def score(v, k):
            it = items[k]
            m = v in it["unit_vs"]
            group = sorted(it["printed"]) if (it["group"] and v in it["printed"]) else [v]
            # a grouped rendering follows the group's last śloka, so the 1909 anchors give it to any of its verses
            ws = [w for g in group for w in w09.get(POS[(c, g)], [])]
            a = max((fuzz.ratio(norm_items[k], _norm_for_match(w)) for w in ws), default=0.0)
            if it.get("weak"):
                sc = 0.6 * a + (20 if m else 0) if a >= 75 else 0
                return sc, m, a
            sc = (50 if m else 0) + (0.6 * a if a >= 60 else 0) + (it["quality"] if m else 0)
            if not m and a < 75:
                sc = 0
            return sc, m, a

        S = [[None] * K for _ in range(N + 1)]
        for v in range(1, N + 1):
            for k in range(K):
                sc, m, a = score(v, k)
                S[v][k] = (sc, m, a) if sc >= 40 else None
        NEG = float("-inf")
        F = [[NEG] * (K + 1) for _ in range(N + 1)]      # F[v][k+1]: last used item k; F[v][0]: none used
        B = [[None] * (K + 1) for _ in range(N + 1)]
        F[0][0] = 0.0
        for v in range(1, N + 1):
            prev = F[v - 1]
            best_before, arg_before = NEG, None
            for j in range(K + 1):
                # skip verse v
                if prev[j] > F[v][j]:
                    F[v][j], B[v][j] = prev[j], ("skip", j)
                if j >= 1 and S[v][j - 1] is not None:
                    sc = S[v][j - 1][0]
                    if best_before > NEG and best_before + sc > F[v][j]:
                        F[v][j], B[v][j] = best_before + sc, ("new", arg_before)
                    it = items[j - 1]
                    # only a printed verse group ('I. 21. 22.') shares one rendering between verses
                    share_ok = it["group"] and (v - 1) in it["printed"] and v in it["printed"]
                    if share_ok and prev[j] > NEG and prev[j] + sc > F[v][j]:
                        F[v][j], B[v][j] = prev[j] + sc, ("share", j)
                if prev[j] > best_before:
                    best_before, arg_before = prev[j], j
        j = max(range(K + 1), key=lambda x: F[N][x])
        assign = {}
        for v in range(N, 0, -1):
            how, pj = B[v][j]
            if how in ("new", "share"):
                assign[v] = (j - 1, how)
            j = pj
        groups: dict[int, list[int]] = {}
        for v, (k, how) in sorted(assign.items()):
            groups.setdefault(k, []).append(v)
        # Swarupananda often prints several ślokas, each with its gloss, and then one joint rendering after the
        # last of them (e.g. VI. 20-23). Verses left without a rendering, when no plausible rendering stands
        # between the previous verse's rendering and the next one's, are taken as covered by the next rendering.
        inferred: dict[int, list[int]] = {}
        v = 1
        while v <= N:
            if v in assign:
                v += 1
                continue
            m1 = v
            while v <= N and v not in assign:
                v += 1
            m2 = v - 1
            if v > N:
                break
            kw = assign[v][0]
            kp = assign[m1 - 1][0] if m1 > 1 else -1
            between = [items[k] for k in range(kp + 1, kw)
                       if not items[k].get("weak") and items[k]["quality"] >= 20]
            # ...unless the 1909 edition gives one of them a rendering of its own (different from the joint one)
            own = [x for x in range(m1, m2 + 1)
                   if any(fuzz.ratio(norm_items[kw], _norm_for_match(w)) < 60 for w in w09.get(POS[(c, x)], []))]
            if not between and not own and groups.get(kw, [None])[0] == v:
                groups[kw] = list(range(m1, m2 + 1)) + groups[kw]
                inferred[kw] = list(range(m1, m2 + 1))
        for k, vs in groups.items():
            it = items[k]
            first_real = next(x for x in vs if x not in inferred.get(k, []))
            sc, m, a = S[first_real][k]
            result[(c, vs[0])] = {"text": it["text"], "lines": it["lines"], "speaker": it["speaker"],
                                  "covers": vs, "marker_match": bool(m), "witness_1909": round(a, 1),
                                  "marker": it["marker"], "marker_flag": it["marker_flag"], "line": it["line"],
                                  "weak": bool(it.get("weak")), "printed": sorted(it["printed"]),
                                  "covers_inferred": inferred.get(k, [])}
        covered = {v for vs in groups.values() for v in vs}
        miss = [v for v in range(1, N + 1) if v not in covered]
        if miss:
            issues.append(f"{c}: no rendering assigned for verse(s) {miss}")
    return result, issues


# ================================================================================ Mahadeva Sastri 1901 (IA OCR)

SASTRI_ITEM = "bhagavadgitawith00maharich"
SASTRI_FILE = "bhagavadgitawith00maharich_djvu.txt"
_FN_START = re.compile(r"^\s*(?:\*|t|f|\+|;|§|\|\|?|‡|†|11|\^|1\[|\$)\s{1,4}[\"'‘“(A-Za-z0-9]")
_FN_INLINE = re.compile(r"(?<!\S)(?:\*+|[†‡§¶■]|\|\|?|'■'|‘■’|f|t|\^)(?!\S)|(?<=[A-Za-z.,;:!?)\]'’”])(?:\*+|[†‡§■]|\|\|)")
_SASTRI_SPEAKER = re.compile(r"^\W{0,2}(?:The\s+)?(?:Blessed\s+Lord|Lord|Arjuna|Sa[mn]jaya|Dhritar[aā]sh[tf]ra)\s+said\s*[:;.]?\s*$")
_DIGITS = {"I": "1", "l": "1", "i": "1", "|": "1", "O": "0", "o": "0", "g": "9", "Q": "9", "B": "8", "b": "6",
           "S": "58", "s": "85", "J": "3", "T": "7", "z": "2", "Z": "2"}
_SASTRI_NUM = re.compile(r"^\s*([0-9IlisSOogQBbJTzZ|]{1,2})(?:\s*[-–—]\s*([0-9IlisSOogQBbJTzZ|]{1,2}))?\s*([.,:]?)\s+"
                         r"(\S.{8,})")


def _num_values(tok: str) -> list[int]:
    """All readings of an OCR'd verse number ('S' may be 5 or 8, 'g' is 9, 'I' is 1 ...)."""
    opts = [""]
    for ch in tok:
        alts = ch if ch.isdigit() else _DIGITS.get(ch, "")
        if not alts:
            return []
        opts = [o + a for o in opts for a in alts]
    return sorted({int(o) for o in opts if o and o[0] != "0"})


_STOP = set("that this with from have which what shall thou thee thine they them their there these those then than "
            "when where unto upon into will were been being also even such other only very more most like doth hath "
            "your yours whom whose itself himself myself thyself said says each every some none neither either "
            "know".split())


def content_keys(t: str) -> set[str]:
    """Crude content-word keys (first five letters of words of four or more letters) used to cross-check the
    verse attribution of one translation against another (never to alter text)."""
    return {w[:5] for w in re.findall(r"[a-z]+", plain(t)) if len(w) >= 4 and w not in _STOP}


def overlap(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


def _strip_footnotes(lines: list[str]) -> tuple[list[str], list[tuple[int, str]]]:
    """Blank the footnote blocks at the foot of each printed page (from a paragraph that starts with a
    footnote mark down to the next running head) and return (lines, [(line, footnote text)])."""
    out = list(lines)
    notes = []
    n = len(lines)
    i = 0
    while i < n:
        ln = lines[i]
        if ln.strip() and (i == 0 or not lines[i - 1].strip()) and _FN_START.match(ln):
            j = i
            while j < n and j - i < 45 and not is_running_head(lines[j]) and not (
                    j > i and not lines[j - 1].strip() and _SASTRI_NUM.match(lines[j]) and "." in lines[j][:8]):
                j += 1
            if j < n and j - i < 45:
                end = j
            else:                                   # no running head found: drop this paragraph only
                end = i
                while end < n and lines[end].strip():
                    end += 1
            notes.append((i, join_lines(lines[i:end])))
            for k in range(i, end):
                out[k] = ""
            i = end
            continue
        i += 1
    return out, notes


def _clean_inline(t: str) -> str:
    t = _FN_INLINE.sub("", t)
    return re.sub(r"[ \t]+", " ", re.sub(r"\s+([,.;:!?])", r"\1", t)).strip()


def parse_sastri(text: str, besant: dict) -> tuple[dict, dict, list[str], dict]:
    """Split the 1901 Sastri volume into verse renderings and Śaṅkara commentary per verse.

    Verses are paragraphs that begin with the printed verse number ('15. That wise man ...', '13-14. He who
    ...'). OCR'd numbers are read with their plausible alternatives; a candidate is accepted when it continues
    the chapter's sequence, and a jump in the sequence is only accepted when the paragraph's content words
    agree with Besant's rendering of that verse (a cross-check, never a source of text).
    Returns ({(ch, v): Verse}, {(ch, v): commentary dict}, issues, stats)."""
    lines = text.split("\n")
    heads = []
    for i, ln in enumerate(lines):
        m = re.match(r"^\s*(" + "|".join(ORD) + r")\s+DISCOURSE\.?\s*$", ln.strip())
        if m and i > 900:
            heads.append((ORD.index(m.group(1)) + 1, i))
    issues = []
    if [c for c, _ in heads] != list(range(1, 19)):
        issues.append(f"discourse headings found: {[c for c, _ in heads]}")
    end_all = next((i for i, ln in enumerate(lines) if re.match(r"^\s*INDEX\b", ln) and i > heads[-1][1]), len(lines))
    clean, notes = _strip_footnotes(lines)
    verses, comm = {}, {}
    stats = {"footnote_blocks_removed": len(notes)}
    for idx, (c, a) in enumerate(heads):
        b = heads[idx + 1][1] if idx + 1 < len(heads) else end_all
        paras = ocr_paragraphs("\n".join(clean), a + 1, b)
        last = CANON[c - 1] - (1 if c == 13 else 0)     # Śaṅkara's text has no Arjuna question at 13.1
        off = 1 if c == 13 else 0
        expect = 1
        acc = []          # (para index, first, last)
        speakers = {}
        cands = []        # (para index, readings of first number, readings of second, sure, body)
        for p in paras:
            if len(p.lines) > 1 and _SASTRI_SPEAKER.match(p.lines[0]):
                speakers[p.i] = p.lines[0].strip()
                p.lines = p.lines[1:]
                p.line += 1
            m = _SASTRI_NUM.match(p.lines[0])
            if not m:
                continue
            if not m.group(3) and not re.match(r"[A-Z(\"'‘“]", m.group(4)):
                continue
            # without the printed full stop only digits are trusted ('7  My heart'; not 'I  ask')
            sure = bool(m.group(3)) or m.group(1).isdigit()
            cands.append((p.i, _num_values(m.group(1)), _num_values(m.group(2)) if m.group(2) else [], sure,
                          join_lines([m.group(4)] + p.lines[1:])))
        for k, (pi, xs, ys, sure, body) in enumerate(cands):
            nxt_vals = set(cands[k + 1][1]) if k + 1 < len(cands) else set()
            choice = None
            for x in xs:
                if not (expect <= x <= min(last, expect + 6)):
                    continue
                y = next((y for y in ys if x < y <= min(last, x + 4)), x)
                if x == expect and sure:
                    choice = (x, y)
                    break
                kv = content_keys(body)
                own = overlap(kv, content_keys(" ".join(besant[(c, v + off)].text for v in range(x, y + 1)
                                                         if (c, v + off) in besant)))
                prev = overlap(kv, content_keys(besant[(c, expect + off)].text)) if (c, expect + off) in besant else 0
                confirmed = sure and bool(nxt_vals & {y + 1, y + 2})      # the next number continues from here
                if (own >= 0.3 and (own >= prev or x == expect)) or (confirmed and own >= prev):
                    choice = (x, y)
                    break
            if choice:
                acc.append((pi, choice[0], choice[1]))
                expect = choice[1] + 1
        got = {v for _, x, y in acc for v in range(x, y + 1)}
        miss = [v for v in range(1, last + 1) if v not in got]
        if miss:
            issues.append(f"{c}: no verse paragraph found for (Sastri numbering) {miss}")
        intro_next = []
        for k, (pi, x, y) in enumerate(acc):
            nxt = acc[k + 1][0] if k + 1 < len(acc) else len(paras)
            p = paras[pi]
            m = _SASTRI_NUM.match(p.lines[0])
            vlines = [m.group(4)] + p.lines[1:]
            j = pi + 1
            # a verse cut by a page break continues in the next paragraph (lower-case start)
            while j < nxt and not re.search(r"[.?!'\"”’)]\s*$", join_lines(vlines)) and \
                    re.match(r"^\s*[a-z]", paras[j].lines[0]):
                vlines += paras[j].lines
                j += 1
            vtext = _clean_inline(join_lines(vlines))
            ref_v = x + off
            covers = list(range(x + off, y + off + 1))
            spk = speakers.get(pi)
            if spk is None and intro_next and _SASTRI_SPEAKER.match(intro_next[-1]):
                spk = intro_next.pop()
            verses[(c, ref_v)] = Verse(c, ref_v, vtext, speaker=spk, extra={
                "source_line": p.line + 1, "printed_number": m.group(1) + (f"-{m.group(2)}" if m.group(2) else ""),
                **({"covers": covers} if len(covers) > 1 else {})})
            body, heads_ = [], []
            for q in paras[j:nxt]:
                t = _clean_inline(join_lines(q.lines))
                if not t:
                    continue
                if len(t.split()) <= 8 and re.match(r"^[A-Z][^.]*\.?$", t) and not re.search(r"[:;,]", t) \
                        and sum(w[:1].isupper() for w in t.split()) >= len(t.split()) / 2:
                    heads_.append(t)            # section heading ('The Real and the Unreal.')
                    continue
                body.append(t)
            # Śaṅkara's introductory remark to the next verse is printed just before it
            intro = []
            if k + 1 < len(acc):
                while body and len(body[-1]) <= 400 and (re.search(r"(:|:—|—|-|,|\bthus|\bfollows?|Listen\.)\s*$",
                                                                    body[-1]) or body[-1].startswith("(")):
                    intro.insert(0, body.pop())
                    if len(intro) >= 2:
                        break
            text_c = "\n\n".join(intro_next + body)
            if text_c:
                comm[(c, ref_v)] = {"text": text_c, "covers": covers, "headings": heads_,
                                    "introduction_paragraphs": len(intro_next), "source_line": p.line + 1}
            intro_next = intro
    return verses, comm, issues, stats


# ================================================================================ Telang 1882 / Judge 1920 (IA OCR)
# Continuous prose without verse numbers: one passage per printed paragraph, ref "<chapter>.p<n>".

TELANG_ITEM, TELANG_FILE = "bhagavadgtwi00tela", "bhagavadgtwi00tela_djvu.txt"
JUDGE_ITEM, JUDGE_FILE = "bhagavadgitabook00judg", "bhagavadgitabook00judg_djvu.txt"
_PROSE_FN_MARK = re.compile(r"^\s*(?:\*|\^|\d{1,2}|[\"'‘’“”]|§|†|‡|♦|•|\|\|?|\\)\s{0,3}[A-Z]")
_STRONG_FN_MARK = re.compile(r"^\s*(?:\*|♦|•|†|‡|§)\s{0,3}[A-Z]")
_PROSE_SPEAKER = re.compile(r"^\W{0,2}((?:The\s+)?[A-Za-z/;^\-]{3,16}(?:\s+[A-Za-z/;^\-]{3,16})?)\s+said\s*[:;.]?\s*$"
                            r"|^\W{0,2}([A-Z]{4,16}(?:\s+[A-Z]{3,10})?)\s*[:;.]\s*$")
_TELANG_HEAD = re.compile(r"C\S{3,6}\s+([IVXLT]{1,6})\s*[,.]\s*([\dIlSsOo ]{1,4})\.")


def _collapse(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def _median(xs: list[int]) -> float:
    xs = sorted(xs)
    return float(xs[len(xs) // 2]) if xs else 0.0


def prose_paragraphs(lines: list[str], a: int, b: int, page_head=None) -> tuple[list[dict], dict]:
    """Paragraphs of a run of OCR lines with running heads, page numbers and page-foot footnotes removed.

    Footnotes are recognised by their smaller type (OCR lines markedly longer than the body text) or by a
    leading note mark at the page foot; they are kept apart in `footnotes`. Paragraphs cut by a page break are
    re-joined (the piece before the break does not end a sentence, or its last line is full width)."""
    seg = lines[a:b]
    body_lens = [len(_collapse(x)) for x in seg if len(_collapse(x)) > 25 and not is_running_head(x)]
    med = _median(body_lens)
    raw, buf, heads = [], [], []
    for n, ln in enumerate(seg, start=a):
        spaced_head = re.sub(r"[\s\-.,]", "", ln).upper() in ("BHAGAVADGITA", "BHAGAVADGITA:")
        if spaced_head or is_running_head(ln) or (page_head and page_head.search(ln) and len(_collapse(ln)) < 40):
            if page_head:
                m = page_head.search(ln)
                if m:
                    heads.append((n, _collapse(m.group(0))))
            if buf:
                raw.append(buf)
                buf = []
            raw.append([(n, None)])                    # page break marker
            continue
        if ln.strip():
            buf.append((n, ln))
        elif buf:
            raw.append(buf)
            buf = []
    if buf:
        raw.append(buf)
    paras, notes = [], []
    in_notes = False
    for p in raw:
        if p[0][1] is None:
            in_notes = False
            paras.append(None)
            continue
        texts = [x for _, x in p]
        lens = [len(_collapse(x)) for x in texts]
        long_type = (len(texts) >= 2 and _median(lens) >= 1.16 * med) or (len(texts) == 1 and lens[0] >= 1.25 * med)
        marked = bool(_PROSE_FN_MARK.match(texts[0])) and (max(lens) >= 1.08 * med or len(texts) == 1)
        if in_notes and not long_type and not marked and len(texts) >= 2 and _median(lens) <= 1.08 * med:
            in_notes = False                      # body type again: a page whose running head was not OCR'd
        if in_notes or long_type or (marked and paras and paras[-1] is not None) or (
                _STRONG_FN_MARK.match(texts[0]) and len(texts) <= 4):
            in_notes = True                       # the rest of the page is footnotes
            notes.append({"line": p[0][0] + 1, "text": join_lines(texts), "after": len(paras)})
            continue
        paras.append({"line": p[0][0] + 1, "lines": texts, "end_len": lens[-1]})
    # re-join paragraphs split by page breaks (None) and by double-spaced OCR pages
    out = []
    cont = False
    for p in paras:
        if p is None:
            cont = bool(out) and (not re.search(r"[.?!:;\"'”’)\]]\s*$", join_lines(out[-1]["lines"]))
                                  or out[-1]["end_len"] >= 0.85 * med)
            continue
        first = p["lines"][0]
        starts_lower = bool(re.match(r"^\s*[a-z]", first))
        double_spaced = out and out[-1]["end_len"] >= 0.82 * med and (len(out[-1]["lines"]) == 1 or len(p["lines"]) == 1)
        if out and (starts_lower or cont or double_spaced) \
                and not _PROSE_SPEAKER.match(first) and not _PROSE_SPEAKER.match(out[-1]["lines"][-1]):
            out[-1]["lines"] += p["lines"]
            out[-1]["end_len"] = p["end_len"]
        else:
            out.append(dict(p))
        cont = False
    # footnotes belong to the paragraph that was being read when they were printed
    idx_map = []
    k = -1
    for p in paras:
        if p is not None:
            k += 1
        idx_map.append(k)
    for p in out:
        p["footnotes"] = []
    line_to_out = []
    for i, p in enumerate(out):
        line_to_out.append(p["line"])
    for nt in notes:
        tgt = max((i for i, ln0 in enumerate(line_to_out) if ln0 <= nt["line"]), default=None)
        if tgt is not None:
            out[tgt]["footnotes"].append(nt["text"])
    for p in out:
        p["page_heads"] = [h for n, h in heads if p["line"] - 1 <= n]
    # page heads crossed by each paragraph (Telang's heads name the verse that opens the page)
    for i, p in enumerate(out):
        nxt = out[i + 1]["line"] if i + 1 < len(out) else b + 1
        p["page_heads"] = [h for n, h in heads if p["line"] - 1 <= n < nxt - 1]
    return out, {"body_line_median": med, "footnote_paragraphs": len(notes)}


def _prose_units(paras: list[dict]) -> list[dict]:
    """Attach speaker lines ('Sañjaya said:', 'ARJUNA:') to the paragraph that follows and clean each one."""
    units, speaker = [], None
    for p in paras:
        lines = list(p["lines"])
        if _PROSE_SPEAKER.match(lines[0]) and len(lines) >= 1:
            speaker = _collapse(lines[0]).rstrip(":;. ")
            lines = lines[1:]
            if not lines:
                continue
        text = join_lines(lines)
        text = re.sub(r"(?<=[A-Za-z.,;:!?)'’”])(?:\*+|\^|[†‡§])(?=[\s.,;:!?'’”]|$)", "", text)
        text = re.sub(r"(?<!\S)(?:\*+|\^|[†‡§■]|\\)(?!\S)", "", text)
        text = re.sub(r"[ \t]+", " ", text).strip()
        if not text:
            continue
        units.append({"text": text, "speaker": speaker, "line": p["line"], "footnotes": p["footnotes"],
                      "page_heads": p.get("page_heads", [])})
        speaker = None
    return units


def parse_telang(text: str) -> tuple[dict, list[str], dict]:
    lines = text.split("\n")
    heads = [i for i, ln in enumerate(lines) if re.match(r"^\s*Chapter\s+[IVXLT]{1,6}\s*[.\\]?\s*$", ln)]
    heads = [i for i in heads if i > 1500]
    gita_end = next(i for i, ln in enumerate(lines) if i > heads[0] and re.match(r"^\s*SANATSUGATIYA", ln))
    heads = [i for i in heads if i < gita_end]
    issues = [] if len(heads) == 18 else [f"found {len(heads)} chapter headings"]
    out, stats = {}, {}
    for c, a in enumerate(heads, start=1):
        b = heads[c] if c < len(heads) else gita_end
        paras, st = prose_paragraphs(lines, a + 1, b, page_head=_TELANG_HEAD)
        out[c] = _prose_units(paras)
        stats[c] = st
    return out, issues, stats


def parse_judge(text: str) -> tuple[dict, list[str], dict]:
    lines = text.split("\n")
    heads = [i for i, ln in enumerate(lines) if re.match(r"^\s*CHAPTER\s+[IVXL]{1,6}\.\s*$", ln) and i > 400]
    issues = [] if len(heads) == 18 else [f"found {len(heads)} chapter headings"]
    last_col = max(i for i, ln in enumerate(lines) if re.search(r"stands\s+the\s+Eighteenth\s+Chapter", ln))
    gita_end = last_col + 1
    while gita_end < len(lines) and (not lines[gita_end].strip() or lines[gita_end].strip().isupper()
                                     or lines[gita_end].strip().startswith(("“", "\""))):
        gita_end += 1
        if gita_end - last_col > 6:
            break
    out, stats = {}, {}
    for c, a in enumerate(heads, start=1):
        b = heads[c] if c < len(heads) else gita_end
        paras, st = prose_paragraphs(lines, a + 1, b)
        units = _prose_units(paras)
        first = next((k for k, u in enumerate(units) if u["speaker"]), 0)
        title = " ".join(u["text"] for u in units[:first])
        units = units[first:]
        for u in units:
            u["chapter_title"] = title
        if units and re.match(r"^[A-Z]{2,}\b", units[0]["text"]):
            units[0]["drop_cap_lost"] = True
        # the closing formula 'Thus in the Upanishads ... stands the First Chapter, by name — ...' is a colophon
        for u in units:
            if re.match(r"^Thus\s+in\s+the\s+Upanishad", u["text"]):
                u["colophon"] = True
        # the chapter title in capitals that follows the colophon belongs to it
        for k in range(len(units) - 1):
            if units[k].get("colophon") and units[k + 1]["text"].upper() == units[k + 1]["text"]:
                units[k]["text"] += "\n" + units[k + 1]["text"]
                units[k + 1]["drop"] = True
        out[c] = [u for u in units if not u.get("drop")]
        stats[c] = st
    return out, issues, stats


# ================================================================================ validation

# Spot checks: for each ref, a phrase of the Sanskrit (must be found in bhagavad-gita.sa.supersite at that ref,
# folded) and words an English rendering of that śloka must contain (regex on diacritic-free lower case).
SPOT_CHECKS = [
    ("1.1", "dharmakṣetre kurukṣetre", [r"kuru"]),
    ("2.1", "kṛpayāviṣṭam", [r"pity|compassion"]),
    ("2.20", "na jāyate mriyate", [r"born", r"die|slain|kill"]),
    ("2.47", "karmaṇy evādhikāras te", [r"fruit"]),
    ("3.35", "śreyān svadharmo", [r"own", r"duty|dharma|law"]),
    ("4.7", "yadā yadā hi dharmasya", [r"decay|declin|languish|decrease", r"righteous|dharma|religion|virtue"]),
    ("5.18", "vidyāvinayasampanne", [r"dog", r"elephant|cow"]),
    ("6.5", "uddhared ātmanātmānaṃ", [r"self", r"raise|lift|elevate|uplift"]),
    ("7.19", "bahūnāṃ janmanām ante", [r"births", r"vasudeva"]),
    ("9.22", "ananyāś cintayanto", [r"worship|meditat", r"yoga|secur|welfare|gain|keep|preserv|safety|bring"]),
    ("10.20", "aham ātmā guḍākeśa", [r"self", r"heart"]),
    ("11.32", "kālo 'smi lokakṣayakṛt", [r"time|death"]),
    ("12.13", "adveṣṭā sarvabhūtānāṃ", [r"hat(e|red|eth|es)|ill-will|ill will|malice"]),
    ("13.1", "prakṛtiṃ puruṣaṃ caiva", [r"prakriti|matter|nature", r"purusha|spirit"]),
    ("13.2", "idaṃ śarīraṃ kaunteya", [r"body", r"kshetra|field"]),
    ("14.5", "sattvaṃ rajas tama iti", [r"sattva|sattwa|goodness|harmony|purity", r"rajas|passion|motion|activity"]),
    ("15.7", "mamaivāṃśo jīvaloke", [r"portion|part|fragment|ray"]),
    ("16.21", "trividhaṃ narakasyedaṃ", [r"gate|door", r"hell"]),
    ("17.3", "sattvānurūpā sarvasya", [r"faith|shraddha|sraddha"]),
    ("18.66", "sarvadharmān parityajya", [r"refuge|shelter"]),
    ("18.78", "yatra yogeśvaraḥ", [r"yoga", r"partha|archer|bow"]),
]


def spot_check(passages: dict[str, str]) -> tuple[int, int, list[str]]:
    """passages: ref -> English text (for grouped renderings every covered ref maps to the group's text)."""
    sa = {}
    p = corpus_dir() / f"{SANSKRIT_EDITION}.jsonl.gz"
    with gzip.open(p, "rt", encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            sa[r["ref"]] = fold(r["text"], keep_spaces=False)
    ok, n, notes = 0, 0, []
    for ref, sa_key, en_res in SPOT_CHECKS:
        if fold(sa_key, keep_spaces=False) not in sa.get(ref, ""):
            notes.append(f"{ref}: Sanskrit check phrase not at this ref in {SANSKRIT_EDITION}")
            continue
        n += 1
        t = plain(passages.get(ref, ""))
        if not t:
            notes.append(f"{ref}: no passage")
            continue
        miss = [r for r in en_res if not re.search(r, t)]
        if miss:
            notes.append(f"{ref}: expected /{'/, /'.join(miss)}/ not found")
        else:
            ok += 1
    return ok, n, notes


def chapter_counts(refs) -> dict[int, int]:
    out = {c: 0 for c in range(1, 19)}
    for c, v in refs:
        out[c] += 1
    return out


def counts_note(cov: dict[int, int]) -> str:
    bad = [f"ch.{c}: {cov[c]}/{CANON[c - 1]}" for c in range(1, 19) if cov[c] != CANON[c - 1]]
    return "per-chapter verse coverage equals the canonical counts" if not bad else \
        "per-chapter coverage differs from the canonical 701-verse counts: " + "; ".join(bad)


# ================================================================================ edition builders

def _verse_passage(c: int, v: int, text: str, covers: list[int] | None, extra: dict, label: str = "") -> Passage:
    covers = covers or [v]
    rng = f"{c}.{covers[0]}" + (f"–{covers[-1]}" if len(covers) > 1 else "")
    ex = {"alt_refs": alt_refs(c, v), **extra}
    if len(covers) > 1:
        ex["covers"] = [f"{c}.{x}" for x in covers]
        ex["alt_refs_covered"] = {f"{c}.{x}": alt_refs(c, x) for x in covers if alt_refs(c, x)}
    return Passage(ref=f"{c}.{v}", text=text, path=[f"Chapter {c}", f"Verse {rng.split('.', 1)[1]}"], kind="verse",
                   ref_label=f"Bhagavad Gītā {rng}" + (f" ({label})" if label else ""), extra=ex)


def build_besant(bes: dict, issues: list[str], info: dict) -> str:
    url = ws_url(BESANT_INDEX).replace("?action=render", "")
    texts = {f"{c}.{v}": x.text for (c, v), x in bes.items()}
    ok, n, sc_notes = spot_check(texts)
    cov = chapter_counts(bes)
    e = Edition(
        edition_id="bhagavad-gita.en.besant", work_id=WORK, lang="en", kind="translation",
        title="The Bhagavad-Gita, or The Lord's Song — tr. Annie Besant (4th ed., 1922)",
        source_id="wikisource", source_url=url,
        license=("Public domain: published 1922 (public domain in the US); translator Annie Besant died 1933 "
                 "(public domain in life+70 countries). Wikisource transcription: CC BY-SA 4.0 / GFDL "
                 "(transcription adds no copyrightable expression)."),
        rights_class="redistributable",
        attribution=("Annie Besant (tr.), The Bhagavad-Gita, 4th ed., G. A. Natesan & Co., Madras, 1922; "
                     f"transcription: English Wikisource, {url} (proofread)"),
        ref_system=REF_SYSTEM, author="Annie Besant", year="1922", completeness="complete" if all(
            cov[c] == CANON[c - 1] for c in cov) else "partial",
        validated=(ok == n and all(cov[c] == CANON[c - 1] for c in cov)),
        validation_notes=(f"{counts_note(cov)}; printed verse numbers checked against the Sanskrit verse numbers on "
                          f"each page ({len(issues)} discrepancies, see notes); spot checks against "
                          f"{SANSKRIT_EDITION} (Sanskrit phrase at the ref + expected English words): {ok}/{n} passed"
                          + ("" if not sc_notes else " — " + "; ".join(sc_notes))),
        notes=("Read as /wiki/<page>?action=render (robots.txt disallows /w/). Text is the proofread Wikisource "
               "transcription; Besant's footnotes are in extra.footnotes ('after' = the word the mark follows), "
               "never in the verse text. extra.printed_number is the English (N) marker; issues: "
               + ("; ".join(issues) if issues else "none")),
        ingester=INGESTER)
    with EditionWriter(e) as w:
        for c in range(1, 19):
            for v in range(1, CANON[c - 1] + 1):
                x = bes.get((c, v))
                if not x:
                    continue
                ex = dict(x.extra)
                if x.speaker:
                    ex["speaker"] = x.speaker
                if x.footnotes:
                    ex["footnotes"] = x.footnotes
                w.add(_verse_passage(c, v, x.text, None, ex))
    return e.edition_id


def build_swarupananda(t26: str, t09: str, url26: str, url09: str, bes: dict) -> str:
    units, unit_issues = marker_units(t26)
    w09 = witness_1909(t09)
    res, assign_issues = assign_renderings(units, w09)
    # cross-check every attribution against Besant's rendering of the same and the neighbouring verses; an
    # attribution whose content words clearly belong to a neighbour (and that the 1909 witness does not back)
    # is dropped rather than published under the wrong ref
    dropped, kept = [], {}
    for (c, v0), r in sorted(res.items()):
        cov = r["covers"]
        A = content_keys(r["text"])
        own = overlap(A, content_keys(" ".join(bes[(c, x)].text for x in cov if (c, x) in bes)))
        nb = max(overlap(A, content_keys(bes[(c, cov[0] - 1)].text)) if (c, cov[0] - 1) in bes else 0.0,
                 overlap(A, content_keys(bes[(c, cov[-1] + 1)].text)) if (c, cov[-1] + 1) in bes else 0.0)
        r["pivot"] = (round(own, 2), round(nb, 2))
        if nb >= own + 0.25 and r["witness_1909"] < 80:
            dropped.append(f"{c}.{v0}")
            continue
        kept[(c, v0)] = r
    covered = {(c, x) for (c, _), r in kept.items() for x in r["covers"]}
    cov = chapter_counts(covered)
    texts = {f"{c}.{x}": r["text"] for (c, _), r in kept.items() for x in r["covers"]}
    ok, n, sc_notes = spot_check(texts)
    ev = {"marker+1909": 0, "marker only": 0, "1909 only": 0}
    for r in kept.values():
        k = "marker+1909" if r["marker_match"] and r["witness_1909"] >= 60 else (
            "marker only" if r["marker_match"] else "1909 only")
        ev[k] += 1
    inferred = sum(len(r["covers_inferred"]) for r in kept.values())
    missing = [f"{c}.{v}" for c in range(1, 19) for v in range(1, CANON[c - 1] + 1) if (c, v) not in covered]
    e = Edition(
        edition_id="bhagavad-gita.en.swarupananda", work_id=WORK, lang="en", kind="translation",
        title="Srimad-Bhagavad-Gita — English rendering by Swami Swarupananda (Advaita Ashrama, 4th ed., 1926)",
        source_id="internet-archive", source_url=url26,
        license=("Public domain: Swami Swarupananda died 1906; first published 1909, this 4th edition 1926 "
                 "(published before 1930: public domain in the US; India: author's works 60 years p.m.a., "
                 "anonymous editorial additions 60 years from publication). Scan: Digital Library of India via "
                 "Internet Archive (in.ernet.dli.2015.20768), item marked public domain."),
        rights_class="redistributable",
        attribution=("Swami Swarupananda (tr.), Srimad-Bhagavad-Gita, 4th ed., Advaita Ashrama, Mayavati, 1926 "
                     f"(1st ed. 1909); OCR text: Internet Archive / Digital Library of India, {url26}"),
        ref_system=REF_SYSTEM, author="Swami Swarupananda", year="1926 (1st ed. 1909)",
        completeness="complete" if not missing else "partial",
        validated=False,
        validation_notes=(
            f"{counts_note(cov)} ({len(covered)}/701 verses in {len(kept)} passages; missing: "
            f"{', '.join(missing) if missing else 'none'}). Each English rendering was located by two independent "
            f"kinds of evidence: the printed verse marker ('II. 47.') of the 1926 OCR, and similarity to the "
            f"rendering that the Devanagari anchors of the 1909 first-edition OCR ({url09}) attribute to the verse. "
            f"Passages by evidence: {ev}; {inferred} verse(s) attributed to a following joint rendering (the "
            f"edition prints several ślokas with their glosses and then one rendering; extra.alignment."
            f"covers_inferred). Cross-check against Besant's rendering of the same/neighbouring verse dropped "
            f"{len(dropped)} probable misattribution(s): {', '.join(dropped) or 'none'}. Spot checks against "
            f"{SANSKRIT_EDITION} (Sanskrit phrase at the ref + expected English words): {ok}/{n} passed"
            + ("" if not sc_notes else " — " + "; ".join(sc_notes))
            + ". Not marked validated: uncorrected OCR, and 'marker only' passages may in rare cases carry a "
              "fragment of the word-for-word gloss or of a note instead of the rendering."),
        notes=("Uncorrected OCR of a Devanagari+English book: only mechanical cleanup (running heads and page "
               "numbers removed, end-of-line hyphenation joined, whitespace). OCR damage is kept and listed in "
               "extra.quality.suspect_tokens. Swarupananda numbers ch. 13 in the 700-verse way and prints Arjuna's "
               "question unnumbered; refs here are 701-verse (13.1 = the question). The 1967 impression on IA was "
               "not used (post-1930). Segmentation issues: " + "; ".join(unit_issues + assign_issues)),
        ingester=INGESTER)
    with EditionWriter(e) as w:
        for (c, v0), r in sorted(kept.items()):
            ex = {"source_line": r["line"] + 1,
                  "alignment": {"printed_marker": r["marker"], "marker_match": r["marker_match"],
                                "marker_flag": r["marker_flag"], "witness_1909_similarity": r["witness_1909"],
                                "covers_inferred": [f"{c}.{x}" for x in r["covers_inferred"]],
                                "besant_overlap_own_vs_neighbour": list(r["pivot"])},
                  "quality": quality(r["text"], {"ocr": "uncorrected OCR (DLI scan of the 1926 edition)"})}
            if r["speaker"]:
                ex["speaker"] = r["speaker"]
            if r.get("weak"):
                ex["alignment"]["layout_damaged"] = True
            w.add(_verse_passage(c, v0, nfc(r["text"]), r["covers"], ex))
    return e.edition_id


def build_sastri(text: str, url: str, bes: dict) -> list[str]:
    vs, cm, issues, st = parse_sastri(text, bes)
    covered = {(c, x) for (c, v), x0 in vs.items() for x in x0.extra.get("covers", [v])}
    cov = chapter_counts(covered)
    texts = {f"{c}.{x}": x0.text for (c, v), x0 in vs.items() for x in x0.extra.get("covers", [v])}
    ok, n, sc_notes = spot_check(texts)
    flagged = []
    for (c, v), x in vs.items():
        cv = x.extra.get("covers", [v])
        A = content_keys(x.text)
        own = overlap(A, content_keys(" ".join(bes[(c, u)].text for u in cv if (c, u) in bes)))
        nb = max(overlap(A, content_keys(bes[(c, cv[0] - 1)].text)) if (c, cv[0] - 1) in bes else 0.0,
                 overlap(A, content_keys(bes[(c, cv[-1] + 1)].text)) if (c, cv[-1] + 1) in bes else 0.0)
        x.extra["besant_overlap_own_vs_neighbour"] = [round(own, 2), round(nb, 2)]
        if nb > own + 0.1:
            flagged.append(f"{c}.{v}")
    missing = [f"{c}.{v}" for c in range(1, 19) for v in range(1, CANON[c - 1] + 1) if (c, v) not in covered]
    lic = ("Public domain: published Mysore 1901 (2nd ed.; 1st ed. 1897); A. Mahadeva Sastri died 1926 — public "
           "domain in the US (pre-1930) and in India (60 years p.m.a.). Scan: Internet Archive "
           "(bhagavadgitawith00maharich, University of California Libraries), marked NOT_IN_COPYRIGHT.")
    att = ("A. Mahadeva Sastri (tr.), The Bhagavad-Gita with the commentary of Sri Sankaracharya, 2nd ed., "
           f"G. T. A. Printing Works, Mysore, 1901; OCR text: Internet Archive, {url}")
    common_notes = ("Uncorrected OCR; only mechanical cleanup (running heads, page numbers and page-foot footnote "
                    f"blocks removed — {st['footnote_blocks_removed']} blocks —, inline note marks removed, "
                    "hyphenation joined). Śaṅkara's text has no Arjuna question at 13.1: Sastri's ch. 13 is "
                    "numbered 700-verse style and is mapped to 701-verse refs (Sastri 13.n = 13.(n+1)); 13.1 is "
                    "absent by nature of the source. Grouped verses ('13-14.') are one passage under the first ref "
                    "with extra.covers.")
    e1 = Edition(
        edition_id="bhagavad-gita.en.mahadeva-sastri", work_id=WORK, lang="en", kind="translation",
        title="The Bhagavad-Gita — verse translation by A. Mahadeva Sastri (with Śaṅkara's commentary, 2nd ed. 1901)",
        source_id="internet-archive", source_url=url, license=lic, rights_class="redistributable",
        attribution=att, ref_system=REF_SYSTEM, author="A. Mahadeva Sastri", year="1901 (1st ed. 1897)",
        completeness="partial", validated=False,
        validation_notes=(f"{counts_note(cov)} ({len(covered)}/701 verses; missing: {', '.join(missing)}). Verse "
                          "attribution comes from the printed verse numbers, read with OCR alternatives (S=5/8, "
                          "g=9, I=1 …) and accepted only in sequence; jumps were accepted only when the content "
                          "words agree with Besant's rendering of that verse or the next printed number continues "
                          f"the sequence. Content-word cross-check vs Besant flags {len(flagged)} passage(s) as "
                          f"closer to a neighbouring verse: {', '.join(flagged) or 'none'}. Spot checks against "
                          f"{SANSKRIT_EDITION}: {ok}/{n} passed" + ("" if not sc_notes else " — " + "; ".join(sc_notes))
                          + ". Not marked validated (uncorrected OCR; segmentation issues: " + "; ".join(issues) + ")."),
        notes=common_notes, ingester=INGESTER)
    with EditionWriter(e1) as w:
        for (c, v), x in sorted(vs.items()):
            ex = dict(x.extra)
            ex.pop("covers", None)
            if x.speaker:
                ex["speaker"] = x.speaker
            ex["quality"] = quality(x.text, {"ocr": "uncorrected OCR (IA scan of the 1901 edition)"})
            w.add(_verse_passage(c, v, nfc(x.text), x.extra.get("covers"), ex))
    ccov = chapter_counts({(c, x) for (c, v), d in cm.items() for x in d["covers"]})
    e2 = Edition(
        edition_id="bhagavad-gita.cm.en.shankara-mahadeva-sastri", work_id=WORK, lang="en",
        kind="commentary-translation", commentary_on=WORK,
        title="Śaṅkara's Gītā-bhāṣya — English translation by A. Mahadeva Sastri (2nd ed., 1901)",
        source_id="internet-archive", source_url=url, license=lic, rights_class="redistributable",
        attribution=att.replace("(tr.)", "(tr.) of Śaṅkarācārya's Bhagavadgītā-bhāṣya;"),
        ref_system=REF_SYSTEM, author="Śaṅkarācārya; tr. A. Mahadeva Sastri", year="1901 (1st ed. 1897)",
        completeness="partial", validated=False,
        validation_notes=(f"Commentary passages for {sum(ccov.values())} verses (Śaṅkara does not comment on ch. 1 "
                          "and 2.1–10, and some verses have no comment). Each passage is the text printed between a "
                          "verse and the next verse; a short introductory remark printed immediately before a verse "
                          "(ending in ':' / '—', or 'Listen.') is moved to that verse's passage "
                          "(extra.introduction_paragraphs). Section headings are in extra.headings. Verse "
                          "attribution is that of bhagavad-gita.en.mahadeva-sastri."),
        notes=common_notes, ingester=INGESTER)
    with EditionWriter(e2) as w:
        for (c, v), d in sorted(cm.items()):
            ex = {"source_line": d["source_line"], "introduction_paragraphs": d["introduction_paragraphs"],
                  "quality": quality(d["text"], {"ocr": "uncorrected OCR (IA scan of the 1901 edition)"})}
            if d["headings"]:
                ex["headings"] = d["headings"]
            p = _verse_passage(c, v, nfc(d["text"]), d["covers"] if len(d["covers"]) > 1 else None, ex,
                               label="Śaṅkara, tr. Mahadeva Sastri")
            p.kind = "commentary"
            w.add(p)
    return [e1.edition_id, e2.edition_id]


def _prose_checks(chapters: dict) -> tuple[str, int]:
    words = {c: sum(len(u["text"].split()) for u in us) for c, us in chapters.items()}
    leak = sum(1 for us in chapters.values() for u in us
               if re.search(r"\b(?:Cf\.|Scil\.|infra|supra|See\s+p\.|p\.\s*\d+)", u["text"]))
    return (f"18 chapters; words per chapter {words}; paragraphs containing apparent footnote text "
            f"(Cf./Scil./infra/supra/p. N): {leak}"), leak


def build_prose(which: str, chapters: dict, url: str, issues: list[str]) -> str:
    check, leak = _prose_checks(chapters)
    if which == "telang":
        e = Edition(
            edition_id="bhagavad-gita.en.telang", work_id=WORK, lang="en", kind="translation",
            title="The Bhagavadgîtâ — tr. Kâshinâth Trimbak Telang (Sacred Books of the East, vol. 8, 1882)",
            source_id="internet-archive", source_url=url,
            license=("Public domain: published Oxford 1882; K. T. Telang died 1893. Scan: Internet Archive "
                     "(bhagavadgtwi00tela, Princeton Theological Seminary Library), marked NOT_IN_COPYRIGHT."),
            rights_class="redistributable",
            attribution=("Kâshinâth Trimbak Telang (tr.), The Bhagavadgîtâ with the Sanatsugâtîya and the Anugîtâ, "
                         f"Sacred Books of the East vol. 8, Clarendon Press, Oxford, 1882; OCR text: {url}"),
            ref_system="telang chapter.p<n> (printed paragraphs; NOT aligned to śloka numbers)",
            author="K. T. Telang", year="1882", completeness="complete", validated=False,
            validation_notes=(check + ". Telang prints no verse numbers: one passage per printed paragraph "
                              "(mostly one speech each). extra.page_heads keeps the running heads crossed by the "
                              "paragraph exactly as OCR'd ('CHAPTER II, 27.' = the verse that opens that page in "
                              "Telang's numbering) as a finding aid only — no verse alignment is claimed. "
                              + ("Issues: " + "; ".join(issues) if issues else "")),
            notes=("Uncorrected OCR: SBE transliteration italics come out as '/', ';/', '^' inside names "
                   "(Dhr/tarash/ra, San^aya) and are left as OCR'd. Page-foot footnotes are separated by type size "
                   "and note marks and kept in extra.footnotes of the paragraph they were printed under; the "
                   "Introduction, Sanatsugâtîya and Anugîtâ are not included. The English Wikisource page "
                   "'The Bhagavad Gita (Telang translation)' was not used (it is not this translation's text)."),
            ingester=INGESTER)
    else:
        e = Edition(
            edition_id="bhagavad-gita.en.judge", work_id=WORK, lang="en", kind="translation",
            title="The Bhagavad-Gita, the Book of Devotion — W. Q. Judge's recension (1890; 10th ed. 1920)",
            source_id="internet-archive", source_url=url,
            license=("Public domain: first published New York 1890; W. Q. Judge died 1896; this 10th edition "
                     "(United Lodge of Theosophists, Los Angeles, 1920) was published before 1930."),
            rights_class="redistributable",
            attribution=("William Q. Judge, The Bhagavad-Gita: The Book of Devotion (1890), 10th ed., United Lodge "
                         f"of Theosophists, Los Angeles, 1920; OCR text: Internet Archive, {url}"),
            ref_system="judge chapter.p<n> (printed paragraphs; NOT aligned to śloka numbers)",
            author="William Quan Judge", year="1890 (10th ed. 1920)", completeness="complete", validated=False,
            validation_notes=(check + ". Judge prints no verse numbers: one passage per printed paragraph; the "
                              "chapter colophons ('Thus in the Upanishads … stands the First Chapter …') are kind "
                              "'colophon'. No verse alignment is claimed. "
                              + ("Issues: " + "; ".join(issues) if issues else "")),
            notes=("Uncorrected OCR; the decorated initial of each chapter's first word was lost in OCR ('ELL me' "
                   "for 'TELL me'), flagged as extra.quality.drop_cap_lost and not repaired. Judge's footnotes are "
                   "in extra.footnotes; the 'Antecedent Words' preface is not included."),
            ingester=INGESTER)
    with EditionWriter(e) as w:
        for c in range(1, 19):
            k = 0
            for u in chapters.get(c, []):
                k += 1
                col = u.get("colophon")
                ref = f"{c}.colophon" if col else f"{c}.p{k}"
                if col:
                    k -= 1
                ex = {"source_line": u["line"], "quality": quality(u["text"], {"ocr": "uncorrected OCR"})}
                if u["speaker"]:
                    ex["speaker"] = u["speaker"]
                if u["footnotes"]:
                    ex["footnotes"] = u["footnotes"]
                if u.get("page_heads"):
                    ex["page_heads"] = u["page_heads"]
                if u.get("drop_cap_lost"):
                    ex["quality"]["drop_cap_lost"] = True
                title = u.get("chapter_title")
                path = [f"Chapter {c}" + (f" — {title}" if title else ""), "Colophon" if col else f"¶{k}"]
                w.add(Passage(ref=ref, text=nfc(u["text"]), path=path, kind="colophon" if col else "prose",
                              ref_label=f"Bhagavad Gītā ({'Telang' if which == 'telang' else 'Judge'}) {c} "
                                        + ("colophon" if col else f"¶{k}"),
                              extra=ex))
    return e.edition_id


# ================================================================================ run

def run() -> list[str]:
    done = []
    bes, bes_issues, bes_info = parse_besant()
    done.append(build_besant(bes, bes_issues, bes_info))
    vocab_add(" ".join(v.text for v in bes.values()))
    url26, t26, _ = ia_item("in.ernet.dli.2015.20768", "2015.20768.Srimad-bhagavad-gita_djvu.txt", "1926")
    url09, t09, _ = ia_item("in.ernet.dli.2015.386852", "2015.386852.Srimad-Bhagavad_djvu.txt", "1909")
    done.append(build_swarupananda(t26, t09, url26, url09, bes))
    url, t, _ = ia_item(SASTRI_ITEM, SASTRI_FILE, "SANKARACHARYA")
    done += build_sastri(t, url, bes)
    url, t, _ = ia_item(TELANG_ITEM, TELANG_FILE, "1882")
    chapters, issues, _ = parse_telang(t)
    done.append(build_prose("telang", chapters, url, issues))
    url, t, _ = ia_item(JUDGE_ITEM, JUDGE_FILE, "1920")
    chapters, issues, _ = parse_judge(t)
    done.append(build_prose("judge", chapters, url, issues))
    return done


if __name__ == "__main__":
    for eid in run():
        m = json.loads((corpus_dir() / f"{eid}.meta.json").read_text(encoding="utf-8"))
        print(f"{eid}: {m['stats']['passages']} passages, completeness={m['completeness']}, "
              f"validated={m['validated']}")
