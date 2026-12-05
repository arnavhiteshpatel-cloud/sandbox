from __future__ import annotations

import re

from .given_names import GIVEN_NAMES

_BUSINESS_HINT = re.compile(r"\b(LLC|L\.L\.C|INC|CORP|CO\b|COMPANY|LTD|LP\b|LLP|PLLC|GROUP|SERVICES?|CONSTRUCTION|"
                            r"ELECTRIC|PLUMBING|MECHANICAL|BUILDERS?|CONTRACTORS?|ENTERPRISES?|HOLDINGS|TRUST|"
                            r"PARTNERS|ASSOCIATES|DEVELOPMENT|PROPERTIES|MANAGEMENT|INDUSTRIES|SYSTEMS|ROOFING|"
                            r"HVAC|HEATING|COOLING|MASONRY|CONCRETE|EXCAVATING|SIGN|GLASS|IRON|STEEL|BANK|CHURCH|"
                            r"SCHOOL|UNIVERSITY|HOSPITAL|CITY|COUNTY|VILLAGE|DISTRICT|AUTHORITY|CAFE|RESTAURANT|DESIGN|HOMES?|REALTY|PIZZA|"
                            r"GRILL|BAR|SALON|STUDIO|CLINIC|DENTAL|MEDICAL|AUTO|MOTORS|MARKET|FOODS?|KITCHEN|FARMS?|"
                            r"TRANSPORT|TRUCKING|LOGISTICS|EXPRESS|FREIGHT|CARRIERS?|LINES|HAULING|TOWING|ACADEMY|"
                            r"CENTER|LANDSCAPING|LAWN|CLEANING|PAINTING|DRYWALL|FLOORING)\b", re.I)


def looks_like_person(name: str, strict: bool = False, aggressive: bool = False) -> bool:
    """'STANTON, MEGGAN A' -> True; 'KALISH ELECTRIC CO.' -> False. Individuals are not turned into leads.
    strict=True (fields that mix people and companies, and lead scoring) also treats 2-4 plain words as a person when
    the first word is a common given name ('KENNETH DEAN TAYLOR', 'KAM YIU E WONG' via middle initial) - but not
    'NOYOLA INFRASTRUCTURE'. A business word anywhere ('ELECTRIC', 'TRUCKING', 'LLC') always means business.
    aggressive=True (permit OWNER fields, where homeowners dominate) additionally treats ANY 2-3 plain words as a
    person, accepting that some bare brand names ('NOYOLA INFRASTRUCTURE') are dropped: privacy over recall."""
    n = (name or "").strip()
    if not n or _BUSINESS_HINT.search(n):
        return False
    u = n.upper()
    if re.match(r"^[A-Z'\-]+,\s*[A-Z'\-]+(\s+[A-Z'\-]+)?(\s+[A-Z]\.?)?$", u):
        return True
    if not strict and not aggressive:
        return False
    if aggressive and re.match(r"^[A-Za-z'\-]+(\s+[A-Za-z'\-]+)?\s+[A-Za-z'\-]+$", n):
        return True
    toks = re.sub(r"[.,]", " ", u).split()
    if not 2 <= len(toks) <= 4 or not all(re.fullmatch(r"[A-Z'\-]+", t) for t in toks):
        return False
    if toks[0] in GIVEN_NAMES:
        return True
    # given name(s) + single-letter middle initial + surname: 'KAM YIU E WONG', 'RAJ K PATEL'
    return any(len(t) == 1 for t in toks[1:-1])


def categorize(text: str, rules: list[dict]) -> str:
    t = (text or "").upper()
    for r in rules:
        if re.search(r["regex"], t):
            return r["category"]
    return "general"


def to_float(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None
