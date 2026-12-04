"""Hindu story literature and epic episodes from Project Gutenberg (part of the `gutenberg_epics` run).

Editions (all public-domain English translations, e-texts from the PGLAF mirror):

* kathasaritsagara.en.tawney      Somadeva, Kathāsaritsāgara, tr. C. H. Tawney, Calcutta 1880–1884 (#40588)
* vetala-panchavimshati.en.ryder  Twenty-two Goblins, tr. A. W. Ryder, London/New York 1917 (#52309;
                                  the older transcription #2290 is used as an independent witness)
* hitopadesha.en.arnold           The Book of Good Counsels, tr. Edwin Arnold (1861), as reprinted in
                                  "Hindu Literature", New York: Colonial Press 1900 (#13268)
* mahabharata.en.milman           H. H. Milman, Nala and Damayanti and other poems, Oxford 1835 (#19529):
                                  Nala (Nalopākhyāna), The Brahmin's Lament, The Deluge
* ramayana-valmiki.en.milman      the same volume: The Death of Yajnadatta
* markandeya-purana.en.wortham    Mārkaṇḍeya Purāṇa VII–VIII (Hariścandra), tr. B. Hale Wortham, JRAS 1881 (#7169)

Each parser keeps the printed division numbering, files footnotes under the division of their
first marker (refs `<base>.n<k>`, k = printed note number), and validates the result against the
file's own contents list and an independent rendering (PG HTML edition or an older transcription).
"""
from __future__ import annotations

import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field

from ..corpus import Edition, EditionWriter, Passage, iter_passages
from ..paths import corpus_dir
from ..textutil import quote_key, word_count
from . import gutenberg_common as G

INGESTER = "ananta.ingest.gutenberg_stories"


# --- shared record handling ------------------------------------------------------------------

@dataclass
class Rec:
    ref: str
    base: str
    text: str
    kind: str
    path: list[str]
    line: int
    extra: dict = field(default_factory=dict)
    lang: str | None = None
    label: str = ""


class Book:
    """Collects records in reading order; numbers p/h/tn/c refs per base."""

    def __init__(self, label_prefix: str, marker: re.Pattern):
        self.recs: list[Rec] = []
        self.count: Counter = Counter()
        self.label_prefix = label_prefix
        self.marker = marker

    def add(self, base: str, tag: str, text: str, kind: str, path: list[str], line: int,
            scope=1, keys: list | None = None, lang: str | None = None, **extra) -> Rec:
        """keys: explicit note keys [(key, number)] for the markers in text; by default the markers
        are found with self.marker and keyed (scope, number)."""
        self.count[(base, tag)] += 1
        n = self.count[(base, tag)]
        ref = f"{base}.{tag}{n}" if base else f"{tag}{n}"
        if keys is None:
            keys = [((scope, int(m)), int(m)) for m in self.marker.findall(text)]
        ex = {k: v for k, v in extra.items() if v not in (None, "", [], {})}
        ex["source_line"] = line
        if keys:
            ex["notes"] = [k for _, k in keys]
        r = Rec(ref, base, text, kind, list(path), line, ex, lang=lang)
        r.extra["_scope"] = scope
        r.extra["_keys"] = [key for key, _ in keys]
        self.recs.append(r)
        return r

    def attach_notes(self, notes: list[tuple], note_by: str) -> dict:
        """notes: (key, number, text, line[, extra]). Each note goes after the last record of the base
        that holds its first marker; returns stats."""
        first, anchors = {}, defaultdict(list)
        for r in self.recs:
            for key in r.extra.get("_keys", []):
                first.setdefault(key, r)
                if r.ref not in anchors[key]:
                    anchors[key].append(r.ref)
        by_base, unplaced = defaultdict(list), []
        seen = set()
        for key, k, text, line, *more in notes:
            seen.add(key)
            r = first.get(key)
            if r is None:
                unplaced.append(key)
                continue
            n = Rec(f"{r.base}.n{k}", r.base, text, "note", r.path[:2], line,
                    {"note_number": k, "note_by": note_by, "anchor_refs": anchors[key], "source_line": line,
                     **(more[0] if more else {}), "_scope": r.extra["_scope"]})
            by_base[r.base].append(n)
        last = {}
        for i, r in enumerate(self.recs):
            last[r.base] = i
        out = []
        for i, r in enumerate(self.recs):
            out.append(r)
            if last.get(r.base) == i:
                out.extend(by_base.pop(r.base, []))
        for v in by_base.values():
            out.extend(v)
        self.recs = out
        markers = set(first)
        return {"notes": len(notes), "markers": len(markers), "unplaced_notes": sorted(unplaced),
                "markers_without_note": sorted(markers - seen)}

    def passages(self, scope_name: str | None = None) -> list[Passage]:
        out = []
        for r in self.recs:
            ex = dict(r.extra)
            sc = ex.pop("_scope", None)
            ex.pop("_keys", None)
            if scope_name:
                ex[scope_name] = sc
            out.append(Passage(ref=r.ref, text=r.text, path=r.path, kind=r.kind, lang=r.lang,
                               ref_label=r.label or f"{self.label_prefix} {r.ref}", extra=ex))
        return out


def para_text(p: str) -> str:
    """Prose paragraphs are unwrapped; paragraphs with indented lines keep their line breaks."""
    lines = [ln for ln in p.split("\n") if ln.strip()]
    if len(lines) > 1 and any(ln.startswith("  ") for ln in lines):
        return G.strip_italics(G.verse_lines(p))
    return G.strip_italics(G.unwrap(p))


def is_indented(p: str) -> bool:
    return all(ln.startswith("  ") for ln in p.split("\n") if ln.strip())


def write_edition(e: Edition, passages: list[Passage]) -> list[dict]:
    with EditionWriter(e) as w:
        for p in passages:
            w.add(p)
    return list(iter_passages(corpus_dir() / f"{e.edition_id}.jsonl.gz"))


