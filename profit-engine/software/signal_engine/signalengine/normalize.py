"""Name / address normalisation used for de-duplication. Deterministic and conservative."""
from __future__ import annotations

import re
import unicodedata

_SUFFIXES = {
    "LLC", "L L C", "INC", "INCORPORATED", "CORP", "CORPORATION", "CO", "COMPANY", "LTD", "LIMITED",
    "LP", "LLP", "PLLC", "PC", "PA", "THE", "DBA", "SERVICES", "SERVICE", "GROUP", "HOLDINGS", "ENTERPRISES",
}
# Generic words are only stripped from the END of a name, and never if that would leave nothing.
_TRAILING_GENERIC = {"SERVICES", "SERVICE", "GROUP", "HOLDINGS", "ENTERPRISES", "COMPANY", "CO", "OF"}
_LEGAL = _SUFFIXES - _TRAILING_GENERIC


def ascii_upper(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode()
    return s.upper()


# common abbreviations, so 'XYZ MECH SVCS' and 'XYZ MECHANICAL SERVICES' normalise alike (audit SE-03)
_SYNONYMS = {"SVC": "SERVICES", "SVCS": "SERVICES", "SERV": "SERVICES", "SERVICE": "SERVICES", "MECH": "MECHANICAL",
             "CONST": "CONSTRUCTION", "CONSTR": "CONSTRUCTION", "CONSTRUCTIONS": "CONSTRUCTION", "BLDRS": "BUILDERS",
             "BUILDER": "BUILDERS", "BROS": "BROTHERS", "INTL": "INTERNATIONAL", "MFG": "MANUFACTURING",
             "ELEC": "ELECTRIC", "ELECTRICAL": "ELECTRIC", "TRANSPORTATION": "TRANSPORT", "TRUCKING": "TRUCKING",
             "CTR": "CENTER", "CNTR": "CENTER", "ASSOC": "ASSOCIATES", "MGMT": "MANAGEMENT", "DEV": "DEVELOPMENT"}


def norm_name(name: str) -> str:
    """'The O'Hare Plaza, L.L.C.' -> 'OHARE PLAZA'. Legal suffixes are stripped from the END only, so
    'PA Trucking LLC' keeps its 'PA' (audit SE-02); '&'/'AND' are dropped; common abbreviations are expanded."""
    s = ascii_upper(name)
    s = re.sub(r"\bD/?B/?A\b.*$", "", s)          # drop 'DBA xyz' tail
    s = re.sub(r"[.'`]", "", s)                     # L.L.C. -> LLC, O'HARE -> OHARE
    s = s.replace("L L C", "LLC")
    s = re.sub(r"[^A-Z0-9 ]+", " ", s)              # '&' and punctuation -> space
    toks = [_SYNONYMS.get(t, t) for t in s.split() if t and t != "AND"]
    while len(toks) > 1 and (toks[-1] in _LEGAL or toks[-1] in _TRAILING_GENERIC):
        toks.pop()
    if toks and toks[0] == "THE" and len(toks) > 1:
        toks = toks[1:]
    return " ".join(toks)


def zip5(z) -> str:
    m = re.match(r"\s*(\d{5})", str(z or ""))
    return m.group(1) if m else ""


def clean(s) -> str:
    return re.sub(r"\s+", " ", str(s or "")).strip()
