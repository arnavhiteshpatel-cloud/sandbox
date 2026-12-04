"""Runtime configuration: defaults, hardware-based model choice, and user overrides (stored in user.db settings)."""
from __future__ import annotations

import json
import os
import platform
import subprocess
from dataclasses import asdict, dataclass, field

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
    """Pick the primary LLM tier for this machine's RAM from config/model_tiers.json."""
    ram = ram if ram is not None else ram_gb()
    best = None
    for t in model_tiers().get("llm_tiers", []):
        if ram >= t.get("min_ram_gb", 0):
            best = t
    if not best:
        return {"ollama_tag": "qwen3:8b", "notes": "fallback"}
    out = dict(best["primary"])
    out["alternates"] = [a.get("ollama_tag") for a in best.get("alternates", []) if a.get("ollama_tag")]
    out["tier_min_ram_gb"] = best.get("min_ram_gb")
    return out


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

    def public(self) -> dict:
        d = asdict(self)
        d["external_api_key"] = "set" if self.external_api_key else ""
        d["effective_model"] = self.effective_model()
        return d
