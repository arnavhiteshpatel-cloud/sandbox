"""Shared helpers for the regional-language ingesters (see docs/ingest/REGIONAL.md).

* Wikisource access that respects robots.txt: Wikimedia's robots.txt disallows `/w/` (api.php,
  index.php) for generic crawlers, but allows `/wiki/<Title>`.  We therefore fetch
    - `/wiki/<Title>?action=raw`    (wikitext)  and
    - `/wiki/<Title>?action=render` (parsed HTML incl. transcluded scan pages)
  through `ananta.ingest.fetch.get` (≥1 s per host, cached in raw/).  Titles are put in the URL
  as plain Unicode (not %-escaped) so the cache file name stays < 255 bytes, and the `?action=`
  suffix keeps a page's cache file from colliding with the directory of its sub-pages.
* Project Madurai HTML → text lines.
* Script-health checks used to refuse garbled text (mojibake, broken Tamil/Indic vowel-sign
  sequences typical of bad PDF/TSCII conversion, replacement characters).
* Validation helpers: verbatim spot checks of passages against the cached raw source.
"""
from __future__ import annotations

import json
import os
import random
import re
import unicodedata
from bs4 import BeautifulSoup

from ..paths import raw_dir
from ..textutil import quote_key
from .fetch import cache_path, get

# ------------------------------------------------------------------------------------ Wikisource

WS_LICENSE = ("Text of a public-domain work; transcription from {lang}.wikisource.org under CC BY-SA 4.0")


def ws_url(lang: str, title: str, action: str | None) -> str:
    t = re.sub(r"\s+", "_", title.strip())
    t = t.replace("?", "%3F").replace("&", "%26").replace("#", "%23").replace('"', "%22")
    u = f"https://{lang}.wikisource.org/wiki/{t}"
    return u + (f"?action={action}" if action else "")


def ws_raw(lang: str, title: str) -> str:
    return get(ws_url(lang, title, "raw"))


def ws_render(lang: str, title: str) -> str:
    return get(ws_url(lang, title, "render"))


def ws_view(lang: str, title: str) -> str:
    """Full skin HTML (needed for category listings)."""
    return get(ws_url(lang, title, None))


def ws_try(fn, *a):
    try:
        return fn(*a)
    except Exception as e:  # 404 = page does not exist (red link)
        if "404" in str(e):
            return None
        raise


def ws_links(wikitext: str) -> list[str]:
    out = []
    for x in re.findall(r"\[\[([^\]|#]+)", wikitext):
        x = re.sub(r"\s+", " ", x).strip()
        if x and x not in out:
            out.append(x)
    return out


def ws_category_members(lang: str, cat: str) -> list[str]:
    s = BeautifulSoup(ws_view(lang, cat), "lxml")
    div = s.select_one("#mw-pages")
    if not div:
        return []
    return [a.get("title") for a in div.select("li a") if a.get("title")]


def ws_content_soup(html: str) -> BeautifulSoup:
    """Parsed `action=render` output with Wikisource chrome removed (header template, page-number
    markers, edit links, references, hidden metadata)."""
    s = BeautifulSoup(html, "lxml")
    for sel in ["#headerContainer", ".ws-noexport", "#ws-data", ".pagenum", ".ws-pagenum", ".mw-editsection",
                "style", "script", "sup.reference", ".reference", ".mw-references-wrap", "ol.references",
                ".noprint", "figure", ".licenseContainer", ".licenseBanner", "table.ambox", ".PD-old",
                "link", ".wst-header", ".header-mainblock", ".mw-empty-elt"]:
        for el in s.select(sel):
            el.decompose()
    return s


def html_to_lines(node) -> list[str]:
    """Text of an HTML node with <br>/<p>/<div> turned into line breaks."""
    h = str(node)
    h = re.sub(r"(?i)<br\s*/?>", "\n", h)
    h = re.sub(r"(?i)</?(p|div|tr|li|h\d|center|dd|dt|table|blockquote)(\s[^>]*)?>", "\n", h)
    t = BeautifulSoup(h, "lxml").get_text()
    return [ln.replace("​", "").rstrip() for ln in t.split("\n")]


