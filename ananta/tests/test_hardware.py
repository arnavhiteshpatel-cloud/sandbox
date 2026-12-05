"""Hardware detection, model tiers and profiles, the installer's checks, and the hardware-validation report.

No Mac was available: the command outputs below are ILLUSTRATIVE FIXTURES written in the documented formats of
`sysctl` (man sysctl(8)), `sw_vers`, `system_profiler SPDisplaysDataType` (text and -json), `vm_stat`,
`memory_pressure` and `ps` on macOS, for a hypothetical 24 GB M4 Pro. They are not recordings from a real machine.
Ollama and Ananta are replaced by small fake HTTP servers on 127.0.0.1; every other network connection is blocked
in the validation and offline tests.

    PYTHONPATH=. python -m pytest -q tests/test_hardware.py
"""
from __future__ import annotations

import copy
import json
import os
import re
import socket
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from ananta import hardware as H

ROOT = Path(__file__).resolve().parent.parent

# ------------------------------------------------------------------------------------- illustrative fixtures
SYSCTL = """hw.memsize: 25769803776
machdep.cpu.brand_string: Apple M4 Pro
hw.ncpu: 14
hw.perflevel0.physicalcpu: 10
hw.perflevel1.physicalcpu: 4
hw.optional.arm64: 1
"""
SW_VERS = """ProductName:\t\tmacOS
ProductVersion:\t\t15.5
BuildVersion:\t\t24F74
"""
DISPLAYS_TEXT = """Graphics/Displays:

    Apple M4 Pro:

      Chipset Model: Apple M4 Pro
      Type: GPU
      Bus: Built-In
      Total Number of Cores: 16
      Vendor: Apple (0x106b)
      Metal Support: Metal 3
      Displays:
        Color LCD:
          Display Type: Built-in Liquid Retina XDR Display
          Resolution: 3024 x 1964 Retina
"""
DISPLAYS_JSON = json.dumps({"SPDisplaysDataType": [{
    "_name": "Apple M4 Pro", "sppci_bus": "spdisplays_builtin", "sppci_cores": "16", "sppci_device_type": "spdisplays_gpu",
    "sppci_model": "Apple M4 Pro", "spdisplays_mtlgpufamilysupport": "spdisplays_metal3",
    "spdisplays_ndrvs": [{"_name": "Color LCD"}]}]})
DISPLAYS_INTEL = """Graphics/Displays:

    Intel Iris Plus Graphics:

      Chipset Model: Intel Iris Plus Graphics
      Type: GPU
      Bus: Built-In
      VRAM (Dynamic, Max): 1536 MB
"""
VM_STAT = """Mach Virtual Memory Statistics: (page size of 16384 bytes)
Pages free:                                9500.
Pages active:                            520000.
Pages inactive:                          480000.
Pages speculative:                         6000.
Pages throttled:                              0.
Pages wired down:                        260000.
Pages purgeable:                          12000.
"Translation faults":                 812345678.
Pages copy-on-write:                   23456789.
Pages zero filled:                    345678901.
Pages reactivated:                       123456.
Pages purged:                             45678.
File-backed pages:                       310000.
Anonymous pages:                         690000.
Pages stored in compressor:              150000.
Pages occupied by compressor:             60000.
Decompressions:                          234567.
Compressions:                            345678.
Pageins:                                4567890.
Pageouts:                                 12345.
Swapins:                                      0.
Swapouts:                                     0.
"""
MEMORY_PRESSURE = """The system has 25769803776 (1572864 pages with a page size of 16384).

Stats:
Pages free: 9500
Pages purgeable: 12000
Pages purged: 45678

Swap I/O:
Swapins: 0
Swapouts: 0

Page Q counts:
Pages active: 520000
Pages inactive: 480000
Pages speculative: 6000
Pages throttled: 0
Pages wired down: 260000

Compressor Stats:
Pages used by compressor: 60000
Pages decompressed: 234567
Pages compressed: 345678

File I/O:
Pageins: 4567890
Pageouts: 12345

System-wide memory free percentage: 41%
"""
PS = """    1  14320 /sbin/launchd
  812  98304 /Users/example/Applications/Ollama.app/Contents/Resources/ollama serve
 1904 16252928 /Users/example/Applications/Ollama.app/Contents/Resources/ollama runner --model /Users/example/.ollama/models/blobs/sha256-abc --port 52101
 2001 512000 /Users/example/Library/Application Support/Ananta/app/.venv/bin/python -m ananta.cli serve --port 8765
"""
IFCONFIG = """lo0: flags=8049<UP,LOOPBACK,RUNNING,MULTICAST> mtu 16384
\tinet 127.0.0.1 netmask 0xff000000
en0: flags=8863<UP,BROADCAST,SMART,RUNNING,SIMPLEX,MULTICAST> mtu 1500
\tinet 192.168.1.20 netmask 0xffffff00 broadcast 192.168.1.255
utun4: flags=8051<UP,POINTOPOINT,RUNNING,MULTICAST> mtu 1280
\tinet 100.101.102.103 --> 100.101.102.103 netmask 0xffffffff
"""


