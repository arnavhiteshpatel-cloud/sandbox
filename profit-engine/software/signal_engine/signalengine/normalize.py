"""Name / address normalisation used for de-duplication. Deterministic and conservative."""
from __future__ import annotations

import re
import unicodedata

_SUFFIXES = {
    "LLC", "L L C", "INC", "INCORPORATED", "CORP", "CORPORATION", "CO", "COMPANY", "LTD", "LIMITED",
    "LP", "LLP", "PLLC", "PC", "PA", "THE", "DBA", "SERVICES", "SERVICE", "GROUP", "HOLDINGS", "ENTERPRISES",
}
# Generic words are only stripped from the END of a name, and never if that would leave nothing.
_TRAILING_GENERIC = {"SERVICES", "SERVICE", "GROUP", "HOLDINGS", "ENTERPRISES", "COMPANY", "CO"}
_LEGAL = _SUFFIXES - _TRAILING_GENERIC


def ascii_upper(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode()
    return s.upper()


def norm_name(name: str) -> str:
    """'The O'Hare Plaza, L.L.C.' -> 'OHARE PLAZA'."""
    s = ascii_upper(name)
    s = s.replace("&", " AND ")
    s = re.sub(r"\bD/?B/?A\b.*$", "", s)          # drop 'DBA xyz' tail
    s = re.sub(r"[.'`]", "", s)                     # L.L.C. -> LLC, O'HARE -> OHARE
    s = re.sub(r"[^A-Z0-9 ]+", " ", s)
    toks = [t for t in s.split() if t]
    toks = [t for t in toks if t not in _LEGAL]
    while len(toks) > 1 and toks[-1] in _TRAILING_GENERIC:
        toks.pop()
    if toks and toks[0] == "THE" and len(toks) > 1:
        toks = toks[1:]
    return " ".join(toks)


def zip5(z) -> str:
    m = re.match(r"\s*(\d{5})", str(z or ""))
    return m.group(1) if m else ""


def clean(s) -> str:
    return re.sub(r"\s+", " ", str(s or "")).strip()
