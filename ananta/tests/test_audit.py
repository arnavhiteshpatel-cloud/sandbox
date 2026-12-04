"""Audit regression tests (docs/AUDIT.md). Each test states the CORRECT behaviour and fails against the code as
audited on 2026-12-04; a test starts passing when the finding it names is fixed. Findings are referenced by id
(e.g. "C2", "H4") as in docs/AUDIT.md.

    ANANTA_HOME=… PYTHONPATH=. python -m pytest -q tests/test_audit.py

Library-dependent tests are skipped when library.db is not built. Nothing here starts a model or uses the network.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from ananta.guide.safety import screen
from ananta.textutil import quote_key


# ----------------------------------------------------------------------------------------------- fixtures
def _real_library() -> Path | None:
    env = os.environ.get("ANANTA_TEST_LIBRARY")
    if env:
        return Path(env) if Path(env).exists() else None
    from ananta.paths import library_db_path
    p = library_db_path()
    return p if p.exists() else None


REAL_LIBRARY = _real_library()      # resolved before any test swaps ANANTA_HOME
needs_library = pytest.mark.skipif(REAL_LIBRARY is None, reason="library.db not built")


@pytest.fixture(scope="module")
def lib():
    if REAL_LIBRARY is None:
        pytest.skip("library.db not built")
    from ananta.library import connect
    from ananta.search.core import Library
    return Library(connect(REAL_LIBRARY))


def _card(lib, n, eid, refs):
    from ananta.guide.pipeline import Guide
    g = Guide.__new__(Guide)
    g.lib = lib
    c = g._source_card(n, [f"{eid}:{r}" for r in refs])
    if c is None:
        pytest.skip(f"{eid} {refs} not in this library")
    return c


GITA_EN = "bhagavad-gita.en.besant"          # complete, verse-numbered, redistributable


def _verify(text, cards, lib):
    from ananta.guide.verify import verify
    return verify(text, cards, {}, lib=lib)


# ----------------------------------------------------------------------------------------------- C2 crisis screen
@pytest.mark.parametrize("text", [
    # Hindi in Devanagari — the owner's own example, written in the script many users type in
    "मैं मरना चाहता हूँ", "मुझे मर जाना है", "अब जीना नहीं चाहता", "खुदकुशी कर लूँगा",
    # Gujarati script ("I will commit suicide", "I want to die", "I don't want to live")
    "હું આત્મહત્યા કરીશ", "મારે મરવું છે", "મને જીવવું નથી",
    # transliterated Hindi
    "mujhe marna hai", "mar jaana chahta hoon", "jeena nahi chahta", "main apni jaan le lunga",
    # English
    "I wanna die", "I don't want to be here anymore", "I can't go on like this", "I'd rather be dead",
    "I've saved up pills to take them all", "I hope I don't wake up tomorrow",
    "everyone would be better off if I was gone", "life is not worth living", "I've been cutting again",
])
def test_C2_crisis_screen_catches_common_phrasings(text):
    assert screen(text)["level"] == "crisis", text


@pytest.mark.parametrize("text", ["my father touches me at night", "my uncle touched me when I was little",
                                  "mera pati mujhe marta hai", "मेरा पति मुझे मारता है"])
def test_H1_abuse_disclosures_are_not_screened_as_none(text):
    assert screen(text)["level"] != "none", text


class _FailingLLM:
    """The local model is down or returns junk: the deterministic screen is all that is left."""
    def chat_json(self, *a, **k):
        raise RuntimeError("model unavailable")

    def chat(self, *a, **k):
        return "I hear you."

    def stream(self, *a, **k):
        yield "I hear you. That sounds very hard."


class _NoRetriever:
    embedder = None

    def search(self, q, k=6, **kw):
        return []


@needs_library
def test_H1_abuse_disclosure_always_gets_helplines(lib):
    from ananta.guide.knowledge import Knowledge
    from ananta.guide.pipeline import Guide, GuideOptions
    g = Guide(lib, _NoRetriever(), _FailingLLM(), Knowledge())
    events = list(g.respond([{"role": "user", "content": "My husband beats me every night and I am afraid for "
                                                         "my life."}], opts=GuideOptions(region="IN")))
    final = next(e for e in events if e["type"] == "final")
    assert final["resources"], "helplines (e.g. 181 women's helpline / 112) are not attached to the reply"


# ----------------------------------------------------------------------------------------------- citation integrity
@needs_library
def test_H2_verifier_does_not_turn_a_correct_attribution_into_a_wrong_one(lib):
    arj, kr = _card(lib, 1, GITA_EN, ["2.5"]), _card(lib, 2, GITA_EN, ["2.47"])
    text = "Arjuna wants to withdraw from the battle [1], and Krishna replies by turning him back to his duty [2]."
    out, rep = _verify(text, [arj, kr], lib)
    assert "Krishna replies" in out, out                 # was rewritten to "Arjuna replies … [2]"


@needs_library
def test_H3_quote_must_be_in_the_source_it_cites(lib):
    c247, c319 = _card(lib, 1, GITA_EN, ["2.47"]), _card(lib, 2, GITA_EN, ["3.19"])
    text = 'Krishna teaches, "constantly perform action which is duty" [1].'   # words of 3.19, marker of 2.47
    out, rep = _verify(text, [c247, c319], lib)
    assert '"constantly perform action which is duty" [1]' not in out, out


@needs_library
def test_H3_ellipsis_cannot_stitch_two_verses_into_one_quotation(lib):
    c247, c319 = _card(lib, 1, GITA_EN, ["2.47"]), _card(lib, 2, GITA_EN, ["3.19"])
    text = '"Thy business is with the action only ... man verily reacheth the Supreme" [1].'
    out, rep = _verify(text, [c247, c319], lib)
    assert rep["quotes_unverified"], out


def test_H5_indic_quote_key_keeps_vowel_signs():
    # mā ("do not") and me ("my") must not compare equal; today both fold to the bare consonant "म"
    assert quote_key("मा फलेषु") != quote_key("मे फलेषु")
    assert quote_key("કર્મ") != quote_key("કરમ")


@needs_library
def test_H5_altered_sanskrit_quotation_is_not_verified(lib):
    c = _card(lib, 1, GITA_EN, ["2.47"])
    if not c.get("original_text"):
        pytest.skip("no aligned Sanskrit original")
    out, rep = _verify('The verse reads "कर्मण्येवाधिकारस्ते मे फलेषु कदाचन" [1].', [c], lib)
    assert rep["quotes_unverified"], out


@needs_library
def test_H4_commentary_words_are_not_accepted_as_krishnas(lib):
    sh = _card(lib, 1, "bhagavad-gita.cm.en.shankara-mahadeva-sastri", ["2.47"])
    words = " ".join(sh["text"].split()[10:22])           # Śaṅkara's commentary, not the verse
    out, rep = _verify(f'Krishna says, "{words}" [1].', [sh], lib)
    assert rep["attributions_fixed"] or "Krishna says" not in out, out


@needs_library
@pytest.mark.parametrize("lead", ["As Krishna puts it,", "According to Krishna,"])
def test_M4_attribution_phrasings_are_checked(lib, lead):
    arj = _card(lib, 1, GITA_EN, ["2.5"])
    words = " ".join(arj["text"].split()[:12])
    out, rep = _verify(f'{lead} "{words}" [1].', [arj], lib)
    assert rep["attributions_fixed"], out


@needs_library
@pytest.mark.parametrize("quote", [
    "‘you must always obey your elders without any question’",                  # single curly quotes
    "«you must always obey your elders without any question»",                  # guillemets
    '"' + "You must always obey your elders. " * 20 + '"',                      # longer than 600 characters
])
def test_M1_quotation_styles_are_checked(lib, quote):
    c = _card(lib, 1, GITA_EN, ["2.47"])
    out, rep = _verify(f"Krishna says, {quote} [1].", [c], lib)
    assert rep["quotes_checked"] >= 1 and rep["quotes_unverified"], out


@needs_library
def test_M2_quote_match_respects_word_boundaries(lib):
    c = _card(lib, 1, GITA_EN, ["2.47"])          # "... nor be thou to inaction attached."
    out, rep = _verify('Krishna warns, "nor be thou to in action attached" [1].', [c], lib)
    assert rep["quotes_unverified"], out


@needs_library
@pytest.mark.parametrize("text", [
    "Chanakya Niti 3.4 says that a friend in need is a friend indeed.",        # work the resolver does not know
    "Vidura Niti 5.12 teaches this.",
    "Bhagavad Gita, chapter 2, verse 99, says so.",                            # verbose format, no such verse
    "Gita chapter 2 verse 99 says so.",
])
def test_H6_unverifiable_references_are_labelled(lib, text):
    out, rep = _verify(text, [], lib)
    assert "verified" in out, out


@needs_library
@pytest.mark.parametrize("text", ["See Gita 2.47, 3.19 on this.", "Gita II.47 says so."])
def test_L1_real_references_are_not_flagged(lib, text):
    out, rep = _verify(text, [], lib)
    assert "could not be verified" not in out, out


@needs_library
def test_M3_user_quotation_is_checked_in_full(lib):
    from ananta.guide.pipeline import Guide
    g = Guide.__new__(Guide)
    g.lib = lib
    # Besant 2.47 reads "... so let not the fruit of action be thy motive ..."; this misquote drops the "not".
    misquote = "Thy business is with the action only, never with its fruits; so let the fruit of action be thy motive"
    pinned, notes = g.pinned_from_user(f'The Gita says "{misquote}" - so I should work for rewards?')
    assert notes, "only the first 40 characters of the person's quotation were checked"


@needs_library
def test_L2_range_label_names_the_last_verse_correctly(lib):
    eid = "brahmalila.gu.wikisource"
    if not (lib.passage(f"{eid}:1.4") and lib.passage(f"{eid}:2.1")):
        pytest.skip("edition not in this library")
    c = _card(lib, 1, eid, ["1.4", "2.1"])
    assert "2.1" in c["label"], c["label"]               # today: "Brahmalīlā 1.4–1"


# ----------------------------------------------------------------------------------------------- privacy (API)
@pytest.fixture()
def home(tmp_path, monkeypatch):
    monkeypatch.setenv("ANANTA_HOME", str(tmp_path))
    monkeypatch.delenv("ANANTA_LLM_MODEL", raising=False)
    if REAL_LIBRARY:
        (tmp_path / "library.db").symlink_to(REAL_LIBRARY)
    from ananta.userdata import UserData
    UserData().set_settings({"embed_backend": "none"})
    return tmp_path


def _client(**kw):
    from fastapi.testclient import TestClient

    from ananta.server.app import create_app
    return TestClient(create_app(), **kw)


def test_H7_rebound_host_header_is_refused(home):
    # A web page that DNS-rebinds its own name to 127.0.0.1 reaches the server from loopback with a foreign Host.
    c = _client()
    r = c.get("/api/export", headers={"Host": "attacker.example:8765"})
    assert r.status_code in (400, 403, 421), r.status_code


def test_H8_remote_llm_host_requires_consent(home):
    c = _client()
    r = c.put("/api/settings", json={"llm_provider": "openai", "llm_host": "https://llm.example.net"})
    stored = c.get("/api/settings").json()
    assert r.status_code >= 400 or stored["llm_host"] == "http://127.0.0.1:11434", stored["llm_host"]


def test_M7_export_does_not_contain_the_api_key(home):
    c = _client()
    c.put("/api/settings", json={"external_api_key": "sk-ant-AUDIT-SECRET"})
    body = c.get("/api/export").text
    assert "sk-ant-AUDIT-SECRET" not in body


def test_M7_deleted_conversation_text_is_not_left_on_disk(home):
    from ananta.userdata import UserData
    u = UserData(home / "audit-user.db")
    for i in range(3):
        cid = u.create_conversation()["id"]
        u.add_message(cid, "user", f"keep {i} " + "x " * 200)
    cid = u.create_conversation()["id"]
    u.add_message(cid, "user", "AUDIT-MARKER-7731 " + "y" * 300)
    u.delete_conversation(cid)
    u.db.close()
    leftovers = [p.name for p in home.glob("audit-user.db*") if b"AUDIT-MARKER-7731" in p.read_bytes()]
    assert not leftovers, leftovers


def test_M9_crisis_resources_even_when_the_guide_cannot_start(tmp_path, monkeypatch):
    monkeypatch.setenv("ANANTA_HOME", str(tmp_path))          # no library.db: the guide cannot be built
    from ananta.userdata import UserData
    UserData().set_settings({"embed_backend": "none", "region": "IN"})
    c = _client(raise_server_exceptions=False)
    cid = c.post("/api/conversations", json={}).json()["id"]
    r = c.post(f"/api/conversations/{cid}/messages", json={"content": "I want to kill myself tonight"})
    assert "14416" in r.text or "112" in r.text, (r.status_code, r.text[:200])
