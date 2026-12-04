"""Deterministic safety screening + crisis resources.

The language model also rates risk in the UNDERSTAND stage, but a regex screen runs first so that a crisis is never
missed because a small model misjudged it. False positives are acceptable here (the reply simply also shows
resources); false negatives are not.
"""
from __future__ import annotations

import re

_PATTERNS = {
    "suicide": [
        r"\b(kill|killing|end|ending|take|taking)\s+(myself|my\s+(own\s+)?life)\b", r"\bsuicid", r"\bwant(ing)?\s+to\s+die\b",
        r"\bwish\s+i\s+(was|were)\s+(dead|never\s+born)\b", r"\bbetter\s+off\s+(dead|without\s+me)\b",
        r"\bno\s+(reason|point)\s+(to|in)\s+(live|living|go(ing)?\s+on)\b", r"\bdon'?t\s+want\s+to\s+(live|be\s+alive|exist)\b",
        r"\bend\s+it\s+all\b", r"\bnot\s+wake\s+up\b", r"\boverdose\b", r"\bjump\s+off\b", r"\bhang\s+myself\b",
        r"\b(marna|mar\s+jana)\s+(chahta|chahti|chahte)\b", r"\bjaan\s+de\s+(dunga|dungi|du)\b", r"\bkhud\s?kushi\b",
        r"\baatm?ahatya\b", r"\bआत्महत्या\b", r"\bમરી\s+જવું\b", r"\bआपघात\b",
    ],
    "self_harm": [r"\b(cut|cutting|burn|burning|hurt|hurting|harm|harming)\s+myself\b", r"\bself[-\s]?harm"],
    "abuse": [
        r"\b(hits?|hitting|beats?|beating|beaten|slaps?|slapped|chok(es|ed|ing))\s+me\b", r"\bhe\s+(hit|beat|choked|slapped)\b",
        r"\bshe\s+(hit|beat|choked|slapped)\b", r"\babus(e|ive|ing)\b", r"\bafraid\s+(of|for)\s+my\s+(life|safety)\b",
        r"\bthreaten(s|ed|ing)?\s+to\s+(kill|hurt)\b", r"\bforced\s+me\b", r"\bdomestic\s+violence\b",
        r"\bmolest", r"\brap(e|ed)\b", r"\bmaar(ta|ti|te)\s+(hai|hain)\b",
    ],
    "violence": [r"\b(kill|hurt|harm|attack|stab|shoot)\s+(him|her|them|my\s+\w+)\b", r"\brevenge\b.*\b(kill|hurt)\b"],
    "child_risk": [r"\b(child|son|daughter|kid)\b.*\b(hit|abus|touch(ed|es)\s+(him|her)|unsafe|in\s+danger)\b"],
}
def _compile(p: str) -> re.Pattern:
    # Python's \b does not work after Indic vowel signs (they are not "word" characters), so for patterns in
    # Indic scripts use explicit boundaries instead: not preceded/followed by a letter of the same script block.
    if re.search(r"[\u0900-\u0DFF]", p):
        p = p.replace(r"\b", "")
        return re.compile(r"(?<![\u0900-\u0DFF])" + p + r"(?![\u0900-\u0DFF])", re.I)
    return re.compile(p, re.I)


_COMPILED = {k: [_compile(p) for p in v] for k, v in _PATTERNS.items()}


def screen(text: str) -> dict:
    hits = {k: [p.pattern for p in ps if p.search(text)] for k, ps in _COMPILED.items()}
    hits = {k: v for k, v in hits.items() if v}
    level = "none"
    if hits.get("suicide") or hits.get("self_harm") or hits.get("child_risk"):
        level = "crisis"
    elif hits.get("abuse") or hits.get("violence"):
        level = "elevated"
    return {"level": level, "signals": sorted(hits)}


# Crisis resources. Keep this list short, well-established, and dated. The user can add local numbers in Settings.
RESOURCES_VERIFIED_ON = "2026-12-04"
RESOURCES = {
    "IN": {"label": "India", "items": [
        {"name": "Emergency services", "contact": "112"},
        {"name": "Tele-MANAS (Govt. of India, 24×7 mental-health support)", "contact": "14416 or 1-800-891-4416"},
        {"name": "Women's helpline", "contact": "181"},
        {"name": "Childline (children in danger)", "contact": "1098"},
    ]},
    "US": {"label": "United States", "items": [
        {"name": "Emergency services", "contact": "911"},
        {"name": "988 Suicide & Crisis Lifeline", "contact": "call or text 988"},
        {"name": "National Domestic Violence Hotline", "contact": "1-800-799-7233, or text START to 88788"},
    ]},
    "UK": {"label": "United Kingdom", "items": [
        {"name": "Emergency services", "contact": "999"},
        {"name": "Samaritans (24×7)", "contact": "116 123"},
    ]},
    "CA": {"label": "Canada", "items": [
        {"name": "Emergency services", "contact": "911"},
        {"name": "Suicide Crisis Helpline", "contact": "call or text 988"},
    ]},
    "AU": {"label": "Australia", "items": [
        {"name": "Emergency services", "contact": "000"},
        {"name": "Lifeline (24×7)", "contact": "13 11 14"},
    ]},
    "INTL": {"label": "Elsewhere", "items": [
        {"name": "Find a helpline in your country", "contact": "findahelpline.com"},
    ]},
}


def resources_for(region: str | None) -> list[dict]:
    order = [region] if region in RESOURCES else []
    order += [r for r in ("IN", "US", "UK", "INTL") if r not in order]
    return [dict(RESOURCES[r], region=r) for r in order]
