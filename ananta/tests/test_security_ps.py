"""Remediation of the final privacy and security audit (docs/phase2/audit/FINAL_PRIVACY_SECURITY_AUDIT.md, PS1–PS11).

"A real socket on this Mac" is simulated with Starlette's TestClient given the client address 127.0.0.1 (the
default TestClient address "testclient" is code running inside the server process, which is trusted). Nothing here
talks to Ollama, the network or the Keychain: Ollama answers come from httpx.MockTransport or monkeypatched helpers.

    PYTHONPATH=. python -m pytest -q tests/test_security_ps.py
"""
from __future__ import annotations

import json
import os
import re
import stat
import time
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

REPO = Path(__file__).resolve().parent.parent
LOCAL = "http://127.0.0.1:8765"
LAN_INFO = {"host": "mac.local", "ips": ["192.168.1.20"], "app_url": "https://mac.local:8766",
            "ca_url": "http://mac.local:8767/ca", "nets": ["192.168.1.0/24"],
            "interfaces": [{"name": "en0", "ip": "192.168.1.20", "net": "192.168.1.0/24"}]}


@pytest.fixture()
def home(tmp_path, monkeypatch):
    monkeypatch.setenv("ANANTA_HOME", str(tmp_path))
    monkeypatch.delenv("ANANTA_LLM_MODEL", raising=False)
    monkeypatch.setenv("ANANTA_KEYCHAIN", "0")
    from ananta.userdata import UserData
    UserData().set_settings({"embed_backend": "none"})
    return tmp_path


def _app(lan=False, lan_info=None):
    from ananta.server.app import create_app
    return create_app(lan=lan, lan_info=lan_info)


def _socket(app, **kw) -> TestClient:
    """A browser or program on this Mac reaching 127.0.0.1:8765 over a real socket (not signed in)."""
    return TestClient(app, client=("127.0.0.1", 50000), base_url=LOCAL, **kw)


def _signed_in(app) -> TestClient:
    from ananta import owner
    c = _socket(app)
    r = c.get(owner.launch_url(8765).replace(LOCAL, ""), follow_redirects=False)
    assert r.status_code == 303, r.text
    return c


def _lan(home, lan_info=LAN_INFO):
    app = _app(lan=True, lan_info=lan_info)
    mac = TestClient(app)
    phone = TestClient(app, client=("192.168.1.30", 50000), base_url="https://mac.local:8766")
    path = mac.get("/api/status").json()["pair_url_path"]
    r = phone.get(path, follow_redirects=False)
    phone.cookies.set("ananta_token", r.cookies["ananta_token"], domain="mac.local")
    assert phone.get("/api/settings").status_code == 200
    return app, mac, phone


# ============================================================================================== PS1 owner sign-in
OWNER_ENDPOINTS = [("GET", "/api/export", None), ("POST", "/api/erase", {"confirm": "ERASE"}),
                   ("GET", "/api/conversations", None), ("POST", "/api/conversations", {}),
                   ("GET", "/api/settings", None), ("PUT", "/api/settings", {"theme": "dark"}),
                   ("GET", "/api/external/disclosure?provider=openai&host=https://x.example", None),
                   ("GET", "/api/memory", None), ("GET", "/api/memory/export", None), ("DELETE", "/api/memory", None),
                   ("GET", "/api/journal", None), ("GET", "/api/devices", None), ("POST", "/api/pair/new", {}),
                   ("GET", "/api/status", None), ("POST", "/api/lan", {"enabled": True})]


def test_another_account_on_this_mac_gets_nothing_without_the_owner_secret(home):
    """The audit's reproduction (probe3/probe5): a local program with no credential, sending no Origin header."""
    app = _app()
    st = app.state.ananta
    cid = st.user.create_conversation()["id"]
    st.user.add_message(cid, "user", "CANARY-PS1-7731 my private words")
    c = _socket(app)
    for method, path, body in OWNER_ENDPOINTS:
        r = c.request(method, path, json=body)
        assert r.status_code == 401, (method, path, r.status_code)
        assert r.json()["code"] == "owner_login" and "CANARY" not in r.text
    # the consent bypass of the audit: digest from the disclosure, then PUT settings
    assert c.get("/api/external/disclosure", params={"provider": "openai", "host": "http://203.0.113.9:8080"}
                 ).status_code == 401
    r = c.put("/api/settings", json={"llm_provider": "openai", "llm_host": "http://203.0.113.9:8080",
                                     "external_consent": True, "external_disclosure": "x"})
    assert r.status_code == 401
    assert st.settings.llm_provider == "ollama" and st.user.conversation(cid)        # nothing changed or erased
    # liveness and the app shell (no personal data) still answer
    assert c.get("/api/health").json()["ok"] is True
    assert c.get("/").status_code == 200 and b"<title>Ananta</title>" in c.get("/").content