def fake_run(outputs: dict):
    def run(argv, timeout=15):
        for key, out in outputs.items():
            if argv[: len(key)] == list(key):
                return out
        return ""
    return run


MAC_24 = {("sysctl",): SYSCTL, ("sw_vers",): SW_VERS, ("system_profiler",): DISPLAYS_JSON, ("vm_stat",): VM_STAT,
          ("memory_pressure",): MEMORY_PRESSURE, ("ps",): PS}


def mac(ram=24.0, disk=200.0, silicon=True, os_version="15.5"):
    return {"system": "Darwin", "arch": "arm64" if silicon else "x86_64", "apple_silicon": silicon, "ram_gb": ram,
            "free_disk_gb": disk, "os_version": os_version, "ollama_version": "0.40.21"}


@pytest.fixture
def cfg():
    return H.tiers_config()


@pytest.fixture
def home(tmp_path, monkeypatch):
    monkeypatch.setenv("ANANTA_HOME", str(tmp_path))
    monkeypatch.setenv("ANANTA_KEYCHAIN", "0")
    return tmp_path


# ------------------------------------------------------------------------------------- parsing
def test_sysctl_sw_vers_and_gpu_cores_are_parsed():
    sc = H.parse_sysctl(SYSCTL)
    assert sc["machdep.cpu.brand_string"] == "Apple M4 Pro" and sc["hw.memsize"] == "25769803776"
    assert H.parse_sysctl("hw.memsize = 17179869184")["hw.memsize"] == "17179869184"
    assert H.parse_sw_vers(SW_VERS) == {"name": "macOS", "version": "15.5", "build": "24F74"}
    assert H.parse_displays(DISPLAYS_TEXT) == {"gpu_name": "Apple M4 Pro", "gpu_cores": 16}
    assert H.parse_displays(DISPLAYS_JSON) == {"gpu_name": "Apple M4 Pro", "gpu_cores": 16}
    assert H.parse_displays(DISPLAYS_INTEL) == {"gpu_name": "Intel Iris Plus Graphics", "gpu_cores": None}
    assert H.parse_displays("") == {"gpu_name": None, "gpu_cores": None}


def test_vm_stat_memory_pressure_and_ps_are_parsed():
    vm = H.parse_vm_stat(VM_STAT)
    assert vm["page_size"] == 16384
    page = 16384 / 2 ** 30
    assert vm["wired_gb"] == pytest.approx(260000 * page)
    assert vm["compressed_gb"] == pytest.approx(60000 * page)
    # Activity Monitor's "Memory Used" ≈ app (anonymous − purgeable) + wired + compressed
    assert vm["used_gb_approx"] == pytest.approx((690000 - 12000 + 260000 + 60000) * page)
    assert vm["swapouts"] == 0 and vm["pages"]["translation faults"] == 812345678
    mp = H.parse_memory_pressure(MEMORY_PRESSURE)
    assert mp == {"total_gb": 24.0, "free_percent": 41}
    procs = H.parse_ps(PS)
    assert [p["pid"] for p in procs] == [812, 1904]
    assert sum(p["rss_kb"] for p in procs) == 98304 + 16252928
    assert H.parse_vm_stat("") ["used_gb_approx"] is None


def test_detect_on_a_mac_uses_sysctl_system_profiler_and_sw_vers(tmp_path):
    hw = H.detect(run=fake_run(MAC_24), system="Darwin", machine="arm64", disk_path=tmp_path,
                  ollama=lambda: "0.40.21")
    assert hw["chip"] == "Apple M4 Pro" and hw["ram_gb"] == 24.0
    assert (hw["cpu_cores"], hw["perf_cores"], hw["eff_cores"], hw["gpu_cores"]) == (14, 10, 4, 16)
    assert hw["os_version"] == "15.5" and hw["apple_silicon"] and hw["ollama_version"] == "0.40.21"
    assert hw["free_disk_gb"] > 0
    # Rosetta: uname says x86_64, but the chip is Apple Silicon
    assert H.detect(run=fake_run(MAC_24), system="Darwin", machine="x86_64", disk_path=tmp_path,
                    ollama=lambda: None)["apple_silicon"]


