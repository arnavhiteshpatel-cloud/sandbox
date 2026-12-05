"""Mitra, Yoga-Vásishtha (PG e-texts) parser — small fixture text, no network."""
from ananta.ingest import yoga_vasishtha_mitra as y

FIXTURE = """The Project Gutenberg eBook of The Yoga-Vasishtha (fixture)

*** START OF THE PROJECT GUTENBERG EBOOK THE YOGA-VASISHTHA ***

                              CONTENTS.

                                BOOK I.

             CHAPTER I.
             Introduction                                 1

             CHAPTER II.
             Reasons of Composing                         9

                            YOGA VÁSISHTHA.

                                BOOK I.

                              CHAPTER I.

                             INTRODUCTION.

  Argument.--Salutation, and the narrative of Sutíkshna.

Om, salutation to the self-same Reality, from whom all beings proceed,
by whom they are manifest.

2. He is the knower, the knowledge and all that is to be known.[1]

3. Agasti replied:--

As the flight of birds in the air is effected by means of both their
wings, so _emancipation_ is attained through both. 4. It is neither
our acts nor knowledge alone that produces emancipation.

(This is Mitra's bracketed explanation of the verse before.)

<5.> I reckon yonder sage as one of these waves.

                             CHAPTER II.

                     REASONS OF COMPOSING THE WORK.

Válmíki said:--Hear me, O king!

2-3. Bharadwája asked Brahmá to tell him the means of liberation.

                       *       *       *       *       *

                              CONCLUSION.

Mitra's closing essay is not part of the translation.

FOOTNOTES:

[1] A note of the translator on knowledge.

*** END OF THE PROJECT GUTENBERG EBOOK THE YOGA-VASISHTHA ***
"""


def _parse():
    out = y.YVParse()
    y.parse_volume(FIXTURE, 1, "1", out)
    return out


def test_refs_numbering_and_structure():
    out = _parse()
    refs = [f"{v.book}.{v.ch}.{v.v}" for v in out.verses]
    assert refs == ["1.1.1", "1.1.2", "1.1.3", "1.1.4", "1.1.5", "1.2.1", "1.2.2"]
    v1 = out.verses[0]
    assert v1.title == "INTRODUCTION." and v1.argument.startswith("Argument.--Salutation")
    assert not v1.numbered                               # Mitra prints verse 1 without a number
    assert out.verses[4].number_supplied                 # '<5.>' supplied by the PG transcriber
    assert out.verses[6].end == 3                        # '2-3.' covers two verses
    assert out.chapters["1"] == [1, 2]


def test_text_cleanup_and_notes():
    out = _parse()
    v2, v3, v4 = out.verses[1], out.verses[2], out.verses[3]
    assert y.verse_text(v2) == "He is the knower, the knowledge and all that is to be known."
    assert v2.notes[0]["text"] == "A note of the translator on knowledge." and v2.notes[0]["mark"] == "1"
    # speaker line and its paragraph form one passage; italics underscores removed
    assert y.verse_text(v3).startswith("Agasti replied:--\nAs the flight") and "_" not in y.verse_text(v3)
    # verse 4 printed inside verse 3's paragraph is split off (it is exactly the next number)
    assert y.verse_text(v4) == "It is neither our acts nor knowledge alone that produces emancipation."
    assert v4.notes and v4.notes[0]["after"] == "(gloss)"
    # back matter after the last chapter is dropped
    assert all("closing essay" not in y.verse_text(v) for v in out.verses)


def test_body_start_skips_contents():
    paras = y.split_paragraphs(y.body_of(FIXTURE))
    i = y.body_start(paras)
    assert any("YOGA" in ln for ln in paras[i][1]) or any("BOOK" in ln for ln in paras[i][1])
    assert out_chapters_after(paras, i) == ["I", "II"]


def out_chapters_after(paras, i):
    return [y._CHAPTER.match(p[0]).group(1) for _l, p in paras[i:] if y._CHAPTER.match(p[0])]
