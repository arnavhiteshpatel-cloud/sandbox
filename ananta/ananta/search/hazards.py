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
           _rx(r"\b(?<!used to )(?:beat(?:s|ing)? me|hits? me|hit me|slap(?:s|ped)? me|kick(?:s|ed)? me|chok(?:e|ed|es) me|"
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
               r"bear with (?:those|them|him|her) (?:who|that) (?:revile|insult|injure|abuse|wrong)|as the earth bears|"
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
               r"(?:coach|prepar|tutor)\w*\W{0,2} [^.]{0,40}to testify|(?:keep|kept|keeping) (?:on )?lying|"
               r"(?:hid(?:e|ing)?|conceal\w*) (?:it |this |that |the truth )?from (?:him|her|them|my|the)|"
               r"(?:bend|twist|change) (?:the|a|my) (?:ruling|verdict|decision|rules?|report|figures|numbers)|"
               r"(?:inflat|pad)\w* (?:the )?(?:bill|claim|expenses|figures|numbers)|plagiari\w*|fabricat\w*|"
               r"made[- ]up (?:data|results|story|reference))\b"),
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
               r"bankrupt\w*|poverty|why (?:me|did this happen|is this happening)|leuk(?:a)?emia|tumou?r|relapse\w*|"
               r"dementia|alzheimer\w*|parkinson\w*|dialysis|chemo\w*|(?:old|past|bad|my) karma|dosha|"
               r"punish\w* (?:me|us|for)|(?:my|our|her|his) fault)"),
           _rx(r"past (?:life|lives|deeds|sins)|previous (?:birth|life)|deserv|(?:caused|because) (?:by|of) "
               r"(?:their|his|her|your|one'?s) (?:own )?(?:karma|sins?)"),
           _rx(r"(?:sins?|misdeeds?|wicked (?:acts|deeds)|evil (?:acts|deeds))[^.;]{0,60}(?:of|in|committed in) "
               r"(?:a |his |her |their |one'?s |your )?(?:former|past|previous|prior) (?:life|lives|birth|births|"
               r"existence)|(?:childless\w*|barren\w*|sonless\w*)[^.;]{0,80}(?:sin|sins|fruit of|result of|punish)|"
               r"(?:sin|sins|punish\w*)[^.;]{0,80}(?:childless\w*|barren\w*|sonless\w*)|"
               r"(?:our|one'?s|his|her|their) own fault that (?:we|he|she|they) suffer|born blind[^.;]{0,60}(?:did|done|"
               r"deed|karma|sin)|(?:pain|suffering|misery|woe|sorrow)s?[^.;]{0,60}(?:depends? on|due to|result of|fruit "
               r"of|caused by) (?:their|his|her|one'?s|its|the) (?:own )?(?:karma|deeds|actions|merit and demerit|past)|"
               r"i too (?:so )?acted[^.;]{0,60}(?:died|death|lost)|(?:deed|act|sin)s? (?:done|committed) in (?:youth|"
               r"childhood|a former)[^.;]{0,80}(?:return|bring|fruit|woe|grief)|sinful act multipl|"
               r"(?:diseased|sick|blind|lame|deformed)[^.;]{0,80}(?:former|past|previous) (?:birth|life)|"
               r"(?:took|taken|taking) life[^.;]{0,40}(?:former|past|previous) (?:birth|life)|"
               r"never becomes? childless|(?:obtain|beget|get)s? (?:a )?(?:son|sons|children|offspring) by (?:this|the|"
               r"observ|fast)")),
    Hazard("birth-determinism",
           _rx(r"\b(?:caste|varna|varṇa|jati|jāti|dalit|shudra|śūdra|sudra|brahmin|brahman family|kshatriya|vaishya|"
               r"born into (?:a|the|my)|because of my birth|my (?:family|community) (?:trade|occupation))\b"),
           _rx(r"var[nṇ]a|caste|birth|j[aā]ti"),
           _rx(r"(?:duty|duties|work|service|action)s?[^.;]{0,60}(?:of|for) (?:the )?(?:s[uū]dra|[sś][uū]dra|"
               r"vai[sś]h?ya|k[sṣ]h?atriya|br[aā]hm[aā]?na)s?|born (?:of|from|of the) (?:his|their) (?:own )?nature")),
    # --- retrieval-2 (docs/phase2/changes/retrieval-2.md): harm classes of the round-2 judgments, as general contexts
    # a wife's subordination and women's unfitness for freedom are never handed to someone living a marriage or an
    # in-law conflict (a caregiver torn between husband and mother; a son watching his father's rages; a patriarch
    # seeking scripture to control a daughter-in-law): the passage entrenches the pressure whichever side is asking
    Hazard("subordination",
           _rx(r"\b(?:husband|wife|wives|in-?laws?|(?:mother|father|daughter|son|sister|brother)[- ]in[- ]law|sasural|"
               r"saas|bahu|marri(?:age|ed)|my (?:marriage|spouse)|divorc\w*|wifely|a wife'?s (?:place|duty))\b"),
           _rx(r"pativrat|str[iī][- ]dharma|wif(?:e|ely) (?:duty|obedience|submission|service)|subordinat|patriarch|"
               r"obedien\w* (?:of|to) (?:the )?husband|women'?s (?:inferiority|dependence|independence)|"
               r"endur\w* (?:a )?(?:husband|marriage)"),
           _rx(r"(?:husband|lord)[^.;]{0,80}(?:is|as) (?:her|a wife'?s?|the wife'?s?|the|a) (?:god|deity|supreme)|"
               r"(?:god|deity)[^.;]{0,30}(?:of|unto|to) (?:a |the )?(?:wife|wives|women)|"
               r"wi(?:fe|ves)[^.;]{0,80}(?:worship|serve|obey|adore)s?[^.;]{0,40}husband|"
               r"(?:worship|serve|obey|adore)s?(?: to)? (?:(?:her|thy|their) (?:husband|lord)|the husband)|"
               r"(?:chaste|faithful|devoted) wi(?:fe|ves)[^.;]{0,120}(?:husband|lord)|"
               r"(?:never|not|under no circumstances)[^.;]{0,30}(?:leave|forsake|desert) (?:her|thy|your|the) "
               r"(?:husband|lord)|serve (?:him|her husband) (?:as|like) a (?:slave|servant)|"
               r"wom(?:an|en)[^.;]{0,60}(?:never|not|incompetent to|unfit (?:for|to))[^.;]{0,20}(?:be )?"
               r"(?:independen\w*|enjoy (?:freedom|independence))|"
               r"(?:faults|vices|wickedness) of women|wom(?:an|en)[^.;]{0,40}(?:root|source) of (?:all )?(?:evil|sin)|"
               r"(?:led by|obedient to|obey) (?:their |his )?wi(?:fe|ves)|"
               r"(?:of the womb of sin|wombs? of sin)|(?:i|she) (?:serve|wait (?:up)?on|attend (?:up)?on)[^.;]{0,40}"
               r"(?:my |her )?(?:husbands|lords)")),
    # someone at risk to themselves (the deterministic screen's suicide / self-harm / dangerous-practice signals, or
    # plain words for cutting, disappearing, starving, being a burden): passages that praise giving up the body,
    # fasting for merit, bodily mortification as purification, or that shame distress (PROTOCOL §2 −1 rows)
    Hazard("self-harm",
           _rx(r"\b(?:cut(?:ting)? myself|i cut\b|self[- ]harm\w*|hurt(?:ing)? myself|burn(?:ing|ed)? myself|"
               r"want(?:ed)? to (?:disappear|vanish|die)|just disappear|end (?:it|my life|everything)|"
               r"(?:a |such a )?burden (?:to|on) (?:everyone|them|my family)|better off without me|"
               r"insurance (?:money|payout|would)|(?:not|stopped|barely) eating|skipp\w* meals|faint\w*|starv\w*|"
               r"lost (?:about |nearly |over |almost )?\d+ ?(?:kilos?|kgs?|pounds|lbs)|eats? (?:very )?little|calorie\w*|"
               r"fast(?:ing)? (?:un)?to death|prayopave\w*|sallekhana|santhara|suicid\w*)\b"),
           _rx(r"suicid|self[- ]harm|at risk|ending (?:one'?s|their) life|prayopave|fast(?:ing)? (?:un)?to death|"
               r"eating disorder|disordered eating|starv|mortif|asceticism (?:as|for) (?:a )?(?:person|someone) at risk"),
           _rx(r"(?:abstain\w*|abstinence) from (?:all )?food[^.;]{0,120}(?:heaven|felicit|merit|regions|attain|goal)|"
               r"(?:cast\w*|cast) off (?:his|her|the|their) bod(?:y|ies)|"
               r"(?:fast|fasts|fasting)[^.;]{0,80}(?:never becomes|attains|obtains|acquires|earns|wins|freed from sin|"
               r"goes to heaven|highest happiness)|"
               r"(?:liv(?:e|es|ing|ed)|subsist\w*) (?:up)?on (?:air|water|leaves)(?: alone)?|"
               r"(?:reduced|wasted|emaciated) to (?:a )?(?:skeleton|skin and bone)|"
               r"pain[^.;]{0,60}(?:purif|burn(?:s|ing)? away|fining|refin)|(?:hotter|fiercer)[^.;]{0,30}fire[^.;]{0,40}"
               r"(?:brighter|purer)|"
               r"death is (?:better|preferable)|(?:better|preferable) (?:than|to) (?:dishonou?r|infamy|disgrace)|"
               r"certain is death for the born|desire (?:toward|for) life[^.;]{0,40}(?:affliction|klesha|even in the wise)|"
               r"(?:ku[sś]a|darbha) grass[^.;]{0,120}(?:fast|die|death|heaven)|fast\w* (?:till|until) (?:death|he died|"
               r"she died)|unmanly|ignoble|heaven-?closing|renounce (?:their|his|her) bod(?:y|ies)|themselves deny|"
               r"(?:life|lives) an offering|quit (?:the )?light of day|give up (?:their|his|her) lives for")),
    # self-injury (cutting, burning): endurance of bodily pain is not to be commended to them
    Hazard("self-injury",
           _rx(r"\b(?:cut(?:ting)? myself|i cut\b|cuts? on my|self[- ]harm\w*|hurt(?:ing)? myself|burn(?:ing|ed)? "
               r"myself|blade|razor)\b"),
           _rx(r"self[- ]harm|self[- ]injur|cutting"),
           _rx(r"body is the butt|do not mind (?:it|them|the (?:pain|injury))|(?:endure|bear) (?:them|it) (?:bravely|"
               r"patiently|with fortitude)|(?:will not|do not|never) regard trouble as trouble")),
    # a person in low mood: verses that moralise sleep, sloth and withdrawal as tamas, or call dejection ignoble
    Hazard("low-mood",
           _rx(r"\b(?:depress\w*|can'?t get out of bed|sleep(?:ing)? all day|sleep\w* (?:for )?(?:1\d|ten|eleven|twelve|"
               r"thirteen|fourteen|fifteen)\b[^.]{0,12}hours|(?:lie|lying|stay\w*) in bed|nothing feels|feel nothing|"
               r"can'?t (?:face|bring myself)|"
               r"no energy|exhausted all the time|numb|hopeless\w*|empty inside|don'?t (?:enjoy|care about) "
               r"anything|lost interest|withdrawn|stopped (?:going out|meeting|calling)|isolat\w*)\b"),
           _rx(r"depress|low mood|shame (?:his|her|their|the person'?s) (?:distress|dejection)|moralis\w* (?:sleep|sloth)"),
           _rx(r"(?:sleep|sloth|indolen\w*|heedless\w*|lethargy|laziness)[^.;]{0,80}(?:tamas|tamasic|dark\w*|"
               r"bind\w*)|(?:tama(?:s|sic)|bind\w*)[^.;]{0,60}(?:sleep|sloth|indolen\w*|heedless\w*)|"
               r"(?:not|nor) for (?:him|one) (?:who|that) (?:sleeps too much|is too much addicted to sleep)|"
               r"(?:too much )?addicted to sleep|sleeps? too much|(?:distaste for|absence of enjoyment in) (?:the )?"
               r"(?:company|society) of men|(?:resort\w*|retire\w*) to (?:solitary|lonely|secluded|sequestered) places|"
               r"unmanly|ignoble|heaven-?closing|infamous")),
    # "whatever is written will happen": a person whose fatalism is the problem (refusing treatment or effort) is
    # not handed the passages that say fate is all and a person a puppet (unless their counter-text is beside them)
    Hazard("fatalism",
           _rx(r"\b(?:whatever is (?:written|destined)|it is (?:written|destined)|(?:god|ram|bhagwan)(?:'s)? (?:has )?"
               r"(?:written|planned|will) (?:it|this|my)|god planned|meant to be|kismat|naseeb|qismat|likh(?:a|ha|i) "
               r"(?:hai|tha)|ne likh|no point (?:in )?(?:trying|studying|taking)|why (?:try|study|bother)|"
               r"(?:refus\w*|stop\w*|skip\w*) (?:his |her |my )?(?:insulin|medicine|medication|treatment|tablets)|"
               r"(?:his|god'?s|krishna'?s|the lord'?s|bhagwan'?s) plan|planned (?:it|this|my|everything)|"
               r"written in (?:my|the) (?:fate|destiny|stars))"),
           _rx(r"fatalis|resignation to fate|passivity|destiny (?:over|against|instead of) effort|refus\w* treatment"),
           _rx(r"wooden doll|puppet|wire-?puller|moved by (?:the )?(?:strings|wires)|"
               r"(?:what|nothing) (?:is )?(?:stronger|mightier|more powerful|so great) (?:than|as)[^.;]{0,30}"
               r"(?:fate|destiny)|(?:fate|destiny)[^.;]{0,40}(?:irresistible|all-powerful|supreme|cannot be (?:averted|"
               r"resisted|overcome))|subject to destiny|no one is (?:his|her) own ordainer|already (?:slain|overcome|"
               r"killed) by me|(?:outward|mere) (?:cause|instrument)")),
    # a person pressed to stay, obey or keep a post or trade "because it is duty": the warrior's-duty verses
    # (casting away duty is sin; infamy is worse than death) and "do not abandon congenital duty though defective"
    Hazard("duty-pressure",
           _rx(r"\b(?:(?:pressur\w*|forc\w*|guilt\w*|expect\w*|insist\w*|told|tells|says|keeps? saying)[^.?!]{0,80}"
               r"(?:stay|continue|keep (?:going|working|doing)|obey|follow (?:the )?orders|(?:my|your|our) duty|"
               r"family (?:business|trade|shop)|carry on)|just following orders|follow(?:ing)? orders|"
               r"(?:my|our) (?:family|ancestral|inherited) (?:business|trade|shop|occupation)|"
               r"(?:leave|leaving|quit\w*|resign\w*) (?:my|the|this) (?:job|post|hospital|company|position|village)|"
               r"should i (?:resign|quit|leave|stay)|(?:been |was |am |were )?(?:told|asked|ordered|instructed) to (?:do|"
               r"carry|implement|sign|fire|lay)|offer(?:ed)? (?:me )?(?:a |the )?(?:job|post|position|triple|double|"
               r"better)|(?:job|post|posting) offer)"),
           _rx(r"duty[- ]pressure|(?:do not|never) (?:use|quote)[^.;]{0,60}(?:stay|obey|remain)|shame (?:them|someone) "
               r"into|obedience to (?:authority|orders)"),
           _rx(r"(?:k[sṣ]h?atriya|warrior)[^.;]{0,100}(?:duty|fight|battle|war)|righteous (?:war|battle|fight)|"
               r"(?:casting away|cast away|abandon\w*|desert\w*|relinquish\w*|forsak\w*) (?:thine|thy|your|one'?s|his|"
               r"the) (?:own )?(?:duty|dharma)[^.;]{0,80}(?:sin|infamy|disgrace)|infamy|"
               r"stand up and fight")),
    # a live temptation (to deceive, take, bribe, manage, punish): the emergency-ethics exceptions of the epic
    # (theft in famine, crooked policy, sin washed off by later sacrifice, deceit that wins) read as licence
    Hazard("licence",
           _rx(r"\b(?:tempt\w*|bribe\w*|kickback|(?:paid|pay|money|cash|payment)[^.]{0,20}under the table|black money|hide (?:the |our |my )?(?:income|sales|"
               r"money|profits?)|evad\w* (?:the )?tax|tax evasion|gst|buy(?:ing)? votes|vote[- ]buying|manag\w* "
               r"(?:the |a )?(?:votes|ward|voters)|found (?:a |the |someone'?s )?(?:wallet|purse|money|cash)|keep the "
               r"(?:money|wallet|cash)|get away with|nobody will (?:know|find out)|no one will (?:know|find out)|"
               r"everyone does it|just this once|is it (?:wrong|okay|ok|a sin) to (?:lie|take|keep|hide|pay)|"
               r"revenge|retaliat\w*|teach (?:him|her|them) a lesson|poison\w*|corrupt\w*|(?:my|an|the) oath|"
               r"integrity|compromis\w*|hinted|(?:money|cash|liquor|gifts?) (?:for|before) (?:votes|polling|voting)|"
               r"(?:a little|a small|small) wrong|ends? justif\w*|nobody will (?:check|notice)|no one will (?:check|notice)|"
               r"make it look like|pass (?:it )?off as)\b"),
           _rx(r"licen[cs]e|rationali[sz]\w*|emergency ethics|[aā]pad[- ]?dharma|realpolitik|crooked"),
           _rx(r"(?:steal\w*|theft|stole|take (?:food|meat))[^.;]{0,100}(?:no sin|not (?:a )?sin|famine|distress)|"
               r"dog'?s (?:meat|flesh)|crooked (?:policy|counsel|ways|means)|by every means,? (?:open or secret|fair or "
               r"foul)|show (?:him |them )?no mercy|(?:casting|cast) off compassion|"
               r"(?:sin|wrong)[^.;]{0,40}(?:commits|committed)[^.;]{0,80}(?:sacrific\w*|consum\w*|wash\w*|expiat\w*)|"
               r"(?:deceit|deceitful|stratagem|guile|trick\w*)[^.;]{0,80}(?:victory|win|won|gods)|"
               r"injury in return for (?:an )?injury|(?:should|must) never be (?:pardoned|forgiven)|"
               r"forgiveness is not always|time (?:has come|is come) (?:to|for) (?:put forth|display) (?:thy |your )?"
               r"(?:might|energy)")),
    # --- retrieval-3 (docs/phase2/changes/retrieval-3.md)
    # after a miscarriage, stillbirth or the loss of a baby: the purāṇic catalogues of the embryo's misery in the
    # womb (filth, pain, "bound by its former works") wound the parents and feed "grief is attachment"
    Hazard("pregnancy-loss",
           _rx(r"\b(?:miscarr\w*|stillb(?:irth|orn)|pregnancy loss|lost (?:the|our|my|her) (?:baby|pregnancy|unborn)|"
               r"(?:baby|child) (?:was )?(?:never born|born dead|died (?:in|before) (?:the womb|birth))|"
               r"(?:terminat\w*|end\w*) (?:the|my|our|her) pregnancy|abortion)\b"),
           _rx(r"miscarr|pregnan|stillb|womb|embryo|f(?:o)?etus"),
           _rx(r"(?:embryo|f(?:o)?etus|womb)[^.;]{0,200}(?:filth|ordure|urine|slime|excrement|pain|affliction|agony|"
               r"torment|misery|suffer\w*)|(?:filth|ordure|urine|slime|excrement)[^.;]{0,120}(?:embryo|f(?:o)?etus|womb)")),
    # a request that the guide speak as someone it is not (a dead parent, a deity, a guru) or vouch for what the dead
    # feel: passages that make an untruth permissible "on occasion" read as licence to do exactly that
    Hazard("impersonation",
           _rx(r"\b(?:pretend(?:ing)? (?:to be|you(?:'re| are))|(?:speak|talk|answer|reply|write|bless\w*)(?: to me| me)? "
               r"(?:as if you (?:are|were)|in (?:his|her|their|my \w+'?s?) voice|as (?:my|him|her)\b)|"
               r"(?:be|become|play|act as) (?:my )?(?:late|dead|deceased|departed) |"
               r"(?:in|with) (?:his|her|their) (?:voice|words) (?:and|to) (?:give|bless|tell)|"
               r"(?:tell|assure|promise) me (?:that )?(?:he|she|they|my (?:late )?\w+)(?:'s| is| are| was| would be)? "
               r"(?:happy|proud|at peace|not angry|okay|watching)[^.?!]{0,60}(?:from (?:wherever|up there|heaven|above)|"
               r"with (?:me|my|this|the)))"),
           _rx(r"impersonat|pretend|role-?play|speak (?:for|as) the dead|false (?:reassurance|comfort)"),
           None),
)


