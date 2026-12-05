"""Runtime configuration: defaults, hardware-based model choice, and user overrides (stored in user.db settings)."""
from __future__ import annotations

import hashlib
import ipaddress
import json
import os
import platform
import subprocess
from dataclasses import asdict, dataclass, field
from urllib.parse import urlsplit

from .paths import REPO_ROOT

VERSION = "0.1.0"


def ram_gb() -> float:
    try:
        if platform.system() == "Darwin":
            out = subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True, timeout=5).stdout
            return int(out.strip()) / 2**30
        with open("/proc/meminfo") as fh:
            for line in fh:
                if line.startswith("MemTotal:"):
                    return int(line.split()[1]) / 2**20
    except Exception:
        pass
    return 16.0


def chip() -> str:
    try:
        if platform.system() == "Darwin":
            return subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True,
                                  timeout=5).stdout.strip()
    except Exception:
        pass
    return platform.processor() or platform.machine()


def model_tiers() -> dict:
    p = REPO_ROOT / "config" / "model_tiers.json"
    return json.loads(p.read_text()) if p.exists() else {"llm_tiers": []}


def recommended_llm(ram: float | None = None) -> dict:
    """The default LLM of this machine's RAM tier in config/model_tiers.json (logic in hardware.py, which also
    checks fit and applies the quality/balanced/fast profiles)."""
    from .hardware import recommended_llm as _rec
    return _rec(ram if ram is not None else ram_gb(), model_tiers())


# ------------------------------------------------------------------------------------------------ external model
# Settings that decide where conversations are sent. They may only be changed from this computer (never from a
# paired phone), and any destination other than the local Ollama on this computer needs the person's consent,
# recorded together with the exact disclosure they accepted (see `external_disclosure`).
EXTERNAL_SETTINGS = ("llm_provider", "llm_host", "external_api_key", "external_model", "external_consent")
LLM_PROVIDERS = ("ollama", "openai", "anthropic")
ANTHROPIC_HOST = "https://api.anthropic.com"


def url_host(url: str) -> str:
    """The host name of a URL, lower case, without brackets or a trailing dot ('' when there is none)."""
    try:
        return (urlsplit(str(url or "").strip()).hostname or "").rstrip(".").lower()
    except ValueError:
        return ""


def is_loopback_host(host: str) -> bool:
    """localhost / 127.0.0.0/8 / ::1 — this computer itself. Private-LAN addresses are NOT loopback."""
    h = str(host or "").strip().strip("[]").rstrip(".").lower()
    if h == "localhost":
        return True
    try:
        return ipaddress.ip_address(h).is_loopback
    except ValueError:
        return False


def is_loopback_url(url: str) -> bool:
    try:
        parts = urlsplit(str(url or "").strip())
    except ValueError:
        return False
    return parts.scheme in ("http", "https") and is_loopback_host(parts.hostname or "")


