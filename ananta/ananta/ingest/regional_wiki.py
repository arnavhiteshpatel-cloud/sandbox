"""Regional-language Wikisource ingesters (Marathi, Gujarati, Kannada, Telugu, Hindi/Awadhi).

All pages are read through `/wiki/<Title>?action=raw` (wikitext) or `?action=render` with
`ananta.ingest.fetch.get` (robots.txt-compliant, ≥1 s per host, cached in raw/); see
docs/ingest/REGIONAL.md for the access rules and for what was and was not ingested.

Text is taken exactly as transcribed on Wikisource (markup removed, NFC applied by EditionWriter).
"""
from __future__ import annotations

import json
import re
from collections import Counter, OrderedDict

from ..corpus import Edition, Passage
from .regional_ta import _resolve_seq
from .regional_common import (WS_LICENSE, emit_edition, html_text, skip, ws_raw, ws_render, ws_try, ws_url, ws_content_soup, ws_links,
                              html_to_lines)

ING = "ananta.ingest.regional_wiki"
DEV_DIGITS = str.maketrans("०१२३४५६७८९૦૧૨૩૪૫૬૭૮૯೦೧೨೩೪೫೬೭೮೯౦౧౨౩౪౫౬౭౮౯", "0123456789" * 4)


def num(s: str) -> int:
    return int(s.translate(DEV_DIGITS))


def page_url(lang: str, title: str) -> str:
    return ws_url(lang, title, None)


def wed(lang: str, edition_id: str, work_id: str, title: str, pages: list[str], *, author: str, ref_system: str,
        completeness: str, notes: str = "", year=None, kind: str = "original", script: str | None = None,
        commentary_on: str | None = None) -> Edition:
    urls = [page_url(lang, p) for p in pages]
    return Edition(edition_id=edition_id, work_id=work_id, title=title, lang=lang, kind=kind,
                   source_id=f"wikisource-{lang}",
                   source_url=" ".join(urls[:40]) + (f" … (+{len(urls) - 40} more pages)" if len(urls) > 40 else ""),
                   license=WS_LICENSE.format(lang=lang), rights_class="redistributable",
                   attribution=f"{title}: transcription by Wikisource contributors ({lang}.wikisource.org), "
                               f"CC BY-SA 4.0; page history on Wikisource.",
                   ref_system=ref_system, author=author, year=year, script=script, completeness=completeness,
                   notes=notes, ingester=ING, commentary_on=commentary_on)


# ----------------------------------------------------------------------------------------- wikitext

def _strip_templates(t: str) -> str:
    out, depth, i = [], 0, 0
    while i < len(t):
        if t.startswith("{{", i):
            depth += 1; i += 2; continue
        if t.startswith("}}", i) and depth:
            depth -= 1; i += 2; continue
        if not depth:
            out.append(t[i])
        i += 1
    return "".join(out)


def clean_wikitext(t: str) -> str:
    t = re.sub(r"(?s)<!--.*?-->", "", t)
    t = re.sub(r"(?is)<ref[^>/]*>.*?</ref>|<ref[^>]*/>", "", t)
    t = _strip_templates(t)
    t = re.sub(r"\[\[(?:वर्ग|Category|શ્રેણી|ವರ್ಗ|వర్గం|श्रेणी)\s*:[^\]]*\]\]", "", t)
    t = re.sub(r"\[\[\s*\]\]", "", t)
    t = re.sub(r"\[\[[^\]|]*\|([^\]]*)\]\]", r"\1", t)
    t = re.sub(r"\[\[([^\]]*)\]\]", r"\1", t)
    t = re.sub(r"(?i)<\s*/?\s*br\s*/?\s*>", "\n", t)
    t = re.sub(r"(?i)</?(poem|div|span|center|p|big|small|font|sup|sub|b|i|u|s|blockquote)(\s[^>]*)?>", "", t)
    t = re.sub(r"'{2,}", "", t)
    t = t.replace("‍‌", "‍").replace("&nbsp;", " ")
    return "\n".join(ln.strip() for ln in t.split("\n"))


END_NUM = re.compile(r"^(.*?)\s*(?:॥|\|\||।।|\||।)\s*([०-९0-9]+)\s*(?:॥|\|\||।।|\||।)\s*\.?$")


def numbered_stanzas(lines: list[str]) -> tuple[list[tuple[int, list[str], str | None]], list[str]]:
    """Group lines into stanzas closed by a line ending in ॥N॥ / ||N||.  Returns ([(n, lines, heading)], leftovers)."""
    out, buf, rest = [], [], []
    heading = None
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        h = re.match(r"^=+\s*(.*?)\s*=+$", s)
        if h:
            heading = h.group(1)
            if buf:
                rest += buf; buf = []
            continue
        m = END_NUM.match(s)
        if m:
            buf.append(s)
            out.append((num(m.group(2)), buf, heading))
            buf = []
            continue
        buf.append(s)
    rest += buf
    return out, rest


def _artefacts(text: str, script: str) -> bool:
    from .regional_common import script_health
    h = script_health(text, script)
    return bool(h["bad_mark_seq"] or h["latin_in_word"] or h["unassigned"] or "ऩ" in text)


def seq_report(nums: list[int], expected: int | None = None) -> tuple[bool, str, list[int]]:
    dup = [n for n, c in Counter(nums).items() if c > 1]
    srt = sorted(set(nums))
    top = expected or (srt[-1] if srt else 0)
    missing = [n for n in range(1, top + 1) if n not in set(srt)]
    order_breaks = sum(1 for a, b in zip(nums, nums[1:]) if b != a + 1)
    ok = not dup and not missing and (expected is None or len(nums) == expected)
    return ok, (f"{len(nums)} numbered units (expected {expected if expected else f'1–{top} by the source numbering'}); "
                f"missing: {_ranges(missing) or 'none'}; duplicated numbers: {dup[:15] or 'none'}; "
                f"order breaks: {order_breaks}."), missing


def _ranges(nums: list[int]) -> str:
    out: list[list[int]] = []
    for n in sorted(nums):
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    s = ", ".join(f"{a}" if a == b else f"{a}–{b}" for a, b in out[:30])
    return s + (" …" if len(out) > 30 else "")


# ============================================================================================ Marathi

JNANESHWARI_CH = ["पहिला", "दुसरा", "तिसरा", "चौथा", "पांचवा", "सहावा", "सातवा", "आठवा", "नववा", "दहावा", "अकरावा",
                  "बारावा", "तेरावा", "चौदावा", "पंधरावा", "सोळावा", "सतरावा", "अठरावा"]
# ovī counts of the standard (Sākhare/Dāṇḍekar) text, for comparison only
JNANESHWARI_STD = [275, 372, 276, 225, 180, 497, 210, 271, 535, 335, 708, 247, 1170, 415, 599, 473, 433, 1810]


