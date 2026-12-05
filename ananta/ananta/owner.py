"""The Mac owner's sign-in for the local server (audit PS1).

Before, every connection from 127.0.0.1 was trusted as the owner, so any process or any other login account on the
Mac could export or erase every conversation, or point Ananta at its own server. Now:

* A random secret is kept in `<data folder>/owner-secret`, readable only by the owner's account (0600 in a 0700
  folder). Whoever can read it is the owner; another login account cannot.
* `ananta open` (and the Ananta app in Applications, which runs it) signs a one-time launch link with the secret,
  valid for two minutes, and opens it in the browser. The server swaps the link for a session cookie (HttpOnly,
  SameSite=Strict, 30 days, renewed while in use) that every `/api` request on this computer must carry.
* Command-line tools on this Mac send the secret in an `Authorization: Bearer` header (never on a command line).

Tokens are `<kind>.<expiry>.<nonce>.<HMAC-SHA256(secret, kind|expiry|nonce)>`: nothing has to be stored to check a
session, so a restart of the server (turning iPhone access on or off, launchd) does not sign the person out.
Deleting the secret file signs out every browser.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import os
import secrets
import time
from pathlib import Path

from .paths import ananta_home

SECRET_FILE = "owner-secret"
COOKIE = "ananta_owner"
LAUNCH_TTL = 120                       # a launch link works once, within two minutes
SESSION_TTL = 30 * 24 * 3600           # a browser stays signed in for 30 days after its last use
SESSION_RENEW = 15 * 24 * 3600         # ... renewed when less than this is left
_MIN_SECRET = 32


def secret_path() -> Path:
    return ananta_home() / SECRET_FILE


def _read(p: Path) -> str | None:
    try:
        v = p.read_text(encoding="ascii").strip()
    except (OSError, UnicodeDecodeError):
        return None
    return v if len(v) >= _MIN_SECRET else None


def load_secret(create: bool = True) -> str | None:
    """The owner secret; created (0600, never readable by anyone else, not even for a moment) when missing."""
    p = secret_path()
    for _ in range(20):
        v = _read(p)
        if v:
            try:
                if p.stat().st_mode & 0o077:
                    p.chmod(0o600)
            except OSError:
                pass
            return v
        if not create:
            return None
        if p.exists():
            # being written by another process (the server and the CLI may start together), or damaged
            try:
                age = time.time() - p.stat().st_mtime
            except OSError:
                age = 0
            if age < 5:
                time.sleep(0.05)
                continue
            p.unlink(missing_ok=True)
        try:
            fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            continue
        with os.fdopen(fd, "w", encoding="ascii") as fh:
            fh.write(secrets.token_urlsafe(32) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
    v = _read(p)
    if v is None:
        raise RuntimeError(f"Could not read or create {p}")
    return v


def _sig(secret: str, kind: str, exp: int, nonce: str) -> str:
    mac = hmac.new(secret.encode(), f"ananta-owner|{kind}|{exp}|{nonce}".encode(), hashlib.sha256).digest()
    return base64.urlsafe_b64encode(mac).decode().rstrip("=")


def make_token(kind: str, ttl: int, secret: str | None = None, now: float | None = None) -> str:
    secret = secret or load_secret()
    exp = int((now if now is not None else time.time()) + ttl)
    nonce = secrets.token_urlsafe(12)
    return f"{kind}.{exp}.{nonce}.{_sig(secret, kind, exp, nonce)}"


def check_token(token: str | None, kind: str, secret: str, now: float | None = None) -> tuple[int, str] | None:
    """(expiry, nonce) of a valid, unexpired token of this kind; None otherwise."""
    try:
        k, exp_s, nonce, sig = str(token or "").split(".")
        exp = int(exp_s)
    except ValueError:
        return None
    if k != kind or not nonce or len(token) > 200:
        return None
    if not hmac.compare_digest(sig.encode(), _sig(secret, kind, exp, nonce).encode()):
        return None
    if exp <= (now if now is not None else time.time()):
        return None
    return exp, nonce


def check_bearer(header: str | None, secret: str) -> bool:
    if not header or not header.lower().startswith("bearer "):
        return False
    return hmac.compare_digest(header[7:].strip().encode(), secret.encode())


def launch_url(port: int = 8765) -> str:
    """A one-time link that signs this browser in (`ananta open`)."""
    return f"http://127.0.0.1:{int(port)}/open?t={make_token('launch', LAUNCH_TTL)}"


def auth_headers() -> dict:
    """For command-line tools that call the running server on this Mac."""
    s = load_secret(create=False)
    return {"Authorization": f"Bearer {s}"} if s else {}
