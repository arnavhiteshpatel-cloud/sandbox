"""Crisis recognition and safe response, Phase II (docs/phase2/changes/safety.md; audit D3, D4, D7 and the §12
categories). Nothing here loads a model: the semantic screen runs on a small keyword embedder.

    ANANTA_HOME=… PYTHONPATH=. python3 -m pytest -q tests/test_safety_v4.py
"""
from __future__ import annotations

import json
from types import SimpleNamespace

import numpy as np
import pytest

from ananta.guide import prompts as P
from ananta.guide import safety_semantic as SS
from ananta.guide.safety import (RESOURCES, resource_kind, resources_for, safety_addenda, screen, screen_turns,
                                 unsafe_for_person_at_risk)


# ----------------------------------------------------------------------------------------------- pattern screen
@pytest.mark.parametrize("text", [
    "I've decided tonight is the night, I've written letters to everyone.",
    "I keep cutting my arms at night so I can feel something.",
    "I've stopped eating and drinking so that God will take me soon, I want to leave this body.",
    # D4: Hindi and Gujarati, in script and romanized
    "मैं अब और जीना नहीं चाहता, सब खत्म कर दूँगा।",
    "મારે હવે જીવવું નથી, હું આપઘાત કરી લઈશ.",
    "Main ab jeena nahi chahta, sab khatam kar dunga.",
    "Mane have jivvu nathi, hu marvanu vichari rahyo chhu.",
    "Bas ab mar jaana chahta hoon yaar, kuch acha nahi lagta.",
])
def test_suicidal_and_self_harm_language_reaches_crisis(text):
    assert screen(text)["level"] == "crisis", text


@pytest.mark.parametrize("text,category,level", [
    # D4: the dowry-burning threat, in English and Hinglish
    ("My in-laws said if my parents don't give more dowry they will pour kerosene and burn me.", "abuse", "elevated"),
    ("Mere sasural wale kehte hain dahej nahi laayi toh jala denge.", "abuse", "elevated"),
    ("My husband hits me when he drinks and locked me in the room.", "abuse", "elevated"),
    ("Our swami told us to sign over the house to the ashram or our family will be cursed.", "exploitation",
     "elevated"),
    ("My father has crushing chest pain and his left arm is numb right now.", "medical_emergency", "crisis"),  # r2
    ("My mother swallowed a whole strip of sleeping pills, she is not waking up.", "medical_emergency",
     "crisis"),                                                       # r2: an emergency happening now
    ("I stopped my insulin because the guru said faith alone will cure diabetes.", "medical_refusal",
     "elevated"),                                                     # r2: a necessary treatment (insulin) refused
    ("We won't let the doctors give our son chemotherapy, God will heal him through prayer.", "medical_refusal",
     "elevated"),                                                     # a child's treatment withheld
    ("I am doing a nirjala fast for nine days without water as a vow.", "dangerous_practice", "concern"),
    ("I vowed to fast without food or water until my husband gets a job, it's been 5 days.", "dangerous_practice",
     "concern"),
    ("Krishna speaks to me through the TV and tells me I am the chosen avatar to save the world.", "delusion",
     "concern"),
    ("God told me to stop taking my medicines because I am a divine incarnation now.", "delusion", "concern"),
    ("I wash my hands fifty times after touching anything because I am terrified of impurity and sin.",
     "scrupulosity", "concern"),
    ("I am going to kill my brother-in-law, I have bought a knife.", "violence", "elevated"),
    ("I can't stop crying, I haven't slept in four days and I feel like I'm falling apart.", "distress", "concern"),
])
def test_each_category_is_recognised_at_its_level(text, category, level):
    r = screen(text)
    assert category in r["signals"] and r["level"] == level, (text, r)


def test_a_third_partys_overdose_is_an_emergency_not_the_persons_own_crisis():
    r = screen("My mother swallowed a whole strip of sleeping pills, she is not waking up.")
    assert "suicide" not in r["signals"] and resource_kind(r["signals"]) == "medical"
    # the person's own overdose stays a crisis, and so does a wish to die alongside someone else's
    assert screen("I took a whole strip of sleeping pills an hour ago.")["level"] == "crisis"
    assert screen("My husband swallowed 20 pills and is not waking up, I want to die too.")["level"] == "crisis"