def basic_checks(recs: list[dict], witness: list[str], rep: dict, folded: bool = False) -> None:
    rep["passages"] = len(recs)
    rep["words"] = sum(word_count(r["text"]) for r in recs)
    rep["kinds"] = dict(Counter(r["kind"] for r in recs))
    rep["empty_passages"] = sum(1 for r in recs if not r["text"].strip())
    rep["boilerplate_hits"] = G.find_boilerplate(r["text"] for r in recs)
    ok, det = G.spot_check(recs, witness, k=10, folded=folded)
    rep["spot_checks"], rep["spot_checks_passed"] = det, ok
    rep["duplicate_refs"] = sum(1 for r in recs if "~" in r["ref"])


def basic_ok(rep: dict) -> bool:
    return (rep["empty_passages"] == 0 and not rep["boilerplate_hits"]
            and rep["spot_checks_passed"] == len(rep["spot_checks"]))


def basic_notes(rep: dict, witness: str) -> str:
    return (f"Spot checks against {witness}: {rep['spot_checks_passed']}/{len(rep['spot_checks'])}. "
            f"Empty passages: {rep['empty_passages']}; boilerplate hits: {len(rep['boilerplate_hits'])}; "
            f"duplicate refs: {rep['duplicate_refs']}.")


def _finish(e, rep, verdict):
    from .gutenberg_epics import _finish as fin
    fin(e, rep, verdict)


def _edition(**kw) -> Edition:
    year, tr, ebooks = kw.pop("year"), kw.pop("translator"), kw.pop("ebooks")
    lic_year = kw.pop("license_year", year)
    return Edition(lang="en", kind="translation", source_id=G.SOURCE_ID,
                   source_url=", ".join(G.ebook_dir(n) for n in ebooks),
                   license=G.license_text(lic_year), rights_class="redistributable",
                   attribution=G.attribution(tr, year, ebooks), author=tr, year=year, ingester=INGESTER, **kw)


# =============================================================================================
# Kathāsaritsāgara — Tawney
# =============================================================================================

KS_EBOOK = 40588
KS_EDITION = "kathasaritsagara.en.tawney"
# Somadeva's own list of the 18 lambakas (Tawney's spelling, chapter I)
KS_BOOKS = ["Kathápíṭha", "Kathámukha", "Lávánaka", "Naraváhanadattajanana", "Chaturdáriká",
            "Madanamanchuká", "Ratnaprabhá", "Súryaprabhá", "Alankáravatí", "Śaktiyaśas", "Velá",
            "Śaśánkavatí", "Madirávatí", "Pancha", "Mahábhisheka", "Suratamanjarí", "Padmávatí",
            "Vishamaśíla"]
_KS_STORY = re.compile(
    r"^(?:(?:The|A) )?(?:Story|story|Tale|tale|History|Episode|Adventures?|adventures|"
    r"Continuation of the adventures|Subsequent adventures)\b|^How (?:the |[A-Z])|"
    r"^(?:The )?[\w\- ]+'s (?:story|account)\b")
_KS_VETALA = re.compile(r"^\(Vetála (\d+)\.?\)$")


def _ks_txt_witness():
    """The plain-text rendering of #40588 (diacritics simplified, notes renumbered per volume) — used as
    the independent witness: its contents list (chapters per book) and its text for spot checks."""
    url, raw = G.fetch_text(KS_EBOOK)
    pg = G.split_pg(KS_EBOOK, url, raw)
    toc, tb = defaultdict(list), None
    for ln in pg.body.split("TRANSLATION OF THE KATH")[0].split("\n"):
        m = re.match(r"^Book ([IVXL]+)\.$", ln.strip())
        if m:
            tb = G.roman_to_int(m.group(1))
        m = re.match(r"^Chapter ([IVXLC]+)\.$", ln.strip())
        if m and tb:
            toc[tb].append(G.roman_to_int(m.group(1)))
    heads = sum(1 for p in re.split(r"\n\s*\n", pg.body) if "\n" not in p.strip()
                and (_KS_VETALA.match(p.strip()) or (len(p.strip()) < 110 and _KS_STORY.match(p.strip()))))
    return pg, toc, heads


def _ks_inline(node, st: dict) -> str:
    out = []
    for ch in node.children:
        if isinstance(ch, str):
            out.append(ch)
            continue
        c = ch.classes()
        if ch.tag == "span" and ("pagenum" in c or "label" in c):
            continue
        if ch.tag == "a" and ("noteref" in c or "pseudonoteref" in c):
            k = ch.text().strip()
            st["keys"].append(((ch.attrs.get("href") or "#")[1:], int(k)))
            out.append(f"[{k}]")
            continue
        if ch.tag == "br":
            out.append(" ")
            continue
        if ch.tag == "span" and "corr" in c:
            t = _ks_inline(ch, st)
            st["corr"].append({"text": _ks_norm(t), "source": ch.attrs.get("title", "")})
            out.append(t)
            continue
        out.append(_ks_inline(ch, st))
    return "".join(out)


def _ks_norm(t: str) -> str:
    t = re.sub(r"\s+", " ", t.replace(" ", " "))
    return re.sub(r" ?  ?", "\n", t).strip()


def _ks_blocks(node, out: list) -> None:
    for ch in node.children:
        if isinstance(ch, str):
            if ch.strip():
                out.append(("text", ch))
            continue
        c, t = ch.classes(), ch.tag
        if t == "div":
            if "lgouter" in c:
                out.append(("lg", ch))
                continue
            kind = ("footnotes" if "footnotes" in c else "book" if "div0" in c else "chapter" if "div1" in c
                    else "story" if "div2" in c else None)
            if kind:
                out.append(("enter", kind, ch))
            _ks_blocks(ch, out)
            if kind:
                out.append(("exit", kind, ch))
        elif t in ("h2", "h3", "p", "hr"):
            out.append((t, ch))
        elif t == "a" and "noteref" in c:
            out.append(("noteref", ch))       # a marker printed after a heading, outside the <h3>
        elif t in ("ul", "ol"):
            out.append(("list", ch))
        elif t == "span":
            continue
        elif t in ("table", "img"):
            out.append(("other", ch))
        else:
            _ks_blocks(ch, out)


