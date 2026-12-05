"""Supply-chain checks (D13): downloaded models against pinned hashes, and the installed program against the record
the installer wrote.

  * Models. `config/model_pins.json` pins the Hugging Face revision and the SHA-256 of the files of every model
    Ananta downloads. `verify_models()` compares what is in ANANTA_HOME/models with it. Hashes of large files are
    remembered (by size and modification time) in ANANTA_HOME/models/.verified.json so that `ananta doctor` stays
    fast; `force=True` re-hashes everything.
  * Program. The installer runs `ananta verify-install --record` after copying the program, which stores the
    SHA-256 of every program file in <app>/.install-record.json. `check_install()` reports files changed, added
    or removed since then (an accidental edit, a half-finished copy, or tampering by something that could not also
    rewrite the record).

Neither check needs the network.
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

from .config import VERSION
from .paths import REPO_ROOT, ananta_home

PINS = REPO_ROOT / "config" / "model_pins.json"
INSTALL_RECORD = ".install-record.json"
# What counts as "the program": code, UI, configuration and curated knowledge — not the corpus (each edition carries
# its own metadata), not the Python environment, caches or git data.
PROGRAM_PARTS = ("ananta", "web", "config", "knowledge", "install", "pyproject.toml", "uv.lock",
                 "Install Ananta.command", "Uninstall Ananta.command")
_SKIP_DIRS = {"__pycache__", ".venv", ".git", ".pytest_cache", ".mypy_cache"}


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def model_pins() -> list[dict]:
    try:
        return json.loads(PINS.read_text(encoding="utf-8")).get("models", [])
    except (OSError, ValueError):
        return []


def _repo_dir(home: Path, pin: dict) -> Path:
    return home / pin["cache"] / ("models--" + pin["repo"].replace("/", "--"))


def _verify_local_dir(d: Path, pin: dict, memo: dict) -> dict:
    files = pin.get("files") or {}
    if not d.is_dir() or not any((d / rel).exists() for rel in files):
        return {"status": "not downloaded", "detail": ""}
    bad, missing = [], []
    for rel, want in files.items():
        f = d / rel
        if not f.exists():
            missing.append(rel)
            continue
        st = f.stat()
        key = f"{f.resolve()}|{st.st_size}|{int(st.st_mtime)}"
        got = memo.get(key) or sha256_file(f)
        memo[key] = got
        if got != want:
            bad.append(rel)
    if bad:
        return {"status": "modified", "detail": ", ".join(bad)}
    if missing:
        return {"status": "incomplete", "detail": ", ".join(missing)}
    return {"status": "ok", "detail": ""}


def verify_models(home: Path | None = None, force: bool = False) -> list[dict]:
    """One entry per pinned model: {repo, use, status, detail}. status: 'ok', 'not downloaded',
    'other revision' (downloaded, but not the pinned commit: files are still checked), 'modified' (a file's hash
    differs from the pin) or 'incomplete' (a pinned file is missing)."""
    home = home or ananta_home()
    memo_p = home / "models" / ".verified.json"
    try:
        memo = json.loads(memo_p.read_text()) if not force else {}
    except (OSError, ValueError):
        memo = {}
    out = []
    for pin in model_pins():
        entry = {"repo": pin["repo"], "use": pin.get("use", ""), "revision": pin["revision"]}
        if pin.get("local_dir"):
            # downloaded into a plain folder (hf_hub_download local_dir=…), e.g. the citation checker: no snapshots,
            # so the files themselves are the check
            out.append({**entry, **_verify_local_dir(home / pin["local_dir"], pin, memo)})
            continue
        rd = _repo_dir(home, pin)
        snaps = rd / "snapshots"
        if not snaps.is_dir() or not any(snaps.iterdir()):
            out.append({**entry, "status": "not downloaded", "detail": ""})
            continue
        snap = snaps / pin["revision"]
        status, detail = "ok", ""
        if not snap.is_dir():
            try:
                cur = (rd / "refs" / "main").read_text().strip()
            except OSError:
                cur = sorted(p.name for p in snaps.iterdir())[-1]
            snap = snaps / cur
            status, detail = "other revision", f"revision {cur[:12]}, pinned {pin['revision'][:12]}"
        bad, missing = [], []
        for rel, want in (pin.get("files") or {}).items():
            f = snap / rel
            if not f.exists():
                missing.append(rel)
                continue
            st = f.stat()
            key = f"{f.resolve()}|{st.st_size}|{int(st.st_mtime)}"
            got = memo.get(key) or sha256_file(f)
            memo[key] = got
            if got != want:
                bad.append(rel)
        if bad:
            status, detail = "modified", "hash differs: " + ", ".join(bad)
        elif missing and status == "ok":
            status, detail = "incomplete", "missing: " + ", ".join(missing)
        out.append({**entry, "status": status, "detail": detail})
    try:
        memo_p.parent.mkdir(parents=True, exist_ok=True)
        memo_p.write_text(json.dumps(memo))
    except OSError:
        pass
    return out


# ---------------------------------------------------------------------------------------------- installed program
def program_files(root: Path) -> dict[str, str]:
    files: dict[str, str] = {}
    for part in PROGRAM_PARTS:
        p = root / part
        if p.is_file():
            files[part] = sha256_file(p)
        elif p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.is_file() and not (_SKIP_DIRS & set(f.relative_to(root).parts)) and f.suffix != ".pyc":
                    files[f.relative_to(root).as_posix()] = sha256_file(f)
    return files


def write_install_record(root: Path | None = None) -> Path:
    root = root or REPO_ROOT
    rec = {"version": VERSION, "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%S"), "files": program_files(root)}
    p = root / INSTALL_RECORD
    p.write_text(json.dumps(rec, indent=0, sort_keys=True))
    return p


def check_install(root: Path | None = None) -> dict | None:
    """None when there is no install record (e.g. running from a development checkout)."""
    root = root or REPO_ROOT
    try:
        rec = json.loads((root / INSTALL_RECORD).read_text())
    except (OSError, ValueError):
        return None
    now = program_files(root)
    old = rec.get("files") or {}
    return {"version": rec.get("version"), "recorded_at": rec.get("recorded_at"),
            "changed": sorted(k for k in now if k in old and now[k] != old[k]),
            "added": sorted(k for k in now if k not in old),
            "removed": sorted(k for k in old if k not in now)}