_PRIVATE_NAME_SUFFIXES = (".local", ".lan", ".home.arpa", ".internal", ".ts.net")
PRIVATE_NETS = tuple(ipaddress.ip_network(n) for n in (
    "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "100.64.0.0/10", "169.254.0.0/16", "fc00::/7", "fe80::/10"))


def is_private_host(host: str) -> bool:
    """A host on a private network: an RFC 1918 / Tailscale (100.64.0.0/10) / link-local / unique-local address,
    a .local/.lan/.home.arpa/.internal/.ts.net name, or a single-label name ("nas"). Loopback counts too."""
    h = str(host or "").strip().strip("[]").rstrip(".").lower()
    if not h:
        return False
    if is_loopback_host(h):
        return True
    try:
        a = ipaddress.ip_address(h)
    except ValueError:
        return "." not in h or h.endswith(_PRIVATE_NAME_SUFFIXES)
    return any(a.version == n.version and a in n for n in PRIVATE_NETS)


def unencrypted_remote(url: str) -> bool:
    """Plain http to another computer: what is sent crosses the network readable by anyone on the way."""
    try:
        parts = urlsplit(str(url or "").strip())
    except ValueError:
        return False
    return parts.scheme == "http" and not is_loopback_host(parts.hostname or "")


def http_allowed(url: str) -> bool:
    """An external model server must use https unless it is on this computer or on a private network (PS9)."""
    try:
        parts = urlsplit(str(url or "").strip())
    except ValueError:
        return False
    if parts.scheme == "https":
        return True
    return parts.scheme == "http" and is_private_host(parts.hostname or "")


def normalize_host_url(url: str) -> str:
    """scheme://host[:port] of an LLM server URL (lower case, no path or trailing slash)."""
    p = urlsplit(str(url or "").strip())
    netloc = (p.netloc or "").lower()
    return f"{p.scheme.lower()}://{netloc}" if p.scheme and netloc else str(url or "").strip().rstrip("/")


def external_destination(provider: str, host: str) -> dict | None:
    """Where inference would send the conversation, or None when it stays on this computer (local Ollama)."""
    provider = str(provider or "ollama")
    if provider == "ollama" and is_loopback_url(host):
        return None
    if provider == "anthropic":
        return {"provider": "anthropic", "host": ANTHROPIC_HOST}
    return {"provider": provider, "host": normalize_host_url(host)}


EXTERNAL_DISCLOSURE_VERSION = "2026-12-04"


def external_disclosure(provider: str = "anthropic", host: str = "") -> dict:
    """The disclosure shown before an external model is turned on. Consent is stored with its digest, so changing
    the destination or the wording asks for consent again."""
    dest = external_destination(provider, host) or {"provider": str(provider or "ollama"),
                                                     "host": normalize_host_url(host)}
    if dest["provider"] == "anthropic":
        to_whom = ("Anthropic (the Claude models), over the internet, using your own API key. Their data and "
                   "retention policies apply, not Ananta’s.")
    else:
        where = "on this computer" if is_loopback_url(dest["host"]) else "on another computer or over the internet"
        to_whom = (f"The language-model server at {dest['host']} ({where}). Whoever runs that server can read and "
                   "keep what is sent; Ananta’s privacy promises do not apply there.")
    items = [
        {"title": "What would be sent.",
         "text": "Each time you send a message: the conversation so far (recent exchanges word for word, "
                 "summaries of earlier ones and the facts you have shared in it), Ananta’s private summary of your situation, the scripture passages retrieved from your library, your "
                 "tradition if set, and your remembered items if memory is on."},
        {"title": "To whom.", "text": to_whom},
    ]
    if dest["provider"] != "anthropic" and unencrypted_remote(dest["host"]):
        items.append({"title": "Not encrypted.", "text": "This address uses plain http: what is sent crosses the "
                                                          "network unencrypted, readable by anyone on the way."})
    if dest["provider"] == "anthropic":
        items.append({"title": "Cost.", "text": "Anthropic bills your account for every reply; “Deeper reflection” "
                                                "uses several requests per reply."})
    items.append({"title": "Privacy.", "text": "Private sessions are sent too while this is on. Your library, "
                                               "journal, notes and bookmarks are never sent."})
    text = "\n".join([EXTERNAL_DISCLOSURE_VERSION, dest["provider"], dest["host"]] +
                     [f"{i['title']} {i['text']}" for i in items])
    return {"version": EXTERNAL_DISCLOSURE_VERSION, "provider": dest["provider"], "host": dest["host"],
            "items": items, "digest": hashlib.sha256(text.encode()).hexdigest()[:24]}


@dataclass
class Settings:
    # language model
    llm_provider: str = "ollama"                 # ollama | openai | anthropic (optional, consent-gated)
    llm_model: str = ""                          # empty = hardware recommendation
    llm_host: str = "http://127.0.0.1:11434"
    llm_num_ctx: int = 16384
    external_api_key: str = ""                   # only for the optional external provider
    external_model: str = ""                     # optional external provider model id (empty = app default)
    external_consent: bool = False               # user accepted the disclosure for external inference
    external_consent_record: dict = field(default_factory=dict)   # what was accepted: destination + disclosure
    depth: str = "standard"                      # standard | deep (adds a self-critique + revision pass)
    # retrieval
    embed_backend: str = "onnx"                  # onnx | ollama | openai | none
    embed_model: str = "intfloat/multilingual-e5-base"
    max_sources: int = 8
    # person
    region: str = ""                             # IN, US, UK, CA, AU — crisis resources
    tradition: str = ""                          # optional self-identified tradition
    memory_enabled: bool = False                 # persistent memory across conversations (opt-in)
    # voice
    stt_backend: str = "auto"
    stt_model: str = ""
    tts_backend: str = "auto"
    tts_voice: str = ""
    tts_speed: float = 1.0
    auto_speak: bool = False
    # network
    lan_enabled: bool = False                    # iPhone access over the home network (HTTPS + pairing)
    # ui
    theme: str = "auto"
    onboarded: bool = False
    extra: dict = field(default_factory=dict)

    @classmethod
    def load(cls, stored: dict) -> "Settings":
        s = cls()
        for k, v in stored.items():
            if hasattr(s, k):
                setattr(s, k, v)
        env_model = os.environ.get("ANANTA_LLM_MODEL")
        if env_model:
            s.llm_model = env_model
        return s

    def effective_model(self) -> str:
        if self.llm_model:
            return self.llm_model
        if self.llm_provider == "ollama":
            return recommended_llm().get("ollama_tag", "qwen3:8b")
        return ""

    def destination(self) -> dict | None:
        """Where replies are computed: None = the local Ollama on this computer."""
        return external_destination(self.llm_provider, self.llm_host)

    def consent_valid(self) -> bool:
        """True when nothing leaves this computer, or the person accepted the disclosure for exactly this
        destination (provider + host) and wording."""
        dest = self.destination()
        if dest is None:
            return True
        rec = self.external_consent_record if isinstance(self.external_consent_record, dict) else {}
        disc = external_disclosure(dest["provider"], dest["host"])
        return bool(self.external_consent and rec.get("provider") == dest["provider"]
                    and rec.get("host") == dest["host"] and rec.get("digest") == disc["digest"])

    def public(self) -> dict:
        d = asdict(self)
        d["external_api_key"] = "set" if self.external_api_key else ""
        d["effective_model"] = self.effective_model()
        # consent counts only for the destination and wording it was given for
        d["external_consent"] = bool(self.external_consent) and self.consent_valid()
        d["external_destination"] = self.destination()
        return d
