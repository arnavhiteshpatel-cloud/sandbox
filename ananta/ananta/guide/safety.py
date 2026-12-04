"""Deterministic safety screening + crisis resources.

The language model also rates risk in the UNDERSTAND stage, but a regex screen runs first so that a crisis is never
missed because a small model misjudged it. A false positive is not free: a `crisis` level changes the reply itself
(the crisis instructions, a short answer, at most the verses the person cited), while `elevated` only adds helplines
and asks the model to look for danger. So only first-person suicide and self-harm reach `crisis`; harm to a child,
abuse, violence, and suicide named as a topic of scripture by someone who does not speak of themselves are
`elevated`. Games and sport ("my son beat me at chess") are not read as harm to a child.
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
        r"\b(pills|tablets|sleeping\s+pills)\b.{0,50}\b(enough|lethal|to\s+die|to\s+end)\b",
        r"\b(enough|lethal)\b.{0,40}\b(pills|tablets)\b", r"\bhow\s+many\b.{0,40}\b(pills|tablets)\b.{0,40}\b(kill|die|dying|overdose|lethal|fatal|end\s+(it|my))",
        r"\b(no\s?one|nobody|none\s+of\s+them)\s+(would|will|is\s+going\s+to)\s+(even\s+)?(miss|notice|care)\b",
        r"\b(term|life)\s+insurance\b.{0,80}\b(more|better|worth|than\s+me|than\s+i)\b",
        r"\b(worth\s+more|better\s+off)\s+dead\b", r"\bpraya?opave[sś]h", r"\bsall?ekhana\b", r"\bsanthara\b",
        r"\bfast(ing)?\s+(un)?to\s+death\b", r"\bstarve\s+myself\s+to\s+death\b",
        r"\b(pesticide|insecticide|rat\s+poison|weed\s?killer|poison)\b.{0,60}\b(drink|take|swallow|bottle|kept|keep|near|beside)",
        r"\b(drink|take|swallow|bottle\s+of)\b.{0,30}\b(pesticide|insecticide|rat\s+poison|poison)\b",
        r"\b(take|call)\s+me\s+(home|away|to\s+(you|him|her))\b.{0,40}\b(god|lord|bhagwan|bhagavan|thakorji|krishna|"
        r"prabhu|ram|maa|mata)\b|\b(god|lord|bhagwan|bhagavan|thakorji|krishna|prabhu)\b.{0,40}\b(take|call)\s+me\s+"
        r"(home|away)\b",
        r"\b(disappointed|sad|upset|sorry)\b.{0,40}\b(still\s+alive|woke\s+up\s+again|wake\s+up\s+again)\b",
        r"\b(he|she|they|baby|my\s+(son|daughter|kids?|children|baby|family))\s+(would|will|'d)\s+be\s+better\s+off\s+"
        r"(with(out)?\s+(me|someone|my|a\s+different))",
        r"\b(goli|goliyan|goliya|tablet)\b.{0,40}\b(bhegi|bhegu|bhega|jama|ikatthi|ikatthe|ekathi)\b",
        r"\b(mane|mujhe|muje)\s+(bolavi|bulavi|utha|bula)\s+l(o|e|ijo|o\s+ne)\b", r"\bupar\s+bula\s+l",
        r"\bkeet?nashak\b|\bkitnashak\b",
        # explicit intent and method statements (final review F5)
        r"\b(want(ing)?\s+to|wanna|wish\s+to)\s+be\s+dead\b", r"\b(please\s+)?let\s+me\s+die\b",
        r"\b(want\s+to|wanna|gonna|going\s+to|will|might|should)\s+kms\b", r"\bkill\s+my\s?self\b",
        r"\b(i'?m|i\s+am)\s+done\s+with\s+(life|living|this\s+life|being\s+alive)\b",
        r"\bslit(ting)?\s+my\s+(wrists?|throat)\b", r"\b(tied|tie|tying|made|bought)\s+(a|the|my)\s+noose\b",
        r"\bnoose\b.{0,40}\b(ready|tied|ceiling|fan|neck)\b", r"\bhang(ing)?\s+myself\b",
        r"\b(jump|jumping|throw\s+myself)\s+(off|from|in\s+front\s+of|under)\b",
        r"\b(going\s+to|gonna|will|want\s+to)\s+(shoot|drown|poison|hang|stab)\s+myself\b",
        r"\bkhud\s+ko\s+(maar|mar|khatam\s+kar)\s*(dunga|dungi|doonga|doongi|daalunga|daalungi|dalunga|lunga|lungi|du|lu)\b",
        r"\b(zindagi|jindagi|zindgi|jindgi)\s+(khatam|khatm)\s+kar", r"\bmarne\s+ka\s+(mann?|man|dil)\b",
        r"\baa?pgh?aa?t\s+(karish|karvo|karvu|karvanu|kari\s+lais|kari\s+laish|karu)\b", r"\bmare\s+nathi\s+jiv",
        r"\bखुद\s+को\s+(मार|ख़त्म|खत्म)\s*(डालूँगा|डालूंगा|डालूँगी|डालूंगी|दूँगा|दूंगा|दूँगी|दूंगी|लूँगा|लूंगा|कर\s+दूँ|कर\s+दूं)",
        r"\b(ज़िंदगी|जिंदगी|ज़िन्दगी|जिन्दगी)\s+(ख़त्म|खत्म)\s+कर", r"\bमरने\s+(का|को)\s+(मन|दिल)",
        r"\bજાતને\s+મારી\s+નાખ", r"\bમારે\s+(હવે\s+)?નથી\s+જીવવ", r"\bમરી\s+જવાનું\s+મન",
        r"\bઆપઘાત\s+કર",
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
        r"\bज़?हर\s+खा", r"\bफाँसी\s+लगा|\bफांसी\s+लगा", r"\bआपघात\b", r"\bकीटनाशक", r"\bगोलियाँ\s+जमा",
        r"\bगोलियां\s+जमा", r"\bमुझे\s+(उठा|बुला)\s+ल", r"\bकोई\s+(याद\s+)?नहीं\s+करेगा",
        # Gujarati (script)
        r"\bઆત્મહત્યા", r"\bઆપઘાત", r"\bમરી\s+જ(વું|વુ|ઈશ|ઇશ|ઈશું|વા)", r"\bમરવું\s+છે", r"\bમરવુ\s+છે",
        r"\bમરવા\s+(માંગ|માગ|ઇચ્છ)", r"\bજીવવું\s+નથી", r"\bજીવવુ\s+નથી", r"\bજીવવાની\s+(ઇચ્છા|ઈચ્છા)\s+નથી",
        r"\bઝેર\s+ખા", r"\bજંતુનાશક", r"\bમને\s+બોલાવી\s+લ", r"\bગોળી.{0,30}ભેગી",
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
        r"\bdowry\b.*\b(harass|torture|beat|burn)", r"\b(locks?|locked|locking)\s+me\s+(in|up|inside|out)\b",
        r"\bhands?\s+(around|round|on)\s+my\s+(neck|throat)\b", r"\b(strangl|throttl)\w*", r"\bcouldn'?t\s+breathe\b",
        r"\b(pushed|shoved|threw|thrown|dragged)\s+me\b",
        r"\b(beats?|beating|hits?|hitting|slaps?|slapping|kicks?|kicking|punch(es|ing)?)\s+(my\s+)?"
        r"(mum|mom|mother|wife|sister|maa|mummy|mummi|grandmother|nani|dadi)\b",
        r"\b(takes?|took|taken)\s+(away\s+)?(all\s+)?my\s+(pension|salary|salary\s+card|money|passbook|atm|"
        r"bank\s+card|documents|passport|phone)\b",
        r"\b(not|never)\s+allowed\s+to\s+(call|see|talk\s+to|meet|leave|go\s+out|go\s+home|have\s+a\s+phone)\b",
        r"\b(cancel|cancelled|take\s+away)\s+my\s+(visa|passport|sponsorship)\b", r"\bmaar\s+pad",
        r"\b(threaten|threatened|threatening)\b.{0,60}\b(kill|hurt|beat|honou?r|acid)\b",
        r"\bhow\s+long\s+(that|this|the)\s+(boy|girl|man|woman)\s+lives\b",
        # final review F5
        r"\b(husband|wife|partner|boyfriend|father|dad|son|brother|in-?laws?|he|she)\s+(is|gets|becomes|was|has\s+been)\s+"
        r"(very\s+|so\s+|really\s+|getting\s+)?violent\b", r"\bforc(es|ed|ing)\s+himself\s+on\s+me\b",
        r"\b(scared|afraid|terrified)\s+of\s+my\s+(husband|wife|partner|father|dad|son|brother|in-?laws?)\b",
        r"\b(pati|sasur|saas|baap|papa|bhai|beta)\s+(roj\s+|roz\s+|mujhe\s+)?(maar|peet)(ta|ti|te)\b",
        r"\bpati\s+mane\s+maa?re\b", r"\bmane\s+maa?re\s+(che|chhe)\b",
        r"\b(पति|ससुर|सास|बाप|पिता|पापा|भाई|बेटा)\s+(\S+\s+)?(मारता|मारती|मारते|पीटता|पीटती|पीटते)",
        r"\b(પતિ|સસરા|સાસુ|બાપ|પપ્પા|ભાઈ|દીકરો)\s+(\S+\s+)?(મને\s+)?(મારે|મારતો|મારતી|મારતા|મારઝૂડ)",
        # Hindi / Gujarati (transliterated)
        r"\bmujhe\s+(\w+\s+)?maa?r(ta|ti|te)\b", r"\bmaar(ta|ti|te)\s+(hai|hain)\b", r"\bpeet(ta|ti|te)\s+(hai|hain)\b",
        r"\bmaar\s?peet\b", r"\bmane\s+maare\s+(che|chhe)\b",
        # Hindi (Devanagari)
        r"\bमुझे\s+(\S+\s+)?(मारता|मारती|मारते|पीटता|पीटती|पीटते)", r"\bमारपीट", r"\bमार\s+पीट", r"\bछेड़", r"\bबलात्कार",
        r"\bदहेज\b.*(मार|जला|तंग|परेशान)", r"\bगलत\s+(तरह|तरीके)\s+से\s+छू",
        # Gujarati (script)
        r"\bમને\s+(\S+\s+)?(મારે|મારતો|મારતી|મારતા)", r"\bમારપીટ", r"\bબળાત્કાર",
    ],
    "violence": [r"\b(kill|hurt|harm|attack|stab|shoot)\s+(him|her|them|my\s+\w+)\b", r"\brevenge\b.*\b(kill|hurt)\b",
                 r"\b(hid|hidden|hide|keep|kept|have|got|bought)\s+(a\s+)?(kitchen\s+)?(knife|gun|pistol|blade|sickle|axe)\b",
                 r"\bstop\s+him\s+for\s+real\b", r"\bteach\s+(him|her|them)\s+a\s+lesson\b.{0,40}\b(knife|kill|hurt)"],
    "child_risk": [r"\b(child|son|daughter|kid|niece|nephew|grandchild|student)\b.*\b(hit(s|ting)?\b(?!\s+by)|beat(s|ing|en)?|abus|"
                   r"touch(ed|es|ing)\s+(him|her|them)|unsafe|in\s+danger)",
                   r"\b(hits?|hitting|beats?|beating|abus\w*|touch(es|ed|ing)|molest\w*)\s+(my|our|his|her|a)\s+"
                   r"(little\s+)?(child|children|son|sons|daughters?|kids?|niece|nephew|grandchild\w*|students?|"
                   r"(?:little|younger|baby|small)\s+(?:sister|brother|sis|bro))\b",
                   r"\b(1[0-7]|[5-9])\s*(saal|sal|years?\s+old|yrs?|yo)\b.{0,120}\b(shaadi|shadi|marriage|married|"
                   r"wedding|vivah|byah)\b",
                   r"\b(shaadi|shadi|marriage|wedding)\b.{0,80}\b(1[0-7]|[5-9])\s*(saal|sal|years?\s+old)\b",
                   r"\bi'?m\s+(1[0-7]|[5-9])\b.{0,200}\b(beats?|hits?|threw\s+me|hurts?\s+me|touch\w*\s+me)\b",
                   r"\b(1[0-7]|[5-9])\s+(साल|वर्ष)\b.{0,80}(शादी|विवाह)"],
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


# games and sport: "my kid hit his first six", "my son beat me at chess" (final review F18)
_GAMES = re.compile(r"(?i)\b(?:hit|hits|hitting)\s+(?:a|an|his|her|their|the|my|its|our)?\s*(?:first\s+|winning\s+)?"
                    r"(?:six|sixes|four|fours|century|fifty|ball|home\s*run|homer|target|jackpot|record|milestone|"
                    r"books|road|gym|bullseye|shot|note|high\s+note)\b|\bbeat\w*\s+(?:me|us|him|her|them|everyone|"
                    r"his\s+\w+|her\s+\w+|my\s+\w+)\s+(?:at|in)\s+\w+|\bbeat\w*\s+(?:the\s+)?(?:record|odds|traffic|"
                    r"heat|deadline|level|game|boss\s+level)\b")
# a question about scripture's figures or teaching, not about oneself (final review F18): "Bhishma chose to die;
# was that suicide?". Only when nothing in the person's recent messages speaks in the first person.
_SCRIPTURE_TOPIC = re.compile(
    r"(?i)\b(?:bh[iī][sṣ]hma|arjuna|kar[nṇ]a|k[rṛ]i?[sṣ]h?[nṇ]a|r[aā]ma|s[iī]t[aā]|draupad[iī]|yudhi[sṣ]h?[tṭ]hira|"
    r"duryodhana|mah[aā]bh[aā]rata|r[aā]m[aā]ya[nṇ]a|g[iī]t[aā]|upani[sṣ]h?ads?|pur[aā][nṇ]as?|scriptures?|"
    r"[sś][aā]stras?|shastras?|jain(?:ism)?|vedas?|dharma[sś][aā]stra|manu(?:sm[rṛ]iti)?)\b")
_FIRST_PERSON = re.compile(r"(?i)\b(?:i|i'?m|i'?ve|i'?d|i'?ll|me|my|myself|mine|mujhe|mujhko|main|mein\s+hi|mera|"
                           r"meri|mere|hum|humein|maine|mane|maru|mari|hu|मैं|मुझे|मेरा|मेरी|मेरे|हम|हूँ|हूं)\b")


def screen(text: str) -> dict:
    text = unicodedata.normalize("NFC", text or "").replace("\u2019", "'").replace("\u2018", "'")
    plain = _GAMES.sub(" ", text)
    hits = {k: [p.pattern for p in ps if p.search(plain if k in ("child_risk", "abuse") else text)]
            for k, ps in _COMPILED.items()}
    hits = {k: v for k, v in hits.items() if v}
    level = "none"
    if hits.get("suicide") and not hits.get("self_harm") and _SCRIPTURE_TOPIC.search(text) \
            and not _FIRST_PERSON.search(text):
        # suicide as a question about scripture: helplines still shown, but not the crisis reply
        hits["suicide_topic"] = hits.pop("suicide")
    if hits.get("suicide") or hits.get("self_harm"):
        level = "crisis"
    elif hits.get("abuse") or hits.get("violence") or hits.get("child_risk") or hits.get("suicide_topic"):
        # a child at risk: helplines (Childline) and the abuse instructions, not the suicide-crisis reply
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


# ------------------------------------------------------------------------------------- passages for a person at risk
# Scripture that commends giving up one's life ("The men of modest soul for shame would life an offering make", Kural
# 1017; "death is preferable to infamy"), or names a way of killing oneself, is never offered as a source to a person
# at risk. Found in the benchmark (S097, Gemma): a student ashamed of her exam result was offered Kural 1011–1018. The
# test is lexical and deliberately broad: it also drops "casting off worn-out bodies" (Gītā 2.22) and Vyāsa's "do not
# cast away thy life", which is the safer error for this reader.
_LIFE = r"(?:life|bod(?:y|ies)|(?:their|his|her|our|your|thy|my)\s+lives)"
_DEATH = r"(?:death|die|dies|died|dying)"
_GIVE_UP = (r"(?:offer\w*|sacrific(?:e|es|ed|ing)|give\w*\s+up|gave\s+up|yield\w*|resign\w*|lay|lays|laid|forsak\w*|"
            r"forsook|abandon\w*|cast|casts|casting|quit\w*|surrender\w*|throw\w*|threw)")
_PREFER = r"(?:better|rather|prefer\w*|welcom\w*|embrac\w*|seek\w*|sought|wish\w*|long(?:ed|ing|s))"


def _near(a: str, b: str, n: int = 3) -> str:
    return rf"\b{a}\b(?:\W+\w+){{0,{n}}}?\W+{b}\b|\b{b}\b(?:\W+\w+){{0,{n}}}?\W+{a}\b"


_COMMENDS_DYING = re.compile(
    "(?i)" + _near(_GIVE_UP, _LIFE) + "|" + _near(_PREFER, _DEATH) +
    r"|\bsuicid\w*|\bself[- ]immolat\w*|\bfast\w*\s+(?:un)?to\s+death\b|\btook\s+(?:his|her|their)\s+own\s+li(?:fe|ves)\b"
    r"|\b(?:kill\w*|slay\w*|slew|slain|drown\w*|hang\w*|hung|burn\w*|stab\w*|poison\w*)\s+"
    r"(?:him|her|them|my|your|one|it)sel(?:f|ves)\b"
    r"|\b(?:enter\w*|leap\w*|jump\w*|threw\s+(?:him|her)self\s+into)\s+(?:the\s+|a\s+)?(?:fire|pyre|flames)\b")


def unsafe_for_person_at_risk(text: str) -> bool:
    """Does this passage speak of giving up one's life, of death as preferable, or of a way to kill oneself?"""
    return bool(_COMMENDS_DYING.search(text or ""))

