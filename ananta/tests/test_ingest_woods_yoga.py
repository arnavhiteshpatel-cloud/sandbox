"""Woods, The Yoga-System of Patañjali (1914, IA OCR) — layer segmentation on a synthetic _djvu.xml, no network.

The fixture imitates the scan's geometry: sūtras in medium type (word height ~46 px, line pitch ~70), Vyāsa's
Comment in large type (~49 px, pitch ~78), Vācaspati's Explanation in small type (~39 px, pitch ~66), a running head,
foot-notes at the page foot and a binder's sheet signature.
"""
import gzip
import json
from collections import Counter

from ananta.ingest import woods_yoga as W


def _line(text, left, top, h, right=None):
    words = text.split()
    right = right or left + 30 * len(text)
    step = (right - left) / max(1, len(words))
    out = []
    for i, w in enumerate(words):
        x1 = int(left + i * step)
        x2 = int(left + (i + 1) * step) - 10
        out.append(f'<WORD coords="{x1},{top + h},{x2},{top}">{w}</WORD>')
    return "<LINE>" + "".join(out) + "</LINE>"


def _page(paras):
    """paras: list of lists of (text, left, top, h[, right])."""
    body = "".join("<PARAGRAPH>" + "".join(_line(*ln) for ln in p) + "</PARAGRAPH>" for p in paras)
    return f"<OBJECT>{body}</OBJECT>"


def _xml(pages):
    return ("<DjVuXML><BODY>" + "".join(_page(p) for p in pages) + "</BODY></DjVuXML>").encode()


FULL = 2000      # right edge of a full line

PAGE1 = [
    [("i. 1 — ] Book I. Concentration [3", 300, 280, 50, FULL)],                     # running head
    [("May he, who, having abandoned his primal form, is ready", 200, 420, 49, FULL),
     ("to show grace, protect you.", 200, 498, 49, 900)],
    [("BOOK FIRST", 900, 600, 50, 1300)],
    [("1. Now the exposition of yoga [is to be made].", 200, 700, 46, 1500)],
    [("This is the Comment on the first sutra and it is long enough", 200, 776, 49, FULL),
     ("to fill a line of the large type used for it.", 200, 854, 49, 1100)],
    [("1. Now the exposition of yoga [is to be made]. The word now", 200, 960, 39, FULL),
     ("indicates a beginning, says the explanation in small type.", 200, 1026, 39, 1400)],
    [("Furthermore,", 200, 1110, 49, 500)],                         # Vyāsa's lead-in to the next sūtra
    [("2. Word and intended-object and presented-idea are con-", 200, 1200, 46, FULL),
     ("fused because they are erroneously identified with each", 200, 1270, 46, FULL),
     ("other. By constraint upon the distinctions between them", 200, 1340, 46, FULL),
     ("[there arises the intuitive] knowledge of the cries of", 200, 1410, 46, FULL),
     ("all living beings.", 200, 1480, 46, 700),
     ("2. [Perfection] by drugs is by an elixir in the mansions", 200, 1556, 49, FULL),
     ("of the demons. And in this sense it has been said,", 200, 1634, 49, FULL)],
    [("\"The aspects from their utmost height", 600, 1712, 49, 1500)],
    [("Come not within the range of sight.\"", 650, 1790, 49, 1500)],
    [("1 A foot-note set in two columns which the OCR interleaves.", 200, 2950, 36, FULL),
     ("sense of cause : cp. iii. 44.", 300, 3006, 35, 900)],
    [("G [h.o.s. 17]", 300, 3070, 50, 700)],                                         # sheet signature
]

PAGE2 = [
    [("3. The fluctuations are of five kinds and are hindered", 200, 500, 46, FULL),
     ("or unhindered.", 200, 570, 46, 600)],
    [("They are hindered when caused by the hindrances.", 200, 650, 49, 1700)],
    [("APPENDIX", 900, 900, 50, 1300)],
]

SYNOPSIS = {(1, 1): "Now the exposition of yoga [is to be made],",
            (1, 2): "Word and intended-object and presented-idea are confused because they are erroneously "
                    "identified with each other.",
            (1, 3): "The fluctuations are of five kinds and are hindered or unhindered."}


def _segment(pages=(PAGE1, PAGE2), synopsis=SYNOPSIS):
    lines = W.read_lines(_xml(list(pages)))
    st = Counter()
    for pg in lines:
        W.classify_page(pg, st)
    segs, found = W.segment(lines, st, synopsis)
    return lines, segs, found, st


def _texts(segs, layer):
    return [(s.sutra, " ".join(x.text for p in s.paras for x in p)) for s in segs if s.layer == layer]


def test_read_lines_keeps_paragraphs_and_geometry():
    lines = W.read_lines(_xml([PAGE1]))[0]
    assert lines[0].text.startswith("i. 1")
    assert lines[1].para == lines[2].para != lines[3].para
    assert lines[1].h == 49 and lines[1].left == 200


def test_heads_signatures_and_footnotes_are_dropped():
    lines, segs, found, st = _segment()
    cls = {ln.text: ln.cls for ln in lines[0]}
    assert cls["i. 1 — ] Book I. Concentration [3"] == "head"
    assert cls["G [h.o.s. 17]"] == "head" and st["sheet_signatures"] == 1
    assert cls["1 A foot-note set in two columns which the OCR interleaves."] == "note"
    every = " ".join(t for layer in ("sutra", "vyasa", "vacaspati") for _, t in _texts(segs, layer))
    assert "foot-note" not in every and "h.o.s" not in every