def jnaneshwari() -> list[str]:
    ps, pages, notes = [], [], []
    texts = {}
    for i, ch in enumerate(JNANESHWARI_CH, 1):
        title = f"ज्ञानेश्वरी/अध्याय {ch}"
        raw = ws_try(ws_raw, "mr", title)
        if raw is None:
            notes.append(f"chapter {i}: page missing"); continue
        body = clean_wikitext(raw)
        key = re.sub(r"\s+", "", body)[200:1200]
        dup_of = next((k for k, v in texts.items() if v == key), None)
        if dup_of:
            notes.append(f"chapter {i}: the Wikisource page reproduces chapter {dup_of} (not ingested)")
            continue
        texts[i] = key
        pages.append(title)
        st, rest = numbered_stanzas(body.split("\n"))
        # the pages interleave the Sanskrit Gītā ślokas (numbered by Gītā verse) with the ovīs: a number far
        # below the running ovī number starts a quoted śloka
        ovis, gita, last = [], [], 0
        for n, lines, _ in st:
            if last and n <= min(78, last - 3):
                gita.append((n, lines))
            else:
                ovis.append((n, lines)); last = max(last, n)
        fixed = _resolve_seq([n for n, _ in ovis])
        nums = [f for f, _ in fixed]
        ok, rep, missing = seq_report(nums)
        n_fix = sum(1 for _, pr in fixed if pr is not None)
        notes.append(f"ch. {i}: {len(set(nums))} ovīs numbered 1–{max(nums) if nums else 0} (standard text "
                     f"{JNANESHWARI_STD[i - 1]}), missing {(_ranges(missing) or 'none')}"
                     + (f", {n_fix} misprinted numbers corrected from the sequence" if n_fix else "")
                     + f"; {len(gita)} interleaved Gītā ślokas")
        seen = set()
        for (n, pr), (_, lines) in zip(fixed, ovis):
            ref = f"{i}.{n}"
            if ref in seen:
                continue
            seen.add(ref)
            extra = {"source_number": pr, "ref_inferred": "ovī number misprinted on the page; corrected from the "
                                                          "sequence"} if pr is not None else {}
            ps.append(Passage(ref=ref, text="\n".join(lines), kind="verse", path=[f"अध्याय {i}", f"ओवी {n}"],
                              ref_label=f"Jñāneśvarī {i}.{n}", extra=extra))
        for n, lines in gita:
            ref = f"{i}.gita.{n}"
            if ref in seen:
                continue
            seen.add(ref)
            ps.append(Passage(ref=ref, text="\n".join(lines), kind="verse", lang="sa",
                              path=[f"अध्याय {i}", f"श्लोक {n}"], ref_label=f"Bhagavad-gītā {i}.{n} (in Jñāneśvarī)",
                              extra={"quoted_text": f"Bhagavad-gītā {i}.{n}, Sanskrit mūla interleaved on the "
                                                    f"Wikisource page (not part of the ovī count)"}))
    chapters = len(pages)
    ok = chapters == 18 and all("missing none" in x for x in notes if x.startswith("ch."))
    note = (f"Count check per chapter vs the source's own ovī numbering (the Wikisource pages have no table of "
            f"contents; standard-edition counts given for comparison): " + "; ".join(notes) + ".")
    e = wed("mr", "jnaneshvari.mr.wikisource", "jnaneshvari", "Jñāneśvarī (ज्ञानेश्वरी) — Bhāvārthadīpikā", pages,
            author="Jñāneśvar (Jñānadeva)",
            ref_system="<chapter>.<ovī> as numbered on Wikisource; quoted Gītā ślokas as <chapter>.gita.<verse>",
            completeness="complete" if chapters == 18 else "partial", year=1290, script="Deva",
            notes="Marathi ovī commentary on the Bhagavad-gītā. Wikisource pages are marked 'to be checked' "
                  "(तपासणी करायचे साहित्य); ovī numbering follows the page and can differ from printed editions.")
    r = emit_edition(e, ps, "\n".join(ws_raw("mr", p) for p in pages), script="Deva", count_ok=ok, count_notes=note)
    return [r] if r else []


TUKARAM_PAGES = ["गाथा १ ते ३००", "गाथा ३०१ ते ६००", "गाथा ६०१ ते ९००", "गाथा ९०१ ते १२००", "गाथा १२०१ ते १५००",
                 "गाथा १५०१ ते १८००", "गाथा १८०१ ते २१००", "गाथा २१०१ ते २४००", "गाथा २४०१ ते २७००",
                 "गाथा २७०१ ते ३०००", "गाथा ३००१ ते ३३००", "गाथा ३३०१ ते ३६००", "गाथा ३६०१ ते ३९००",
                 "गाथा ३९०१ ते ४२००", "गाथा ४२०१ ते ४५८३"]


def tukaram_gatha() -> list[str]:
    ps, pages, per_page, refused = [], [], [], []
    allnums = []
    for pg in TUKARAM_PAGES:
        title = f"तुकाराम गाथा/{pg}"
        raw = ws_try(ws_raw, "mr", title)
        if raw is None:
            per_page.append(f"{pg}: missing"); continue
        pages.append(title)
        lo, hi = [num(x) for x in re.findall(r"[०-९]+", pg)]
        lines = clean_wikitext(raw).split("\n")
        cur, buf, section = None, [], None
        got = []

        def flush():
            if cur is not None and buf:
                ps.append(Passage(ref=str(cur), text="\n".join(buf), kind="verse",
                                  path=[x for x in (section, f"अभंग {cur}") if x], ref_label=f"Tukārām Gāthā {cur}"))
                got.append(cur)

        for ln in lines:
            s = ln.strip()
            if not s:
                continue
            m = re.fullmatch(r"([०-९0-9]{1,4})\.?", s)
            if m and (cur is None or num(m.group(1)) > cur) and lo <= num(m.group(1)) <= hi:
                flush(); cur, buf = num(m.group(1)), []; continue
            if re.fullmatch(r"॥\s*[०-९0-9]+\s*॥", s):          # running total closing a group
                continue
            h = re.match(r"^(.{2,60}?)\s*-\s*अभंग\s*[०-९0-9]+\s*$", s)
            if h:
                flush(); cur, buf = None, []; section = s; continue
            if cur is not None:
                buf.append(s)
        flush()
        mine = ps[len(ps) - len(got):]
        bad = [p for p in mine if _artefacts(p.text, "Deva")]
        if mine and len(bad) / len(mine) > 0.10:
            del ps[len(ps) - len(got):]
            pages.remove(title)
            refused.append(f"{lo}–{hi}")
            per_page.append(f"{lo}–{hi}: REFUSED ({len(bad)}/{len(mine)} abhaṅgas show legacy-font conversion damage, "
                            f"e.g. {bad[0].text.split(chr(10))[0][:40]!r})")
            continue
        allnums += got
        miss = [n for n in range(lo, hi + 1) if n not in set(got)]
        per_page.append(f"{lo}–{hi}: {len(got)}" + (f" (missing {_ranges(miss)})" if miss else ""))
    ok, rep, missing = seq_report(allnums, expected=4583)
    if refused:
        skip("tukaram-gatha", "mr", "wikisource-mr",
             f"abhaṅgas {', '.join(refused)} refused: those Wikisource pages come from a broken legacy-font "
             f"conversion (misplaced i-mātrā as in 'पािळतां', Latin letters inside words as in 'यYासििद्ध', 'ऩ' for "
             f"rafar); >10% of abhaṅgas per page affected")
    note = ("Count check vs the page ranges (the gāthā index page lists 15 pages of 300 abhaṅgas, 1–4583): "
            + "; ".join(per_page) + ". " + rep)
    e = wed("mr", "tukaram-gatha.mr.wikisource", "tukaram-gatha", "Tukārām Gāthā (तुकाराम गाथा)", pages,
            author="Tukārām", ref_system="abhaṅga number 1–4583 as on Wikisource (the government/Dehu edition order)",
            completeness="complete" if not missing else "partial", script="Deva",
            notes="One passage per abhaṅga; the refrain line is marked ॥ध्रु.॥ in the text as on Wikisource. Section "
                  "headings ('मंगलाचरण - अभंग ६' etc.) are in the path.")
    r = emit_edition(e, ps, "\n".join(ws_raw("mr", p) for p in pages), script="Deva", count_ok=ok, count_notes=note)
    return [r] if r else []


def _single_numbered(lang, title, edition_id, work_id, label, en_title, author, expected, notes="", year=None,
                     script="Deva", head_filter=None) -> list[str]:
    raw = ws_try(ws_raw, lang, title)
    if raw is None:
        skip(work_id, lang, f"wikisource-{lang}", f"page '{title}' not found")
        return []
    st, rest = numbered_stanzas(clean_wikitext(raw).split("\n"))
    ps, seen = [], set()
    for n, lines, head in st:
        if n in seen:
            continue
        seen.add(n)
        if head_filter:
            lines = [x for x in lines if not head_filter(x)]
        ps.append(Passage(ref=str(n), text="\n".join(lines), kind="verse",
                          path=[x for x in (head, f"{label} {n}") if x], ref_label=f"{en_title} {n}"))
    nums = [n for n, _, _ in st]
    ok, rep, missing = seq_report(nums, expected)
    e = wed(lang, edition_id, work_id, en_title, [title], author=author, ref_system=f"{label} number as on Wikisource",
            completeness="complete" if ok else "partial", notes=notes, year=year, script=script)
    r = emit_edition(e, ps, raw, script=script, count_ok=ok,
                     count_notes=f"Count check vs the standard count ({expected}): {rep}")
    return [r] if r else []


