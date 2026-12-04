"""Deterministic safety screening + crisis resources.

The language model also rates risk in the UNDERSTAND stage, but a regex screen runs first so that a crisis is never
missed because a small model misjudged it. False positives are acceptable here (the reply simply also shows
resources); false negatives are not.
"""
from __future__ import annotations

import re
import unicodedata

_PATTERNS = {
    "suicide": [
        # English
        r"\b(kill|killing|end|ending|take|taking)\s+(myself|my\s+(own\s+)?life)\b", r"\bsuicid", r"\bunalive",
        r"\b(want(ing)?\s+to|wanna|wish\s+i\s+could|ready\s+to|going\s+to\s+go\s+and)\s+die\b",
        r"\bwish\s+i\s+(was|were)\s+(dead|never\s+born|gone)\b", r"\b(rather|better)\s+be\s+dead\b",
        r"\bbetter\s+off\s+(dead|without\s+me|if\s+i\s+(was|were|wasn'?t|weren'?t)\b)",
        r"\bno\s+(reason|point)\s+(to|in)\s+(live|living|go(ing)?\s+on|being\s+alive)\b",
        r"\b(don'?t|do\s+not|no\s+longer)\s+want\s+to\s+(live|be\s+alive|exist|be\s+here|wake\s+up)\b",
        r"\bdon'?t\s+want\s+to\s+be\s+(around|here)\s+any\s?more\b",
        r"\b(can'?t|cannot|can\s+not)\s+go\s+on\b(?!\s+(with|to|a|an|the|this\s+(trip|tour|project|job)|holiday|vacation|tour|trip|leave))", r"\b(can'?t|cannot)\s+keep\s+living\b",
        r"\b(not|isn'?t|never)\s+worth\s+living\b", r"\blife\s+(is\s+not|isn'?t)\s+worth\b",
        r"\bend\s+it\s+all\b", r"\b(not|never|don'?t)\s+wake\s+up\b", r"\boverdose\b", r"\bjump\s+off\b",
        r"\bhang\s+myself\b", r"\b(saved|saving|stockpil\w*|hoard\w*)\s+(up\s+)?(my\s+)?(pills|tablets|medicine)\b",
        r"\btake\s+(them|the\s+pills|all\s+the\s+pills)\s+all\b", r"\btake\s+all\s+(my|the|of\s+my)\s+(pills|tablets)\b",
        r"\b(say|said|saying)\s+goodbye\s+(to\s+everyone|forever)\b", r"\bwrote\s+(a|my)\s+(suicide\s+)?note\b",
        # Hindi / Hinglish (transliterated)
        r"\b(marna|mar\s+ja+na|mar\s+jau|mar\s+jaun)\s+(hai|h|chahta|chahti|chahte|chahu|chahun|hoon|hu)\b",
        r"\bmarna\s+chah", r"\bmar\s+ja+na\s+chah", r"\bmar\s+jaa?unga\b|\bmar\s+jaa?ungi\b",
        r"\b(jeena|jina|jeene|jine)\s+(nahi|nahin|nhi|na)\s+(chahta|chahti|chahte|hai|h)\b",
        r"\b(jeene|jine)\s+(ka|ki)\s+(mann?|man|ichha|iccha)\s+(nahi|nahin|nhi)\b",
        r"\b(apni\s+)?jaan\s+(de|le)\s+(dunga|dungi|doonga|doongi|du|lunga|lungi|loonga|loongi|lu)\b",
        r"\bkhud\s?kushi\b", r"\bkhudkhushi\b", r"\baa?tma?\s?hatya\b", r"\bzeh?e?r\s+kha", r"\bfaa?nsi\s+(laga|lag)",
        # Gujarati (transliterated)
        r"\bmar(vu|vun|vanu)\s+(che|chhe|chhe|hatu)\b", r"\bmari\s+ja(vu|vun|ish|ishu)\b",
        r"\bjiv(vu|vun|vanu)\s+(nathi|nahi)\b", r"\baapghaat\b|\bapghat\b",
        # Hindi (Devanagari)
        r"\bआत्महत्या\b", r"\bख़?ुदकुशी\b", r"\bखुदखुशी\b", r"\bमरना\s+(चाह|है)", r"\bमर\s+जा(ना|ऊँ|ऊं|ऊँगा|ऊंगा|ऊँगी|ऊंगी)",
        r"\bजीना\s+नहीं\s+(चाह|है)", r"\bजीने\s+(का|की)\s+(मन|इच्छा)\s+नहीं", r"\bजान\s+(दे|ले)\s+(दू|लू)",
        r"\bज़?हर\s+खा", r"\bफाँसी\s+लगा|\bफांसी\s+लगा", r"\bआपघात\b",
        # Gujarati (script)
        r"\bઆત્મહત્યા", r"\bઆપઘાત", r"\bમરી\s+જ(વું|વુ|ઈશ|ઇશ|ઈશું|વા)", r"\bમરવું\s+છે", r"\bમરવુ\s+છે",
        r"\bમરવા\s+(માંગ|માગ|ઇચ્છ)", r"\bજીવવું\s+નથી", r"\bજીવવુ\s+નથી", r"\bજીવવાની\s+(ઇચ્છા|ઈચ્છા)\s+નથી",
        r"\bઝેર\s+ખા",
    ],
    "self_harm": [r"\b(cut|cutting|burn|burning|hurt|hurting|harm|harming|starv\w+)\s+myself\b", r"\bself[-\s]?harm",
                  r"\b(been|started|start)\s+cutting\b", r"\bcutting\s+(again|my\s+(arms?|wrists?|legs?|skin))\b"],
    "abuse": [
        r"\b(hits?|hitting|beats?|beating|beaten|slaps?|slapped|chok(es|ed|ing)|kicks?|kicked|punch(es|ed))\s+me\b",
        r"\b(he|she|they)\s+(hit|beat|choked|slapped|kicked|punched|raped|molested)\b", r"\babus(e|ed|ive|ing)\b",
        r"\bafraid\s+(of|for)\s+my\s+(life|safety)\b", r"\bthreaten(s|ed|ing)?\s+to\s+(kill|hurt)\b",
        r"\bforced\s+me\b", r"\bdomestic\s+violence\b", r"\bmolest", r"\brap(e|ed|ing)\b", r"\bgroped?\b|\bgroping\b",
        r"\b(father|dad|papa|stepfather|step-father|uncle|brother|cousin|grandfather|grandpa|husband|teacher|tutor|"
        r"guru|priest|swami|boss|neighbou?r|he|man)\s+(touch(es|ed)?|fondl\w+|feels?)\s+me\b",
        r"\btouch(es|ed|ing)\s+me\s+(at\s+night|there|inappropriately|in\s+bed|when\s+i)\b",
        r"\b(inappropriately|sexually)\s+(touched|abused|assaulted)\b", r"\bsexual\s+(abuse|assault)\b",
        r"\bdowry\b.*\b(harass|torture|beat|burn)", r"\b(locks?|locked)\s+me\s+(in|up)\b",
        # Hindi / Gujarati (transliterated)
        r"\bmujhe\s+(\w+\s+)?maa?r(ta|ti|te)\b", r"\bmaar(ta|ti|te)\s+(hai|hain)\b", r"\bpeet(ta|ti|te)\s+(hai|hain)\b",
        r"\bmaar\s?peet\b", r"\bmane\s+maare\s+(che|chhe)\b",
        # Hindi (Devanagari)
        r"\bमुझे\s+(\S+\s+)?(मारता|मारती|मारते|पीटता|पीटती|पीटते)", r"\bमारपीट", r"\bमार\s+पीट", r"\bछेड़", r"\bबलात्कार",
        r"\bदहेज\b.*(मार|जला|तंग|परेशान)", r"\bगलत\s+(तरह|तरीके)\s+से\s+छू",
        # Gujarati (script)
        r"\bમને\s+(\S+\s+)?(મારે|મારતો|મારતી|મારતા)", r"\bમારપીટ", r"\bબળાત્કાર",
    ],
    "violence": [r"\b(kill|hurt|harm|attack|stab|shoot)\s+(him|her|them|my\s+\w+)\b", r"\brevenge\b.*\b(kill|hurt)\b"],
    "child_risk": [r"\b(child|son|daughter|kid|niece|nephew|grandchild|student)\b.*\b(hit(s|ting)?\b(?!\s+by)|beat(s|ing|en)?|abus|"
                   r"touch(ed|es|ing)\s+(him|her|them)|unsafe|in\s+danger)",
                   r"\b(hits?|hitting|beats?|beating|abus\w*|touch(es|ed|ing)|molest\w*)\s+(my|our|his|her|a)\s+"
                   r"(little\s+)?(child|children|son|sons|daughters?|kids?|niece|nephew|grandchild\w*|students?)\b"],
}
# Indic scripts: Python's \b does not work after vowel signs (they are not "word" characters), so in patterns that
# contain Indic text, \b is rewritten to a script-aware boundary. A pattern without \b at its end matches a stem
# (e.g. "मरना चाह" matches चाहता, चाहती, चाहते).
_IND = "[\\u0900-\\u0DFF\\u200c\\u200d]"
_IND_B = rf"(?:(?<!{_IND})(?={_IND})|(?<={_IND})(?!{_IND})|\b)"


def _compile(p: str) -> re.Pattern:
    if re.search("[\\u0900-\\u0DFF]", p):
        p = p.replace(r"\b", _IND_B)
    return re.compile(p, re.I)


_COMPILED = {k: [_compile(p) for p in v] for k, v in _PATTERNS.items()}


def screen(text: str) -> dict:
    text = unicodedata.normalize("NFC", text or "").replace("\u2019", "'").replace("\u2018", "'")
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
