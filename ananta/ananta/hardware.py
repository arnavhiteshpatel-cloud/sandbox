"""This computer's hardware, the model that fits it, and an on-Mac validation run.

Three parts:

1. **Detection** (`detect`): chip (`sysctl machdep.cpu.brand_string`), memory (`hw.memsize`), performance and
   efficiency cores (`hw.perflevel0/1.physicalcpu`), GPU cores (`system_profiler SPDisplaysDataType`), macOS
   version (`sw_vers`), free disk, and the running Ollama's version. The parsers are pure functions so they can be
   tested with recorded command output (illustrative fixtures in tests/test_hardware.py).
2. **Planning** (`plan`, `check_fit`): pick the tier in config/model_tiers.json for this RAM, resolve a profile
   (quality / balanced / fast) to a model, a context size (num_ctx) and a depth, and refuse a model whose estimated
   peak memory would not fit the GPU budget or the RAM, or whose download would not fit the disk.
3. **Validation** (`run_validation`): measures real load time, prompt-processing and generation speed, peak
   memory, time to first token of a standard guide turn, search latency and (if installed) speech latency, and
   writes a JSON and a Markdown report into ANANTA_HOME/reports. It talks only to loopback addresses (Ollama on
   127.0.0.1:11434 and Ananta on 127.0.0.1:8765) and sends nothing anywhere: `_local_url` refuses any other host.

Nothing in this module has been run on a Mac by the Ananta team (it was written and unit-tested in a Linux
container). All memory figures it prints are ESTIMATES until `ananta validate-hardware` measures them.
"""
from __future__ import annotations

import json
import os
import platform
import re
import shutil
import statistics
import subprocess
import threading
import time
from pathlib import Path
from typing import Callable

from .paths import REPO_ROOT, ananta_home

PROFILES = ("quality", "balanced", "fast")
MIN_MACOS = (14, 0)          # Ollama's macOS app requires macOS 14 Sonoma or newer (docs.ollama.com/macos)
GIB = 2 ** 30