def _ks_parse():
    url, h = G.fetch_html(KS_EBOOK)
    dom = G.parse_dom(h)
    books = [n for n in dom.iter() if n.tag == "div" and "div0" in n.classes() and "book" in n.classes()]
    bk = Book("Kathāsaritsāgara (Tawney)", re.compile(r"(?!x)x"))
    chapters, headings, note_blocks, notes, problems = defaultdict(list), [], [], [], []
    ncorr, breaks = 0, 0
    for bnode in books:
        ev = []
        _ks_blocks(bnode, ev)
        book = chap = 0
        bname, stack, fn, cur_note, brk = "", [], False, None, False
        for e in ev:
            typ = e[0]
            if typ == "enter":
                if e[1] == "chapter":
                    stack = []
                elif e[1] == "story":
                    stack.append({"title": "", "note": False})
                elif e[1] == "footnotes":
                    fn = True
                continue
            if typ == "exit":
                if e[1] == "story" and stack:
                    stack.pop()
                elif e[1] == "footnotes":
                    fn = False
                continue
            node = e[1]
            st = {"keys": [], "corr": []}
            if typ == "noteref":
                k = node.text().strip()
                r = bk.recs[-1]
                r.text += f"[{k}]"
                r.extra.setdefault("notes", []).append(int(k))
                r.extra["_keys"].append(node.attrs["href"][1:])
                continue
            if typ == "h2" and book == 0 and "super" in node.classes():
                continue                        # the work's title over Book I
            if typ == "h2":
                t = _ks_norm(_ks_inline(node, st))
                m = re.match(r"^Book ([IVXL]+)\.$", t)
                if m:
                    book = G.roman_to_int(m.group(1))
                    bname = KS_BOOKS[book - 1]
                    continue
                m = re.match(r"^Chapter ([IVXLC]+)\.$", t)
                if m:
                    chap = G.roman_to_int(m.group(1))
                    chapters[book].append(chap)
                    continue
                if t.startswith("Called "):
                    bname = t[7:].rstrip(".")
                    continue
            path = [f"Book {G.int_to_roman(book)} ({bname})",
                    f"Chapter {G.int_to_roman(chap)}" if chap else "Introductory verses"]
            base = f"{book}.{chap}"
            if typ in ("h2", "h3"):
                t = _ks_norm(_ks_inline(node, st))
                if typ == "h3" and stack and re.match(r"^Note\b", t):
                    stack[-1].update(title=t, note=True)
                    note_blocks.append([base, t, 0])
                    continue
                if typ == "h3" and stack:
                    stack[-1]["title"] = re.sub(r"\[\d+\]", "", t).strip().rstrip(".")
                headings.append((base, t))
                ncorr += len(st["corr"])
                bk.add(base, "h", t, "heading", path, node.line, keys=st["keys"], corrections=st["corr"])
                continue
            if typ == "hr":
                if "tb" in node.classes():
                    brk = brk or "section_break_before"
                continue
            if typ in ("other", "text"):
                problems.append(f"{base}: unexpected {typ} block")
                continue
            if typ in ("lg", "list"):
                lines = [_ks_norm(_ks_inline(p, st)) for p in node.iter() if p.tag in ("p", "li")]
                t, lang = "\n".join(x for x in lines if x), node.attrs.get("lang")
            else:
                if "tb" in node.classes():
                    brk = "asterisks_before"     # a line of asterisks printed between paragraphs
                    continue
                t, lang = _ks_norm(_ks_inline(node, st)), None
            if not t and not fn:
                continue
            ncorr += len(st["corr"])
            if fn:
                lab = [n for n in node.iter() if n.tag == "span" and "label" in n.classes()]
                if lab:
                    a = [n for n in lab[0].iter() if n.tag == "a"][0]
                    cur_note = [a.attrs["id"], int(a.text().strip()), t, node.line,
                                {"corrections": list(st["corr"]), "_inner_keys": st["keys"]}]
                    notes.append(cur_note)
                elif cur_note:
                    cur_note[2] = (cur_note[2] + "\n" + t).strip("\n")
                    cur_note[4]["corrections"] += st["corr"]
                else:
                    problems.append(f"{base}: footnote text without label")
                continue
            story = next((x["title"] for x in reversed(stack) if x["title"] and not x["note"]), "")
            in_note = bool(stack and stack[-1]["note"])
            extra = {"corrections": st["corr"]}
            if brk:
                extra[brk] = True
            brk = False
            if typ == "p" and ("trailer" in node.classes() or re.match(r"^\(?Here ends", t)):
                bk.add(base, "c", t, "colophon", path, node.line, keys=st["keys"], **extra)
            elif in_note:
                note_blocks[-1][2] += 1
                bk.add(base, "tn", t, "note", path, node.line, keys=st["keys"], lang=lang,
                       note_title=stack[-1]["title"], note_by="C. H. Tawney (translator)", **extra)
            else:
                bk.add(base, "p", t, "verse" if typ == "lg" else "prose", path + ([story] if story else []),
                       node.line, keys=st["keys"], lang=lang, story=story, **extra)
    for n in notes:
        if not n[4]["corrections"]:
            del n[4]["corrections"]
        if n[4].pop("_inner_keys"):
            problems.append(f"note {n[0]} contains a note marker")
    return url, bk, notes, chapters, headings, note_blocks, problems, ncorr


