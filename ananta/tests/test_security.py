"""Security and privacy (Phase II, docs/phase2/changes/security.md): erase and export (D10), data at rest and the
Keychain (D11), supply chain (D13), the local CA (D15), one turn per conversation (D16), and a server review
(headers, path traversal, the external-model guard, logging).

macOS-only behaviour (the Keychain through `security`, launchd) is exercised with fakes: it has not been run on a
Mac. Nothing here talks to Ollama or the internet.

    PYTHONPATH=. python -m pytest -q tests/test_security.py
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import stat
import subprocess
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

REPO = Path(__file__).resolve().parent.parent
LAN_INFO = {"host": "mac.local", "ips": ["192.168.1.20"], "app_url": "https://mac.local:8766",
            "ca_url": "http://mac.local:8767/ca"}


@pytest.fixture()
def home(tmp_path, monkeypatch):
    monkeypatch.setenv("ANANTA_HOME", str(tmp_path))
    monkeypatch.delenv("ANANTA_LLM_MODEL", raising=False)
    monkeypatch.setenv("ANANTA_KEYCHAIN", "0")
    from ananta.userdata import UserData
    UserData().set_settings({"embed_backend": "none"})
    return tmp_path


def _client(lan: bool = False, lan_info: dict | None = None, **kw) -> TestClient:
    from ananta.server.app import create_app
    return TestClient(create_app(lan=lan, lan_info=lan_info), **kw)


def _lan(home):
    from ananta.server.app import create_app
    app = create_app(lan=True, lan_info=LAN_INFO)
    mac = TestClient(app)
    phone = TestClient(app, client=("192.168.1.30", 50000), base_url="https://mac.local:8766")
    path = mac.get("/api/status").json()["pair_url_path"]
    r = phone.get(path, follow_redirects=False)
    phone.cookies.set("ananta_token", r.cookies["ananta_token"], domain="mac.local")
    assert phone.get("/api/settings").status_code == 200
    return app, mac, phone


# ============================================================================================== fake Keychain
class FakeSecurity:
    """Stands in for /usr/bin/security: a dict of (account, service) → password. Records every argv."""

    def __init__(self):
        self.items: dict[tuple[str, str], str] = {}
        self.calls: list[tuple[list[str], str | None]] = []

    def run(self, argv, input=None, capture_output=True, text=True, timeout=None):
        self.calls.append((list(argv), input))
        args = list(argv[1:])
        if args == ["-i"]:
            m = re.match(r'add-generic-password -U -a "([^"]*)" -s "([^"]*)" -l "[^"]*" -w "([^"]*)"\n$', input or "")
            if m:
                self.items[(m.group(1), m.group(2))] = m.group(3)
            return subprocess.CompletedProcess(argv, 0, "", "")
        cmd, opts = args[0], args[1:]
        acct, svc = opts[opts.index("-a") + 1], opts[opts.index("-s") + 1]
        if cmd == "find-generic-password":
            if (acct, svc) in self.items:
                return subprocess.CompletedProcess(argv, 0, self.items[(acct, svc)] + "\n", "")
            return subprocess.CompletedProcess(argv, 44, "", "not found")
        if cmd == "delete-generic-password":
            ok = self.items.pop((acct, svc), None) is not None
            return subprocess.CompletedProcess(argv, 0 if ok else 44, "", "")
        raise AssertionError(argv)


@pytest.fixture()
def keychain(monkeypatch, home):
    """A Mac, as far as ananta.keychain can tell."""
    from ananta import keychain as kc
    fake = FakeSecurity()
    monkeypatch.setenv("ANANTA_KEYCHAIN", "1")
    monkeypatch.setattr(kc.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(kc.os.path, "exists", lambda p: True if p == kc.SECURITY else os.path.lexists(p))
    monkeypatch.setattr(kc.subprocess, "run", fake.run)
    return fake


def test_keychain_round_trip_never_puts_the_key_on_a_command_line(keychain):
    from ananta import keychain as kc
    assert kc.available()
    kc.set("sk-ant-api03-SECRET_value-1")
    assert kc.get() == "sk-ant-api03-SECRET_value-1"
    for argv, _ in keychain.calls:
        assert not any("SECRET" in a for a in argv), argv          # only ever on stdin of `security -i`
    assert kc.delete() and kc.get() is None


def test_keychain_refuses_values_that_could_break_out_of_the_command(keychain):
    from ananta import keychain as kc
    for bad in ('sk" ; delete-keychain login', "sk-x\nadd-generic-password", "", "a b"):
        with pytest.raises(kc.KeychainError):
            kc.set(bad)
    assert keychain.items == {}


def test_keychain_is_off_outside_macos(monkeypatch):
    from ananta import keychain as kc
    monkeypatch.delenv("ANANTA_KEYCHAIN", raising=False)
    monkeypatch.setattr(kc.platform, "system", lambda: "Linux")
    assert not kc.available() and kc.get() is None and kc.delete() is False


def test_api_key_lives_in_the_keychain_not_in_user_db(keychain, home):
    c = _client()
    c.put("/api/settings", json={"external_api_key": "sk-ant-KEYCHAIN-77"})
    st = c.app.state.ananta
    assert st.settings.external_api_key == "sk-ant-KEYCHAIN-77"              # the server can use it
    assert c.get("/api/settings").json()["external_api_key"] == "set"        # the API never returns it
    assert keychain.items[("ananta", "org.ananta.external-api-key")] == "sk-ant-KEYCHAIN-77"
    for p in home.glob("user/user.db*"):
        assert b"sk-ant-KEYCHAIN-77" not in p.read_bytes(), p
    assert st.user.secret_storage() == "keychain"
    assert "sk-ant-KEYCHAIN-77" not in c.get("/api/export").text
    # a fresh process reads it back from the Keychain
    from ananta.userdata import UserData
    assert UserData().get_settings()["external_api_key"] == "sk-ant-KEYCHAIN-77"
    # clearing it clears the Keychain too
    c.put("/api/settings", json={"external_api_key": ""})
    assert keychain.items == {} and c.app.state.ananta.settings.external_api_key == ""


def test_plaintext_key_from_an_older_version_moves_to_the_keychain(monkeypatch, home):
    from ananta.userdata import UserData
    monkeypatch.setenv("ANANTA_KEYCHAIN", "0")
    UserData().set_settings({"external_api_key": "sk-OLD-PLAINTEXT-9"})       # as stored before (no Keychain)
    assert UserData().secret_storage() == "user.db"
    from ananta import keychain as kc
    fake = FakeSecurity()
    monkeypatch.setenv("ANANTA_KEYCHAIN", "1")
    monkeypatch.setattr(kc.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(kc.os.path, "exists", lambda p: True if p == kc.SECURITY else os.path.lexists(p))
    monkeypatch.setattr(kc.subprocess, "run", fake.run)
    u = UserData()
    assert u.secret_storage() == "keychain" and u.get_settings()["external_api_key"] == "sk-OLD-PLAINTEXT-9"
    for p in home.glob("user/user.db*"):
        assert b"sk-OLD-PLAINTEXT-9" not in p.read_bytes(), p


def test_key_stays_in_user_db_when_the_keychain_fails(monkeypatch, keychain, home):
    from ananta import keychain as kc

    def broken(*a, **k):
        raise kc.KeychainError("locked")
    monkeypatch.setattr(kc, "set", broken)
    from ananta.userdata import UserData
    u = UserData()
    u.set_settings({"external_api_key": "sk-FALLBACK-1"})
    assert u.get_settings()["external_api_key"] == "sk-FALLBACK-1" and u.secret_storage() == "user.db"


# ============================================================================================== data at rest (D11)
def test_user_data_files_are_owner_only(home):
    c = _client()
    cid = c.post("/api/conversations", json={}).json()["id"]
    c.app.state.ananta.user.add_message(cid, "user", "hello")
    assert stat.S_IMODE((home / "user").stat().st_mode) == 0o700
    for p in home.glob("user/user.db*"):
        assert stat.S_IMODE(p.stat().st_mode) == 0o600, p


def test_existing_loose_permissions_are_tightened(tmp_path, monkeypatch):
    monkeypatch.setenv("ANANTA_HOME", str(tmp_path))
    from ananta.userdata import UserData
    UserData()
    db = tmp_path / "user" / "user.db"
    db.chmod(0o644)
    (tmp_path / "user").chmod(0o755)
    UserData()
    assert stat.S_IMODE(db.stat().st_mode) == 0o600 and stat.S_IMODE((tmp_path / "user").stat().st_mode) == 0o700


def test_conversation_title_does_not_repeat_the_first_message(home, monkeypatch):
    c = _client()
    st = c.app.state.ananta

    def no_guide():
        from fastapi import HTTPException
        raise HTTPException(503, "no model in this test")
    monkeypatch.setattr(st, "guide", no_guide)
    cid = c.post("/api/conversations", json={}).json()["id"]
    c.post(f"/api/conversations/{cid}/messages", json={"content": "I want to end my life tonight, I have the pills."})
    title = c.get(f"/api/conversations/{cid}").json()["title"]
    assert "pills" not in title and "life" not in title and title.startswith("Conversation · ")
    listed = {x["id"]: x["title"] for x in c.get("/api/conversations").json()}
    assert listed[cid] == title


def test_old_automatic_titles_are_replaced_but_chosen_titles_kept(tmp_path, monkeypatch):
    monkeypatch.setenv("ANANTA_HOME", str(tmp_path))
    from ananta.userdata import UserData
    u = UserData()
    u._q("DELETE FROM settings WHERE key='_titles_neutral'")
    first = "My husband hits me when he drinks and I do not know what the Gita says about leaving a marriage"
    a, b = u.create_conversation(), u.create_conversation()
    for cid in (a["id"], b["id"]):
        u.add_message(cid, "user", first)
    u.rename_conversation(a["id"], first[:60] + "…")                 # what older versions did
    u.rename_conversation(b["id"], "Marriage question")             # chosen by the person
    u2 = UserData()
    titles = {x["id"]: x["title"] for x in u2.conversations()}
    assert titles[a["id"]].startswith("Conversation · ") and titles[b["id"]] == "Marriage question"
    assert "hits me" not in json.dumps([x["title"] for x in u2.conversations()])


# ============================================================================================== erase / export (D10)
def _fill(c, st):
    c.put("/api/settings", json={"external_api_key": "sk-ERASE-ME-5", "region": "IN", "tradition": "Vaishnava",
                                 "theme": "dark", "memory_enabled": True, "extra": {"font": "large"}})
    st.user.set_settings({"llm_model": "gemma4:12b-it-qat"})
    cid = c.post("/api/conversations", json={}).json()["id"]
    st.user.add_message(cid, "user", "ERASE-CANARY-3141 " + "x" * 300)
    st.user.add_memory("Is deciding whether to leave ERASE-CANARY-3141")
    st.user.save_journal("j", "ERASE-CANARY-3141")
    st.user.add_device("device-token", "iPhone")
    pc = c.post("/api/conversations", json={"private": True}).json()["id"]
    st.private[pc]["messages"].append({"role": "user", "content": "private"})
    return cid


def test_erase_everything_removes_key_devices_settings_and_logs(home):
    from ananta.paths import logs_dir
    log = logs_dir() / "server.log"
    log.write_text("Traceback … ERASE-CANARY-3141\n")
    c = _client()
    st = c.app.state.ananta
    _fill(c, st)
    st.user._q("CREATE TABLE IF NOT EXISTS later_feature(id INTEGER PRIMARY KEY, text TEXT)")   # e.g. new memory
    st.user._q("INSERT INTO later_feature(text) VALUES('ERASE-CANARY-3141')")
    assert c.post("/api/erase", json={"confirm": "nope"}).status_code == 400
    r = c.post("/api/erase", json={"confirm": "ERASE"})                  # "everything" is the default
    assert r.status_code == 200 and r.json()["scope"] == "everything" and r.json()["logs_cleared"] >= 1
    s = c.get("/api/settings").json()
    assert s["external_api_key"] == "" and s["region"] == "" and s["tradition"] == "" and s["theme"] == "auto"
    assert s["memory_enabled"] is False and s["extra"] == {} and s["external_consent_record"] == {}
    assert s["llm_model"] == "gemma4:12b-it-qat"                        # the installed model is kept
    assert st.settings.external_api_key == ""
    assert st.user.devices() == [] and st.private == {} and c.get("/api/conversations").json() == []
    assert log.read_text() == ""
    for p in list(home.glob("user/user.db*")):
        data = p.read_bytes()
        assert b"ERASE-CANARY-3141" not in data and b"sk-ERASE-ME-5" not in data, p


def test_erase_everything_removes_the_keychain_item(keychain, home):
    c = _client()
    c.put("/api/settings", json={"external_api_key": "sk-ERASE-KC-1"})
    assert keychain.items
    assert c.post("/api/erase", json={"confirm": "ERASE", "scope": "everything"}).status_code == 200
    assert keychain.items == {} and c.app.state.ananta.settings.external_api_key == ""


def test_erase_content_keeps_settings_and_devices(home):
    c = _client()
    st = c.app.state.ananta
    _fill(c, st)
    assert c.post("/api/erase", json={"confirm": "ERASE", "scope": "content"}).status_code == 200
    assert c.get("/api/conversations").json() == [] and st.user.memory() == [] and st.user.journal() == []
    assert len(st.user.devices()) == 1 and st.settings.external_api_key == "sk-ERASE-ME-5"
    assert c.post("/api/erase", json={"confirm": "ERASE", "scope": "some"}).status_code == 400


def test_paired_phone_cannot_export_or_erase(home):
    app, mac, phone = _lan(home)
    st = app.state.ananta
    cid = mac.post("/api/conversations", json={}).json()["id"]
    st.user.add_message(cid, "user", "kept")
    assert phone.get("/api/export").status_code == 403
    assert phone.post("/api/erase", json={"confirm": "ERASE"}).status_code == 403
    assert phone.post("/api/erase", json={"confirm": "ERASE", "scope": "content"}).status_code == 403
    assert len(mac.get("/api/conversations").json()) == 1 and mac.get("/api/export").status_code == 200
    # erasing everything on the Mac unpairs the phone and retires the pairing link
    old_link = mac.get("/api/status").json()["pair_url_path"]
    assert mac.post("/api/erase", json={"confirm": "ERASE"}).status_code == 200
    assert phone.get("/api/settings").status_code == 401
    assert mac.get("/api/status").json()["pair_url_path"] != old_link


def test_export_has_no_device_tokens_and_includes_new_tables(home):
    c = _client()
    st = c.app.state.ananta
    _fill(c, st)
    st.user._q("CREATE TABLE IF NOT EXISTS later_feature(id INTEGER PRIMARY KEY, text TEXT)")
    st.user._q("INSERT INTO later_feature(text) VALUES('exported too')")
    data = c.get("/api/export").json()
    assert "devices" not in data and data["later_feature"][0]["text"] == "exported too"
    assert "sk-ERASE-ME-5" not in json.dumps(data)


# ============================================================================================== server review
def test_security_headers_on_pages_and_api(home):
    c = _client()
    for path in ("/", "/api/settings", "/assets/app.js"):
        r = c.get(path)
        if r.status_code == 404:
            continue
        assert r.headers["x-frame-options"] == "DENY", path
        csp = r.headers["content-security-policy"]
        assert "frame-ancestors 'none'" in csp and "connect-src 'self'" in csp and "object-src 'none'" in csp
        assert "'unsafe-eval'" not in csp and "script-src 'self'" in csp
        assert r.headers["x-content-type-options"] == "nosniff" and r.headers["referrer-policy"] == "no-referrer"


def test_csp_allows_exactly_the_inline_theme_script():
    from ananta.server.app import CSP
    html = (REPO / "web" / "index.html").read_text(encoding="utf-8")
    for body in re.findall(r"<script>(.*?)</script>", html, re.S):
        h = base64.b64encode(hashlib.sha256(body.encode()).digest()).decode()
        assert f"'sha256-{h}'" in CSP
    assert "'unsafe-inline'" not in CSP.split("style-src")[0]          # scripts: no unsafe-inline


@pytest.mark.parametrize("path", ["/assets/../ananta/userdata.py", "/assets/%2e%2e/pyproject.toml",
                                  "/assets/..%2f..%2fpyproject.toml", "/assets/%2e%2e%2f%2e%2e%2fetc/passwd",
                                  "/..%2f..%2fpyproject.toml", "/%2e%2e/%2e%2e/pyproject.toml",
                                  "/assets/....//....//pyproject.toml"])
def test_static_routes_do_not_serve_files_outside_web(home, path):
    r = _client().get(path)
    assert b"[project]" not in r.content and b"def erase_all" not in r.content and b"root:" not in r.content
    assert r.status_code in (200, 400, 404)
    if r.status_code == 200:
        assert r.content == (REPO / "web" / "index.html").read_bytes()    # the single-page app shell, nothing else


def test_passage_ids_are_never_paths(home):
    c = _client()
    for pid in ("../../../../etc/passwd", "..%2f..%2fuser%2fuser.db", "/etc/passwd"):
        r = c.get(f"/api/library/passage/{pid}")
        assert b"root:" not in r.content and b"SQLite format" not in r.content
        # a client that normalises "../" leaves the API: the app shell is all that comes back
        assert r.status_code in (404, 503) or r.content == (REPO / "web" / "index.html").read_bytes()


def test_llm_refuses_to_leave_this_computer_without_consent():
    from ananta.llm.client import LLM, ExternalNotAllowed, LLMConfig
    for cfg in (LLMConfig(provider="anthropic", api_key="sk-x"),
                LLMConfig(provider="openai", host="https://llm.example.net"),
                LLMConfig(provider="ollama", host="http://192.168.1.5:11434"),
                LLMConfig(provider="ollama", host="http://127.0.0.1.nip.io:11434"),
                LLMConfig(provider="ollama", host="file:///etc/passwd")):
        with pytest.raises(ExternalNotAllowed):
            LLM(cfg)
    for host in ("http://127.0.0.1:11434", "http://localhost:11434", "http://[::1]:11434"):
        llm = LLM(LLMConfig(provider="ollama", host=host))
        assert llm.http.follow_redirects is False
    assert LLM(LLMConfig(provider="anthropic", api_key="sk-x", external_consented=True)).http.follow_redirects is False


def test_server_marks_only_consented_destinations(home):
    c = _client()
    st = c.app.state.ananta
    assert st.llm().cfg.external_consented is False                     # local Ollama
    d = c.get("/api/external/disclosure", params={"provider": "anthropic"}).json()
    c.put("/api/settings", json={"llm_provider": "anthropic", "external_api_key": "sk-test", "external_consent": True,
                                 "external_disclosure": d["digest"], "external_confirmation": d["confirmation"]})
    assert st.llm().cfg.external_consented is True


def test_model_output_is_not_repeated_in_errors():
    from ananta.llm.client import LLMError, parse_json_loose
    with pytest.raises(LLMError) as e:
        parse_json_loose("The person said: I was abused by my uncle. {not json")
    assert "abused" not in str(e.value)


def test_turns_are_one_at_a_time_per_conversation(home, monkeypatch):
    c = _client()
    st = c.app.state.ananta
    cid = c.post("/api/conversations", json={}).json()["id"]
    assert st.begin_turn(cid)                                           # a reply is being written
    r = c.post(f"/api/conversations/{cid}/messages", json={"content": "second message"})
    assert r.status_code == 409
    assert c.get(f"/api/conversations/{cid}").json()["messages"] == []    # nothing was saved
    other = c.post("/api/conversations", json={}).json()["id"]            # other conversations are not blocked
    monkeypatch.setattr(st, "guide", lambda: (_ for _ in ()).throw(__import__("fastapi").HTTPException(503, "x")))
    assert c.post(f"/api/conversations/{other}/messages", json={"content": "hi"}).status_code == 503
    assert st.begin_turn(other)                                         # released after the error
    st.end_turn(other)
    st.end_turn(cid)
    # a streamed reply (crisis support without a model) releases the turn when the stream ends
    r = c.post(f"/api/conversations/{cid}/messages", json={"content": "I want to kill myself tonight"})
    assert r.status_code == 200 and '"type": "done"' in r.text
    assert st.begin_turn(cid)
    st.end_turn(cid)
    # an abandoned lock does not block forever
    from ananta.server import app as appmod
    st._turns[cid] = time.time() - appmod.TURN_STALE - 1
    assert st.begin_turn(cid)


def test_pairing_link_is_not_written_to_the_server_log():
    import inspect

    from ananta import cli
    src = inspect.getsource(cli.cmd_serve)
    assert "pair?token" not in src and ".token" not in src


# ============================================================================================== local CA (D15)
@pytest.fixture()
def tls(home, monkeypatch):
    pytest.importorskip("cryptography")
    from ananta import cli
    monkeypatch.setattr(cli, "lan_names", lambda: (["localhost", "studio.local"], ["127.0.0.1", "192.168.1.20"]))
    return cli


def test_ca_vouches_only_for_this_mac(tls):
    from cryptography import x509
    ca_p, crt_p, key_p = tls.make_cert()
    ca = x509.load_pem_x509_certificate(ca_p.read_bytes())
    for ok in ("studio.local", "localhost", "192.168.1.20", "127.0.0.1"):
        assert tls.ca_permits(ca, ok), ok
    for bad in ("router.local", "nas.local", "192.168.1.1", "10.0.0.1", "example.com", "local", "192.168.1.21"):
        assert not tls.ca_permits(ca, bad), bad
    assert not tls.ca_scope_too_broad(ca_p)
    for p in (tls.tls_dir() / "ca.key", key_p):
        assert stat.S_IMODE(p.stat().st_mode) == 0o600
    assert stat.S_IMODE(tls.tls_dir().stat().st_mode) == 0o700
    san = x509.load_pem_x509_certificate(crt_p.read_bytes()).extensions.get_extension_for_class(
        x509.SubjectAlternativeName).value
    assert sorted(san.get_values_for_type(x509.DNSName)) == ["localhost", "studio.local"]


def test_new_address_is_left_out_of_the_server_certificate(tls, monkeypatch, capsys):
    from cryptography import x509
    tls.make_cert()
    monkeypatch.setattr(tls, "lan_names", lambda: (["localhost", "studio.local"], ["127.0.0.1", "10.0.0.7"]))
    _, crt_p, _ = tls.make_cert()
    san = x509.load_pem_x509_certificate(crt_p.read_bytes()).extensions.get_extension_for_class(
        x509.SubjectAlternativeName).value
    assert [str(i) for i in san.get_values_for_type(x509.IPAddress)] == ["127.0.0.1"]
    assert "10.0.0.7" in capsys.readouterr().out                       # and the person is told what to do


def test_old_broad_ca_is_detected(tls):
    import datetime
    import ipaddress

    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import NameOID
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "old")])
    now = datetime.datetime.now(datetime.timezone.utc)
    nc = x509.NameConstraints(permitted_subtrees=[x509.DNSName("local"),
                                                  x509.IPAddress(ipaddress.ip_network("192.168.0.0/16"))],
                              excluded_subtrees=None)
    ca = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
          .serial_number(1).not_valid_before(now).not_valid_after(now + datetime.timedelta(days=1))
          .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
          .add_extension(nc, critical=True).sign(key, hashes.SHA256()))
    p = tls.tls_dir() / "old-ca.crt"
    p.write_bytes(ca.public_bytes(serialization.Encoding.PEM))
    assert tls.ca_scope_too_broad(p)


def test_ca_download_page_shows_the_fingerprint(tls):
    ca_p, _, _ = tls.make_cert()
    c = TestClient(tls._ca_app(ca_p))
    r = c.get("/ca")
    assert tls.ca_fingerprint(ca_p) in r.text and r.headers["x-frame-options"] == "DENY"
    assert "default-src 'none'" in r.headers["content-security-policy"]
    assert c.get("/ca.crt").content == ca_p.read_bytes()
    assert c.get("/../tls/ca.key").status_code == 404


def test_mac_status_shows_the_fingerprint_to_compare(tls):
    tls.make_cert()
    app, mac, phone = _lan(Path(os.environ["ANANTA_HOME"]))
    assert mac.get("/api/status").json()["lan_urls"]["ca_fingerprint"] == tls.ca_fingerprint()
    assert "ca_fingerprint" not in (phone.get("/api/status").json()["lan_urls"] or {})


# ============================================================================================== launchd (D11)
def test_login_service_is_owner_only(home, monkeypatch, tmp_path):
    import plistlib

    from ananta import cli
    calls = []
    monkeypatch.setattr(cli.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(cli.Path, "home", classmethod(lambda cls: tmp_path))
    monkeypatch.setattr(cli.os, "getuid", lambda: 501, raising=False)

    def fake_run(argv, **kw):
        calls.append(argv)
        return subprocess.CompletedProcess(argv, 0 if argv[1] == "bootstrap" else 113, "", "")
    monkeypatch.setattr(cli.subprocess, "run", fake_run)
    cli.cmd_service(type("A", (), {"action": "install", "port": 8765, "lan": False})())
    pl = plistlib.loads((tmp_path / "Library" / "LaunchAgents" / f"{cli.LAUNCHD_LABEL}.plist").read_bytes())
    assert pl["Umask"] == 0o077 and pl["EnvironmentVariables"]["ANANTA_OFFLINE"] == "1"
    log = Path(pl["StandardOutPath"])
    assert stat.S_IMODE(log.stat().st_mode) == 0o600 and stat.S_IMODE(log.parent.stat().st_mode) == 0o700


# ============================================================================================== supply chain (D13)
def test_installer_pins_and_checks_its_downloads():
    s = (REPO / "Install Ananta.command").read_text()
    assert not re.search(r"curl[^\n]*\|\s*(env [^\n]*)?sh\b", s), "no curl | sh"
    assert re.search(r'UV_VERSION="\d+\.\d+\.\d+"', s)
    assert re.search(r'UV_SHA256_ARM64="[0-9a-f]{64}"', s) and re.search(r'UV_SHA256_X86_64="[0-9a-f]{64}"', s)
    assert re.search(r'OLLAMA_SHA256="[0-9a-f]{64}"', s) and 'OLLAMA_TEAM_ID="3MU9H2V9Y9"' in s
    assert "sync --locked" in s and "pip install" not in s
    assert "--proto '=https'" in s


def test_lock_file_covers_every_dependency():
    import tomllib
    proj = tomllib.loads((REPO / "pyproject.toml").read_text())["project"]
    lock = tomllib.loads((REPO / "uv.lock").read_text())
    locked = {p["name"].lower().replace("_", "-") for p in lock["package"]}
    deps = list(proj["dependencies"]) + [d for ds in proj["optional-dependencies"].values() for d in ds]
    for d in deps:
        name = re.split(r"[<>=!~;\[ ]", d, maxsplit=1)[0].lower().replace("_", "-")
        assert name in locked, name
    for p in lock["package"]:
        if p.get("source", {}).get("registry"):
            files = ([p["sdist"]] if "sdist" in p else []) + p.get("wheels", [])
            assert files and all(f.get("hash", "").startswith("sha256:") for f in files), p["name"]


def test_model_pins_detect_changed_files(tmp_path):
    from ananta import integrity
    pin = integrity.model_pins()[0]
    snap = tmp_path / pin["cache"] / ("models--" + pin["repo"].replace("/", "--")) / "snapshots" / pin["revision"]
    assert all(re.fullmatch(r"[0-9a-f]{64}", h) for p in integrity.model_pins() for h in p["files"].values())
    res = {m["repo"]: m for m in integrity.verify_models(tmp_path)}
    assert res[pin["repo"]]["status"] == "not downloaded"
    for rel in pin["files"]:
        (snap / rel).parent.mkdir(parents=True, exist_ok=True)
        (snap / rel).write_bytes(b"tampered")
    res = {m["repo"]: m for m in integrity.verify_models(tmp_path, force=True)}
    assert res[pin["repo"]]["status"] == "modified"


def test_model_pins_accept_the_pinned_bytes(tmp_path, monkeypatch):
    from ananta import integrity
    data = b"weights"
    pins = [{"repo": "org/m", "cache": "models/x", "revision": "a" * 40,
             "files": {"w.bin": hashlib.sha256(data).hexdigest()}}]
    monkeypatch.setattr(integrity, "model_pins", lambda: pins)
    rd = tmp_path / "models/x/models--org--m"
    (rd / "snapshots" / ("b" * 40)).mkdir(parents=True)
    (rd / "snapshots" / ("b" * 40) / "w.bin").write_bytes(data)
    (rd / "refs").mkdir()
    (rd / "refs" / "main").write_text("b" * 40)
    assert integrity.verify_models(tmp_path)[0]["status"] == "other revision"
    (rd / "snapshots" / ("b" * 40)).rename(rd / "snapshots" / ("a" * 40))
    assert integrity.verify_models(tmp_path, force=True)[0]["status"] == "ok"


def test_install_record_detects_changed_program_files(tmp_path):
    from ananta import integrity
    (tmp_path / "ananta").mkdir()
    (tmp_path / "ananta" / "x.py").write_text("print(1)")
    (tmp_path / "pyproject.toml").write_text("[project]")
    integrity.write_install_record(tmp_path)
    assert integrity.check_install(tmp_path)["changed"] == []
    (tmp_path / "ananta" / "x.py").write_text("print(2)")
    (tmp_path / "ananta" / "new.py").write_text("")
    rec = integrity.check_install(tmp_path)
    assert rec["changed"] == ["ananta/x.py"] and rec["added"] == ["ananta/new.py"]
    assert integrity.check_install(tmp_path / "nowhere") is None


def test_citation_checker_is_pinned_and_verified_in_its_folder(tmp_path):
    from ananta import integrity
    from ananta.guide import faithfulness as F
    pin = next(p for p in integrity.model_pins() if p["repo"] == F.MODEL["repo"])
    assert pin["revision"] == F.MODEL["revision"] and pin["files"] == F.MODEL_SHA256      # one pin, two readers
    d = tmp_path / pin["local_dir"]
    res = {m["repo"]: m for m in integrity.verify_models(tmp_path)}
    assert res[pin["repo"]]["status"] == "not downloaded"
    for rel in pin["files"]:
        (d / rel).parent.mkdir(parents=True, exist_ok=True)
        (d / rel).write_bytes(b"tampered")
    res = {m["repo"]: m for m in integrity.verify_models(tmp_path, force=True)}
    assert res[pin["repo"]]["status"] == "modified"
