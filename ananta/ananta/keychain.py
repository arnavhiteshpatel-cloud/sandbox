"""Secrets in the macOS Keychain (the optional external model's API key), with a file fallback elsewhere.

On macOS the key is kept in the login keychain as a generic password (service `org.ananta.external-api-key`), via
Apple's `security` command-line tool, so it is not in user.db and not in exports or backups of the data folder.
The key is never put on a command line (where other processes could see it in `ps`): it is written to
`security -i`, which reads its commands from standard input.

Everywhere else (Linux, tests, or when the `security` tool fails), `available()` is False and callers keep the
secret in user.db, which is created with owner-only permissions (0600).

UNTESTED ON macOS: this module was written and unit-tested (with a fake `security`) in a Linux container. Set
ANANTA_KEYCHAIN=0 to turn it off.
"""
from __future__ import annotations

import os
import platform
import re
import shutil
import subprocess

SERVICE = "org.ananta.external-api-key"
ACCOUNT = "ananta"
SECURITY = "/usr/bin/security"
# What an API key looks like. Anything else (quotes, spaces, newlines) is refused rather than passed to `security -i`,
# whose command line is parsed like a shell's.
_KEY_RE = re.compile(r"^[A-Za-z0-9._~+/=:-]{1,512}$")


class KeychainError(RuntimeError):
    pass


def _security() -> str | None:
    if os.environ.get("ANANTA_KEYCHAIN", "").strip().lower() in ("0", "false", "no", "off"):
        return None
    if platform.system() != "Darwin":
        return None
    return SECURITY if os.path.exists(SECURITY) else shutil.which("security")


def available() -> bool:
    return _security() is not None


def valid_secret(value: str) -> bool:
    return bool(_KEY_RE.match(value or ""))


def get(service: str = SERVICE, account: str = ACCOUNT) -> str | None:
    """The stored secret, or None (not stored, or no keychain)."""
    tool = _security()
    if not tool:
        return None
    try:
        r = subprocess.run([tool, "find-generic-password", "-a", account, "-s", service, "-w"],
                           capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0:
        return None
    return r.stdout.rstrip("\n") or None


def set(value: str, service: str = SERVICE, account: str = ACCOUNT) -> None:  # noqa: A001 - mirrors get/delete
    """Store (or replace) the secret. Raises KeychainError when it could not be stored."""
    tool = _security()
    if not tool:
        raise KeychainError("no keychain on this computer")
    if not valid_secret(value):
        raise KeychainError("this does not look like an API key")
    cmd = f'add-generic-password -U -a "{account}" -s "{service}" -l "Ananta external model API key" -w "{value}"\n'
    try:
        r = subprocess.run([tool, "-i"], input=cmd, capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.SubprocessError) as ex:
        raise KeychainError(f"security failed: {ex.__class__.__name__}") from None
    # `security -i` returns 0 even when a command inside fails; read it back to be sure
    if r.returncode != 0 or get(service, account) != value:
        raise KeychainError("the key could not be stored in the keychain")


def delete(service: str = SERVICE, account: str = ACCOUNT) -> bool:
    tool = _security()
    if not tool:
        return False
    try:
        r = subprocess.run([tool, "delete-generic-password", "-a", account, "-s", service],
                           capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.SubprocessError):
        return False
    return r.returncode == 0
