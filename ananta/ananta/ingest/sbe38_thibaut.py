"""G. Thibaut, *The Vedânta-Sûtras with the Commentary by Saṅkarâkârya, Part II* (Sacred Books of the East 38,
Oxford 1896) — Adhyāya II.3 to IV.4 — from Internet Archive OCR (item `mlbd.sacredbooksofeas0038unse`, a
facsimile reprint by Motilal Banarsidass of the 1896 Oxford text; only the translation is used, not the reprint's
front matter).

Part I (SBE 34, 1.1–2.2) comes from Project Gutenberg #16295 via ananta.ingest.sacred_vedic.ingest_thibaut. This
module extends the editions that writes — `brahma-sutra.en.thibaut-shankara` (sūtras) and
`brahma-sutra.cm.en.thibaut-shankara` (commentary paragraphs + translator's notes) — with the same ref system:

* sūtra `<adhyāya>.<pāda>.<sūtra>`; commentary `<sūtra ref>.p<n>`; matter before the first sūtra of a pāda
  `<adhyāya>.<pāda>.0.p<n>`; translator's notes `<paragraph ref>.n<k>`.

The Part II sūtras extend the sūtra edition. The Part II commentary (OCR, ~13% of passages seriously damaged) is
written as its own study-scope edition `brahma-sutra.cm.en.thibaut-shankara-sbe38`, so that the proofread Part I
commentary keeps its conversation scope.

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
_SIGNATURE = re.compile(r"^(?:[\[(]\d+[\])]\s*[A-Z]{1,2}\s*\d?|[A-Z]{1,2}\s?\d)$")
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


_LOOSE = re.compile(r"^\S{0,3}\s?[.,]\s+(?=\S)")


def _vals(tok: str) -> set[int]:
    t = tok.replace("I", "1").replace("l", "1").replace("O", "0")
    return {int(t)} if t.isdigit() else set()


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
    # pass 1: events per pāda
    padas: dict[str, list[dict]] = {}
    order: list[str] = []
    adh = pada = 0
    cur: list | None = None
    for pg in pages:
        k = len(pg)
        while k > 0 and (_FN_MARK.match(pg[k - 1][1][0]) or _long(pg[k - 1][1]) and k < len(pg)) \
                and not _SUTRA.match(pg[k - 1][1][0]) and not _PADA_HEAD.match(pg[k - 1][1][0]):
            k -= 1
        while k < len(pg) and not _FN_MARK.match(pg[k][1][0]):
            k += 1          # the zone must start with a mark
        body, notes = pg[:k], pg[k:]
        st["footnote_blocks"] += len(notes)
        first = True
        last_ev = None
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
                        key = f"{adh}.{pada}"
                        cur = padas.setdefault(key, [])
                        order.append(key)
                    st["headings"] += 1
                else:
                    st["invocation_lines_dropped"] += 1
                j += 1
            bl = bl[j:]
            if not bl:
                first = False
                continue
            if cur is None:
                st["lines_before_first_pada"] += len(bl)
                continue
            # OCR debris run into the top of a block ('te Seal el a a s' above a sūtra)
            while len(bl) > 1 and not _SUTRA.match(bl[0]) and (
                    ia_ocr.deva_garbage(bl[0], vocab) or len(bl[0]) < 30 and _SUTRA.match(bl[1])):
                bl = bl[1:]
                st["debris_lines_dropped"] += 1
            m = _SUTRA.match(bl[0])
            ev = {"at": at, "lines": bl, "first": first, "notes": [], "m": m,
                  "vals": _vals(m.group(1)) if m else set(), "n": None, "how": ""}
            cur.append(ev)
            last_ev = ev
            first = False
        if notes:
            if last_ev is None:
                st["notes_unattached"] += len(notes)
            else:
                last_ev["notes"].extend(bl for _, bl in notes)
    # pass 2: sūtra numbers per pāda
    for key in order:
        evs = padas[key]
        cands = [e for e in evs if e["vals"]]
        for e, (v, how) in zip(cands, ia_ocr.number_chain([(e["vals"], True) for e in cands])):
            if v is not None:
                e["n"], e["how"] = v, how
                if how != "printed":
                    st["sutra_numbers_misread_digit"] += 1
                    P.issues.append(f"{key}: printed {e['m'].group(0).strip()!r} read as {v} (one digit misread; "
                                    f"sequence) at line {e['at'] + 1}")
        acc = [e for e in evs if e["n"] is not None]
        bounds = [(None, 0)] + [(e, e["n"]) for e in acc] + [(None, COUNTS.get(key, 0) + 1)]
        for (a, va), (b, vb) in zip(bounds, bounds[1:]):
            ia = evs.index(a) + 1 if a is not None else 0
            ib = evs.index(b) if b is not None else len(evs)
            between = [e for e in evs[ia:ib] if (e["m"] or _LOOSE.match(e["lines"][0])) and len(e["lines"]) <= 5]
            if vb - va > 1 and len(between) == vb - va - 1:
                for x, e in enumerate(between, start=va + 1):
                    e["n"], e["how"] = x, "by sequence"
                    e["m"] = e["m"] or _LOOSE.match(e["lines"][0])
                    st["sutra_numbers_by_sequence"] += 1
                    P.issues.append(f"{key}: printed {e['lines'][0][:8]!r} read as {x} by sequence (line {e['at'] + 1})")
            elif vb - va > 1:
                P.issues.append(f"{key}: sūtra(s) {', '.join(str(x) for x in range(va + 1, vb))} not found")
        for e in evs:
            if e["m"] and e["n"] is None and e["vals"]:
                st["numbers_out_of_sequence"] += 1
                P.issues.append(f"{key}: printed {e['m'].group(0).strip()!r} at line {e['at'] + 1} out of sequence; "
                                "kept as commentary text")
    # pass 3: build
    for key in order:
        cur_ref = f"{key}.0"
        P.cm.setdefault(cur_ref, [])
        prev_open = False
        evs = padas[key]
        # a sūtra printed over several OCR blocks: continue it until its closing period
        merged = []
        for e in evs:
            prev = merged[-1] if merged else None
            if prev is not None and prev["n"] is not None and e["n"] is None and not e["m"] and \
                    not re.search(r"[.?!]['’\"”)]?$", prev["lines"][-1]) and len(e["lines"]) <= 3 and \
                    sum(len(x) for x in prev["lines"]) < 400:
                prev["lines"] = prev["lines"] + e["lines"]
                prev["notes"] = prev["notes"] + e["notes"]
                st["sutra_blocks_joined"] += 1
                continue
            merged.append(e)
        for e in merged:
            bl = e["lines"]
            if e["n"] is not None:
                ref = f"{key}.{e['n']}"
                P.sutras[ref] = (ia_ocr.join_lines([bl[0][e["m"].end():]] + bl[1:], vocab, st), e["at"])
                cur_ref = ref
                P.cm.setdefault(ref, [])
                prev_open = False
                if e["notes"]:
                    # notes at the foot of a page that ends with a sūtra: attach to its first paragraph later
                    P.cm[ref].append(Para([], e["at"], list(e["notes"])))
                continue
            paras = P.cm[cur_ref]
            if e["first"] and paras and (prev_open or bl[0][:1].islower()) and paras[-1].lines:
                paras[-1].lines.extend(bl)
                paras[-1].notes.extend(e["notes"])
                st["paragraph_rejoins"] += 1
            elif paras and not paras[-1].lines:
                paras[-1].lines.extend(bl)
                paras[-1].notes.extend(e["notes"])
            else:
                paras.append(Para(list(bl), e["at"], list(e["notes"])))
            prev_open = not _TERMINAL.search(bl[-1])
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


# Spot checks (2026-12-05, seeds 20261205 / 20261206):
# * sūtras of Part II, 30 random: 0 seriously defective, 7 with minor OCR damage in transliterations ('Smzti',
#   'prázas'), 23 clean -> fit to quote; they extend brahma-sutra.en.thibaut-shankara (conversation scope).
# * commentary of Part II, 30 random passages (incl. notes): 4/30 (13%) seriously defective (page-top OCR debris,
#   a page-foot note run into the text, paragraph fragments at page breaks), most others with minor damage in
#   italic transliterations ('udgátzz', 'A Zándogya') -> study scope. So that the clean, proofread Part I commentary
#   (Project Gutenberg) keeps its conversation scope, Part II commentary is its own edition CM2_ED.
CM2_ED = "brahma-sutra.cm.en.thibaut-shankara-sbe38"
SPOT_CHECK_SUTRAS = ("Part II sūtras spot-checked (30 random): 0 seriously defective, 7 minor OCR damage in "
                     "transliterated words, 23 clean.")
SPOT_CHECK_CM = ("retrieval=study: uncorrected OCR; spot check of 30 random Part II commentary passages: 4/30 (13%) "
                 "seriously defective (page-top OCR debris, a page-foot note run into the text, paragraph fragments at "
                 "page breaks), most others with minor damage in italic transliterations.")


def _cleanup_note(P: Parsed, sha: str, imprint: str) -> str:
    return (f"IA {IDENT} (SBE 38, Oxford 1896, OCR of the Motilal Banarsidass facsimile; raw text sha256 {sha}; "
            f"imprint read as {imprint!r}): uncorrected OCR — diacritics as OCR'd (á/â, not the Gutenberg e-text's "
            f"slash convention), italic transliterations partly garbled. Mechanical cleanup: running heads "
            f"{P.stats['running_heads']}, signature marks {P.stats['signature_marks']}, debris lines "
            f"{P.stats['debris_lines_dropped']} and 'Reverence to the highest Self' lines "
            f"{P.stats['invocation_lines_dropped']} dropped; {P.stats['footnote_blocks']} page-foot note blocks "
            f"separated (anchored to the paragraph in which the page ends); hyphenation joined "
            f"{P.stats['hyphen_joined']}, compound hyphens kept {P.stats['hyphen_kept']}; paragraphs re-joined across "
            f"pages {P.stats['paragraph_rejoins']}; sūtras printed over several OCR blocks joined "
            f"{P.stats['sutra_blocks_joined']}.")


def merge(text: str, url: str, sha: str, imprint: str, directory: Path | None = None,
          ref_vocab: set | None = None) -> dict:
    """Extend the Part I sūtra edition in `directory` (default: corpus_dir()) with the Part II sūtras and write the
    Part II commentary as CM2_ED. Idempotent: Part II passages already present are replaced."""
    import json
    d = directory or corpus_dir()
    L = _lines(text)
    vocab = ia_ocr.Vocab(L, ref_vocab)
    P = parse(text, vocab)
    main_new, cm_new = passages(P, vocab, url)
    found = Counter(r.rsplit(".", 1)[0] for r in P.sutras)
    ok_counts = all(found.get(k, 0) == v for k, v in COUNTS.items())
    missing = [x for x in P.issues if "not found" in x]
    report = {"sutras": len(main_new), "cm": len(cm_new), "per_pada": dict(found), "issues": P.issues,
              "stats": dict(P.stats), "_parsed": P}
    cleanup = _cleanup_note(P, sha, imprint)
    vnote = (f"; Part II (SBE 38 OCR): sūtras per pāda {dict(found)} vs Śaṅkara's division {COUNTS} -> "
             f"{'all match' if ok_counts else 'DIFFERENCES'}; numbering issues {len(P.issues)}"
             + (f": {'; '.join(P.issues[:14])}" if P.issues else ""))
    # ---- sūtra edition: Part I (PG) + Part II
    meta_p, data_p = d / f"{MAIN_ED}.meta.json", d / f"{MAIN_ED}.jsonl.gz"
    if not meta_p.exists():
        raise FileNotFoundError(f"{MAIN_ED}: Part I edition not found in {d}; run sacred_vedic.ingest_thibaut first")
    meta = json.loads(meta_p.read_text(encoding="utf-8"))
    old = [r for r in iter_passages(data_p) if ".".join(r["ref"].split(".")[:2]) in PART_I_PADAS]
    meta.pop("stats", None)
    meta.pop("ingested_at", None)
    meta.update(
        title=meta["title"].split(" (SBE 34, 1890")[0] + " (SBE 34, 1890; SBE 38, 1896)",
        license=meta.get("license", "").split(" Part II (Adhyāya 2.3–4.4)")[0] + " " + LICENSE_II,
        attribution=meta.get("attribution", "").split("; Part II:")[0]
        + "; Part II: SBE 38 (1896), OCR text from the Internet Archive (item mlbd.sacredbooksofeas0038unse)",
        notes=meta.get("notes", "").split(" Part II (2.3–4.4) added by")[0]
        + f" Part II (2.3–4.4) added by {INGESTER} from " + cleanup + " " + SPOT_CHECK_SUTRAS,
        validation_notes=meta.get("validation_notes", "").split("; Part II (SBE 38 OCR)")[0] + vnote,
        completeness="complete" if ok_counts else "partial",
        validated=bool(meta.get("validated")) and ok_counts and not missing,
        ingester=meta.get("ingester", "").split(" + ")[0] + " + " + INGESTER,
    )
    with EditionWriter(Edition(**meta), d) as w:
        for r in old:
            w.add(Passage(ref=r["ref"], text=r["text"], path=r["path"], kind=r["kind"],
                          ref_label=r.get("ref_label", ""), extra=r.get("extra", {})))
        for p in main_new:
            w.add(p)
    report[MAIN_ED] = len(old) + len(main_new)
    # ---- Part II commentary: its own (study) edition
    cm_meta = json.loads((d / f"{CM_ED}.meta.json").read_text(encoding="utf-8")) if (d / f"{CM_ED}.meta.json").exists() else {}
    ed = Edition(
        edition_id=CM2_ED, work_id="brahma-sutra",
        title="Śaṅkara's Brahmasūtra-bhāṣya, Part II (2.3–4.4) — tr. G. Thibaut (SBE 38, 1896)", lang="en",
        kind="commentary-translation", source_id="internet-archive", source_url=url, license=LICENSE_II,
        rights_class="redistributable",
        attribution="George Thibaut (tr.), The Vedânta-Sûtras with the Commentary by Śaṅkarâkârya, Part II (Sacred "
                    "Books of the East, vol. 38), Oxford 1896; OCR text from the Internet Archive (item "
                    "mlbd.sacredbooksofeas0038unse)",
        ref_system=cm_meta.get("ref_system", "adhyāya.pāda.sūtra.p<n>; <adhyāya>.<pāda>.0.p<n> = before the first "
                                             "sūtra of a pāda; .n<k> = translator's notes"),
        author="Śaṅkara, tr. G. Thibaut", year="1896", commentary_on="brahma-sutra", script="Latn",
        completeness="complete" if ok_counts and not missing else "partial", validated=False,
        validation_notes=vnote.lstrip("; ") + f"; translator's notes {P.stats['notes']} (page-anchored)",
        notes=("Continues brahma-sutra.cm.en.thibaut-shankara (Part I, SBE 34, Project Gutenberg) with the same refs. "
               "Where a sūtra number was not found, its sūtra and commentary stay inside the preceding sūtra's "
               "commentary. " + cleanup + " " + SPOT_CHECK_CM),
        ingester=INGESTER)
    with EditionWriter(ed, d) as w:
        for p in cm_new:
            w.add(p)
    report[CM2_ED] = len(cm_new)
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
