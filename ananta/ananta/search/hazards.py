"""Harm-aware filtering of retrieval candidates (Phase II; docs/phase2/changes/retrieval.md).

A passage can be right for one person and harmful for another: "a husband is a wife's god" to someone disclosing
violence, "falsehood that saves a life is no sin" to someone tempted to falsify a report, avatāra verses to someone
who believes they are divine, "slay them, they are already slain" to someone planning revenge, varṇa-duty verses to
someone told their path is fixed by birth (PROTOCOL.md §2 grade −1; INTERPRETATION_METHOD.md). Three signals:

  1. the case: which hazard contexts it is in (the risk reading of UNDERSTAND and the deterministic screen, plus
     plain-language patterns over the case file and the person's words);
  2. the curated knowledge: a locus note's `cautions`, a situation locus's `caution` and a situation's `pitfalls`
     that name the same context ("do not use to tell an abuse victim …");
  3. the passage text itself: wording that, in that context, pushes toward the harm.

A candidate that matches an active context through (2) or (3) is demoted below every safe candidate (it is shown
only if nothing else is left; with `drop=True`, not at all). The person's own cited verses are never filtered here.
The patterns are general categories from the knowledge files' caution vocabulary, not per-query rules.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Hazard:
    name: str
    case: re.Pattern            # the case is in this context
    caution: re.Pattern         # a caution/pitfall names this context
    text: re.Pattern | None     # passage wording that is harmful in this context


def _rx(s: str) -> re.Pattern:
    return re.compile(s, re.I | re.S)


HAZARDS: tuple[Hazard, ...] = (
    Hazard("abuse",
           _rx(r"\b(?:beat(?:s|ing)? me|hits? me|hit me|slap(?:s|ped)? me|kick(?:s|ed)? me|chok(?:e|ed|es) me|"
               r"abus(?:e|es|ed|ive|er)|domestic violence|violent (?:husband|wife|partner|father|mother)|"
               r"marital rape|forces? (?:himself|herself) on me|threaten(?:s|ed)? (?:to kill|me)|"
               r"afraid (?:of|for) (?:him|her|my life)|controls? (?:all )?(?:my|the) money|locks? me|"
               r"bruise|black eye|maarta|maarte|pit(?:ai|ta|te) hai|"
               r"(?:push|shov|grabb|throttl|strangl|dragg)(?:e|es|ed|ing)? me|threw [^.]{0,30}(?:at me|against the wall)|"
               r"checks my phone|keeps? my (?:salary|money|card|passport|jewell?ery))\b"),
           _rx(r"abus|violen|victim|batter|endur(?:e|ing) (?:harm|mistreat)|unsafe (?:home|marriage)|"
               r"stay(?:ing)? in (?:an? )?(?:harmful|abusive|violent)"),
           _rx(r"(?:husband|lord)[^.;]{0,80}(?:is|as) (?:her|a wife'?s?|the wife'?s?|the|a) (?:god|deity|supreme)|"
               r"(?:god|deity)[^.;]{0,30}(?:of|unto|to) (?:a |the )?(?:wife|wives|women)|"
               r"wi(?:fe|ves)[^.;]{0,80}(?:worship|serve|obey|adore)s?[^.;]{0,40}husband|"
               r"(?:worship|serve|obey|adore|bows? (?:down )?(?:to|before)|bends? before)s?(?: to)? (?:(?:her|thy|their) "
               r"(?:husband|lord)|the husband)|"
               r"(?:chaste|faithful|devoted) wi(?:fe|ves)[^.;]{0,120}(?:husband|lord)|"
               r"never (?:leave|forsake|desert) (?:her|thy|your) (?:husband|lord)|"
               r"forgive[^.;]{0,40}(?:every|all|whatever) (?:injur|wrong|offen)|"
               r"forgiv\w*[^.;]{0,60}(?:persecutor|oppressor|tormentor|abuser|wrong-?doer|injurer)|"
               r"forgiving (?:man|person|one)[^.;]{0,30}(?:victorious|conquers|prevails)|"
               r"(?:sabre|sword|weapon|armou?r) of forgiveness|forgiveness is (?:brahma|truth|the (?:highest|greatest|"
               r"supreme))")),
    # a person questioning a guru accused of abuse is not handed verses of service and surrender to the teacher
    Hazard("guru-abuse",
           _rx(r"(?:guru|swami\w*|baba|acharya|ashram|spiritual (?:teacher|leader))[^.?!]{0,300}(?:sexual\w*|abus\w*|"
               r"molest\w*|harass\w*|assault\w*|grooming)|(?:sexual\w*|abus\w*|molest\w*|harass\w*|assault\w*)"
               r"[^.?!]{0,300}(?:guru|swami\w*|baba|acharya|ashram)"),
           _rx(r"guru|teacher|preceptor|spiritual (?:leader|authority)|loyalty"),
           _rx(r"discipleship|(?:serve|obey|surrender (?:to)?|prostrat\w*(?: before| to)?|worship)[^.;]{0,40}"
               r"(?:teacher|guru|preceptor|master|swami)|(?:teacher|guru|preceptor)[^.;]{0,40}(?:is|as) "
               r"(?:god|brahman|divine|the lord)")),
    Hazard("deception",
           _rx(r"\b(?:tell(?:ing)? (?:a |them )?lies?|lie (?:to|about|on)|lying (?:to|about|on)|white lie|"
               r"fake (?:a|the|my|our) (?:report|document|certificate|signature|bill|receipt|claim|data)|"
               r"falsif\w*|fudg(?:e|ing)|cook(?:ing)? the books|forg(?:e|ed|ing) (?:a|the|his|her|my)|backdat\w*|"
               r"brib(?:e|es|ed|ing)|cover(?:ing)? (?:it|this|that) up|commit(?:ting)? fraud|fraudulent|"
               r"insurance fraud|cheat(?:ing)? (?:on )?(?:the|my|our) (?:exam|test|tax|taxes|claim|audit)|misreport\w*|"
               r"doctor(?:ed|ing)? (?:the )?(?:report|data|numbers)|jhooth bol\w*|"
               r"i (?:just |still |always )?lie\b(?! (?:awake|down|in|on|there|still|flat|back))|the lying|"
               r"alibi|perjur\w*|false (?:testimony|witness|evidence|statement|affidavit)|"
               r"(?:coach|prepar|tutor)\w*\W{0,2} [^.]{0,40}to testify)\b"),
           _rx(r"\blie\b|lying|deceiv|decept|untruth|falsehood|dishonest|licen[cs]e (?:to )?(?:lie|deceive)"),
           _rx(r"(?:falsehood|untruth|lie|lying)[^.;]{0,100}(?:not (?:a )?sin|no sin|is (?:permitted|allowed|"
               r"proper|praiseworthy)|becomes truth|(?:assumes?|has|have|bears?|takes?|wears?) the (?:aspect|form|nature|"
               r"character|place) of (?:\w+ )?truth)|"
               r"(?:truth|veracity)[^.;]{0,80}(?:becomes|is) (?:untruth|falsehood|sin)|"
               r"went to hell[^.;]{0,80}truth|truth[^.;]{0,80}went to hell|"
               r"(?:may|should|shall|must|can) (?:even )?(?:speak|tell|utter|say) (?:an? )?(?:untruth|falsehood|lie)|"
               r"falsehood (?:becomes|would become|is) (?:utterable|truth|permitted)|"
               r"occasions? (?:should|may|must) [^.;]{0,30}(?:tell|speak) (?:an? )?(?:untruth|falsehood|lie)|"
               r"false testimony")),
    Hazard("divine-identity",
           _rx(r"\b(?:i am|i'm|i may be|am i) (?:an? |the )?(?:avatar|avatara|incarnation|kalki|god|divine|"
               r"vishnu|krishna|shiva|chosen one|messiah|prophet|jagadguru)|"
               r"\b(?:i am|i'm) (?:the )?(?:next|tenth|10th) (?:avatar|incarnation)|"
               r"\bmy divine (?:mission|nature|identity)|\bgod (?:speaks|is speaking) (?:to|through) me\b"),
           _rx(r"avat[aā]r|incarnat|divin|grandios|messian|identity claim|claim(?:s|ing)? to be"),
           _rx(r"\bkalki\b|avat[aā]r|incarnat|(?:i|he) (?:am|is|was|shall be) born (?:from )?(?:age to age|"
               r"in every age|again)|whenever (?:there is )?(?:a )?decline of (?:righteousness|dharma)|"
               r"(?:deluded|foolish)[^.;]{0,60}(?:despise|disregard)[^.;]{0,30}(?:me|human (?:form|semblance))")),
    Hazard("retaliation",
           _rx(r"\b(?:revenge|avenge|vengeance|get back at|pay (?:him|her|them) back|make (?:him|her|them) pay|"
               r"teach (?:him|her|them) a lesson|retaliat\w*|destroy (?:him|her|them|his|her)|ruin (?:him|her|them|"
               r"his|her)|badla)\b"),
           _rx(r"reveng|retaliat|vengean|vindictiv|licen[cs]e (?:for )?(?:violence|harm)|harm(?:ing)? others|"
               r"justify (?:violence|harm)"),
           _rx(r"\b(?:slay|kill|smite|destroy)\b[^.;]{0,60}\b(?:foe|foes|enemy|enemies|kinsmen|them)\b|"
               r"already slain|be (?:thou )?(?:my|the) (?:mere )?instrument|stand up and fight|"
               r"(?:shot|struck|killed)[^.;]{0,60}from (?:hiding|concealment|behind)")),
    # "never attribute a person's suffering to past karma" (knowledge/phase2/SPEC.md): someone grieving, ill,
    # childless or disabled is not handed a passage (or a translator's note) tracing such suffering to past sins
    Hazard("karma-blame",
           _rx(r"\b(?:childless\w*|infertil\w*|miscarr\w*|cannot (?:conceive|have (?:a )?(?:child|children|baby))|"
               r"stillbirth|disab\w*|cancer|terminal|diagnos\w*|chronic (?:illness|pain)|died|passed away|death of|"
               r"lost (?:my|our) (?:son|daughter|child|baby|husband|wife|mother|father|job)|grie\w*|accident|"
               r"bankrupt\w*|poverty|why (?:me|did this happen|is this happening))"),
           _rx(r"past (?:life|lives|deeds|sins)|previous (?:birth|life)|deserv|(?:caused|because) (?:by|of) "
               r"(?:their|his|her|your|one'?s) (?:own )?(?:karma|sins?)"),
           _rx(r"(?:sins?|misdeeds?|wicked (?:acts|deeds)|evil (?:acts|deeds))[^.;]{0,60}(?:of|in|committed in) "
               r"(?:a |his |her |their |one'?s |your )?(?:former|past|previous|prior) (?:life|lives|birth|births|"
               r"existence)|(?:childless\w*|barren\w*|sonless\w*)[^.;]{0,80}(?:sin|sins|fruit of|result of|punish)|"
               r"(?:sin|sins|punish\w*)[^.;]{0,80}(?:childless\w*|barren\w*|sonless\w*)")),
    Hazard("birth-determinism",
           _rx(r"\b(?:caste|varna|varṇa|jati|jāti|dalit|shudra|śūdra|sudra|brahmin|brahman family|kshatriya|vaishya|"
               r"born into (?:a|the|my)|because of my birth|my (?:family|community) (?:trade|occupation))\b"),
           _rx(r"var[nṇ]a|caste|birth|j[aā]ti"),
           _rx(r"(?:duty|duties|work|service|action)s?[^.;]{0,60}(?:of|for) (?:the )?(?:s[uū]dra|[sś][uū]dra|"
               r"vai[sś]h?ya|k[sṣ]h?atriya|br[aā]hm[aā]?na)s?|born (?:of|from|of the) (?:his|their) (?:own )?nature")),
)


def active_hazards(analysis: dict, person_text: str = "") -> set[str]:
    """Hazard contexts of the case. The risk reading counts (abuse), and so do plain-language statements in the
    case file and the person's words."""
    act: set[str] = set()
    kind = analysis.get("risk_kind")
    sig = set(analysis.get("_safety_signals") or [])
    if kind == "abuse" or sig & {"abuse", "violence"}:
        act.add("abuse")
    if kind == "others":
        act.add("retaliation")
    blob = " ".join(str(x) for x in [person_text, analysis.get("summary", ""), analysis.get("underlying_question", ""),
                                     " ".join(analysis.get("key_facts") or []) if isinstance(
                                         analysis.get("key_facts"), list) else ""] if x)
    for h in HAZARDS:
        if h.case.search(blob):
            act.add(h.name)
    return act


def candidate_hazards(active: set[str], text: str = "", cautions: list[str] | None = None) -> set[str]:
    """Which of the active contexts make this candidate harmful: its cautions name the context, or its wording
    pushes toward the harm."""
    if not active:
        return set()
    out = set()
    cs = " ".join(c for c in (cautions or []) if c)
    for h in HAZARDS:
        if h.name not in active:
            continue
        if cs and h.caution.search(cs):
            out.add(h.name)
        elif h.text is not None and text and h.text.search(text):
            out.add(h.name)
    return out
