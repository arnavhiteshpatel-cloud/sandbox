"""HTTP API tests (FastAPI TestClient). User data lives in a throw-away ANANTA_HOME; the scripture library, when
one is available, is reused read-only through a symlink.

    PYTHONPATH=. python -m pytest -q tests/test_api.py
    ANANTA_TEST_LIBRARY=/path/to/library.db PYTHONPATH=. python -m pytest -q tests/test_api.py   # library tests too

The library is looked up at $ANANTA_TEST_LIBRARY, else in $ANANTA_HOME / the default home, as `ananta` would.
Library-dependent tests are skipped when none is found. Nothing here talks to Ollama or the internet.
"""
from __future__ import annotations

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


def _real_library() -> Path | None:
    env = os.environ.get("ANANTA_TEST_LIBRARY")
    if env:
        return Path(env) if Path(env).exists() else None
    from ananta.paths import library_db_path
    p = library_db_path()
    return p if p.exists() else None


REAL_LIBRARY = _real_library()      # resolved before any test swaps ANANTA_HOME
needs_library = pytest.mark.skipif(REAL_LIBRARY is None, reason="library.db not built")


@pytest.fixture()
def home(tmp_path, monkeypatch):
    """A fresh ANANTA_HOME for user data, with the real library linked in read-only (if there is one)."""
    monkeypatch.setenv("ANANTA_HOME", str(tmp_path))
    monkeypatch.delenv("ANANTA_LLM_MODEL", raising=False)
    if REAL_LIBRARY:
        (tmp_path / "library.db").symlink_to(REAL_LIBRARY)
    from ananta.userdata import UserData
    UserData().set_settings({"embed_backend": "none"})   # word search only: never loads an embedding model
    return tmp_path


def _client(lan: bool = False, lan_info: dict | None = None, **kw) -> TestClient:
    from ananta.server.app import create_app
    return TestClient(create_app(lan=lan, lan_info=lan_info), **kw)


@pytest.fixture()
def client(home):
    return _client()


# ----------------------------------------------------------------------------------------------- settings: extra
def test_settings_keep_existing_fields(client):
    s = client.get("/api/settings").json()
    for k in ("llm_provider", "llm_model", "external_api_key", "external_consent", "depth", "region", "tradition",
              "memory_enabled", "tts_voice", "auto_speak", "lan_enabled", "theme", "onboarded", "extra",
              "effective_model"):
        assert k in s, k


def test_extra_is_persisted_and_merged(client):
    r = client.put("/api/settings", json={"extra": {"ui": {"reviewTranscript": False, "sttLanguage": "gu"}}})
    assert r.status_code == 200
    assert r.json()["extra"] == {"ui": {"reviewTranscript": False, "sttLanguage": "gu"}}
    # another device changes a different preference: the first one survives; null removes a key
    client.put("/api/settings", json={"extra": {"ui": {"silenceSec": 3.5, "sttLanguage": None}}})
    assert client.get("/api/settings").json()["extra"] == {"ui": {"reviewTranscript": False, "silenceSec": 3.5}}
    # a plain settings change leaves extra alone
    client.put("/api/settings", json={"theme": "dark"})
    s = _client().get("/api/settings").json()            # a new server process reads it back from disk
    assert s["theme"] == "dark" and s["extra"]["ui"]["silenceSec"] == 3.5


def test_extra_is_validated(client):
    assert client.put("/api/settings", json={"extra": ["not", "an", "object"]}).status_code == 400
    assert client.put("/api/settings", json={"extra": {"ui": {"blob": "x" * 40_000}}}).status_code == 413
    assert client.get("/api/settings").json()["extra"] == {}
    assert client.put("/api/settings", json={"nonsense": 1}).status_code == 200      # unknown keys ignored


# ----------------------------------------------------------------------------------------------- external model
def test_external_model_is_separate_from_local_model(client):
    client.put("/api/settings", json={"llm_model": "qwen3.5:4b-q4_K_M"})
    s = client.put("/api/settings", json={"external_model": "claude-opus-5-5"}).json()
    assert s["external_model"] == "claude-opus-5-5" and s["llm_model"] == "qwen3.5:4b-q4_K_M"
    # with the external provider on (no key/consent here, so nothing is called), status reports the external model
    client.put("/api/settings", json={"llm_provider": "anthropic"})
    st = client.get("/api/status").json()
    assert st["llm"]["provider"] == "anthropic" and st["llm"]["model"] == "claude-opus-5-5"
    assert st["llm"]["ok"] is False
    # turning it off goes straight back to the local model — nothing to restore
    client.put("/api/settings", json={"llm_provider": "ollama"})
    assert client.get("/api/settings").json()["effective_model"] == "qwen3.5:4b-q4_K_M"