def test_sutras_follow_their_type_and_the_synopsis():
    _, segs, found, st = _segment()
    sutras = dict(_texts(segs, "sutra"))
    assert found[1] == [1, 2, 3]
    assert sutras[1] == "1. Now the exposition of yoga [is to be made]."
    # a two-sentence sūtra in sūtra type is kept whole; the Comment in large type after it is not part of it
    assert sutras[2].endswith("knowledge of the cries of all living beings.")
    assert "Perfection" not in sutras[2]
    assert sutras[3] == "3. The fluctuations are of five kinds and are hindered or unhindered."


def test_numbered_comment_line_is_not_taken_for_a_sutra():
    pages = [PAGE1[:7] + [[("2. [Perfection] by drugs is by an elixir in the mansions", 200, 1200, 46, FULL),
                           ("of the demons.", 200, 1270, 46, 600)]] + PAGE1[7:], PAGE2]
    _, segs, found, st = _segment(pages)
    assert st["numbered_line_not_the_sutra_per_synopsis"] == 1
    assert dict(_texts(segs, "sutra"))[2].startswith("2. Word and intended-object")
    _, segs, found, st = _segment(pages, synopsis={})          # without the synopsis the list item is taken
    assert dict(_texts(segs, "sutra"))[2].startswith("2. [Perfection]")


def test_layers_lead_in_and_verse():
    _, segs, found, st = _segment()
    vyasa, vacaspati = _texts(segs, "vyasa"), _texts(segs, "vacaspati")
    assert any(s == 1 and t.startswith("This is the Comment") for s, t in vyasa)
    assert any(s == 1 and t.startswith("1. Now the exposition") for s, t in vacaspati)     # small type
    assert (2, "Furthermore,") in vyasa                                    # lead-in filed under the next sūtra
    comment2 = [t for s, t in vyasa if s == 2 and "Perfection" in t][0]
    assert comment2.endswith("Come not within the range of sight.\"")          # the indented verse stays joined


def test_sutra_stop_rules():
    ln = W.Line(0, 200, FULL, 100, 46, "other. By constraint upon the distinctions between them", base=146)
    same_type = W.Line(0, 200, FULL, 170, 46, "[there arises the intuitive] knowledge", base=216)
    comment = W.Line(0, 200, FULL, 178, 49, "With regard to these [three,] voice has", base=227)
    assert W._sutra_stop(ln.text, ln, same_type) is None                 # the sūtra goes on
    split = W.Line(0, 200, FULL, 100, 45, "in an inverse way, and the removal of obstacles. Whatever", base=145)
    assert W._sutra_stop(split.text, split, comment) == "Whatever"       # the Comment starts mid-line
    junk = W.Line(0, 200, FULL, 100, 47, 'latent-deposits the Igvara is a special kind of Self. wv**"^', base=147)
    assert W._sutra_stop(junk.text, junk, same_type) == ""
    assert W._sutra_end("with reference to Ananta —") and not W._sutra_end("to the end that")


def test_synopsis_parser_and_agreement():
    text = ("Sutras translated in groups\n\ni. 1 Now the exposition of yoga [is to be made], i. 2 Yoga is the\n"
            "restriction of the fluctuations of mind-stuff.\n\nii. 47 By relaxation of effort.\n")
    syn = W.read_synopsis(text)
    assert syn[(1, 2)] == "Yoga is the restriction of the fluctuations of mind-stuff."
    assert syn[(2, 47)].startswith("By relaxation")
    assert W._agrees("34. Or [he gains stability] by expulsion and retention of",
                     "Or [the yogin attains the undisturbed calm] by expulsion and retention of breath.")
    assert not W._agrees("2. [Perfection] by drugs is by an elixir-of-life",
                         "The mutation into another birth is the result of the filling in of the evolving-causes")
    assert W._agrees("22. Though it has ceased", "Though it has")           # synopsis broken off
    assert W._agrees("anything", None)


def test_build_writes_three_editions(tmp_path):
    lines = W.read_lines(_xml([PAGE1, PAGE2]))
    r = W.build(lines, "https://archive.org/download/x/x_djvu.txt", "https://archive.org/download/x/x_djvu.xml",
                "0" * 64, "THE YOGA-SYSTEM OF PATANJALI … 1914", tmp_path, {"now", "the", "word"}, SYNOPSIS)
    assert r["passages"][W.SUTRA_ED] == 3 and r["found"] == 3
    rows = [json.loads(x) for x in gzip.open(tmp_path / f"{W.SUTRA_ED}.jsonl.gz", "rt")]
    assert [x["ref"] for x in rows] == ["1.1", "1.2", "1.3"]
    assert rows[0]["text"] == "Now the exposition of yoga [is to be made]."          # printed number stripped
    assert rows[0]["extra"]["printed_number"] == "1"
    meta = json.loads((tmp_path / f"{W.VYASA_ED}.meta.json").read_text())
    assert meta["kind"] == "commentary-translation" and meta["commentary_on"] == "yoga-sutra"
    assert "retrieval=study" in meta["notes"] and meta["completeness"] == "partial"
    vy = {json.loads(x)["ref"]: json.loads(x)["text"] for x in gzip.open(tmp_path / f"{W.VYASA_ED}.jsonl.gz", "rt")}
    assert vy["1.2.p1"] == "Furthermore,"
    assert "synopsis" in json.loads((tmp_path / f"{W.SUTRA_ED}.meta.json").read_text())["validation_notes"]
