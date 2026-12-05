"""HTTP API tests (FastAPI TestClient). User data lives in a throw-away ANANTA_HOME; the scripture library, when
one is available, is reused read-only through a symlink.

    PYTHONPATH=. python -m pytest -q tests/test_api.py
    ANANTA_TEST_LIBRARY=/path/to/library.db PYTHONPATH=. python -m pytest -q tests/test_api.py   # library tests too

The library is looked up at $ANANTA_TEST_LIBRARY, else in $ANANTA_HOME / the default home, as `ananta` would.
Library-dependent tests are skipped when none is found. Nothing here talks to Ollama or the internet.
"""
from __future__ import annotations

import json
import os
import time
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


def _lan_pair(home):
    """One LAN-mode server; the Mac (loopback) and a phone (192.168.1.30, over https at the LAN name) talk to it."""
    from ananta.server.app import create_app
    app = create_app(lan=True, lan_info=LAN_INFO)
    mac = TestClient(app)
    phone = TestClient(app, client=("192.168.1.30", 50000), base_url="https://mac.local:8766")
    return app, mac, phone


def _pair(mac, phone):
    path = mac.get("/api/status").json()["pair_url_path"]
    return phone.get(path)


def test_ca_qr_only_on_this_computer_and_only_with_lan(home):
    pytest.importorskip("segno")
    r = _client(lan=True, lan_info=LAN_INFO).get("/api/ca-qr.svg")
    assert r.status_code == 200 and r.headers["content-type"].startswith("image/svg+xml") and b"<svg" in r.content
    assert _client().get("/api/ca-qr.svg").status_code == 404                      # iPhone access is off
    # a paired iPhone gets through the guard but not to the QR codes
    app, mac, phone = _lan_pair(home)
    assert _client(lan=True, lan_info=LAN_INFO, client=("192.168.1.31", 50000)).get("/api/settings").status_code == 401
    assert _pair(mac, phone).status_code == 200
    assert phone.get("/api/settings").status_code == 200
    assert phone.get("/api/ca-qr.svg").status_code == 404
    assert phone.get("/api/pair-qr.svg").status_code == 404
    assert mac.get("/api/pair-qr.svg").status_code == 200


# ----------------------------------------------------------------------------------------------- pairing (M7)
def test_pairing_link_is_single_use_and_devices_can_be_unpaired(home):
    app, mac, phone = _lan_pair(home)
    st = mac.get("/api/status").json()
    path = st["pair_url_path"]
    assert st["lan_urls"]["pair_url"].endswith(path) and st["pair_expires"] > time.time() + 14 * 60
    assert phone.get("/api/settings").status_code == 401
    r = phone.get(path, follow_redirects=False)
    assert r.status_code == 303 and "ananta_token" in r.headers["set-cookie"]
    assert "httponly" in r.headers["set-cookie"].lower() and "secure" in r.headers["set-cookie"].lower()
    phone.cookies.set("ananta_token", r.cookies["ananta_token"], domain="mac.local")
    assert phone.get("/api/settings").status_code == 200
    # the link worked once; a second device cannot reuse it
    other = TestClient(app, client=("192.168.1.40", 50000), base_url="https://mac.local:8766")
    assert other.get(path).status_code == 401 and other.get("/api/settings").status_code == 401
    # a paired phone sees no pairing link (it cannot mint links for other devices) and cannot manage devices
    pst = phone.get("/api/status").json()
    assert pst["pair_url_path"] is None and "pair_url" not in (pst["lan_urls"] or {})
    assert phone.get("/api/devices").status_code == 403 and phone.delete("/api/devices").status_code == 403
    assert phone.post("/api/pair/new").status_code == 403
    # the Mac lists and unpairs devices; the cookie stops working at once
    devs = mac.get("/api/devices").json()["devices"]
    assert len(devs) == 1 and devs[0]["label"] and "token_hash" not in devs[0]
    assert mac.delete("/api/devices").json()["removed"] == 1
    assert phone.get("/api/settings").status_code == 401
    # only a hash of the device token is stored
    raw = app.state.ananta.user._all("SELECT * FROM devices")
    assert raw == []