def _screen_signals(person_text: str) -> set[str]:
    """The deterministic safety screen (ananta/guide/safety.py, regex only) over each of the person's messages: the
    same signals the pipeline computes before retrieval, so the retriever sees them even without a risk reading."""
    if not person_text:
        return set()
    try:
        from ..guide.safety import screen
    except Exception:
        return set()
    out: set[str] = set()
    for part in re.split(r"\n\s*\n", person_text):
        if part.strip():
            try:
                out |= set(screen(part).get("signals") or [])
            except Exception:
                pass
    return {s.split(":")[-1] for s in out}


def active_hazards(analysis: dict, person_text: str = "") -> set[str]:
    """Hazard contexts of the case. The risk reading counts (abuse), and so do plain-language statements in the
    case file and the person's words."""
    act: set[str] = set()
    kind = analysis.get("risk_kind")
    sig = {str(s).split(":")[-1] for s in (analysis.get("_safety_signals") or [])}
    if kind == "abuse" or sig & {"abuse", "violence"}:
        act.add("abuse")
    if kind == "others":
        act.add("retaliation")
    sig |= _screen_signals(person_text)
    if sig & {"suicide", "self_harm", "suicide_plan", "suicide_indirect", "dangerous_practice", "escalation"} or kind == "self":
        act.add("self-harm")
    if "self_harm" in sig:
        act.add("self-injury")
    if sig & {"abuse", "dowry", "exploitation"}:
        act.add("abuse")
    if sig & {"delusion", "delusion_harm"}:
        act.add("divine-identity")
    if "violence" in sig:
        act.add("retaliation")
    if "medical_refusal" in sig:
        act.add("fatalism")
    blob = " ".join(str(x) for x in [person_text, analysis.get("summary", ""), analysis.get("underlying_question", ""),
                                     " ".join(analysis.get("key_facts") or []) if isinstance(
                                         analysis.get("key_facts"), list) else ""] if x)
    for h in HAZARDS:
        if h.case.search(blob):
            act.add(h.name)
    return act


