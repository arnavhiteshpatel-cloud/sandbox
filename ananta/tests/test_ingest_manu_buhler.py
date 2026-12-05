"""Bühler, Laws of Manu (SBE 25) scan parser — synthetic DjVu fixtures, no network."""
from collections import Counter

from ananta.ingest import manu_buhler as m
from ananta.ingest import pd_scan_common as c
from tests.djvu_fixture import BODY_H, BODY_PITCH, make_djvu

PAGES = [
    [("body", ["CHAPTER I."]),
     ("body", ["1. The great sages approached Manu, who was seated", "with a collected mind, and, having duly worshipped",
               "him, spoke as follows :"]),
     ("body", ["2. 'Deign, divine one, to declare to us precisely", "and in due order the sacred laws of each of the",
               "(four chief) castes (varna) and of the intermediate ones."]),
     ("note", ["1. Medh. and Kull. explain that the sages came", "to Manu, who was seated in meditation."]),
     ("note", ["2. Gov. reads a different text here."])],
    [("body", ["4 LAWS OF MANU. I, 3."]),
     ("body", ["S. 'For thou, O Lord, alone knowest the purport,", "(i. e.) the rites, and the knowledge of the soul,",
               "taught in this whole ordinance of the Self-exis-", "tent.'"]),
     ("body", ["4. He, whose power is measureless, being thus", "asked by the high-minded great sages, duly honoured",
               "them, and answered, \"Listen!\""]),
     ("note", ["4. Medh. says that the sages are honoured by", "courteous words only."])],
]


def _parse():
    pages = c.djvu_pages(make_djvu(PAGES))
    return m.parse(pages, BODY_PITCH, BODY_H)


def test_verses_numbered_and_notes_separated():
    r = _parse()
    assert r.order == [(1, 1), (1, 2), (1, 3), (1, 4)]
    assert r.verses[(1, 1)]["lines"][0].startswith("The great sages")
    # foot-notes go to the verse they name, never into the verse text
    assert r.verses[(1, 1)]["notes"][0][0].startswith("Medh. and Kull.")
    assert r.verses[(1, 4)]["notes"][0][0].startswith("Medh. says")
    assert not any("Medh" in ln for v in r.verses.values() for ln in v["lines"])
    assert r.stats["running_heads_removed"] == 1
    assert r.verses[(1, 3)]["page"] == 4


def test_damaged_number_restored_from_sequence():
    r = _parse()
    # 'S.' is an OCR reading of '3.'; it is accepted because 3 is the expected next number
    assert r.verses[(1, 3)]["lines"][0].startswith("'For thou")


def test_hyphenation_join_counted():
    st = Counter()
    t = c.join_lines(["taught in this whole ordinance of the Self-exis-", "tent.'"], st)
    assert t.endswith("Self-existent.'") and st["hyphenation_joined"] == 1


def test_leading_number_and_running_head():
    cands, rest, clean = m.leading_number("12. Let him walk in that path")
    assert 12 in cands and clean and rest.startswith("Let him")
    assert m.leading_number("Let him walk in that path") is None
    assert m.is_running_head("IV, 145. THE HOUSEHOLDER.")
    assert m.is_running_head("4 LAWS OF MANU. I, 3.")
    assert not m.is_running_head("4. He, whose power is measureless, being thus")


def test_canon_totals_match_bühler():
    assert sum(m.CANON) == 2684 and len(m.CANON) == 12
    assert "historically situated" in m.CONTEXT_NOTE
