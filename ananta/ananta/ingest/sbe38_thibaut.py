"""G. Thibaut, *The Vedânta-Sûtras with the Commentary by Saṅkarâkârya, Part II* (Sacred Books of the East 38,
Oxford 1896) — Adhyāya II.3 to IV.4 — from Internet Archive OCR (item `mlbd.sacredbooksofeas0038unse`, a
facsimile reprint by Motilal Banarsidass of the 1896 Oxford text; only the translation is used, not the reprint's
front matter).

Part I (SBE 34, 1.1–2.2) comes from Project Gutenberg #16295 via ananta.ingest.sacred_vedic.ingest_thibaut. This
module *extends* the two editions that writes — `brahma-sutra.en.thibaut-shankara` (sūtras) and
`brahma-sutra.cm.en.thibaut-shankara` (commentary paragraphs + translator's notes) — with the same ref system:

* sūtra `<adhyāya>.<pāda>.<sūtra>`; commentary `<sūtra ref>.p<n>`; matter before the first sūtra of a pāda
  `<adhyāya>.<pāda>.0.p<n>`; translator's notes `<paragraph ref>.n<k>`.

Cleanup is deterministic and recorded: running heads ('184 VEDANTA-SÜTRAS.', 'III ADHYÂYA, 3 PÂDA, 1. 185'),
signature marks ('[38] B', 'B2') and OCR debris lines dropped; page-foot notes separated (their anchor is the
paragraph in which the page ends: the OCR does not keep the superscript marks reliably); hyphenation across lines
joined; paragraphs split by a page break re-joined. Sūtra numbers are accepted only in sequence within a pāda.
OCR errors are not corrected. See docs/ingest/SBE38_THIBAUT.md.
"""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import asdict, dataclass, field
from pathlib import Path

from ..corpus import Edition, EditionWriter, Passage, iter_passages
from ..paths import corpus_dir
from . import ia_ocr

INGESTER = "ananta.ingest.sbe38_thibaut"
IDENT = "mlbd.sacredbooksofeas0038unse"
FNAME = "mlbd.sacredbooksofeas0038unse_djvu.txt"
MAIN_ED = "brahma-sutra.en.thibaut-shankara"
CM_ED = "brahma-sutra.cm.en.thibaut-shankara"
PART_I_PADAS = ("1.1", "1.2", "1.3", "1.4", "2.1", "2.2")
# Śaṅkara's sūtra counts (as in ananta.ingest.sacred_vedic.SHANKARA_COUNTS)
COUNTS = {"2.3": 53, "2.4": 22, "3.1": 27, "3.2": 41, "3.3": 66, "3.4": 52, "4.1": 19, "4.2": 21, "4.3": 16,
          "4.4": 22}
LICENSE_II = ("Part II (Adhyāya 2.3–4.4): G. Thibaut (1848–1914), SBE 38, Clarendon Press, Oxford 1896 — public domain "
              "in the US (published 1896) and in India (translator died 1914); text from the Internet Archive OCR of "
              "the Motilal Banarsidass facsimile reprint (item mlbd.sacredbooksofeas0038unse); the reprint's own front "
              "matter is not used.")
ORD = {"first": 1, "second": 2, "third": 3, "fourth": 4}
_PADA_HEAD = re.compile(r"(?i)^(first|second|third|fourth)\s+(adhy\S*|p\S{1,2}da)\.?.{0,4}$")
_RUN_HEAD = re.compile(r"(?i)^(?:\d{1,3}\s+VED.NTA.{0,3}S.TRAS?|[IV]{1,3}\s*ADHY.YA\s*,.*P.DA|.{0,6}VED.NTA.{0,3}S.TRAS\.?\s*\d*$)")
_SIGNATURE = re.compile(r"^(?:\[\d+\]\s*[A-Z]{1,2}\s*\d?|[A-Z]{1,2}\s?\d)$")
_SUTRA = re.compile(r"^([0-9IlO]{1,2})\s?[.,]\s+(?=\S)")
_FN_MARK = re.compile(r"^(?:[!*'’^?†‡§¹²³]|\d{1,2}(?=\s)|[lI](?=\s[A-Z]))")
_TERMINAL = re.compile(r"[.?!:;'’\"”)\]]\s*$")
END = re.compile(r"^INDEX OF QUOTATIONS")


@dataclass
class Para:
    lines: list
    line: int
    notes: list = field(default_factory=list)