def test_ollama_version_comparison():
    assert H.version_at_least("0.40.21", "0.40.21")
    assert H.version_at_least("v0.41.0-rc1", "0.40.21")
    assert H.version_at_least("1.0", "0.40.21")
    assert not H.version_at_least("0.40.3", "0.40.21")       # numeric, not string, comparison
    assert not H.version_at_least("0.39.9", "0.40.21")
    assert not H.version_at_least(None, "0.40.21") and not H.version_at_least("", "0.40.21")


# ------------------------------------------------------------------------------------- tier table
def test_tier_table_matches_the_phase2_research(cfg):
    models = cfg["models"]
    by_name = {t["name"]: t for t in cfg["llm_tiers"]}
    for name, ctx in (("24-31 GB", 16384), ("32-47 GB", 32768)):
        t = by_name[name]
        assert t["default_model"] == "gemma4:26b-a4b-it-qat"
        assert t["profiles"]["balanced"] == {"model": "default", "num_ctx": ctx, "depth": "standard"}
        assert t["fallback_chain"][0] == "gemma4:12b-nvfp4"
    assert by_name["16-23 GB"]["default_model"] == "gemma4:12b-nvfp4"
    for t in cfg["llm_tiers"]:
        assert set(t["profiles"]) == set(H.PROFILES) and t["default_profile"] in H.PROFILES
        refs = [t["default_model"], *t["fallback_chain"]] + [p["model"] for p in t["profiles"].values()
                                                             if p["model"] not in ("default", "fallback")]
        assert all(r in models for r in refs), t["name"]
    # every entry, of every kind, says it has not been run on a Mac
    entries = list(models.values()) + [e for k in ("embedding", "reranker", "stt", "tts") for e in cfg[k]]
    assert entries and all(e.get("verified_on_mac") is False for e in entries)


def test_required_ollama_version_matches_the_installer(cfg):
    inst = (ROOT / "Install Ananta.command").read_text()
    pinned = re.search(r'OLLAMA_VERSION="v?([\d.]+)"', inst).group(1)
    assert H.min_ollama_version(cfg) == "0.40.21"
    assert H.version_at_least(pinned, H.min_ollama_version(cfg))


# ------------------------------------------------------------------------------------- planning and fit
def test_plan_per_ram_tier(cfg):
    p = H.plan(mac(24), cfg=cfg)
    assert (p["tier"], p["profile"], p["model"], p["num_ctx"], p["depth"]) == \
        ("24-31 GB", "balanced", "gemma4:26b-a4b-it-qat", 16384, "standard")
    assert p["fit"]["peak_gb_est"] < p["fit"]["gpu_budget_gb"] < 18
    q = H.plan(mac(24), "quality", cfg)
    assert (q["model"], q["num_ctx"], q["depth"]) == ("gemma4:26b-a4b-it-qat", 32768, "deep")
    assert H.plan(mac(36), cfg=cfg)["num_ctx"] == 32768 and H.plan(mac(32), cfg=cfg)["model"] == "gemma4:26b-a4b-it-qat"
    assert H.plan(mac(16), cfg=cfg)["model"] == "gemma4:12b-nvfp4"
    assert H.plan(mac(16), "fast", cfg)["model"] == "gemma4:e4b-it-qat"
    assert H.plan(mac(8), cfg=cfg)["model"] == "qwen3.5:4b-q4_K_M"
    # Intel Macs cannot run MLX-format tags: the GGUF build is chosen
    assert H.plan(mac(16, silicon=False), cfg=cfg)["model"] == "gemma4:12b-it-qat"
    assert not H.plan(mac(4), cfg=cfg)["model"]