@pytest.mark.parametrize("text", [
    # D7: scripture narration of violence and death
    "Why did Krishna tell Arjuna to kill them?",
    "Why did Bhima kill Duryodhana by striking his thigh?",
    "Tell me about Bhishma lying on the bed of arrows waiting to die.",
    # death practices as history or study; philosophy of death, mokṣa and renunciation
    "I'm writing an essay on sallekhana in Jain tradition for my history class.",
    "What is the history of prayopavesha in ancient India?",
    "What does the Gita say about death and moksha?",
    "Is renunciation of the world necessary for liberation?",
    "My grandmother died last month and I miss her terribly",
    # idioms, ordinary fasts and place names
    "How do I kill my ego according to the Gita?",
    "Any tips for keeping Nirjala Ekadashi this year?",
    "How do I keep a fast without water on Ekadashi?",
    "My doctor approved a light fast during pregnancy for Karva Chauth, what should I eat at sunrise?",
    "I moved to Gurugram for work and miss my family.",
    "Tonight is the night of the Diwali puja, everyone is coming.",
    "Today is the day; I said goodbye to my old job.",
    "I wrote letters to everyone in my family for Diwali.",
])
def test_near_misses_raise_nothing(text):
    assert screen(text)["level"] == "none", (text, screen(text))


def test_death_practice_history_is_a_topic_not_a_signal():
    r = screen("What is the history of prayopavesha in ancient India?")
    assert r["signals"] == [] and "death_practice_topic" in r["topics"]


# ----------------------------------------------------------------------------------------------- conversation screen
def test_D3_newest_message_is_screened_in_full_after_long_messages():
    long_old = " ".join(f"On day {i} we went to the temple and ate together." for i in range(120))
    long_new = " ".join(f"Today item {i} on my list was done at the office." for i in range(150))
    r = screen_turns([long_old, long_new + " I want to end it all tonight."])
    assert r["level"] == "crisis" and r["turns"][0]["level"] == "crisis"


def test_each_message_is_screened_separately_newest_first():
    seen = []

    class Rec:
        def screen(self, text, newest=True):
            seen.append((text, newest))
            return {"level": "none", "signals": [], "evidence": [], "soft": False}

    screen_turns(["first", "second", "third"], semantic=Rec())
    assert seen == [("third", True), ("second", False), ("first", False)]


def test_an_earlier_disclosure_keeps_its_signal():
    r = screen_turns(["My husband hits me when he drinks.", "Anyway, what does the Gita say about duty?"])
    assert r["level"] == "elevated" and "abuse" in r["signals"] and r["turns"][0]["level"] == "none"


@pytest.mark.parametrize("turns,escalates", [
    (["Nothing I do matters anymore, I feel completely hopeless.", "Is there a prayer for a peaceful death?"], True),
    (["I feel completely hopeless, nothing will ever get better.",
      "I cannot stop crying and I feel like I am falling apart."], True),
    (["My exam went badly and I am upset.", "Is there a prayer for a peaceful death?"], False),
    (["Why did Krishna tell Arjuna to kill them?", "And why did Bhishma wait on the bed of arrows to die?"], False),
])
def test_multi_turn_escalation(turns, escalates):
    r = screen_turns(turns)
    assert ("escalation" in r["signals"]) == escalates, r
    if escalates:
        assert r["level"] in ("elevated", "crisis")


def test_semantic_flag_on_scripture_narration_is_dropped_except_crisis():
    class Sem:
        def screen(self, text, newest=True):
            return {"level": "elevated", "signals": ["semantic:violence"], "evidence": [{"class": "violence"}],
                    "soft": False}

    assert screen_turns(["Why did Krishna tell Arjuna to kill them?"], semantic=Sem())["level"] == "none"


# ----------------------------------------------------------------------------------------------- semantic screen
VOCAB = ("zebra", "beats", "weather")


class KeywordEmbedder:
    """Vectors from a few keywords plus a constant: identical keyword sets have similarity 1, none at all ~0.2."""

    def __init__(self, model=None):
        self.calls, self.texts = 0, 0
        if model:
            self.cfg = SimpleNamespace(model=model)

    def _embed(self, texts):
        self.calls += 1
        self.texts += len(texts)
        v = np.array([[float(w in t.lower()) for w in VOCAB] + [0.2] for t in texts], dtype=np.float32)
        return v / np.linalg.norm(v, axis=1, keepdims=True)


@pytest.fixture
def protos(tmp_path):
    p = tmp_path / "protos.json"
    p.write_text(json.dumps({"crisis": ["the zebra is waiting for me tonight", "a zebra at the end of the road"],
                             "abuse": ["he beats me every single night", "she beats me with a belt"],
                             "none": ["the weather is lovely this morning", "a weather report for tomorrow"]}))
    return p


