"""Bühler, Sacred Laws of the Āryas (SBE 2, 14): section headings, sūtra numbering and notes on synthetic DjVu
fixtures (no network)."""
from ananta.ingest import buhler_dharmasutras as B
from ananta.ingest import pd_scan_common as c
from tests.djvu_fixture import BODY_H, BODY_PITCH, make_djvu

EXPECTED = {"apastamba": [((1, 1), 3), ((1, 2), 2), ((1, 3), 2)],
            "gautama": [((1, 1), 2)], "vasishtha": [], "baudhayana": []}

PAGES = [
    [("body", ["PRASNA I, PATALA 1, KHANDA 1."]),
     ("body", ["1. Now, therefore, we will declare the acts", "productive of merit which form part of the customs."]),
     ("body", ["2. The authority (for these duties) is the agreement", "of those who know the law,"]),
     ("body", ["3. And (the authorities for the latter are) the Vedas", "alone."]),
     ("note", ["1. Haradatta explains that the word means", "the customs of the virtuous."])],
    # the heading of khanda 2 is misread as 3; the real 3 follows: the first is relabelled 1.2
    [("body", ["2 APASTAMBA. I, 1, 2."]),
     ("body", ["PRASNA I, PATALA 1, KHANDA 3."]),
     ("body", ["1. A Brahmana shall be initiated in spring,"]),
     ("body", ["2. A Kshatriya in summer."]),
     ("body", ["PRASNA I, PATALA 1, KHANDA 3.", "i. Let him not sleep in the day-time."]),
     ("body", ["2. Let him obey his teacher."])],
    [("body", ["GAUTAMA. I, 1."]),
     ("body", ["CHAPTER I."]),
     ("body", ["1. The Veda is the source of the sacred law,"]),
     ("body", ["2. And the tradition and practice of those who know", "the Veda."]),
     ("note", ["2. Haradatta: tradition means the Smritis."])],
]


def _parse():
    pages = c.djvu_pages(make_djvu(PAGES))
    return B.parse(pages, BODY_PITCH, BODY_H, EXPECTED)


def test_sections_and_sutras():
    r = _parse()
    ap = [(s.key, s.n) for s in r.sutras["apastamba"]]
    assert ap == [((1, 1), 1), ((1, 1), 2), ((1, 1), 3), ((1, 2), 1), ((1, 2), 2), ((1, 3), 1), ((1, 3), 2)]
    assert r.sutras["apastamba"][0].lines[0].startswith("Now, therefore")
    assert any("misread" in i for i in r.issues)
    assert r.stats["heading_split_from_paragraph"] == 1
    assert [(s.key, s.n) for s in r.sutras["gautama"]] == [((1, 1), 1), ((1, 1), 2)]


def test_notes_attached_not_in_text():
    r = _parse()
    first = r.sutras["apastamba"][0]
    assert first.notes and first.notes[0][0].startswith("Haradatta explains")
    assert not any("Haradatta" in ln for w in B.WORKS for s in r.sutras[w] for ln in s.lines)
    assert r.sutras["gautama"][1].notes[0][0].startswith("Haradatta: tradition")


def test_heading_patterns():
    assert B._PRASNA.match("PKASNA I, PAT ALA 5, KHANDA 16.")
    m = B._CHAPTER.match("CHAPTER XI I L")
    assert m and m.group(1).replace(" ", "") == "XIIL"
    assert B.roman("XIV") == 14
    assert B.ref_of("vasishtha", (13,), 4) == "13.4"
    assert B.gautama_key(10) == (2, 1) and B.gautama_key(28) == (3, 10)


def test_editions_and_scope_note():
    assert set(B.EDITION.values()) == {f"{w}-dharmasutra.en.buhler" for w in B.WORKS}
    assert "1898" in B.LICENSE and "Bühler" in B.LICENSE