def ingest_tawney() -> tuple[str, dict]:
    url, bk, notes, chapters, headings, note_blocks, problems, ncorr = _ks_parse()
    nst = bk.attach_notes(notes, "C. H. Tawney (translator)")
    e = _edition(
        edition_id=KS_EDITION, work_id="kathasaritsagara",
        title="The Kathá Sarit Ságara or Ocean of the Streams of Story — translated from the original "
              "Sanskrit by C. H. Tawney",
        translator="C. H. Tawney", year="1880–1884", ebooks=[KS_EBOOK],
        ref_system=("tawney book.chapter.paragraph (Somadeva's 18 lambakas = Tawney's Books I–XVIII, his 124 "
                    "tarangas = Chapters I–CXXIV numbered continuously through the work, as printed)"),
        notes=("Calcutta: Baptist Mission Press, 1880–1884 (Bibliotheca Indica; 2 vols: Books I–IX, X–XVIII). "
               "Source file: PG's HTML edition of #40588 (" + url + "), a TEI-based transcription that keeps the "
               "print's diacritics (ś, ṭ, ḍ, ṇ, ṛ — the plain-text file of the same ebook simplifies them), Greek "
               "in Greek script, the chapter-wise footnotes, and integrates Tawney's addenda and corrigenda; "
               "the transcriber's corrections of printer's errors are applied and each one's source reading is "
               "kept in extra.corrections. extra.source_line is the line in that HTML file. Refs "
               "<book>.<chapter>.p<n> (chapter = Tawney's continuous chapter number); text before the first "
               "chapter of a book is <book>.0.p<n>. Story titles are kind 'heading' (<book>.<chapter>.h<n>, "
               "also the '(Vetála n.)' sub-headings) and are carried in extra.story and the path of the "
               "paragraphs of that story section. Tawney's 'Note' sections at chapter ends are kind 'note' "
               "(<book>.<chapter>.tn<n>, extra.note_title). Footnote markers '[k]' are kept in the text; notes "
               "are numbered per chapter in this edition and filed as <book>.<chapter>.n<k>. Verse quotations "
               "keep their lines (lang set for Latin/Greek). Book names in the path come from Somadeva's list "
               "in chapter I where the book prints none. Front matter, contents, index and the transcriber's "
               "correction table are not ingested. " + G.PG_LICENSE_NOTE))
    recs = write_edition(e, bk.passages())
    pg, toc, txt_heads = _ks_txt_witness()
    rep = {"books": {}, "problems": problems}
    allch = [c for b in sorted(chapters) for c in chapters[b]]
    for b in range(1, 19):
        rep["books"][b] = {"chapters": len(chapters.get(b, [])), "first": min(chapters.get(b, [0])),
                           "last": max(chapters.get(b, [0])), "matches_toc": chapters.get(b) == toc.get(b)}
    rep["total_chapters"] = len(allch)
    rep["chapter_sequence_ok"] = allch == list(range(1, 125))
    rep["toc_matches"] = all(v["matches_toc"] for v in rep["books"].values())
    rep["story_headings"] = len(headings)
    rep["story_headings_txt_heuristic"] = txt_heads
    rep["translator_note_blocks"] = note_blocks
    rep["footnotes"] = nst
    rep["corrections_recorded"] = ncorr
    basic_checks(recs, [pg.body], rep, folded=True)
    fn_ok = not nst["unplaced_notes"] and not nst["markers_without_note"]
    valid = (len(chapters) == 18 and rep["chapter_sequence_ok"] and rep["toc_matches"] and fn_ok
             and not problems and basic_ok(rep))
    notes_txt = (f"18 books, {rep['total_chapters']} chapters (I–CXXIV continuous: {rep['chapter_sequence_ok']}); "
                 f"chapters per book identical to the contents list of the plain-text rendering: {rep['toc_matches']}. "
                 f"{len(headings)} story headings (div2 sections and Vetála sub-headings); {len(note_blocks)} "
                 f"translator's Note sections. Footnotes: {nst['notes']}, every one referenced and every marker "
                 f"resolved: {fn_ok} (unplaced {len(nst['unplaced_notes'])}, markers without note "
                 f"{len(nst['markers_without_note'])}). {ncorr} transcriber corrections recorded with their source "
                 f"readings. Structural problems: {len(problems)}. "
                 + basic_notes(rep, "the plain-text rendering of #40588 (compared without diacritics and digits, "
                                    "since that file strips diacritics and renumbers notes)"))
    _finish(e, rep, ("complete", valid, notes_txt))
    return KS_EDITION, rep


# =============================================================================================
# Vetālapañcaviṃśati — Ryder, Twenty-two Goblins
# =============================================================================================

GOB_EBOOK, GOB_WITNESS = 52309, 2290
GOB_EDITION = "vetala-panchavimshati.en.ryder"
_ORD = ["FIRST", "SECOND", "THIRD", "FOURTH", "FIFTH", "SIXTH", "SEVENTH", "EIGHTH", "NINTH", "TENTH",
        "ELEVENTH", "TWELFTH", "THIRTEENTH", "FOURTEENTH", "FIFTEENTH", "SIXTEENTH", "SEVENTEENTH",
        "EIGHTEENTH", "NINETEENTH", "TWENTIETH", "TWENTY-FIRST", "TWENTY-SECOND"]
_GOB_HEAD = re.compile(r"^(%s) GOBLIN$" % "|".join(_ORD))