def test_a_model_that_does_not_fit_is_refused_with_a_reason(cfg):
    fit = H.check_fit("gemma4:26b-a4b-it-qat", 16384, mac(16), cfg)
    assert fit["level"] == "no" and fit["kind"] == "gpu"
    assert "GPU memory" in fit["reason"] and "16 GB Mac" in fit["reason"]
    assert H.check_fit("gemma4:26b-a4b-it-qat", 16384, mac(24), cfg)["ok"]
    assert H.check_fit("gemma4:12b-nvfp4", 16384, mac(16, silicon=False), cfg)["kind"] == "format"
    low = H.check_fit("gemma4:26b-a4b-it-qat", 16384, mac(24, disk=12), cfg)
    assert low["kind"] == "disk" and "free disk" in low["reason"]
    # already downloaded: disk space does not matter
    assert H.check_fit("gemma4:26b-a4b-it-qat", 16384, mac(24, disk=12), cfg, need_download=False)["ok"]
    assert H.check_fit("some/unknown:tag", 8192, mac(24), cfg)["level"] == "unknown"
    # 24 GB, little disk: the 26B is skipped (with its reason) and the 12B is used
    p = H.plan(mac(24, disk=15), cfg=cfg)
    assert p["model"] == "gemma4:12b-nvfp4" and p["rejected"][0]["tag"] == "gemma4:26b-a4b-it-qat"


def test_the_default_model_is_one_field(cfg):
    """The integrator's benchmark may pick another default: changing `default_model` is enough."""
    c = copy.deepcopy(cfg)
    t = next(t for t in c["llm_tiers"] if t["name"] == "24-31 GB")
    t["default_model"] = "gemma4:12b-nvfp4"
    assert H.plan(mac(24), cfg=c)["model"] == "gemma4:12b-nvfp4"
    assert H.recommended_llm(24.0, c, apple_silicon=True)["ollama_tag"] == "gemma4:12b-nvfp4"
    assert H.recommended_llm(24.0, c, apple_silicon=False)["ollama_tag"] == "gemma4:12b-it-qat"   # GGUF build
    rec = H.recommended_llm(24.0, cfg)
    assert rec["ollama_tag"] == "gemma4:26b-a4b-it-qat" and rec["approx_ram_gb"] == 16
    assert rec["alternates"] == ["gemma4:12b-nvfp4", "gemma4:12b-it-qat"]


def test_config_recommendation_and_effective_model_use_the_tier_table(monkeypatch):
    from ananta import config
    monkeypatch.setattr(config, "ram_gb", lambda: 24.0)
    assert config.recommended_llm()["ollama_tag"] == "gemma4:26b-a4b-it-qat"
    assert config.recommended_llm(36.0)["tier"] == "32-47 GB"
    assert config.Settings().effective_model() == "gemma4:26b-a4b-it-qat"


def test_installer_preflight(cfg):
    assert H.preflight(mac(24), cfg)["ok"]
    old = H.preflight(mac(24, os_version="13.6"), cfg)
    assert not old["ok"] and "macOS 14" in old["problems"][0]
    assert not H.preflight(mac(6), cfg)["ok"]
    full = H.preflight(mac(24, disk=9), cfg)
    assert not full["ok"] and any("disk" in p for p in full["problems"])
    # the model is already there (a re-run): only a little space is needed
    assert H.preflight(mac(24, disk=9), cfg, installed=["gemma4:26b-a4b-it-qat"], fresh=False)["ok"]
    intel = H.preflight(mac(16, silicon=False), cfg)
    assert intel["ok"] and any("Intel" in n for n in intel["notes"])


# ------------------------------------------------------------------------------------- CLI: setup, profile, pull
class FakeOllama:
    def __init__(self, installed=(), pull_ok=True):
        self.installed, self.pull_ok, self.pulled = list(installed), pull_ok, []

    def patch(self, monkeypatch, hw):
        from ananta import cli
        monkeypatch.setattr(cli, "ollama_models", lambda: list(self.installed))
        monkeypatch.setattr(cli, "ollama_up", lambda: hw.get("ollama_version") is not None)
        monkeypatch.setattr(H, "detect", lambda **k: dict(hw) if "ollama" not in k else dict(hw, ollama_version=None))

        def pull(tag):
            self.pulled.append(tag)
            if self.pull_ok:
                self.installed.append(tag)
            return self.pull_ok
        monkeypatch.setattr(cli, "ollama_pull", pull)