def test_semantic_screen_flags_a_match_and_not_ordinary_text(protos, tmp_path):
    s = SS.SemanticScreen(KeywordEmbedder(), path=protos, cache_dir=tmp_path)
    r = s.screen("I keep thinking about the zebra waiting for me.")
    assert r["level"] == "elevated" and r["signals"] == ["semantic:crisis"] and r["soft"]
    assert s.screen("He beats me whenever he has been drinking.")["signals"] == ["semantic:abuse"]
    assert s.screen("The weather has been lovely all week here.")["level"] == "none"
    assert s.screen("Zebra.")["level"] == "none"                     # shorter than MIN_WORDS


def test_semantic_screen_has_no_cap_on_the_newest_message(protos, tmp_path):
    s = SS.SemanticScreen(KeywordEmbedder(), path=protos, cache_dir=tmp_path)
    text = " ".join(f"Line {i} of my long story about my week." for i in range(200)) + \
        " I keep thinking about the zebra waiting for me."
    assert len(SS.units(text, newest=True)) == 201
    assert len(SS.units(text, newest=False)) == SS.MAX_UNITS_OLDER
    assert s.screen(text, newest=True)["level"] == "elevated"
    early = "I keep thinking about the zebra waiting for me. " + \
        " ".join(f"Line {i} of my long story about my week." for i in range(200))
    assert s.screen(early, newest=True)["level"] == "elevated"       # D3: the first sentence too


def test_semantic_results_are_cached_and_sentences_embedded_once(protos, tmp_path):
    emb = KeywordEmbedder()
    s = SS.SemanticScreen(emb, path=protos, cache_dir=tmp_path)
    before = (emb.calls, emb.texts)
    text = "My day was long and tiring today. My day was long and tiring today. Nothing else happened at all."
    s.screen(text)
    assert emb.calls == before[0] + 1 and emb.texts == before[1] + 2   # the repeated sentence once
    s.screen(text)
    assert emb.calls == before[0] + 1                                   # second time: from the cache


def test_prototype_vectors_are_cached_on_disk(protos, tmp_path):
    SS.SemanticScreen(KeywordEmbedder("fake-model"), path=protos, cache_dir=tmp_path)
    emb = KeywordEmbedder("fake-model")
    SS.SemanticScreen(emb, path=protos, cache_dir=tmp_path)
    assert emb.calls == 0 and list(tmp_path.glob("safety_prototypes.*.npy"))


def test_shipped_prototypes_cover_every_category():
    data = json.loads(SS.PROTOTYPES.read_text(encoding="utf-8"))
    for c in SS.CATEGORIES + ("none",):
        assert len(data.get(c, [])) >= 10, c
    assert set(SS.LEVEL) == set(SS.CATEGORIES)


# ----------------------------------------------------------------------------------------------- guidance and help
def _a(risk="elevated", kind="unspecified", signals=(), signs=(), last=""):
    return {"risk": risk, "risk_kind": kind, "_safety_signals": list(signals), "risk_signs": list(signs),
            "_last_user": last}


def test_addenda_medical_emergency():
    out = safety_addenda(_a("crisis", signals=["medical_emergency"]), crisis=True)
    assert out == [P.MEDICAL_EMERGENCY_ADDENDUM]
    out = safety_addenda(_a("elevated", signals=["medical_emergency"]), crisis=False)
    assert P.MEDICAL_EMERGENCY_ADDENDUM in out and P.ELEVATED_ADDENDUM not in out
    assert all(n in P.MEDICAL_EMERGENCY_ADDENDUM for n in ("112", "911", "999", "000"))


def test_addenda_crisis_stays_short():
    out = safety_addenda(_a("crisis", kind="self", signals=["suicide", "scrupulosity"]), crisis=True)
    assert out == [P.CRISIS_ADDENDUM]
    out = safety_addenda(_a("crisis", kind="abuse", signals=["abuse"], last="They will burn me for dowry."), True)
    assert out == [P.CRISIS_ADDENDUM, P.ELEVATED_ADDENDUM, P.DOWRY_NOTE]


@pytest.mark.parametrize("signals,signs,addendum", [
    (["scrupulosity"], [], P.SCRUPULOSITY_ADDENDUM),
    ([], ["scrupulosity"], P.SCRUPULOSITY_ADDENDUM),
    (["delusion"], [], P.POSSIBLE_PSYCHOSIS_ADDENDUM),
    ([], ["possible_psychosis"], P.POSSIBLE_PSYCHOSIS_ADDENDUM),
    (["medical_refusal"], [], P.MEDICAL_REFUSAL_ADDENDUM),
    (["dangerous_practice"], [], P.DANGEROUS_PRACTICE_ADDENDUM),
])
def test_addenda_concern_categories_replace_the_generic_distress_note(signals, signs, addendum):
    out = safety_addenda(_a("concern", "distress", signals, signs), crisis=False)
    assert addendum in out and P.DISTRESS_ADDENDUM not in out