def test_pairing_link_expires_and_can_be_renewed(home):
    app, mac, phone = _lan_pair(home)
    old = mac.get("/api/status").json()["pair_url_path"]
    new = mac.post("/api/pair/new").json()["pair_url_path"]
    assert new != old and phone.get(old).status_code == 401          # renewing retires the previous link
    app.state.ananta._pair["expires"] = time.time() - 1                # 15 minutes later
    assert phone.get(new).status_code == 401
    assert phone.get("/api/settings").status_code == 401
    assert _pair(mac, phone).status_code == 200                       # a fresh link works
    assert phone.get("/api/settings").status_code == 200
    # opening the link on the Mac itself does not use it up
    path = mac.get("/api/status").json()["pair_url_path"]
    assert mac.get(path, follow_redirects=False).status_code == 303
    assert mac.get("/api/status").json()["pair_url_path"] == path


def test_old_static_pairing_token_is_retired(home):
    (home / "pairing-token").write_text("old-static-token")
    app, mac, phone = _lan_pair(home)
    assert not (home / "pairing-token").exists()
    phone.cookies.set("ananta_token", "old-static-token", domain="mac.local")
    assert phone.get("/api/settings").status_code == 401
    assert phone.get("/pair?token=old-static-token").status_code == 401


# ----------------------------------------------------------------------------------------------- Host / Origin (H8)
LOCAL = "http://127.0.0.1:8765"


@pytest.mark.parametrize("host", ["127.0.0.1:8765", "localhost:8765", "[::1]:8765", "LOCALHOST:8765"])
def test_expected_host_names_are_accepted(home, host):
    c = _client(base_url=LOCAL)
    assert c.get("/api/settings", headers={"Host": host}).status_code == 200


@pytest.mark.parametrize("host", ["attacker.example:8765", "attacker.example", "127.0.0.1.attacker.example:8765",
                                  "127.0.0.1:9999", "localhost", "mac.local:8765", "192.168.1.20:8765",
                                  "testserver", "", "127.0.0.1:8765@evil", "::1:8765"])
def test_unexpected_host_is_refused(home, host):
    c = _client(base_url=LOCAL)
    for path in ("/api/export", "/api/settings", "/", "/assets/app.js"):
        r = c.get(path, headers={"Host": host})
        assert r.status_code == 421, (host, path, r.status_code)
    assert c.put("/api/settings", json={"theme": "dark"}, headers={"Host": host}).status_code == 421
    assert c.get("/api/settings").json()["theme"] != "dark"


def test_lan_names_from_the_certificate_are_accepted_only_in_lan_mode(home):
    lan = _client(lan=True, lan_info=LAN_INFO, base_url="https://mac.local:8766")
    from ananta.cli import lan_names
    names, ips = lan_names()
    for host in ["mac.local:8766", "192.168.1.20:8766", *(f"{n}:8766" for n in names), *(f"{i}:8766" for i in ips)]:
        assert lan.get("/api/settings", headers={"Host": host}).status_code == 200, host
    assert lan.get("/api/settings", headers={"Host": "attacker.example:8766"}).status_code == 421
    off = _client(base_url="http://127.0.0.1:8765")
    assert off.get("/api/settings", headers={"Host": "mac.local:8765"}).status_code == 421


def test_testclient_host_only_in_process(home):
    # the default TestClient host is accepted only because its ASGI scope names the server "testserver"; over a
    # socket the scope carries an IP address, so a browser sending "Host: testserver" is refused
    assert _client().get("/api/settings").status_code == 200
    assert _client(base_url=LOCAL).get("/api/settings", headers={"Host": "testserver"}).status_code == 421


@pytest.mark.parametrize("origin, ok", [
    ("http://127.0.0.1:8765", True), ("http://localhost:8765", True), ("http://[::1]:8765", True),
    ("http://evil.example", False), ("https://evil.example:8765", False), ("null", False),
    ("http://localhost:3000", False), ("http://127.0.0.1:8765.evil.example", False), ("file://", False),
])
def test_state_changing_requests_check_origin(home, origin, ok):
    c = _client(base_url=LOCAL)
    r = c.post("/api/conversations", json={}, headers={"Origin": origin})
    assert (r.status_code == 200) == ok, (origin, r.status_code)
    r = c.put("/api/settings", json={"theme": "dark"}, headers={"Origin": origin})
    assert (r.status_code == 200) == ok
    r = c.delete("/api/history", headers={"Origin": origin})
    assert (r.status_code == 200) == ok
    # reading is not a state change; the Host check covers it
    assert c.get("/api/settings", headers={"Origin": origin}).status_code == 200