# ================================================================================================= parsing (pure)
def parse_sysctl(text: str) -> dict:
    """`sysctl a b c` prints "name: value" lines (`sysctl -a` style); "name = value" is accepted too."""
    out = {}
    for line in (text or "").splitlines():
        m = re.match(r"^\s*([A-Za-z0-9_.]+)\s*[:=]\s*(.*?)\s*$", line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def parse_sw_vers(text: str) -> dict:
    out = {}
    for line in (text or "").splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return {"name": out.get("ProductName"), "version": out.get("ProductVersion"), "build": out.get("BuildVersion")}


def parse_displays(text: str) -> dict:
    """GPU name and core count from `system_profiler SPDisplaysDataType` (plain or `-json` output). On Apple Silicon
    the core count is "Total Number of Cores: 16" (text) or "sppci_cores": "16" (JSON); Intel GPUs have none."""
    text = text or ""
    try:
        data = json.loads(text)
    except ValueError:
        data = None
    if isinstance(data, dict):
        for gpu in data.get("SPDisplaysDataType") or []:
            cores = str(gpu.get("sppci_cores") or "").strip()
            name = gpu.get("sppci_model") or gpu.get("_name")
            if cores.isdigit() or name:
                return {"gpu_name": name, "gpu_cores": int(cores) if cores.isdigit() else None}
        return {"gpu_name": None, "gpu_cores": None}
    name = re.search(r"^\s*Chipset Model:\s*(.+?)\s*$", text, re.M)
    cores = re.search(r"^\s*Total Number of Cores:\s*(\d+)", text, re.M)
    return {"gpu_name": name.group(1) if name else None, "gpu_cores": int(cores.group(1)) if cores else None}


def parse_vm_stat(text: str) -> dict:
    """`vm_stat` page counts → GiB. "used" approximates Activity Monitor's Memory Used: app memory (anonymous pages
    minus purgeable) + wired + compressed (pages occupied by the compressor). An approximation, labelled as such."""
    text = text or ""
    ps = re.search(r"page size of (\d+) bytes", text)
    page = int(ps.group(1)) if ps else 16384
    pages = {}
    for line in text.splitlines():
        m = re.match(r'^\s*"?([A-Za-z][A-Za-z \-]*?)"?:\s+(\d+)\.?\s*$', line)
        if m:
            pages[m.group(1).strip().lower()] = int(m.group(2))

    def g(*names):
        for n in names:
            if n in pages:
                return pages[n] * page / GIB
        return None
    wired, compressed = g("pages wired down"), g("pages occupied by compressor")
    anon, purgeable = g("anonymous pages"), g("pages purgeable")
    used = None
    if wired is not None and anon is not None:
        used = (anon - (purgeable or 0)) + wired + (compressed or 0)
    return {"page_size": page, "free_gb": g("pages free"), "wired_gb": wired, "compressed_gb": compressed,
            "app_gb": None if anon is None else anon - (purgeable or 0), "used_gb_approx": used,
            "swapouts": pages.get("swapouts"), "pages": pages}


def parse_memory_pressure(text: str) -> dict:
    """`memory_pressure` (no arguments): total from "The system has N (… pages …)" and
    "System-wide memory free percentage: 63%"."""
    text = text or ""
    tot = re.search(r"The system has (\d+)", text)
    free = re.search(r"System-wide memory free percentage:\s*(\d+)%", text)
    return {"total_gb": int(tot.group(1)) / GIB if tot else None,
            "free_percent": int(free.group(1)) if free else None}


def parse_ps(text: str, match: str = "ollama") -> list[dict]:
    """`ps -axo pid=,rss=,command=` → processes whose command contains `match` (rss in KiB)."""
    out = []
    for line in (text or "").splitlines():
        m = re.match(r"^\s*(\d+)\s+(\d+)\s+(.*)$", line)
        if m and match.lower() in m.group(3).lower():
            out.append({"pid": int(m.group(1)), "rss_kb": int(m.group(2)), "command": m.group(3).strip()})
    return out


def parse_version(v: str | None) -> tuple:
    """'0.40.21' / 'v0.40.21-rc1' / 'ollama version is 0.40.21' → (0, 40, 21)."""
    m = re.search(r"(\d+(?:\.\d+)+)", str(v or ""))
    return tuple(int(x) for x in m.group(1).split(".")) if m else ()


def version_at_least(have: str | None, need: str) -> bool:
    h, n = parse_version(have), parse_version(need)
    if not h:
        return False
    width = max(len(h), len(n))
    return h + (0,) * (width - len(h)) >= n + (0,) * (width - len(n))


# ================================================================================================= detection
def _run(argv: list[str], timeout: float = 15) -> str:
    try:
        return subprocess.run(argv, capture_output=True, text=True, timeout=timeout).stdout
    except Exception:
        return ""


def ollama_url() -> str:
    return os.environ.get("OLLAMA_HOST_URL", "http://127.0.0.1:11434")


def _local_url(url: str) -> str:
    """Every request this module makes goes to this computer. Anything else is refused (not sent)."""
    from .config import is_loopback_url
    if not is_loopback_url(url):
        raise ValueError(f"refusing to contact a non-local address: {url}")
    return url


def ollama_version(url: str | None = None) -> str | None:
    import httpx
    try:
        r = httpx.get(_local_url((url or ollama_url()) + "/api/version"), timeout=3)
        return r.json().get("version") if r.status_code == 200 else None
    except Exception:
        return None


def detect(run: Callable[[list[str]], str] = _run, system: str | None = None, machine: str | None = None,
           disk_path: Path | None = None, ollama: Callable[[], str | None] | None = None) -> dict:
    """What this computer is. `run` returns a command's stdout ('' on failure); injected in tests."""
    system = system or platform.system()
    machine = machine or platform.machine()
    hw: dict = {"system": system, "arch": machine, "chip": None, "ram_gb": None, "cpu_cores": None,
                "perf_cores": None, "eff_cores": None, "gpu_name": None, "gpu_cores": None, "os_version": None,
                "apple_silicon": False, "free_disk_gb": None, "ollama_version": None}
    if system == "Darwin":
        sc = parse_sysctl(run(["sysctl", "hw.memsize", "machdep.cpu.brand_string", "hw.ncpu",
                               "hw.perflevel0.physicalcpu", "hw.perflevel1.physicalcpu", "hw.optional.arm64"]))

        def num(k):
            v = sc.get(k, "")
            return int(v) if v.isdigit() else None
        hw["chip"] = sc.get("machdep.cpu.brand_string") or None
        hw["ram_gb"] = round(num("hw.memsize") / GIB, 1) if num("hw.memsize") else None
        hw["cpu_cores"], hw["perf_cores"], hw["eff_cores"] = (num("hw.ncpu"), num("hw.perflevel0.physicalcpu"),
                                                             num("hw.perflevel1.physicalcpu"))
        # under Rosetta, uname says x86_64 but hw.optional.arm64 is 1
        hw["apple_silicon"] = machine == "arm64" or sc.get("hw.optional.arm64") == "1"
        hw.update(parse_displays(run(["system_profiler", "SPDisplaysDataType", "-json"], 60)))
        hw["os_version"] = parse_sw_vers(run(["sw_vers"])).get("version")
    else:
        from .config import chip, ram_gb
        hw["chip"], hw["ram_gb"] = chip(), round(ram_gb(), 1)
        hw["cpu_cores"] = os.cpu_count()
        hw["os_version"] = platform.release()
    try:
        hw["free_disk_gb"] = round(shutil.disk_usage(str(disk_path or Path.home())).free / 1e9, 1)
    except OSError:
        pass
    hw["ollama_version"] = (ollama or ollama_version)()
    return hw


# ================================================================================================= planning
def tiers_config(path: Path | None = None) -> dict:
    p = path or (REPO_ROOT / "config" / "model_tiers.json")
    return json.loads(p.read_text()) if p.exists() else {"llm_tiers": [], "models": {}}


def min_ollama_version(cfg: dict | None = None) -> str:
    cfg = cfg if cfg is not None else tiers_config()
    return str((cfg.get("runtime_default") or {}).get("min_version") or "0.40.21")


def gpu_budget_gb(ram: float, cfg: dict) -> float:
    for b in (cfg.get("memory_model") or {}).get("gpu_budget_fraction") or [{"max_ram_gb": None, "fraction": 0.71}]:
        if b.get("max_ram_gb") is None or ram <= b["max_ram_gb"] + 0.5:
            return round(ram * float(b["fraction"]), 2)
    return round(ram * 0.71, 2)


def tier_for(ram: float, cfg: dict) -> dict | None:
    best = None
    for t in cfg.get("llm_tiers") or []:
        if ram + 0.5 >= t.get("min_ram_gb", 0):      # 24 GB Macs report 24.0; a little slack for rounding
            best = t
    return best


def model_info(tag: str, cfg: dict) -> dict | None:
    m = (cfg.get("models") or {}).get(tag)
    return dict(m, ollama_tag=tag) if m else None


def estimate_peak_gb(tag: str, num_ctx: int, cfg: dict) -> float | None:
    """ESTIMATED peak memory (GiB) of the model server for this model at this context: weights + KV cache +
    runtime overhead (method: docs/phase2/research/MODELS.md §1.4). None when the model is not in the catalog."""
    m = model_info(tag, cfg)
    if not m or not m.get("download_gb"):
        return None
    mm = cfg.get("memory_model") or {}
    kvd = mm.get("kv_default") or {"kv_gb_per_1k_tokens_est": 0.06, "kv_fixed_gb_est": 0.2}
    per_1k = m.get("kv_gb_per_1k_tokens_est", kvd["kv_gb_per_1k_tokens_est"])
    fixed = m.get("kv_fixed_gb_est", kvd["kv_fixed_gb_est"])
    weights = float(m["download_gb"]) * 1e9 / GIB
    return round(weights + fixed + per_1k * num_ctx / 1000 + float(mm.get("runtime_overhead_gb", 0.8)), 2)


def check_fit(tag: str, num_ctx: int, hw: dict, cfg: dict, tier: dict | None = None,
              need_download: bool = True) -> dict:
    """Would this model, at this context, fit this computer? level: ok | tight | no | unknown.

    no:    estimated peak > GPU budget (Ollama would run part of it on the CPU, many times slower), or
           peak + Ananta's own memory > RAM (constant swapping), or an MLX-format model on an Intel Mac, or the
           download does not fit on the disk.
    tight: fits, but leaves less than memory_model.os_reserve_gb for macOS and other apps.
    """
    ram = float(hw.get("ram_gb") or 0)
    mm = cfg.get("memory_model") or {}
    tier = tier or tier_for(ram, cfg) or {}
    m = model_info(tag, cfg)
    res = {"tag": tag, "num_ctx": num_ctx, "level": "ok", "ok": True, "kind": None, "reason": "", "peak_gb_est": None,
           "gpu_budget_gb": None, "download_gb": m.get("download_gb") if m else None}
    if not m:
        res.update(level="unknown", reason=f"{tag} is not in config/model_tiers.json, so its memory use is unknown")
        return res
    if m.get("apple_silicon_only") and not hw.get("apple_silicon", True):
        res.update(level="no", ok=False, kind="format", reason=f"{tag} is an MLX-format model, which needs an Apple Silicon Mac")
        return res
    peak = estimate_peak_gb(tag, num_ctx, cfg)
    overhead = float(tier.get("app_overhead_gb_est", 3.0))
    res["peak_gb_est"] = peak
    if hw.get("apple_silicon", True) and hw.get("system", "Darwin") == "Darwin":
        budget = gpu_budget_gb(ram, cfg)
        res["gpu_budget_gb"] = budget
        if peak is not None and peak > budget:
            res.update(level="no", ok=False, kind="gpu", reason=(
                f"{tag} at {num_ctx // 1024}k context needs about {peak:.1f} GB of GPU memory (estimate), more than "
                f"the about {budget:.1f} GB macOS lets the GPU use on a {ram:.0f} GB Mac"))
            return res
    if peak is not None and peak + overhead > ram:
        res.update(level="no", ok=False, kind="ram", reason=(
            f"{tag} (about {peak:.1f} GB, estimate) plus Ananta itself (about {overhead:.1f} GB) is more than this "
            f"Mac's {ram:.0f} GB of memory"))
        return res
    free = hw.get("free_disk_gb")
    margin = float(mm.get("disk_margin_gb", 5))
    if need_download and free is not None and m.get("download_gb") and float(m["download_gb"]) + margin > free:
        res.update(level="no", ok=False, kind="disk", reason=(
            f"downloading {tag} needs about {float(m['download_gb']) + margin:.0f} GB of free disk space "
            f"({m['download_gb']} GB plus {margin:.0f} GB to spare); only {free:.0f} GB is free"))
        return res
    if peak is not None and peak + overhead > ram - float(mm.get("os_reserve_gb", 2.5)):
        res.update(level="tight", reason=(
            f"fits, but leaves little memory for other apps (about {peak:.1f} GB for the model + "
            f"{overhead:.1f} GB for Ananta on a {ram:.0f} GB Mac); close large apps while using Ananta"))
    return res


def _resolve(spec: str, tier: dict) -> str:
    if spec == "default":
        return tier.get("default_model", "")
    if spec == "fallback":
        return (tier.get("fallback_chain") or [tier.get("default_model", "")])[0]
    return spec


def plan(hw: dict, profile: str | None = None, cfg: dict | None = None, model: str | None = None,
         installed: list[str] | None = None) -> dict:
    """The model, context size and depth for this computer and profile, with the fallback chain that fits.

    Order tried: the profile's model, the tier default, then the tier's fallback_chain. Each is tried at the
    profile's num_ctx, then at smaller contexts down to 8192, and is skipped if it does not fit. A model already
    installed (`installed`) needs no download, so free disk space does not count against it. `model` forces one
    tag (it is still checked: `chosen` is None if it does not fit)."""
    cfg = cfg if cfg is not None else tiers_config()
    ram = float(hw.get("ram_gb") or 0)
    tier = tier_for(ram, cfg)
    out = {"tier": tier.get("name") if tier else None, "profile": None, "model": None, "num_ctx": None,
           "depth": "standard", "fit": None, "chain": [], "rejected": [], "warnings": []}
    if not tier:
        out["warnings"].append(f"No model tier for {ram:.0f} GB of memory; Ananta needs at least 8 GB.")
        return out
    prof_name = profile if profile in PROFILES else tier.get("default_profile", "balanced")
    prof = (tier.get("profiles") or {}).get(prof_name) or {"model": "default", "num_ctx": 16384, "depth": "standard"}
    out["profile"], out["depth"] = prof_name, prof.get("depth", "standard")
    want_ctx = int(prof.get("num_ctx", 16384))
    if model:
        cands = [model]
    else:
        cands = [_resolve(prof.get("model", "default"), tier), tier.get("default_model")] + \
            list(tier.get("fallback_chain") or [])
    seen = []
    for c in cands:
        if c and c not in seen:
            seen.append(c)
    have = set(installed or [])
    for tag in seen:
        ctx, fit = want_ctx, None
        while True:
            fit = check_fit(tag, ctx, hw, cfg, tier, need_download=tag not in have)
            if fit["level"] != "no" or ctx <= 8192 or fit["kind"] in ("disk", "format"):
                break
            ctx //= 2
        if fit["level"] == "no":
            out["rejected"].append({"tag": tag, "reason": fit["reason"]})
            continue
        out["chain"].append({"tag": tag, "num_ctx": ctx, "level": fit["level"], "peak_gb_est": fit["peak_gb_est"]})
    if out["chain"]:
        first = out["chain"][0]
        out["model"], out["num_ctx"] = first["tag"], first["num_ctx"]
        out["fit"] = check_fit(first["tag"], first["num_ctx"], hw, cfg, tier, need_download=first["tag"] not in have)
        if first["num_ctx"] < want_ctx:
            out["warnings"].append(f"Context reduced from {want_ctx} to {first['num_ctx']} tokens so that "
                                   f"{first['tag']} fits.")
        if out["fit"]["level"] == "tight":
            out["warnings"].append(out["fit"]["reason"])
    return out


def _apple_silicon() -> bool:
    return platform.system() == "Darwin" and platform.machine() == "arm64"


def recommended_llm(ram: float | None = None, cfg: dict | None = None, apple_silicon: bool | None = None) -> dict:
    """The tier default for this RAM, in the shape config.recommended_llm has always returned
    ({ollama_tag, alternates, tier_min_ram_gb, params, approx_ram_gb, …}). Without Apple Silicon, MLX-format tags
    are skipped in favour of the first GGUF entry of the fallback chain."""
    cfg = cfg if cfg is not None else tiers_config()
    if ram is None:
        from .config import ram_gb
        ram = ram_gb()
    tier = tier_for(ram, cfg)
    if not tier:
        return {"ollama_tag": "qwen3:8b", "notes": "fallback"}
    tag = tier.get("default_model", "")
    if not (_apple_silicon() if apple_silicon is None else apple_silicon):
        tag = next((t for t in [tag, *(tier.get("fallback_chain") or [])]
                    if not (model_info(t, cfg) or {}).get("apple_silicon_only")), tag)
    out = dict(model_info(tag, cfg) or {"ollama_tag": tag})
    out["alternates"] = [t for t in tier.get("fallback_chain") or [] if t != tag]
    out["tier_min_ram_gb"] = tier.get("min_ram_gb")
    out["tier"] = tier.get("name")
    for k in ("sources", "speed_reported", "peak_gb_reported", "quality_reported"):
        out.pop(k, None)
    return out


def profile_settings(p: dict) -> dict:
    """Settings (user.db) that apply a plan: model, context size, depth, and the profile name."""
    return {"llm_model": p["model"], "llm_num_ctx": int(p["num_ctx"]), "depth": p["depth"],
            "hw_profile": p["profile"]}


def preflight(hw: dict, cfg: dict | None = None, installed: list[str] | None = None, fresh: bool = True) -> dict:
    """Installer checks before anything large is downloaded. problems → stop; notes → print. `installed`: models
    Ollama already has (no download needed); `fresh`: the library and speech models are not installed yet."""
    cfg = cfg if cfg is not None else tiers_config()
    problems, notes = [], []
    if hw.get("system") == "Darwin":
        v = parse_version(hw.get("os_version"))
        if v and v < MIN_MACOS:
            problems.append(f"macOS {hw.get('os_version')} is too old: Ananta's AI runtime (Ollama) needs macOS 14 "
                            "Sonoma or newer. Update macOS in System Settings › General › Software Update.")
        if not hw.get("apple_silicon"):
            notes.append("This is an Intel Mac: Ollama runs on the CPU only, so replies will be very slow.")
    ram = float(hw.get("ram_gb") or 0)
    if ram and ram < 7.5:
        problems.append(f"This computer has {ram:.0f} GB of memory; Ananta needs at least 8 GB.")
    p = plan(hw, cfg=cfg, installed=installed)
    mm = cfg.get("memory_model") or {}
    extra = 6.0 if fresh else 1.0   # program, Python environment, library, search index, speech models (estimate)
    free = hw.get("free_disk_gb")
    if p["model"] is None:
        why = "; ".join(r["reason"] for r in p["rejected"]) or "no tier for this memory size"
        problems.append(f"No language model fits this Mac: {why}.")
    elif free is not None:
        dl = 0.0 if p["model"] in (installed or []) else float(model_info(p["model"], cfg).get("download_gb") or 0)
        need = dl + float(mm.get("disk_margin_gb", 5)) + extra
        if free < need:
            problems.append(f"Not enough free disk space: about {need:.0f} GB is needed ({p['model']} plus the "
                            f"library and speech models), {free:.0f} GB is free. Free up space and run the installer "
                            "again.")
    if p["model"]:
        notes += [f"{r['tag']} is not used: {r['reason']}." for r in p["rejected"]]
    return {"ok": not problems, "problems": problems, "notes": notes + p["warnings"], "plan": p}


# ================================================================================================= validation
STANDARD_TURN = (
    "I have been offered a job in another city that pays much better and is the kind of work I have wanted for "
    "years. My parents are getting older and my father's health has not been good this year. My brother lives "
    "abroad, so if I move, there will be no one nearby to help them. My mother says I should take the job and not "
    "worry, but I can hear that she is anxious. I keep going back and forth. Part of me feels that turning it down "
    "would be giving up on my own life; another part feels that leaving would be selfish. How should I think about "
    "my duty here, and what would you suggest I actually do this week?")
VOICE_SENTENCE = "Take a slow breath. We can think this through together, one step at a time."
_WORDS = ("garden river morning letter window journey market lantern bridge harvest mountain kitchen teacher "
          "village season festival evening library basket meadow painter workshop orchard harbour candle").split()


def synthetic_prompt(n_tokens: int, nonce: str) -> str:
    """Neutral filler text of roughly n_tokens tokens (about 1.3 tokens per word), starting with a nonce so that a
    prompt cache cannot make one run look faster than it is. No scripture, nothing personal."""
    words = max(16, int(n_tokens / 1.3))
    body = " ".join(_WORDS[(i * 7 + i // 5) % len(_WORDS)] for i in range(words))
    return f"[{nonce}] Notes follow. Reply with one short sentence saying what the notes are about.\n\n{body}\n"


class MemorySampler:
    """Samples memory every `interval` seconds in a background thread: total RSS of the Ollama processes
    (`ps`), system memory in use (`vm_stat`, approximate), and the lowest free percentage (`memory_pressure`)."""

    def __init__(self, run: Callable[[list[str]], str] = _run, interval: float = 0.5, match: str = "ollama"):
        self.run, self.interval, self.match = run, interval, match
        self.samples: list[dict] = []
        self._stop = threading.Event()
        self._t: threading.Thread | None = None

    def sample(self) -> dict:
        procs = parse_ps(self.run(["ps", "-axo", "pid=,rss=,command="]), self.match)
        vm = parse_vm_stat(self.run(["vm_stat"]))
        s = {"t": time.time(), "ollama_rss_gb": round(sum(p["rss_kb"] for p in procs) * 1024 / GIB, 2),
             "used_gb_approx": round(vm["used_gb_approx"], 2) if vm["used_gb_approx"] is not None else None,
             "swapouts": vm["swapouts"]}
        self.samples.append(s)
        return s

    def __enter__(self):
        self.sample()

        def loop():
            while not self._stop.wait(self.interval):
                self.sample()
        self._t = threading.Thread(target=loop, daemon=True)
        self._t.start()
        return self

    def __exit__(self, *exc):
        self._stop.set()
        if self._t:
            self._t.join(timeout=5)
        self.sample()

    def summary(self) -> dict:
        rss = [s["ollama_rss_gb"] for s in self.samples]
        used = [s["used_gb_approx"] for s in self.samples if s["used_gb_approx"] is not None]
        sw = [s["swapouts"] for s in self.samples if s["swapouts"] is not None]
        mp = parse_memory_pressure(self.run(["memory_pressure"]))
        return {"samples": len(self.samples), "peak_ollama_rss_gb": max(rss) if rss else None,
                "baseline_used_gb_approx": used[0] if used else None,
                "peak_used_gb_approx": max(used) if used else None,
                "swapouts_during_run": (sw[-1] - sw[0]) if len(sw) >= 2 else None,
                "memory_free_percent_at_end": mp["free_percent"]}


def _ns(v) -> float:
    return float(v or 0) / 1e9


def _rate(count, dur_ns) -> float | None:
    return round(count / _ns(dur_ns), 1) if count and dur_ns else None


def summarize_generate(res: dict) -> dict:
    """Timings from an Ollama /api/generate or /api/chat final response (durations are nanoseconds)."""
    return {"load_s": round(_ns(res.get("load_duration")), 2),
            "prompt_tokens": res.get("prompt_eval_count"), "prompt_s": round(_ns(res.get("prompt_eval_duration")), 2),
            "pp_tok_s": _rate(res.get("prompt_eval_count"), res.get("prompt_eval_duration")),
            "gen_tokens": res.get("eval_count"), "gen_s": round(_ns(res.get("eval_duration")), 2),
            "tg_tok_s": _rate(res.get("eval_count"), res.get("eval_duration")),
            "total_s": round(_ns(res.get("total_duration")), 2)}


def gpu_share(ps_json: dict, model: str) -> dict | None:
    """From Ollama /api/ps: how much of the loaded model is in GPU memory (1.0 = "100% GPU" in `ollama ps`)."""
    for m in (ps_json or {}).get("models") or []:
        if m.get("name") == model or m.get("model") == model:
            size, vram = m.get("size") or 0, m.get("size_vram") or 0
            return {"size_gb": round(size / GIB, 2), "size_vram_gb": round(vram / GIB, 2),
                    "gpu_fraction": round(vram / size, 3) if size else None,
                    "context_length": m.get("context_length")}
    return None


CASE_SCHEMA = {"type": "object", "properties": {"summary": {"type": "string"}, "need": {"type": "string"},
               "themes": {"type": "array", "items": {"type": "string"}}}, "required": ["summary", "need", "themes"]}


def bench_llm(model: str, num_ctx: int, sizes=(1000, 4000, 8000), url: str | None = None,
              http=None, progress: Callable[[str], None] = print) -> dict:
    """Cold load, then one generation per prompt size (each with a fresh nonce), then a JSON-schema call."""
    import httpx
    url = _local_url(url or ollama_url())
    http = http or httpx.Client(timeout=httpx.Timeout(1800, connect=5), follow_redirects=False)
    out: dict = {"model": model, "num_ctx": num_ctx, "runs": [], "errors": []}
    try:
        http.post(url + "/api/generate", json={"model": model, "keep_alive": 0})       # unload, for a cold load
        time.sleep(1.0)
        t0 = time.time()
        r = http.post(url + "/api/generate", json={"model": model, "prompt": "", "keep_alive": "10m",
                                                   "options": {"num_ctx": num_ctx}})
        r.raise_for_status()
        out["load_wall_s"] = round(time.time() - t0, 2)
        out["load_s"] = round(_ns(r.json().get("load_duration")), 2)
    except Exception as ex:
        out["errors"].append(f"load: {ex.__class__.__name__}: {ex}")
        return out
    for n in sizes:
        if n > num_ctx * 0.85:          # leave room: the word-based token estimate may be low
            continue
        progress(f"  prompt of about {n} tokens…")
        body = {"model": model, "prompt": synthetic_prompt(n, f"{time.time_ns()}"), "stream": False,
                "think": False, "keep_alive": "10m",
                "options": {"num_ctx": num_ctx, "num_predict": 128, "temperature": 0, "seed": 1}}
        try:
            t0 = time.time()
            r = http.post(url + "/api/generate", json=body)
            if r.status_code == 400 and "think" in r.text:
                body.pop("think")
                r = http.post(url + "/api/generate", json=body)
            r.raise_for_status()
            out["runs"].append({"target_tokens": n, "wall_s": round(time.time() - t0, 2),
                                **summarize_generate(r.json())})
        except Exception as ex:
            out["errors"].append(f"{n} tokens: {ex.__class__.__name__}: {ex}")
    try:
        ps = http.get(url + "/api/ps").json()
        out["gpu"] = gpu_share(ps, model)
    except Exception as ex:
        out["errors"].append(f"ps: {ex.__class__.__name__}")
    try:      # structured output, as the guide's UNDERSTAND step uses it
        body = {"model": model, "stream": False, "think": False, "format": CASE_SCHEMA, "keep_alive": "10m",
                "options": {"num_ctx": num_ctx, "num_predict": 300, "temperature": 0},
                "messages": [{"role": "user", "content": "Summarize as JSON: someone is unsure whether to move "
                                                         "abroad for work while their parents are ageing."}]}
        r = http.post(url + "/api/chat", json=body)
        if r.status_code == 400 and "think" in r.text:
            body.pop("think")
            r = http.post(url + "/api/chat", json=body)
        r.raise_for_status()
        data = json.loads(r.json()["message"]["content"])
        out["json_schema_ok"] = isinstance(data, dict) and all(k in data for k in CASE_SCHEMA["required"])
    except Exception as ex:
        out["json_schema_ok"] = False
        out["errors"].append(f"json: {ex.__class__.__name__}")
    return out


def iter_sse(lines):
    for line in lines:
        if line.startswith("data: "):
            try:
                yield json.loads(line[6:])
            except ValueError:
                continue


def bench_turn(base: str = "http://127.0.0.1:8765", http=None) -> dict:
    """One standard guide turn through the running app, in a private conversation (never written to disk)."""
    import httpx
    base = _local_url(base)
    from .owner import auth_headers          # the running app answers only its owner (PS1)
    http = http or httpx.Client(timeout=httpx.Timeout(1800, connect=5), follow_redirects=False,
                                headers=auth_headers())
    try:
        st = http.get(base + "/api/status").json()
    except Exception as ex:
        return {"skipped": f"Ananta is not running at {base} ({ex.__class__.__name__})"}
    if (st.get("llm") or {}).get("external"):
        return {"skipped": "an external model is turned on; the test turn is never sent off this Mac"}
    cid = http.post(base + "/api/conversations", json={"private": True}).json()["id"]
    t0 = time.time()
    first = final = None
    stages, err = {}, None
    with http.stream("POST", f"{base}/api/conversations/{cid}/messages",
                     json={"content": STANDARD_TURN, "depth": "standard"}) as r:
        if r.status_code != 200:
            return {"error": f"HTTP {r.status_code}"}
        for ev in iter_sse(r.iter_lines()):
            now = time.time() - t0
            typ = ev.get("type")
            stages.setdefault(typ, round(now, 2))
            if typ == "delta" and first is None:
                first = now
            elif typ == "final":
                final = ev
                stages["final"] = round(now, 2)
            elif typ == "error":
                err = "the guide reported an error"
    total = time.time() - t0
    res = {"model": (st.get("llm") or {}).get("model"), "ttft_s": round(first, 2) if first else None,
           "total_s": round(total, 2), "first_event_s": stages, "reply_words": len((final or {}).get("text", "").split()),
           "pipeline_timing": (final or {}).get("timing")}
    if err:
        res["error"] = err
    return res


def bench_search(repeats: int = 5) -> dict:
    """Word search and meaning search in this process (the same code the app uses), median and worst time."""
    out: dict = {}
    queries = ["how to act without anxiety about results", "duty to ageing parents", "uttishthata jagrata"]
    try:
        from .search.core import Library, Retriever
        lib = Library()
        t = []
        for _ in range(repeats):
            for q in queries:
                t0 = time.perf_counter()
                lib.search_passages(q, k=12)
                t.append(time.perf_counter() - t0)
        out["word_search_ms"] = {"median": round(statistics.median(t) * 1000, 1), "max": round(max(t) * 1000, 1)}
        from .search.embed import EmbedConfig, Embedder, VectorIndex
        t0 = time.perf_counter()
        emb = Embedder(EmbedConfig())
        r = Retriever(lib, emb, VectorIndex(emb.slug))
        if not r.dense_ready:
            out["meaning_search"] = "index not built (run: ananta embed)"
            return out
        r.search(queries[0], k=12, modes=("dense",))
        out["embedder_load_s"] = round(time.perf_counter() - t0, 2)
        te, ts = [], []
        for _ in range(repeats):
            for q in queries:
                t0 = time.perf_counter()
                emb.embed_query(q)
                te.append(time.perf_counter() - t0)
                t0 = time.perf_counter()
                r.search(q, k=12)
                ts.append(time.perf_counter() - t0)
        out["query_embedding_ms"] = {"median": round(statistics.median(te) * 1000, 1), "max": round(max(te) * 1000, 1)}
        out["hybrid_search_ms"] = {"median": round(statistics.median(ts) * 1000, 1), "max": round(max(ts) * 1000, 1)}
    except Exception as ex:
        out["error"] = f"{ex.__class__.__name__}: {str(ex)[:200]}"
    return out


def bench_voice(base: str = "http://127.0.0.1:8765", http=None) -> dict:
    """Speech synthesis of a fixed sentence, then recognition of that audio, through the running app."""
    import httpx
    base = _local_url(base)
    from .owner import auth_headers
    http = http or httpx.Client(timeout=httpx.Timeout(600, connect=5), follow_redirects=False,
                                headers=auth_headers())
    try:
        vs = http.get(base + "/api/voice/status").json()
    except Exception as ex:
        return {"skipped": f"Ananta is not running ({ex.__class__.__name__})"}
    out: dict = {"stt_available": bool((vs.get("stt") or {}).get("ok")),
                 "tts_available": bool((vs.get("tts") or {}).get("ok"))}
    if not out["tts_available"]:
        out["skipped"] = "speech synthesis is not installed (run: ananta voice-setup)"
        return out
    audio, mime = None, None
    for i in range(2):           # the first call includes loading the voice model
        t0 = time.time()
        r = http.post(base + "/api/tts", json={"text": VOICE_SENTENCE})
        if r.status_code != 200:
            out["tts_error"] = f"HTTP {r.status_code}"
            return out
        out["tts_first_s" if i == 0 else "tts_warm_s"] = round(time.time() - t0, 2)
        audio, mime = r.content, r.headers.get("content-type", "audio/wav")
    if out["stt_available"] and audio:
        for i in range(2):
            t0 = time.time()
            r = http.post(base + "/api/stt", files={"audio": ("speech", audio, mime)}, data={"language": "en"})
            out["stt_first_s" if i == 0 else "stt_warm_s"] = round(time.time() - t0, 2)
            if r.status_code == 200:
                text = str(r.json().get("text", "")).lower()
                want = set(re.findall(r"[a-z]+", VOICE_SENTENCE.lower()))
                got = set(re.findall(r"[a-z]+", text))
                out["stt_word_recall"] = round(len(want & got) / len(want), 2)
            else:
                out["stt_error"] = f"HTTP {r.status_code}"
                break
    return out


def _redact(obj, home: str):
    """No user name or folder paths in a report that the person may send to someone."""
    if isinstance(obj, dict):
        return {k: _redact(v, home) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_redact(v, home) for v in obj]
    if isinstance(obj, str) and home and home in obj:
        return obj.replace(home, "~")
    return obj


def build_report(hw: dict, plan_: dict, llm: dict | None, memory: dict | None, turn: dict | None,
                 search: dict | None, voice: dict | None, settings: dict | None = None,
                 started: float | None = None, home: str | None = None) -> dict:
    from .config import VERSION
    rep = {"report": "ananta-hardware-validation", "format": 1, "ananta_version": VERSION,
           "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
           "duration_s": round(time.time() - started, 1) if started else None,
           "privacy": "Contains hardware facts and timings only: no conversation text, no names, no addresses. "
                      "Nothing was sent anywhere; you decide whether to share this file.",
           "hardware": {k: hw.get(k) for k in ("chip", "arch", "apple_silicon", "ram_gb", "cpu_cores", "perf_cores",
                                               "eff_cores", "gpu_name", "gpu_cores", "os_version", "free_disk_gb",
                                               "ollama_version")},
           "settings": settings or {}, "plan": plan_, "llm": llm, "memory": memory, "guide_turn": turn,
           "search": search, "voice": voice}
    return _redact(rep, home if home is not None else str(Path.home()))


def _fmt(v, unit: str = "") -> str:
    if v is None or v == "":
        return "not measured"
    return f"{v}{unit}"


def render_markdown(rep: dict) -> str:
    hw, llm, mem = rep.get("hardware") or {}, rep.get("llm") or {}, rep.get("memory") or {}
    turn, search, voice = rep.get("guide_turn") or {}, rep.get("search") or {}, rep.get("voice") or {}
    p = rep.get("plan") or {}
    L = [f"# Ananta hardware report ({rep.get('created', '')[:10]})", "",
         "All numbers below were MEASURED on this Mac by `ananta validate-hardware`, except the lines marked "
         "*estimate*. " + rep.get("privacy", ""), "",
         "## This Mac", "",
         f"- Chip: {_fmt(hw.get('chip'))} ({_fmt(hw.get('perf_cores'))} performance + {_fmt(hw.get('eff_cores'))} "
         f"efficiency cores, {_fmt(hw.get('gpu_cores'))} GPU cores)",
         f"- Memory: {_fmt(hw.get('ram_gb'), ' GB')}; macOS {_fmt(hw.get('os_version'))}; free disk "
         f"{_fmt(hw.get('free_disk_gb'), ' GB')}",
         f"- Ollama: {_fmt(hw.get('ollama_version'))}",
         f"- Tier and profile: {_fmt(p.get('tier'))}, {_fmt(p.get('profile'))}; settings in use: "
         f"{_fmt((rep.get('settings') or {}).get('llm_model'))} at "
         f"{_fmt((rep.get('settings') or {}).get('llm_num_ctx'))} tokens",
         "", "## Language model", ""]
    if llm.get("model"):
        g = llm.get("gpu") or {}
        L += [f"- Model: `{llm['model']}` at num_ctx {llm.get('num_ctx')}",
              f"- Cold load: {_fmt(llm.get('load_s'), ' s')} (Ollama load_duration); "
              f"{_fmt(llm.get('load_wall_s'), ' s')} wall clock",
              f"- In GPU memory: {_fmt(g.get('size_vram_gb'), ' GB')} of {_fmt(g.get('size_gb'), ' GB')} "
              f"({'100% GPU' if g.get('gpu_fraction') == 1 else _fmt(g.get('gpu_fraction'))})",
              f"- JSON-schema output valid: {_fmt(llm.get('json_schema_ok'))}", "",
              "| Prompt tokens | Prompt processing (tok/s) | Generation (tok/s) | Prompt time (s) | Wall time (s) |",
              "|---|---|---|---|---|"]
        for r in llm.get("runs") or []:
            L.append(f"| {_fmt(r.get('prompt_tokens'))} | {_fmt(r.get('pp_tok_s'))} | {_fmt(r.get('tg_tok_s'))} | "
                     f"{_fmt(r.get('prompt_s'))} | {_fmt(r.get('wall_s'))} |")
        for e in llm.get("errors") or []:
            L.append(f"- Problem: {e}")
        if p.get("fit"):
            L.append(f"- *Estimate* before the run (config/model_tiers.json): peak about "
                     f"{_fmt(p['fit'].get('peak_gb_est'), ' GB')}, GPU budget about "
                     f"{_fmt(p['fit'].get('gpu_budget_gb'), ' GB')}")
    else:
        L.append(f"- Not measured: {llm.get('skipped', 'skipped')}")
    L += ["", "## Memory during the run", "",
          f"- Peak resident memory of Ollama's processes (`ps`): {_fmt(mem.get('peak_ollama_rss_gb'), ' GB')}",
          f"- System memory in use (`vm_stat`, approximate): {_fmt(mem.get('baseline_used_gb_approx'), ' GB')} "
          f"before, {_fmt(mem.get('peak_used_gb_approx'), ' GB')} at peak",
          f"- Pages swapped out during the run: {_fmt(mem.get('swapouts_during_run'))}; memory free at the end "
          f"(`memory_pressure`): {_fmt(mem.get('memory_free_percent_at_end'), '%')}",
          "", "## A standard guide turn", ""]
    if turn.get("skipped") or turn.get("error"):
        L.append(f"- Not measured: {turn.get('skipped') or turn.get('error')}")
    else:
        L += [f"- Time to first word of the reply: {_fmt(turn.get('ttft_s'), ' s')}",
              f"- Whole turn: {_fmt(turn.get('total_s'), ' s')} ({_fmt(turn.get('reply_words'))} words)"]
    L += ["", "## Search", ""]
    if search.get("error") or isinstance(search.get("meaning_search"), str):
        L.append(f"- {search.get('error') or search.get('meaning_search')}")
    for k, label in (("word_search_ms", "Word search"), ("query_embedding_ms", "Query embedding"),
                     ("hybrid_search_ms", "Hybrid search (words + meaning)")):
        if search.get(k):
            L.append(f"- {label}: median {search[k]['median']} ms, worst {search[k]['max']} ms")
    if search.get("embedder_load_s") is not None:
        L.append(f"- Loading the embedding model: {search['embedder_load_s']} s")
    L += ["", "## Voice", ""]
    if voice.get("skipped"):
        L.append(f"- Not measured: {voice['skipped']}")
    else:
        L += [f"- Speech synthesis of one sentence: {_fmt(voice.get('tts_first_s'), ' s')} first, "
              f"{_fmt(voice.get('tts_warm_s'), ' s')} warm",
              f"- Speech recognition of that audio: {_fmt(voice.get('stt_first_s'), ' s')} first, "
              f"{_fmt(voice.get('stt_warm_s'), ' s')} warm; words recognised: {_fmt(voice.get('stt_word_recall'))}"]
    L += ["", "To share: send this file (and the .json next to it). It was not sent anywhere by Ananta.", ""]
    return "\n".join(L)


def reports_dir() -> Path:
    p = ananta_home() / "reports"
    p.mkdir(parents=True, exist_ok=True)
    return p


def write_report(rep: dict, directory: Path | None = None) -> tuple[Path, Path]:
    d = directory or reports_dir()
    d.mkdir(parents=True, exist_ok=True)
    stem = "hardware-report-" + time.strftime("%Y%m%d-%H%M%S")
    j, m = d / f"{stem}.json", d / f"{stem}.md"
    j.write_text(json.dumps(rep, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    m.write_text(render_markdown(rep), encoding="utf-8")
    return j, m


def app_url() -> str:
    return os.environ.get("ANANTA_URL", "http://127.0.0.1:8765")


def run_validation(model: str | None = None, quick: bool = False, turn: bool = True, voice: bool = True,
                   out_dir: Path | None = None, progress: Callable[[str], None] = print,
                   run: Callable[[list[str]], str] = _run, system: str | None = None) -> tuple[dict, Path, Path]:
    """Measure this Mac. Talks only to Ollama and Ananta on 127.0.0.1; downloads nothing."""
    _local_url(ollama_url())
    _local_url(app_url())
    os.environ["HF_HUB_OFFLINE"] = "1"          # the search test must not fetch a model it does not have
    os.environ["ANANTA_OFFLINE"] = "1"
    started = time.time()
    from .config import Settings
    from .userdata import UserData
    s = Settings.load(UserData().get_settings())
    progress("Checking this Mac…")
    hw = detect(run=run, system=system)
    stored = UserData().get_settings().get("hw_profile")
    p = plan(hw, profile=stored)
    settings = {"llm_model": s.effective_model(), "llm_num_ctx": s.llm_num_ctx, "depth": s.depth,
                "hw_profile": stored, "external_model_on": s.destination() is not None}
    tag = model or settings["llm_model"]
    llm_res: dict = {"skipped": "Ollama is not running"} if not hw.get("ollama_version") else {}
    if not llm_res:
        # never measure a model that Ollama runs on ollama.com (PS3): the test prompts would leave this Mac
        from .llm.client import LLMError, is_cloud_model_name, ollama_remote_info
        try:
            remote = is_cloud_model_name(tag) or ollama_remote_info(ollama_url(), tag)["remote"]
        except LLMError:
            remote = False                   # not installed: bench_llm reports that itself
        if remote:
            llm_res = {"skipped": f"{tag} is an Ollama cloud model (runs on ollama.com, not on this Mac)"}
    sampler = MemorySampler(run=run)
    with sampler:
        if not llm_res:
            progress(f"Measuring the language model {tag} (load, prompt processing, generation)…")
            sizes = (1000, 4000) if quick else (1000, 4000, 8000, 16000)
            llm_res = bench_llm(tag, int(s.llm_num_ctx or 16384), sizes=sizes, progress=progress)
        turn_res = {"skipped": "not requested"}
        if turn:
            progress("Timing one standard guide turn (private: not saved)…")
            try:
                turn_res = bench_turn(app_url())
            except Exception as ex:
                turn_res = {"error": f"{ex.__class__.__name__}: {str(ex)[:200]}"}
    mem = sampler.summary()
    progress("Timing search…")
    search_res = bench_search(repeats=2 if quick else 5)
    voice_res = {"skipped": "not requested"}
    if voice:
        progress("Timing speech (if installed)…")
        try:
            voice_res = bench_voice(app_url())
        except Exception as ex:
            voice_res = {"error": f"{ex.__class__.__name__}: {str(ex)[:200]}"}
    rep = build_report(hw, p, llm_res, mem, turn_res, search_res, voice_res, settings, started)
    j, m = write_report(rep, out_dir)
    return rep, j, m