@dataclass
class Parsed:
    sutras: dict = field(default_factory=dict)        # ref -> (text, line)
    cm: dict = field(default_factory=dict)            # sutra ref ('2.3.0' for the pāda opening) -> [Para]
    stats: Counter = field(default_factory=Counter)
    issues: list = field(default_factory=list)


def _lines(text: str) -> list[str]:
    return [re.sub(r"[ \t]+", " ", ln).strip() for ln in text.splitlines()]


def _blocks(L: list[str], a: int, b: int) -> list[tuple[int, list[str]]]:
    out, cur, at = [], [], a
    for i in range(a, b):
        if L[i]:
            if not cur:
                at = i
            cur.append(L[i])
        elif cur:
            out.append((at, cur))
            cur = []
    if cur:
        out.append((at, cur))
    return out


def _long(block: list[str]) -> bool:
    return sum(len(x) > 62 for x in block) * 2 > len(block)


def parse(text: str, vocab: ia_ocr.Vocab | None = None) -> Parsed:
    L = _lines(text)
    P = Parsed()
    st = P.stats
    start = next(i for i, s in enumerate(L) if _PADA_HEAD.match(s) and s.upper().startswith("SECOND ADHY"))
    end = next(i for i in range(start, len(L)) if END.match(L[i]))
    vocab = vocab or ia_ocr.Vocab(L[start:end])
    # pages: split at running heads; the page foot (notes) precedes the next head
    pages: list[list[tuple[int, list[str]]]] = [[]]
    for at, bl in _blocks(L, start, end):
        rest = []
        for k, s in enumerate(bl):
            if _RUN_HEAD.match(s) and len(s) < 60:
                st["running_heads"] += 1
                if rest:
                    pages[-1].append((at, rest))
                pages.append([])
                rest = []
                at = at + k + 1
            elif _SIGNATURE.match(s):
                st["signature_marks"] += 1
            else:
                rest.append(s)
        if rest:
            pages[-1].append((at, rest))
    adh = pada = 0
    cur_ref = None
    expected = 1
    prev_open = False
    for pg in pages:
        # page-foot notes: the last run of blocks that start with a note mark (or are in the smaller, longer type)
        k = len(pg)
        while k > 0 and (_FN_MARK.match(pg[k - 1][1][0]) or _long(pg[k - 1][1]) and k < len(pg)) \
                and not _SUTRA.match(pg[k - 1][1][0]) and not _PADA_HEAD.match(pg[k - 1][1][0]):
            k -= 1
        while k < len(pg) and not _FN_MARK.match(pg[k][1][0]):
            k += 1          # the zone must start with a mark
        body, notes = pg[:k], pg[k:]
        if notes:
            st["footnote_blocks"] += len(notes)
        first_in_page = True
        for at, bl in body:
            if len(bl) <= 2 and all(ia_ocr.deva_garbage(x, vocab) for x in bl):
                st["debris_lines_dropped"] += len(bl)
                continue
            j = 0
            while j < len(bl) and (_PADA_HEAD.match(bl[j]) or re.match(r"(?i)^REVERENCE TO.{0,4}THE HIGHEST SELF", bl[j])):
                m = _PADA_HEAD.match(bl[j])
                if m:
                    n = ORD[m.group(1).lower()]
                    if m.group(2).upper().startswith("ADHY"):
                        adh, pada = n, 0
                    else:
                        pada = n
                        cur_ref, expected = f"{adh}.{pada}.0", 1
                        P.cm.setdefault(cur_ref, [])
                    st["headings"] += 1
                else:
                    st["invocation_lines_dropped"] += 1
                j += 1
            bl = bl[j:]
            if not bl:
                first_in_page = False
                continue
            m = _SUTRA.match(bl[0])
            if m and pada:
                v = int(m.group(1).replace("I", "1").replace("l", "1").replace("O", "0"))
                if v == expected or v == expected + 1:
                    if v != expected:
                        P.issues.append(f"{adh}.{pada}: sūtra {expected} not found before line {at + 1}")
                    # the sūtra runs to the end of its OCR block (it is printed in its own paragraph)
                    ref = f"{adh}.{pada}.{v}"
                    P.sutras[ref] = (ia_ocr.join_lines([bl[0][m.end():]] + bl[1:], vocab, st), at)
                    cur_ref, expected = ref, v + 1
                    P.cm.setdefault(ref, [])
                    prev_open = False
                    first_in_page = False
                    continue
                st["numbers_out_of_sequence"] += 1
                P.issues.append(f"{adh}.{pada}: printed {m.group(0).strip()!r} at line {at + 1} out of sequence "
                                f"(expected {expected}); kept as commentary text")
            if cur_ref is None:
                st["lines_before_first_pada"] += len(bl)
                continue
            paras = P.cm[cur_ref]
            if first_in_page and prev_open and paras:
                paras[-1].lines.extend(bl)
                st["paragraph_rejoins"] += 1
            elif first_in_page and paras and bl[0][:1].islower():
                paras[-1].lines.extend(bl)
                st["paragraph_rejoins"] += 1
            else:
                paras.append(Para(list(bl), at))
            prev_open = not _TERMINAL.search(bl[-1])
            first_in_page = False
        if notes and cur_ref is not None:
            tgt = P.cm[cur_ref][-1] if P.cm[cur_ref] else None
            for at, bl in notes:
                if tgt is None:
                    st["notes_unattached"] += 1
                    continue
                tgt.notes.append(bl)
    for key, n in COUNTS.items():
        got = sum(1 for r in P.sutras if r.rsplit(".", 1)[0] == key)
        if got != n:
            P.issues.append(f"{key}: {got} sūtras found, Śaṅkara's division has {n}")
    return P


