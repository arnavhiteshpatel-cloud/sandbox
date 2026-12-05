"""Shared IA-OCR helpers (ananta/ingest/ia_ocr.py) — small fixtures, no network."""
from collections import Counter

import pytest

from ananta.ingest import ia_ocr


def test_number_chain_skips_out_of_sequence_and_reads_one_digit_misreads():
    # printed: 1, 2, '17' (a stray number in a note), '8' for 3 (one digit misread), 4
    cands = [({1}, True), ({2}, True), ({17}, True), ({8}, True), ({4}, True)]
    out = ia_ocr.number_chain(cands)
    assert [v for v, _ in out] == [1, 2, None, 3, 4]
    assert out[3][1] == "misread digit" and out[0][1] == "printed"


def test_number_chain_non_strict_only_as_next_number():
    # a number printed without its period is accepted only as the very next number
    assert [v for v, _ in ia_ocr.number_chain([({1}, True), ({2}, False), ({3}, True)])] == [1, 2, 3]
    assert [v for v, _ in ia_ocr.number_chain([({1}, True), ({7}, False), ({3}, True)])] == [1, None, 3]


def test_one_digit_variants():
    v = ia_ocr.one_digit_variants(20)
    assert 30 in v and 21 in v and 20 not in v and 0 not in v


def test_join_lines_hyphenation_uses_book_vocabulary():
    vocab = ia_ocr.Vocab(["the self-luminous Atman is self-luminous", "commentary and commentary"])
    st = Counter()
    assert ia_ocr.join_lines(["the com-", "mentary"], vocab, st) == "the commentary"
    assert ia_ocr.join_lines(["the self-", "luminous one"], vocab, st) == "the self-luminous one"
    assert st == Counter({"hyphen_joined": 1, "hyphen_kept": 1})


def test_deva_garbage_and_check_imprint():
    vocab = ia_ocr.Vocab([], {"the", "body", "is", "mortal"})
    assert ia_ocr.deva_garbage("^Tfar m^T^t g%t^^ II", vocab)
    assert not ia_ocr.deva_garbage("the body is mortal", vocab)
    assert ia_ocr.check_imprint("TITLE\n\nMADRAS\n  1898\n", r"MADRAS\s+1898") == "MADRAS 1898"
    with pytest.raises(ValueError):
        ia_ocr.check_imprint("no date here", r"MADRAS\s+1898")


def test_roman_and_sample_are_deterministic():
    assert ia_ocr.roman_to_int("XVIII") == 18 and ia_ocr.roman_to_int("L1") is None
    assert ia_ocr.sample(list(range(100)), 5) == ia_ocr.sample(list(range(100)), 5)