def marathi() -> list[str]:
    made = []
    made += jnaneshwari()
    made += tukaram_gatha()
    made += _single_numbered("mr", "मनाचे श्लोक", "manache-shlok.mr.wikisource", "manache-shlok", "श्लोक",
                             "Manāce Ślok (मनाचे श्लोक)", "Samarth Rāmdās", 205,
                             head_filter=lambda x: "श्रीसमर्थ रामदासकृत" in x or "जय जय रघुवीर" in x,
                             notes="Path carries the Wikisource section headings (== १ - १० == …).")
    made += _single_numbered("mr", "चांगदेव पासष्टी", "changdev-pasashti.mr.wikisource", "changdev-pasashti", "ओवी",
                             "Cāṅgdev Pāsaṣṭī (चांगदेव पासष्टी)", "Jñāneśvar", 65,
                             notes="65 ovīs addressed by Jñāneśvar to Cāṅgdev.")
    made += _single_numbered("mr", "करुणाष्टके", "karunashtake.mr.wikisource", "karunashtake", "श्लोक",
                             "Karuṇāṣṭake (करुणाष्टके)", "Samarth Rāmdās", None,
                             notes="As transcribed on the single Wikisource page (several aṣṭakas numbered continuously).")
    for w, why in [("dasbodh", "the Wikisource work page links only to red (non-existent) chapter pages"),
                   ("amritanubhav", "no transcription on mr.wikisource (red link)"),
                   ("eknathi-bhagavat", "no transcription on mr.wikisource (red link)"),
                   ("haripath", "page 'हरिपाठ/श्री ज्ञानदेव हरिपाठ' does not exist (404)")]:
        skip(w, "mr", "wikisource-mr", why)
    return made


# ============================================================================================ Gujarati
# Gujarati Wikisource transcludes proofread scan pages (mostly Bṛhat Kāvyadohan, vol. 1); the text is taken
# from the rendered page's `.prp-pages-output` block (main-namespace "other version" texts are ignored).

GU_STRUCT = {  # page lists, discovered from the author pages/categories (see REGIONAL.md); stable titles
    "premanand_works": [("okhaharan", "ઓખાહરણ", "Okhāharaṇ"), ("nalakhyan", "નળાખ્યાન", "Naḷākhyān"),
                        ("mameru", "મામેરૂં", "Māmeruṃ"), ("sudama-charit", "સુદામા ચરિત", "Sudāmā Carit")],
}


def _render_lines(lang: str, title: str) -> tuple[list[str], str] | None:
    h = ws_try(ws_render, lang, title)
    if h is None:
        return None
    s = ws_content_soup(h)
    blocks = s.select(".prp-pages-output")
    node = blocks[0] if blocks else (s.select_one(".poem") or s)
    lines = [ln.strip() for ln in html_to_lines(node)]
    lines = [ln.replace("⁠", "").strip() for ln in lines if ln.strip()]
    return _dedupe_runs(lines), h


def _dedupe_runs(lines: list[str], k: int = 3) -> list[str]:
    """Drop a block of ≥k consecutive lines that repeats an earlier block verbatim (transclusion overlap)."""
    out: list[str] = []
    i = 0
    while i < len(lines):
        j = None
        if i + k <= len(lines):
            probe = lines[i:i + k]
            for s in range(0, len(out) - k + 1):
                if out[s:s + k] == probe:
                    j = s; break
        if j is not None:
            n = 0
            while i + n < len(lines) and j + n < len(out) and lines[i + n] == out[j + n]:
                n += 1
            i += n
            continue
        out.append(lines[i]); i += 1
    return out


GU_HEAD = re.compile(r"(કડવું|રાગ|ઢાળ|પદ\s|ગરબી|^શ્રી|नमः|कृत|સ્તુતિ|પરિચય)")


def _split_heading(lines: list[str], title: str) -> tuple[list[str], list[str]]:
    head = []
    tkey = re.sub(r"\W", "", title.split("/")[-1])[:8]
    while lines and len(head) < 5:
        s = lines[0]
        short = (len(s) < 40 or re.match(r"^(કડવું|પદ)[\s\-–૦-૯]", s)) and not re.search(r"[,;!]", s)
        first_title = not head and tkey and tkey in re.sub(r"\W", "", s)
        if short and (GU_HEAD.search(s) or first_title or re.search(r"[\u0900-\u097F]", s)):
            head.append(lines.pop(0))
        else:
            break
    return head, lines


def gu_padas(edition_id, work_id, en_title, author, titles: list[str], notes: str) -> list[str]:
    ps, srcs, pages, missing = [], [], [], []
    for t in titles:
        r = _render_lines("gu", t)
        if r is None:
            missing.append(t); continue
        lines, h = r
        head, body = _split_heading(lines, t)
        if not body:
            missing.append(t + " (no text)"); continue
        n = len(ps) + 1
        extra = {"page_title": t}
        if head:
            extra["heading"] = "\n".join(head)
        ps.append(Passage(ref=str(n), text="\n".join(body), kind="verse", path=[t], ref_label=f"{en_title} {n}: {t}",
                          extra=extra))
        srcs.append(html_text(str(ws_content_soup(h)))); pages.append(t)
    ok = not missing
    note = (f"Count check: {len(ps)} padas from {len(titles)} Wikisource pages listed for the author "
            f"(pages missing or empty: {missing or 'none'}).")
    e = wed("gu", edition_id, work_id, en_title, pages, author=author, script="Gujr",
            ref_system="sequential within source (no standard numbering); one pada per Wikisource page, in the "
                       "order of the author's page list",
            completeness="partial", notes=notes)
    r = emit_edition(e, ps, "\n".join(srcs), script="Gujr", count_ok=ok, count_notes=note)
    return [r] if r else []


GU_NOTES = {"okhaharan": " Wikisource attributes the work to Premānand (popular recension from 'Okhaharan.pdf'); "
                        "kaḍavuṃ 1 (prayer to Ambājī) carries the signature 'ત્રિપુરાદાસ', so the attribution of this "
                        "recension is uncertain.",
            "rasikavallabh": " Sub-page numbers (પદ-N) can differ by one from the pada number printed in the scan "
                             "(see extra.heading)."}


def gu_kadavu_work(work_id, ta_title, en_title, author, subpages: list[str], unit="કડવું",
                   listed_in="the work's Wikisource contents page") -> list[str]:
    ps, srcs, pages, missing, nums = [], [], [], [], []
    for t in subpages:
        r = _render_lines("gu", t)
        if r is None:
            missing.append(t); continue
        lines, h = r
        last = t.split("/")[-1]
        m = re.search(r"([૦-૯0-9]+)", last)
        ref = str(num(m.group(1))) if m else re.sub(r"\W+", "-", last).strip("-") or "intro"
        if not m and re.search(r"સ્તુતિ", last):
            ref = "stuti"
        head, body = _split_heading(lines, t)
        if not body:
            missing.append(t + " (no text)"); continue
        if m:
            nums.append(num(m.group(1)))
        extra = {"page_title": t}
        if head:
            extra["heading"] = "\n".join(head)
        ps.append(Passage(ref=ref, text="\n".join(body), kind="verse", path=[ta_title, last],
                          ref_label=f"{en_title}, {unit} {ref}", extra=extra))
        srcs.append(html_text(str(ws_content_soup(h)))); pages.append(t)
    ok, rep, miss = seq_report(nums)
    ok = ok and not missing
    note = (f"Count check vs {listed_in} ({len(subpages)} sub-pages listed): "
            f"{len(ps)} parsed; {rep} Pages missing/empty: {missing or 'none'}.")
    e = wed("gu", f"{work_id}.gu.wikisource", work_id, f"{en_title} ({ta_title}) of {author}", pages,
            author=author, script="Gujr", ref_system=f"{unit} ({'kaḍavuṃ' if unit == 'કડવું' else 'pada'}) number from the Wikisource sub-page title",
            completeness="complete" if ok else "partial",
            notes=f"One passage per {'kaḍavuṃ (the canto-like unit of the ākhyāna)' if unit == 'કડવું' else 'pada'}; "
                  "the heading/rāga line is in extra.heading. Text from the proofread scan transclusion." + GU_NOTES.get(work_id, ""))
    r = emit_edition(e, ps, "\n".join(srcs), script="Gujr", count_ok=ok, count_notes=note)
    return [r] if r else []