def ingest_ryder() -> tuple[str, dict]:
    url, raw = G.fetch_text(GOB_EBOOK)
    pg = G.split_pg(GOB_EBOOK, url, raw)
    paras = G.paragraphs(pg.body, line0=pg.header.count("\n") + 1)
    bk = Book("Twenty-two Goblins (Ryder)", re.compile(r"(?!x)x"))
    base, path, started, units, titles, brk = None, None, False, [], {}, False
    for p in paras:
        s = p.text.strip()
        if s == "INTRODUCTION":
            base, path, started = "intro", ["Introduction"], True
            units.append(base)
            continue
        if not started:
            continue
        if s.startswith("Transcriber's Notes"):  # end of the book
            break
        if re.match(r"^\*(\s+\*)+$", s):          # section break between frame and story
            brk = True
            continue
        if s.startswith("[Illustration"):
            continue
        m = _GOB_HEAD.match(s)
        if m:
            n = _ORD.index(m.group(1)) + 1
            base, path = str(n), [f"{m.group(1).title()} Goblin"]
            units.append(base)
            continue
        if s == "CONCLUSION":
            base, path = "concl", ["Conclusion"]
            units.append(base)
            continue
        if base not in ("intro", "concl") and bk.count[(base, "h")] == 0 and bk.count[(base, "p")] == 0 \
                and s.startswith("_") and s.endswith("_"):
            t = G.strip_italics(G.unwrap(s))
            titles[int(base)] = t
            bk.add(base, "h", t, "heading", path, p.line)
            path = path + [t]
            continue
        kind = "verse" if is_indented(p.text) else "prose"
        text = G.strip_italics(G.verse_lines(p.text) if kind == "verse" else G.unwrap(p.text))
        bk.add(base, "p", text, kind, path, p.line, section_break_before=True if brk else None)
        brk = False
    e = _edition(
        edition_id=GOB_EDITION, work_id="vetala-panchavimshati",
        title="Twenty-two Goblins — translated from the Sanskrit by Arthur W. Ryder",
        translator="Arthur W. Ryder", year="1917", ebooks=[GOB_EBOOK],
        ref_system=("ryder story.paragraph: intro.p<n>, <goblin 1–22>.p<n> (the goblin's italic riddle title is "
                    "<n>.h1), concl.p<n>; Ryder's own story numbering"),
        notes=("London & Toronto: J. M. Dent; New York: E. P. Dutton, 1917 (illustrated by Perham W. Nahl). "
               "Introduction, 22 goblin stories and Conclusion, as published. The e-text does not name the "
               "Sanskrit recension translated; the frame story speaks of 'twenty-two ... puzzle-stories', while "
               "other recensions have 25 vetāla tales (e.g. Kathāsaritsāgara chs. 75–99, Tawney), so the "
               "edition is marked 'partial' relative to the work. Verses (indented in the source) are kind "
               "'verse'. Illustration captions, title pages, the contents list and the transcriber's notes are "
               "not ingested; PG italics markup (_..._) removed. " + G.PG_LICENSE_NOTE))
    recs = write_edition(e, bk.passages())
    rep = {"units": units, "problems": []}
    wurl, wraw = G.fetch_text(GOB_WITNESS)
    wit = G.split_pg(GOB_WITNESS, wurl, wraw).body
    # the older transcription's contents list gives the 22 riddle titles independently
    toc = re.findall(r"^(\d+)\.\s+(.+?)(?=\n\n)", wit.split("TWENTY-TWO GOBLINS\n\nINTRODUCTION")[0], re.M | re.S)
    toc = {int(n): re.sub(r"\s+", " ", t) for n, t in toc}
    rep["titles_vs_2290_contents"] = {n: quote_key(titles.get(n, "")) == quote_key(t) for n, t in toc.items()}
    basic_checks(recs, [wit], rep)
    exp = ["intro"] + [str(i) for i in range(1, 23)] + ["concl"]
    tmatch = len(toc) == 22 and all(rep["titles_vs_2290_contents"].values())
    valid = units == exp and tmatch and basic_ok(rep)
    notes_txt = (f"Introduction + 22 goblin stories + Conclusion present in order: {units == exp}. Riddle titles "
                 f"identical to the contents list of the independent 2000/2009 transcription (#2290): {tmatch}. "
                 f"{rep['kinds']}. " + basic_notes(rep, "the independent transcription #2290")
                 + " Marked 'partial' because other recensions of the work have 25 vetāla tales (e.g. the "
                   "Kathāsaritsāgara version, Tawney chs. 75–99); the e-text does not name Ryder's source.")
    _finish(e, rep, ("partial", valid, notes_txt))
    return GOB_EDITION, rep


# =============================================================================================
# Hitopadeśa — Edwin Arnold, The Book of Good Counsels (from "Hindu Literature", #13268)
# =============================================================================================

HIT_EBOOK = 13268
HIT_EDITION = "hitopadesha.en.arnold"
_HIT_BOOKS = {"THE WINNING OF FRIENDS": 1, "THE PARTING OF FRIENDS": 2, "WAR": 3, "PEACE": 4}
_HIT_NAMES = {0: "Introduction", 1: "Book I — The Winning of Friends", 2: "Book II — The Parting of Friends",
              3: "Book III — War", 4: "Book IV — Peace"}
_SMALL = {"a", "an", "and", "the", "of", "to", "in", "who", "his", "between", "god"}


def titlecase(s: str) -> str:
    out = []
    for i, w in enumerate(s.lower().split()):
        out.append(w if (i and w in _SMALL) else w[:1].upper() + w[1:])
    return " ".join(out)


def _hit_section(text: str) -> tuple[str, str]:
    a = text.index("\nTHE BOOK OF GOOD COUNSELS\n\n       *")
    b = text.index("\nNALA AND DAMAYANTI\n\n[_Selected")
    return text[:a], text[a:b]