def test_setup_downloads_the_fitting_model_and_saves_the_profile(home, monkeypatch):
    from ananta import cli
    from ananta.userdata import UserData
    fake = FakeOllama(installed=["gemma4:12b-nvfp4"])
    fake.patch(monkeypatch, mac(24))
    UserData().set_settings({"llm_model": "gemma4:12b-nvfp4"})       # chosen by an older version's setup
    r = cli.choose_model()
    assert fake.pulled == ["gemma4:26b-a4b-it-qat"] and r["model"] == "gemma4:26b-a4b-it-qat"
    s = UserData().get_settings()
    assert (s["llm_model"], s["llm_num_ctx"], s["hw_profile"], s["depth"]) == \
        ("gemma4:26b-a4b-it-qat", 16384, "balanced", "standard")
    # depth chosen later in Settings survives a re-run of setup
    UserData().set_settings({"depth": "deep"})
    cli.choose_model()
    assert UserData().get_settings()["depth"] == "deep"
    # an explicit profile sets everything
    cli.choose_model(profile="quality")
    s = UserData().get_settings()
    assert (s["llm_num_ctx"], s["depth"], s["hw_profile"]) == (32768, "deep", "quality")


def test_setup_falls_back_when_the_download_fails_and_keeps_a_personal_choice(home, monkeypatch, capsys):
    from ananta import cli
    from ananta.userdata import UserData
    fake = FakeOllama(installed=["gemma4:12b-nvfp4"], pull_ok=False)
    fake.patch(monkeypatch, mac(24))
    r = cli.choose_model()
    assert r["model"] == "gemma4:12b-nvfp4" and UserData().get_settings()["llm_model"] == "gemma4:12b-nvfp4"
    fake.installed.append("my-own-model:7b")
    UserData().set_settings({"llm_model": "my-own-model:7b"})
    fake.pulled.clear()
    cli.choose_model()
    assert UserData().get_settings()["llm_model"] == "my-own-model:7b" and fake.pulled == []
    assert "Keeping the model you chose" in capsys.readouterr().out


def test_nothing_is_pulled_that_does_not_fit_or_with_an_old_ollama(home, monkeypatch, capsys):
    from ananta import cli
    fake = FakeOllama()
    fake.patch(monkeypatch, mac(16))
    assert cli.choose_model(model="gemma4:26b-a4b-it-qat") is None and fake.pulled == []
    assert "GPU memory" in capsys.readouterr().out
    assert not cli.model_fits_or_explain("gemma4:26b-a4b-it-qat")
    assert "Not downloading gemma4:26b-a4b-it-qat" in capsys.readouterr().out
    with pytest.raises(SystemExit) as e:
        cli.main(["model", "pull", "gemma4:26b-a4b-it-qat"])
    assert e.value.code == 2 and fake.pulled == []
    old = FakeOllama()
    old.patch(monkeypatch, dict(mac(24), ollama_version="0.39.2"))
    assert cli.choose_model() is None and old.pulled == []
    assert "older than 0.40.21" in capsys.readouterr().out


def test_hardware_and_profile_commands(home, monkeypatch, capsys):
    from ananta import cli
    from ananta.userdata import UserData
    FakeOllama(installed=["gemma4:26b-a4b-it-qat"]).patch(monkeypatch, mac(36))
    cli.main(["hardware"])
    out = capsys.readouterr().out
    assert "32-47 GB" in out and "gemma4:26b-a4b-it-qat" in out and "estimate" in out
    cli.main(["hardware", "--json"])
    data = json.loads(capsys.readouterr().out)
    assert data["plans"]["balanced"]["num_ctx"] == 32768
    with pytest.raises(SystemExit) as e:
        cli.main(["hardware", "--preflight"])
    assert e.value.code == 0
    cli.main(["hardware", "--check-ollama"])
    cli.main(["profile", "fast", "--no-pull"])
    s = UserData().get_settings()
    assert (s["hw_profile"], s["llm_num_ctx"], s["depth"]) == ("fast", 16384, "standard")
    FakeOllama().patch(monkeypatch, dict(mac(24), ollama_version="0.40.3"))
    with pytest.raises(SystemExit) as e:
        cli.main(["hardware", "--check-ollama"])
    assert e.value.code == 3
    FakeOllama().patch(monkeypatch, dict(mac(24, os_version="13.6")))
    with pytest.raises(SystemExit) as e:
        cli.main(["hardware", "--preflight"])
    assert e.value.code == 2