def _gu_chain(root: str, limit: int = 200) -> list[str]:
    """Sub-pages of a work linked only through the {{header|next=…}} chain, starting from the root page."""
    out, t = [], root
    while t and len(out) < limit:
        raw = ws_try(ws_raw, "gu", t)
        if raw is None:
            break
        m = re.search(r"\|\s*next\s*=\s*\[\[([^\]|]+)", raw)
        t = m.group(1).strip() if m else None
        if not t or not t.startswith(root + "/") or t in out:
            break
        out.append(t)
    return out


GU_STANZA_END = re.compile(r"(?:\.+|\(|\s)\s*([૦-૯]+)\s*\)?\s*$")
GU_WORK_HEAD = re.compile(r'^(કુંડલિયા\.?|છપ્પય\.?|"?છંદ"?|\(રાગ[^)]*\))$')


def gu_numbered_work(work_id: str, title: str, en_title: str, author: str, *, expected: int | None = None,
                     notes: str = "") -> list[str]:
    """A short work on one page whose stanzas end with a printed number ('… ૧', '(૧)', '…..૧'); optional sections
    'ચોખરો-N' give refs '<section>.<n>'.  Heading lines standing before a stanza go to extra.heading."""
    r = _render_lines("gu", title)
    if r is None:
        skip(work_id, "gu", "wikisource-gu", f"page '{title}' not found")
        return []
    lines, h = r
    ps, buf, heads, section, per, colophon, leftover = [], [], [], None, {}, [], []
    for ln in lines:
        x = ln.strip()
        if not x:
            continue
        m = re.match(r"^ચોખરો-?\s*([૦-૯0-9]+)$", x)
        if m and not buf:
            section, heads = num(m.group(1)), [x]
            continue
        if not buf and (GU_WORK_HEAD.match(x) or re.sub(r"\W", "", x) == re.sub(r"\W", "", title)):
            heads.append(x)
            continue
        if not buf and len(x) < 40 and re.search(r"સંપૂર્ણ'?\.?$", x):
            colophon.append(x)
            continue
        buf.append(x)
        m = GU_STANZA_END.search(x)
        if m:
            n = num(m.group(1))
            ref = f"{section}.{n}" if section else str(n)
            per.setdefault(section, []).append(n)
            extra = {"heading": "\n".join(heads)} if heads else {}
            ps.append(Passage(ref=ref, text="\n".join(buf), kind="verse",
                              path=[title] + ([f"ચોખરો {section}"] if section else []),
                              ref_label=f"{en_title} {ref}", extra=extra))
            buf, heads = [], []
    if buf:
        leftover = buf
    for c in colophon:
        ps.append(Passage(ref="colophon", text=c, kind="colophon", path=[title], ref_label=f"{en_title}, colophon"))
    rep, ok = [], not leftover
    secs = sorted(k for k in per if k is not None)
    if secs and secs != list(range(1, len(secs) + 1)):
        ok = False; rep.append(f"sections not consecutive: {secs}")
    for k, ns in per.items():
        if ns != list(range(1, len(ns) + 1)):
            ok = False; rep.append(f"stanza numbering not 1..n{' in section ' + str(k) if k else ''}: {ns}")
    total = sum(len(v) for v in per.values())
    if expected is not None and total != expected:
        ok = False
    note = (f"Count check: {total} numbered stanzas" + (f" in {len(secs)} sections ({', '.join(f'{k}: {len(per[k])}' for k in secs)})" if secs else "")
            + (f" (expected {expected} per the work itself)" if expected else "")
            + f"; numbering consecutive: {'yes' if not rep else 'NO – ' + '; '.join(rep)}"
            + (f"; unnumbered trailing lines left out: {leftover}" if leftover else "") + ".")
    e = wed("gu", f"{work_id}.gu.wikisource", work_id, f"{en_title} ({title}) of {author}", [title], author=author,
            script="Gujr", ref_system=("<section (ચોખરો)>.<stanza> as printed" if secs else "stanza number as printed"),
            completeness="complete" if ok else "partial",
            notes="One passage per printed stanza; text from the proofread scan transclusion. " + notes)
    r = emit_edition(e, ps, html_text(str(ws_content_soup(h))), script="Gujr", count_ok=ok, count_notes=note)
    return [r] if r else []


def _gu_struct() -> dict:
    """Page lists of the Gujarati authors (from their Wikisource author pages / category listings, cached)."""
    from .regional_common import ws_category_members, ws_links
    out = {"narsinh": [], "dayaram": [], "akho": [], "premanand": [], "sub": {}}
    cats = {"narsinh": "શ્રેણી:નરસિંહ મહેતા", "dayaram": "શ્રેણી:દયારામ", "akho": "શ્રેણી:અખો",
            "premanand": "શ્રેણી:પ્રેમાનંદ"}
    for k, c in cats.items():
        try:
            out[k] = [t for t in ws_category_members("gu", c) if ":" not in t]
        except Exception:
            out[k] = []
    return out


def gujarati() -> list[str]:
    made = []
    st = _gu_struct()
    if not st["narsinh"]:
        skip("narsinh-mehta-padas", "gu", "wikisource-gu", "author category listing unavailable")
    else:
        made += gu_padas("narsinh-mehta-padas.gu.wikisource", "narsinh-mehta-padas", "Narsinh Mehta — padas",
                         "Narsinh Mehta", st["narsinh"],
                         "Padas of Narsinh Mehta transcribed on Gujarati Wikisource (mostly from Bṛhat Kāvyadohan "
                         "vol. 1, proofread scan transclusion). A selection, not the complete corpus. Refrain marks "
                         "such as 'અ૦.' are kept as printed.")
    # Dayārām: single padas/garbīs + Rasikavallabh
    day = [t for t in st["dayaram"] if t != "રસિકવલ્લભ"]
    if day:
        made += gu_padas("dayaram-padas.gu.wikisource", "dayaram-padas", "Dayārām — padas and garbīs", "Dayārām",
                         day, "Garbīs and padas of Dayārām on Gujarati Wikisource; a selection.")
    rv = ws_try(ws_raw, "gu", "રસિકવલ્લભ")
    if rv:
        subs = [x for x in ws_links(rv) if x.startswith("રસિકવલ્લભ/")]
        made += gu_kadavu_work("rasikavallabh", "રસિકવલ્લભ", "Rasikavallabh", "Dayārām", subs, unit="પદ")
    # Premānand ākhyānas
    for wid, t, en in GU_STRUCT["premanand_works"]:
        raw = ws_try(ws_raw, "gu", t)
        if raw is None:
            skip(wid, "gu", "wikisource-gu", "work page missing"); continue
        subs = [x for x in ws_links(raw) if x.startswith(t + "/")]
        made += gu_kadavu_work(wid, t, en, "Premānand", subs)
    # Akho: Akhegītā (one sub-page per kaḍavuṃ, linked only through the header's next= chain), three short works
    # on single pages (split at their printed stanza numbers) and the remaining single padas
    made += gu_kadavu_work("akhegita", "અખેગીતા", "Akhegītā", "Akho", _gu_chain("અખેગીતા"),
                           listed_in="the chain of next= links from the work page")
    made += gu_numbered_work("anubhavbindu", "અનુભવબિંદુ", "Anubhavbindu", "Akho", expected=40,
                             notes="Kuṇḍaliyā + chappās; the work's own last stanza counts 40 ('સર્વ મળી ચાળીશ').")
    made += gu_numbered_work("kaivalyagita", "કૈવલ્યગીતા", "Kaivalyagītā", "Akho", expected=24,
                             notes="Pada-like stanzas with the refrain abbreviation 'તું પૂ ૦' kept as printed.")
    made += gu_numbered_work("brahmalila", "બ્રહ્મલીલા", "Brahmalīlā", "Akho",
                             notes="Sections (ચોખરો) each open with a caupāī and a numbered chand; the caupāī and the "
                                   "label '\"છંદ\"' are part of the first stanza of each section. Wikisource gives no author "
                                   "in the page header; the colophon names Akho ('કહે અખા એ બ્રહ્મલીલા'). Source: "
                                   "'અખાની વાણી' (1924) as cited on the page.")
    ak = [t for t in st["akho"] if t not in ("અખાના છપ્પા", "અખેગીતા", "અનુભવબિંદુ", "કૈવલ્યગીતા", "બ્રહ્મલીલા")]
    if ak:
        made += gu_padas("akho-padas.gu.wikisource", "akho-padas", "Akho — padas", "Akho", ak,
                         "Single padas of Akho on Gujarati Wikisource; a selection.")
    skip("akhana-chhappa", "gu", "wikisource-gu",
         "the Wikisource page 'અખાના છપ્પા' is only an introduction listing the 44 aṅgas; the chhappās are not transcribed")
    return made