def test_external_model_default_and_old_clients(client):
    s = client.get("/api/settings").json()
    assert s["external_model"] == "" and s["effective_external_model"].startswith("claude")
    client.put("/api/settings", json={"llm_model": "qwen3.5:4b-q4_K_M"})
    # an older web client put the Claude model id into llm_model: it lands in external_model instead
    s = client.put("/api/settings", json={"llm_provider": "anthropic", "llm_model": "claude-sonnet-5-5"}).json()
    assert s["llm_model"] == "qwen3.5:4b-q4_K_M" and s["external_model"] == "claude-sonnet-5-5"


def test_settings_migration_moves_claude_model_out_of_llm_model(tmp_path):
    from ananta.userdata import UserData
    old = UserData(tmp_path / "a.db")
    old.db.execute("DELETE FROM settings")
    old.db.commit()
    old.set_settings({"llm_provider": "anthropic", "llm_model": "claude-sonnet-5-5", "external_consent": True})
    s = UserData(tmp_path / "a.db").get_settings()
    assert s["external_model"] == "claude-sonnet-5-5" and s["llm_model"] == ""
    # left behind after the external model was turned off: still moved
    old.db.execute("DELETE FROM settings")
    old.db.commit()
    old.set_settings({"llm_provider": "ollama", "llm_model": "claude-sonnet-5-5"})
    s = UserData(tmp_path / "a.db").get_settings()
    assert s["external_model"] == "claude-sonnet-5-5" and s["llm_model"] == ""
    # an ordinary local model is untouched, and the migration runs once
    old.db.execute("DELETE FROM settings")
    old.db.commit()
    old.set_settings({"llm_model": "qwen3:8b"})
    s = UserData(tmp_path / "a.db").get_settings()
    assert s["llm_model"] == "qwen3:8b" and s["external_model"] == ""
    UserData(tmp_path / "a.db").set_settings({"llm_model": "claude-x"})
    assert UserData(tmp_path / "a.db").get_settings()["llm_model"] == "claude-x"


# ----------------------------------------------------------------------------------------------- reading history
def test_history_can_be_forgotten(client):
    user = client.app.state.ananta.user
    for pid in ("bhagavad-gita.en.sivananda:2.47", "bhagavad-gita.en.sivananda:2.48",
                "bhagavad-gita.en.sivananda:2.47"):
        user.log_open(pid, pid.split(":")[0])
    assert {h["pid"] for h in client.get("/api/history").json()} == {"bhagavad-gita.en.sivananda:2.47",
                                                                      "bhagavad-gita.en.sivananda:2.48"}
    r = client.delete("/api/history/bhagavad-gita.en.sivananda:2.47")
    assert r.status_code == 200 and r.json()["removed"] == 2          # every time it was opened
    assert [h["pid"] for h in client.get("/api/history").json()] == ["bhagavad-gita.en.sivananda:2.48"]
    assert client.delete("/api/history").json()["removed"] == 1
    assert client.get("/api/history").json() == []


# ----------------------------------------------------------------------------------------------- QR codes
LAN_INFO = {"host": "mac.local", "ips": ["192.168.1.20"], "app_url": "https://mac.local:8766",
            "ca_url": "http://mac.local:8767/ca"}


def test_ca_qr_only_on_this_computer_and_only_with_lan(home):
    pytest.importorskip("segno")
    r = _client(lan=True, lan_info=LAN_INFO).get("/api/ca-qr.svg")
    assert r.status_code == 200 and r.headers["content-type"].startswith("image/svg+xml") and b"<svg" in r.content
    assert _client().get("/api/ca-qr.svg").status_code == 404                      # iPhone access is off
    # a paired iPhone gets through the guard but not to the QR codes
    token = (home / "pairing-token").read_text().strip()
    phone = _client(lan=True, lan_info=LAN_INFO, client=("192.168.1.30", 50000), cookies={"ananta_token": token})
    assert _client(lan=True, lan_info=LAN_INFO, client=("192.168.1.31", 50000)).get("/api/settings").status_code == 401
    assert phone.get("/api/settings").status_code == 200
    assert phone.get("/api/ca-qr.svg").status_code == 404
    assert phone.get("/api/pair-qr.svg").status_code == 404
    assert _client(lan=True, lan_info=LAN_INFO).get("/api/pair-qr.svg").status_code == 200