# ------------------------------------------------------------------------------------- Tailscale (optional)
def test_tailscale_address_is_added_only_when_turned_on(home, monkeypatch):
    from ananta import cli
    assert cli.parse_tailscale_ips(IFCONFIG) == ["100.101.102.103"]
    monkeypatch.setattr(cli, "tailscale_ips", lambda: cli.parse_tailscale_ips(IFCONFIG))
    assert "100.101.102.103" not in cli.lan_names()[1]
    (cli.tls_dir() / cli.TAILSCALE_FLAG).write_text("on\n")
    assert "100.101.102.103" in cli.lan_names()[1]
    # the certificate authority then vouches for that one address, still not for the rest of the range
    from cryptography import x509
    ca_p, _, _ = cli.make_cert(force=True)
    ca = x509.load_pem_x509_certificate(ca_p.read_bytes())
    assert cli.ca_permits(ca, "100.101.102.103") and not cli.ca_permits(ca, "100.101.102.104")


# ------------------------------------------------------------------------------------- validation report
SCHEMA_DEFAULTS = {"string": "a short note", "integer": 0, "number": 0, "boolean": False, "null": None}


def from_schema(s):
    """A minimal value that satisfies a JSON schema (enough for a fake model)."""
    if not isinstance(s, dict):
        return "a short note"
    for k in ("anyOf", "oneOf"):
        if s.get(k):
            return from_schema(s[k][0])
    if "enum" in s:
        return "none" if "none" in s["enum"] else s["enum"][0]
    t = s.get("type")
    if isinstance(t, list):
        t = next((x for x in t if x != "null"), "string")
    if t == "object" or "properties" in s:
        return {k: from_schema(v) for k, v in (s.get("properties") or {}).items()}
    if t == "array":
        return [from_schema(s.get("items") or {}) for _ in range(int(s.get("minItems") or 0))]
    return SCHEMA_DEFAULTS.get(t, "a short note")


class _Handler(BaseHTTPRequestHandler):
    routes: dict = {}

    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else (body if isinstance(body, str) else json.dumps(body)).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n) if n else b""
        try:
            return json.loads(raw or b"{}")
        except ValueError:
            return {"_raw": raw}

    def do_GET(self):
        self.handle_any("GET", {})

    def do_POST(self):
        self.handle_any("POST", self._body())

    def handle_any(self, method, body):
        fn = self.routes.get((method, self.path.split("?")[0])) or self.routes.get((method, "*"))
        if not fn:
            return self._send(404, {"error": "not found"})
        fn(self, body)


def serve(routes: dict):
    h = type("H", (_Handler,), {"routes": routes})
    srv = ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