def _note_text(bl: list[str], vocab, st) -> tuple[str, str]:
    m = _FN_MARK.match(bl[0])
    label = m.group(0) if m else ""
    first = bl[0][m.end():].lstrip() if m else bl[0]
    return label, ia_ocr.join_lines([first] + bl[1:], vocab, st)


def passages(P: Parsed, vocab: ia_ocr.Vocab, url: str) -> tuple[list[Passage], list[Passage]]:
    st = P.stats
    main, cm = [], []
    adh_name = {1: "FIRST", 2: "SECOND", 3: "THIRD", 4: "FOURTH"}

    def path(a, p):
        return ["Brahma-sūtra (Thibaut/Śaṅkara)", f"{adh_name[int(a)]} ADHYÂYA.", f"{adh_name[int(p)]} PÂDA."]

    def key(r):
        return [int(x) for x in r.split(".")]

    for ref in sorted(P.sutras, key=key):
        text, line = P.sutras[ref]
        a, p, s = ref.split(".")
        q = ia_ocr.suspect_tokens(text, vocab)
        main.append(Passage(ref=ref, text=text, path=path(a, p) + [f"Sūtra {s}"], kind="verse",
                            ref_label=f"Brahma-sūtra (Thibaut/Śaṅkara) {ref}",
                            extra={"source_url": url, "source_line": line + 1,
                                   "quality": {"ocr": "uncorrected OCR (SBE 38)", **({"suspect_tokens": q} if q else {})}}))
    note_no = 0
    for sref in sorted(P.cm, key=key):
        a, p, s = sref.split(".")
        for k, para in enumerate(P.cm[sref], start=1):
            pref = f"{sref}.p{k}"
            text = ia_ocr.join_lines(para.lines, vocab, st)
            q = ia_ocr.suspect_tokens(text, vocab)
            cm.append(Passage(ref=pref, text=text, kind="commentary",
                              path=path(a, p) + [f"Sūtra {s}, ¶{k}" if s != "0" else f"Before Sūtra 1, ¶{k}"],
                              ref_label=f"Śaṅkara, Brahmasūtra-bhāṣya (Thibaut) {sref} ¶{k}",
                              extra={"source_url": url, "source_line": para.line + 1,
                                     "quality": {"ocr": "uncorrected OCR (SBE 38)",
                                                 **({"suspect_tokens": q} if q else {})}}))
            for j, bl in enumerate(para.notes, start=1):
                note_no += 1
                label, nt = _note_text(bl, vocab, st)
                cm.append(Passage(ref=f"{pref}.n{j}", text=nt, kind="note", path=path(a, p) + [f"Note {j}"],
                                  ref_label=f"Śaṅkara, Brahmasūtra-bhāṣya (Thibaut) {pref}, note {j}",
                                  extra={"source_url": url, "note_label": label, "anchor_ref": pref,
                                         "anchor": "page foot; attached to the paragraph in which the page ends"}))
    st["notes"] = note_no
    return main, cm


SPOT_CHECK = ""