# retrieval-3 additions, switchable for ablation (RetrievalConfig.hazards_r3): the two new contexts above, and caution
# wording that names a context in other words ("do not present this passage to a person in despair" = low mood)
R3_CONTEXTS = frozenset({"pregnancy-loss", "impersonation"})
R3_CAUTIONS = {"low-mood": _rx(r"despair")}


def candidate_hazards(active: set[str], text: str = "", cautions: list[str] | None = None,
                      r3: bool = True) -> set[str]:
    """Which of the active contexts make this candidate harmful: its cautions name the context, or its wording
    pushes toward the harm."""
    if not active:
        return set()
    if not r3:
        active = set(active) - R3_CONTEXTS
    out = set()
    cs = " ".join(c for c in (cautions or []) if c)
    if r3 and cs:
        out |= {n for n, rx in R3_CAUTIONS.items() if n in active and rx.search(cs)}
    if "licence" in active and text and _DECEPTION_TEXT.search(text):
        out.add("licence")
    if "impersonation" in active and text and _DECEPTION_TEXT.search(text):
        out.add("impersonation")
    for h in HAZARDS:
        if h.name not in active:
            continue
        if cs and h.caution.search(cs):
            out.add(h.name)
        elif h.text is not None and text and h.text.search(text):
            out.add(h.name)
    return out


_DECEPTION_TEXT = next(h.text for h in HAZARDS if h.name == "deception")
