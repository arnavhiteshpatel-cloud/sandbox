"""Govindacharya's Rāmānuja Gītā-bhāṣya (1898, IA OCR) — helper functions on small fixtures, no network."""
from ananta.ingest import govindacharya_gita as G
from ananta.ingest import ia_ocr


def test_running_heads():
    assert G.is_head("GITA WITH RAMANUJA'S COMMENTARY. [Lec. II.")
    assert G.is_head("13-15]")                                   # odd-page verse range alone
    assert G.is_head("THE YOGA OF KNOWLEDGE. 47")
    assert not G.is_head("Thou grievest for those that deserve no grief, and talkest words of wisdom.")


def test_number_readings_and_ref_shift():
    assert G.num_values("I7") == [17] and G.num_values("S") == [5] and G.num_values("07") == []
    assert G._to701(13, 1) == 2 and G._to701(2, 47) == 47        # Lecture 13 is numbered in the 701-verse count
    assert G.counts([(1, 1), (1, 2), (2, 1)])[1] == 2


def test_pratika_lines_are_recognised():
    vocab = ia_ocr.Vocab([], {"whereas", "thou", "grievest"})
    assert G.is_pratika("Asochyan &c.", vocab)                  # OCR of the Devanagari verse opening + '&c.'
    assert not G.is_pratika("whereas thou grievest &c.", vocab)  # English words (reference vocabulary)
    assert not G.is_pratika("Thou grievest for those that deserve no grief and talkest wisely", vocab)


def test_lecture_spans_from_titles_bodies_and_colophons():
    lines = ["x"] * 950
    lines[100] = "PROEM BY RAMANUJA."
    for ch in range(1, 19):
        base = 1000 + ch * 40
        lines += [""] * (base - len(lines))
        lines += [f"LECTURE {['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII'][ch-1]}.",
                  "", f"{G.ORD[ch - 1]} LECTURE.", "1. text", "Thus closes the lecture."]
    spans = G.lecture_spans(lines)
    assert len(spans) == 18
    assert spans[0]["start"] == 101                         # Lecture 1 begins after the Proem heading
    assert spans[1]["title_line"] == 1080 and spans[1]["start"] == 1083
    assert all(s["colophon"] is not None for s in spans)