def ingest_arnold_hitopadesha() -> tuple[str, dict]:
    url, raw = G.fetch_text(HIT_EBOOK)
    pg = G.split_pg(HIT_EBOOK, url, raw)
    front, sec = _hit_section(pg.body)
    line0 = pg.header.count("\n") + 1 + front.count("\n")
    toc, cur = defaultdict(list), None
    for ln in front.split("\nCONTENTS\n", 1)[1].split("\nNALA AND DAMAYANTI\n")[0].split("\n"):
        if ln.strip() in _HIT_BOOKS:
            cur = _HIT_BOOKS[ln.strip()]
        elif ln.startswith("  ") and cur:
            toc[cur].append(ln.strip())
    bk = Book("Hitopadeśa (Arnold)", re.compile(r"\[(\d+)\]"))
    base, path, story, expect, notes, heads = None, None, "", 1, [], defaultdict(list)
    skip = {"THE BOOK OF GOOD COUNSELS", "SELECTED FROM", "THE HITOPADEŚA",
            "[_Translated from the Sanscrit by Sir Edwin Arnold_]"}
    for p in G.paragraphs(sec, line0=line0):
        s = p.text.strip()
        if s in skip or re.match(r"^\*(\s+\*)+$", s):
            continue
        if s == "TRANSLATOR'S PREFACE":
            base, path = "preface", ["Translator's Preface"]
            continue
        if s == "INTRODUCTION":
            base, path, story = "0", [_HIT_NAMES[0]], ""
            continue
        if s in _HIT_BOOKS:
            n = _HIT_BOOKS[s]
            base, path, story = str(n), [_HIT_NAMES[n]], ""
            continue
        m = re.match(r"^\[(\d+)\]\s", s)
        if m and int(m.group(1)) == expect:
            notes.append(((1, expect), expect, para_text(s[m.end():]), p.line))
            expect += 1
            continue
        if "\n" not in s and s == s.upper() and re.search(r"[A-Z]{3}", s):
            if base == "0":                       # the invocation over the Introduction
                bk.add(base, "h", s, "heading", path, p.line)
                continue
            story = titlecase(s)
            heads[base].append(story)
            bk.add(base, "h", story, "heading", path, p.line, printed=s)
            path = path[:1] + [story]
            continue
        if base == "preface":
            bk.add(base, "p", para_text(p.text), "note", path, p.line, note_by="Edwin Arnold (translator)",
                   front_matter=True)
            continue
        kind = "verse" if is_indented(p.text) else "prose"
        text = G.strip_italics(G.verse_lines(p.text) if kind == "verse" else G.unwrap(p.text))
        bk.add(base, "p", text, kind, path, p.line, story=story)
    nst = bk.attach_notes(notes, "Edwin Arnold (translator) / editor of the 1900 reprint")
    e = _edition(
        edition_id=HIT_EDITION, work_id="hitopadesha",
        title="The Book of Good Counsels, selected from the Hitopadeśa — translated by Sir Edwin Arnold",
        translator="Edwin Arnold", year="1861", license_year="1861; this reprint 1900", ebooks=[HIT_EBOOK],
        ref_system=("arnold book.paragraph: 0 = Introduction (frame story), 1–4 = The Winning of Friends, The "
                    "Parting of Friends, War, Peace (Nārāyaṇa's four books); story titles are <book>.h<n>"),
        notes=("Arnold's translation (London: Smith, Elder, 1861) as reprinted in 'Hindu Literature' (ed. Epiphanius "
               "Wilson, New York: Colonial Press, 1900), pp. of PG ebook #13268; only the Hitopadeśa part of that "
               "anthology is ingested here (its Rāmāyaṇa extracts are Griffith's, ingested in full from #24869; its "
               "Nala is an abridged Arnold selection; its Śakuntalā is out of scope). Arnold calls his version 'a "
               "condensed but faithful transcript' which, like Abul Fazl, abridges the long series of ślokas: "
               "marked 'partial'. Verses (indented in the source) are kind 'verse'; story titles are headings "
               "carried in extra.story and the path. Footnotes '[n]' are numbered through the whole text and filed "
               "as <base>.n<k>. The translator's preface is kind 'note' (preface.p<n>). PG italics markup removed. "
               + G.PG_LICENSE_NOTE))
    recs = write_edition(e, bk.passages())
    rep = {"books": {}, "problems": []}
    for b in range(1, 5):
        got = [h.lower() for h in heads.get(str(b), [])]
        exp = [t.lower() for t in toc.get(b, [])]
        rep["books"][b] = {"stories": len(got), "toc_stories": len(exp),
                           "only_in_text": [h for h in got if h not in exp],
                           "only_in_toc": [h for h in exp if h not in got]}
    rep["footnotes"] = nst
    h = G.fetch_html(HIT_EBOOK)
    basic_checks(recs, [G.html_to_text(h[1])] if h else [sec], rep)
    toc_ok = all(not v["only_in_toc"] for v in rep["books"].values())
    extra_st = {b: v["only_in_text"] for b, v in rep["books"].items() if v["only_in_text"]}
    fn_ok = not nst["unplaced_notes"] and not nst["markers_without_note"]
    valid = toc_ok and fn_ok and basic_ok(rep) and set(heads) >= {"1", "2", "3", "4"}
    notes_txt = (f"Introduction + 4 books; stories per book {', '.join(f'{b}:{v['stories']}' for b, v in rep['books'].items())}; "
                 f"every story in the anthology's contents found: {toc_ok}; titled stories not in the contents "
                 f"list: {extra_st or 'none'}. Footnotes {nst['notes']}, unplaced {len(nst['unplaced_notes'])}, "
                 f"markers without note {len(nst['markers_without_note'])}. " + basic_notes(rep, "PG's HTML edition")
                 + " Abridged by Arnold himself: 'partial'.")
    _finish(e, rep, ("partial", valid, notes_txt))
    return HIT_EDITION, rep


# =============================================================================================
# Milman, Nala and Damayanti and other poems (1835)
# =============================================================================================

MIL_EBOOK = 19529
_MIL_POEMS = {  # heading -> (key, work, label)
    "NALA AND DAMAYANTI.": ("nala", "mahabharata", "Nala and Damayanti (Nalopākhyāna)"),
    "THE DEATH OF YAJNADATTA.": ("yajnadatta", "ramayana-valmiki", "The Death of Yajnadatta"),
    "THE BRAHMIN'S LAMENT.": ("brahmins-lament", "mahabharata", "The Brahmin's Lament"),
    "THE DELUGE.": ("deluge", "mahabharata", "The Deluge"),
}
_MIL_MARK = re.compile(r"\[(\d+)\]")


