"""Thibaut SBE 38 (Śaṅkara on Brahma-sūtra 2.3–4.4) OCR parser — synthetic fixture, no network."""
from ananta.ingest import ia_ocr
from ananta.ingest import sbe38_thibaut as S

FIXTURE = """VEDANTA-SUTRAS PART II
GEORGE THIBAUT

SECOND ADHYAYA.

THIRD PADA.

REVERENCE TO THE HIGHEST SELF.

1. (The ether) is not (produced), on account of the absence of scriptural statement.

In the first place the ether is considered. The opponent holds that the ether is not
produced, since the Chandogya does not mention it among the things created *.

* Chandogya Upanishad VI, 2, 3.

II ADHYAYA, 3 PADA, 2.

the ether is eternal and has no origin; this the opponent maintains with regard
to the scriptural passages.

2. But there is (a scriptural statement of the origin of the ether).

The word but discards the opponent's view. There is a scriptural statement about the
origin of the ether, viz. Taitt. Up. II, 1.

INDEX OF QUOTATIONS
"""


def test_parse_sutras_commentary_running_heads_and_notes():
    vocab = ia_ocr.Vocab(FIXTURE.splitlines(), set(ia_ocr.words(FIXTURE)))
    P = S.parse(FIXTURE, vocab)
    assert sorted(P.sutras) == ["2.3.1", "2.3.2"]
    assert P.sutras["2.3.1"][0].startswith("(The ether) is not (produced)")
    paras = P.cm["2.3.1"]
    # the paragraph continued on the next page (lower-case start) is re-joined across the running head
    assert len(paras) == 1 and paras[0].lines[-1].startswith("to the scriptural passages")
    assert any("Chandogya Upanishad VI" in " ".join(n) for n in paras[0].notes)
    assert P.stats["running_heads"] == 1 and P.stats["invocation_lines_dropped"] == 1
    # every pāda's expected sūtra count is checked; the fixture holds only 2 of 2.3's 53
    assert any(x.startswith("2.3: 2 sūtras found") for x in P.issues)


def test_signature_and_running_head_patterns():
    assert S._SIGNATURE.match("(38) R")
    assert S._RUN_HEAD.match("II ADHYAYA, 3 PADA, 2.")
    assert not S._RUN_HEAD.match("1. (The ether) is not (produced).")
    assert S._vals("I7") == {17} and S._vals("x") == set()
