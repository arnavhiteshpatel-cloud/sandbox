"""The two Bhakti-sūtras in public-domain English, from Internet Archive scans (Google Books copies).
See docs/ingest/BHAKTI_SUTRAS.md.

    narada-bhakti-sutra.en.sturdy               E. T. Sturdy, *Nárada Sútra: an inquiry into love*, London 1896:
                                                the 84 sūtras, ref = sūtra number
    narada-bhakti-sutra.cm.en.sturdy            Sturdy's own "independent commentary" (kind commentary), ref
                                                "<first sūtra of the group>.p<n>"; "intro.p<n>" = his Introduction
    shandilya-bhakti-sutra.en.cowell            E. B. Cowell, *The Aphorisms of Śáṇḍilya, with the commentary of
                                                Swapneśwara*, Calcutta 1878: the 100 aphorisms, ref = number
    shandilya-bhakti-sutra.cm.en.svapneshvara-cowell
                                                Cowell's translation of Svapneśvara's commentary
                                                (commentary-translation), ref "<aphorism>.p<n>"; "0.p<n>" = the
                                                commentary's opening before aphorism 1

Both books are read from the `_djvu.xml` layout file. Sturdy prints the sūtras in smaller type with a hanging
indent, his commentary in body type; Cowell prints each aphorism as a sentence ending "(N)." inside the
commentary and his foot-notes in smaller type at the page foot. Nothing is changed but running heads, page
numbers, scan-library stamps ("Digitized by Google"), end-of-line hyphenation and foot-note separation; OCR errors
stay and are counted. Sturdy quotes Sanskrit in an italic transliteration that the OCR turned into garbage; those
quotation paragraphs are dropped (and counted) when most of their words are not words.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

from ..corpus import Edition, EditionWriter, Passage
from ..paths import corpus_dir, logs_dir
from ..textutil import quote_words
from . import pd_scan_common as c

INGESTER = "ananta.ingest.bhakti_sutras"
STURDY_IA = "nradastraaninqu00sturgoog"
COWELL_IA = "aphorismsilyawi00svapgoog"
STURDY_N = 84
COWELL_N = 100

# hand spot checks (see logs/acq_b/*.spotcheck.txt); filled in after reading the sheets
SPOT = {
    "narada-bhakti-sutra.en.sturdy": {
        "checked": 30, "defective": 11,
        "note": "e.g. 'caimot', 'ftilfil', 'Becanse', 'wbo', 'tmths', 'Vyftsa', 'Nftrada', 'Mend' for 'Friend'"},
    "narada-bhakti-sutra.cm.en.sturdy": {
        "checked": 30, "defective": 19,
        "note": "e.g. 'imiverse', 'diflferent', 'aflTairs', 'Stltras', stray quote marks '**', residual "
                "transliteration garbage in quotations"},
    "shandilya-bhakti-sutra.en.cowell": {
        "checked": 30, "defective": 25,
        "note": "the aphorisms are printed in italics and the OCR damaged most of them: 'Ifow' for 'Now', "
                "'Ood (liwara)' for 'God (Íswara)', 'became' for 'because', 'Sim' for 'Him'"},
    "shandilya-bhakti-sutra.cm.en.svapneshvara-cowell": {
        "checked": 30, "defective": 22,
        "note": "e.g. 'becatise', 'iminterrupted', 'Yishnu', 'haying', 'accompKshed', '^' and '»' marks"},
}
GOOGLE_NOTE = ("The scan is a Google Books copy deposited at the Internet Archive; Google's front page asks for "
               "non-commercial use and no automated querying of Google's own system — a request, not a licence "
               "condition on a public-domain text; the text here was read from the Internet Archive, not Google. "
               "The Google front page and 'Digitized by Google' stamps are not included.")


def _num_token(text: str) -> tuple[set[int], str] | None:
    m = re.match(r"^(\S{1,3}?)[.,;:]?\s+(?=\S)", text)
    if not m:
        return None
    tok = m.group(1).rstrip(".,;:")
    if not tok or not re.search(r"\d", tok):
        return None
    cands = c.num_candidates(tok)
    return (cands, text[m.end():]) if cands else None


def _garbled(text: str, vocab: c.Vocabulary) -> bool:
    words = [w for w in re.findall(r"[^\W\d_]+", text) if len(w) > 1]
    if len(words) < 4:
        return False
    bad = len(c.suspect_tokens(text, vocab))
    return bad / len(words) >= 0.5


def _garbled_line(line: str, vocab: c.Vocabulary) -> bool:
    words = [w for w in re.findall(r"[^\W\d_]+", line) if len(w) > 1]
    if len(words) < 2:
        return False
    return len(c.suspect_tokens(line, vocab)) / len(words) >= 0.5


# ------------------------------------------------------------------------------------------ Sturdy

_STURDY_HEAD = re.compile(r"N\s?\W?A\s?\W?R\s?A\s?D|INQUIRY\s+INTO\s+LOVE|^\W*INTRODUCTION|^\W*\d{1,3}\W*$", re.I)


class SutraParse:
    def __init__(self):
        self.sutras: dict[int, dict] = {}
        self.comments: list[dict] = []      # {"ref_n": int|"intro", "covers": [...], "lines": [...], "page": int}
        self.stats = Counter()
        self.issues: list[str] = []


def _margins(pages: list[list[c.DLine]], body_h: float) -> dict[int, float | None]:
    """Left text margin per page: the smallest left edge with at least three body-type lines starting within
    25 px of it (indented quotations and the sūtras' hanging indents lie to its right); if a page has no such
    cluster, the margin of the previous page of the same parity."""
    out: dict[int, float | None] = {}
    last = {0: None, 1: None}
    for pg in pages:
        if not pg:
            continue
        xs = sorted(l.left for l in pg if len(l.text) >= 25 and l.h >= 0.95 * body_h)
        m = next((x for i, x in enumerate(xs) if i + 2 < len(xs) and xs[i + 2] - x <= 25), None)
        k = pg[0].page % 2
        if m is None:
            m = last[k]
        last[k] = m
        out[pg[0].page] = m
    return out


def parse_sturdy(pages: list[list[c.DLine]], vocab: c.Vocabulary) -> SutraParse:
    out = SutraParse()
    st = out.stats
    hs = sorted(l.h for pg in pages for l in pg if len(l.text) >= 25)
    body_h = hs[len(hs) // 2] if hs else 75.0
    started = intro = False
    expect = 1
    cur_sutra: dict | None = None
    group: list[int] = []
    para: list[str] | None = None
    para_kind = None
    margins = _margins(pages, body_h)

    def flush():
        nonlocal para
        if para and para_kind == "quote":
            # Sturdy prints the Sanskrit of a quotation in italic transliteration above its English; the OCR made
            # garbage of it: drop those lines (most words not words), keep the English
            keep = [ln for ln in para if not _garbled_line(ln, vocab)]
            st["garbled_transliteration_lines_dropped"] += len(para) - len(keep)
            para = keep
        if para:
            text = c.join_lines(para, st)
            ref = group[0] if group else "intro"
            if _garbled(text, vocab):
                st["garbled_transliteration_paragraphs_dropped"] += 1
            else:
                out.comments.append({"ref_n": ref, "covers": list(group), "text": text, "kind": para_kind})
        para = None

    for pg in pages:
        if not pg:
            continue
        lines = list(pg)
        if not intro and any(re.match(r"^\W*INTRODUCTION\.?\s*$", l.text) for l in lines[:2]):
            intro = True                    # the Introduction's own heading (not a running head)
            st["intro_heading"] += 1
            lines = [l for l in lines if not re.match(r"^\W*INTRODUCTION\.?\s*$", l.text)]
        if lines and _STURDY_HEAD.search(lines[0].text) and len(lines[0].text) < 45:
            lines = lines[1:]
            st["running_heads_removed"] += 1
        m = margins.get(pg[0].page)
        prev = None
        for ln in lines:
            t = ln.text.strip()
            if not started:
                if re.match(r"^\W*INTRODUCTION\.?\s*$", t):
                    intro = True
                    st["intro_heading"] += 1
                    continue
                if re.search(r"INQUIRY\s+INTO\s+LOVE", t, re.I) and intro and not _num_token(t):
                    flush()
                    started = True
                    continue
                if not intro or m is None:
                    continue
            if started and re.match(r"^\W*APPENDIX\W*$", t):
                flush()
                return out
            if m is None:
                continue
            indent = ln.left - m
            small = ln.h < 0.95 * body_h
            nt = _num_token(t)
            seq_only = False
            if started and indent > 120 and small and not (nt and expect in nt[0]) and expect <= STURDY_N:
                # a sūtra-styled line whose number the OCR misread ('8L' for 31): accept it from the sequence
                # when the token has as many characters as the expected number
                mt = re.match(r"^(\S{1,3}?)[.,;:]?\s+(?=[A-Z])", t)
                if mt and re.search(r"\d", mt.group(1)) and len(mt.group(1).rstrip(".,;:")) == len(str(expect)):
                    nt = ({expect}, t[mt.end():])
                    seq_only = True
            if started and nt and expect in nt[0] and indent > 120 and small:
                flush()
                if seq_only:
                    st["sutra_numbers_from_sequence"] += 1
                    out.issues.append(f"sūtra {expect}: printed number read as {t.split()[0]!r}; taken from sequence")
                # a new sūtra group starts once the previous group has had its commentary
                if group and out.comments and out.comments[-1]["ref_n"] == group[0]:
                    group = []
                cur_sutra = {"n": expect, "lines": [nt[1]], "left": ln.left, "page": ln.page, "bottom": ln.bottom}
                out.sutras[expect] = cur_sutra
                group.append(expect)
                if min(nt[0]) != expect or len(nt[0]) > 1:
                    st["sutra_numbers_read_from_ocr_variants"] += 1
                expect += 1
                prev = ln
                para_kind = "sutra"
                continue
            if (started and cur_sutra is not None and para_kind == "sutra" and indent > 120 and not nt
                    and ((prev is None and small) or (prev is not None and ln.top - prev.bottom < 60
                                                      and ln.left >= cur_sutra["left"] + 60))):
                cur_sutra["lines"].append(t)            # hanging-indent continuation (also across a page)
                if prev is None:
                    cur_sutra["left"] = ln.left - 100     # coordinates of the new page
                prev = ln
                continue
            # commentary / introduction line
            if len(re.findall(r"[A-Za-z]", t)) < 3 or (len(t) < 45 and _STURDY_HEAD.search(t)
                                                      and re.search(r"\d|SUTRA|INQUIRY", t, re.I)):
                st["specks_or_heads_removed"] += 1
                continue
            kind = "quote" if indent > 140 else "comment"
            new_para = (para is None or para_kind != kind or (kind == "comment" and 60 < indent <= 140)
                        or (prev is not None and ln.top - prev.bottom > 90))
            if new_para:
                flush()
                para = []
                para_kind = kind
            para.append(t)
            prev = ln
    flush()
    return out


# ------------------------------------------------------------------------------------------ Cowell

_COWELL_HEAD = re.compile(r"Aphoris|of\s+S\S{0,3}n\S{0,2}dil|^\W*\d{1,3}\W*$|PREFACE", re.I)
_DIGITIZED = re.compile(r"Digiti[sz]ed\s+by|V3OOQ|Googl", re.I)
# running heads the layout classifier missed because they were merged into a paragraph ('28 The Aphomma',
# 'ofSdndilya. 53')
_COWELL_INLINE_HEAD = re.compile(r"^\W*(?:\d{1,3}\s+The\s+Aph\w*|of\s*S\S{1,8}\.?\s*\d{1,3})\W*$")
_APH_END = re.compile(r"\((\S{1,4})\)\s*[.,]?\s*$")


_DIGIT_CONFUSION = {"5": "56", "6": "65", "3": "38", "8": "83", "1": "17", "7": "71", "0": "09", "9": "90"}


def marker_candidates(tok: str) -> set[int]:
    """Readings of an OCR'd aphorism number: OCR letter-for-digit confusions and the digit confusions
    seen in this scan ('(16)' printed for 15, '(36)' for 35)."""
    import itertools
    out = set(c.num_candidates(tok))
    if tok.isdigit():
        for combo in itertools.product(*[_DIGIT_CONFUSION.get(ch, ch) for ch in tok]):
            out.add(int("".join(combo)))
    return {n for n in out if n > 0}


def choose_markers(markers: list[tuple[int, int, str]], total: int) -> dict[tuple[int, int], tuple[int, str]]:
    """Pick, in order, the marker for each aphorism 1..total: the first later marker that can be read as the
    expected number and is confirmed — it reads exactly so, or one of the next three markers reads as the
    number after it. Returns {(item, line): (number, how)}."""
    chosen: dict[tuple[int, int], tuple[int, str]] = {}
    expect, i = 1, 0
    while expect <= total and i < len(markers):
        found = None
        for k in range(i, len(markers)):
            it, ln, tok = markers[k]
            if expect not in marker_candidates(tok):
                continue
            exact = tok.isdigit() and int(tok) == expect
            nxt = [m for m in markers[k + 1:k + 4]]
            confirmed = exact or expect == total or any(expect + 1 in marker_candidates(t) for _a, _b, t in nxt)
            if confirmed:
                found = (k, "printed" if exact else "read")
                break
        if found is None:
            expect += 1                 # no marker for this number (damaged page): reported as missing
            continue
        k, how = found
        it, ln, tok = markers[k]
        chosen[(it, ln)] = (expect, how)
        expect += 1
        i = k + 1
    return chosen


def parse_cowell(pages: list[list[c.DPara]], body_pitch: float, body_h: float) -> tuple[list[dict], Counter, list]:
    """→ ordered units: {"kind": "aphorism"|"comment"|"note", "n": int, "lines": [...], "page": int}"""
    st = Counter()
    issues = []
    items: list[dict] = []
    started = False

    def is_head(ln: str) -> bool:
        return len(ln) < 45 and bool(_COWELL_HEAD.search(ln) or _DIGITIZED.search(ln))

    done = False
    for page in pages:
        if done:
            break
        c.classify_page(page, body_pitch, body_h, is_head)
        for p in page:
            if p.cls in ("head", "junk"):
                st["running_heads_removed" if p.cls == "head" else "specks_removed"] += 1
                continue
            lines = [ln for ln in p.lines if not _DIGITIZED.search(ln)]
            if len(lines) != len(p.lines):
                st["scan_stamps_removed"] += len(p.lines) - len(lines)
            kept = [ln for ln in lines if not _COWELL_INLINE_HEAD.match(ln)]
            if len(kept) != len(lines):
                st["running_heads_removed"] += len(lines) - len(kept)
                lines = kept
            if not lines:
                continue
            text = " ".join(lines)
            if not started:
                if re.search(r"FIRST\s+CHAPTER|FIEST\s+CHAPTER", text):
                    started = True
                continue
            if re.match(r"^\W*(INDEX|ERRATA|CORRIGENDA)\b", text):
                done = True
                break
            items.append({"kind": "note" if p.cls == "note" else "body", "lines": lines, "page": p.page})
    markers = [(i, j, m.group(1)) for i, it in enumerate(items) if it["kind"] == "body"
               for j, ln in enumerate(it["lines"]) for m in [_APH_END.search(ln)] if m]
    chosen = choose_markers(markers, COWELL_N)
    units: list[dict] = []
    cur_n = 0
    for i, it in enumerate(items):
        if it["kind"] == "note":
            units.append({"kind": "note", "n": cur_n, "lines": it["lines"], "page": it["page"]})
            continue
        buf: list[str] = []
        for j, ln in enumerate(it["lines"]):
            if (i, j) in chosen:
                n, how = chosen[(i, j)]
                m = _APH_END.search(ln)
                # the aphorism begins after the last sentence end before it (or at the paragraph start)
                joined = buf + [ln[:m.start()].rstrip()]
                k = len(joined) - 1
                while k > 0 and not re.search(r"[:.]\s*$", joined[k - 1]):
                    k -= 1
                lead: list[str] = []
                if k == 0:
                    # the OCR makes each line of an (italic) aphorism its own paragraph: take back the preceding
                    # one-line paragraphs that do not end a sentence
                    while (units and units[-1]["kind"] == "comment" and units[-1].get("single")
                           and not re.search(r"[.:;!?][\"'\u2019\u201d]?\s*$", units[-1]["lines"][-1])):
                        lead = units.pop()["lines"] + lead
                        st["aphorism_lines_rejoined"] += 1
                if joined[:k]:
                    units.append({"kind": "comment", "n": cur_n, "lines": joined[:k], "page": it["page"]})
                units.append({"kind": "aphorism", "n": n, "lines": lead + joined[k:], "page": it["page"],
                              "how": how})
                if how != "printed":
                    st["aphorism_numbers_read_from_ocr_variants"] += 1
                    issues.append(f"aphorism {n}: printed number read as ({m.group(1)})")
                cur_n = n
                buf = []
            else:
                buf.append(ln)
        if buf:
            units.append({"kind": "comment", "n": cur_n, "lines": buf, "page": it["page"],
                          "single": len(it["lines"]) == 1})
    if cur_n < COWELL_N:
        issues.append(f"aphorisms found up to {cur_n}")
    return units, st, issues


# ------------------------------------------------------------------------------------------ build

def verbatim_check(rows: list[tuple[str, str]], raw_text: str, k: int = 30, seed: int = 84) -> tuple[int, int, list]:
    norm = " ".join(quote_words(raw_text))
    picks = c.sample(rows, k, seed)
    ok, fails = 0, []
    for ref, t in picks:
        ws = quote_words(t)
        if len(ws) < 6:
            ok += 1
            continue
        wins = [ws[i:i + 5] for i in (0, max(0, len(ws) // 2 - 2), max(0, len(ws) - 5))]
        if all(" ".join(w) in norm for w in wins):
            ok += 1
        else:
            fails.append(ref)
    return ok, len(picks), fails


def _spot_text(eid: str) -> str:
    s = SPOT[eid]
    if not s["checked"]:
        return ""
    return (f"Hand spot check: {s['defective']}/{s['checked']} random passages with visible OCR damage "
            f"({s['note']}). ")


def _scope(eid: str) -> str:
    s = SPOT[eid]
    if s["checked"] and s["defective"] / s["checked"] > 0.1:
        return (f"retrieval=study — kept out of the guide's conversation retrieval: in a hand check of "
                f"{s['checked']} random passages {s['defective']} ({s['defective'] / s['checked']:.0%}) showed OCR "
                f"damage a reader would notice ({s['note']}), so the English is not clean enough to quote. | ")
    return ""


def build_sturdy(offline: bool, out_dir: Path | None, vocab: c.Vocabulary) -> dict:
    meta = c.ia_metadata(STURDY_IA, offline)
    date = c.check_ia_date(meta, 1930)
    url, text, raw = c.ia_text(STURDY_IA, offline=offline)
    imprint = c.check_title_page(text, [r"NARADA", r"STU[RE]DY", r"LONGMANS", r"1896"], chars=12000)
    xurl, _x, xraw = c.ia_text(STURDY_IA, f"{STURDY_IA}_djvu.xml", offline=offline)
    res = parse_sturdy(c.djvu_lines(xraw), vocab)
    st = res.stats
    found = sorted(res.sutras)
    missing = [n for n in range(1, STURDY_N + 1) if n not in res.sutras]
    srows = [(str(n), c.nfc(c.join_lines(res.sutras[n]["lines"], st))) for n in found]
    crows = []
    counts: Counter = Counter()
    for u in res.comments:
        key = "intro" if u["ref_n"] == "intro" else str(u["ref_n"])
        counts[key] += 1
        crows.append((f"{key}.p{counts[key]}", c.nfc(u["text"]), u))
    dr_s = c.defect_rate([t for _r, t in srows], vocab)
    dr_c = c.defect_rate([t for _r, t, _u in crows], vocab)
    v_s = verbatim_check(srows, text)
    v_c = verbatim_check([(r, t) for r, t, _u in crows], text)
    for eid, rows, seed in (("narada-bhakti-sutra.en.sturdy", srows, 1896),
                            ("narada-bhakti-sutra.cm.en.sturdy", [(r, t) for r, t, _u in crows], 1897)):
        c.write_spot_check_sheet(logs_dir() / "acq_b" / f"{eid}.spotcheck.txt", c.sample(rows, 30, seed=seed))

    common = dict(
        lang="en", source_id="internet-archive", source_url=f"https://archive.org/details/{STURDY_IA}",
        license=("Public domain in the US: published London (Longmans, Green) 1896. E. T. Sturdy died 1957: public "
                 "domain in India (life + 60) but NOT yet in life + 70 countries (until 2028). Scan: Internet "
                 f"Archive {STURDY_IA} (Google Books copy, Harvard), marked NOT_IN_COPYRIGHT."),
        rights_class="redistributable", year="1896", author="Edward Toronto Sturdy (1860–1957)",
        attribution=("E. T. Sturdy, Nárada Sútra: An Inquiry into Love (Bhakti-jijnásá), translated from the "
                     f"Sanskrit with an independent commentary, Longmans, Green, London, 1896; OCR text: {url}"),
        ingester=INGESTER, validated=False,
    )
    prov = (f"Source: Internet Archive item {STURDY_IA} (IA date {date}); title page read: " + "; ".join(imprint)
            + f". Raw files: {url} (sha256 {c.sha256(raw)}), {xurl} (sha256 {c.sha256(xraw)}). " + GOOGLE_NOTE)
    e1 = Edition(edition_id="narada-bhakti-sutra.en.sturdy", work_id="narada-bhakti-sutra",
                 title="Nārada Bhakti-sūtra — tr. E. T. Sturdy (Nárada Sútra: An Inquiry into Love, 1896)",
                 kind="translation", ref_system="sūtra number 1–84 (Sturdy's numbering)",
                 completeness="complete" if not missing else "partial", **common)
    e1.validation_notes = (
        f"{len(found)}/{STURDY_N} sūtras found" + (f"; missing {missing}" if missing else "") + ". Sturdy numbers "
        "84 sūtras, the usual count; no Sanskrit edition of the work is held, so no cross-check of numbering. "
        f"Verbatim check: {v_s[0]}/{v_s[1]} passages found word-for-word in the raw OCR text. OCR: "
        f"{dr_s['suspect_tokens']} suspect tokens in {dr_s['tokens']} ({dr_s['suspect_token_rate']:.2%}). "
        + _spot_text(e1.edition_id) + "Not marked validated: uncorrected OCR.")
    e1.notes = (_scope(e1.edition_id) + prov + " Method: the sūtras are the lines set in smaller type with a "
                "hanging indent and a number continuing the count (read with an OCR digit map: '8L.' = 81); "
                f"running heads ({st['running_heads_removed']}) removed; hyphenation joined. OCR errors left in "
                "place and flagged in extra.quality.suspect_tokens.")
    e2 = Edition(edition_id="narada-bhakti-sutra.cm.en.sturdy", work_id="narada-bhakti-sutra",
                 title="Sturdy's commentary on the Nārada Bhakti-sūtra (Nárada Sútra: An Inquiry into Love, 1896)",
                 kind="commentary", commentary_on="narada-bhakti-sutra",
                 ref_system=("<first sūtra of the group commented on>.p<n> (Sturdy comments on groups of sūtras; "
                             "extra.covers lists the group); intro.p<n> = his Introduction"),
                 completeness="complete" if not missing else "partial", **common)
    e2.validation_notes = (
        f"{len(crows)} paragraphs. Verbatim check: {v_c[0]}/{v_c[1]} found word-for-word in the raw OCR. OCR: "
        f"{dr_c['suspect_tokens']} suspect tokens in {dr_c['tokens']} ({dr_c['suspect_token_rate']:.2%}). "
        + _spot_text(e2.edition_id) + "Not marked validated: uncorrected OCR.")
    e2.notes = (_scope(e2.edition_id) + prov + " Sturdy's commentary is his own modern exposition (Advaita "
                "Vedānta in the manner of Vivekananda, to whom the book is dedicated), not a traditional "
                "commentary. Quoted verses (Gītā, Upaniṣads, Purāṇas) are kept as paragraphs of the commentary; "
                "his italic transliterations of the Sanskrit of those quotations came out of the OCR as garbage and "
                f"are dropped ({st['garbled_transliteration_paragraphs_dropped']} paragraphs where most words are "
                "not words). The dedication and the Appendix (newspaper reports on Vivekananda) are not included.")

    with EditionWriter(e1, out_dir) as w:
        for ref, t in srows:
            ex = {"leaf": res.sutras[int(ref)]["page"]}
            sus = c.suspect_tokens(t, vocab)
            if sus:
                ex["quality"] = {"suspect_tokens": sus[:30]}
            w.add(Passage(ref=ref, text=t, path=[f"Sūtra {ref}"], kind="verse",
                          ref_label=f"Nārada Bhakti-sūtra (Sturdy) {ref}", extra=ex))
    with EditionWriter(e2, out_dir) as w:
        for ref, t, u in crows:
            ex: dict = {}
            if u["covers"]:
                ex["covers"] = [str(n) for n in u["covers"]]
            if u["kind"] == "quote":
                ex["block_quote"] = True
            sus = c.suspect_tokens(t, vocab)
            if sus:
                ex["quality"] = {"suspect_tokens": sus[:30]}
            head = "Introduction" if ref.startswith("intro") else (
                f"On sūtra{'s' if len(u['covers']) > 1 else ''} {u['covers'][0]}"
                + (f"–{u['covers'][-1]}" if len(u["covers"]) > 1 else ""))
            w.add(Passage(ref=ref, text=t, path=[head], kind="commentary",
                          ref_label=f"Sturdy on Nārada Bhakti-sūtra {ref}", extra=ex))
    return {"sturdy": {"sutras": len(found), "missing": missing, "comment_paragraphs": len(crows),
                       "stats": dict(st), "defect_sutras": dr_s, "defect_comment": dr_c,
                       "verbatim": [v_s, v_c]}}


def build_cowell(offline: bool, out_dir: Path | None, vocab: c.Vocabulary) -> dict:
    meta = c.ia_metadata(COWELL_IA, offline)
    date = c.check_ia_date(meta, 1930)
    url, text, raw = c.ia_text(COWELL_IA, offline=offline)
    imprint = c.check_title_page(text, [r"APHORISMS", r"COWELL", r"ASIATIC SOCIETY OF BENGAL", r"1878"],
                                 chars=12000)
    xurl, _x, xraw = c.ia_text(COWELL_IA, f"{COWELL_IA}_djvu.xml", offline=offline)
    pages = c.djvu_pages(xraw)
    bp, bh = c.body_metrics(pages)
    units, st, issues = parse_cowell(pages, bp, bh)
    aph = {u["n"]: c.nfc(c.join_lines(u["lines"], st)) for u in units if u["kind"] == "aphorism"}
    missing = [n for n in range(1, COWELL_N + 1) if n not in aph]
    crows = []
    counts: Counter = Counter()
    notes_by_ref: dict[str, list[str]] = {}
    last_ref = None
    for u in units:
        if u["kind"] == "comment":
            key = str(u["n"])
            counts[key] += 1
            last_ref = f"{key}.p{counts[key]}"
            crows.append((last_ref, c.nfc(c.join_lines(u["lines"], st)), u))
        elif u["kind"] == "note":
            st["footnote_paragraphs"] += 1
            if last_ref:
                notes_by_ref.setdefault(last_ref, []).append(c.nfc(c.join_lines(u["lines"], st)))
    arows = [(str(n), aph[n]) for n in sorted(aph)]
    dr_a = c.defect_rate([t for _r, t in arows], vocab)
    dr_c = c.defect_rate([t for _r, t, _u in crows], vocab)
    v_a = verbatim_check(arows, text)
    v_c = verbatim_check([(r, t) for r, t, _u in crows], text)
    for eid, rows, seed in (("shandilya-bhakti-sutra.en.cowell", arows, 1878),
                            ("shandilya-bhakti-sutra.cm.en.svapneshvara-cowell", [(r, t) for r, t, _u in crows],
                             1879)):
        c.write_spot_check_sheet(logs_dir() / "acq_b" / f"{eid}.spotcheck.txt", c.sample(rows, 30, seed=seed))
    common = dict(
        lang="en", source_id="internet-archive", source_url=f"https://archive.org/details/{COWELL_IA}",
        license=("Public domain: published Calcutta (Asiatic Society of Bengal, Bibliotheca Indica) 1878 — public "
                 "domain in the US (before 1931); E. B. Cowell died 1903 — public domain in India and in life + 70 "
                 f"countries. Scan: Internet Archive {COWELL_IA} (Google Books copy), marked NOT_IN_COPYRIGHT."),
        rights_class="redistributable", year="1878",
        attribution=("E. B. Cowell (tr.), The Aphorisms of Śáṇḍilya, with the Commentary of Swapneśwara, or, The "
                     "Hindu Doctrine of Faith, Bibliotheca Indica, Asiatic Society of Bengal, Calcutta, 1878; OCR "
                     f"text: {url}"),
        ingester=INGESTER, validated=False,
    )
    prov = (f"Source: Internet Archive item {COWELL_IA} (IA date {date}); title page read: " + "; ".join(imprint)
            + f". Raw files: {url} (sha256 {c.sha256(raw)}), {xurl} (sha256 {c.sha256(xraw)}). " + GOOGLE_NOTE)
    e1 = Edition(edition_id="shandilya-bhakti-sutra.en.cowell", work_id="shandilya-bhakti-sutra",
                 title="Śāṇḍilya Bhakti-sūtra — tr. E. B. Cowell (The Aphorisms of Śáṇḍilya, 1878)",
                 kind="translation", ref_system="aphorism number 1–100 (Cowell / Ballantyne's edition)",
                 author="Edward Byles Cowell (1826–1903), tr.",
                 completeness="complete" if not missing else "partial", **common)
    e1.validation_notes = (
        f"{len(aph)}/{COWELL_N} aphorisms found" + (f"; missing {missing}" if missing else "") + ". Each aphorism "
        "is the sentence Cowell ends with its number '(N).'; where it starts is taken from the preceding sentence "
        "end, so an aphorism can include a short introductory clause of the commentary. "
        f"Verbatim check: {v_a[0]}/{v_a[1]} passages found word-for-word in the raw OCR. OCR: "
        f"{dr_a['suspect_tokens']} suspect tokens in {dr_a['tokens']} ({dr_a['suspect_token_rate']:.2%}). "
        + _spot_text(e1.edition_id) + ("Issues: " + "; ".join(issues) + ". " if issues else "")
        + "Not marked validated: uncorrected OCR.")
    e1.notes = (_scope(e1.edition_id) + prov + " Cowell's square brackets (words he supplies) are part of his "
                "translation and kept.")
    e2 = Edition(edition_id="shandilya-bhakti-sutra.cm.en.svapneshvara-cowell", work_id="shandilya-bhakti-sutra",
                 title="Svapneśvara's commentary on the Śāṇḍilya Bhakti-sūtra — tr. E. B. Cowell (1878)",
                 kind="commentary-translation", commentary_on="shandilya-bhakti-sutra",
                 ref_system="<aphorism>.p<n> (paragraphs of the commentary following aphorism N; 0.p<n> = before "
                            "aphorism 1)",
                 author="Svapneśvara; tr. E. B. Cowell (1826–1903)",
                 completeness="complete" if not missing else "partial", **common)
    e2.validation_notes = (
        f"{len(crows)} paragraphs; {st['footnote_paragraphs']} foot-note paragraphs (Cowell's) kept in "
        f"extra.footnotes. Verbatim check: {v_c[0]}/{v_c[1]} found word-for-word in the raw OCR. OCR: "
        f"{dr_c['suspect_tokens']} suspect tokens in {dr_c['tokens']} ({dr_c['suspect_token_rate']:.2%}). "
        + _spot_text(e2.edition_id) + "Not marked validated: uncorrected OCR.")
    e2.notes = (_scope(e2.edition_id) + prov + " Method: body text and foot-notes told apart by type size "
                f"(pd_scan_common.classify_page); running heads ({st['running_heads_removed']}) and 'Digitized by "
                f"Google' stamps ({st['scan_stamps_removed']}) removed; hyphenation joined. Devanagari in the "
                "foot-notes is OCR garbage and stays as it is inside the notes (not in the commentary text). "
                "Cowell's Preface is not included.")
    with EditionWriter(e1, out_dir) as w:
        for ref, t in arows:
            ex: dict = {}
            sus = c.suspect_tokens(t, vocab)
            if sus:
                ex["quality"] = {"suspect_tokens": sus[:30]}
            w.add(Passage(ref=ref, text=t, path=[f"Aphorism {ref}"], kind="verse",
                          ref_label=f"Śāṇḍilya Bhakti-sūtra (Cowell) {ref}", extra=ex))
    with EditionWriter(e2, out_dir) as w:
        for ref, t, u in crows:
            ex = {"leaf": u["page"]}
            if ref in notes_by_ref:
                ex["footnotes"] = notes_by_ref[ref]
            sus = c.suspect_tokens(t, vocab)
            if sus:
                ex["quality"] = {"suspect_tokens": sus[:30]}
            n = ref.split(".")[0]
            w.add(Passage(ref=ref, text=t, path=["Opening" if n == "0" else f"On aphorism {n}"],
                          kind="commentary", ref_label=f"Svapneśvara on Śāṇḍilya {ref}", extra=ex))
    return {"cowell": {"aphorisms": len(aph), "missing": missing, "comment_paragraphs": len(crows),
                       "stats": dict(st), "issues": issues, "defect_aph": dr_a, "defect_comment": dr_c,
                       "verbatim": [v_a, v_c]}}


def build(offline: bool = False, out_dir: Path | None = None) -> dict:
    vocab = c.Vocabulary.from_corpus(corpus_dir(), c.VOCAB_EDITIONS)
    rep = {}
    rep.update(build_sturdy(offline, out_dir, vocab))
    rep.update(build_cowell(offline, out_dir, vocab))
    return rep


def run(offline: bool = False) -> list[str]:
    rep = build(offline)
    (logs_dir() / "acq_b").mkdir(parents=True, exist_ok=True)
    (logs_dir() / "acq_b" / "bhakti_sutras.report.json").write_text(
        json.dumps(rep, ensure_ascii=False, indent=1, default=list), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False)[:3000])
    return list(SPOT)


if __name__ == "__main__":
    run(offline="--offline" in sys.argv)
