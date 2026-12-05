"""Shared helpers for ingesting public-domain books from Internet Archive OCR full text (`*_djvu.txt`).

Used by the Phase II acquisition ingesters (govindacharya_gita, hume_upanishads, sbe38_thibaut, woods_yoga,
madhavananda_viveka, richards_ashtavakra). Rules applied everywhere (docs/DATA_SPEC.md):

* Fetching: only the named item's full-text file and its metadata record, one request at a time, at least
  `MIN_INTERVAL` seconds apart, with an honest User-Agent. HTTP 403/429 or a bot challenge stops the item
  (`BlockedError`); nothing is retried around a refusal. Every response is cached under
  `raw/archive.org/...` (the same layout as `ananta.ingest.fetch.cache_path`), so re-runs are offline.
* Cleanup is deterministic and recorded: running heads and page numbers removed, end-of-line hyphenation joined
  (soft hyphen vs. hard hyphen decided by the book's own vocabulary), page-foot notes separated.
  OCR errors are never corrected; `suspect_tokens` only *flags* tokens for `extra.quality`.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import random
import re
import time
import unicodedata
import urllib.parse
from collections import Counter
from pathlib import Path

from ..paths import corpus_dir, raw_dir

USER_AGENT = "Ananta-research/0.2 (personal offline library)"
MIN_INTERVAL = 2.5
_last = [0.0]


class BlockedError(RuntimeError):
    """The host refused (403/429/bot challenge). Do not work around it."""


def _cache(url: str) -> Path:
    u = urllib.parse.urlsplit(url)
    return raw_dir() / u.netloc / urllib.parse.unquote(u.path.lstrip("/"))


def polite_get(url: str) -> bytes:
    """GET url once (cached). Raises BlockedError on 403/429/challenge; no retries around refusals."""
    cp = _cache(url)
    if cp.exists():
        return cp.read_bytes()
    import httpx
    wait = _last[0] + MIN_INTERVAL - time.time()
    if wait > 0:
        time.sleep(wait)
    _last[0] = time.time()
    with httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=120, follow_redirects=True) as c:
        r = c.get(url)
    if r.status_code in (403, 429) or r.headers.get("cf-mitigated") == "challenge":
        raise BlockedError(f"{url}: HTTP {r.status_code}; stopped for this item (not worked around)")
    r.raise_for_status()
    cp.parent.mkdir(parents=True, exist_ok=True)
    cp.write_bytes(r.content)
    return r.content


def ia_metadata(ident: str) -> dict:
    return json.loads(polite_get(f"https://archive.org/metadata/{ident}").decode("utf-8"))


def ia_text(ident: str, fname: str) -> tuple[str, str, str]:
    """(url, text, sha256 of the raw bytes) of an IA full-text file."""
    url = f"https://archive.org/download/{ident}/{urllib.parse.quote(fname)}"
    raw = polite_get(url)
    return url, raw.decode("utf-8", errors="replace"), hashlib.sha256(raw).hexdigest()


def check_imprint(text: str, pattern: str, window: int = 60000) -> str:
    """Return the matched imprint/date string from the scanned front matter, or raise."""
    m = re.search(pattern, text[:window])
    if not m:
        raise ValueError(f"imprint/date {pattern!r} not found in the scanned front matter")
    return re.sub(r"\s+", " ", m.group(0)).strip()


# ------------------------------------------------------------------------------------------ text helpers

def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def plain(s: str) -> str:
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()


def words(s: str) -> list[str]:
    return re.findall(r"[a-z]+", plain(s))


class Vocab:
    """Word frequencies of one book (tokens seen *inside* lines, i.e. not split by a line-end hyphen) plus an
    optional reference vocabulary from keyed/proofread English editions. Used to decide soft vs. hard hyphens
    and to flag suspect OCR tokens. Never used to change a word."""

    def __init__(self, book_lines: list[str] | None = None, reference: set[str] | None = None):
        self.freq: Counter = Counter()
        self.hyph: Counter = Counter()
        self.ref = reference or set()
        for ln in book_lines or []:
            toks = ln.split()
            for k, t in enumerate(toks):
                if k == len(toks) - 1 and t.endswith("-"):
                    continue
                core = plain(t).strip(".,;:!?()[]\"'“”‘’—")
                if re.fullmatch(r"[a-z]+", core):
                    self.freq[core] += 1
                elif re.fullmatch(r"[a-z]+(?:-[a-z]+)+", core):
                    self.hyph[core] += 1
                    for p in core.split("-"):
                        self.freq[p] += 1

    def known(self, w: str) -> bool:
        return w in self.ref or self.freq[w] >= 2

    def join_hyphen(self, a: str, b: str) -> tuple[str, bool]:
        """Join 'a-' + 'b' (a ends with '-'). Returns (joined, kept_hyphen)."""
        left = re.search(r"([A-Za-zÀ-ɏḀ-ỿ]+)-$", a)
        right = re.match(r"([A-Za-zÀ-ɏḀ-ỿ]+)", b)
        if not left or not right:
            return a + b, True
        lw, rw = plain(left.group(1)), plain(right.group(1))
        solid, hyph = self.freq[lw + rw] + (5 if (lw + rw) in self.ref else 0), self.hyph[f"{lw}-{rw}"]
        if hyph > solid or (solid == 0 and self.known(lw) and self.known(rw) and len(lw) > 3 and len(rw) > 3
                             and (lw + rw) not in self.ref):
            return a + b, True
        return a[:-1] + b, False


def join_lines(lines: list[str], vocab: Vocab | None = None, stats: Counter | None = None) -> str:
    """Unwrap a hard-wrapped OCR paragraph. Line-end hyphens are joined as soft hyphens unless the book's own
    vocabulary shows the hyphenated compound (then the hyphen is kept)."""
    out = ""
    for ln in (x.strip() for x in lines):
        if not ln:
            continue
        if not out:
            out = ln
        elif re.search(r"[A-Za-zÀ-ɏḀ-ỿ]-$", out) and re.match(r"[a-zà-ɏḁ-ỿ]", ln):
            if vocab is not None:
                out, kept = vocab.join_hyphen(out, ln)
            else:
                out, kept = out[:-1] + ln, False
            if stats is not None:
                stats["hyphen_kept" if kept else "hyphen_joined"] += 1
        elif out.endswith(("—", "--")):
            out += ln
        else:
            out += " " + ln
    return re.sub(r"[ \t]+", " ", out).strip()


def paragraphs(lines: list[str], start: int = 0, end: int | None = None) -> list[tuple[int, list[str]]]:
    """Blank-line separated blocks as (first line index, lines)."""
    end = len(lines) if end is None else end
    out, cur, at = [], [], start
    for i in range(start, end):
        if lines[i].strip():
            if not cur:
                at = i
            cur.append(lines[i])
        elif cur:
            out.append((at, cur))
            cur = []
    if cur:
        out.append((at, cur))
    return out


_ODD_CHARS = re.compile(r"[\^«»■□●♦•¥§¢£©®°±¬¦|\\{}<>~_=+@#$%*]")


def suspect_tokens(text: str, vocab: Vocab, limit: int = 40) -> list[str]:
    """Tokens that look damaged by OCR: odd characters, digits inside words, internal capitals, or letters
    words found neither in the reference vocabulary nor (at least twice) in the book itself."""
    bad = []
    for tok in text.split():
        core = tok.strip(".,;:!?()[]\"'“”‘’—-")
        if not core:
            continue
        if _ODD_CHARS.search(core) or re.search(r"[A-Za-z]\d|\d[A-Za-z]", core) or re.search(r"[a-z][A-Z]", core):
            bad.append(tok)
            continue
        ws = re.findall(r"[a-z]+", plain(core))
        if any(len(w) > 1 and not vocab.known(w) for w in ws):
            bad.append(tok)
        elif re.fullmatch(r"[b-hj-np-zB-HJ-NP-Z]", core):
            bad.append(tok)
        if len(bad) >= limit:
            break
    return bad


def reference_vocab(editions: tuple[str, ...] = (
        "bhagavad-gita.en.besant", "bhagavad-gita.en.arnold", "brahma-sutra.cm.en.thibaut-ramanuja",
        "brahma-sutra.cm.en.thibaut-shankara", "chandogya-upanishad.en.muller", "yoga-sutra.cm.en.johnston",
        "sarvadarshana-sangraha.en.cowell-gough", "vishnu-purana.en.dutt", "mahabharata.en.ganguli"),
        directory: Path | None = None) -> set[str]:
    """Words of keyed / proofread English editions already in the corpus (PG, Wikisource)."""
    d = directory or corpus_dir()
    out: set[str] = set()
    for e in editions:
        p = d / f"{e}.jsonl.gz"
        if not p.exists():
            continue
        with gzip.open(p, "rt", encoding="utf-8") as fh:
            for line in fh:
                out.update(words(json.loads(line)["text"]))
    return out


def deva_garbage(line: str, vocab: Vocab) -> bool:
    """True for a line that is OCR debris of Devanagari (or of an ornament): few known English words,
    many odd characters. Such lines are dropped and counted, never 'repaired'."""
    s = line.strip()
    if not s:
        return False
    if re.search(r"[ऀ-ॿ]", s):
        return True
    toks = s.split()
    known = sum(1 for t in toks if (w := words(t)) and all(vocab.known(x) for x in w) and len("".join(w)) > 1)
    odd = len(_ODD_CHARS.findall(s)) + len(re.findall(r"[A-Za-z][A-Z]{2,}[a-z]|[a-z][A-Z]", s))
    return known / max(1, len(toks)) < 0.34 or (odd >= 3 and known / max(1, len(toks)) < 0.6)


def sample(items: list, n: int = 30, seed: int = 20261205) -> list:
    rnd = random.Random(seed)
    return rnd.sample(items, min(n, len(items)))


def roman_to_int(s: str) -> int | None:
    s = s.upper().strip(" .,:;")
    vals = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    if not s or any(c not in vals for c in s):
        return None
    tot = 0
    for k, c in enumerate(s):
        v = vals[c]
        tot += -v if k + 1 < len(s) and vals[s[k + 1]] > v else v
    return tot


def one_digit_variants(v: int) -> set[int]:
    """Numbers that differ from v in exactly one digit (OCR '30.' for 20, '17,' for 12)."""
    sv, out = str(v), set()
    for pos in range(len(sv)):
        for d in "0123456789":
            w = sv[:pos] + d + sv[pos + 1:]
            if w != sv and not w.startswith("0"):
                out.add(int(w))
    return out


def number_chain(cands: list[tuple[set, bool]], skip: float = 0.45, misread: float = 0.2,
                 limit: int = 400) -> list[tuple[int | None, str]]:
    """Choose printed section numbers that form the best increasing chain.

    cands: per candidate paragraph (in order) its possible readings and whether the number was printed with its
    period ('strict'). Each accepted number gains 1, each number skipped costs `skip`; a strict number may stand
    for a value one digit away from its reading (gain `misread`), but only between its neighbours (w-1, w+1) in
    the chain; a non-strict reading only as the very next number. Returns (value, 'printed' | 'misread digit')
    or (None, '') per candidate. Deterministic; nothing is corrected in the text."""
    alt = {(ci, w) for ci, (vals, strict) in enumerate(cands) if strict for v in vals
           for w in one_digit_variants(v) if w not in vals}
    opts = sorted({(ci, v) for ci, (vals, _) in enumerate(cands) for v in vals if 0 < v <= limit}
                  | {k for k in alt if 0 < k[1] <= limit})
    score: dict = {}
    back: dict = {}
    for ci, v in opts:
        strict = cands[ci][1]
        gain = misread if (ci, v) in alt else 1.0
        sc, bk = ((gain - skip * (v - 1)) if (strict or v == 1) and (ci, v) not in alt else float("-inf")), None
        for (cj, w), s in score.items():
            if cj < ci and w < v and s > float("-inf"):
                if (not strict or (ci, v) in alt or (cj, w) in alt) and v != w + 1:
                    continue
                c = s + gain - skip * (v - w - 1)
                if c > sc:
                    sc, bk = c, (cj, w)
        score[(ci, v)], back[(ci, v)] = sc, bk
    out: list = [(None, "")] * len(cands)
    end = max((k for k in score if k not in alt and score[k] > float("-inf")),
              key=lambda x: (score[x], -x[0]), default=None)
    node = end
    while node is not None:
        out[node[0]] = (node[1], "misread digit" if node in alt else "printed")
        node = back[node]
    return out