# ------------------------------------------------------------------------------- Project Madurai

PM_BASE = "https://www.projectmadurai.org/pm_etexts/utf8/"
PM_TERMS = ("Project Madurai etext; file header: \"You are welcome to freely distribute this file, provided "
            "this header page is kept intact.\" Site terms (projectmadurai.org): etexts may be downloaded "
            "\"for personal use … free of charge\"; \"Distribution of the etext collections of Project Madurai "
            "by third parties is permitted, provided the header page containing the Project Logo and credit "
            "acknowledgements are kept intact. Please contact the Project Coordinators before online "
            "distribution.\" Underlying Tamil text: public domain (pre-modern work).")


def pm_url(fid: str) -> str:
    return f"{PM_BASE}pmuni{fid}.html"


def pm_html(fid: str) -> str:
    return get(pm_url(fid))


def pm_lines(fid: str) -> list[str]:
    """All lines of a Project Madurai Unicode HTML file (tabs kept, tags removed, blanks dropped)."""
    h = pm_html(fid).lstrip("﻿")
    h = re.sub(r"(?i)<br\s*/?>", "\n", h)
    h = re.sub(r"(?i)</?(p|tr|div|h\d|table|center|li|hr|title)(\s[^>]*)?>", "\n", h)
    h = re.sub(r"(?i)<td[^>]*>", "\t", h)
    t = BeautifulSoup(h, "lxml").get_text()
    out = []
    for ln in t.split("\n"):
        ln = ln.replace("\xa0", " ").replace("​", "").rstrip()
        if ln.strip():
            out.append(ln)
    return out


def pm_body(lines: list[str]) -> list[str]:
    """Drop the Project Madurai credit header (everything up to the 'kept intact' sentence)."""
    for i, ln in enumerate(lines[:80]):
        if "kept intact" in ln or "header page is kept" in ln:
            return lines[i + 1:]
    return lines


def pm_header_text(fid: str) -> str:
    lines = pm_lines(fid)
    for i, ln in enumerate(lines[:80]):
        if "kept intact" in ln:
            return "\n".join(x.strip() for x in lines[: i + 1])
    return "\n".join(x.strip() for x in lines[:30])


# ------------------------------------------------------------------------------- script health

_BLOCK = {"Taml": (0x0B80, 0x0BFF), "Deva": (0x0900, 0x097F), "Gujr": (0x0A80, 0x0AFF),
          "Beng": (0x0980, 0x09FF), "Knda": (0x0C80, 0x0CFF), "Telu": (0x0C00, 0x0C7F)}
_MOJIBAKE = re.compile(r"(Ã.|à[®¯¤¥¦§¨©ª«¬­°±²³´µ¶·¸¹º»¼½¾¿]|â€|Â )")


def _is_mark(ch: str) -> bool:
    return unicodedata.category(ch) in ("Mn", "Mc")


def script_health(text: str, script: str) -> dict:
    """Counts of anomalies that indicate garbled text.

    * replacement chars / Latin-1 mojibake
    * a combining vowel sign or virama directly after a space/start of word or after another
      vowel sign (impossible in well-formed Indic text; typical of broken PDF/legacy-font conversion)
    * share of letters in the expected script
    """
    text = unicodedata.normalize("NFC", text)  # decomposed vowel signs (e.g. Tamil ெ+ா = ொ) are well-formed
    lo, hi = _BLOCK.get(script, (0, 0))
    n_letters = n_in = 0
    bad_seq = visual = 0
    prev = " "
    for ch in text:
        o = ord(ch)
        if ch.isalpha() or _is_mark(ch):
            n_letters += 1
            if lo <= o <= hi:
                n_in += 1
        if _is_mark(ch) and lo <= o <= hi:
            if (prev, ch) in _VISUAL_PAIRS:
                visual += 1           # e.g. Devanagari ा+े typed for ो: looks right, encodes wrongly
            elif prev.isspace() or prev in "\"'(“‘-—.,;:" or (_is_mark(prev) and not _ok_mark_pair(prev, ch)):
                bad_seq += 1
        prev = ch
    latin_in_word = len(re.findall("[%s-%s][A-Za-z]|[A-Za-z][%s-%s]" % (chr(lo), chr(hi), chr(lo), chr(hi)), text)) if hi else 0
    return {
        "latin_in_word": latin_in_word,
        "replacement": text.count("\ufffd"),
        "unassigned": sum(1 for ch in text if lo <= ord(ch) <= hi and unicodedata.name(ch, None) is None) if hi else 0,
        "mojibake": len(_MOJIBAKE.findall(text)),
        "bad_mark_seq": bad_seq,
        "visual_mark_seq": visual,
        "script_share": (n_in / n_letters) if n_letters else 0.0,
        "letters": n_letters,
    }