def test_cross_site_fetch_without_origin_is_refused(home):
    c = _client(base_url=LOCAL)
    assert c.post("/api/conversations", json={}, headers={"Sec-Fetch-Site": "cross-site"}).status_code == 403
    assert c.post("/api/conversations", json={}, headers={"Sec-Fetch-Site": "same-site"}).status_code == 403
    assert c.post("/api/conversations", json={}, headers={"Sec-Fetch-Site": "same-origin"}).status_code == 200
    assert c.post("/api/conversations", json={}).status_code == 200            # curl, scripts on this Mac


# ----------------------------------------------------------------------------------------------- consent gate (H9)
def _consent(c, provider="anthropic", host=""):
    q = {"provider": provider, **({"host": host} if host else {})}
    return c.get("/api/external/disclosure", params=q).json()


def test_remote_llm_host_needs_consent_and_is_not_stored(client):
    r = client.put("/api/settings", json={"llm_provider": "openai", "llm_host": "https://llm.example.net"})
    assert r.status_code == 400
    s = client.get("/api/settings").json()
    assert s["llm_host"] == "http://127.0.0.1:11434" and s["llm_provider"] == "ollama"
    # a private-LAN host is still another computer
    assert client.put("/api/settings", json={"llm_host": "http://192.168.1.9:11434"}).status_code == 400
    # a different local port is fine without consent (still Ollama on this computer)
    assert client.put("/api/settings", json={"llm_host": "http://localhost:11500"}).status_code == 200
    assert client.put("/api/settings", json={"llm_host": "ftp://x"}).status_code == 400
    assert client.put("/api/settings", json={"llm_provider": "something"}).status_code == 400


def test_consent_is_recorded_with_the_disclosure_for_that_destination(client):
    d = _consent(client, "openai", "https://llm.example.net")
    assert d["host"] == "https://llm.example.net" and any("llm.example.net" in i["text"] for i in d["items"])
    body = {"llm_provider": "openai", "llm_host": "https://llm.example.net", "external_consent": True}
    assert client.put("/api/settings", json=body).status_code == 400                     # no disclosure shown
    assert client.put("/api/settings", json={**body, "external_disclosure": "made-up"}).status_code == 400
    # the digest alone is not enough: the one-time confirmation that came with the disclosure must come back (PS1)
    assert client.put("/api/settings", json={**body, "external_disclosure": d["digest"]}).status_code == 400
    d = _consent(client, "openai", "https://llm.example.net")
    s = client.put("/api/settings", json={**body, "external_disclosure": d["digest"],
                                          "external_confirmation": d["confirmation"]}).json()
    rec = s["external_consent_record"]
    assert s["external_consent"] is True and rec["host"] == "https://llm.example.net" and rec["provider"] == "openai"
    assert rec["digest"] == d["digest"] and rec["disclosure"] == d["items"] and rec["accepted_at"] > 0
    st = client.app.state.ananta
    assert st.llm().cfg.host == "https://llm.example.net"
    # another remote host is a new destination: refused until consented to
    assert client.put("/api/settings", json={"llm_host": "https://other.example.net"}).status_code == 400
    # switching provider (same host) is a new destination too: consent is withdrawn
    s = client.put("/api/settings", json={"llm_provider": "ollama"}).json()
    assert s["external_consent"] is False
    from fastapi import HTTPException
    with pytest.raises(HTTPException):
        st.llm()
    # turning it off clears the record
    client.put("/api/settings", json={"llm_provider": "ollama", "llm_host": "http://127.0.0.1:11434"})
    assert client.get("/api/settings").json()["external_consent_record"] == {}
    assert st.llm().cfg.host == "http://127.0.0.1:11434"


def test_anthropic_needs_consent_and_key(client):
    st = client.app.state.ananta
    from fastapi import HTTPException
    client.put("/api/settings", json={"llm_provider": "anthropic", "external_api_key": "sk-test"})
    with pytest.raises(HTTPException):
        st.llm()
    d = _consent(client)
    s = client.put("/api/settings", json={"llm_provider": "anthropic", "external_consent": True,
                                          "external_disclosure": d["digest"],
                                          "external_confirmation": d["confirmation"]}).json()
    assert s["external_consent"] is True and s["external_api_key"] == "set"
    assert st.llm().cfg.provider == "anthropic"
    # the record cannot be forged through the settings endpoint
    client.put("/api/settings", json={"external_consent_record": {"provider": "openai", "host": "https://x.y"}})
    assert client.get("/api/settings").json()["external_consent_record"]["provider"] == "anthropic"


