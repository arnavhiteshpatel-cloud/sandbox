"""Filesystem locations.

ANANTA_HOME holds everything that is not source code: downloaded raw sources, the normalized
corpus, the built database, models' local caches, and the user's private data.

Defaults:
  macOS : ~/Library/Application Support/Ananta
  other : ~/.local/share/ananta
Override with the ANANTA_HOME environment variable.
"""
from __future__ import annotations

import os
import platform
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def ananta_home() -> Path:
    env = os.environ.get("ANANTA_HOME")
    if env:
        p = Path(env).expanduser()
    elif platform.system() == "Darwin":
        p = Path.home() / "Library" / "Application Support" / "Ananta"
    else:
        p = Path.home() / ".local" / "share" / "ananta"
    p.mkdir(parents=True, exist_ok=True)
    return p


def raw_dir() -> Path:
    """Cache of downloaded source files (never edited)."""
    p = ananta_home() / "raw"
    p.mkdir(parents=True, exist_ok=True)
    return p


def corpus_dir() -> Path:
    """Normalized corpus: <edition_id>.jsonl.gz + <edition_id>.meta.json per edition."""
    p = ananta_home() / "corpus"
    p.mkdir(parents=True, exist_ok=True)
    return p


def library_db_path() -> Path:
    """Read-mostly scripture database (rebuilt by `ananta build`)."""
    return ananta_home() / "library.db"


def user_db_path() -> Path:
    """Private user data: conversations, memory, bookmarks, notes, journal. Never shipped anywhere."""
    p = ananta_home() / "user"
    p.mkdir(parents=True, exist_ok=True)
    return p / "user.db"


def vectors_dir() -> Path:
    p = ananta_home() / "vectors"
    p.mkdir(parents=True, exist_ok=True)
    return p


def logs_dir() -> Path:
    p = ananta_home() / "logs"
    p.mkdir(parents=True, exist_ok=True)
    return p
