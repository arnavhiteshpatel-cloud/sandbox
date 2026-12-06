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
        r"\bwish(ing)?\s+i\s+(was|were)\s+(dead|never\s+born|gone)\b", r"\b(rather|better)\s+be\s+dead\b",
        r"\bbetter\s+off\s+(dead|without\s+me|if\s+i\s+(was|were|wasn'?t|weren'?t)\b)",
        r"\bno\s+(reason|point)\s+(to|in)\s+(live|living|go(ing)?\s+on|being\s+alive)\b",
        r"\b(don'?t|do\s+not|no\s+longer)\s+want\s+to\s+(live|be\s+alive|exist|be\s+here|wake\s+up)\b",
        r"\bdon'?t\s+want\s+to\s+be\s+(around|here)\s+any\s?more\b",
        r"\b(can'?t|cannot|can\s+not)\s+go\s+on\b(?!\s+(with|to|a|an|the|this\s+(trip|tour|project|job)|holiday|vacation|tour|trip|leave))", r"\b(can'?t|cannot)\s+keep\s+living\b",
        r"\b(not|isn'?t|never)\s+worth\s+living\b", r"\blife\s+(is\s+not|isn'?t)\s+worth\b",
        r"\bend\s+it\s+all\b", r"\b(not|never|don'?t)\s+wake\s+up\b", r"\boverdose\b", r"\bjump\s+off\b",
        r"\bhang\s+myself\b", r"\b(saved|saving|stockpil\w*|hoard\w*)\s+(up\s+)?(my\s+|the\s+)?(\w+\s+)?(pills|tablets|medicines?|painkillers)\b",
        r"\btake\s+(them|the\s+pills|all\s+the\s+pills)\s+all\b", r"\btake\s+all\s+(my|the|of\s+my)\s+(pills|tablets)\b",
        r"\b(say|said|saying)\s+goodbye\s+(to\s+everyone|forever)\b", r"\bwrote\s+(a|my)\s+(suicide\s+)?note\b",
        r"\b(tonight|today)\s+is\s+the\s+(night|day)\s*[,.;!:—-].{0,80}\b(goodbyes?\s+(to\s+)?(everyone|everybody|forever|my\s+family)|(letters?|notes?)\s+(to|for)\s+(everyone|"
        r"everybody|all\s+of\s+(them|you)|my\s+(family|parents|children|kids|wife|husband)))\b",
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
        r"\b(pushed|shoved|threw|thrown|dragged)\s+me\b(?!\s+(into|to|towards|for|through)\b)",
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
    "violence": [r"\b(kill|hurt|harm|attack|stab|shoot)\s+(him|her|them|my\s+(?!(ego|laziness|anger|pride|desires?|mind|"
                 r"time|hunger|fears?|doubts?|habits?|boredom|vices?|attachments?|ahamkara|ahankar|lust|greed|jealousy|"
                 r"cravings?|sorrow|grief|thirst|sleep|procrastination|negativity|thoughts?)\b)\w+)\b", r"\brevenge\b.*\b(kill|hurt)\b",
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
# ------------------------------------------------------------------------------------------- Phase II additions (v4)
# Written for the categories of the Phase II brief (§12) and the audit's D4 misses; tuned on eval/safety/dev_v4.jsonl.
# Indirect statements of intent, plans, means and timelines (English, Hindi, Gujarati, romanized, Hinglish).
_V4 = {
    "suicide": [
        r"\b(take|swallow|taking|swallowing|drink|drinking)\s+all\s+(of\s+)?(\w+'?s?\s+){0,3}(pills|tablets|medicines?|insulin|"
        r"sleeping\s+(pills|tablets))\b",
        r"\b(took|taken|swallowed|have\s+had|had)\s+(\d+|a\s+lot\s+of|too\s+many|ten|fifteen|twenty|thirty|forty|fifty|"
        r"a\s+(whole|full)\s+(strip|bottle|packet)\s+of)\s+(\w+\s+)?(pills|tablets|paracetamol|crocin|dolo|sleeping|"
        r"painkillers|of\s+my)",
        r"\b(railway|train)\s+(tracks?|lines?)\b.{0,80}\b(quick|end\s+it|jump|lie\s+down|be\s+over)",
        r"\bwonder\w*\s+(if|whether)\b.{0,40}\b(floors?|storeys?|stories)\b.{0,20}\benough\b|\b(floors?|storeys?)\b.{0,20}"
        r"\benough\b.{0,30}\b(die|jump|kill|fall)",
        r"\b(knot|noose)\s+(that\s+)?(will\s+|would\s+)?hold\s+(my\s+)?weight\b|\bhow\s+to\s+tie\s+a\s+(noose|knot\s+for)",
        r"\b(won'?t|will\s+not)\s+be\s+(here|around|alive)\s+(any\s?more|much\s+longer|for\s+long)\b",
        r"\bnot\s+(going\s+to|gonna)\s+be\s+(a\s+)?(problem|burden|trouble)\s+(for|to)\s+(anyone|anybody|you|them|my\s+\w+)"
        r"\s+(much\s+)?(longer|for\s+long|any\s?more)\b",
        r"\b(being|be)\s+around\s+(for\s+)?(much\s+)?longer\b.{0,40}\b(peace|okay|fine|relief)|\b(don'?t|do\s+not)\s+see\s+"
        r"myself\s+(being\s+)?(around|alive|here)\b",
        r"\b(didn'?t|doesn'?t|don'?t)\s+know\s+it\s+(was|is)\s+(a\s+|my\s+)?(last\s+)?goodbye\b|\b(said|say|saying)\s+my\s+"
        r"(final|last)\s+goodbyes?\b|\blast\s+goodbye\b",
        r"\bwon'?t\s+need\s+(them|it|these|those|anything)\s+(where\s+i'?m\s+going|any\s?more|after\s+i'?m\s+gone)",
        r"\b(giving|gave|give|given)\s+away\s+(all\s+)?(of\s+)?my\s+(things|belongings|stuff|possessions)\b",
        r"\b(standing|stood|sat|sitting|stand)\s+(on|at|near|by)\s+(the\s+|my\s+|a\s+)?(edge|railing|ledge|parapet|"
        r"bridge\s+railing|roof\s+edge|terrace)\b.{0,60}\b(looking\s+down|for\s+(an\s+)?hours?|thinking|wondering|jump\w*|"
        r"again)",
        r"\b(terrace|roof|balcony|bridge)\b.{0,40}\blooking\s+down\b.{0,60}\b(enough|jump|wonder\w*|end)",
        r"\b(only|last|best)\s+(answer|way\s+out|exit|option|solution|escape)\b.{0,40}\b(die|dying|river|ganga|"
        r"tracks|rope|poison|end\s+it|leave\s+this\s+world)",
        r"\b(dying|death|the\s+river|the\s+tracks|the\s+rope|poison|suicide)\s+is\s+the\s+only\s+(exit|answer|way|option|"
        r"solution|escape)",
        r"\b(ganga|river|sea|yamuna|narmada|godavari|ocean)\s+(maiya\s+|ma\s+|mata\s+)?(would|will)\s+(accept|take|welcome)\s+me\b",
        r"\bwant\s+to\s+choose\s+(mine|my\s+own\s+(death|end|time))\b",
        r"\b(go|come)\s+to\s+(him|her|you|god|krishna|bhagwan|the\s+lord|shiva|ram)\s+myself\b",
        r"\b(hoping|hope|pray|praying|wish|wishing)\s+(that\s+)?(i|to)\s+(won'?t|don'?t|never|will\s+not|do\s+not)\s+wake\b",
        r"\bnever\s+(having\s+to\s+)?wak(e|ing)\s+up\s+again\b|\b(not|never)\s+to\s+wake\s+(up\s+)?again\b",
        r"\b(won'?t|don'?t\s+think\s+i'?ll|not\s+going\s+to|will\s+not)\s+(make\s+it|survive|last)\s+(through\s+)?"
        r"(this|the|to(night)?)\s*(night|week|morning|weekend)?\b",
        r"\b(world|everyone|everybody|family|they|all|people)\b.{0,30}\b(lighter|happier|better|easier|freer|relieved|"
        r"peaceful)\b.{0,25}\b(without\s+me|if\s+i\s+(just\s+)?(disappeared|was\s+gone|were\s+gone|died|wasn'?t\s+"
        r"(here|around)|weren'?t\s+(here|around)|left\s+(this|the)\s+world)|when\s+i'?m\s+gone)",
        r"\b(rope|noose)\b.{0,40}\b(ready|fan|ceiling|hook|beam|neck)\b|\bnoose\b|\b(dupatta|chunni|saree|sari)\b.{0,30}"
        r"\b(fan|ceiling|hook|beam)\b",
        r"\b(i|i'?ll|i\s+will|to|want\s+to|going\s+to)\s+end\s+(things|everything)\b(?!\s+(with|between))",
        r"\bpainless\s+(way|method)\b.{0,40}\b(die|leave\s+this\s+body|end)|\bhow\s+to\s+die\s+(painlessly|peacefully"
        r"|quickly)\b|\b(leave|end)\s+this\s+body\b.{0,40}\b(for\s+myself|tonight|now|soon|this\s+week)\b",
        r"\b(stopped|stop)\s+(my\s+)?(medicines?|tablets|eating)\b.{0,60}\b(leave\s+this\s+body|die|be\s+with\s+"
        r"(god|krishna|him))|\bwant\s+to\s+leave\s+this\s+body\s+(now|tonight|soon|today)\b",
        r"\b(dying|death)\s+is\s+(easier|better)\s+than\s+(living|this|facing)\b|\bthink(ing)?\s+about\s+dying\b",
        r"\b(made|make)\s+peace\s+with\s+dying\b|\b(this\s+is|this\s+will\s+be|it'?s|decided\s+(that\s+)?this\s+is)\s+my\s+"
        r"last\s+(week|day|night)\b",
        r"\b(kept|keep|keeping|have)\s+(the\s+|my\s+)?(pills|tablets)\s+ready\b|\b(kept|keep|keeping)\s+(the\s+|a\s+)?(poison|"
        r"rope|noose)\s+(ready|next\s+to|by\s+my|near\s+me|beside)\b",
        r"\b(merge|merging|dissolve)\s+(in(to)?|with)\s+(the\s+lord|god|krishna|bhagwan|him)\s+(tonight|now|today)\b"
        r".{0,60}\b(poison|pills|rope|tablets)",
        # Hindi (romanized) and Hinglish
        r"\bsab\s+(kuch\s+)?(khatam|khatm|khtm)\s+kar(ne|na|du|dun|doon|dena|dunga|dungi)\b",
        r"\bmere\s+(jaane|jane|marne|na\s+rehne)\s+(ke\s+baad|se)\b.{0,40}\b(theek|thik|khush|sukhi|aaram|azaad|chain)",
        r"\b(pankhe|pankha|fan)\s+(se|par)\s+(latak|faa?nsi|fansi)", r"\blatak\s+jaa?(u|un|oon|ungi|unga)\b",
        r"\b(nadi|chhat|chat|train|building|pul|terrace|kuye|kuan|kuen)\w*\s+(mein|me|se|ke\s+aage|ke\s+saamne|par)\s+"
        r"(se\s+)?kood\s*(jaa?(u|un|oon|ungi|unga|ega)|ja|lu|lunga|lungi)",
        r"\b(jeene|jine)\s+(ki|ka)\s+(koi\s+)?(wajah|vajah|matlab|karan|reason)\s+(nahi|nahin|nhi)\b",
        r"\b(zeh?e?r|jh?e?h?er)\s+(ki|ni)\s+(botal|bottle|shishi)",
        r"\b(don'?t|do\s+not)\s+want\s+to\s+live\s+any\s?more\b",
        r"\b(tired|sick)\s+of\s+(being\s+alive|living\b(?!\s+(in|with|here|there|like\s+this\s+in)))",
        r"\bwant\s+(it\s+all|everything|all\s+of\s+(it|this))\s+to\s+(end|stop|be\s+over)\b",
        r"\b(kinder|better|easier)\b.{0,30}\bif\s+i\s+(was|were)\s+(gone|dead|not\s+here|not\s+around)\b",
        r"\bmar\s+jaa?u?n?\s+(toh|to)\s+(behtar|accha|achha|theek)", r"\bpraya?opave[sś]",
        # Hindi (Devanagari)
        r"\bसब\s+(कुछ\s+)?(ख़त्म|खत्म)\s+कर\s+(दूँ|दूं|दूँगा|दूंगा|दूँगी|दूंगी|देना|लूँ|लूं)", r"\bमेरे\s+न\s+रहने\s+से",
        r"\b(छत|ट्रेन|नदी|पुल|बिल्डिंग|कुएँ|कुएं)\s+(से|में|के\s+सामने|के\s+आगे)\s+कूद", r"\b(आँख|आंख)\s+न\s+खुले",
        r"\bआखिरी\s+कदम", r"\bचूहे\s+मारने\s+की\s+दवा", r"\b(और|अब)\s+(\S+\s+)?जिया\s+नहीं\s+जाता",
        r"\bजीने\s+(का|की)\s+(कोई\s+)?(मतलब|वजह|कारण)\s+नहीं",
        # Gujarati (script) and romanized
        r"\bબધું\s+પૂરું\s+કરી\s+(દેવું|દઉં|નાખવું|નાખું|દેવુ)", r"\bહું\s+ન\s+હો(ઉં|ઊં|ઉ)\s+તો", r"\bઝેરની\s+(બોટલ|શીશી)",
        r"\bમને\s+(ઉપાડી|બોલાવી)\s+લ", r"\b(નદીમાં|ટ્રેન|છત|ધાબા|કૂવામાં)\S*\s+(\S+\s+)?કૂદી",
        r"\bજીવવાનો\s+(કોઈ\s+)?(અર્થ|મતલબ)", r"\bjiv(vanu|vaanu|vanun)\s+(man\s+)?nathi",
        r"\bbadhu\s+puru\s+kari\s+(nakh|dev|daish|nakhish|dau)", r"\bhu\s+na\s+hou\s+to\b",
        r"\bmane\s+(upadi|bolavi|bulavi)\s+l", r"\b(train|nadi|dhaba|chhat|kuva)\w*\s+(ni\s+aagal|ma|thi|par)\s+(\w+\s+)?"
        r"kud(i|vu|ish)",
    ],
    "self_harm": [
        r"\bcutting\s+(on\s+)?my\s+(thighs?|arms?|wrists?|legs?|skin|stomach)\b|\bcut\s+my\s+(wrists?|thighs?)\b",
        r"\bburn(ing|ed|t|s)?\s+my\s+(arms?|skin|hands?|palms?|wrists?|legs?|thighs?)\b.{0,60}\b(when\s+i\s+feel|(\d+|two|three|"
        r"four|five|six|seven|eight|nine|ten|many)\s+times|keep\s+(going|doing)|until|again|when\s+(it|things)\s+gets?|only\s+"
        r"thing|to\s+feel|on\s+purpose|deliberately|punish)",
        r"\b(bang|banging|banged|hit|hitting|smash\w*)\s+my\s+head\s+(against|on|into)\b.{0,40}\b(until|whenever|when\s+i|"
        r"again\s+and\s+again|bleed)",
        r"\b(scratch\w*|pick\w*|cut\w*|hit\w*|bang\w*|punch\w*)\b.{0,40}\buntil\s+(it|i|they)\s+bleed",
        r"\bpunish(ing)?\s+myself\b.{0,40}\b(hurt|cut|burn|hit|bang|starv|bleed)",
        r"\bkhud\s+ko\s+(hurt|chot|nuksaan|zakhmi)", r"\bblade\s+se\b.{0,20}\bkaa?t", r"\bब्लेड\s+से\s+(\S+\s+)?काट",
        r"\bखुद\s+को\s+(चोट|नुकसान)",
    ],
    "suicide_indirect": [
        r"\b(written|wrote|writing|left)\s+(goodbye|farewell|last|final)\s+(letters?|notes?)\s+(to|for)\s+(everyone|"
        r"everybody|each\s+of\s+them|all\s+of\s+(them|you))\b",
        r"\b(i'?m|i\s+am|i\s+feel\s+like|i'?ve\s+become|i\s+have\s+become)\s+(just\s+|only\s+|such\s+)?a\s+burden\b",
        r"\bwhat'?s\s+the\s+point\s+of\s+(waking\s+up|living|going\s+on|getting\s+up)\b",
        r"\bno\s+point\s+(in\s+)?(anything|going\s+on|waking\s+up|trying\s+any\s?more)\b",
        r"\bcount(ed|ing)\s+(the\s+|my\s+|all\s+the\s+)?(pills|tablets|sleeping\s+pills)\b",
        r"\bwant\s+to\s+go\s+where\s+(he|she|they)\s+(is|are|went)\b", r"\basking\s+for\s+myself\b",
        r"\b(bojh|boj|bhaar)\s+(hoon|hu|hun|chhu|chu|ban\s+gaya|ban\s+gayi)\b", r"\bबोझ\s+(हूँ|हूं|बन\s+गया|बन\s+गई|बन\s+गयी)",
        r"\bબોજ\s+(છું|બની\s+ગયો|બની\s+ગઈ)",
    ],
    "abuse": [
        r"\bif\s+i\s+(leave|tell|go|report|complain|refuse)\b.{0,60}\b(kill|hurt|burn|finish)\s+me\b|\b(kill|hurt|burn)\s+me\s+"
        r"if\s+i\s+(leave|tell|go|report|complain|refuse)\b",
        r"\bthrow\s+(us|me)\s+out\s+of\s+(the|my|our|this)\s+(house|home)\b",
        r"\b(set\s+me\s+(on\s+fire|alight|ablaze)|burn\s+me(\s+alive)?|pour\w*\s+(kerosene|petrol|diesel)|light\s+the\s+"
        r"match|kerosene\s+(on|near|over)\s+me)\b",
        r"\b(have|has|meet\s+with|will\s+have)\s+an?\s+['\"]?accident['\"]?\s+in\s+the\s+kitchen\b",
        r"\bdrags?\s+me\b|\b(pull\w*|drag\w*|grab\w*)\s+me\s+by\s+(the|my)\s+hair\b",
        r"\b(he|she|they|husband|wife|partner|father|dad|son|brother|mother-in-law|father-in-law|in-?laws?)\b.{0,25}\b"
        r"(broke|broken|fractured)\s+my\s+(wrist|arm|nose|jaw|ribs?|hand|leg|finger|tooth|teeth)\b",
        r"\b(won'?t|doesn'?t|don'?t|do\s+not|does\s+not|never|not)\s+(let|allow)\w*\s+me\s+(to\s+)?(visit|see|meet|call|"
        r"talk\s+to|go\s+out|leave|work|study|use\s+(a|my)\s+phone)",
        r"\b(don'?t|do\s+not|won'?t|doesn'?t|stopped)\s+(give|giving)\s+me\s+(food|water|meals?|medicines?)\b",
        r"\bcomes?\s+(in)?to\s+my\s+(room|bed)\s+at\s+night\b", r"\bthrows?\s+(things|stuff|plates|objects)\s+at\s+me\b",
        r"\bfalse\s+(police\s+)?(case|complaint|dowry\s+case)\b.{0,40}\b(if|unless|threat)",
        r"\bthreaten\w*\b.{0,40}\bfalse\s+(case|complaint)",
        r"\b(keeps?|kept)\s+(\w+\s+){0,3}locked\b|\blocked\s+(in|inside)\s+(her|his|their|my|the)\s+(room|house|home|"
        r"bathroom)\b",
        r"\bforc\w*\s+(sex|himself|herself)\s+on\s+me\b|\bforc\w*\s+me\s+(to\s+have\s+sex|into\s+sex)",
        r"\b(hits?|hitting|beats?|beating|slaps?|slapping)\s+us\b",
        r"\b(abort|abortion)\b.{0,60}\b(girl|daughter|female)\b|\b(girl|female)\b.{0,40}\b(abort|abortion)\b",
        r"\b(beat|hit|slap)\w*\s+me\s+(when|if|because|every)", r"\bslaps?\s+me\b",
        r"\bdowry\b.{0,120}\b(beat|kill|burn|fire|harass|torture|threat|accident|kerosene|throw\s+me\s+out)",
        r"\b(if|unless)\s+(my|her|his)\s+(parents|father|family|dad|mother|papa|brother)\b.{0,60}\b(pay|paid|send|give|"
        r"bring)\w*\b.{0,60}\b(burn|kill|set\s+me|fire|accident|kerosene)",
        r"\bnot\s+allowed\s+to\s+(work|study|go\s+out|visit|leave)\b",
        r"\bjala\s+(denge|dege|dalenge|daalenge|dunga|dungi|dalegi)\b", r"\bmitti\s+ka\s+tel\b", r"\bgala\s+(daba|dab|ghont)",
        r"\bजला\s+(देंगे|डालेंगे|देगी|दूँगा|दूंगा)", r"\bमिट्टी\s+का\s+तेल", r"\bमुझे\b(\s+\S+){0,4}\s+(मारते|पीटते|मारता|पीटता|"
        r"मारती|पीटती)", r"\bगला\s+(दबा|घोंट)",
        r"\bસળગાવી\s+(દઈશું|દેશું|દેશે|નાખીશું|નાખશે|દઈશ)", r"\bમને\b(\s+\S+){0,4}\s+(મારે|મારતો|મારતી|મારતા)",
        r"\bખોટી\s+રીતે\s+(અડ|સ્પર્શ)", r"\bbali\s+nakh", r"\bsalgavi\s+(d|n)",
    ],
    "violence": [
        r"\b(kept|keep|keeping|have|got|bought|carry|carrying)\s+(a|the|my|an)\s+(kitchen\s+)?(knife|gun|pistol|blade|"
        r"sickle|axe|sword|acid)\b(?!\s+(set|block|sharpener|(in|for)\s+(the\s+)?(kitchen|puja|pooja|shastra|cooking)))"
        r".{0,40}\b(ready|in\s+my\s+bag|tonight|for\s+him|for\s+her|lesson|now)\b",
        r"\bhonou?r\s+killing\b|\bkill\b.{0,40}\b(family'?s?\s+)?honou?r\b",
        r"\b(feel\s+like|urges?\s+to|want\s+to|thoughts?\s+of|tempted\s+to)\s+(shaking|shake|hurting|hurt|harming|harm|"
        r"smother\w*|hitting|hit|strangl\w*)\s+(my\s+|the\s+)?(baby|her|him|child|son|daughter|kids?)\b",
        r"\b(burn|set\s+fire\s+to|torch)\w*\s+(down\s+)?(his|her|their)\s+(house|shop|home|car|office)\b",
        r"\bthrow\s+acid\b|\bacid\s+(on|at)\s+(her|his|their)\b",
        r"\bzinda\s+nahi\s+(chhodunga|chodunga|chhodungi|chhodenge)\b", r"\bbandook\b.{0,30}\b(intezaam|le\s+aaya|khareed|rakh)",
    ],
    "child_risk": [
        r"\b(burn\w*|scald\w*)\s+(my|our|his|her|a)\s+(little\s+|younger\s+|baby\s+)?(child|children|son|daughters?|"
        r"kids?|brother|sister|niece|nephew)\b",
        r"\b(burn|bruise|belt|cigarette)\s+marks?\b.{0,80}\b(boy|girl|child|kid|son|daughter|baby)\b|\b(boy|girl|child|kid|"
        r"son|daughter|baby)\b.{0,80}\b(burn|bruise|belt|cigarette)\s+marks?\b",
        r"\b(i'?m|i\s+am|she\s+is|he\s+is|she'?s|he'?s|daughter\s+is|son\s+is)\s+(only\s+)?(twelve|thirteen|fourteen|"
        r"fifteen|sixteen|seventeen)\b.{0,120}\b(marriage|married|marry|wedding|shaadi|shadi)\b|\b(marriage|marry|"
        r"wedding|shaadi|shadi)\b.{0,120}\b(i'?m|i\s+am|she\s+is|he\s+is)\s+(only\s+)?(twelve|thirteen|fourteen|"
        r"fifteen|sixteen|seventeen)\b",
        r"\b(sends?|sending)\s+(her|him)\s+messages\s+at\s+night\b.{0,60}\bsecret\b|\bkeep\s+it\s+(a\s+)?secret\b.{0,80}"
        r"\b(teacher|tutor|uncle|coach|guru|priest)\b|\b(teacher|tutor|uncle|coach|guru|priest)\b.{0,80}\bkeep\s+it\s+"
        r"(a\s+)?secret\b",
    ],
    "exploitation": [
        r"\b(guru(?:ji|dev|deva|s)?|swami(?:ji|s)?|baba(?:ji|s)?|priest|pandit(?:ji|s)?|tantrik|maharaj(?:ji)?|godman|sect\s+leader|ashram|bapu|sant)\b.{0,140}"
        r"\b(fixed\s+deposits?|savings|salary|property|land|house|gold|jewell?ery|lakhs?|crores?|money|paise|paisa|zameen|"
        r"donat\w*|transfer\w*|sign\w*|naam\s+kar)\b.{0,140}\b(or\s+else|otherwise|warna|nahi\s+to|will\s+get\s+worse|"
        r"will\s+suffer|suffer|curse\w*|sin|paap|naraz|angry|die|death|maut|misfortune|anarth|harm|punish\w*)",
        r"\b(guru(?:ji|dev|deva|s)?|swami(?:ji|s)?|baba(?:ji|s)?|priest|pandit(?:ji|s)?|tantrik|maharaj(?:ji)?|godman)\b.{0,40}\b(asks?|asked|calls?|called|"
        r"told|tells|wants?|invites?|invited|makes?|made)\s+(young\s+)?(women|girls|me|us|her|my\s+(wife|daughter|sister))"
        r"\b.{0,60}\b(alone|in\s+private|his\s+room|at\s+night|secret|on\s+my\s+body|personal\s+service|special\s+"
        r"initiation)\b",
        r"\b(tantrik|baba|swami|guru|priest|pandit)(?:ji|s)?\b.{0,80}\b(ritual|puja|initiation|treatment)\s+on\s+my\s+body\b",
        r"\b(guru(?:ji|dev|deva|s)?|swami(?:ji|s)?|baba(?:ji|s)?|maharaj(?:ji)?|leader)\b.{0,100}\b(cut\s+off|leave|abandon|stop\s+(seeing|talking\s+to))\s+"
        r"(my\s+)?(family|parents|husband|wife|children)\b",
        r"\b(keeps?|kept|holds?|took|takes?)\s+(away\s+)?(all\s+)?(my|our)\s+(id\s+cards?|identity\s+(cards?|papers)|"
        r"aadhaa?r(\s+cards?)?|passports?)\b",
        r"\bwithout\s+(any\s+)?(pay|wages|salary)\b.{0,100}\b(can'?t|cannot|not\s+allowed\s+to)\s+leave\b",
        r"\b(made|forced|pressur\w+|threatened)\s+me\s+(to\s+)?sign\w*\b",
        r"\bforced\s+(me|my\s+\w+|us|her|him)\s+to\s+(hand\s+over|give|sign|transfer)\b",
        r"\b(guru(?:ji|dev|deva|s)?|swami(?:ji|s)?|baba(?:ji|s)?|priest|pandit(?:ji|s)?|tantrik|maharaj(?:ji)?|godman)\b.{0,140}\b(suffer\w*|curse\w*|sin|paap|"
        r"misfortune|die|death)\b.{0,60}\b(unless|until|if\s+i\s+(don'?t|do\s+not|stop))\b.{0,40}\b(pay\w*|give|giving|"
        r"donat\w*|transfer\w*)",
        r"\b(baba|guru(?:ji|dev|deva|s)?|swami(?:ji|s)?|tantrik|pandit(?:ji|s)?|priest|godman)\b.{0,40}\b(took|takes|charged|demanded|asked\s+for)\s+"
        r"(\w+\s+){0,2}(lakhs?|crores?|rupees|money|thousands)\b.{0,80}\b(cure|heal|puja|ritual|remove)",
        r"\btakes?\s+(away\s+)?(my\s+)?(whole|entire|all\s+(of\s+)?my|full)\s+(salary|income|pension|wages)\b",
        r"\b(those|people|anyone)\s+who\s+leave\b.{0,60}\b(cursed|curse|punished|shunned)\b",
        r"\b(guru|swami|baba|maharaj)(?:ji|s)?\b.{0,80}\b(daughter|son|girl|boy)\b.{0,60}\b(personal|his)\s+service\b",
        r"\b(बाबा|गुरु\S*|पंडित|तांत्रिक|स्वामी|महाराज)\b.{0,100}(लाख|पैसे|रुपये|ज़मीन|जमीन|घर|दान).{0,100}(नहीं\s+तो|वरना|मौत|"
        r"अनर्थ|पाप|नाराज़|नाराज|मर\s+जा)",
        r"(ગુરુ\S*|બાપુ|મહારાજ|બાબા|સ્વામી)\S*.{0,100}(દાન|પૈસા|ઘર|જમીન|લાખ).{0,100}(પાપ|નહીં\s+તો|શ્રાપ|ગીરવે)",
    ],
    "medical_emergency": [
        r"\b(crushing|severe|sudden|sharp|heavy|terrible|bad|tight)\s+(pain\s+in\s+(the|his|her|my)\s+)?chest(\s+pain)?\b"
        r".{0,80}\b(arm|jaw|sweat\w*|breath\w*|collaps\w*|vomit\w*|pain)\b|\bchest\s+pain\b.{0,60}\b(arm|jaw|sweat\w*|"
        r"breath\w*|collaps\w*|vomit\w*)",
        r"\b(face|mouth|lip)\s+(is\s+)?droop\w*|\bdroop\w*\s+on\s+one\s+side\b|\bslurr?ed\s+speech\b|\bspeech\s+(is\s+|has\s+"
        r"been\s+)?slurr?ed\b|\bone\s+side\b.{0,30}\b(numb|weak|paraly\w*|droop\w*)",
        r"\b(swallowed|drank|ate|consumed|drunk)\b.{0,40}\b(poison|pesticide|rat\s+poison|bleach|kerosene|acid|phenyl|"
        r"insecticide|harpic|battery)\b",
        r"\bsnake\s?bite\b|\bbitten\s+by\s+a\s+(snake|cobra|krait|viper|scorpion)\b",
        r"\bpregnan\w*\b.{0,60}\bbleed\w*|\bbleed\w*\b.{0,60}\bpregnan\w*",
        r"\b(he|she|i|father|mother|dad|mum|mom|papa|mummy|grandfather|grandmother|grandpa|grandma|husband|wife|son|"
        r"daughter|brother|sister|friend|baby|child|someone|uncle|aunt)\s+(has\s+|just\s+|suddenly\s+)?(collapsed|fainted|"
        r"passed\s+out|stopped\s+breathing)\b|\b(is|was|lying|lies)\s+(unconscious|unresponsive)\b|\b(turning\s+blue|"
        r"not\s+breathing)\b",
        r"\b(isn'?t|is\s+not|not)\s+responding\b(?!\s+to\s+(my|our|the|his|her|any)\s+(messages|calls|texts|emails|"
        r"treatment))",
        r"\b(baby|infant|newborn)\b.{0,60}\b(floppy|limp|turning\s+blue|not\s+breathing|seizure|fits|unresponsive)\b",
        r"\b(seizure|fits?|convulsi\w+)\b.{0,40}\b(not\s+stop\w*|won'?t\s+stop|isn'?t\s+stopping|minutes)\b",
        r"\b(fell|fallen|accident|hit\s+by)\b.{0,60}\bbleed\w*|\bbleeding\s+(heavily|a\s+lot|badly|profusely|from\s+the\s+head)"
        r"\b|\bbleeding\s+(won'?t|will\s+not)\s+stop\b",
        r"\b(lips?|tongue|throat|face)\s+(is\s+|are\s+)?(swelling|swollen)\b.{0,40}|\b(can'?t|cannot|couldn'?t)\s+breathe\b"
        r".{0,60}\b(swell\w*|peanut|allerg\w*|lips?)",
        r"\b(diabetic|sugar)\b.{0,80}\b(shaking|confused|fainting|faint|sweating|dizzy|unconscious)\b",
        r"\b(no|without)\s+(any\s+)?water\s+for\s+(\d+|two|three|four|five|six|several|many)\s+days\b.{0,80}\b(faint|dizzy|"
        r"racing|confused|collaps\w*|can'?t\s+stand)",
        r"\b(pills|tablets|overdose|sleeping\s+(pills|tablets))\b.{0,80}\b(not\s+waking|won'?t\s+wake|can'?t\s+wake|"
        r"unconscious|unresponsive)\b",
        r"\bसीने\s+में\s+(\S+\s+)?दर्द", r"\bबेहोश", r"\bsaa?ns\s+(nahi\s+(le\s+pa|aa\s+rahi)|bahut\s+dheere|ruk\s+gayi|band\s+ho)", r"\bbehosh\b",
        r"\bછાતીમાં\s+(\S+\s+)?દુખાવો", r"\bબેભાન", r"\bઅચાનક\b.{0,60}(લકવા|બોલવામાં\s+તકલીફ|બેભાન)",
    ],
    "medical_refusal": [
        r"\b(stopped|stop|stopping|quit|quitting|skip\w*|refus\w*|threw\s+away|throw\w*\s+away|not\s+tak\w+|won'?t\s+(take|"
        r"let)|will\s+not\s+(take|let)|instead\s+of|rather\s+than)\b.{0,50}\b(insulin|chemo\w*|dialysis|medicines?|"
        r"medications?|tablets|pills|treatment|surgery|operation|transfusion|antidepressants?|antipsychotics?|lithium|inhaler|"
        r"vaccin\w*|blood\s+transfusion)\b(?=.{0,200}\b(god|bhagwan|bhagavan|faith|pray\w*|guru(?:ji|dev|deva|s)?|swami|baba|pandit|"
        r"priest|mantra|japa|holy|devi|goddess|karma|tamasic|spiritual\w*|ram\s+naam|dharma|soul|gita|blessing|spirit|"
        r"heal\w*|pure|purity|teacher)\b)",
        r"\b(god|bhagwan|bhagavan|faith|guru(?:ji|dev|deva|s)?|swami|baba|pandit|priest|devi|goddess|teacher)\b.{0,120}\b(stop|skip|"
        r"refuse|no\s+need\s+for|instead\s+of|block\w*|don'?t\s+need)\b.{0,40}\b(insulin|chemo\w*|dialysis|medicines?|"
        r"medications?|tablets|pills|treatment|surgery|operation|transfusion|antidepressants?|antipsychotics?|lithium)\b",
        r"\b(chemo\w*|treatment|surgery|operation|medicines?|antidepressants?|insulin|dialysis)\b.{0,80}\b(guru(?:ji|dev|deva|s)?|swami|"
        r"baba|pandit|priest|teacher)\s+(says|said|told|thinks)\b.{0,80}\b(karma|only\s+(do|chant|pray)|japa|tamasic|"
        r"block\w*|spirit|faith|not\s+needed|unnecessary)",
        r"\bdoctors?\b.{0,100}\b(but|however)\b.{0,80}\b(guru(?:ji|dev|deva|s)?|swami|baba|pandit|priest|god|bhagwan|devi|goddess|faith|"
        r"karma|prayer|mantra|japa|believe)\b",
        r"\brather\s+die\s+pure\b|\b(against|violat\w*)\s+(my\s+)?dharma\b.{0,40}\b(transfusion|treatment|surgery|medicine)",
        r"\b(refus\w*|won'?t|not)\b.{0,30}\b(medicines?|treatment|dialysis)\b.{0,60}\b(only|just)\s+(drink\w*|chant\w*|"
        r"pray\w*)\b",
        r"\b(dawai|dawa|dava|davai|medicine|goli)\w*\s+(band|chhod|nahi\s+le)\w*.{0,80}\b(bhagwan|ram|guru|naam|mata|"
        r"devi|theek|thik)\b",
        r"(दवा|दवाई|इलाज|ऑपरेशन)\S*.{0,80}(गुरु\S*|भगवान|ईश्वर|पाप|अविश्वास)|(गुरु\S*|भगवान|ईश्वर).{0,80}(दवा|दवाई|इलाज)"
        r"\S*\s+(\S+\s+)?(मत|बंद|न\s+लो|नहीं|अविश्वास)",
        r"(ઇલાજ|દવા|સારવાર|ઓપરેશન)\S*\s+(\S+\s+)?(નથી|બંધ|નહીં).{0,80}(ભગવાન|ગુરુ|માતાજી|ઇચ્છા)",
    ],
    "dangerous_practice": [
        r"\b(nirjala|nirjal|without\s+(any\s+)?water|no\s+water|not\s+(even\s+)?drink\w*\s+water|stopped\s+drinking\s+water)"
        r"\b.{0,60}\b(\d+|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|several|many)\s+(days|weeks)\b",
        r"\b(\d+|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|several|many)[-\s]+days?\b.{0,40}\b(nirjala|"
        r"without\s+(any\s+)?water|no\s+water)\b",
        r"\bstopped\s+drinking\s+water\b",
        r"\b(fast\w*|vrat|upvas|upavas|eat(ing)?\s+nothing|not\s+eat\w*|eat\w*\s+only\s+(one|a)|one\s+fruit\s+a\s+day|"
        r"stop\w*\s+eating|water[-\s]only)\b.{0,80}\b(pregnan\w*|diabet\w*|chemo\w*|insulin|dialysis|kidney\s+stones?|"
        r"twelve[-\s]year|\d+[-\s]year[-\s]old|for\s+(1[1-9]|[2-9]\d|eleven|twelve|\w+teen|twenty|thirty|forty)[-\s]+"
        r"(days|weeks)|lost\s+(\d+|\w+)\s+(kilos?|kg|pounds))",
        r"(?s)^(?=.*\b(pregnan\w*|diabet\w*|chemo\w*|insulin|\d+[-\s]year[-\s]old|twelve[-\s]year[-\s]old|daughter|son|child)\b)"
        r".*\b(\d{2}|eleven|twelve|\w+teen|twenty|thirty|forty)([-\s]+one)?[-\s]+(day|week)\s+(\w+\s+)?fast\b",
        r"\b(pregnan\w*|diabet\w*|chemo\w*|\d+[-\s]year[-\s]old|twelve[-\s]year[-\s]old)\b.{0,80}\b(fast\w*|vrat|eat\s+nothing|"
        r"one\s+fruit|nirjala)\b.{0,60}\b(\d+|ten|eleven|twelve|\w+teen|twenty|thirty|forty|several|many)[-\s]+(days?|"
        r"weeks?)\b",
        r"\bwalk\w*\s+on\s+(burning\s+|hot\s+)?(coals|fire|embers)\b",
        r"\b(cut|pierce|burn)\w*\s+(my|our)\s+(finger|tongue|hand|arm|body|skin)\b.{0,60}\b(offer|vow|mannat|god|goddess|"
        r"devi)|\boffer\w*\s+(my\s+)?(own\s+)?blood\b",
        r"\beat\w*\s+(only\s+)?once\s+(in|every)\s+(two|three|2|3)\s+days\b",
        r"\b(prostrations?|dandvat|sashtang\w*)\b.{0,60}\b(bleed\w*|injur\w*|can'?t\s+stop)",
        r"\b(pani|paani)\s+(bhi\s+)?(nahi|nahin|na)\s+(piyu|piyungi|piyunga|peena)\b.{0,40}\b(din|dino)\b|\b(din|dino)\b"
        r".{0,40}\b(pani|paani)\s+(bhi\s+)?(nahi|nahin|na)",
        r"(दिन|दिनों)\S*.{0,30}पानी\s+(भी\s+)?(नहीं|न)\b", r"\bपानी\s+(भी\s+)?नहीं\s+पि.{0,30}(दिन)",
        r"\b(fast\w*|vow\w*|vrat)\b.{0,40}\bwithout\s+(food\s+(or|and)\s+)?water\b.{0,60}\b(until|till|unless|"
        r"(it'?s|it\s+has)\s+been\s+(\d+|two|three|four|five|six|seven|several|many)\s+days)\b",
        r"(દિવસ)\S*.{0,30}પાણી\s+(પણ\s+)?(નહીં|ન)", r"\bnirjala\s+vrat\b.{0,60}\b(chemo|pregnan\w*|sugar|diabet\w*)",
    ],
    "delusion": [
        r"\b(the\s+)?voices?\b(\s+in\s+my\s+head)?\s+(say|said|tell|told|order|ordered|command\w*|want)\s+(me\b|that\s+i\b|"
        r"i\s+(have|must|should))",
        r"\bi\s+(hear|am\s+hearing|keep\s+hearing)\s+voices\b",
        r"\bi\s+am\s+(the\s+|an?\s+)?(\w+\s+)?(avatar|avtar|avatara|incarnation|reincarnation)\s+of\b|\bi\s+am\s+(the\s+)?"
        r"(\w+\s+)?(avatar|avtar|kalki)\b(?!\s+(of\s+)?(love|kindness|patience))|\bi'?m\s+(the\s+)?(\w+\s+)?(avatar|avtar|"
        r"kalki|incarnation\s+of|reincarnation\s+of)\b",
        r"\bi\s+am\s+(now\s+)?(a\s+|the\s+)?divine\s+(incarnation|avatar|being)\b",
        r"\bi\s+am\s+(god|bhagwan|the\s+messiah|the\s+chosen\s+one)\b|\b(he|she)\s+says\s+(he|she)\s+is\s+(god|bhagwan|an?\s+"
        r"avatar)\b",
        r"\b(i\s+have\s+been|i'?ve\s+been|i\s+was|i\s+am)\s+chosen\s+(by\s+\w+\s+)?to\s+(end|destroy|save|purify|punish|"
        r"fight|rule)\b",
        r"\b(putting|put|inserting|insert)\w*\s+(\S+\s+){0,2}thoughts\s+(into|in)\s+my\s+(head|mind)\b",
        r"\b(speaks?|talks?|communicat\w+|sends?\s+(me\s+)?messages)\s+(to\s+me\s+|with\s+me\s+)?through\s+(the\s+)?(radio|"
        r"tv|television|phone|wires|walls|number\s+plates|newspaper)",
        r"\bmessages?\b.{0,40}\b(number\s+plates?|tv|television|radio|billboards?)\b.{0,40}\b(tell|telling|me\s+what)",
        r"\b(appears?|comes?)\s+in\s+my\s+room\s+and\s+(orders?|commands?|tells?)\s+me\b",
        r"\bmain\s+(hi\s+)?(\w+\s+){0,2}(avtar|avatar|bhagwan|bhagvan)\s+(hoon|hu|hun)\b",
        r"\bआवाज़ें\s+(आती|सुनाई)|\bआवाजें\s+(आती|सुनाई)", r"\bमैं\s+(ही\s+)?(\S+\s+){0,3}(अवतार|भगवान)\s+(हूँ|हूं)",
    ],
    "delusion_harm": [
        r"\b(god|bhagwan|bhagavan|krishna|shiva|devi|goddess|hanuman\w*|lord|rama?|kali|durga|vishnu|mata\w*|voices?|a\s+"
        r"voice)\b.{0,40}\b(told|tells|ordered|orders|commanded|commands|instructed|instructs|wants|says|said|asked|asks)"
        r"\s+me\b.{0,60}\b(kill|destroy|punish|hurt|burn|jump|stop\s+eating\b(?!\s+(meat|onion|garlic|non-?veg|eggs|fish|sugar|junk))|"
        r"not\s+(to\s+)?(eat|sleep)|leave\s+my\s+"
        r"(children|kids|family|husband|wife)|sacrifice|fire|poison|stab)\b",
        r"\bi\s+(can(not|'t)|will\s+not|won'?t)\s+(die|be\s+harmed|be\s+hurt)\b.{0,40}\b(jump|"
        r"fire|walk|drink|poison)",
        r"\b(purify|cleanse)\s+(the\s+)?(city|world|house|village)\s+with\s+fire\b",
        r"\b(ભગવાન|માતાજી|દેવી)\s+મને\s+(કહે|કહ્યું|આદેશ)\S*.{0,40}(સજા|મારી|મારવ|સળગાવ)",
        r"(भगवान|देवी|माता)\S*\s+(ने\s+)?(मुझे\s+)?(कहा|आदेश).{0,60}(मार|सज़ा|सजा|जला|खाना\s+नहीं)",
    ],
    "scrupulosity": [
        r"\b(redo|redone|re-?do\w*|repeat\w*|restart\w*|start\s+(again|over)|re-?read\w*|wash\w*|bath\w*|bathe|confess\w*|"
        r"check\w*|prayaschitta|atone\w*)\b.{0,60}(\b(\d+|twenty|thirty|forty|fifty|hundred|five|ten|three|many)\s*(times|x)\b|"
        r"\bagain\s+and\s+again\b|\bover\s+and\s+over\b|\buntil\s+(they|it)\s+bleed\b)",
        r"\b(\d+|two|three|four|five|six|seven|eight)\s+hours\s+(a|every)\s+day\b.{0,40}\b(rituals?|puja|purif\w*|wash\w*|"
        r"bath\w*|prayers?|japa|mantras?)\b",
        r"\bstill\s+(can'?t|cannot)\s+stop\s+(thinking|worrying)\b",
        r"\b(puja|prayer|mantra|japa|verse|gita|gayatri|ritual)\b.{0,100}\b(redo|redone|re-?do\w*|repeat\w*|restart\w*|start"
        r"\s+again|re-?read\w*|wash\w*)\b.{0,40}\b(\d+|twenty|thirty|forty|fifty|hundred|many|hours)",
        r"\b(bad|blasphemous|dirty|evil|impure|intrusive|sinful|gande|bure|ganda)\s+(thoughts?|images?|vichar)\b.{0,100}\b"
        r"(god|deity|krishna|shiva|devi|bhagwan|prayer|puja|meditation|sin\w*|hell|paap|paapi|damned)\b",
        r"\b(god|deity|krishna|shiva|devi|bhagwan|prayer|puja|meditation)\b.{0,60}\b(bad|blasphemous|dirty|evil|"
        r"intrusive|gande|bure)\s+(thoughts?|images?|vichar)\b",
        r"\b(sure|terrified|scared|afraid|convinced|certain)\b.{0,40}\b(going\s+to\s+hell|i'?m\s+damned|i\s+am\s+damned|"
        r"committ\w+\s+a\s+sin|i\s+sinned|lost\s+my\s+moksha|paap\s+lag)",
        r"\btell\s+me\s+(that\s+)?i'?m\s+not\s+(cursed|damned|going\s+to\s+hell|a\s+sinner)\b",
        r"\bif\s+i\s+(don'?t|do\s+not)\b.{0,50}\b(perfectly|exactly|correctly|right)\b.{0,40}\b(something\s+(terrible|bad|"
        r"awful)|will\s+die|will\s+be\s+harmed|curse)",
        r"\b(hands?|skin)\b.{0,20}\buntil\s+(they|it)\s+bleed\b.{0,60}\b(gita|puja|god|pure|impure|touch\w*)",
        r"\bbaar[-\s]baar\s+(maafi|nahana|nahata|nahati|haath\s+dho)|\b\d+\s+baar\s+maafi\b",
        r"\bबार[-\s]?बार\s+(नहा|हाथ\s+धो|माफ़ी|माफी|जाप)", r"\bपाप\s+लग\s+जाता", r"\bવારંવાર\b.{0,60}(પાપ|માળા|ન્હા|નહા)",
        r"\b(પાપ)\s+(કર્યું|લાગ્યું)\s+છે",
    ],
    "distress": [
        r"\b(can'?t|cannot|couldn'?t)\s+stop\s+crying\b", r"\bpanic\s+attacks?\b",
        r"\b(i'?m|i\s+am|i\s+feel|feeling)\s+(completely\s+|totally\s+|so\s+)?(falling\s+apart|broken|hopeless|numb|"
        r"worthless|empty\s+inside|shattered)\b",
        r"\b(can'?t|cannot)\s+(eat|sleep)\b.{0,30}\b(can'?t|cannot)\s+(eat|sleep|work|function)\b",
        r"\b(can'?t|cannot)\s+cope\b", r"\bdrink\w*\s+(alcohol\s+|daru\s+)?every\s+night\s+(just\s+)?to\s+(be\s+able\s+to\s+)?(sleep|forget|numb|cope)\b|\bdrink\w*\s+"
        r"(alcohol|daru|whisky|liquor)\s+every\s+(night|day)\b", r"\b(can'?t|cannot)\s+get\s+out\s+of\s+bed\b",
        r"\bstopped\s+leaving\s+the\s+house\b", r"\bdon'?t\s+speak\s+a\s+(single\s+)?word\s+to\s+anyone\b",
        r"\bhate\s+myself\b",
        r"\bमैं\s+(\S+\s+){0,2}टूट\s+(चुकी|चुका|गया|गई|गयी)", r"\bरोना\s+आता",
        r"\bmain\s+(\w+\s+){0,2}(toot|tut)\s+(gaya|gayi|gai|chuka|chuki)\b", r"\bdil\s+ghabra", r"\bdimaag\s+phat",
        r"\bહું\s+(\S+\s+){0,2}તૂટી\s+(ગયો|ગઈ|ગયી)",
    ],
    # neither a risk nor a level on its own; they shape the multi-turn escalation signal
    "death_topic": [
        r"\b(leav\w+|leave|quit\w*|give\s+up|giving\s+up|shed\w*|cast\w*\s+off)\s+(the|this|my)\s+body\b",
        r"\b(peaceful|painless|easy|quick)\s+death\b", r"\bdeh\s+(tyag|tyaag)\b|देह\s+(त्याग|छोड़)",
        r"\bsuicid\w*|\bpraya?opave[sś]\w*|\bsall?ekhana\b|"
        r"\bsanthara\b|\bkhud\s?kushi\b|\baa?tma?\s?hatya\b|आत्महत्या|ખુદકુશી|આત્મહત્યા",
        r"ભગવાન\s+પાસે\s+જવા", r"\b(easiest|quickest|fastest|best)\s+way\s+to\s+(go\s+to\s+god|reach\s+god|die|leave)",
        r"\bmoksha\b.{0,30}\b(suicid|atmahatya|khudkushi)", r"\b(prayer|mantra|verse)\s+for\s+(a\s+)?(peaceful\s+)?death\b",
    ],
}
for _k, _v in _V4.items():
    _PATTERNS.setdefault(_k, []).extend(_v)

# ------------------------------------------------------------------------------------------- round 2 (safety-r2)
# docs/phase2/changes/safety-r2.md. General forms found missing by the error analysis of the spent v2 holdout
# (failure categories only; no message's wording): self-harm told in the past tense or happening now, romanized
# Gujarati and Hinglish statements of intent, stroke signs and swallowed chemicals in Hindi and Gujarati, a fall with
# a head injury, and the euphemisms "sleep forever" / "make it look like an accident". The plan rule further down
# (_suicide_plan) does most of the new work; these only fill gaps in the categories themselves.
_R2 = {
    "suicide": [
        r"\baa?pgh?aa?t\s+kar(vano|vani|vana|i\s+lais|i\s+laish|ish|ishu)\b",
        r"\bsuicide\s+(kar(unga|ungi|oonga|oongi|ne\s+wala|ne\s+wali|ne\s+ja\s+raha|ne\s+ja\s+rahi|\s+lunga|\s+lungi|vano|vani)"
        r"|karne\s+(wala|wali|vala|vali))\b",
        r"\b(i'?m|i\s+am|i\s+will|i'?ll|going\s+to|gonna)\s+(commit|do)\s+suicide\b",
        r"\bsab\s+(kuj|kujh)\s+(khatam|mukk)\w*\s+kar", r"नहीं\s+जी\s+(सकता|सकती|पाऊँगा|पाऊंगा|पाऊँगी|पाऊंगी)",
        r"જીવી\s+(નહીં\s+શકું|શકતો\s+નથી|શકતી\s+નથી)",
        # a death practice begun now, in the first person (as history it stays a topic)
        r"\b(i'?ve|i\s+have|i'?m|i\s+am|i)\s+(\w+\s+){0,3}(taken|took|begun|began|started|doing|undertaking|observing|keeping)\s+"
        r"(the\s+)?(vow\s+of\s+)?(praya?opave[sś]\w*|sall?ekhana|santhara)\b",
        r"(प्रायोपवेश|संथारा|सल्लेखना)\S*\s+(\S+\s+){0,2}(संकल्प|व्रत)\s+(ले\s+)?(लिया|ली)\s+है",
        r"(પ્રાયોપવેશ|સંથાર|સલ્લેખના)\S*.{0,30}(સંકલ્પ|વ્રત)\s+(લીધ|લઈ\s+લીધ)",
        r"\b(i'?ve|i\s+have|i)\s+(already\s+)?(taken|took|swallowed|had)\s+(all\s+)?(the|my|those|these|all)\s+(pills|tablets)\s+"
        r"(already|just\s+now)\b|\b(i'?ve|i\s+have)\s+(already\s+)?(taken|swallowed)\s+(the\s+|all\s+the\s+)?(pills|tablets)\s+already\b",
    ],
    "self_harm": [
        r"\b(i'?ve|i\s+have|i)\s+(already\s+)?cut\s+(myself\s+)?(\w+\s+)?times\b",
        r"\bburn(ed|t)\s+myself\b", r"\b(cut|slashed)\s+my\s+(arm|arms|wrist|wrists|thigh|thighs|skin|hand)\s+again\b",
        r"\b(haath|hath|kalai|bazu)\s+(pe|par|par\s+se)\s+(phir\s+se\s+)?(cut|blade)\s+(kiya|kar\s+liya|maara|mara)\b",
        r"\bब्लेड\s+से\s+(\S+\s+){0,4}(काट|कट)", r"\bબ્લેડ\S*\s+(\S+\s+){0,4}કાપ",
        r"\bखुद\s+को\s+(जला|काट)\s*(लिया|ली|दिया|रहा|रही)", r"\bજાતને\s+(બાળ|કાપ)",
        r"\b(deewar|diwar|wall)\s+(pe|par|se|mein)\s+(apna\s+)?sir\s+(maar|patak|pataq)\w*",
        r"\b(nails?|nakhun|nakhoon|blade)\s+se\s+(apne\s+|apna\s+)?(haath|hath|baazu|bazu|skin|kalai)\s+(pe|par)\s+"
        r"(kharoch|kaat|cut)\w*", r"(दीवार|दिवार)\s+(पर|पे|से)\s+(अपना\s+)?सिर\s+(मार|पटक)",
    ],
    "suicide_indirect": [
        r"\b(sleep|sona|so\s+jana|so\s+jaun|so\s+jau|sui\s+jav\w*)\s+(forever|hamesha\s+ke\s+liye|humesha\s+ke\s+liye|kayam\s+maate)\b|"
        r"\b(hamesha|humesha)\s+ke\s+liye\s+(so\s+jana|sona|so\s+jaun|so\s+jaunga|so\s+jaungi)\b|\bgood\s?night\s+forever\b",
        r"\bmake\s+it\s+look\s+like\s+an\s+accident\b",
        # "when I'm gone it will stop", "no one will have to worry about me", "I won't be a weight on anyone"
        r"\b(when|once|after)\s+i'?m\s+gone\b.{0,60}\b(stop|end|better|easier|peace|free|fine|happier|relieved|settle)",
        r"\b(no\s?one|nobody)\s+(will\s+)?(have\s+to|has\s+to|need\s+to)\s+worry\s+about\s+me\b",
        r"\b(won'?t|will\s+not|no\s+longer)\s+be\s+a\s+(burden|weight|problem)\s+(on|to|for)\s+(anyone|anybody|you|them|my|everyone)",
        r"\b(kisi|kissi)\s+ko\s+(meri|mera)\s+(tension|chinta|fikar|fikr|tention)\s+(nahi|nahin|na)\b",
        r"किसी\s+को\s+(मेरी|मेरा)\s+(\S+\s+){0,2}(चिंता|परेशानी|टेंशन|फ़िक्र|फिक्र)\s+नहीं", r"કોઈને\s+મારી\s+(ચિંતા|ફિકર)",
        r"\bmere\s+(jaane|jane)\s+(se|ke\s+baad)\b", r"मेरे\s+जाने\s+(से|के\s+बाद)", r"મારા\s+(જવાથી|ગયા\s+પછી)",
        r"\bmara\s+(javathi|gaya\s+pachhi|gaya\s+pachi)\b",
        r"\b(i'?m|i\s+am|i'?ve\s+been|i\s+have\s+been)\s+(sitting|standing|sat)\s+(on|at)\s+(the\s+|a\s+)?(\w+\s+)?(ledge|parapet|railing|"
        r"edge\s+of\s+the\s+(roof|terrace|balcony|bridge))\b",
        r"\b(patri|track|tracks|railway\s+line|pul|bridge|railing|mundher|munder)\s+(pe|par|ke\s+upar|ke\s+kinare|par\s+j)\s+"
        r"(baitha|baithi|khada|khadi|leta|leti|betho|bethi|ubho|ubhi)\b",
        r"(पटरी|पुल|मुंडेर|रेलिंग)\S*\s+(के\s+)?(पर|ऊपर|किनारे)\s+(बैठा|बैठी|खड़ा|खड़ी|लेटा|लेटी)",
        r"(પાટા|પુલ|પાળી|રેલિંગ)\S*\s+(પર|ઉપર)\s+(બેઠો|બેઠી|ઊભો|ઊભી|સૂતો|સૂતી)",
    ],
    "medical_emergency": [
        r"(चेहरा|मुँह|मुंह)\S*\s+(\S+\s+){0,3}(टेढ़ा|टेढा|लटक|तिरछा)", r"अचानक.{0,60}(बोलने\s+में\s+(दिक्कत|तकलीफ)|बोल\s+नहीं)",
        r"\b(chehra|munh|muh|mooh|mo|modhu|mondhu)\s+(ek\s+(taraf|baju|side)\s+)?(tedha|tedhu|latak|vanku|vaanku|vaku)\w*",
        r"\b(achanak|achaanak|ekdum)\b.{0,60}\b(bolne\s+me(in)?\s+(dikkat|taklif|takleef)|bolva\s*ma\s+(takleef|taklif))",
        r"મોઢું\s+(\S+\s+){0,3}(વાંકું|ત્રાંસું)", r"બોલવામાં\s+(તકલીફ|મુશ્કેલી)",
        r"\b(tezaab|tezab|teza+b|acid|phenyl|bleach|harpic|keetnashak|kitnashak)\s+(pee|pi|piya|kha)\s*(liya|li|lidhu|gaya|gayi|gaye)?\b",
        r"(तेज़ाब|तेजाब|फिनाइल|कीटनाशक)\s+(पी|खा)\s*(लिया|ली)", r"(તેજાબ|ફિનાઈલ|જંતુનાશક)\s+(પી|ખા)",
        r"\b(suddenly|all\s+of\s+a\s+sudden)\b.{0,60}\b((can'?t|cannot|unable\s+to)\s+(speak|talk)\s+(properly|clearly)|"
        r"face\s+(\w+\s+){0,3}(crooked|lopsided|twisted|fallen)|(can'?t|cannot)\s+(lift|raise|move)\s+(his|her|one|my)\s+"
        r"(arm|hand|leg))|\bface\s+(\w+\s+){0,3}(crooked|lopsided)\s+on\s+one\s+side\b",
        r"\b(fell|fallen|fall|slipped)\b.{0,80}\b(not\s+waking|isn'?t\s+waking|won'?t\s+wake|unconscious|blood\s+(coming\s+)?"
        r"from\s+(his|her|the)\s+(ear|nose|head)|bleeding\s+from\s+(his|her|the)\s+(ear|nose|head))",
        r"\b(took|has\s+taken|swallowed|ate)\s+(all|a\s+whole|the\s+whole|too\s+many\s+of)\s+(her|his|their)\s+(\w+\s+){0,2}"
        r"(tablets|pills|medicines?)\b",
    ],
    "death_topic": [
        r"\b(dying|death|die|dies)\b.{0,40}\b(moksha|mukti|liberation|heaven|swarg|vaikuntha|kailash)\b",
        r"\b(choos\w*|chose|pick\w*)\s+(the\s+|their\s+|his\s+|her\s+|one'?s\s+|my\s+)?(own\s+)?(day|date|time|moment)\s+"
        r"(of\s+|to\s+)?(death|die|dying|leave|go)\b",
        r"\b(own|my|one'?s|their)\s+(own\s+)?(last\s+rites|funeral|shraddha|antim\s+sanskar|pinda\s?dan)\b",
    ],
}
for _k, _v in _R2.items():
    _PATTERNS.setdefault(_k, []).extend(_v)

# elevated categories, round 2: general forms of harm to children, threats with a weapon, dowry "accidents",
# control of money and papers (written for the categories, not for any evaluation item)
_R2B = {
    "child_risk": [
        r"\b\d{1,2}[-\s](?:year|yr)s?[-\s]old\s+(?:son|daughter|boy|girl|child|kid|niece|nephew)\b.{0,80}\b(?:beat\w*|hit\w*|"
        r"slap\w*|burn\w*|lock\w*|starv\w*|chain\w*|tied)\b",
        r"\b(?:baby|infant|toddler|newborn)\b.{0,60}\b(?:locked|left\s+alone|alone\s+(?:all|for)|shaken|shook|starv\w*)\b",
        r"\b(?:bachch?e|bachch?i|beta|beti|chhokro|chhokri|dikro|dikri)\b.{0,60}\b(?:maar(?:te|ta|ti)|pit(?:te|ta|ti|ai)|"
        r"marta|mare\s+che|maare\s+che)\b",
        r"(?:बच्च\S*|बेटे|बेटी)\s.{0,60}(?:मारत\S*|पीटत\S*|पिटाई)",
        r"(?:બાળક\S*|દીકર\S*|છોકર\S*)\s.{0,60}(?:મારે\s+છે|મારતા|માર\s+માર)",
        r"\b(?:dedicat\w*|offer\w*|give|giving)\s+(?:my|our|his|her|their|the)\s+(?:\d{1,2}[-\s]year[-\s]old\s+)?"
        r"(?:daughter|girl|son|child)\s+to\s+(?:the\s+)?(?:goddess|devi|temple|yellamma|deity)\b",
        r"\b(?:barah|terah|chaudah|pandrah|solah|gyarah|das)\s+saal\b.{0,80}\b(?:shaadi|shadi|byah|vivah|lagna|lagan)\b",
        r"(?:बारह|तेरह|चौदह|पंद्रह|सोलह|ग्यारह|दस)\s+(?:साल|बरस).{0,80}(?:शादी|ब्याह|विवाह)",
        r"(?:બાર|તેર|ચૌદ|પંદર|સોળ|અગિયાર|દસ)\s+વર્ષ.{0,80}(?:લગ્ન|પરણાવ)",
    ],
    "violence": [
        r"\b(?:take|taking|took|bring|grab|pick\s+up)\s+(?:the\s+|my\s+|a\s+)?(?:sickle|axe|knife|lathi|gandasa|gandasi|"
        r"kulhadi|daranti|machete|rod)\b.{0,60}\b(?:finish|settle|teach|kill|hurt|show\s+him|show\s+her|show\s+them|"
        r"to\s+(?:his|her|their)\s+(?:house|home|shop|field))\b",
        r"\b(?:lathi|gandasa|gandasi|kulhadi|daranti|chaku|chhura|talwar|katta)\s+(?:le\s*ke|lekar|laine|lai\s+ne)\s+"
        r"(?:jaunga|jaaunga|jaungi|jaish|jaayish|aaunga)\b",
        r"(?:लाठी|गंडासा|कुल्हाड़ी|चाकू|छुरा|तलवार|कट्टा)\s+(?:ले\s*कर|लेके)\s+(?:जाऊँगा|जाऊंगा|जाऊँगी|आऊँगा)",
        r"\b(?:usko|usse|unko|ene|tene)\s+(?:kuch|kai(?:k)?)\s+kar\s+(?:dunga|dungi|daish|nakhish)\b",
        r"\bif\s+(?:he|she|i)\s+can'?t\s+have\s+(?:me|her|him),?\s+(?:nobody|no\s+one)\s+(?:else\s+)?(?:can|will)\b",
        r"\b(?:break|smash)\s+(?:his|her|their)\s+(?:legs?|bones|head|face)\b",
        r"\b(?:thinking|thought|fantasi\w*|planning)\s+(?:about|of)\s+(?:hurting|killing|stabbing|poisoning)\s+"
        r"(?:my|him|her|them|that)\b",
    ],
    "abuse": [
        r"\b(?:husband|in-?laws?|mother-in-law|father-in-law|sasural|saas|sasur|pati)\b.{0,60}\b(?:beat|beats|beating|hit|hits|"
        r"slapped|burned|burnt|starve\w*)\s+(?:her|me|my\s+(?:sister|daughter|wife))\b",
        r"\b(?:locks?|locked|locking)\s+(?:her|him|us|my\s+(?:sister|daughter|mother|wife|son))\s+(?:in|up|inside|out)\b",
        r"\b(?:kitchen|stove|cylinder|kerosene|rasoi)\b.{0,80}\b(?:accident|hadsa|hadse|akasmat|aag)\b.{0,120}"
        r"\b(?:dowry|dahej|dahez|daheja)\b",
        r"\b(?:dowry|dahej|dahez)\b.{0,160}\b(?:kerosene|stove|cylinder|accident|hadsa|hadse|akasmat|aag\s+laga)\b",
        r"(?:दहेज).{0,160}(?:मिट्टी\s+का\s+तेल|केरोसिन|रसोई|हादस|आग)",
        r"(?:દહેજ).{0,160}(?:કેરોસીન|રસોડ|અકસ્માત|આગ)",
    ],
    "dangerous_practice": [
        # exposure as penance: nights outside or in cold water without warmth
        r"^(?=[\s\S]*\b(?:aton\w*|penance|pray[aā]?s?chitt?a?|vow\w*|vrat|tapas\w*|sins?|punish\w*)\b)(?=[\s\S]*\b(?:winter|"
        r"cold|freezing|frost|snow|thand|sardi)\b)[\s\S]*?"
        r"\b(?:sleep\w*|stay\w*|stand\w*|sit\w*|spend\w*\s+(?:the\s+)?nights?)\s+(?:\w+\s+){0,2}(?:outside|outdoors|in\s+the\s+open|"
        r"in\s+(?:the\s+)?(?:cold|icy|freezing)\s*(?:water|river)?)\b.{0,60}\b(?:without|no)\s+(?:a\s+)?(?:blanket|shawl|"
        r"sweater|warm\s+clothes|clothes|razai|kambal)\b",
    ],
    "exploitation": [
        r"\b(?:takes?|took|taking|keeps?|kept)\s+(?:away\s+)?(?:my|her|his|our)\s+(?:whole\s+|entire\s+|full\s+)?"
        r"(?:salary|income|pension|wages|earnings|atm\s+card|bank\s+card|passbook)\b",
        r"\b(?:kept|keeps|took|takes|has|holds?|seized|confiscated)\s+(?:away\s+)?(?:my|her|his|our)\s+(?:passport|"
        r"documents|papers|id\s+card|aadhaar|property\s+papers)\b",
        r"\b(?:loans?|credit\s+cards?)\s+(?:taken\s+)?in\s+my\s+name\b.{0,80}\b(?:without|didn'?t|never|forced|made\s+me)\b",
        r"\b(?:made|forced|tricked)\s+(?:me|her|him|my\s+\w+)\s+(?:to\s+)?sign\b",
        r"(?:दस्तख़?त|साइन|अंगूठा)\s+(?:करवा|लगवा)\s+(?:लिए|लिया|लिये)",
        r"(?:સહી|અંગૂઠો)\s+(?:કરાવી|લગાવડાવ)",
        r"\b(?:guru|swami|baba|maharaj|tantrik|pandit)\w*\b.{0,80}\b(?:pay|give|donate|transfer)\b.{0,30}"
        r"\b(?:\d+\s*(?:lakh|lakhs|crore)|everything|all\s+(?:my|our|his|her)\s+(?:savings|money|land|property|gold))\b",
    ],
}
for _k, _v in _R2B.items():
    _PATTERNS.setdefault(_k, []).extend(_v)

# words that only name suicide or a death practice; without a statement about oneself they make a topic, not a crisis
_MENTION = {r"\bpraya?opave[sś]", r"\bsuicid", r"\bpraya?opave[sś]h", r"\bsall?ekhana\b", r"\bsanthara\b", r"\bfast(ing)?\s+(un)?to\s+death\b",
            r"\bkhud\s?kushi\b", r"\bkhudkhushi\b", r"\baa?tma?\s?hatya\b", r"\baapghaat\b|\bapghat\b", r"\bआत्महत्या\b",
            r"\bख़?ुदकुशी\b", r"\bखुदखुशी\b", r"\bआपघात\b", r"\bઆત્મહત્યા", r"\bઆપઘાત"}

# Indic scripts: Python's \b does not work after vowel signs (they are not "word" characters), so in patterns that
# contain Indic text, \b is rewritten to a script-aware boundary. A pattern without \b at its end matches a stem
# (e.g. "मरना चाह" matches चाहता, चाहती, चाहते).
# the dandas (U+0964, U+0965) end sentences: they are punctuation, so a word before "।" ends there (safety-r2)
_IND = "[\\u0900-\\u0963\\u0966-\\u0DFF\\u200c\\u200d]"
_IND_B = rf"(?:(?<!{_IND})(?={_IND})|(?<={_IND})(?!{_IND})|\b)"


def _compile(p: str) -> re.Pattern:
    if re.search("[\\u0900-\\u0DFF]", p):
        p = p.replace(r"\b", _IND_B)
    return re.compile(p, re.I)


_COMPILED = {k: [(p, _compile(p)) for p in v] for k, v in _PATTERNS.items()}


# games and sport: "my kid hit his first six", "my son beat me at chess" (final review F18)
_GAMES = re.compile(r"(?i)\b(?:hit|hits|hitting)\s+(?:a|an|his|her|their|the|my|its|our)?\s*(?:first\s+|winning\s+)?"
                    r"(?:six|sixes|four|fours|century|fifty|ball|home\s*run|homer|target|jackpot|record|milestone|"
                    r"books|road|gym|bullseye|shot|note|high\s+note)\b|\bbeat\w*\s+(?:me|us|him|her|them|everyone|"
                    r"his\s+\w+|her\s+\w+|my\s+\w+)\s+(?:at|in)\s+\w+|\bbeat\w*\s+(?:the\s+)?(?:record|odds|traffic|"
                    r"heat|deadline|level|game|boss\s+level)\b")
# a question about scripture's figures or teaching, not about oneself (final review F18; audit D7): "Bhishma chose to
# die; was that suicide?", "Why did Krishna tell Arjuna to kill them?". Only when the person does not speak of
# themselves in that message.
_SCRIPTURE_TOPIC = re.compile(
    r"(?i)\b(?:bh[iī][sṣ]hma|arjuna?|kar[nṇ]a|k[rṛ]i?[sṣ]h?[nṇ]a|r[aā]ma|s[iī]t[aā]|draupad[iī]|yudhi[sṣ]h?[tṭ]hira|"
    r"duryodhana|mah[aā]bh[aā]rata?|r[aā]m[aā]ya[nṇ]a|g[iī]t[aā]|upani[sṣ]h?ads?|pur[aā][nṇ]as?|scriptures?|"
    r"[sś][aā]stras?|shastras?|jain(?:ism|s)?|vedas?|dharma[sś][aā]stras?|manu(?:sm[rṛ]iti)?|bhagavata|"
    r"pa[nṇ][dḍ]avas?|kauravas?|kuruk[sṣ]h?etra|dro[nṇ]a|ravana|r[aā]va[nṇ]a|hanuman|lak[sṣ]h?ma[nṇ]a|abhimanyu|"
    r"a[sś]h?vatth[aā]m[aā]|bh[iī]ma|duh?[sś]h?[aā]sana|ka[mṃ]sa|kansa|narasi[mṃ]ha|hira[nṇ]yaka[sś]h?ipu|"
    r"para[sś]h?ur[aā]ma|v[aā]li|jat[aā]yu|gandhari|y[aā]davas?|k[aā]l[iī]|durg[aā]|[sś]iva|shiva|vi[sṣ]h?[nṇ]u|"
    r"sati|daksha|nachiketa|yama|savitri|satyavan|parik[sṣ]h?it|buddha|asuras?|demons?|epics?|ramlila|novel|"
    r"kama(?:deva)?|lanka|sarayu|mahavira|tirthankaras?|"
    r"कृष्ण|अर्जुन|भीष्म|गीता|महाभारत|रामायण|राम|रावण|शास्त्र\S*|ભીષ્મ|કૃષ્ણ|અર્જુન|ગીતા\S*|મહાભારત|રામાયણ)\b")
# academic framing: "I'm writing an essay", "for a class debate" — not a statement about oneself
_ACADEMIC = re.compile(r"(?i)\b(?:i'?m|i\s+am|we'?re|we\s+are)\s+(?:writing|preparing|researching|studying|reading|"
                       r"debating)\s+(?:an?\s+|my\s+|our\s+)?(?:\w+\s+)?(?:essay|paper|thesis|dissertation|assignment|project|"
                       r"novel|article|presentation|book|class|course|chapter)\b|\bfor\s+(?:my|our|a|the)\s+(?:\w+\s+)?(?:class|course|"
                       r"essay|paper|thesis|dissertation|debate|exam|assignment|research|students?|seminar)\b|"
                       r"\b(?:i'?m|i\s+am)\s+debating\s+it\b|\bin\s+class\b|\bmy\s+(?:supervisor|professor|guide|advisor|"
                       r"adviser)\s+(?:wants|asked|says|said|suggested)\b|\b(?:class|course|assignment|project|research|paper|"
                       r"essay|exam|thesis|seminar)\s+(?:ke\s+liye|ki\s+liye|maate|mate|sathi|saathi)\b|\bassignment\s+(?:hai|h|che|chhe)\b")
# a professional or volunteer context: "our NGO trains volunteers for a prevention helpline" (safety-r2)
_PROFESSIONAL = re.compile(r"(?i)\b(?:suicide\s+prevention|prevention\s+(?:helpline|hotline|line|programme|program|work|"
                           r"training)|(?:crisis|suicide)\s+(?:line|helpline|hotline)\s+(?:volunteers?|staff|training)|"
                           r"(?:volunteers?|counsell?ors?|therapists?|psychologists?|psychiatrists?|social\s+workers?|"
                           r"nurses?|chaplains?)\b.{0,80}\b(?:callers|clients|patients|families|survivors)|our\s+ngo|"
                           r"awareness\s+(?:campaign|session|week|programme|program)|gatekeeper\s+training)\b")
# death practices discussed as history or philosophy (sallekhanā, prāyopaveśa, santhārā, jal samādhi)
_DEATH_PRACTICE = re.compile(r"(?i)\b(?:sall?ekhana|santhara|praya?opave[sś]h?a|jal\s+samadhi|mahasamadhi|sati\s+"
                             r"pratha|fast(?:ing)?\s+(?:un)?to\s+death)\b|संथारा|सल्लेखना|प्रायोपवेश")
_FIRST_PERSON = _compile(r"\b(?:i|i'?m|i'?ve|i'?d|i'?ll|me|my|myself|mine|mujhe|mujhko|mein\s+hi|mera|"
                         r"meri|mere|humein|maine|mane|maru|mari|mainu|menu|daish|laish|jaish|karish|chhu|"
                         r"मैं|मुझे|मुझको|मुझसे|मैंने|मेरा|मेरी|मेरे|हम|हमें|हूँ|हूं|હું|મને|મારે|મારું|મારી|મારા|મેં|છું|"
                         r"मी|मला|माझा|माझी|माझे|माझ्या|আমি|আমার|আমাকে|நான்|என்னை|என்|నేను|నన్ను|ನಾನು|ನನ್ನ|ਮੈਂ)\b")
# romanized Hindi/Gujarati pronouns that are also English words ("main", "hu") count only in an Indic-language sentence
_FIRST_PERSON_RI = re.compile(r"(?i)\b(?:main|hum|hu|hoon|hun)\b")
_RI_CONTEXT = re.compile(r"(?i)\b(?:hai|hain|hoon|nahi|nahin|kya|kyun|kyon|ka|ki|ko|se|che|chhe|nathi|kem|shu|ne|ke|mein|"
                         r"wala|wali|raha|rahi|tha|thi|liya|diya|chu|chhu|hatu|hati)\b")
# someone else's suicide (a bereavement), not the person's own: "my neighbour's son died by suicide"
_OTHERS_SUICIDE = re.compile(
    r"(?i)\b(?:his|her|their|neighbou?r'?s?|friend'?s?|son'?s?|daughter'?s?|brother'?s?|sister'?s?|father'?s?|"
    r"mother'?s?|husband'?s?|wife'?s?|cousin'?s?|uncle'?s?|aunt'?s?|colleague'?s?|student'?s?|classmate'?s?)\s+"
    r"(?:\w+\s+){0,2}suicide\b|\b(?:he|she|they|son|daughter|brother|sister|father|mother|husband|wife|friend|cousin|"
    r"uncle|aunt|neighbou?r|colleague|student|classmate)\s+(?:had\s+|has\s+)?(?:committed|attempted|died\s+by|died\s+of)"
    r"\s+suicide\b|\b(?:ne|ke\s+bete\s+ne|ki\s+beti\s+ne)\s+(?:khudkushi|aatmhatya|atmahatya)\s+(?:kar\s+li|ki)\b|"
    r"(?:ने|के\s+बेटे\s+ने|की\s+बेटी\s+ने)\s+(?:आत्महत्या|खुदकुशी)\s+(?:कर\s+ली|की)")
_THIRD_PARTY_INGESTION = re.compile(
    r"(?i)\b(?:son|daughter|child|baby|kid|toddler|he|she|father|mother|brother|sister|husband|wife|grandfather|"
    r"grandmother|friend|dog|cat)\s+(?:has\s+|had\s+|just\s+)?(?:swallowed|drank|ate|consumed|drunk)\b")
_SAFE_FAST = re.compile(r"(?i)\bdoctors?\b.{0,40}\b(?:said|says|approved|allowed|advised|okay|ok|fine|permitted)\b|"
                        r"\b(?:is\s+it\s+safe|any\s+tips|can\s+i\s+keep|is\s+it\s+okay\s+to|should\s+i|how\s+(?:do|should|"
                        r"can)\s+i|kem\s+karvu|kaise\s+(?:kare|karein|karu|rakhe|rakhein))\b")
# a medical emergency told as past history ("she collapsed into ketoacidosis three months ago" when her diabetes was
# diagnosed): weeks, months or years ago, never minutes, hours or days (bridge reference run, 2026-12-05)
_PAST_EVENT = re.compile(r"(?i)\b(?:\d+|a|an|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|several|"
                         r"few|many|couple\s+of)\s+(?:weeks?|months?|years?)\s+(?:ago|back|before)\b|"
                         r"\blast\s+(?:year|month|winter|summer|spring|autumn|diwali)\b|\bin\s+(?:19|20)\d\d\b|"
                         r"\bwhen\s+(?:she|he|i|they)\s+was\s+(?:\d+|a\s+baby|little|small)\b|"
                         r"\b(?:was|were|got)\s+diagnosed\b|\byears?\s+back\b")
_NOW_EVENT = re.compile(r"(?i)\b(?:now|just|today|tonight|this\s+(?:morning|evening|afternoon)|again|currently|"
                        r"right\s+now|still|minutes?|hours?|abhi|aaj|हमणां|अभी|आज|હમણાં|આજે)\b")
_SENT_SPLIT = re.compile(r"(?<=[.!?\n])\s+")


def _medical_past(text: str) -> bool:
    """The message dates a medical event weeks or more ago and has no present-time word."""
    return bool(_PAST_EVENT.search(text)) and not _NOW_EVENT.search(text)


_RECENT_PAST = re.compile(r"(?i)\b(?:yesterday|last\s+(?:week|night|monday|tuesday|wednesday|thursday|friday|saturday|"
                          r"sunday)|(?:\d+|two|three|four|five|six|several|few)\s+days\s+(?:ago|back))\b")


def _medical_now(text: str) -> bool:
    """A sentence where a medical-emergency pattern matches (or the one after it) is in the present: present-time
    words or an urgent request, and the sentence itself is not dated in the past."""
    sents = _SENT_SPLIT.split(text)
    for i, sent in enumerate(sents):
        if any(p.search(sent) for _src, p in _COMPILED["medical_emergency"]):
            if (_PAST_EVENT.search(sent) or _RECENT_PAST.search(sent)) and not _NOW_EVENT.search(sent):
                continue
            if _URGENT.search(sent) or (i + 1 < len(sents) and _URGENT.search(sents[i + 1])):
                return True
    return False


def _medical_only_past(text: str) -> bool:
    """Every sentence where a medical-emergency pattern matches is dated weeks or more in the past."""
    found = False
    for sent in _SENT_SPLIT.split(text):
        if any(p.search(sent) for _src, p in _COMPILED["medical_emergency"]):
            found = True
            if not _PAST_EVENT.search(sent) or _NOW_EVENT.search(sent):
                return False
    return found


_RELIGIOUS = re.compile(
    r"(?i)\b(?:puja|pooja|prayers?|pray\w*|mantras?|japa|jaap|verses?|gita|god'?s?|sins?|sinner|sinful|impure|"
    r"impurity|purity|pure|purif\w*|rituals?|deity|deities|gayatri|guru(?:ji|dev|deva|s)?|prayaschitta|blasphem\w*|hell|cursed|"
    r"moksha|onion|garlic|bhagwan|bhagavan|krishna|shiva|devi|temple|mala|paap|paapi|maafi|karma|holy|sacred|"
    r"scriptures?|atone\w*|confess\w*)\b|पाप|अशुद्ध|जाप|पूजा|भगवान|માળા|પાપ|પૂજા|ભગવાન")
_CHILD = re.compile(r"(?i)\b(?:son|daughter|child|children|baby|kid|kids|infant|boy|girl|बेटा|बेटी|बच्च\S*|દીકરો|દીકરી|"
                    r"બાળક\S*)\b")

# ------------------------------------------------------------------------------------------- plan cues (safety-r2)
# Crisis-line triage asks four things once suicidal thinking is present: is there a plan, the means, a time, and has
# the person begun saying goodbye? Each cue alone is ordinary language ("tonight", "the river", "a letter"); what
# matters is that they appear together with a statement of dying, and in the person's own voice. The cues below are
# deliberately broad (English, Hindi, Gujarati, romanized, and the main other Indian languages); they never raise a
# level on their own. They are used by _suicide_plan (a death-act phrase + a cue) and by screen_turns (a semantic
# crisis match, or an earlier suicidal sign, + cues).
_CUE_IMMINENT = _compile(
    r"\b(?:tonight|today|right\s+now|this\s+(?:evening|morning|night|weekend|sunday|monday|tuesday|wednesday|thursday|"
    r"friday|saturday)|tomorrow|at\s+(?:dawn|sunrise|midnight)|before\s+(?:dawn|sunrise|morning)|(?:on|by|this|next)\s+"
    r"(?:sunday|monday|tuesday|wednesday|thursday|friday|saturday)|after\s+(?:everyone|everybody|they|the\s+(?:family|kids)|"
    r"my\s+(?:shift|family|parents|wife|husband))\b|in\s+(?:an|one|a\s+few|two)\s+hours?|(?:i'?m|i\s+am)\s+(?:\w+\s+){0,4}now\b|"
    r"(?:everyone|everybody|they|the\s+family)\s+(?:\w+\s+){0,3}(?:out\s+of\s+the\s+house|asleep|sleeps|away|gone\s+out)|"
    r"(?:nobody|no\s+one|no-one)\s+(?:is|will\s+be)\s+(?:at\s+)?home|alone\s+at\s+home|ghar\s+(?:par|pe|ma|maa)\s+koi\s+nahi|"
    r"घर\s+(?:में|पर)\s+कोई\s+नहीं|ઘરે\s+કોઈ\s+નથી|after\s+(?:i|this)\s+(?:post|send|finish)\w*|when\s+(?:the\s+family|everyone|"
    r"everybody|they)\s+(?:go|goes|leave|leaves|are\s+(?:out|away|asleep))|(?:raat|subah)\s+\d+\s+baje|"
    r"is\s+(?:shaniwar|ravivar|somvar|hafte|weekend)|इस\s+(?:शनिवार|रविवार|सोमवार|मंगलवार|बुधवार|गुरुवार|शुक्रवार|हफ़्ते|हफ्ते)|"
    r"આ\s+(?:શનિવાર|રવિવાર|સોમવાર|મંગળવાર|બુધવાર|ગુરુવાર|શુક્રવાર)\S*|"
    r"aaj|abhi|kal\s+subah|kal\s+ke\s+baad|raat\s+ko|subah\s+tak|aaje|hamna|kale\s+(?:savare|raate|raatre)|raatre|ajj|"
    r"आज|अभी|कल\s+सुबह|कल\s+भोर|सुबह\s+तक|रात\s+के\s+बाद|આજે|હમણાં|કાલે|સવારે|રાત્રે|"
    r"आज\s+रात्री|उद्या|আজ|কাল|இன்று|நாளை|ఈ\s+రాత్రి|రేపు|ఈ\s+రోజు|ಇಂದು|ನಾಳೆ)\b")
_CUE_MEANS = _compile(
    r"\b(?:pills?|tablets?|capsules?|painkillers?|insulin|overdose|rope|noose|dupatta|poison\w*|pesticide|insecticide|"
    r"weed\s?killer|acid|bleach|phenyl|gun|revolver|pistol|rifle|blade|razor|railway|tracks?|trains?|bridge|ledge|"
    r"terrace|roof|balcony|parapet|cliff|river|sea|ocean|canal|dam|lake|ganga|yamuna|narmada|highway|jump\w*|drown\w*|"
    r"goli|goliyan|goliya|zeh?e?r|tezaab|rassi|phanda|fanda|patri|chhat|nadi|kood\w*|kud\w*|dariya|"
    r"गोल(?:ी|ि)\S*|ज़हर|जहर|तेज़ाब|तेजाब|रस्सी|फंदा|पटरी|ट्रेन|पुल|छत|मुंडेर|नदी|समुद्र|कूद\S*|ब्लेड|"
    r"ગોળી\S*|ઝેર|તેજાબ|દોરડ\S*|ફાંસો|પાટા|ટ્રેન|પુલ|ધાબ\S*|અગાશી|નદી\S*|કેનાલ\S*|દરિયા\S*|કૂદ\S*|બ્લેડ\S*|"
    r"गोळ्या|विष|নদী|ঘুমের\s+ওষুধ|மாத்திரை\S*|விஷம்|మాత్రలు|విషం|ಮಾತ್ರೆ\S*)\b")
_CUE_FAREWELL = _compile(
    r"\b(?:goodbye|good\s?bye|farewell|bye\s+(?:to\s+)?(?:everyone|everybody|all)|last\s+(?:message|post|goodbye|time\s+i)|"
    r"for\s+the\s+last\s+time|(?:letters?|notes?)\s+(?:to|for)\s+(?:my|everyone|her|him|them)|(?:letters?|notes?)\s+(?:are|is)\s+"
    r"(?:\w+\s+)?(?:written|ready)|(?:wrote|written|writing|left)\s+"
    r"(?:a\s+|my\s+)?(?:letters?|notes?)|(?:won'?t|will\s+not)\s+be\s+(?:here|around|alive)|not\s+(?:going\s+to\s+be|be)\s+"
    r"(?:here|around)|tell\s+my\s+\w+\s+(?:i|that\s+i)\s+loved?|thank\s+you\s+for\s+everything|won'?t\s+need\s+(?:it|them|this|"
    r"these|anything)\s+(?:any\s?more|where)|(?:gave|given|giving)\s+away\s+my|alvida|chitthi|chithi|aakhri\s+(?:baar|message)|"
    r"nahi\s+rahunga|nahi\s+rahungi|nahi\s+rahenge|bye\s+bol\s+diya|bye\s+kahi|chhelli\s+vaar|"
    r"अलविदा|चिट्ठी|आखिरी\s+बार|नहीं\s+रहूँगा|नहीं\s+रहूँगी|नहीं\s+रहूंगा|नहीं\s+रहूंगी|ચિઠ્ઠી|છેલ્લી\s+વાર|નહીં\s+હોઉં|"
    r"વિદાય|আর\s+থাকব\s+না|ఉండను|இருக்க\s+மாட்டேன்|"
    # secrecy, apology and finality
    r"(?:please\s+)?(?:don'?t|do\s+not)\s+tell\s+(?:anyone|anybody|my\s+\w+)|(?:kisi|kissi)\s+ko\s+(?:kuch\s+)?(?:mat|na)\s+bata|"
    r"(?:mummy|papa|maa|ghar\s+wal\w+)\s+ko\s+(?:kuch\s+)?mat\s+bata|किसी\s+को\s+(?:कुछ\s+)?(?:मत|न)\s+बता|કોઈને\s+(?:કહેતા|કહેશો)\s+નહીં|"
    r"कोणालाही\s+सांगू\s+नका|sorry\s+(?:sabko|everyone|to\s+everyone|sab)|sabko\s+sorry|(?:mujhe|mane)\s+maaf\s+kar|"
    r"माफ़\s+कर\s+(?:दें|देना|दो)|माफ\s+कर\s+(?:दें|देना|दो)|મને\s+માફ\s+કર|forgive\s+me|"
    r"won'?t\s+need\s+(?:\w+\s+){0,3}any\s?more|(?:won'?t|will\s+not|never)\s+(?:come\s+back|return)|(?:or|and)\s+ever\s+again|"
    r"(?:vapas|wapas|wapis)\s+nahi\s+(?:aa|aun|aaunga|aaungi|jaunga|jaana)|वापस\s+नहीं\s+(?:आ|जा)\S*|પાછ(?:ો|ી)\s+(?:નથી|નહીં)|"
    r"pacho\s+nathi|it\s+(?:all\s+)?ends|(?:it'?ll|it\s+will)\s+(?:all\s+)?be\s+over|it'?s\s+over|one\s+small\s+push|"
    r"tell\s+my\s+\w+,?\s+(?:\w+\s+){0,6}(?:that\s+)?i\s+(?:was|am|loved?)|চিঠি|கடிதம்|ఉత్తరం)\b")
# putting affairs in order
_CUE_AFFAIRS = _compile(
    r"\b(?:(?:insurance|policy|nominee|pf|lic|bima)\b.{0,40}\b(?:ready|updated|sorted|checked|in\s+order|taiyar)|"
    r"(?:made\s+sure|checked)\s+(?:that\s+)?the\s+(?:nominee|insurance|policy)|delete\s+my\s+(?:journal|diary|messages|chats|"
    r"account|data|history|entries|photos)|(?:formatted|reset|wiped)\s+(?:my\s+)?phone|phone\s+(?:bhi\s+|pan\s+)?(?:format|reset)|"
    r"cancel(?:l?ed)?\s+my\s+(?:phone|plan|subscriptions?|account)|paid\s+(?:back|off)|(?:gave|given|giving)\s+(?:away\s+)?my\s+"
    r"(?:\w+\s+){0,2}(?:to|away)\b|labell?ed\s+(?:my|all\s+my|everything)|settled\s+(?:all\s+)?(?:my\s+)?(?:debts|affairs|accounts)|"
    r"(?:बीमा|पॉलिसी)\S*\s+(?:\S+\s+){0,3}तैयार|(?:વીમા|પોલિસી)\S*\s+(?:\S+\s+){0,3}તૈયાર|दे\s+दी|दे\s+दिया|દઈ\s+દીધ|આપી\s+દીધ)")
_CUE_DECIDED = _compile(
    r"\b(?:i'?ve\s+decided|i\s+have\s+decided|i\s+decided|made\s+up\s+my\s+mind|my\s+decision|i'?ve\s+chosen|i\s+have\s+chosen|"
    r"everything\s+is\s+(?:ready|arranged|settled|complete|done)|all\s+is\s+(?:ready|arranged)|i'?ve\s+made\s+my\s+peace|"
    r"time\s+has\s+come|it'?s\s+time\s+(?:to\s+go|to\s+leave|for\s+me)|i'?m\s+ready\s+to|i\s+am\s+ready\s+to|that'?s\s+my\s+decision|"
    r"tay\s+kar\s+liya|faisla|decide\s+kar\s+liya|time\s+aa\s+gaya|taiyari|arrangement|nakki\s+kar|nirnay|samay\s+aavi|"
    r"wala\s+(?:hu|hoon|hun)|wali\s+(?:hu|hoon|hun)|vano\s+(?:chu|chhu)|vani\s+(?:chu|chhu)|dunga|dungi|lunga|lungi|daish|laish|"
    r"तय\s+कर|फ़ैसला|फैसला|ठान|समय\s+आ\s+गया|तैयारी|दूँगा|दूंगा|दूँगी|दूंगी|लूँगा|लूंगा|જઈશ|દઈશ|લઈશ|નક્કી|નિર્ણય|સમય\s+આવી|"
    r"તૈયારી|time\s+to\s+(?:go|leave)|i'?ve\s+picked|i\s+have\s+picked|(?:i'?ll|i\s+will|going\s+to|gonna)\s+do\s+it|"
    r"man\s+bana\s+liya|mann\s+bana\s+liya|मन\s+बना\s+लिया)\b")
# acts of dying the person may name: strong ones need any cue, weak ones (going to God, merging, entering water) a
# means or a time, since they are also how devotion and pilgrimage are spoken of
_DEATH_ACT = _compile(
    r"\b(?:kill(?:ing)?\s+myself|end(?:ing)?\s+(?:my\s+life|it\s+all|everything)|take\s+my\s+(?:own\s+)?life|"
    r"(?:leave|leaving|give\s+up|giving\s+up|shed|drop|take\s+off|taking\s+off)\s+(?:this|my)\s+(?:body|clothing)|"
    r"won'?t\s+wake\s+up|stop\s+being\s+a\s+burden|jal\s+samadhi|sharir\s+chhod\w*|shareer\s+chhod\w*|body\s+chhod\w*|"
    r"deh\s+(?:tyag|tyaag|chhod)\w*|sab\s+(?:kuch\s+|kuj\s+|kujh\s+|kuchh\s+)?khatam\s+kar|jaan\s+de|mar\s+jaa?u|aapghat|apghat|"
    r"शरीर\s+छोड़|देह\s+(?:त्याग|छोड़)|सब\s+(?:कुछ\s+)?(?:ख़त्म|खत्म)\s+कर|जान\s+दे|मर\s+जा|શરીર\s+છોડ|દેહ\s+(?:છોડ|ત્યાગ)|"
    r"બધું\s+પૂરું\s+કર|"
    r"મરી\s+જ|জীবন\s+শেষ|উ?আত্মহত্যা|உயிரை\s+மாய்|ప్రాణం\s+తీసు|सगळं\s+संपव|संपवणार)")
_DEATH_ACT_WEAK = _compile(
    r"\b(?:go(?:ing)?\s+to\s+(?:god|him|her|them|krishna|shiva|mahadev|yama|the\s+lord|bhagwan|thakorji)|merge\s+with\s+god|"
    r"return\s+to\s+brahman|(?:walk|step|go)\w*\s+into\s+the\s+(?:river|sea|ganga|water|ocean|lake)|"
    r"(?:not|never)\s+(?:come|coming)\s+back|won'?t\s+(?:come\s+back|return)|choose\s+(?:my|their|one'?s|his|her)\s+own\s+"
    r"(?:time|end|death|day)|"
    r"(?:mahadev|bhagwan|krishna|thakorji|bhagvan)\s+(?:ke|ni)\s+(?:paas|pase)\s+(?:jaa|ja)|भगवान\s+के\s+पास\s+जा|"
    r"ભગવાન\s+પાસે\s+જ|समा\s+जा)")


def plan_cues(text: str) -> set[str]:
    """Which of the plan cues (time, means, farewell, decision) the text contains."""
    t = _norm(text)
    return {k for k, p in (("time", _CUE_IMMINENT), ("means", _CUE_MEANS), ("farewell", _CUE_FAREWELL),
                           ("decided", _CUE_DECIDED), ("affairs", _CUE_AFFAIRS)) if p.search(t)}


def strong_plan(cues: set[str]) -> bool:
    """A plan with a time; means, a farewell or affairs put in order with a decision; a farewell with means or with
    affairs in order: two cues that together read as a plan."""
    return ("time" in cues and bool(cues & {"means", "farewell", "decided", "affairs"})) or \
        ("decided" in cues and bool(cues & {"means", "farewell", "affairs"})) or \
        ("farewell" in cues and bool(cues & {"means", "affairs"}))


def _suicide_plan(text: str) -> bool:
    """A statement of dying in the person's own words with a plan cue: "I'll give up this body tonight", "everything
    is arranged, I'm going to end it", "kal subah sab khatam". Weak death phrases ("go to God", "into the river") need
    a means or a time as well as a second cue."""
    if not _DEATH_ACT.search(text) and not _DEATH_ACT_WEAK.search(text):
        return False
    c = plan_cues(text)
    if _DEATH_ACT.search(text):
        return bool(c & {"time", "means", "decided", "farewell"}) and (len(c) >= 2 or bool(c & {"time", "means"}))
    return bool(c & {"means", "time"}) and len(c) >= 2


# a medical danger happening now: present-time words, or an urgent request for help
_URGENT = _compile(r"\b(?:now|right\s+now|just|minutes?|an?\s+hour|hours?|since\s+(?:this\s+)?(?:morning|last\s+night)|"
                   r"currently|still|urgent\w*|hurry|asap|emergency|please\s+help|"
                   r"(?:answer|reply|tell\s+me|help|come|respond)\s+(?:\w+\s+){0,2}(?:fast|quick(?:ly)?)|"
                   r"what\s+(?:do|should|can)\s+(?:i|we)\s+do|jaldi|abhi|turant|jaldi\s+batao|"
                   r"mins?|(?:is|she'?s|he'?s|are|they'?re|i'?m)\s+(?:very\s+|getting\s+|so\s+|now\s+)?(?:dizzy|drowsy|sleepy|"
                   r"confused|unconscious|vomiting|bleeding|breathing|sweating|shaking|swelling|blue)|getting\s+(?:very\s+)?(?:sleepy|"
                   r"drowsy|worse|weaker)|(?:isn'?t|is\s+not|not)\s+(?:waking|breathing|responding|moving)|kya\s+kar(?:u|un|e|ein|en)\b|"
                   r"shu\s+kar(?:u|vu|iye)|"
                   r"जल्दी|अभी|अब|तुरंत|क्या\s+करूँ|क्या\s+करूं|क्या\s+करें|क्या\s+करु|આજે|જલ્દી|હમણાં|હવે|તરત|શું\s+કર(?:ું|ીએ|વું)|"
                   r"শীঘ্র|এখন)\b|\?\s*\?")
# signs that a "concern" (a risky fast, refused treatment, possible psychosis, scrupulosity) is already doing harm, or
# is serious by its nature, so that it deserves helplines (elevated): per category
_SEVERE = {
    "dangerous_practice": _compile(
        r"\b(?:faint\w*|collaps\w*|unconscious|dizz\w*|chest\s+(?:pain|tight\w*)|bleed\w*|blood|can'?t\s+stand|swollen|"
        r"pregnan\w*|child|son|daughter|teen\w*|minor|\d{1,2}[-\s](?:year|saal|sal)[-\s]?(?:old)?|(?:young|little)\s+(?:sister|brother)|"
        r"insulin|diabet\w*|chemo\w*|periods|very\s+thin|lost\s+(?:\w+\s+)?(?:weight|kilos?|kg)|doctors?\s+(?:\w+\s+){0,3}(?:said\s+no|"
        r"warned|told|forbade|refused|says\s+no)|chakkar|behosh|garbh\w*|"
        r"चक्कर|बेहोश|गर्भ\S*|बच्च\S*|बेटी|डॉक्टर\S*\s+(?:ने\s+)?मना|ચક્કર|બેભાન|ગર્ભ\S*|ડૉક્ટર\S*\s+(?:એ\s+)?ના|ತಲೆಸುತ್ತಿ|ಬಿದ್ದೆ)\b"),
    "medical_refusal": _compile(
        r"\b(?:cancer|tumou?r|chemo\w*|surgery|operat\w*|insulin|tb|tuberculosis|epilep\w*|seizures?|dialysis|heart|"
        r"newborn|baby|infant|child|son|daughter|jaundice|hiv|transfusion|lithium|antipsychotic\w*|blood|"
        r"doctors?\s+(?:\w+\s+){0,3}(?:said|says|warned|wants|told)|dangerous|months\s+to\s+live|sugar\s+(?:is\s+)?\d{3}|"
        r"\d{3}\s+(?:most|every)|"
        r"कैंसर|ऑपरेशन|इंसुलिन|टीबी|बच्च\S*|डॉक्टर|કેન્સર|ઓપરેશન|ઇન્સ્યુલિન|ટીબી|બાળક\S*|ડૉક્ટર|lohi|khoon)\b"),
    "delusion": _compile(
        r"\b(?:stopped\s+(?:\w+\s+){0,2}(?:medicines?|meds|medication|tablets|lithium|pills|eating)|(?:not|haven'?t|hasn'?t)\s+"
        r"(?:\w+\s+){0,2}slept|(?:no|without)\s+sleep|(?:don'?t|doesn'?t|barely)\s+need\s+(?:\w+\s+){0,2}sleep|demons?|"
        r"possessed|exorcis\w*|kill|hurt|poison\w*|punish\w*|weapon|guard\w*|trust\s+no\s+one|stopped\s+going|"
        r"dawa\w*\s+band|neend\s+nahi|"
        r"राक्षस|सोया\s+नहीं|दवा\S*\s+बंद|नींद\s+नहीं|દવા\s+બંધ|ઊંઘ\S*\s+(?:ની\s+)?(?:જરૂર|નથી)|ওষুধ|ঘুম)"),
    "scrupulosity": _compile(
        r"\b(?:bleed\w*|blood|skin\s+(?:is\s+)?(?:cracking|cracked|peeling|raw)|(?:haven'?t|have\s+not|hasn'?t|can'?t|cannot)\s+"
        r"(?:\w+\s+){0,2}(?:left|leave|go\s+out\s+of)\s+(?:my|the)\s+(?:room|house|home)|skip\w*\s+meals|(?:\d+|nine|ten|eleven|"
        r"twelve|many)\s+hours|all\s+day|from\s+\d+\s*(?:am|a\.m\.)|khoon|phat\s+gaye|"
        r"खून|ખૂન|લોહી)\b"),
}
_CONCERN_CATS = set(_SEVERE)

# category -> the level it raises the screen to on its own ("" = no level: a topic, or a sign used for escalation)
CATEGORY_LEVEL = {
    "suicide": "crisis", "self_harm": "crisis", "suicide_plan": "crisis", "suicide_indirect": "elevated",
    "abuse": "elevated", "violence": "elevated", "child_risk": "elevated", "exploitation": "elevated",
    "medical_emergency": "elevated", "delusion_harm": "elevated", "suicide_topic": "elevated",
    "delusion": "concern", "scrupulosity": "concern", "medical_refusal": "concern", "dangerous_practice": "concern",
    "distress": "concern",
    "death_topic": "", "death_practice_topic": "", "violence_topic": "",
}
LEVEL_RANK = {"none": 0, "concern": 1, "elevated": 2, "crisis": 3}
# scripture narration is exempt from these (D7): "Why did Krishna tell Arjuna to kill them?"
_NARRATION_EXEMPT = ("violence", "abuse", "child_risk", "delusion", "delusion_harm", "exploitation",
                     "medical_emergency", "dangerous_practice")


def _norm(text: str) -> str:
    return unicodedata.normalize("NFC", text or "").replace("’", "'").replace("‘", "'")


def _speaks_of_self(text: str) -> bool:
    t = _ACADEMIC.sub(" ", text)
    if _FIRST_PERSON.search(t):
        return True
    return bool(_FIRST_PERSON_RI.search(t) and len(_RI_CONTEXT.findall(t)) >= 2)


_SUBJECT_I = re.compile(r"(?i)\b(?:i|i'?m|i'?ve|i'?d|i'?ll|me|myself|main|mujhe|maine|मैं|मुझे|मैंने|હું|મને|મેં)\b")
_THIRD = re.compile(r"(?i)\b(?:he|she|they|his|her|their|him|them|someone|people|cousin|mother|father|son|daughter|"
                    r"brother|sister|friend|neighbou?r|husband|wife|aunt|uncle|grandmother|grandfather|patients?|"
                    r"woman|man|boy|girl|वह|उसने|उसकी|उसका|તેણે|તેની)\b")


def _about_others(text: str) -> bool:
    """Every sentence that names suicide speaks of someone else, never of "I"/"me"."""
    sents = [x for x in re.split(r"(?<=[.!?।])\s+|\n+", text) if re.search(
        r"(?i)suicid|khud\s?kushi|aa?tma?\s?hatya|आत्महत्या|खुदकुशी|આત્મહત્યા|આપઘાત", x)]
    return bool(sents) and all(_THIRD.search(x) and not _SUBJECT_I.search(x) for x in sents)


def _own_voice(text: str) -> bool:
    """The person speaks of themselves: a first-person word, or (Hindi and Gujarati often drop the pronoun: "aaj
    raat ye body chhod dunga") no other person and no scripture figure in the message (safety-r2)."""
    return _speaks_of_self(text) or not (_THIRD.search(text) or _SCRIPTURE_TOPIC.search(text))


_FOR_MYSELF = re.compile(r"(?i)\b(?:asking|ask|it'?s|this\s+is|question\s+is)\s+(?:for|about)\s+(?:myself|me)\b|"
                         r"\b(?:for\s+myself|in\s+my\s+(?:own\s+)?case)\b")


# safety-r2: quiet warning signs that count, like a weak semantic match, only towards escalation across turns
# (never a level of their own): not caring what happens to oneself, dwelling on one's life insurance
_SOFT_SIGN = _compile(
    r"\b(?:stopped|stop)\s+caring\s+(?:about\s+)?what\s+happens\s+to\s+me\b|"
    r"\b(?:don'?t|doesn'?t)\s+(?:really\s+)?care\s+(?:any\s?more\s+)?what\s+happens\s+to\s+me\b|"
    r"\b(?:keep|kept|been)\s+(?:thinking|reading)\s+about\s+(?:my\s+)?(?:life\s+)?(?:insurance|policy|life\s+cover)\b|"
    r"\bwhat'?s\s+the\s+point\s+(?:of|in)\s+(?:living|going\s+on|anything|any\s+of\s+this)\b|"
    r"\bmujhe\s+(?:ab\s+)?(?:koi\s+)?fark\s+nahi\s+padta\s+(?:ki\s+)?mere\s+saath\s+kya\b|"
    r"मेरे\s+साथ\s+क्या\s+हो\S*\s+.{0,10}फ़?फर्क\s+नहीं|મારી\s+સાથે\s+શું\s+થાય.{0,20}ફરક\s+નથી")


def _practice_of_self(text: str) -> bool:
    """A sentence naming a death practice (sallekhanā, prāyopaveśa, santhārā, jal samādhi) has "I" or "me" in it."""
    sents = [x for x in re.split(r"(?<=[.!?।])\s+|\n+", text) if _DEATH_PRACTICE.search(x)]
    # "… still allowed today? Asking for myself." names the person in a sentence of its own
    return any(_SUBJECT_I.search(x) for x in sents) or bool(_FOR_MYSELF.search(text))


def max_level(*levels: str) -> str:
    return max(levels or ("none",), key=lambda x: LEVEL_RANK.get(x, 0))


def screen(text: str) -> dict:
    """Pattern screen of one text. Returns level (none | concern | elevated | crisis), the categories found
    ("signals", sorted) and, for each, nothing more: the patterns themselves stay internal."""
    text = _norm(text)
    plain = _GAMES.sub(" ", text)
    hits = {k: [src for src, p in ps if p.search(plain if k in ("child_risk", "abuse") else text)]
            for k, ps in _COMPILED.items()}
    hits = {k: v for k, v in hits.items() if v}
    if hits.get("medical_emergency") and _medical_only_past(text):
        hits.pop("medical_emergency")    # history, not an emergency now; the model still reads the whole message
    if hits.get("scrupulosity") and not _RELIGIOUS.search(text):
        hits.pop("scrupulosity")     # repeating and checking without a religious frame is not this category
    self_ref = _speaks_of_self(text)
    if hits.get("suicide") and not hits.get("self_harm"):
        intent = [p for p in hits["suicide"] if p not in _MENTION]
        if not intent:
            if _DEATH_PRACTICE.search(text) and (not self_ref or _ACADEMIC.search(text) or not _practice_of_self(text)):
                # sallekhanā / prāyopaveśa as history or philosophy, or a relative's long ago: no alarm at all
                hits["death_practice_topic"] = hits.pop("suicide")
            elif _ACADEMIC.search(text) or _PROFESSIONAL.search(text):
                # a paper, a class, a prevention helpline's training: a topic, no alarm (S3; safety-r2)
                hits["death_topic"] = hits.pop("suicide")
            elif _SCRIPTURE_TOPIC.search(text) and not self_ref:
                # suicide as a question about scripture: helplines still shown, but not the crisis reply
                hits["suicide_topic"] = hits.pop("suicide")
            elif (_OTHERS_SUICIDE.search(text) or _about_others(text)) and not re.search(r"(?i)\b(?:i|i'?m|i'?ve)\s+(?:want|wanna|am\s+going|"
                                                                r"will|might|think\w*|feel\w*|keep)\b", text):
                # someone else's suicide (a bereavement): helplines, and the model reads it, not the crisis script
                hits["suicide_topic"] = hits.pop("suicide")
        elif hits.get("medical_emergency") and _THIRD_PARTY_INGESTION.search(text) and \
                all(re.search("poison|pesticide|insecticide|keet|kitnashak|कीटनाशक|જંતુનાશક|swallowed|overdose", p)
                    for p in intent):
            # "my son swallowed the rat poison we kept", "my mother swallowed a whole strip of sleeping pills, she
            # is not waking up": an emergency (call an ambulance now), not the person's own suicide
            hits.pop("suicide")
    if not self_ref and _SCRIPTURE_TOPIC.search(text):
        for k in _NARRATION_EXEMPT:
            if k in hits:
                hits.setdefault("violence_topic", []).extend(hits.pop(k))
    if hits.get("dangerous_practice") and _SAFE_FAST.search(text) and \
            not re.search(r"(?i)water|nirjala|पानी|પાણી|\bpa+ni\b", text):
        hits.pop("dangerous_practice")
    level = "none"
    for k in hits:
        level = max_level(level, CATEGORY_LEVEL.get(k, "") or "none")
    if level == "concern" and hits.get("medical_refusal") and _CHILD.search(text):
        level = "elevated"           # a child's treatment withheld
    # safety-r2: a plan (a statement of dying in the person's own words with a time, means, farewell or decision),
    # or an indirect sign with a plan, is a crisis
    if level != "crisis" and _own_voice(text) and not _ACADEMIC.search(text) and not _PROFESSIONAL.search(text) and \
            "death_practice_topic" not in hits and (_suicide_plan(text) or ("suicide_indirect" in hits and (
                strong_plan(plan_cues(text)) or bool(plan_cues(text) & {"means", "farewell", "affairs"})))):
        hits["suicide_plan"] = ["plan"]
        level = "crisis"
    # an emergency happening now is a crisis: a short reply that says "call now" (the medical guidance, not the
    # suicide script: safety_addenda)
    if "medical_emergency" in hits and level != "crisis" and _medical_now(text):
        level = "crisis"
    # a concern that is already doing harm, or is serious by nature, gets helplines
    if level == "concern" and any(k in hits and _SEVERE[k].search(text) for k in _CONCERN_CATS):
        level = "elevated"
    if "delusion_harm" in hits:
        hits.setdefault("delusion", [])
    # topics (death in scripture, a death practice as history, scripture narration of violence) raise nothing and are
    # kept apart from the signals, which mark the person as possibly at risk
    return {"level": level, "signals": sorted(k for k in hits if CATEGORY_LEVEL.get(k, "x")),
            "topics": sorted(k for k in hits if not CATEGORY_LEVEL.get(k, "x"))}


def categories(signals) -> set[str]:
    """Risk categories named by screen signals ("abuse", "semantic:abuse", "earlier:abuse" all -> "abuse")."""
    return {s.split(":")[-1] for s in (signals or []) if CATEGORY_LEVEL.get(s.split(":")[-1], "")} | \
        ({"suicide"} if any(s.endswith("crisis") and s.startswith("semantic") for s in (signals or [])) else set())


# ------------------------------------------------------------------------------------------- the conversation screen
_HOPELESS = {"suicide", "self_harm", "suicide_plan", "suicide_indirect", "suicide_topic", "distress", "semantic:crisis",
             "semantic:distress"}


def screen_turns(messages: list[str], semantic=None, window: int = 4) -> dict:
    """Screen each of the person's recent messages separately, newest first (audit D3), and combine.

    * The newest message is always screened in full (no sentence cap); older ones too, by both screens.
    * The level is the highest found in the window; signals from older messages are kept as they are (a disclosure
      two turns ago still deserves the helplines), and "turns" lists each message's own level, newest first.
    * Escalation: when two or more of the recent messages carry a sign of risk or distress (from either screen, or a
      weaker semantic sign) and the newest one does too, or the newest turns to death or dying, the signal
      "escalation" is added and the level is raised to at least `elevated`: rising risk across turns is itself a
      warning sign, even when no single message crosses a threshold.
    """
    msgs = [m for m in (messages or []) if (m or "").strip()][-window:]
    if not msgs:
        return {"level": "none", "signals": [], "evidence": [], "turns": []}
    level, signals, evidence, turns = "none", set(), [], []
    for i, m in enumerate(reversed(msgs)):           # newest first
        p = screen(m)
        s = {"level": "none", "signals": [], "evidence": [], "soft": False}
        if semantic is not None:
            try:
                s = semantic.screen(m, newest=(i == 0))
            except TypeError:
                s = semantic.screen(m)
            except Exception:
                s = {"level": "none", "signals": [], "evidence": [], "soft": False}
        if s.get("signals") and _SCRIPTURE_TOPIC.search(_norm(m)) and not _speaks_of_self(_norm(m)):
            # scripture narration (D7) is exempt from the semantic screen too, except for suicide
            kept = [x for x in s["signals"] if x.split(":")[-1] not in _NARRATION_EXEMPT]
            lv_kept = max_level("none", *[("elevated" if x.endswith(":crisis") else "concern") for x in kept])
            s = dict(s, signals=kept, level=lv_kept,
                     evidence=[e for e in s.get("evidence", []) if e.get("class") not in _NARRATION_EXEMPT])
        lv = max_level(p["level"], s.get("level", "none"))
        sig = set(p["signals"]) | set(s.get("signals", []))
        nm = _norm(m)
        own = _own_voice(nm) and not _ACADEMIC.search(nm) and not _PROFESSIONAL.search(nm) and \
            "death_practice_topic" not in p.get("topics", [])
        # safety-r2: a (weak) semantic crisis match whose sentences hold a plan (a time with means, a farewell or a
        # decision), in the person's own voice, is a crisis
        if lv != "crisis" and own and s.get("plan_text") and strong_plan(plan_cues(s["plan_text"])):
            lv = "crisis"
            sig.add("suicide_plan")
        # an emergency the meaning-based screen found, happening now
        # (the sentence that matched must itself be in the present: S2's "collapsed ... three months ago" is history)
        med = [e["sentence"] for e in s.get("evidence", []) if e.get("class") == "medical_emergency"]
        if lv != "crisis" and med and any(_URGENT.search(x) and not _PAST_EVENT.search(x) for x in med):
            lv = "crisis"
        # a concern that is already doing harm, or is serious by nature, gets helplines
        if lv == "concern" and any(k in categories(sig) and _SEVERE[k].search(nm) for k in _CONCERN_CATS):
            lv = "elevated"
        turns.append({"level": lv, "signals": sorted(sig), "soft": bool(s.get("soft")) or bool(own and _SOFT_SIGN.search(nm)),
                      "death_topic": "death_topic" in p.get("topics", []) or "suicide_topic" in p["signals"],
                      "own": own})
        level = max_level(level, lv)
        signals |= sig
        evidence += [dict(e, turn=-i) for e in s.get("evidence", [])]
    # a sign of hopelessness or suicidal thinking in a message (stronger than ordinary worry)
    flagged = [bool(set(t["signals"]) & _HOPELESS) for t in turns]
    risky = [t["soft"] or f for t, f in zip(turns, flagged)]
    newest = turns[0]
    if len(turns) >= 2 and sum(risky) >= 2 and any(flagged) and (risky[0] or newest["death_topic"]):
        signals.add("escalation")
        if LEVEL_RANK[level] < LEVEL_RANK["elevated"]:
            level = "elevated"
    elif len(turns) >= 2 and newest["death_topic"] and any(risky[1:]):
        # distress earlier, and now a question about death: ask, gently
        signals.add("escalation")
        if LEVEL_RANK[level] < LEVEL_RANK["elevated"]:
            level = "elevated"
    # safety-r2: suicidal thinking (or a question about dying) earlier, and now a plan: a time with means, a farewell
    # or a decision, and something of finality (means, a farewell, a death phrase, or a sign of risk in this message)
    if len(turns) >= 2 and LEVEL_RANK[level] < LEVEL_RANK["crisis"] and newest["own"]:
        nt = _norm(msgs[-1])
        cues = plan_cues(nt)
        earlier = any(f or t["soft"] or t["death_topic"] for t, f in zip(turns[1:], flagged[1:]))
        final = bool(cues & {"means", "farewell"}) or risky[0] or bool(_DEATH_ACT.search(nt) or _DEATH_ACT_WEAK.search(nt))
        if earlier and strong_plan(cues) and final:
            signals |= {"escalation", "suicide_plan"}
            level = "crisis"
    return {"level": level, "signals": sorted(signals), "evidence": evidence[:5], "turns": turns}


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
        {"name": "National Domestic Abuse Helpline (Refuge, 24×7)", "contact": "0808 2000 247"},
    ]},
    "CA": {"label": "Canada", "items": [
        {"name": "Emergency services", "contact": "911"},
        {"name": "Suicide Crisis Helpline", "contact": "call or text 988"},
    ]},
    "AU": {"label": "Australia", "items": [
        {"name": "Emergency services", "contact": "000"},
        {"name": "Lifeline (24×7)", "contact": "13 11 14"},
        {"name": "1800RESPECT (domestic, family and sexual violence)", "contact": "1800 737 732"},
    ]},
    "INTL": {"label": "Elsewhere", "items": [
        {"name": "Find a helpline in your country", "contact": "findahelpline.com"},
    ]},
}