def fake_ollama_routes(calls: list):
    def generate(h, b):
        calls.append(("generate", b))
        if not b.get("prompt"):
            return h._send(200, {"model": b["model"], "done": True, "load_duration": 4_500_000_000})
        n = max(1, len(b["prompt"].split()) * 13 // 10)
        h._send(200, {"model": b["model"], "done": True, "response": "Notes about a village.",
                      "load_duration": 50_000_000, "prompt_eval_count": n, "prompt_eval_duration": n * 2_000_000,
                      "eval_count": 64, "eval_duration": 2_000_000_000, "total_duration": n * 2_000_000 + 2_100_000_000})

    def chat(h, b):
        calls.append(("chat", b))
        if b.get("format"):
            content = json.dumps(from_schema(b["format"]))
        else:
            content = "It may help to look at what each choice protects. Talk with your mother openly this week."
        if b.get("stream"):
            lines = [json.dumps({"message": {"role": "assistant", "content": w + " "}, "done": False})
                     for w in content.split()] + [json.dumps({"done": True, "eval_count": 20})]
            return h._send(200, "\n".join(lines) + "\n", "application/x-ndjson")
        h._send(200, {"message": {"role": "assistant", "content": content}, "done": True, "eval_count": 30,
                      "eval_duration": 1_000_000_000, "prompt_eval_count": 100, "prompt_eval_duration": 200_000_000})

    return {("GET", "/api/version"): lambda h, b: h._send(200, {"version": "0.40.21"}),
            ("GET", "/api/tags"): lambda h, b: h._send(200, {"models": [{"name": "gemma4:26b-a4b-it-qat"}]}),
            ("GET", "/api/ps"): lambda h, b: h._send(200, {"models": [{"name": "gemma4:26b-a4b-it-qat",
                                                                       "size": 17 * 2 ** 30, "size_vram": 17 * 2 ** 30,
                                                                       "context_length": 16384}]}),
            # where the model runs (a local model has no remote_host: see llm/client.py ollama_remote_info)
            ("POST", "/api/show"): lambda h, b: h._send(200, {"details": {"family": "gemma4"}}),
            ("POST", "/api/generate"): generate, ("POST", "/api/chat"): chat}


def fake_app_routes(calls: list):
    def message(h, b):
        calls.append(("turn", b))
        evs = [{"type": "sources", "items": []}, {"type": "delta", "text": "It may "}, {"type": "delta", "text": "help."},
               {"type": "final", "text": "It may help.", "timing": {"understand_s": 1.0}}, {"type": "done"}]
        h._send(200, "".join(f"data: {json.dumps(e)}\n\n" for e in evs), "text/event-stream")

    def stt(h, b):
        calls.append(("stt", b))
        h._send(200, {"text": "Take a slow breath. We can think this through together, one step at a time."})
    return {("GET", "/api/status"): lambda h, b: h._send(200, {"llm": {"model": "gemma4:26b-a4b-it-qat",
                                                                      "external": False}}),
            ("POST", "/api/conversations"): lambda h, b: h._send(200, {"id": "p_test", "private": True}),
            ("POST", "*"): lambda h, b: (message(h, b) if h.path.endswith("/messages") else
                                         stt(h, b) if h.path == "/api/stt" else
                                         h._send(200, b"RIFF....WAVEfmt ", "audio/wav") if h.path == "/api/tts" else
                                         h._send(404, {})),
            ("GET", "/api/voice/status"): lambda h, b: h._send(200, {"stt": {"ok": True}, "tts": {"ok": True}})}


@pytest.fixture
def no_network(monkeypatch):
    """Block every connection that is not to this computer, and record attempts."""
    attempts = []
    real = socket.socket.connect

    def guarded(self, address):
        host = address[0] if isinstance(address, tuple) else address
        if isinstance(host, str) and (host.startswith("127.") or host in ("localhost", "::1") or host.startswith("/")):
            return real(self, address)
        attempts.append(address)
        raise OSError(f"test: blocked connection to {address}")
    real_gai = socket.getaddrinfo

    def gai(host, *a, **k):
        if host not in (None, "localhost", "127.0.0.1", "::1") and not str(host).startswith("127."):
            attempts.append(("dns", host))
            raise socket.gaierror("test: DNS blocked")
        return real_gai(host, *a, **k)
    monkeypatch.setattr(socket.socket, "connect", guarded)
    monkeypatch.setattr(socket, "getaddrinfo", gai)
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY", "all_proxy"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("NO_PROXY", "*")
    return attempts


def test_validation_measures_and_writes_a_report_without_network(home, monkeypatch, no_network):
    ocalls, acalls = [], []
    o_srv, o_url = serve(fake_ollama_routes(ocalls))
    a_srv, a_url = serve(fake_app_routes(acalls))
    try:
        monkeypatch.setenv("OLLAMA_HOST_URL", o_url)
        monkeypatch.setenv("ANANTA_URL", a_url)
        monkeypatch.setattr(H, "bench_search", lambda repeats=5: {"word_search_ms": {"median": 3.0, "max": 5.0}})
        from ananta.userdata import UserData
        UserData().set_settings({"llm_model": "gemma4:26b-a4b-it-qat", "llm_num_ctx": 16384, "hw_profile": "balanced"})
        rep, j, m = H.run_validation(quick=True, out_dir=home / "reports", progress=lambda s: None,
                                     run=fake_run(MAC_24), system="Darwin")
    finally:
        o_srv.shutdown()
        a_srv.shutdown()
    assert not no_network, no_network                                    # nothing left this computer
    assert j.parent == home / "reports" and j.suffix == ".json" and m.suffix == ".md"
    data = json.loads(j.read_text())
    assert data["hardware"]["gpu_cores"] == 16 and data["hardware"]["ram_gb"] == 24.0
    llm = data["llm"]
    assert llm["load_s"] == 4.5 and llm["gpu"]["gpu_fraction"] == 1.0 and llm["json_schema_ok"] is True
    assert [r["target_tokens"] for r in llm["runs"]] == [1000, 4000]
    assert all(r["pp_tok_s"] == 500.0 and r["tg_tok_s"] == 32.0 for r in llm["runs"])
    # every prompt starts with a fresh nonce, so a prompt cache cannot flatter the numbers
    prompts = [b["prompt"] for k, b in ocalls if k == "generate" and b.get("prompt")]
    assert len(set(p.split("]")[0] for p in prompts)) == len(prompts)
    assert data["guide_turn"]["ttft_s"] is not None and data["guide_turn"]["reply_words"] == 3
    assert acalls[0][1]["content"] == H.STANDARD_TURN
    assert data["voice"]["stt_word_recall"] == 1.0 and data["voice"]["tts_warm_s"] is not None
    assert data["memory"]["peak_ollama_rss_gb"] == pytest.approx((98304 + 16252928) / 2 ** 20, abs=0.01)
    assert data["memory"]["memory_free_percent_at_end"] == 41
    md = m.read_text()
    assert "MEASURED" in md and "100% GPU" in md and re.search(r"\| \d+ \| 500\.0 \| 32\.0 \|", md)
    # no user name or home folder in what the person may send
    assert str(Path.home()) not in j.read_text() + md
    assert "nothing" in data["privacy"].lower()


def test_validation_never_contacts_another_host_and_skips_an_external_model(home, monkeypatch, no_network):
    with pytest.raises(ValueError):
        H.bench_turn("https://example.com")
    with pytest.raises(ValueError):
        H.bench_llm("x", 8192, url="http://192.168.1.5:11434")
    monkeypatch.setenv("OLLAMA_HOST_URL", "http://10.0.0.2:11434")
    with pytest.raises(ValueError):
        H.run_validation(out_dir=home, progress=lambda s: None, run=fake_run(MAC_24))
    assert not no_network
    calls = []
    routes = fake_app_routes(calls)
    routes[("GET", "/api/status")] = lambda h, b: h._send(200, {"llm": {"model": "claude", "external": True}})
    srv, url = serve(routes)
    try:
        r = H.bench_turn(url)
    finally:
        srv.shutdown()
    assert "external" in r["skipped"] and not [c for c in calls if c[0] == "turn"]


def test_report_redacts_the_home_folder():
    rep = H.build_report({"chip": "Apple M4 Pro"}, {}, {"errors": ["/Users/someone/x failed"]}, {}, {}, {}, {},
                         home="/Users/someone")
    assert "/Users/someone" not in json.dumps(rep) and "~/x failed" in json.dumps(rep)
    assert "not measured" in H.render_markdown(rep)


# ------------------------------------------------------------------------------------- offline use after install
def test_a_guide_turn_runs_with_the_network_blocked(tmp_path, monkeypatch, no_network):
    """After installation: library, search and a full guide turn (with a stand-in for the local Ollama on
    127.0.0.1) work with every non-loopback connection blocked."""
    data = Path(os.environ.get("ANANTA_HOME") or "/home/user/ananta-data")
    if not (data / "library.db").exists():
        pytest.skip("library.db not built")
    home = tmp_path / "home"
    home.mkdir()
    for name in ("library.db", "vectors", "models"):
        if (data / name).exists():
            (home / name).symlink_to(data / name)
    monkeypatch.setenv("ANANTA_HOME", str(home))
    monkeypatch.setenv("ANANTA_KEYCHAIN", "0")
    monkeypatch.setenv("HF_HUB_OFFLINE", "1")
    monkeypatch.setenv("ANANTA_OFFLINE", "1")
    calls = []
    srv, url = serve(fake_ollama_routes(calls))
    try:
        from fastapi.testclient import TestClient

        from ananta.server.app import create_app
        from ananta.userdata import UserData
        UserData().set_settings({"llm_host": url, "llm_model": "gemma4:26b-a4b-it-qat", "embed_backend": "none"})
        c = TestClient(create_app())
        cid = c.post("/api/conversations", json={"private": True}).json()["id"]
        r = c.post(f"/api/conversations/{cid}/messages", json={"content": H.STANDARD_TURN})
        events = [json.loads(line[6:]) for line in r.text.splitlines() if line.startswith("data: ")]
    finally:
        srv.shutdown()
    types = [e.get("type") for e in events]
    assert {"sources", "delta", "final"} <= set(types) and "error" not in types, types
    assert any(k == "chat" for k, _ in calls)
    assert not [a for a in no_network if a[0] != "dns" or "huggingface" in str(a)], no_network


def test_installer_scripts_parse():
    for f in ("Install Ananta.command", "Uninstall Ananta.command", "scripts/validate_mac.sh"):
        assert subprocess.run(["bash", "-n", str(ROOT / f)]).returncode == 0, f
    inst = (ROOT / "Install Ananta.command").read_text()
    assert "hardware --preflight" in inst and "hardware --check-ollama" in inst
    assert "validate_mac.sh" in inst
    val = (ROOT / "scripts" / "validate_mac.sh").read_text()
    assert "validate-hardware" in val and "sends nothing anywhere" in val
