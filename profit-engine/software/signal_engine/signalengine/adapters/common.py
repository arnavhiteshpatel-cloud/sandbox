from __future__ import annotations

import re

_BUSINESS_HINT = re.compile(r"\b(LLC|L\.L\.C|INC|CORP|CO\b|COMPANY|LTD|LP\b|LLP|PLLC|GROUP|SERVICES?|CONSTRUCTION|"
                            r"ELECTRIC|PLUMBING|MECHANICAL|BUILDERS?|CONTRACTORS?|ENTERPRISES?|HOLDINGS|TRUST|"
                            r"PARTNERS|ASSOCIATES|DEVELOPMENT|PROPERTIES|MANAGEMENT|INDUSTRIES|SYSTEMS|ROOFING|"
                            r"HVAC|HEATING|COOLING|MASONRY|CONCRETE|EXCAVATING|SIGN|GLASS|IRON|STEEL|BANK|CHURCH|"
                            r"SCHOOL|UNIVERSITY|HOSPITAL|CITY|COUNTY|VILLAGE|DISTRICT|AUTHORITY|CAFE|RESTAURANT|DESIGN|HOMES?|REALTY|PIZZA|"
                            r"GRILL|BAR|SALON|STUDIO|CLINIC|DENTAL|MEDICAL|AUTO|MOTORS|MARKET|FOODS?|KITCHEN|FARMS?|"
                            r"TRANSPORT|TRUCKING|LOGISTICS|EXPRESS|FREIGHT|CARRIERS?|LINES|HAULING|TOWING|ACADEMY|"
                            r"CENTER|LANDSCAPING|LAWN|CLEANING|PAINTING|DRYWALL|FLOORING)\b", re.I)


def looks_like_person(name: str, strict: bool = False) -> bool:
    """'STANTON, MEGGAN A' -> True; 'KALISH ELECTRIC CO.' -> False. Individuals are not turned into leads.
    strict=True also treats 2-3 plain words with no business word ('RAJ KUNNUMALI') as a person; use it where the
    field mixes individuals and companies (permit owners), accepting that a few bare brand names are dropped."""
    n = (name or "").strip()
    if not n or _BUSINESS_HINT.search(n):
        return False
    if re.match(r"^[A-Z'\-]+,\s*[A-Z'\-]+(\s+[A-Z]\.?)?$", n.upper()):
        return True
    if strict and re.match(r"^[A-Za-z'\-]+(\s+[A-Za-z]\.?)?\s+[A-Za-z'\-]+$", n):
        return True
    # 'KAM YIU E WONG', 'MARY ANN K SMITH': given name(s) + middle initial + surname
    if strict and re.match(r"^[A-Za-z'\-]+(\s+[A-Za-z'\-]{2,})?\s+[A-Za-z]\.?\s+[A-Za-z'\-]+$", n):
        return True
    return False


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