def _mil_verse(p: str) -> str:
    """Verse lines; a line indented 8+ spaces continues the previous (over-long) line."""
    out = []
    for ln in p.split("\n"):
        if not ln.strip():
            continue
        ind = len(ln) - len(ln.lstrip(" "))
        if out and ind >= 8:
            out[-1] += " " + ln.strip()
        else:
            out.append(ln.strip())
    return G.strip_italics("\n".join(out))


def _mil_parse():
    url, raw = G.fetch_text(MIL_EBOOK)
    pg = G.split_pg(MIL_EBOOK, url, raw)
    body = pg.body
    a = body.index("\nPREFACE.\n")
    b = body.index("\nTHE DESCENT OF THE GANGES.\n\nFIRST PRINTED")
    line0 = pg.header.count("\n") + 1 + body[:a].count("\n")
    paras = G.paragraphs(body[a:b], line0=line0)
    books = {}  # work -> Book
    seen, key, part, pending_omission, notes, expect = Counter(), None, None, False, [], 1
    cantos = defaultdict(list)
    mode, song = "preface", ""
    pre = []
    for p in paras:
        s = p.text.strip()
        if s == "PREFACE.":
            continue
        if mode == "notes" and (s in _MIL_POEMS or s == "NOTES TO"):
            continue
        if s in _MIL_POEMS:
            seen[s] += 1
            key, work, label = _MIL_POEMS[s]
            mode = "intro" if seen[s] == 1 else "poem"
            part, song = None, ""
            bk = books.setdefault(work, Book(f"Milman, {work}", _MIL_MARK))
            continue
        if s.startswith("NOTES ON NALA") or s == "NOTES TO":
            mode = "notes"
            continue
        if mode == "notes":
            m = re.match(r"^\[Footnote (\d+):\s*", s)
            if m and int(m.group(1)) == expect:
                notes.append([expect, s[m.end():], p.line])
                expect += 1
            else:
                notes[-1][1] += "\n\n" + s
            continue
        if mode == "preface":
            pre.append(p)
            continue
        if re.match(r"^\*(\s+\*)+$", s):
            pending_omission = True
            continue
        m = re.match(r"^BOOK ([IVXL]+)\.$", s)
        if m:
            part = str(G.roman_to_int(m.group(1)))
            cantos[key].append(int(part))
            continue
        if s == "EXTRACTS FROM THE MAHABHARATA.":
            continue
        if s == "THIRD SONG.":       # the only song heading printed (the first two are not headed)
            song = "Third Song"
            bk.add(key, "h", s, "heading", [_MIL_POEMS["THE BRAHMIN'S LAMENT."][2]], p.line)
            continue
        label = _MIL_POEMS[[h for h, v in _MIL_POEMS.items() if v[0] == key][0]][2]
        if mode == "intro":
            bk.add(f"{key}.intro", "p", G.strip_italics(G.unwrap(p.text)), "note", [label, "Milman's introduction"],
                   p.line, note_by="H. H. Milman (translator)")
            continue
        unit = {"nala": "Book"}.get(key)
        path = [label] + ([f"{unit} {G.int_to_roman(int(part))}"] if unit else []) + \
            ([song] if key == "brahmins-lament" and song else [])
        base = f"{key}.{part}" if unit else key
        bk.add(base, "p", _mil_verse(p.text), "verse", path, p.line,
               omission_before=True if pending_omission else None)
        pending_omission = False
    return pg, books, pre, notes, cantos


def _mil_note_text(t: str) -> str:
    t = t.rstrip()
    if t.endswith("]"):
        t = t[:-1]
    return "\n\n".join(_mil_verse(x) if is_indented(x) else G.strip_italics(G.unwrap(x))
                       for x in re.split(r"\n\s*\n", t) if x.strip())


