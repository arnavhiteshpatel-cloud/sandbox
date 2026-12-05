"""Growse, The Rámáyana of Tulsí Dás (6th ed.) scan parser — synthetic DjVu fixtures, no network."""
from ananta.ingest import growse_tulsidas as g
from ananta.ingest import pd_scan_common as c
from tests.djvu_fixture import BODY_H, BODY_PITCH, make_djvu


def test_parse_label_variants():
    d = g.parse_label("Dohd 34-36. tfC")
    assert d["kind"] == "doha" and d["start"] == {34} and d["end"] == {36} and d["clean"]
    assert g.parse_label("Chaupdi.")["kind"] == "chaupai"
    assert g.parse_label("Sorathd 1.")["kind"] == "soratha"
    assert g.parse_label("Ghhand 13.")["kind"] == "chhand"
    # running text that merely starts like a label word is not a label
    assert g.parse_label("Do thou hearken to the story of the lord") is None


def test_assign_numbers_uses_clean_anchors_and_ocr_readings():
    labels = [g.parse_label(x) for x in ["Dohd 1.", "Dohd 2.", "Dohd S.", "Dohd 4.", "Dohd 6.", "Dohd 7."]]
    res, notes = g.assign_numbers(labels)
    assert [r[0] for r in res] == [1, 2, 3, 4, 6, 7]   # 'S' read as 3; the printed jump 4 → 6 is kept
    assert res[2][2] == "read" and len(notes) == 1


PAGES = [
    [("body", ["BOOK II."]),
     ("body", ["AYODHYA."]),
     ("body", ["Sanskrit Invocation."]),
     ("body", ["May he on whose left side shines resplendent the", "daughter of the mountain-king, protect me."]),
     ("body", ["Doha I."]),
     ("body", ["Cleansing the mirror of my soul with the sand from", "the lotus feet of the holy guru, I sing."]),
     ("body", ["Chaupdi."]),
     ("body", ["From the day that Rama came home married, there", "was daily rejoicing in the city."]),
     ("body", ["Dohd 2."]),
     ("body", ["All the people of the city were glad, and the", "king's heart was full of joy.*"]),
     ("note", ["* The translator follows the reading of the", "Benares manuscript here."])],
    [("body", ["AYODHYA. 213"]),
     ("body", ["Chaupdi."]),
     ("body", ["Then the king spoke to the sage Vasishtha and", "said what was in his heart."]),
     ("body", ["Dohd 3."]),
     ("body", ["The sage replied with a gentle smile."]),
     ("body", ["[Thus endeth the book entitled Ayodhya, composed by", "Tulsi Das.]"])],
]


def test_groups_refs_and_notes():
    # book I is absent from the fixture: the first BOOK heading still counts as book 1
    out = g.parse(c.djvu_pages(make_djvu(PAGES)), BODY_PITCH, BODY_H)
    refs = [(gr["book"], gr["n"]) for gr in out.groups]
    assert refs == [(1, 0), (1, 1), (1, 2), (1, 3), (1, "colophon")]
    texts = {gr["n"]: g.group_text(gr, out.stats) for gr in out.groups}
    assert texts[0].startswith("May he on whose left side")       # invocation kept apart from dohā 1
    assert "AYODHYA" not in texts[0]                                # book title under BOOK heading dropped
    assert texts[2].startswith("From the day that Rama")           # caupāīs grouped with their closing dohā
    assert texts[2].endswith("full of joy.")                        # foot-note mark removed …
    assert any("Benares manuscript" in n for n in out.groups[2]["notes"])   # … and the note kept separately
    assert "AYODHYA. 213" not in texts[3]                           # running head removed
    assert texts["colophon"].startswith("[Thus endeth")