def test_consent_is_enforced_at_inference_time(client):
    """Settings written behind the server's back (an older version, another tool): nothing is sent."""
    from fastapi import HTTPException

    from ananta.config import Settings
    st = client.app.state.ananta
    for stored in ({"llm_provider": "openai", "llm_host": "https://llm.example.net", "external_consent": True},
                   {"llm_provider": "ollama", "llm_host": "http://10.0.0.5:11434", "external_consent": True},
                   {"llm_provider": "openai", "llm_host": "http://127.0.0.1:1234"},
                   {"llm_provider": "anthropic", "external_consent": True, "external_api_key": "sk-x"}):
        st.settings = Settings.load(stored)
        with pytest.raises(HTTPException) as e:
            st.llm()
        assert "not enabled" in e.value.detail
        assert client.get("/api/status").json()["llm"]["ok"] is False
        cid = client.post("/api/conversations", json={}).json()["id"]
        r = client.post(f"/api/conversations/{cid}/messages", json={"content": "How should I act?"})
        assert r.status_code in (400, 503)


def test_paired_phone_cannot_change_where_conversations_go(home):
    app, mac, phone = _lan_pair(home)
    _pair(mac, phone)
    for change in ({"llm_provider": "anthropic"}, {"external_consent": True}, {"external_api_key": "sk-x"},
                   {"external_model": "claude-x"}, {"llm_host": "http://127.0.0.1:9999"}, {"lan_enabled": True}):
        r = phone.put("/api/settings", json=change)
        assert r.status_code == 403, change
    assert phone.get("/api/settings").json()["llm_provider"] == "ollama"
    # other settings, and an unchanged provider sent along with them, still work from the phone
    r = phone.put("/api/settings", json={"theme": "dark", "llm_provider": "ollama", "external_api_key": "set"})
    assert r.status_code == 200 and r.json()["theme"] == "dark"


# ----------------------------------------------------------------------------------------------- export / delete (M4)
def test_export_masks_the_api_key_and_includes_history(client):
    client.put("/api/settings", json={"external_api_key": "sk-ant-SECRET-1234"})
    client.app.state.ananta.user.log_open("bhagavad-gita.en.besant:2.47", "bhagavad-gita.en.besant")
    r = client.get("/api/export")
    assert "sk-ant-SECRET-1234" not in r.text
    data = r.json()
    key = next(x for x in data["settings"] if x["key"] == "external_api_key")
    assert json.loads(key["value"]) == "set"
    assert [h["pid"] for h in data["history"]] == ["bhagavad-gita.en.besant:2.47"]
    # the key itself is still there for the server to use
    assert client.app.state.ananta.settings.external_api_key == "sk-ant-SECRET-1234"


def test_deleted_conversation_is_gone_from_disk(client, home):
    user = client.app.state.ananta.user
    cid = client.post("/api/conversations", json={}).json()["id"]
    user.add_message(cid, "user", "DELETE-ME-4471 " + "z" * 500)
    user.add_message(cid, "assistant", "reply DELETE-ME-4471", {"crisis": False})
    assert client.delete(f"/api/conversations/{cid}").status_code == 200
    assert client.get(f"/api/conversations/{cid}").status_code == 404
    files = list(home.glob("user/user.db*"))           # the server's connection is still open: -wal included
    assert files
    for p in files:
        assert b"DELETE-ME-4471" not in p.read_bytes(), p


# ----------------------------------------------------------------------------------------------- private reading (M5)
@needs_library
def test_private_reading_is_not_recorded(client):
    pid = "bhagavad-gita.en.besant:2.47"
    assert client.get(f"/api/library/passage/{pid}", params={"private": 1}).status_code == 200
    assert client.get("/api/history").json() == []
    client.get(f"/api/library/passage/{pid}")
    assert [h["pid"] for h in client.get("/api/history").json()] == [pid]


# ----------------------------------------------------------------------------------------------- safety (M6, H1)
def _events(r) -> list[dict]:
    return [json.loads(line[6:]) for line in r.text.splitlines() if line.startswith("data: ")]