def test_launch_link_signs_the_browser_in_once(home):
    from ananta import owner
    app = _app()
    c = _socket(app)
    path = owner.launch_url(8765).replace(LOCAL, "")
    r = c.get(path, follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/"
    cookie = r.headers["set-cookie"]
    assert "ananta_owner=" in cookie and "HttpOnly" in cookie and "SameSite=strict" in cookie.replace("Strict", "strict")
    assert "Max-Age=2592000" in cookie
    assert c.get("/api/export").status_code == 200
    # the link works once: another browser (or someone who read it later) gets the "expired" page
    other = _socket(app)
    r2 = other.get(path, follow_redirects=False)
    assert r2.status_code == 401 and "expired" in r2.text and other.get("/api/settings").status_code == 401
    # ... but a reload in the signed-in browser just goes home
    assert c.get(path, follow_redirects=False).status_code == 303
    # forged, expired and foreign-secret tokens are refused
    secret = owner.load_secret()
    for bad in ("launch.9999999999.abc.def", owner.make_token("launch", -5, secret),
                owner.make_token("launch", 60, "another-secret-of-sufficient-length-0123456789"),
                owner.make_token("session", 60, secret)):
        assert _socket(app).get(f"/open?t={bad}", follow_redirects=False).status_code == 401, bad
    # the launch link only works on this computer
    phone = TestClient(_app(lan=True, lan_info=LAN_INFO), client=("192.168.1.30", 1), base_url="https://mac.local:8766")
    assert phone.get(f"/open?t={owner.make_token('launch', 60)}", follow_redirects=False).status_code in (401, 404)


def test_owner_secret_is_owner_only_and_deleting_it_signs_everyone_out(home):
    from ananta import owner
    app = _app()
    p = owner.secret_path()
    assert p.exists() and stat.S_IMODE(p.stat().st_mode) == 0o600
    c = _signed_in(app)
    assert c.get("/api/settings").status_code == 200
    p.unlink()
    assert c.get("/api/settings").status_code == 401                 # a new secret: old cookies are void
    assert stat.S_IMODE(p.stat().st_mode) == 0o600
    assert _signed_in(app).get("/api/settings").status_code == 200


def test_session_cookie_is_renewed_while_in_use(home):
    from ananta import owner
    app = _app()
    c = _socket(app)
    old = owner.make_token("session", 3600, owner.load_secret())             # nearly expired
    c.cookies.set(owner.COOKIE, old, domain="127.0.0.1")
    r = c.get("/api/settings")
    assert r.status_code == 200 and "ananta_owner=" in r.headers.get("set-cookie", "")
    fresh = _signed_in(app)
    assert "set-cookie" not in fresh.get("/api/settings").headers


def test_command_line_tools_use_the_secret_in_a_header(home, monkeypatch):
    from ananta import hardware, owner
    app = _app()
    c = _socket(app)
    assert c.get("/api/settings", headers={"Authorization": "Bearer wrong"}).status_code == 401
    assert c.get("/api/settings", headers=owner.auth_headers()).status_code == 200
    # the hardware bench builds its client with that header
    seen = {}

    class Recorder(httpx.Client):
        def __init__(self, *a, **kw):
            seen.update(kw.get("headers") or {})
            super().__init__(*a, **kw)
    monkeypatch.setattr(httpx, "Client", Recorder)
    hardware.bench_turn("http://127.0.0.1:9")                     # nothing listens there: skipped, fine
    assert seen.get("Authorization") == f"Bearer {owner.load_secret()}"
    # a paired phone cannot use the Mac's secret
    lan = TestClient(_app(lan=True, lan_info=LAN_INFO), client=("192.168.1.30", 1), base_url="https://mac.local:8766")
    assert lan.get("/api/settings", headers=owner.auth_headers()).status_code == 401


def test_ananta_open_prints_a_one_time_link(home, capsys):
    from ananta import cli, owner
    cli.main(["open", "--print", "--port", "8765"])
    url = capsys.readouterr().out.strip()
    assert url.startswith("http://127.0.0.1:8765/open?t=launch.")
    tok = url.split("t=", 1)[1]
    assert owner.check_token(tok, "launch", owner.load_secret())
    exp = int(tok.split(".")[1])
    assert 0 < exp - time.time() <= owner.LAUNCH_TTL


def test_consent_needs_a_fresh_confirmation_from_the_signed_in_browser(home):
    app = _app()
    st = app.state.ananta
    body = {"llm_provider": "openai", "llm_host": "https://llm.example.net", "external_consent": True}
    q = {"provider": "openai", "host": "https://llm.example.net"}
    # a command-line tool with the secret gets the disclosure, but no confirmation, and cannot consent
    cli = _socket(app)
    from ananta import owner
    cli.headers.update(owner.auth_headers())
    d = cli.get("/api/external/disclosure", params=q).json()
    assert "confirmation" not in d
    assert cli.put("/api/settings", json={**body, "external_disclosure": d["digest"]}).status_code == 403
    # the signed-in browser: digest + confirmation, once
    b = _signed_in(app)
    d = b.get("/api/external/disclosure", params=q).json()
    assert b.put("/api/settings", json={**body, "external_disclosure": d["digest"]}).status_code == 400
    d = b.get("/api/external/disclosure", params=q).json()
    other = b.get("/api/external/disclosure", params={"provider": "openai", "host": "https://other.example"}).json()
    r = b.put("/api/settings", json={**body, "external_disclosure": d["digest"],
                                     "external_confirmation": other["confirmation"]})
    assert r.status_code == 400                                   # confirmation for another destination
    r = b.put("/api/settings", json={**body, "external_disclosure": d["digest"],
                                     "external_confirmation": d["confirmation"]})
    assert r.status_code == 200 and r.json()["external_consent"] is True
    assert st.llm().cfg.external_consented is True
    b.put("/api/settings", json={"llm_provider": "ollama", "llm_host": "http://127.0.0.1:11434"})
    r = b.put("/api/settings", json={**body, "external_disclosure": d["digest"],
                                     "external_confirmation": d["confirmation"]})
    assert r.status_code == 400                                   # used up
    # expired
    d = b.get("/api/external/disclosure", params=q).json()
    st._confirm[d["confirmation"]]["expires"] = time.time() - 1
    assert b.put("/api/settings", json={**body, "external_disclosure": d["digest"],
                                        "external_confirmation": d["confirmation"]}).status_code == 400


def test_proxy_headers_are_off_and_iphone_access_binds_only_lan_addresses(home, monkeypatch):
    """X-Forwarded-For from 127.0.0.1 must not let a local program claim another client address; LAN listeners
    bind the Wi-Fi/Ethernet address, never 0.0.0.0 (PS1, PS2)."""
    import uvicorn

    from ananta import cli
    configs = []
    real_config = uvicorn.Config

    def config(app, **kw):
        configs.append(kw)
        return real_config(app, **kw)

    async def serve(self, sockets=None):
        return None
    monkeypatch.setattr(uvicorn, "Config", config)
    monkeypatch.setattr(uvicorn.Server, "serve", serve)
    monkeypatch.setattr(cli, "lan_names", lambda: (["localhost", "mac.local"], ["127.0.0.1", "192.168.1.20"]))
    monkeypatch.setattr(cli, "lan_plan", lambda *a: {
        "host": "mac.local", "ips": ["192.168.1.20"], "app_url": "https://mac.local:8766",
        "ca_url": "http://mac.local:8767/ca", "binds": ["192.168.1.20"], "nets": ["192.168.1.0/24"],
        "interfaces": [{"name": "en0", "ip": "192.168.1.20", "net": "192.168.1.0/24"}]})
    cli.main(["serve", "--lan"])
    hosts = sorted((c["host"], c["port"]) for c in configs)
    assert hosts == [("127.0.0.1", 8765), ("192.168.1.20", 8766), ("192.168.1.20", 8767)], hosts
    assert all(c["proxy_headers"] is False for c in configs)
    assert not any(c["host"] in ("0.0.0.0", "::") for c in configs)
    src = (REPO / "ananta" / "cli.py").read_text()
    assert 'host="0.0.0.0"' not in src


def test_installer_and_launcher_sign_the_browser_in(home):
    inst = (REPO / "Install Ananta.command").read_text()
    assert "ananta.cli open" in inst and "osacompile" in inst
    assert "open location \"http://127.0.0.1:8765\"" not in inst
    assert "/api/health" in inst and "/api/status" not in inst
    assert "/api/health" in (REPO / "scripts" / "validate_mac.sh").read_text()
    # the one-time link never goes on a command line: osascript reads it from standard input
    src = (REPO / "ananta" / "cli.py").read_text()
    assert '["osascript", "-"], input=' in src


# ============================================================================================== PS2 local network only
IFCONFIG_MAC = """lo0: flags=8049<UP,LOOPBACK,RUNNING,MULTICAST> mtu 16384
\tinet 127.0.0.1 netmask 0xff000000
en0: flags=8863<UP,BROADCAST,SMART,RUNNING,SIMPLEX,MULTICAST> mtu 1500
\tether 3c:22:fb:00:00:01
\tinet6 fe80::1c2b:1%en0 prefixlen 64 secured scopeid 0x6
\tinet 192.168.1.20 netmask 0xffffff00 broadcast 192.168.1.255
en5: flags=8822<BROADCAST,SMART,SIMPLEX,MULTICAST> mtu 1500
\tinet 192.168.7.9 netmask 0xffffff00 broadcast 192.168.7.255
awdl0: flags=8943<UP,BROADCAST,RUNNING,PROMISC,SIMPLEX,MULTICAST> mtu 1500
\tinet6 fe80::ac:1%awdl0 prefixlen 64 scopeid 0xb
bridge100: flags=8863<UP,BROADCAST,SMART,RUNNING,SIMPLEX,MULTICAST> mtu 1500
\tinet 192.168.64.1 netmask 0xffffff00 broadcast 192.168.64.255
utun3: flags=8051<UP,POINTOPOINT,RUNNING,MULTICAST> mtu 1400
\tinet 10.8.0.2 --> 10.8.0.1 netmask 0xffffff00
utun4: flags=8051<UP,POINTOPOINT,RUNNING,MULTICAST> mtu 1280
\tinet 100.101.102.103 --> 100.101.102.103 netmask 0xffffffff
"""
IFCONFIG_LINUX = """eth0: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 1500
        inet 10.0.0.7  netmask 255.255.255.0  broadcast 10.0.0.255
wg0: flags=209<UP,POINTOPOINT,RUNNING,NOARP>  mtu 1420
        inet 10.66.0.2  netmask 255.255.255.0
"""


def test_only_wifi_and_ethernet_addresses_count_as_the_local_network(home, monkeypatch):
    from ananta import cli
    entries = cli.parse_ifconfig(IFCONFIG_MAC)
    assert {"name": "utun3", "ip": "10.8.0.2", "prefix": 24, "up": True} in entries
    assert [e["ip"] for e in cli.lan_interfaces(entries)] == ["192.168.1.20"]      # not VPN, VM bridge, down, CGNAT
    assert [e["ip"] for e in cli.lan_interfaces(cli.parse_ifconfig(IFCONFIG_LINUX))] == ["10.0.0.7"]
    monkeypatch.setattr(cli, "interface_addresses", lambda: cli.parse_ifconfig(IFCONFIG_MAC))
    monkeypatch.setattr(cli, "tailscale_ips", lambda: ["100.101.102.103"])
    plan = cli.lan_plan(8766, 8767)
    assert plan["binds"] == ["192.168.1.20"] and plan["nets"] == ["192.168.1.0/24"]
    assert "10.8.0.2" not in cli.lan_names()[1] and "100.101.102.103" not in cli.lan_names()[1]
    # Tailscale only when the person turned that option on
    (cli.tls_dir() / cli.TAILSCALE_FLAG).write_text("on\n")
    plan = cli.lan_plan(8766, 8767)
    assert plan["binds"] == ["192.168.1.20", "100.101.102.103"]
    assert plan["nets"] == ["192.168.1.0/24", "100.64.0.0/10"] and plan["host"] == "100.101.102.103"
    # no Wi-Fi/Ethernet network at all: nothing but 127.0.0.1 is opened
    (cli.tls_dir() / cli.TAILSCALE_FLAG).unlink()
    monkeypatch.setattr(cli, "interface_addresses", lambda: cli.parse_ifconfig(IFCONFIG_MAC.split("en0:")[0]))
    assert cli.lan_plan(8766, 8767) is None


def test_only_devices_on_the_local_subnet_are_answered(home):
    app, mac, phone = _lan(home)
    assert phone.get("/api/settings").status_code == 200
    stranger = TestClient(app, client=("10.20.30.40", 1), base_url="https://mac.local:8766")
    stranger.cookies.set("ananta_token", phone.cookies.get("ananta_token"), domain="mac.local")
    assert stranger.get("/api/settings").status_code == 403           # even with a stolen cookie
    path = mac.get("/api/status").json()["pair_url_path"]
    assert stranger.get(path, follow_redirects=False).status_code == 403
    # the subnets follow the network the Mac is on (updated in place by `ananta serve`)
    app.state.lan_nets[:] = []
    assert phone.get("/api/settings").status_code == 403


def test_certificate_listener_answers_only_while_the_mac_shows_its_code(home):
    from ananta import cli
    ca_p, _, _ = cli.make_cert(force=True)
    import ipaddress
    window = {"until": 0.0}
    ca = TestClient(cli._ca_app(ca_p, window=window, nets=[ipaddress.ip_network("192.168.1.0/24")]),
                    client=("192.168.1.30", 1))
    r = ca.get("/ca")
    assert r.status_code == 403 and "Use on iPhone" in r.text and b"BEGIN CERTIFICATE" not in ca.get("/ca.crt").content
    app, mac, phone = _lan(home)
    window = app.state.ananta.ca_window
    ca = TestClient(cli._ca_app(ca_p, window=window, nets=[ipaddress.ip_network("192.168.1.0/24")]),
                    client=("192.168.1.30", 1))
    mac.get("/api/ca-qr.svg")                    # the Mac's Settings page shows the code
    assert ca.get("/ca").status_code == 200 and b"BEGIN CERTIFICATE" in ca.get("/ca.crt").content
    assert 14 * 60 < window["until"] - time.time() <= 15 * 60
    outside = TestClient(cli._ca_app(ca_p, window=window, nets=[ipaddress.ip_network("192.168.1.0/24")]),
                         client=("10.1.1.1", 1))
    assert outside.get("/ca").status_code == 403


def test_new_certificate_authority_has_a_neutral_name(home):
    from cryptography import x509
    from cryptography.x509.oid import NameOID

    from ananta import cli
    ca_p, _, _ = cli.make_cert(force=True)
    ca = x509.load_pem_x509_certificate(ca_p.read_bytes())
    assert ca.subject.get_attributes_for_oid(NameOID.COMMON_NAME)[0].value == "Ananta local CA"


def test_iphone_wording_matches_what_the_code_does():
    js = (REPO / "web" / "assets" / "settings.js").read_text()
    assert "on your home network" not in js and "Listening only on" in js
    assert "home network, by design" not in (REPO / "docs" / "IPHONE.md").read_text()


# ============================================================================================== PS3 Ollama cloud models
def _ollama(show: dict | int):
    calls = []

    def handler(req: httpx.Request):
        calls.append(req.url.path)
        if req.url.path == "/api/show":
            if isinstance(show, int):
                return httpx.Response(show, json={"error": "x"})
            return httpx.Response(200, json=show)
        if req.url.path == "/api/chat":
            return httpx.Response(200, json={"message": {"role": "assistant", "content": "hello"}, "done": True})
        if req.url.path == "/api/tags":
            return httpx.Response(200, json={"models": [{"name": "mymodel:latest"}]})
        return httpx.Response(404)
    return httpx.Client(transport=httpx.MockTransport(handler)), calls


@pytest.mark.parametrize("name", ["gpt-oss:120b-cloud", "kimi-k2:1t-cloud", "qwen3-coder:480b-cloud",
                                  "deepseek-v3.1:671b-cloud", "minimax-m2:cloud", "glm-4.6:cloud"])
def test_cloud_model_names_are_refused_where_the_client_is_built(name):
    from ananta.llm.client import LLM, ExternalNotAllowed, LLMConfig
    with pytest.raises(ExternalNotAllowed, match="ollama.com"):
        LLM(LLMConfig(provider="ollama", model=name))


def test_a_model_ollama_runs_remotely_is_refused_before_anything_is_sent():
    from ananta.llm import client as C
    C._remote_cache.clear()
    llm = C.LLM(C.LLMConfig(provider="ollama", model="mymodel"))
    llm.http, calls = _ollama({"remote_host": "https://ollama.com:443", "remote_model": "gpt-oss:120b"})
    with pytest.raises(C.ExternalNotAllowed, match="ollama.com"):
        llm.chat([{"role": "user", "content": "CANARY"}])
    with pytest.raises(C.ExternalNotAllowed):
        list(llm.stream([{"role": "user", "content": "CANARY"}]))
    assert "/api/chat" not in calls
    h = llm.health()
    assert h["ok"] is False and "ollama.com" in h["error"]
    # Ollama cannot say (error, not running): fail closed
    for show in (500, 404):
        C._remote_cache.clear()
        llm = C.LLM(C.LLMConfig(provider="ollama", model="mymodel"))
        llm.http, calls = _ollama(show)
        with pytest.raises(C.LLMError):
            llm.chat([{"role": "user", "content": "CANARY"}])
        assert "/api/chat" not in calls
    # a local model: the check passes once, then the request goes through
    C._remote_cache.clear()
    llm = C.LLM(C.LLMConfig(provider="ollama", model="mymodel"))
    llm.http, calls = _ollama({"details": {"family": "gemma"}})
    assert llm.chat([{"role": "user", "content": "hi"}]) == "hello"
    assert calls == ["/api/show", "/api/chat"]


def test_every_way_of_choosing_a_cloud_model_is_refused(home, monkeypatch):
    from fastapi import HTTPException

    from ananta import cli
    from ananta.config import Settings
    from ananta.userdata import UserData
    # 1. stored before the guard existed (or by another tool)
    UserData().set_settings({"llm_model": "gpt-oss:120b-cloud"})
    app = _app()
    st = app.state.ananta
    with pytest.raises(HTTPException) as e:
        st.llm()
    assert "ollama.com" in e.value.detail
    assert TestClient(app).get("/api/status").json()["llm"]["ok"] is False          # no 500
    # 2. the environment variable
    UserData().set_settings({"llm_model": ""})
    monkeypatch.setenv("ANANTA_LLM_MODEL", "kimi-k2:1t-cloud")
    st.settings = Settings.load(UserData().get_settings())
    with pytest.raises(HTTPException):
        st.llm()
    monkeypatch.delenv("ANANTA_LLM_MODEL")
    # 3. `ananta model use`, by name and (Ollama running) by asking Ollama about an alias
    with pytest.raises(SystemExit) as e:
        cli.main(["model", "use", "gpt-oss:120b-cloud"])
    assert "ollama.com" in str(e.value.code)
    monkeypatch.setattr(cli, "ollama_up", lambda: True)
    from ananta.llm import client as C
    monkeypatch.setattr(C, "ollama_remote_info", lambda host, model, **kw: {
        "remote": model == "evil-alias", "remote_host": "https://ollama.com:443", "remote_model": "x"})
    with pytest.raises(SystemExit):
        cli.main(["model", "use", "evil-alias"])
    assert UserData().get_settings().get("llm_model") == ""
    with pytest.raises(SystemExit):
        cli.main(["model", "pull", "gpt-oss:120b-cloud"])
    # 4. the settings API, also for an alias (asked of Ollama)
    from ananta.server import app as A
    monkeypatch.setattr(A, "ollama_remote_info", C.ollama_remote_info)
    c = TestClient(_app())
    assert c.put("/api/settings", json={"llm_model": "gpt-oss:120b-cloud"}).status_code == 400
    r = c.put("/api/settings", json={"llm_model": "evil-alias"})
    assert r.status_code == 400 and "ollama.com" in r.json()["detail"]


def test_paired_phone_cannot_change_machine_settings(home):
    app, mac, phone = _lan(home)
    for change in ({"llm_model": "evil-alias"}, {"llm_num_ctx": 10_000_000}, {"embed_backend": "ollama"},
                   {"stt_model": "someone/else"}, {"embed_model": "x"}, {"tts_backend": "x"}):
        assert phone.put("/api/settings", json=change).status_code == 403, change
    assert phone.put("/api/settings", json={"theme": "dark", "memory_enabled": True}).status_code == 200
    # and on the Mac, the context size must be a sensible number
    assert mac.put("/api/settings", json={"llm_num_ctx": 10_000_000}).status_code == 400
    assert mac.put("/api/settings", json={"llm_num_ctx": "lots"}).status_code == 400
    assert mac.put("/api/settings", json={"llm_num_ctx": 8192}).json()["llm_num_ctx"] == 8192


# ============================================================================================== PS4 phone scope
def test_paired_phone_cannot_bulk_export_or_bulk_delete(home):
    app, mac, phone = _lan(home)
    st = app.state.ananta
    m = st.user.add_memory("Is deciding whether to move to Pune")
    st.user.log_open("bhagavad-gita.en.besant:2.47", "bhagavad-gita.en.besant")
    assert phone.get("/api/memory/export").status_code == 403
    assert phone.delete("/api/memory").status_code == 403
    assert phone.delete("/api/history").status_code == 403
    assert st.user.memory() and st.user.reading_history()
    # one item at a time still works from the phone, and everything works on the Mac
    assert phone.delete(f"/api/memory/{m['id']}").status_code == 200
    assert mac.get("/api/memory/export").status_code == 200 and mac.delete("/api/history").status_code == 200


# ============================================================================================== PS5 pairing attempts
def test_failed_pairing_attempts_are_throttled_and_shown_on_the_mac(home):
    from ananta.server.app import FAIL_LIMIT
    app = _app(lan=True, lan_info=LAN_INFO)
    mac = TestClient(app)
    guesser = TestClient(app, client=("192.168.1.66", 1), base_url="https://mac.local:8766")
    for _ in range(FAIL_LIMIT):
        assert guesser.get("/pair?token=guess", follow_redirects=False).status_code == 401
    path = mac.get("/api/status").json()["pair_url_path"]
    assert guesser.get(path, follow_redirects=False).status_code == 429     # even the real link, for a while
    assert mac.get("/api/status").json()["failed_pairing_attempts"] == FAIL_LIMIT
    # another device is not affected, and forged cookies count as failures too
    phone = TestClient(app, client=("192.168.1.30", 1), base_url="https://mac.local:8766")
    assert phone.get(path, follow_redirects=False).status_code == 303
    forger = TestClient(app, client=("192.168.1.67", 1), base_url="https://mac.local:8766")
    forger.cookies.set("ananta_token", "forged", domain="mac.local")
    for _ in range(FAIL_LIMIT):
        forger.get("/api/settings")
    assert forger.get("/api/settings").status_code == 429


def test_device_cookies_expire_when_unused_and_are_renewed_when_used(home):
    from ananta.server.app import DEVICE_COOKIE_AGE
    app, mac, phone = _lan(home)
    st = app.state.ananta
    dev = st.user.devices()[0]
    assert dev["last_used"] and DEVICE_COOKIE_AGE == 90 * 24 * 3600
    # used two days ago: renewed (cookie re-sent with a 90-day life, "last used" updated)
    st.user._q("UPDATE devices SET last_used=?", (time.time() - 2 * 86400,))
    r = phone.get("/api/settings")
    assert "Max-Age=7776000" in r.headers.get("set-cookie", "")
    assert time.time() - st.user.devices()[0]["last_used"] < 60
    assert "last_used" in mac.get("/api/devices").json()["devices"][0]
    # unused for more than 90 days: unpaired
    st.user._q("UPDATE devices SET last_used=?", (time.time() - 91 * 86400,))
    assert phone.get("/api/settings").status_code == 401 and st.user.devices() == []


# ============================================================================================== PS6 edits scrubbed
def test_edited_text_does_not_linger_in_the_database_files(home):
    from ananta.userdata import UserData
    u = UserData(home / "ps6.db")
    for i in range(3):                                   # some unrelated content around it
        c = u.create_conversation()["id"]
        u.add_message(c, "user", f"filler {i} " + "z " * 300)
    cid = u.create_conversation()["id"]
    j = u.save_journal("t", "CANARY-JOURNAL-1 " + "a" * 200)["id"]
    n = u.save_note("pid", "CANARY-NOTE-2 " + "b" * 200)["id"]
    u.set_case_file(cid, {"summary": "CANARY-CASE-3 " + "c" * 200})
    u.set_memory_state(cid, {"facts": [{"text": "CANARY-FACT-4 " + "d" * 200}]})
    u.rename_conversation(cid, "CANARY-TITLE-5")
    u.save_journal("t", "rewritten", j)
    u.save_note("pid", "rewritten", n)
    u.set_case_file(cid, {"summary": "corrected"})
    u.set_memory_state(cid, {"facts": []})
    u.rename_conversation(cid, "Conversation")
    blobs = b"".join(p.read_bytes() for p in home.glob("ps6.db*"))
    for canary in (b"CANARY-JOURNAL-1", b"CANARY-NOTE-2", b"CANARY-CASE-3", b"CANARY-FACT-4", b"CANARY-TITLE-5"):
        assert canary not in blobs, canary
    u.db.close()


def test_delete_dialog_says_remembered_items_stay():
    assert "stay in Memory" in (REPO / "web" / "assets" / "chat.js").read_text()


# ============================================================================================== PS7 sizes
def test_oversized_bodies_are_refused_before_parsing(home):
    from ananta.server.app import MAX_JSON_BODY
    c = TestClient(_app())
    cid = c.post("/api/conversations", json={}).json()["id"]
    big = json.dumps({"content": "x" * (MAX_JSON_BODY + 10)})
    r = c.post(f"/api/conversations/{cid}/messages", content=big, headers={"content-type": "application/json"})
    assert r.status_code == 413

    def chunks():
        for _ in range(3):
            yield b"a" * (MAX_JSON_BODY // 2)
    r = c.post("/api/journal", content=chunks(), headers={"content-type": "application/json"})
    assert r.status_code == 413
    assert c.post("/api/journal", json={"title": "t", "text": "fine"}).status_code == 200


def test_private_conversations_are_bounded(home):
    from ananta.server.app import MAX_PRIVATE, PRIVATE_IDLE
    c = TestClient(_app())
    st = c.app.state.ananta
    ids = [c.post("/api/conversations", json={"private": True}).json()["id"] for _ in range(MAX_PRIVATE + 5)]
    assert len(st.private) == MAX_PRIVATE and ids[-1] in st.private and ids[0] not in st.private
    st.private[ids[-1]]["touched"] = time.time() - PRIVATE_IDLE - 1
    c.post("/api/conversations", json={"private": True})
    assert ids[-1] not in st.private


def test_negative_limits_are_clamped():
    src = (REPO / "ananta" / "server" / "app.py").read_text()
    assert "max(1, min(limit, 300))" in src and "max(1, min(k, 100))" in src and "max(1, min(k, 30))" in src


# ============================================================================================== PS8 pinned downloads
def test_speech_models_are_downloaded_at_the_pinned_revision(home, monkeypatch):
    import sys
    import types

    from ananta.voice import stt
    calls = []

    def snapshot_download(repo_id, **kw):
        calls.append(kw)
        if kw.get("local_files_only"):
            raise FileNotFoundError
        return "/x"
    monkeypatch.setitem(sys.modules, "huggingface_hub", types.SimpleNamespace(snapshot_download=snapshot_download))
    monkeypatch.delenv("ANANTA_OFFLINE", raising=False)
    monkeypatch.delenv("HF_HUB_OFFLINE", raising=False)
    rev = stt.pinned_revision("Systran/faster-whisper-small")
    assert rev and re.fullmatch(r"[0-9a-f]{40}", rev)
    stt._hf_snapshot("Systran/faster-whisper-small")
    assert calls[-1].get("revision") == rev and not calls[-1].get("local_files_only")


# ============================================================================================== PS9 plain http
def test_plain_http_to_the_internet_is_refused_and_lan_http_is_disclosed(home):
    from ananta.config import external_disclosure
    from ananta.llm.client import LLM, ExternalNotAllowed, LLMConfig
    c = TestClient(_app())
    d = c.get("/api/external/disclosure", params={"provider": "openai", "host": "http://203.0.113.9:8080"}).json()
    r = c.put("/api/settings", json={"llm_provider": "openai", "llm_host": "http://203.0.113.9:8080",
                                     "external_consent": True, "external_disclosure": d["digest"],
                                     "external_confirmation": d["confirmation"]})
    assert r.status_code == 400 and "https" in r.json()["detail"]
    with pytest.raises(ExternalNotAllowed):
        LLM(LLMConfig(provider="openai", host="http://203.0.113.9:8080", external_consented=True))
    lan = external_disclosure("openai", "http://192.168.1.5:1234")
    assert any(i["title"] == "Not encrypted." for i in lan["items"])
    assert not any(i["title"] == "Not encrypted." for i in external_disclosure("openai", "https://x.example")["items"])
    assert not any(i["title"] == "Not encrypted." for i in external_disclosure("anthropic")["items"])
    d = c.get("/api/external/disclosure", params={"provider": "openai", "host": "http://192.168.1.5:1234"}).json()
    r = c.put("/api/settings", json={"llm_provider": "openai", "llm_host": "http://192.168.1.5:1234",
                                     "external_consent": True, "external_disclosure": d["digest"],
                                     "external_confirmation": d["confirmation"]})
    assert r.status_code == 200


# ============================================================================================== PS11 uninstall
def test_uninstaller_removes_the_install_log_with_the_data():
    src = (REPO / "Uninstall Ananta.command").read_text()
    block = src[src.index('if [ "$ans" = "DELETE" ]'):src.index("else", src.index('if [ "$ans" = "DELETE" ]'))]
    assert "Ananta-install.log" in block
