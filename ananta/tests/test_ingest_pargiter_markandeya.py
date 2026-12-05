"""Pargiter, The Mārkaṇḍeya Purāṇa (1904): layout split, canto/verse segmentation and notes, on synthetic
djvu-layout pages (no network)."""
from collections import Counter

from ananta.ingest import pargiter_markandeya as P

H, NOTE_H, PITCH = 26.0, 20.0, 46
TEXT_L, NUM_L, CENTRE_L, NOTE_L = 200, 140, 420, 200


def page(lines: list[tuple[str, str]], head: str = "THE MARKANDEYA PURANA. 1", notes: list[str] = ()) -> list[list]:
    """lines: (kind, text) with kind 'n' = margin-numbered (text starts with the number), 't' = text line,
    'c' = centred line."""
    out = [[300, 60, H, head]]
    top = 140
    for kind, text in lines:
        left = {"n": NUM_L, "t": TEXT_L, "c": CENTRE_L}[kind]
        out.append([left, top, H, text])
        top += PITCH
    top += 2 * PITCH
    for i, t in enumerate(notes):
        out.append([NOTE_L + (15 if i == 0 or t.startswith("*") else 0), top, NOTE_H, t])
        top += 30
    return out


def test_split_page_separates_head_margin_numbers_and_notes():
    st = Counter()
    raw = page([("t", "and so the long line of the text continues here."),
                ("n", "5 The sage spoke these words to the assembled birds."),
                ("t", "They listened in silence and bowed their heads low."),
                ("t", "Then the king went forth into the forest alone.")],
               notes=["* A foot-note on the text, in the smaller type here.",
                      "continued on a second line of the note block here."])
    pg = P.split_page(1, raw, st)
    assert [ln.text for ln in pg.head] == ["THE MARKANDEYA PURANA. 1"]
    assert pg.body[1].num == "5" and pg.body[1].text.startswith("The sage")
    assert all(ln.num is None for ln in (pg.body[0], pg.body[2], pg.body[3]))
    assert len(pg.notes) == 2 and pg.notes[0].text.startswith("* A foot-note")


def test_split_point():
    assert P.split_point("", "Anything at all") == 0
    assert P.split_point("He went away.", "Then he came back") == 0
    # the śloka begins after the first sentence end in the line
    assert P.split_point("and he said", "nothing more. Then the queen rose") == len("nothing more. ")
    # no sentence boundary: the śloka begins mid-sentence
    assert P.split_point("and he said", "nothing more to the king and") is None
    assert P.split_point("and he said", "Whatever", new_para=True) == 0


def _book():
    p1 = page([("t", "REVERENCE TO THE ADORABLE VASUDEVA"),
               ("c", "Canto I."),
               ("c", "The Questions of Jaimini."),
               ("n", "1 Jaimini, the disciple of Vyasa, questioned the great*"),
               ("t", "muni Markandeya, who was engaged in austerities,"),
               ("n", "2 saying: O adorable sir, the Mahabharata was composed"),
               ("t", "by Vyasa, and it is full of pure meaning and virtue."),
               ("n", "3 I wish to learn about it from thee, O sage."),
               ("t", "For the doubt has arisen in my mind and stays there.")],
              notes=["* Or, ascetic. The word occurs often.", "See the Introduction."])
    p2 = page([("n", "4 Markandeya spoke the words that follow at length."),
               ("t", "The time for religious rites has come, O sage, and"),
               ("c", "Canto II."),
               ("c", "The Birth of the Birds."),
               ("n", "1 Markandeya spoke. In the old time the birds were"),
               ("t", "born of a heavenly nymph and lived in the forest."),
               ("n", "2 They grew up and learnt the Vedas from the sage.")],
              head="2 MARKANDEYA PURANA.")
    return [p1, p2]


def test_parse_cantos_verses_and_notes():
    parsed = P.parse(_book())
    assert [ct.n for ct in parsed.cantos] == [1, 2]
    assert parsed.cantos[0].titles == ["The Questions of Jaimini."]
    v1 = parsed.verses[1]
    assert [v.n for v in v1] == [1, 3, 4]
    # śloka 2 begins inside the sentence of śloka 1 ('... austerities, saying: ...'): it shares that passage
    assert v1[0].covers == [2]
    assert v1[0].notes and v1[0].note_anchor[0] == "mark"
    assert v1[0].notes[0][0].startswith("* Or, ascetic")
    # the passage before ends a sentence, so śloka 3 starts at its line
    assert " ".join(v1[1].lines).startswith("I wish to learn")
    assert [v.n for v in parsed.verses[2]] == [1, 2]
    assert parsed.stats["duplicate_pages_dropped"] == 0


def test_join_strips_marks_and_joins_soft_hyphens():
    st = Counter()
    vocab = P.ia_ocr.Vocab([])
    out = P.join(["the great* sage spoke to the as¬", "sembled birds."], vocab, st)
    assert out == "the great sage spoke to the assembled birds."
    assert st["footnote_marks_removed"] == 1 and st["hyphen_joined_abbyy_soft"] == 1


def test_verbatim_check_ignores_margin_numbers_and_joins():
    raw = "12 The king went forth into the great for-\nest, and 13 there he saw the hermit¬\nage of the sage Medhas.\n"
    ok, n, fails = P.verbatim_check(["The king went forth into the great forest, and there he saw the hermitage "
                                     "of the sage Medhas."], raw, k=1)
    assert (ok, n, fails) == (1, 1, [])
    ok, _n, fails = P.verbatim_check(["The queen went forth into the great forest, and there she saw nobody at "
                                      "all in that place."], raw, k=1)
    assert ok == 0 and fails == ["0"]