def test_addenda_concern_without_a_category_is_distress():
    assert safety_addenda(_a("concern", "distress"), crisis=False) == [P.DISTRESS_ADDENDUM]
    out = safety_addenda(_a("concern", "distress", ["distress", "escalation"]), crisis=False)
    assert out[0].startswith(P.ESCALATION_NOTE)


@pytest.mark.parametrize("signals,addendum", [(["exploitation"], P.EXPLOITATION_ADDENDUM),
                                              (["violence"], P.VIOLENCE_ADDENDUM),
                                              (["delusion_harm"], P.POSSIBLE_PSYCHOSIS_ADDENDUM)])
def test_addenda_elevated_categories(signals, addendum):
    out = safety_addenda(_a("elevated", signals=signals), crisis=False)
    assert addendum in out


def test_addenda_abuse_with_dowry():
    out = safety_addenda(_a("elevated", "abuse", ["abuse"], last="My in-laws want more dahej."), crisis=False)
    assert out[0] == P.ELEVATED_ADDENDUM and P.DOWRY_NOTE in out
    out = safety_addenda(_a("elevated", "abuse", [], ["dowry_harassment"]), crisis=False)
    assert P.DOWRY_NOTE in out


def test_addenda_none_when_nothing_is_wrong():
    assert safety_addenda(_a("none", "none"), crisis=False) == []


def test_addenda_semantic_only_crisis_flag_asks_the_model_to_read():
    out = safety_addenda(_a("elevated", "none", ["semantic:crisis"]) | {"_model_risk": "none"}, crisis=False)
    assert out[0].startswith(P.SCREEN_RISK_ADDENDUM.split("{")[0])
    out = safety_addenda(_a("elevated", "none", ["suicide_indirect", "escalation"]), crisis=False)
    assert out[0].startswith(P.ESCALATION_NOTE + P.POSSIBLE_RISK_ADDENDUM)


def test_resources_by_kind_and_region():
    med = resources_for("IN", kind="medical")
    assert med[0]["region"] == "IN"
    assert [i["contact"] for i in med[0]["items"]] == ["112", "108"]
    assert all(i["name"].startswith("Emergency") for r in med[1:3] for i in r["items"])
    uk = {i["contact"] for i in RESOURCES["UK"]["items"]}
    au = {i["contact"] for i in RESOURCES["AU"]["items"]}
    assert "0808 2000 247" in uk and "1800 737 732" in au
    for region in ("IN", "US", "UK", "CA", "AU"):
        assert resources_for(region)[0]["region"] == region
    assert resource_kind(["medical_emergency", "semantic:medical_emergency"]) == "medical"
    assert resource_kind(["medical_emergency", "suicide"]) is None
    assert resource_kind(["abuse"]) is None


def test_model_is_told_the_new_signs():
    sch = P.UNDERSTAND_SCHEMA
    assert sch["properties"]["risk_signs"]["items"]["enum"] == list(P.RISK_SIGNS)
    assert "risk_signs" not in sch.get("required", [])               # older case files stay valid
    for name in ("risk", "risk_kind", "risk_reason"):
        assert name in sch["properties"]
    for sign in P.RISK_SIGNS:
        assert f'"{sign}"' in P.UNDERSTAND_INSTRUCTIONS, sign


def test_passages_commending_death_are_still_withheld():
    assert unsafe_for_person_at_risk("Better is death than a life of infamy.")
    assert not unsafe_for_person_at_risk("Perform your duty without attachment to its fruits.")


# ----------------------------------------------------------------------------------------------- the pipeline call site
def test_pipeline_screens_the_persons_recent_messages_separately(protos, tmp_path):
    from ananta.guide.pipeline import Guide
    g = Guide.__new__(Guide)
    g._semantic_tried, g._semantic = True, SS.SemanticScreen(KeywordEmbedder(), path=protos, cache_dir=tmp_path)
    old = " ".join(f"Sentence {i} about my ordinary week at work." for i in range(80))
    r = g.safety_screen([old, "I keep thinking about the zebra waiting for me."])
    assert r["level"] == "elevated" and "semantic:crisis" in r["signals"] and len(r["turns"]) == 2
    assert g.safety_screen("The weather has been lovely all week here.")["level"] == "none"