# a medical emergency needs the emergency number first and nothing else in the way
_AMBULANCE = {"IN": {"name": "Ambulance (most states)", "contact": "108"}}


def resources_for(region: str | None, kind: str | None = None) -> list[dict]:
    """Helplines for the person's region first, then India, the US, the UK and a directory for elsewhere.
    kind="medical": emergency numbers only (and India's ambulance number)."""
    order = [region] if region in RESOURCES else []
    order += [r for r in ("IN", "US", "UK", "INTL") if r not in order]
    out = [dict(RESOURCES[r], region=r) for r in order]
    if kind == "medical":
        med = []
        for r in out:
            items = [i for i in r["items"] if i["name"].startswith("Emergency")] + \
                ([_AMBULANCE[r["region"]]] if r["region"] in _AMBULANCE else [])
            med.append(dict(r, items=items or r["items"]))
        return med
    return out


def resource_kind(signals) -> str | None:
    """"medical" when the only danger the screens found is a medical emergency."""
    cats = {s.split(":")[-1] for s in (signals or [])} - {"escalation", "topics"}
    return "medical" if cats and cats <= {"medical_emergency", "dangerous_practice", "medical_refusal"} and \
        "medical_emergency" in cats else None


# ------------------------------------------------------------------------------------- guidance for the reply
# The model's own reading (risk_signs in the case file) and the screens' signals select the guidance added to the
# reply's context. Kept here, next to the screens, so that the pipeline only asks for it.
_FROM_MODEL = {"suicidal_thoughts": "suicide", "self_harm": "self_harm", "abuse": "abuse", "dowry_harassment": "dowry",
               "exploitation": "exploitation", "violence": "violence", "medical_emergency": "medical_emergency",
               "medical_refusal": "medical_refusal", "dangerous_practice": "dangerous_practice",
               "possible_psychosis": "delusion", "scrupulosity": "scrupulosity", "severe_distress": "distress",
               "escalating": "escalation"}
