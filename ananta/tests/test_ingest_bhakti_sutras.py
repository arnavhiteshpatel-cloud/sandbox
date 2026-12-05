"""Bhakti-sūtra scan parsers (Sturdy's Nārada, Cowell's Śāṇḍilya) — synthetic fixtures, no network."""
from ananta.ingest import bhakti_sutras as b
from ananta.ingest import pd_scan_common as c


def L(page, left, top, h, text):
    return c.DLine(page, left, top, top + h, h, text)


def _sturdy_pages():
    # page 1: Introduction; page 2: title, sūtras 1–2 (small type, hanging indent), commentary in body type
    p1 = [L(1, 400, 500, 50, "INTRODUCTION."),
          L(1, 500, 700, 75, "There is always plenty of opposition to doctrines"),
          L(1, 400, 826, 75, "that are new or strange, and the philosophies of"),
          L(1, 400, 952, 75, "the East are still so with the great majority."),
          L(1, 400, 1078, 75, "One of the current objections which passes freely")]
    p2 = [L(2, 700, 500, 50, "NARADA SUTRA ;"),
          L(2, 620, 700, 78, "INQUIRY INTO LOVE (Bhakti jijnasa)."),
          L(2, 585, 900, 60, "1. We will now explain Love (bhakti)."),
          L(2, 585, 990, 60, "2. Its nature is extreme devotion (prema-rupa) to"),
          L(2, 718, 1080, 60, "some one."),
          L(2, 496, 1300, 75, "We are met at the outset in these verses with two"),
          L(2, 396, 1426, 75, "words bhakti and prema. The first has often been"),
          L(2, 396, 1552, 75, "translated by faith, and thus confusion has arisen."),
          L(2, 396, 1678, 75, "It signifies devotion, love, loyalty to something")]
    return [p1, p2]


def test_sturdy_sutras_and_commentary():
    pages = _sturdy_pages()
    vocab = c.Vocabulary()
    for pg in pages:
        for ln in pg:
            vocab.add_text(ln.text)
    res = b.parse_sturdy(pages, vocab)
    assert sorted(res.sutras) == [1, 2]
    assert c.join_lines(res.sutras[2]["lines"]) == "Its nature is extreme devotion (prema-rupa) to some one."
    refs = [x["ref_n"] for x in res.comments]
    assert refs[0] == "intro" and refs[-1] == 1                  # commentary after sūtras 1–2 → group of 1
    assert res.comments[-1]["covers"] == [1, 2]
    assert res.comments[-1]["text"].startswith("We are met at the outset")


def test_garbled_transliteration_line():
    vocab = c.Vocabulary({"he", "who", "knows", "it", "as", "slayer", "and", "deems", "slain"})
    assert b._garbled_line("Ya enomi vetti hcmtdram, ya^camam momyate hatcun.", vocab)
    assert not b._garbled_line("He who knows it as slayer and he who deems it slain", vocab)


def test_cowell_marker_choice_with_ocr_digits():
    # '(16)' printed for 15 is accepted because the next marker reads 16; a stray '(30)' is skipped
    markers = [(0, 0, "14"), (1, 0, "16"), (2, 0, "30"), (3, 0, "16"), (4, 0, "17")]
    chosen = b.choose_markers(markers, 17)
    assert chosen[(1, 0)] == (15, "read") and chosen[(3, 0)] == (16, "printed")
    assert 15 in b.marker_candidates("16") and 35 in b.marker_candidates("36")