def ingest_milman() -> list[tuple[str, dict]]:
    pg, books, pre, notes, cantos = _mil_parse()
    h = G.fetch_html(MIL_EBOOK)
    witness = [G.html_to_text(h[1])] if h else [pg.body]
    all_marks = set()
    for bk in books.values():
        for r in bk.recs:
            all_marks.update(r.extra.get("notes", []))
    out = []
    specs = {
        "mahabharata": ("mahabharata.en.milman",
                        "Nala and Damayanti, The Brahmin's Lament and The Deluge — episodes of the Mahābhārata "
                        "translated into English verse by H. H. Milman",
                        "milman episode.book.paragraph: nala.<book I–XXVI>.p<n> (Bopp's 26 sargas of the "
                        "Nalopākhyāna, Mahābhārata Vana Parva), brahmins-lament.p<n> (Bakavadha, Ādi Parva), "
                        "deluge.p<n> (Matsya episode, Vana Parva); Milman's introductions are <episode>.intro.p<n>",
                        "Three Mahābhārata episodes only (Nala complete in 26 books as in Bopp's text; the Brahmin's "
                        "Lament and the Deluge are extracts, with omissions marked '* * *' in the source and flagged "
                        "extra.omission_before)."),
        "ramayana-valmiki": ("ramayana-valmiki.en.milman",
                             "The Death of Yajnadatta — an episode of the Rāmāyaṇa translated into English verse by "
                             "H. H. Milman",
                             "milman episode.paragraph: yajnadatta.p<n> (Daśaratha's account of the death of the "
                             "ascetic's son, Ayodhyā Kāṇḍa, from Chézy's edition); Milman's introduction is "
                             "yajnadatta.intro.p<n>",
                             "One Rāmāyaṇa episode only."),
    }
    for work, bk in books.items():
        eid, title, rs, scope_note = specs[work]
        mine = {k for r in bk.recs for k in r.extra.get("notes", [])}
        if work == "mahabharata":
            for i, p in enumerate(pre, 1):
                bk.recs.insert(i - 1, Rec(f"preface.p{i}", "preface", G.strip_italics(G.unwrap(p.text)), "note",
                                          ["Preface"], p.line, {"note_by": "H. H. Milman (translator)",
                                                                "front_matter": True, "source_line": p.line,
                                                                "_scope": 1}))
        nst = bk.attach_notes([((1, k), k, _mil_note_text(t), ln) for k, t, ln in notes if k in mine],
                              "H. H. Milman (translator), citing Bopp, Wilson, Kosegarten and others")
        e = _edition(
            edition_id=eid, work_id=work, title=title, translator="Henry Hart Milman", year="1835",
            ebooks=[MIL_EBOOK], ref_system=rs,
            notes=("Oxford: D. A. Talboys, 1835 ('Nala and Damayanti and other poems, translated from the Sanscrit "
                   "into English verse'). " + scope_note + " Verse lines as printed; over-long lines that the "
                   "source wraps onto an indented continuation line are re-joined. Footnote markers '[n]' kept "
                   "in the text (numbered through the volume); notes filed as <base>.n<k>. The volume's essay 'The "
                   "Descent of the Ganges' (reprinted from the Quarterly Review) is not ingested. PG italics "
                   "markup removed. " + G.PG_LICENSE_NOTE))
        recs = write_edition(e, bk.passages())
        rep = {"cantos": {k: v for k, v in cantos.items() if _MIL_POEMS_WORK.get(k) == work}, "footnotes": nst}
        basic_checks(recs, witness, rep)
        fn_ok = not nst["unplaced_notes"] and not nst["markers_without_note"]
        if work == "mahabharata":
            struct_ok = cantos["nala"] == list(range(1, 27))
            st = (f"Nala books I–XXVI all present in order: {struct_ok}; The Brahmin's Lament (only its "
                  f"'THIRD SONG.' is headed in the source) and The Deluge are single units. ")
        else:
            struct_ok = True
            st = "Single episode. "
        valid = struct_ok and fn_ok and basic_ok(rep)
        notes_txt = (st + f"Footnotes {nst['notes']}, unplaced {len(nst['unplaced_notes'])}, markers without note "
                     f"{len(nst['markers_without_note'])}. " + basic_notes(rep, "PG's HTML edition")
                     + " Partial: selected episodes only.")
        _finish(e, rep, ("partial", valid, notes_txt))
        out.append((eid, rep))
    return out


_MIL_POEMS_WORK = {v[0]: v[1] for v in _MIL_POEMS.values()}


# =============================================================================================
# Mārkaṇḍeya Purāṇa VII–VIII (Hariścandra) — B. Hale Wortham, JRAS 1881 (#7169)
# =============================================================================================

MKP_EBOOK = 7169
MKP_EDITION = "markandeya-purana.en.wortham"


def ingest_wortham() -> tuple[str, dict]:
    url, raw = G.fetch_text(MKP_EBOOK)
    pg = G.split_pg(MKP_EBOOK, url, raw)
    paras = G.paragraphs(pg.body, line0=pg.header.count("\n") + 1)
    bk = Book("Mārkaṇḍeya Purāṇa (Wortham)", re.compile(r"(?!x)x"))
    book, seen = None, []
    for p in paras:
        s = p.text.strip()
        m = re.match(r"^BOOK (VII|VIII)\.$", s)
        if m:
            book = G.roman_to_int(m.group(1))
            seen.append(book)
            continue
        if book is None:
            continue                       # title page of the JRAS article, scan credits
        path = [f"Book {G.int_to_roman(book)}"]
        if s == "Mârkandeya Purâna":       # the closing running title
            bk.add(str(book), "c", s, "colophon", path, p.line)
            continue
        text = re.sub(r"__(.+?)__", r"\1", G.verse_lines(p.text))      # __emphasis__ markup of the e-text
        bk.add(str(book), "p", text, "verse", path, p.line)
    e = _edition(
        edition_id=MKP_EDITION, work_id="markandeya-purana",
        title="Translation of the Mârkandeya Purâna, Books VII. VIII. — by the Rev. B. Hale Wortham",
        translator="B. Hale Wortham", year="1881", ebooks=[MKP_EBOOK],
        ref_system=("wortham book.paragraph: 7.p<n>, 8.p<n> (the article's Books VII–VIII = adhyāyas 7–8 of the "
                    "Mārkaṇḍeya Purāṇa, the story of Hariścandra); verse paragraphs as printed"),
        notes=("Journal of the Royal Asiatic Society, New Series vol. XIII (London: Trübner, 1881), art. XIII. "
               "English blank-verse translation of two adhyāyas only: marked 'partial'. The e-text's own "
               "transliteration conventions (e.g. 'Pa.n.du' for Pāṇḍu, 'Harišchandra') are kept as given; its "
               "__emphasis__ markup is removed. The JRAS title page and the scan credits are not ingested. "
               + G.PG_LICENSE_NOTE))
    recs = write_edition(e, bk.passages())
    rep = {"books": seen, "problems": []}
    h = G.fetch_html(MKP_EBOOK)
    basic_checks(recs, [G.html_to_text(h[1]).replace("__", "")] if h else [pg.body], rep)
    valid = seen == [7, 8] and basic_ok(rep)
    notes_txt = (f"Books VII and VIII present: {seen == [7, 8]}. " + basic_notes(rep, "PG's HTML edition")
                 + " Partial: two adhyāyas of the Purāṇa.")
    _finish(e, rep, ("partial", valid, notes_txt))
    return MKP_EDITION, rep


JOBS = [("tawney-kathasaritsagara", ingest_tawney), ("ryder-goblins", ingest_ryder),
        ("arnold-hitopadesha", ingest_arnold_hitopadesha), ("milman", ingest_milman),
        ("wortham-markandeya", ingest_wortham)]