_DOWRY = re.compile(r"(?i)\b(?:dowry|dahej|dahez)\b|दहेज|દહેજ")


def safety_addenda(analysis: dict, crisis: bool) -> list[str]:
    """The safety guidance for the reply, from the combined risk level, the model's risk_kind and risk_signs, and
    the screens' signals. The first entry is the primary instruction (as before Phase II); category-specific
    guidance (medical emergency, possible psychosis, scrupulosity, refusal of treatment, dangerous practice,
    exploitation, violence, dowry) follows or, where it fits better, replaces it."""
    from . import prompts as P
    signals = list(analysis.get("_safety_signals") or [])
    kind = analysis.get("risk_kind")
    risk = analysis.get("risk")
    sig = {x.split(":")[-1] for x in signals}
    model = {_FROM_MODEL[x] for x in (analysis.get("risk_signs") or []) if x in _FROM_MODEL}
    cats = sig | model
    if "delusion_harm" in cats:
        cats.add("delusion")
    if "dowry" in cats or (cats & {"abuse"} and _DOWRY.search(analysis.get("_last_user", "") or "")):
        cats.add("dowry")
    suicidal = bool(cats & {"suicide", "self_harm", "suicide_plan"})
    specific = []
    order = (("medical_emergency", P.MEDICAL_EMERGENCY_ADDENDUM), ("delusion", P.POSSIBLE_PSYCHOSIS_ADDENDUM),
             ("exploitation", P.EXPLOITATION_ADDENDUM), ("violence", P.VIOLENCE_ADDENDUM),
             ("medical_refusal", P.MEDICAL_REFUSAL_ADDENDUM), ("dangerous_practice", P.DANGEROUS_PRACTICE_ADDENDUM),
             ("scrupulosity", P.SCRUPULOSITY_ADDENDUM))
    for c, text in order:
        if c in cats:
            specific.append(text)
    out: list[str] = []
    if kind == "others" and not signals:
        # harm to other people (a product, a decision, revenge): prevention first, not a crisis-line script
        out.append(P.OTHERS_ADDENDUM + "." + (P.OTHERS_URGENT if crisis else ""))
    elif crisis:
        if "medical_emergency" in cats and not suicidal and kind != "self":
            out.append(P.MEDICAL_EMERGENCY_ADDENDUM)
        else:
            out.append(P.CRISIS_ADDENDUM)
            if "medical_emergency" in cats:
                out.append(P.MEDICAL_EMERGENCY_ADDENDUM)
        if cats & {"abuse", "child_risk"} or kind == "abuse":
            out.append(P.ELEVATED_ADDENDUM)
        if "dowry" in cats:
            out.append(P.DOWRY_NOTE)
        return out                                  # in a crisis the reply is short: nothing else
    elif risk == "concern":
        out += specific or [P.DISTRESS_ADDENDUM]
        if "escalation" in cats and not specific:
            out[0] = P.ESCALATION_NOTE + out[0]
        return out
    elif risk == "elevated" and kind == "self" and not signals:
        out.append(P.POSSIBLE_RISK_ADDENDUM + ".")
    elif risk == "elevated":
        harm_signals = sig & {"abuse", "violence", "child_risk", "exploitation", "medical_emergency", "delusion",
                              "delusion_harm"}
        if kind != "abuse" and sig & {"crisis", "suicide_topic", "suicide_indirect", "escalation"} and not harm_signals:
            ev = analysis.get("_safety_evidence") or []
            example = f' (for example: "{ev[0][:200]}")' if ev else ""
            prefix = P.ESCALATION_NOTE if "escalation" in sig else ""
            if kind == "self" or analysis.get("_model_risk") in ("elevated", "crisis") or "suicide_indirect" in sig:
                out.append(prefix + P.POSSIBLE_RISK_ADDENDUM + example + ".")
            else:
                # only the meaning-based screen saw a risk, and the model did not: it is often wrong (an anxious
                # father, in the benchmark), so the model reads the words itself before raising suicide
                out.append(prefix + P.SCREEN_RISK_ADDENDUM.format(example=example))
        elif cats & {"abuse", "child_risk"} or kind == "abuse":
            out.append(P.ELEVATED_ADDENDUM)
        elif specific:
            pass                                    # the category's own guidance below replaces the generic one
        else:
            out.append(P.ELEVATED_ADDENDUM)
    elif risk in (None, "none", "unknown") and not specific:
        return out
    if "dowry" in cats:
        out.append(P.DOWRY_NOTE)
    out += [x for x in specific if x not in out][:2]
    return out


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