# ----------------------------------------------------------------------------------------------- voice
def test_stt_passes_the_chosen_language_through(client):
    seen = []

    class FakeSTT:
        def transcribe(self, data, mime="audio/webm", language=None, **kw):
            seen.append(language)
            return {"text": "ok", "language": language or "en", "low_confidence": []}

    client.app.state.ananta.stt = FakeSTT()
    audio = {"audio": ("a.webm", b"\x1aE\xdf\xa3fake", "audio/webm")}
    assert client.post("/api/stt", files=audio, data={"language": "gu"}).json()["language"] == "gu"
    client.post("/api/stt", files=audio)
    assert seen == ["gu", None]                     # empty = automatic detection


# ----------------------------------------------------------------------------------------------- library
@needs_library
def test_english_word_search_leads_with_translations(client):
    res = client.get("/api/library/search", params={"q": "karma"}).json()["results"]
    assert res and all("edition_kind" in p for p in res)
    top = res[:5]
    assert all(p["lang"] == "en" and p["edition_kind"] != "original" for p in top), \
        [(p["pid"], p["edition_kind"]) for p in top]
    assert top[0]["edition_kind"] in ("translation", "commentary", "commentary-translation")


@needs_library
@pytest.mark.parametrize("q", ["uttishthata jagrata", "उत्तिष्ठत जाग्रत"])
def test_sanskrit_search_still_leads_with_the_original(client, q):
    res = client.get("/api/library/search", params={"q": q}).json()["results"]
    assert res[0]["work_id"] == "katha-upanishad" and res[0]["edition_kind"] == "original"


@needs_library
def test_meaning_search_results_carry_edition_kind(client):
    r = client.get("/api/library/search", params={"q": "acting without attachment to results", "mode": "meaning"})
    res = r.json()["results"]
    assert r.json()["mode"] == "meaning" and res
    assert all(p.get("edition_kind") for p in res)


def _gita_card(lib, refs):
    from ananta.guide.pipeline import Guide
    g = Guide.__new__(Guide)
    g.lib = lib
    # an English translation numbered by verse (some editions number printed paragraphs instead)
    eid = next(e["edition_id"] for e in lib.editions_of("bhagavad-gita")
               if e["lang"] == "en" and e["kind"] == "translation" and lib.passage(f"{e['edition_id']}:2.47")
               and lib.passage(f"{e['edition_id']}:18.3"))
    return g._source_card(1, [f"{eid}:{r}" for r in refs])


@needs_library
def test_original_text_covers_the_whole_verse_range(client):
    from ananta.server.app import _expand_original
    lib = client.app.state.ananta.lib
    card = _gita_card(lib, ["18.1", "18.2", "18.3"])
    first_only = card["original_text"]
    _expand_original(lib, card)
    assert card["original_refs"] == ["18.1", "18.2", "18.3"]
    originals = [next(p for p in lib.aligned("bhagavad-gita", r)
                      if lib.edition(p["edition_id"])["title"] == card["original_edition"]) for r in card["original_refs"]]
    assert originals[0]["text"] == first_only
    assert card["original_text"] == "\n\n".join(p["text"] for p in originals)
    assert card["original_translit"] == "\n\n".join(p["translit"] for p in originals if p.get("translit"))
    again = dict(card)
    assert _expand_original(lib, again) == card                               # idempotent
    single = _gita_card(lib, ["2.47"])
    assert "original_refs" not in _expand_original(lib, dict(single))         # one verse: unchanged


@needs_library
def test_saved_replies_get_full_range_originals(client):
    user = client.app.state.ananta.user
    card = _gita_card(client.app.state.ananta.lib, ["18.1", "18.2"])         # as an older server saved it
    cid = client.post("/api/conversations", json={}).json()["id"]
    user.add_message(cid, "user", "What is renunciation?")
    user.add_message(cid, "assistant", "Krishna distinguishes two kinds [1].", {"citations": [card]})
    msgs = client.get(f"/api/conversations/{cid}").json()["messages"]
    assert msgs[1]["meta"]["citations"][0]["original_refs"] == ["18.1", "18.2"]
    assert msgs[1]["content"] == "Krishna distinguishes two kinds [1]."