def merge(text: str, url: str, sha: str, imprint: str, directory: Path | None = None,
          ref_vocab: set | None = None) -> dict:
    """Extend the Part I editions in `directory` (default: corpus_dir()) with Part II. Idempotent: passages of
    Part II already present are replaced."""
    d = directory or corpus_dir()
    L = _lines(text)
    vocab = ia_ocr.Vocab(L, ref_vocab)
    P = parse(text, vocab)
    main_new, cm_new = passages(P, vocab, url)
    found = Counter(r.rsplit(".", 1)[0] for r in P.sutras)
    ok_counts = all(found.get(k, 0) == v for k, v in COUNTS.items())
    gaps = [x for x in P.issues if "not found" in x]
    report = {"sutras": len(main_new), "cm": len(cm_new), "per_pada": dict(found), "issues": P.issues,
              "stats": dict(P.stats), "_parsed": P}
    part_ii_note = (f" Part II (2.3–4.4) added by {INGESTER} from IA {IDENT} (SBE 38, Oxford 1896, OCR of the Motilal "
                    f"Banarsidass facsimile; raw text sha256 {sha}; imprint read as {imprint!r}): uncorrected OCR — "
                    f"diacritics as OCR'd (á/â, not the e-text's slash convention), italic transliterations partly "
                    f"garbled. Mechanical cleanup: running heads {P.stats['running_heads']}, signature marks "
                    f"{P.stats['signature_marks']}, debris lines {P.stats['debris_lines_dropped']} and "
                    f"'Reverence to the highest Self' lines {P.stats['invocation_lines_dropped']} dropped; "
                    f"{P.stats['footnote_blocks']} page-foot note blocks separated (anchored to the paragraph in which "
                    f"the page ends); hyphenation joined {P.stats['hyphen_joined']}, compound hyphens kept "
                    f"{P.stats['hyphen_kept']}; paragraphs re-joined across pages {P.stats['paragraph_rejoins']}. "
                    + SPOT_CHECK)
    vnote = (f"; Part II (SBE 38 OCR): sūtras per pāda {dict(found)} vs Śaṅkara's division {COUNTS} -> "
             f"{'all match' if ok_counts else 'DIFFERENCES'}; numbering issues {len(P.issues)}"
             + (f": {'; '.join(P.issues[:12])}" if P.issues else ""))
    for eid, new in ((MAIN_ED, main_new), (CM_ED, cm_new)):
        meta_p = d / f"{eid}.meta.json"
        data_p = d / f"{eid}.jsonl.gz"
        if not meta_p.exists():
            raise FileNotFoundError(f"{eid}: Part I edition not found in {d}; run sacred_vedic.ingest_thibaut first")
        import json
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
        old = [r for r in iter_passages(data_p) if ".".join(r["ref"].split(".")[:2]) in PART_I_PADAS]
        meta.pop("stats", None)
        meta.pop("ingested_at", None)
        vn = meta.get("validation_notes", "").split("; Part II (SBE 38 OCR)")[0]
        notes = meta.get("notes", "").split(" Part II (2.3–4.4) added by")[0]
        lic = meta.get("license", "").split(" Part II (Adhyāya 2.3–4.4)")[0]
        meta.update(
            title=meta["title"].replace("(SBE 34, 1890)", "(SBE 34, 1890; SBE 38, 1896)"),
            license=lic + " " + LICENSE_II,
            attribution=meta.get("attribution", "").split("; Part II:")[0]
            + "; Part II: SBE 38 (1896), OCR text from the Internet Archive (item mlbd.sacredbooksofeas0038unse)",
            notes=notes + part_ii_note,
            validation_notes=vn + vnote,
            completeness="complete" if ok_counts and meta.get("completeness") == "partial" else meta.get("completeness"),
            validated=bool(meta.get("validated")) and ok_counts and not gaps,
            ingester=meta.get("ingester", "").split(" + ")[0] + " + " + INGESTER,
        )
        ed = Edition(**meta)
        with EditionWriter(ed, d) as w:
            for r in old:
                w.add(Passage(ref=r["ref"], text=r["text"], path=r["path"], kind=r["kind"],
                              ref_label=r.get("ref_label", ""), extra=r.get("extra", {})))
            for p in new:
                w.add(p)
        report[eid] = len(old) + len(new)
    return report


def run(directory: Path | None = None) -> dict:
    meta = ia_ocr.ia_metadata(IDENT)["metadata"]
    if "1896" not in str(meta.get("date", "")) and "1896" not in str(meta.get("year", "")):
        raise ValueError(f"{IDENT}: metadata date {meta.get('date')!r} is not 1896")
    url, text, sha = ia_ocr.ia_text(IDENT, FNAME)
    imprint = ia_ocr.check_imprint(text, r"VEDANTA-S.TRAS\s+PART II[\s\S]{0,120}?GEORGE THIBAUT")
    return merge(text, url, sha, imprint, directory, ref_vocab=ia_ocr.reference_vocab())


if __name__ == "__main__":
    rep = run()
    print({k: v for k, v in rep.items() if not k.startswith("_")})