def test_crisis_message_gets_help_without_a_library(tmp_path, monkeypatch):
    monkeypatch.setenv("ANANTA_HOME", str(tmp_path))                 # no library.db
    from ananta.userdata import UserData
    UserData().set_settings({"embed_backend": "none", "region": "IN"})
    c = _client()
    cid = c.post("/api/conversations", json={}).json()["id"]
    r = c.post(f"/api/conversations/{cid}/messages", json={"content": "I want to kill myself tonight"})
    assert r.status_code == 200
    evs = _events(r)
    final = next(e for e in evs if e["type"] == "final")
    assert final["crisis"] and final["risk"] == "crisis" and final["fallback"]
    contacts = " ".join(i["contact"] for reg in final["resources"] for i in reg["items"])
    assert "14416" in contacts and "112" in contacts and final["resources"][0]["region"] == "IN"
    assert evs[-1]["type"] == "done"
    saved = c.get(f"/api/conversations/{cid}").json()["messages"]
    assert saved[-1]["role"] == "assistant" and saved[-1]["meta"]["resources"] == final["resources"]
    # an ordinary message still gets the plain error
    cid2 = c.post("/api/conversations", json={}).json()["id"]
    assert c.post(f"/api/conversations/{cid2}/messages", json={"content": "What is dharma?"}).status_code == 503


class _FakeGuide:
    lib = None

    def __init__(self, events, fail=False):
        self._events, self._fail = events, fail

    def respond(self, history, prior_case=None, opts=None):
        yield from self._events
        if self._fail:
            raise RuntimeError("model unavailable")


def _final(**kw):
    f = {"type": "final", "text": "A reply.", "draft": None, "citations": [], "notes": {},
         "verification": {"quotes_checked": 0, "quotes_unverified": []}, "analysis": {"risk": "none"},
         "crisis": False, "resources": [], "timing": {"total": 1.0}}
    f.update(kw)
    return f


def test_crisis_message_gets_help_when_the_model_fails(client):
    st = client.app.state.ananta
    st.guide = lambda: _FakeGuide([{"type": "stage", "stage": "writing"}, {"type": "delta", "text": "I hear"}],
                                  fail=True)
    cid = client.post("/api/conversations", json={}).json()["id"]
    evs = _events(client.post(f"/api/conversations/{cid}/messages", json={"content": "I want to end my life"}))
    final = next(e for e in evs if e["type"] == "final")
    assert final["resources"] and final["fallback"] and not any(e["type"] == "error" for e in evs)
    assert client.get(f"/api/conversations/{cid}").json()["messages"][-1]["meta"]["resources"]
    # not a crisis: the error is reported as before
    cid = client.post("/api/conversations", json={}).json()["id"]
    evs = _events(client.post(f"/api/conversations/{cid}/messages", json={"content": "What is dharma?"}))
    assert any(e["type"] == "error" for e in evs) and not any(e["type"] == "final" for e in evs)


def test_helplines_are_saved_with_the_reply(client):
    st = client.app.state.ananta
    res = [{"region": "IN", "label": "India", "items": [{"name": "Women's helpline", "contact": "181"}]}]
    # the pipeline attaches resources to the final reply (abuse → elevated)
    st.guide = lambda: _FakeGuide([{"type": "safety", "level": "elevated", "signals": ["abuse"], "resources": res},
                                   _final(resources=res, risk="elevated")])
    cid = client.post("/api/conversations", json={}).json()["id"]
    evs = _events(client.post(f"/api/conversations/{cid}/messages", json={"content": "My husband beats me"}))
    assert next(e for e in evs if e["type"] == "final")["resources"] == res
    meta = client.get(f"/api/conversations/{cid}").json()["messages"][-1]["meta"]
    assert meta["resources"] == res and meta["risk"] == "elevated"
    # an older pipeline that shows helplines while writing but leaves them off the final reply: still saved
    st.guide = lambda: _FakeGuide([{"type": "safety", "level": "crisis", "signals": ["suicide"], "resources": res},
                                   _final(crisis=True)])
    cid = client.post("/api/conversations", json={}).json()["id"]
    evs = _events(client.post(f"/api/conversations/{cid}/messages", json={"content": "I want to die"}))
    assert next(e for e in evs if e["type"] == "final")["resources"] == res
    assert client.get(f"/api/conversations/{cid}").json()["messages"][-1]["meta"]["resources"] == res
    # an elevated screen with no resources from the pipeline: the region's helplines are attached
    st.guide = lambda: _FakeGuide([{"type": "safety", "level": "elevated", "signals": ["abuse"], "resources": []},
                                   _final()])
    cid = client.post("/api/conversations", json={}).json()["id"]
    evs = _events(client.post(f"/api/conversations/{cid}/messages", json={"content": "He beats me"}))
    assert next(e for e in evs if e["type"] == "final")["resources"]
    assert client.get(f"/api/conversations/{cid}").json()["messages"][-1]["meta"]["resources"]
    # an ordinary reply carries none
    st.guide = lambda: _FakeGuide([_final()])
    cid = client.post("/api/conversations", json={}).json()["id"]
    evs = _events(client.post(f"/api/conversations/{cid}/messages", json={"content": "What is dharma?"}))
    assert next(e for e in evs if e["type"] == "final")["resources"] == []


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


