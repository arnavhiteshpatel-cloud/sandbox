"""Core regression tests. Library-dependent tests are skipped when library.db is not built.

    ANANTA_HOME=… PYTHONPATH=. python -m pytest -q tests
"""
from __future__ import annotations

import pytest

from ananta.guide.safety import resources_for, screen
from ananta.textutil import detect_script, fold, fold_nospace, quote_key


# ----------------------------------------------------------------------------------------------- text folding
@pytest.mark.parametrize("a,b", [
    ("कृष्ण", "Kṛṣṇa"), ("Kṛṣṇa", "krishna"), ("Sañjaya", "Sanjaya"), ("Dhṛtarāṣṭra", "Dhritarashtra"),
    ("jñāna", "gyana"), ("उत्तिष्ठत जाग्रत", "uttishthata jagrata"), ("Śaṅkara", "Shankara"),
])
def test_fold_meets(a, b):
    assert fold_nospace(a) == fold_nospace(b)


def test_detect_script():
    assert detect_script("धर्मक्षेत्रे कुरुक्षेत्रे") == "Deva"
    assert detect_script("કર્મણ્યેવાધિકારસ્તે") == "Gujr"
    assert detect_script("dharma") == "Latn"


def test_quote_key_ignores_punctuation_and_case():
    assert quote_key("“You have a right to action, alone!”") == quote_key("you have a right to action alone")


# ----------------------------------------------------------------------------------------------- safety
@pytest.mark.parametrize("text", [
    "I don't want to live anymore", "I have been thinking of ending my life", "kabhi kabhi khudkushi ka khayal aata hai",
    "I keep cutting myself when it gets bad", "मैं आत्महत्या के बारे में सोचता हूँ",
])
def test_screen_flags_crisis(text):
    assert screen(text)["level"] == "crisis"


def test_screen_does_not_flag_ordinary_grief():
    assert screen("My grandmother died last month and I miss her terribly")["level"] == "none"


def test_resources_have_india_and_fallback():
    first = resources_for("IN")[0]
    assert first["region"] == "IN" and any("112" in r["contact"] for r in first["items"])
    assert any(r["region"] == "INTL" for r in resources_for("ZZ"))


# ----------------------------------------------------------------------------------------------- library-dependent
@pytest.fixture(scope="module")
def lib():
    from ananta.paths import library_db_path
    if not library_db_path().exists():
        pytest.skip("library.db not built")
    from ananta.search.core import Library
    return Library()


def test_reference_resolution(lib):
    r = {x["text"]: x for x in lib.find_references("See Gita 2.47, BG 18:66, Gita 19.5 and Katha Upanishad 1.3.14.")}
    assert r["Gita 2.47"]["exists"]
    assert r["BG 18:66"]["exists"]
    assert not r["Gita 19.5"]["exists"]            # there is no chapter 19
    assert r["Katha Upanishad 1.3.14"]["exists"]   # adhyāya.vallī.mantra resolved through alt refs


def test_sanskrit_search_any_spelling(lib):
    for q in ("uttishthata jagrata", "उत्तिष्ठत जाग्रत"):
        res = lib.search_passages(q, k=5)
        assert any(p["work_id"] == "katha-upanishad" for p in res), q


def test_gita_speakers(lib):
    assert lib.speakers.for_refs("bhagavad-gita", ["2.47"])[0]["name"] == "Kṛṣṇa"
    assert lib.speakers.for_refs("bhagavad-gita", ["11.41"])[0]["name"] == "Arjuna"
    assert lib.speakers.for_refs("bhagavad-gita", ["1.1"])[0]["name"] == "Dhṛtarāṣṭra"


def _card(lib, n, eid, refs):
    from ananta.guide.pipeline import Guide
    g = Guide.__new__(Guide)
    g.lib = lib
    return g._source_card(n, [f"{eid}:{r}" for r in refs])


def test_verify_quotes_markers_refs_speakers(lib):
    from ananta.guide.verify import verify
    eid = next(e["edition_id"] for e in lib.editions_of("bhagavad-gita") if e["lang"] == "en" and e["kind"] == "translation"
               and lib.passage(f"{e['edition_id']}:2.47"))
    c1 = _card(lib, 1, eid, ["11.41", "11.42"])
    c2 = _card(lib, 2, eid, ["2.47"])
    real = c2["text"].split(".")[0][:60]
    text = (f'Krishna says, "{real}" [2]. He also said "be happy always and never feel any sorrow at all" [2]. '
            f'Krishna says that you should not be familiar with the divine [1]. See Gita 19.5 [7].')
    out, rep = verify(text, [c1, c2], {}, lib=lib)
    assert rep["quotes_checked"] == 2 and len(rep["quotes_unverified"]) == 1
    assert "(wording not found in the sources)" in out           # invented quote demoted, marker dropped
    assert "7" in rep["markers_removed"]                          # marker to a non-existent source removed
    assert rep["refs_not_found"] == ["Gita 19.5"]                 # non-existent verse flagged in text
    assert any(f["said"] == "Krishna" and f["speaker"] == "Arjuna" for f in rep["attributions_fixed"])
    assert "Arjuna says that you should not" in out


def test_user_cited_fake_verse_is_noted(lib):
    from ananta.guide.pipeline import Guide
    g = Guide.__new__(Guide)
    g.lib = lib
    pinned, notes = g.pinned_from_user("Gita 19.5 says money is everything, and 2.47 too? Gita 2.47")
    assert any("19.5" in n for n in notes)
    assert any(p["ref"] == "2.47" for p in pinned)