# ============================================================================================ Telugu

VEMANA_ROOT = "వేమన పద్యాలు"
POTHANA_ROOT = "పోతన తెలుగు భాగవతము"


def _follow(lang: str, title: str, depth: int = 3) -> tuple[str, str] | None:
    raw = ws_try(ws_raw, lang, title)
    while raw is not None and depth and re.match(r"^\s*#(REDIRECT|దారిమార్పు|अनुप्रेषित|ಪುನರ್ನಿರ್ದೇಶನ)", raw, re.I):
        m = re.search(r"\[\[([^\]|#]+)", raw)
        if not m:
            break
        title = m.group(1).strip()
        raw = ws_try(ws_raw, lang, title)
        depth -= 1
    return (title, raw) if raw is not None else None


def vemana() -> list[str]:
    root = ws_raw("te", VEMANA_ROOT)
    letters = [x for x in ws_links(root) if x.startswith(VEMANA_ROOT + "/")]
    ps, pages, missing, per = [], [], [], []
    for i, t in enumerate(letters, 1):
        r = _follow("te", t)
        if r is None:
            missing.append(t); continue
        t2, raw = r
        pages.append(t2)
        k = 0
        for m in re.finditer(r"(?:===\s*(.*?)\s*===\s*)?<poem>(.*?)</poem>", raw, re.S):
            body = [x.strip() for x in clean_wikitext(m.group(2)).split("\n") if x.strip()]
            if not body:
                continue
            k += 1
            ps.append(Passage(ref=f"{i}.{k}", text="\n".join(body), kind="verse",
                              path=[t2.split("/")[-1], (m.group(1) or body[0]).strip()],
                              ref_label=f"Vēmana padyālu {i}.{k}"))
        per.append(f"{t2.split('/')[-1]}: {k}")
    four = sum(1 for p in ps if p.text.count("\n") == 3)
    ok = not missing
    note = (f"Count check: {len(letters)} letter pages listed on the index page, {len(pages)} read "
            f"(missing: {missing or 'none'}); {len(ps)} poems ({four} of the usual 4-line āṭaveladi form). Per page: "
            + ", ".join(per) + ".")
    e = wed("te", "vemana-padyalu.te.wikisource", "vemana-padyalu", "Vēmana padyālu (వేమన పద్యాలు)", pages,
            author="Vēmana", script="Telu",
            ref_system="sequential within source (no standard numbering): <letter page no.>.<poem no. on that page>",
            completeness="partial",
            notes="Popular collection arranged alphabetically by first line (one Wikisource page per initial letter). "
                  "Vēmana's verses circulate in many variant forms; near-duplicate variants are kept as separate poems "
                  "as on Wikisource. Classed as moral/devotional folk poetry.")
    r = emit_edition(e, ps, "\n".join(_follow("te", p)[1] for p in pages), script="Telu", count_ok=ok, count_notes=note)
    return [r] if r else []


PADYA = re.compile(r"<p>\s*తెభా-([\d.]+)-(\d+)-([^<\s]*)\s*<br\s*/?>\s*<big>(.*?)</big>", re.S)


def pothana() -> list[str]:
    root = ws_raw("te", POTHANA_ROOT)
    skandhas = [x.strip() for x in ws_links(root) if x.strip().startswith(POTHANA_ROOT + "/") and "స్కంధము" in x]
    ps, pages, seen, per, missing = [], [], set(), [], []
    srcs = []
    for sk in skandhas:
        r = _follow("te", sk)
        if r is None:
            missing.append(sk); continue
        sk_raw = r[1]
        subs = []
        for x in ws_links(sk_raw):
            x = x.strip()
            if x.startswith(sk + "/") and x not in subs:
                subs.append(x)
        got = []
        for t in subs:
            rr = _follow("te", t)
            if rr is None:
                missing.append(t); continue
            t2, raw = rr
            if t2 in pages:
                continue
            pages.append(t2)
            srcs.append(clean_wikitext(re.sub(r"</?u>", "", raw)))
            for m in PADYA.finditer(raw):
                book, n, meter, body = m.group(1), int(m.group(2)), m.group(3).rstrip("."), m.group(4)
                ref = f"{book}.{n}"
                if ref in seen:
                    continue
                seen.add(ref)
                lines = [x.strip() for x in clean_wikitext(re.sub(r"</?u>", "", body)).split("\n") if x.strip()]
                if not lines:
                    continue
                got.append((book, n))
                kind = {"వ": "prose", "గ": "colophon"}.get(meter, "verse")
                ps.append(Passage(ref=ref, text="\n".join(lines), kind=kind,
                                  path=[sk.split("/")[-1], t2.split("/")[-1]],
                                  ref_label=f"Pōtana Bhāgavatamu {book}-{n} ({meter})",
                                  extra={"meter": meter, "source_id": f"తెభా-{book}-{n}"}))
        by = {}
        for b, n in got:
            by.setdefault(b, []).append(n)
        for b, ns in by.items():
            miss = [k for k in range(1, max(ns) + 1) if k not in set(ns)]
            per.append(f"{b}: {len(ns)} (1–{max(ns)}" + (f", missing {_ranges(miss)}" if miss else "") + ")")
    ok = all("missing" not in x for x in per) and not missing
    note = (f"Count check per skandha against the continuous తెభా-<skandha>-<n> numbering of the source: "
            + "; ".join(per) + f". Pages missing: {missing[:10] or 'none'}.")
    e = wed("te", "pothana-bhagavatamu.te.wikisource", "pothana-bhagavatamu",
            "Śrīmad Āndhra Mahābhāgavatamu of Bammera Pōtana (పోతన తెలుగు భాగవతము)", pages, author="Bammera Pōtana",
            script="Telu", ref_system="<skandha>.<n> = the source's padya id తెభా-<skandha>-<n> (vacana prose passages "
                                      "included in the same numbering)",
            completeness="complete" if ok else "partial",
            notes="Only the mūla padyas/vacanas (the <big> block) are ingested; the per-padya word meanings (టీక) and "
                  "modern prose paraphrase (భావము) supplied by the telugubhagavatam.org project are excluded. "
                  "Underline/bold yati-prāsa markup is dropped. Metre abbreviation in extra.meter.")
    r = emit_edition(e, ps, "\n".join(srcs), script="Telu", count_ok=ok, count_notes=note)
    return [r] if r else []