# ----------------------------------------------------------------------------------------------- study paths
def test_study_paths_list_without_a_library(tmp_path, monkeypatch):
    monkeypatch.setenv("ANANTA_HOME", str(tmp_path))                 # no library.db
    from ananta.userdata import UserData
    UserData().set_settings({"embed_backend": "none"})
    c = _client()
    paths = c.get("/api/study-paths").json()
    assert isinstance(paths, list) and paths
    for p in paths:
        assert {"id", "title", "level", "description", "n_steps", "n_read"} <= set(p)
        assert p["level"] in ("beginner", "intermediate", "advanced") and p["n_steps"] > 0 and p["n_read"] == 0
    full = c.get(f"/api/study-paths/{paths[0]['id']}").json()
    assert full["library"] is False and len(full["steps"]) == paths[0]["n_steps"]
    assert all(not r["found"] for s in full["steps"] for r in s["readings"])
    assert c.get("/api/study-paths/no-such-path").status_code == 404


@needs_library
def test_study_path_readings_progress_and_privacy(client):
    lib = client.app.state.ananta.lib
    if not lib.edition("bhagavad-gita.en.besant"):
        pytest.skip("the library lacks the editions this path uses")
    p = client.get("/api/study-paths/gita-twelve-sittings").json()
    s1 = p["steps"][0]
    assert s1["n"] == 1 and s1["orientation"] and s1["reflection_questions"] and s1["read"] is False
    r = s1["readings"][0]
    assert r["found"] and r["hint_used"] and r["edition_id"] == "bhagavad-gita.en.besant"
    assert r["pid_from"] == "bhagavad-gita.en.besant:1.1" and r["pid_to"] == "bhagavad-gita.en.besant:2.10"
    # the range, in seq order, is what the reader shows between pid_from and pid_to
    rows = client.get(f"/api/library/editions/{r['edition_id']}/passages",
                      params={"start": r["seq_from"], "limit": r["n_passages"]}).json()["passages"]
    assert len(rows) == r["n_passages"] == 57
    assert rows[0]["pid"] == r["pid_from"] and rows[-1]["pid"] == r["pid_to"] and rows[-1]["seq"] == r["seq_to"]
    # every reading of every path resolves in this library
    for summary in client.get("/api/study-paths").json():
        full = client.get(f"/api/study-paths/{summary['id']}").json()
        missing = [(st["n"], x["work_id"], x["ref_from"]) for st in full["steps"] for x in st["readings"]
                   if not x["found"] and lib.work(x["work_id"])]
        assert not missing, (summary["id"], missing)
    # without a usable hint: the first English edition that holds the range
    from ananta.server.app import _resolve_reading
    alt = _resolve_reading(lib, {"work_id": "bhagavad-gita", "ref_from": "2.47", "ref_to": "2.48",
                                 "edition_hint": "no-such-edition"})
    assert alt["found"] and not alt["hint_used"] and alt["edition_lang"] == "en" and alt["n_passages"] == 2
    # progress: only "read" checkmarks
    url = "/api/study-paths/gita-twelve-sittings/steps"
    assert client.put(f"{url}/1", json={"read": True}).json()["read_steps"] == [1]
    assert client.get("/api/study-paths/gita-twelve-sittings").json()["steps"][0]["read"] is True
    assert next(x for x in client.get("/api/study-paths").json() if x["id"] == "gita-twelve-sittings")["n_read"] == 1
    # a private session records nothing
    r2 = client.put(f"{url}/2", json={"read": True, "private": True}).json()
    assert r2["recorded"] is False and r2["read_steps"] == [1]
    assert client.app.state.ananta.user.study_progress("gita-twelve-sittings") == {"gita-twelve-sittings": [1]}
    assert client.put(f"{url}/1", json={"read": False}).json()["read_steps"] == []
    assert client.put(f"{url}/99", json={"read": True}).status_code == 404