_VISUAL_PAIRS = {("\u093e", "\u0947"), ("\u0947", "\u093e"), ("\u093e", "\u0948"), ("\u0948", "\u093e")}


def _ok_mark_pair(a: str, b: str) -> bool:
    # legitimate mark+mark sequences: Devanagari nukta+matra, anusvara/candrabindu after matra,
    # Tamil/Telugu/Kannada length marks, virama after nukta, etc.
    oa, ob = ord(a), ord(b)
    if unicodedata.name(b, "").endswith(("SIGN ANUSVARA", "SIGN CANDRABINDU", "SIGN VISARGA", "LENGTH MARK",
                                         "AI LENGTH MARK", "SIGN NUKTA")):
        return True
    if unicodedata.name(a, "").endswith("SIGN NUKTA"):
        return True
    if 0x0951 <= ob <= 0x0954 or 0x0951 <= oa <= 0x0954:  # Vedic accents
        return True
    return False


def is_garbled(h: dict, min_share: float = 0.6) -> bool:
    if h["letters"] == 0:
        return False
    return (h["replacement"] > 0 or h["mojibake"] > 0 or h["script_share"] < min_share
            or h["bad_mark_seq"] > max(2, h["letters"] // 200))


# ------------------------------------------------------------------------------- validation


def norm_key(s: str) -> str:
    return quote_key(s)


def spot_check(passages: list[tuple[str, str]], source_text: str, k: int = 10, seed: int = 7) -> tuple[int, int, list[str]]:
    """Verify that k random passages occur verbatim (modulo whitespace/punctuation) in the source.

    passages: list of (ref, text).  Returns (n_checked, n_ok, failing refs)."""
    if not passages:
        return 0, 0, []
    src = norm_key(source_text)
    rnd = random.Random(seed)
    sample = rnd.sample(passages, min(k, len(passages)))
    bad = []
    for ref, txt in sample:
        key = norm_key(txt)
        # long passages: check each line separately (sources interleave page numbers, notes)
        if key in src:
            continue
        lines = [norm_key(x) for x in txt.split("\n") if len(norm_key(x)) >= 6]
        if lines and all(x in src for x in lines):
            continue
        bad.append(ref)
    return len(sample), len(sample) - len(bad), bad


def cached_text(url: str) -> str:
    p = cache_path(url)
    return p.read_bytes().decode("utf-8", "replace") if p.exists() else ""


def html_text(h: str) -> str:
    h = re.sub(r"(?i)<br\s*/?>", "\n", h)
    return BeautifulSoup(h, "lxml").get_text("\n")


DIGITS = {
    "Deva": "०१२३४५६७८९", "Gujr": "૦૧૨૩૪૫૬૭૮૯", "Beng": "০১২৩৪৫৬৭৮৯", "Knda": "೦೧೨೩೪೫೬೭೮೯",
    "Telu": "౦౧౨౩౪౫౬౭౮౯", "Taml": "௦௧௨௩௪௫௬௭௮௯",
}
_DIGIT_MAP = {c: str(i) for s in DIGITS.values() for i, c in enumerate(s)}


def to_ascii_digits(s: str) -> str:
    return "".join(_DIGIT_MAP.get(c, c) for c in s)


def raw_root():
    return raw_dir()


# ------------------------------------------------------------------------------- emitting

REPORT: list[dict] = []   # filled by emit_edition / skip(); summarised in REGIONAL.md


def skip(work: str, lang: str, source: str, reason: str) -> None:
    REPORT.append({"status": "skipped", "work": work, "lang": lang, "source": source, "reason": reason})
    print(f"  SKIP {work} [{lang}] ({source}): {reason}", flush=True)


def emit_edition(edition, passages: list, source_text: str, *, script: str | None,
                 count_ok: bool, count_notes: str, max_garbled_share: float = 0.02,
                 min_share: float = 0.6) -> str | None:
    """Health-check, spot-check and write one edition.  Returns edition_id or None if refused."""
    from ..corpus import EditionWriter

    if not passages:
        skip(edition.work_id, edition.lang, edition.source_id, "parser produced no passages")
        return None
    garbled = []
    flagged = 0
    if script:
        for p in passages:
            h = script_health(p.text, script)
            if is_garbled(h, min_share=min_share):
                garbled.append(p.ref)
                p.extra = dict(p.extra, quality={k: v for k, v in h.items() if k != "letters"})
            elif h["bad_mark_seq"] or h["latin_in_word"] or h["unassigned"] or h["visual_mark_seq"]:
                flagged += 1
                p.extra = dict(p.extra, quality={"bad_mark_seq": h["bad_mark_seq"], "latin_in_word": h["latin_in_word"],
                                                 "visual_mark_seq": h["visual_mark_seq"],
                                                 "unassigned_codepoints": h["unassigned"],
                                                 "note": "isolated encoding artefact in the source (not corrected)"})
    share = len(garbled) / len(passages)
    if share > max_garbled_share:
        skip(edition.work_id, edition.lang, edition.source_id,
             f"refused: {len(garbled)}/{len(passages)} passages look garbled (e.g. {garbled[:5]})")
        return None
    verse_like = [(p.ref, p.text) for p in passages if p.kind in ("verse", "prose")]
    n, ok, bad = spot_check(verse_like, source_text)
    notes = [count_notes.strip()]
    notes.append(f"Spot check: {ok}/{n} random passages found verbatim in the cached source"
                 + (f" (mismatch: {bad})" if bad else "") + ".")
    if garbled:
        notes.append(f"{len(garbled)} passage(s) flagged as damaged (kept, extra.quality): {garbled[:10]}.")
    if flagged:
        notes.append(f"{flagged} passage(s) contain isolated encoding artefacts as in the source (malformed vowel-sign "
                     f"sequence (incl. Devanagari ा+े typed for ो), unassigned code point or stray Latin letter inside a word; "
                     f"recorded in extra.quality, "
                     f"not corrected).")
    edition.validation_notes = " ".join(x for x in notes if x)
    edition.validated = bool(count_ok and n and ok == n and not garbled)
    show = os.environ.get("REGIONAL_SHOW")
    if show and re.search(show, edition.edition_id):
        for p in passages[:3] + passages[len(passages) // 2:len(passages) // 2 + 1] + passages[-1:]:
            print(f"    [{p.ref}] {p.path} {p.kind} {json.dumps(p.extra, ensure_ascii=False)[:300]}\n      "
                  + p.text.replace("\n", "\n      ")[:700], flush=True)
    if os.environ.get("REGIONAL_DRY"):
        print(f"  DRY {edition.edition_id}: {len(passages)} passages; validated={edition.validated}; "
              f"{edition.validation_notes[:600]}", flush=True)
        return None
    with EditionWriter(edition) as w:
        for p in passages:
            w.add(p)
    REPORT.append({"status": "ingested", "edition_id": edition.edition_id, "work": edition.work_id,
                   "lang": edition.lang, "source": edition.source_id, "passages": edition.stats.get("passages"),
                   "completeness": edition.completeness, "validated": edition.validated,
                   "rights_class": edition.rights_class, "notes": edition.validation_notes})
    print(f"  OK {edition.edition_id}: {edition.stats.get('passages')} passages; validated={edition.validated}; "
          f"{edition.validation_notes[:300]}", flush=True)
    return edition.edition_id