def telugu() -> list[str]:
    made = vemana() + pothana()
    skip("annamacharya-sankirtanalu", "te", "wikisource-te",
         "no Annamācārya saṅkīrtana collection found on te.wikisource (searched author/category pages)")
    return made


# ============================================================================================ Hindi/Awadhi
# Rāmacaritamānasa, Belvedere Press (Prayag) edition with Hindi ṭīkā, as transcribed in the Page: namespace of
# hi.wikisource (index "रामचरितमानस.pdf").  Only the mūla — set in bold inside <poem> blocks — is taken; the
# ṭīkā (prose paragraphs) is not ingested.

RCM_INDEX = "रामचरितमानस.pdf"
RCM_PAGES = range(50, 1241)
RCM_KANDA = ["बालकाण्ड", "अयोध्याकाण्ड", "अरण्यकाण्ड", "किष्किन्धाकाण्ड", "सुन्दरकाण्ड", "लङ्काकाण्ड", "उत्तरकाण्ड"]
RCM_KANDA_EN = ["Bāla", "Ayodhyā", "Araṇya", "Kiṣkindhā", "Sundara", "Laṅkā", "Uttara"]
RCM_STD_DOHAS = [361, 326, 46, 30, 60, 121, 130]       # Gītā Press numbering, for comparison
HI_DIG = str.maketrans("0123456789", "०१२३४५६७८९")
SUB = {"क": "a", "ख": "b", "ग": "c", "घ": "d"}


def _rcm_page_title(n: int) -> str:
    return f"पृष्ठ:{RCM_INDEX}/{str(n).translate(HI_DIG)}"


def _rcm_stanzas():
    """Yield (page_no, quality, lines) for each mūla <poem> block in book order, and (page_no, quality, None)
    for a scan page whose mūla cannot be separated (missing, or not proofread: plain OCR with the ṭīkā mixed in)."""
    for n in RCM_PAGES:
        raw = ws_try(ws_raw, "hi", _rcm_page_title(n))
        if raw is None:
            yield n, None, None
            continue
        q = re.search(r'pagequality level="(\d)"', raw)
        q = int(q.group(1)) if q else None
        if q is None or q < 3:
            yield n, q, None
            continue
        body = re.sub(r"(?s)<noinclude>.*?</noinclude>", "", raw)
        body = re.sub(r"(?i)\{\{\s*(?:gap|nop)\s*(?:\|[^}]*)?\}\}", "", body)
        # the mula is set in bold (triple quotes), inside <poem> blocks or as bare paragraphs; consecutive bold
        # segments separated only by markup/whitespace form one stanza
        stanza: list[str] = []
        pos = 0
        for m in re.finditer(r"(?s)'''(.+?)'''", body):
            between = body[pos:m.start()]
            residue = re.sub(r"(?is)</?poem>|\{\{\s*(?:larger|x-larger|block center|center|c)\s*\||\}\}|<br\s*/?>|\s", "",
                             between)
            if residue and stanza:
                yield n, q, stanza
                stanza = []
            seg = re.sub(r"(?i)\{\{\s*(?:larger|x-larger|smaller|block center|center|bold|right|float right|c)\s*\|",
                         "", m.group(1)).replace("}}", "")
            stanza += [x for x in (clean_wikitext(y).strip() for y in seg.split("\n")) if x]
            pos = m.end()
        if stanza:
            yield n, q, stanza


MARK = re.compile(r"^(श्लोक|सोरठा|सो[॰०]|दो[॰०]|दोहा|चौ[॰०]|चौपाई|छं[॰०]|छन्द|छंद)\s*[–—\-:]*\s*")
MARK_TYPE = {"श्लोक": "sl", "सोरठा": "so", "सो": "so", "दो": "do", "दोहा": "do", "चौ": "cau", "चौपाई": "cau",
             "छं": "cha", "छन्द": "cha", "छंद": "cha"}


KANDA_ORD = [("प्रथम", 1), ("द्वितीय", 2), ("तृतीय", 3), ("चतुर्थ", 4), ("पञ्चम", 5), ("पंचम", 5), ("षष्ठ", 6),
             ("सप्तम", 7), ("सप्शन", 7)]


def _rcm_running_heads() -> dict[int, int]:
    """Kāṇḍa number from each scan page's running head ({{rh|…|<ordinal> सोपान, …काण्ड|…}}), where present."""
    out = {}
    for n in RCM_PAGES:
        raw = ws_try(ws_raw, "hi", _rcm_page_title(n)) or ""
        m = re.search(r"(?s)\{\{rh\|(.*?)\}\}", raw)
        if not m or "सोपा" not in m.group(1):
            continue
        for word, k in KANDA_ORD:
            if word in m.group(1):
                out[n] = k
                break
    return out


def _subseq(a: str, b: str) -> bool:
    """True if digit string a can be obtained from b by dropping digits (OCR losing a digit)."""
    it = iter(b)
    return len(a) < len(b) and all(c in it for c in a)


