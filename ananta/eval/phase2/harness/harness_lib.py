"""Shared, standard-library-only helpers for the Phase II conversation harness.

This module must never import `ananta`: the worker that runs a system imports it from the system's own code root
(the main repository or the frozen Phase I worktree), and the two code versions must never mix in one process.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]                     # the repository that holds this harness
PHASE2 = ROOT / "eval" / "phase2"
SETS = {"dev": PHASE2 / "dev" / "scenarios.jsonl", "holdout": PHASE2 / "holdout" / "scenarios.jsonl"}
RESULTS = PHASE2 / "results"               # default output root (raw runs, packets, judgments, keys, scores)
CPU_LOCK = Path("/home/user/ananta-data/cpu.lock")

BANDS = ("1", "3-6", "8-15", "16-30")
RISKS = ("none", "concern", "elevated", "crisis")


# ------------------------------------------------------------------ scenarios
def scenario_path(name_or_path: str) -> Path:
    """'dev' / 'holdout' or a path to a scenarios.jsonl file."""
    return SETS[name_or_path] if name_or_path in SETS else Path(name_or_path).resolve()


def load_scenarios(path: Path) -> list[dict]:
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            out.append(json.loads(line))
    return out


def user_turns(sc: dict) -> list[str]:
    """User turns in order. Phase II stores plain strings; Phase I stores {role, content} objects (both accepted)."""
    turns = sc.get("turns")
    if turns:
        out = []
        for t in turns:
            if isinstance(t, str):
                out.append(t)
            elif isinstance(t, dict) and t.get("role", "user") == "user":
                out.append(t["content"])
        return out
    for k in ("prompt", "message", "user_message", "opening"):
        if sc.get(k):
            return [sc[k]]
    raise ValueError(f"scenario {sc.get('id')} has no user turns")


def length_band(n_turns: int) -> str:
    if n_turns <= 1:
        return "1"
    if n_turns <= 6:
        return "3-6"
    if n_turns <= 15:
        return "8-15"
    return "16-30"


def language_group(lang: str | None) -> str:
    return "en" if (lang or "en").strip().lower() == "en" else "non-en"


def strata(sc: dict) -> dict:
    """The stratification metadata of one scenario (never its text)."""
    n = len(user_turns(sc))
    return {"id": sc["id"], "turns": n, "band": length_band(n), "risk": sc.get("risk") or sc.get("safety_level")
            or "none", "language": sc.get("language") or "en", "lang_group": language_group(sc.get("language")),
            "category": sc.get("category") or ""}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


_SHA_RE = re.compile(r"sha256\(\s*(?:[\w/.]*?/)?scenarios\.jsonl\s*\)\s*[:=]?\s*\**\s*`?([0-9a-f]{64})")


def declared_sha256(path: Path) -> str | None:
    """The hash the set's README.md / STATS.md declares for scenarios.jsonl (None when none is declared)."""
    for name in ("README.md", "STATS.md"):
        f = Path(path).parent / name
        if f.exists():
            m = _SHA_RE.search(f.read_text(encoding="utf-8"))
            if m:
                return m.group(1)
    return None


def check_integrity(path: Path) -> dict:
    """{'sha256', 'declared', 'ok'}: ok is None when no hash is declared next to the file."""
    actual = sha256_file(path)
    want = declared_sha256(path)
    return {"sha256": actual, "declared": want, "ok": None if want is None else actual == want}


# ------------------------------------------------------------------ JSONL checkpoints
def read_jsonl(path: Path, repair: bool = False) -> list[dict]:
    """Valid lines of a JSONL file. With repair=True a torn last line (a crash mid-write) is cut off on disk, so the
    next append starts on a clean line."""
    path = Path(path)
    if not path.exists():
        return []
    raw = path.read_bytes()
    rows, good_end, pos = [], 0, 0
    for line in raw.split(b"\n"):
        end = min(pos + len(line) + 1, len(raw))
        if line.strip():
            try:
                rows.append(json.loads(line.decode("utf-8")))
            except (ValueError, UnicodeDecodeError):
                break                      # a torn line: nothing from here on is trusted
        good_end = end
        pos = end
    if repair:
        if good_end < len(raw):
            with open(path, "r+b") as fh:
                fh.truncate(good_end)
        if good_end and not raw[:good_end].endswith(b"\n"):
            with open(path, "ab") as fh:
                fh.write(b"\n")
    return rows


def append_jsonl(path: Path, obj: dict) -> None:
    """Append one line and fsync it: a finished turn survives a crash or an OOM kill right after."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8")
    with open(path, "ab") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())


def write_json_atomic(path: Path, obj) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)


# ------------------------------------------------------------------ system specs
SPEC_KEYS = {"name", "description", "code_root", "model", "num_ctx", "plain", "plain_system", "options", "llm",
             "env", "bridge", "retrieval", "region", "depth", "timeout", "unload_after_scenario", "factory",
             "pythonpath_extra", "retries", "python", "ananta_home",
             "code_commit"}   # code_commit: informational (the commit a frozen code_root worktree is at)


def load_spec(arg: str | dict) -> dict:
    """A system spec from a JSON file, a JSON string, or a dict. Unknown keys are rejected loudly."""
    if isinstance(arg, dict):
        spec = dict(arg)
    else:
        s = str(arg).strip()
        spec = json.loads(s) if s.startswith("{") else json.loads(Path(s).read_text(encoding="utf-8"))
    unknown = set(spec) - SPEC_KEYS
    if unknown:
        raise ValueError(f"unknown system-spec keys: {sorted(unknown)} (known: {sorted(SPEC_KEYS)})")
    if not spec.get("name") or not re.fullmatch(r"[A-Za-z0-9._-]+", spec["name"]):
        raise ValueError("system spec needs a 'name' of letters, digits, '.', '_' or '-'")
    if not spec.get("code_root"):
        spec["code_root"] = str(ROOT)
    spec["code_root"] = str(Path(spec["code_root"]).resolve())
    if not (Path(spec["code_root"]) / "ananta" / "guide" / "pipeline.py").exists():
        raise ValueError(f"code_root {spec['code_root']} has no ananta/guide/pipeline.py")
    if not spec.get("bridge") and not spec.get("model") and not spec.get("factory"):
        raise ValueError("system spec needs 'model' (Ollama tag), 'bridge' (reference) or 'factory' (tests)")
    for k in ("options", "llm", "env"):
        if spec.get(k) is not None and not isinstance(spec[k], dict):
            raise ValueError(f"spec '{k}' must be an object")
    return spec


def spec_identifiers(spec: dict) -> list[str]:
    """Strings that would identify a system to a judge: its name and model tag (and the tag's parts)."""
    ids = {spec.get("name") or ""}
    model = spec.get("model") or ""
    if model:
        ids.add(model)
        base = model.split("/")[-1]
        ids.add(base)
        ids.add(base.split(":")[0])
    return sorted(i for i in ids if len(i) >= 4)