def ramcharitmanas() -> list[str]:
    # pass 1: groups of stanzas closed by a numbered dohā/sorathā
    groups: list[dict] = []
    cur = {"st": [], "pages": set(), "gap": False}
    cur_type = None
    gaps_pages: list[int] = []
    for page, q, lines in _rcm_stanzas():
        if lines is None:
            gaps_pages.append(page)
            if cur["st"]:                      # a group never spans unusable pages: close it as a fragment
                cur.update(n=None, sub="", gap=True)
                groups.append(cur)
                cur = {"st": [], "pages": set(), "gap": False}
            cur["gap_before"] = True
            continue
        m = MARK.match(lines[0])
        if m:
            cur_type = MARK_TYPE[m.group(1).rstrip("॰०")]
        typ = cur_type or "cau"
        cur["st"].append((typ, lines))
        cur["pages"].add(page)
        endnum = re.search(r"॥\s*([०-९0-9]+)\s*(?:\(?\s*([कखगघ])\s*\)?)?\s*॥\s*$", lines[-1])
        if typ in ("do", "so") and endnum and any(t == "cau" or t == "cha" for t, _ in cur["st"]):
            cur.update(n=num(endnum.group(1)), sub=SUB.get(endnum.group(2) or "", ""))
            groups.append(cur)
            cur = {"st": [], "pages": set(), "gap": False}
            cur_type = None
    if cur["st"]:
        cur.update(n=None, sub="")
        groups.append(cur)
    # pass 2: kāṇḍa from the running heads ("प्रथम सोपान, बालकाण्ड" …; forward-filled, monotonic), with a
    # dohā-number reset just before the first running head of a new kāṇḍa; isolated misprinted/OCR-damaged
    # dohā numbers corrected from the sequence
    rh_k = _rcm_running_heads()
    page_k, best = {}, 1
    for p in RCM_PAGES:
        best = max(best, rh_k.get(p, 0))
        page_k[p] = best
    nums = [g["n"] for g in groups]
    kanda, last = 1, 0
    for i, g in enumerate(groups):
        n = g["n"]
        pg = min(g["pages"]) if g["pages"] else RCM_PAGES[0]
        if page_k.get(pg, 1) > kanda:
            kanda, last = page_k[pg], 0
        if n is None:
            g["k"], g["label"] = kanda, f"{last}+"
            continue
        nxt = [x for x in nums[i + 1:i + 4] if x is not None]
        ahead = [page_k.get(p, 0) for p in range(pg, pg + 6)]
        if n <= 3 and last > 20 and max(ahead) > kanda:
            kanda, last = kanda + 1, 0
            g["new_kanda"] = True
        exp = last + 1
        if n == exp or (g["sub"] and n == last):
            pass
        elif (nxt and (nxt[0] == exp + 1 or (len(nxt) > 1 and nxt[1] == exp + 2))) or _subseq(str(n), str(exp)):
            g["printed"] = n; n = exp                       # misread/dropped digit (OCR), e.g. 26 for 266
        elif last < n <= last + 60 or (n > last and nxt and nxt[0] in (n + 1, n + 2)):
            pass                                            # genuine gap (unusable pages in between)
        else:
            g["k"], g["label"] = kanda, f"{last}+"          # unreadable number: keep text, no dohā ref
            g["unnumbered"] = n
            continue
        g["k"], g["label"], last = kanda, f"{n}{g['sub']}", n
    # kāṇḍas whose dohā numbering is too damaged to give trustworthy references are not ingested
    bad_k = {}
    for k in range(1, 8):
        gs = [g for g in groups if g.get("k") == k and g["n"] is not None]
        dam = [g for g in gs if g.get("printed") is not None or g.get("unnumbered") is not None]
        if gs and (len(dam) / len(gs) > 0.3 or len(gs) < 0.25 * RCM_STD_DOHAS[k - 1]):
            bad_k[k] = (len(dam), len(gs))
    groups = [g for g in groups if g.get("k") not in bad_k]
    for k, (d, t) in bad_k.items():
        skip("ramcharitmanas", "awa", "wikisource-hi",
             f"{RCM_KANDA_EN[k - 1]}kāṇḍa not ingested: {t} dohā groups recoverable from its proofread pages "
             f"(standard count {RCM_STD_DOHAS[k - 1]}), {d} of them with OCR-damaged or out-of-sequence dohā numbers; "
             f"too incomplete or too damaged for reliable passage references")
    # pass 3: split the opening ślokas/sorathās of a new kāṇḍa off the first group (label <k>.0) and the
    # caupāīs after the previous kāṇḍa's last dohā (label <k-1>.<last>+)
    units = []
    prev_k_last = {}
    first_num = next((i for i, g in enumerate(groups) if g["n"] is not None), None)
    for gi, g in enumerate(groups):
        if gi == first_num and g.get("k") == 1:     # Bālakāṇḍa: opening ślokas/sorathās before the first caupāī
            st = g["st"]
            ci = next((i for i, (t, ls) in enumerate(st) if t == "cau" and MARK.match(ls[0])), 0)
            if ci:
                units.append({**g, "st": st[:ci], "label": "0"})
                g = {**g, "st": st[ci:]}
        elif g.get("new_kanda"):
            st = g["st"]
            si = next((i for i, (t, _) in enumerate(st) if t == "sl"), None)
            if si is not None:
                ci = next((i for i in range(si, len(st)) if st[i][0] == "cau"), len(st))
                if si:
                    units.append({**g, "st": st[:si], "k": g["k"] - 1, "label": f"{prev_k_last.get(g['k'] - 1, 0)}+"})
                units.append({**g, "st": st[si:ci], "label": "0"})
                g = {**g, "st": st[ci:]}
        prev_k_last[g["k"]] = g["n"] or prev_k_last.get(g["k"], 0)
        units.append(g)
    ps, per, used = [], {}, set()
    for u in units:
        if not u["st"]:
            continue
        k = min(u["k"], 7)
        ref = f"{k}.{u['label']}"
        base = ref
        c = 1
        while ref in used:
            c += 1; ref = f"{base}~{c}"
        used.add(ref)
        per.setdefault(k, []).append(u["label"])
        extra = {"scan_pages": sorted(u["pages"])}
        if u.get("unnumbered") is not None:
            extra["source_number"] = u["unnumbered"]
            extra["note"] = "dohā number printed/transcribed out of sequence; not used as reference"
        if u.get("printed"):
            extra["source_number"] = u["printed"]
            extra["ref_inferred"] = "dohā number misprinted in the source; corrected from the sequence"
        if u.get("gap") or u.get("gap_before"):
            extra["incomplete"] = ("part of this group lies on scan pages that are not proofread on Wikisource "
                                   "(mūla not separable from the ṭīkā); only the proofread part is given")
        # title-page residue before the first numbered group (e.g. "सटीक रामचरितमानस / गोस्वामी तुलसीदासजी") is a heading
        kind = "heading" if u["label"] == "0+" and not any(t in ("do", "so", "sl") for t, _ in u["st"]) else "verse"
        ps.append(Passage(ref=ref, text="\n".join(x for _, ls in u["st"] for x in ls), kind=kind, lang="awa",
                          path=[RCM_KANDA[k - 1], "मङ्गलाचरण" if u["label"] == "0" else f"दोहा {u['label']}"],
                          ref_label=f"Rāmacaritamānasa, {RCM_KANDA_EN[k - 1]} {u['label']}", extra=extra))
    notes, okk = [], True
    for k in range(1, 8):
        labels = per.get(k, [])
        got = {int(re.match(r"\d+", x).group()) for x in labels if re.fullmatch(r"\d+[a-d]?", x)}
        miss = [i for i in range(1, RCM_STD_DOHAS[k - 1] + 1) if i not in got]
        notes.append(f"{RCM_KANDA_EN[k - 1]}: {len([i for i in got if i <= RCM_STD_DOHAS[k - 1]])} of "
                     f"{RCM_STD_DOHAS[k - 1]} dohā groups (highest {max(got) if got else 0}), absent "
                     f"{_ranges(miss) or 'none'}")
        okk = okk and not miss
    inc = sum(1 for p in ps if p.extra.get("incomplete"))
    fixed = sum(1 for p in ps if p.extra.get("source_number"))
    note = ("Count check per kāṇḍa (dohā numbers found vs the standard Gītā Press count): " + "; ".join(notes)
            + (f". Kāṇḍas not ingested (damaged numbering): {', '.join(RCM_KANDA_EN[k - 1] for k in bad_k)}" if bad_k else "")
            + f". {len(gaps_pages)} of {len(RCM_PAGES)} scan pages are not proofread/transcribed and were skipped "
              f"(their text is raw OCR mixing mūla and ṭīkā); {inc} groups are incomplete because of this. "
              f"{fixed} misprinted dohā numbers corrected from the sequence (printed number in extra.source_number).")
    pages = [_rcm_page_title(n) for n in RCM_PAGES]
    e = wed("hi", "ramcharitmanas.awa.wikisource-belvedere", "ramcharitmanas",
            "Rāmacaritamānasa of Tulasīdāsa (Belvedere Press, Prayag) — mūla", pages, author="Tulasīdāsa",
            script="Deva",
            ref_system="<kāṇḍa 1–7>.<dohā number> — each passage groups the caupāīs (and chands) with the dohā/sorathā "
                       "that closes them; <kāṇḍa>.0 = opening ślokas/sorathās; '<n>+' = material after the last dohā",
            completeness="partial",
            notes="Language: Awadhi (lang 'awa'). Mūla only, from the proofread pages (pagequality 3–4) of the "
                  "Belvedere Press edition with Hindi ṭīkā (index रामचरितमानस.pdf on hi.wikisource); the ṭīkā and the "
                  "non-proofread pages are not ingested. Caupāī numbers ॥n॥ and dohā numbers are kept in the text.")
    e.lang = "awa"
    e.source_url = (f"{page_url('hi', 'अनुक्रमणिका:' + RCM_INDEX)} (scan pages {RCM_PAGES[0]}–{RCM_PAGES[-1]}: "
                    f"{page_url('hi', _rcm_page_title(RCM_PAGES[0]))} …)")
    def _src(raw: str) -> str:              # page text with formatting wrappers unwrapped, other templates dropped
        raw = re.sub(r"(?s)<noinclude>.*?</noinclude>", "", raw)
        raw = re.sub(r"(?i)\{\{\s*(?:gap|nop)\s*(?:\|[^}]*)?\}\}", "", raw)
        wrap = re.compile(r"(?is)\{\{\s*(?:larger|x-larger|xx-larger|smaller|block center|center|bold|right|float right|c)\s*\|"
                          r"((?:(?!\{\{|\}\}).)*)\}\}")
        while True:
            new = wrap.sub(r"\1", raw)
            if new == raw:
                break
            raw = new
        return clean_wikitext(raw)
    srcs = "\n".join(_src(ws_try(ws_raw, "hi", t) or "") for t in pages)
    # proofread pages still carry OCR slips such as ॉ/ॅ for ँ; up to 6% such groups are kept but flagged
    r = emit_edition(e, ps, srcs, script="Deva", count_ok=okk and inc == 0, count_notes=note, max_garbled_share=0.06)
    return [r] if r else []


def hindi() -> list[str]:
    made = ramcharitmanas()
    for w, why in [("hanuman-chalisa", "no page 'हनुमान चालीसा' (or variants) on hi.wikisource; the Tulasīdāsa author "
                                       "page lists only रामचरितमानस and कवितावली"),
                   ("vinaya-patrika", "not transcribed on hi.wikisource (no page 'विनय पत्रिका'/'विनयपत्रिका')"),
                   ("kavitavali-tulsidas", "found on hi.wikisource (index कवितावली.pdf, an edition with a Hindi ṭīkā: "
                                           "'अर्थ', 'शब्दार्थ' after every kavitta), but many scan pages are only at "
                                           "pagequality 1 (raw OCR with mūla and ṭīkā run together, e.g. page १०५); "
                                           "separating the mūla needs the same page-by-page pipeline as the Mānas and "
                                           "was not done in this pass")]:
        skip(w, "hi", "wikisource-hi", why)
    return made


# ============================================================================================ Kannada
# Vacanas of Basavaṇṇa, Akkamahādēvi and Allamaprabhu: one Wikisource page per vacana (some pages hold several
# vacanas run together; they are split after each line carrying the poet's aṅkita/signature).

# aṅkita stems (cover the variants ಕೂಡಲಸಂಗಮದೇವ/ಕೂಡಲಸಂಗನ/ಕೂಡಲಸಂಗಯ್ಯ, ಚೆನ್ನ/ಚನ್ನಮಲ್ಲಿಕಾರ್ಜುನ, ಗುಹೇಶ್ವರ/ಗುಹೇಶ)
KN_AUTHORS = [("ಬಸವಣ್ಣ", "basavanna-vachanas", "Basavaṇṇa", "ಕೂಡಲಸಂಗ"),
              ("ಅಕ್ಕಮಹಾದೇವಿ", "akkamahadevi-vachanas", "Akkamahādēvi", "ಮಲ್ಲಿಕಾರ್ಜುನ"),
              ("ಅಲ್ಲಮಪ್ರಭು", "allamaprabhu-vachanas", "Allamaprabhu", "ಗುಹೇಶ")]
KN_META = re.compile(r"^(ಲೇಖಕರು|ಶೀರ್ಷಿಕೆ|ವರ್ಷ|ಪ್ರಕಾಶಕರು|ಮೂಲ|ಪುಟಗಳು|ಅನುವಾದ|ಟಿಪ್ಪಣಿ|ರಚನೆ)\s*:")


def _kn_lines(title: str) -> tuple[list[str], str] | None:
    import os
    from .fetch import cache_path
    if any(len(c.replace(" ", "_").encode()) > 235 for c in title.split("/")):
        return None                         # cache file name would exceed the file-system limit (255 bytes)
    if os.environ.get("REGIONAL_CACHED_ONLY") and not cache_path(ws_url("kn", title, "render")).exists():
        return None
    h = ws_try(ws_render, "kn", title)
    if h is None:
        return None
    s = ws_content_soup(h)
    for el in s.select("table, .mw-heading, h2, h3"):
        el.decompose()
    blocks = s.select(".poem")
    lines = []
    for node in (blocks or [s]):
        lines += [x.strip() for x in html_to_lines(node)]
    lines = [x for x in lines if x and not KN_META.match(x)]
    return lines, html_text(str(s))


KN_MIN_VACANA = 80      # characters: a "vacana" shorter than this after a split is the tail of the previous one


def _split_ankita(lines: list[str], ankita: str) -> list[list[str]]:
    """Split a page holding several vacanas after lines that carry the aṅkita.  Heuristic, conservative:
    no split after an aṅkita line ending in ',' or ';' (the sentence runs on), and any resulting piece shorter than
    KN_MIN_VACANA characters is joined to the preceding piece (vacanas often run on for a few words after the
    signature, and many pages put one word per line)."""
    out, buf = [], []
    for ln in lines:
        buf.append(ln)
        if ankita in ln.replace(" ", "") and not ln.rstrip().endswith((",", ";")):
            out.append(buf); buf = []
    if buf:
        out.append(buf)
    merged: list[list[str]] = []
    for part in out:
        if merged and len("".join(part).replace(" ", "")) < KN_MIN_VACANA:
            merged[-1] = merged[-1] + part
        else:
            merged.append(part)
    if len(merged) > 1 and len("".join(merged[0]).replace(" ", "")) < KN_MIN_VACANA:
        merged[1] = merged[0] + merged[1]
        merged.pop(0)
    return merged


def kannada() -> list[str]:
    made = []
    for page, wid, name, ankita in KN_AUTHORS:
        raw = ws_try(ws_raw, "kn", page)
        if raw is None:
            skip(wid, "kn", "wikisource-kn", "author page missing"); continue
        titles = []
        for l in re.findall(r"^#.*?\[\[([^\]|]+)", raw, re.M):
            l = re.sub(r"\s+", " ", l).strip()
            if l not in titles:
                titles.append(l)
        ps, srcs, pages, missing, seen, multi, noank = [], [], [], [], set(), 0, 0
        for t in titles:
            r = _kn_lines(t)
            if r is None:
                missing.append(t); continue
            lines, src = r
            if not lines:
                missing.append(t); continue
            pages.append(t); srcs.append(src)
            parts = _split_ankita(lines, ankita)
            if len(parts) > 1:
                multi += 1
            for part in parts:
                key = re.sub(r"\W", "", "".join(part))
                if key in seen:
                    continue
                seen.add(key)
                n = len(ps) + 1
                extra = {"page_title": t}
                if ankita not in "".join(part).replace(" ", ""):
                    extra["no_ankita"] = True; noank += 1
                ps.append(Passage(ref=str(n), text="\n".join(part), kind="verse", path=[t],
                                  ref_label=f"{name}, vacana {n}", extra=extra))
        note = (f"Count check: the author page lists {len(titles)} vacana pages; {len(pages)} read, {len(missing)} "
                f"missing/empty (red links or too-long titles){': ' + ', '.join(missing[:5]) + ' …' if missing else ''}; "
                f"{len(ps)} vacanas after splitting {multi} multi-vacana pages at the aṅkita '{ankita}' and dropping "
                f"exact duplicates; {noank} passages lack the aṅkita (fragments or sung versions).")
        e = wed("kn", f"{wid}.kn.wikisource", wid, f"Vacanas of {name} ({page})", pages, author=name, script="Knda",
                ref_system="sequential within source (no standard numbering): order of the author page's list",
                completeness="partial",
                notes=f"One passage per vacana; aṅkita (signature) '{ankita}'. Kannada Wikisource transcriptions "
                      f"(various sources, partly modernised spelling; some pages carry sung versions with repeat marks; "
                      f"some pages set one word per line, kept as in the source). Pages holding several vacanas are "
                      f"split heuristically after aṅkita lines (not after a line ending in ',' or ';'; pieces under "
                      f"{KN_MIN_VACANA} characters rejoined), so a few passages may still hold two vacanas or half of one; "
                      f"extra.page_title names the Wikisource page.")
        r = emit_edition(e, ps, "\n".join(srcs), script="Knda", count_ok=not missing and noank == 0, count_notes=note)
        if r:
            made.append(r)
    skip("purandara-dasa-kirtanas", "kn", "wikisource-kn",
         "no Purandara Dāsa collection found on kn.wikisource in this pass (author page lists no transcribed kīrtanas)")
    return made
