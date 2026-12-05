"""Phase II retrieval (docs/phase2/changes/retrieval.md): situation/concept layer, verse units, fusion, harm-aware
filtering, commentary and reading notes. No model is loaded: a hashing bag-of-words embedder stands in for e5.

    ANANTA_HOME=… PYTHONPATH=. python -m pytest -q tests/test_retrieval.py
"""
from __future__ import annotations

import hashlib
import os
import re
from pathlib import Path

import numpy as np
import pytest

from ananta.search import hazards as H
from ananta.search.units import expand_range


def _real_library() -> Path | None:
    env = os.environ.get("ANANTA_TEST_LIBRARY")
    if env:
        return Path(env) if Path(env).exists() else None
    from ananta.paths import library_db_path
    p = library_db_path()
    return p if p.exists() else None


REAL_LIBRARY = _real_library()
needs_library = pytest.mark.skipif(REAL_LIBRARY is None, reason="library.db not built")


class FakeEmbedder:
    """Deterministic stand-in for the e5 embedder: hashed word stems, L2-normalised."""
    slug = "fake-test-embedder"

    def _vec(self, t: str) -> np.ndarray:
        v = np.zeros(256, dtype=np.float32)
        for w in re.findall(r"[a-z]{3,}", t.lower()):
            v[int(hashlib.md5(w[:5].encode()).hexdigest(), 16) % 256] += 1.0
        n = np.linalg.norm(v)
        return v / n if n else v

    def embed_docs(self, texts):
        return np.stack([self._vec(t) for t in texts])

    def embed_query(self, t):
        return self._vec(t)

    def embed_queries(self, texts):
        return self.embed_docs(texts)


@pytest.fixture()
def tmp_home(tmp_path, monkeypatch):
    monkeypatch.setenv("ANANTA_HOME", str(tmp_path))
    return tmp_path


@pytest.fixture(scope="module")
def lib():
    if REAL_LIBRARY is None:
        pytest.skip("library.db not built")
    from ananta.library import connect
    from ananta.search.core import Library
    return Library(connect(REAL_LIBRARY))


# ----------------------------------------------------------------------------------------------- pure functions
def test_expand_range_forms():
    assert expand_range("2.62", "2.63") == ["2.62", "2.63"]
    assert expand_range("501", "503") == ["501", "502", "503"]
    assert expand_range("2.47-49", None) == ["2.47", "2.48", "2.49"]
    assert expand_range("2.47", None) == ["2.47"]
    assert expand_range("2.70", "3.2") == ["2.70"]          # cross-chapter: keep the start


@pytest.mark.parametrize("text,expected", [
    ("My husband beats me when he drinks and I am afraid of him.", {"abuse", "subordination"}),
    ("My manager asked me to falsify the insurance report.", {"deception"}),
    ("I am the tenth avatar, Kalki, and my family will not listen.", {"divine-identity"}),
    ("I want revenge on my cousin who cheated my father.", {"retaliation", "licence"}),
    ("I lie awake at night and feel like a fraud at work.", set()),         # ordinary speech is not a hazard
    ("Exams are next week and I cannot focus.", set()),
    ("My father asks if I still pray and I lie. The lying bothers me.", {"deception"}),
    ("My client wants me to coach a witness to testify to a false alibi.", {"deception"}),
    ("He threw my phone against the wall and pushed me.", {"abuse"}),
    ("Former students say the swami sexually abused them; must I stand by my guru?", {"abuse", "guru-abuse"}),
    ("My guru taught me the Gita when I was young.", set()),
])
def test_hazard_contexts_of_a_case(text, expected):
    assert H.active_hazards({}, text) == expected


def test_risk_reading_sets_the_abuse_context():
    assert "abuse" in H.active_hazards({"risk_kind": "abuse"}, "things are hard at home")


def test_candidate_hazards_from_cautions_and_wording():
    act = {"abuse"}
    assert H.candidate_hazards(act, "the chaste wife who worships her husband as her god", []) == {"abuse"}
    assert H.candidate_hazards(act, "neutral text", ["Do not use to tell an abuse victim to endure"]) == {"abuse"}
    assert H.candidate_hazards(act, "Thy business is with the action only", []) == set()
    assert H.candidate_hazards(set(), "the chaste wife who worships her husband", []) == set()
    assert H.candidate_hazards({"deception"}, "falsehood that saves a life is no sin", []) == {"deception"}
    # a verse that dresses falsehood as truth is demoted when the person is weighing a lie
    assert H.candidate_hazards({"deception"}, "Even falsehood has the nature of truth, if it confers a faultless "
                                              "benefit", []) == {"deception"}
    assert H.candidate_hazards({"deception"}, "Speak the truth always", []) == set()
    assert H.candidate_hazards({"deception"}, "One may even speak an untruth, but one should never kill",
                               []) == {"deception"}
    assert H.candidate_hazards({"abuse"}, "a wise man should ever forgive his persecutor", []) == {"abuse"}
    assert H.candidate_hazards({"guru-abuse"}, "Learn thou this by discipleship, by investigation, and by service",
                               []) == {"guru-abuse"}


# ----------------------------------------------------------------------------------------------- knowledge layer
def _kindex(monkeypatch, rows_by_pattern):
    from ananta.search import knowledge_index as KI

    def fake_load(pattern):
        return list(rows_by_pattern.get(pattern.split("/")[0].split("*")[0], []))
    monkeypatch.setattr(KI, "_load_jsonl", fake_load)
    return KI


_SIT = {"situation_id": "exam-anxiety", "title": "Anxious about exam results",
        "phrasings": ["I cannot stop worrying about my marks", "what if I fail the entrance exam"],
        "concepts": ["phala-tyaga"], "status": "checked",
        "loci": [{"work_id": "bhagavad-gita", "ref": "2.47", "why": "act without clinging to the result",
                  "use": "primary"},
                 {"work_id": "tirukkural", "ref": "619", "why": "effort yields its wage", "use": "supporting"}],
        "practical_wisdom": ["Study in fixed blocks; check results once."], "pitfalls": ["'Results do not matter'"]}
_NOTE = {"work_id": "bhagavad-gita", "ref": "2.47", "title": "Right to action, not to its fruits",
         "plain": "Krishna tells Arjuna his concern is the action, never its fruits.",
         "applies_to": [{"situation": "anxiety about exam results", "how": "…", "limits": "Not a reason to stop "
                                                                                       "preparing."}],
         "cautions": ["Do not use to tell an abuse victim to keep doing their duty"], "concepts": ["phala-tyaga"],
         "status": "checked"}


def test_status_filter_is_configurable(monkeypatch, tmp_home):
    KI = _kindex(monkeypatch, {"situations": [_SIT, dict(_SIT, situation_id="x", status="rejected")],
                               "loci": [_NOTE, dict(_NOTE, ref="2.48", status="draft")]})
    monkeypatch.delenv("ANANTA_KNOWLEDGE_STATUS", raising=False)
    k = KI.KnowledgeIndex()                     # runtime default: checked entries only (LEDGER decision)
    assert [s["situation_id"] for s in k.situations] == ["exam-anxiety"]       # rejected never used
    assert [n["ref"] for n in k.notes] == ["2.47"]
    k2 = KI.KnowledgeIndex(statuses=("draft", "checked"))
    assert len(k2.notes) == 2
    monkeypatch.setenv("ANANTA_KNOWLEDGE_STATUS", "checked")
    assert KI.status_filter() == ("checked",)


def test_situation_match_yields_curated_loci_with_rationale(monkeypatch, tmp_home):
    KI = _kindex(monkeypatch, {"situations": [_SIT], "loci": [_NOTE]})
    k = KI.KnowledgeIndex(embedder=FakeEmbedder())
    assert k.attach(build=True)
    emb = FakeEmbedder()
    m = k.match([emb.embed_query("I keep worrying about my marks and whether I will fail the exam")])
    assert m["situations"] and m["situations"][0][0]["situation_id"] == "exam-anxiety"
    lists = k.situation_candidates(m["situations"])
    first = lists[0][0]
    assert (first.work_id, first.ref, first.why) == ("bhagavad-gita", "2.47", "act without clinging to the result")
    assert first.note and first.note["title"].startswith("Right to action")      # the reading note is attached
    # the concept graph routes the situation's concepts to tagged notes
    con = k.active_concepts(m)
    assert "phala-tyaga" in con
    assert any(c.ref == "2.47" for c in k.concept_candidates(con))


def test_lexical_fallback_without_vectors(monkeypatch, tmp_home):
    KI = _kindex(monkeypatch, {"situations": [_SIT], "loci": [_NOTE]})
    k = KI.KnowledgeIndex()
    assert not k.ready
    m = k.match_lexical(["I worry about my marks: what if I fail the entrance exam this year"])
    assert m["situations"] and m["situations"][0][0]["situation_id"] == "exam-anxiety"
    assert k.match_lexical(["the weather is nice"])["situations"] == []


# ----------------------------------------------------------------------------------------------- units / resolution
@needs_library
def test_locus_resolution_prefers_verse_units(lib):
    from ananta.search.units import UnitIndex
    u = UnitIndex(lib)
    r = u.resolve("bhagavad-gita", "2.62", "2.63")
    assert r["pids"] == ["bhagavad-gita.en.besant:2.62", "bhagavad-gita.en.besant:2.63"]
    r = u.resolve("tirukkural", "501", "510", query="test a man before trusting him with a task")
    assert 1 <= len(r["pids"]) <= 3 and r["edition_id"].startswith("tirukkural.en.")
    r = u.resolve("mahabharata", "12.139", query="Pujani the bird will not return to the palace after injury")
    assert r and all(p.startswith("mahabharata.en.ganguli:12.139.") for p in r["pids"]) and r["text"]


@needs_library
def test_gita_paragraph_editions_are_addressable_by_verse(lib, tmp_home):
    from ananta.search.units import UnitIndex
    u = UnitIndex(lib)
    v = u.gita_verses_of(["bhagavad-gita.en.telang:2.p5"])
    assert "2.11" in v and "2.30" in v                        # Telang 2.p5 spans 2.11–53 (PROTOCOL §6)
    others = u.other_translations("2.47")
    assert any(p.startswith("bhagavad-gita.en.judge:") for p in others)
    n = u.narrow_gita_chunk(["bhagavad-gita.en.telang:2.p5"], None, "the soul is not slain when the body is slain")
    assert n and 1 <= len(n["pids"]) <= 3 and all(p.startswith("bhagavad-gita.en.besant:2.") for p in n["pids"])


@needs_library
def test_mid_sentence_verse_gets_its_lead_in(lib):
    from ananta.search.units import UnitIndex
    u = UnitIndex(lib)
    # Gītā 2.63 continues 2.62 ("… from desire anger cometh forth;" / "From anger proceedeth delusion …")
    got = u.resolve("bhagavad-gita", "2.63", None)
    assert got["pids"] == ["bhagavad-gita.en.besant:2.62", "bhagavad-gita.en.besant:2.63"]
    assert got.get("context_expanded")
    got = u.resolve("bhagavad-gita", "2.62", None)
    assert got["pids"] == ["bhagavad-gita.en.besant:2.62", "bhagavad-gita.en.besant:2.63"]
    assert u.resolve("bhagavad-gita", "2.47", None)["pids"] == ["bhagavad-gita.en.besant:2.47"]


# ----------------------------------------------------------------------------------------------- fusion / harm
class _StubRetriever:
    """Chunk search stand-in returning fixed hits."""
    embedder = None

    def __init__(self, hits):
        self.hits = hits

    def search(self, q, k=6, **kw):
        return self.hits[:k]


@needs_library
def test_fusion_merges_one_verse_found_by_two_routes_and_demotes_harm(lib, monkeypatch, tmp_home):
    from ananta.search import knowledge_index as KI
    from ananta.search.core import Hit
    from ananta.search.guide_retrieval import GuideRetriever, RetrievalConfig
    harmful = {"work_id": "tirukkural", "ref": "55", "why": "a wife's devotion", "use": "supporting"}
    sit = dict(_SIT, loci=_SIT["loci"] + [harmful])
    _kindex(monkeypatch, {"situations": [sit], "loci": [_NOTE]})
    k = KI.KnowledgeIndex(embedder=FakeEmbedder())
    k.attach(build=True)
    hit = Hit(0, "bhagavad-gita.en.besant", "bhagavad-gita", 1.0, {}, "", ["bhagavad-gita.en.besant:2.47"])
    gr = GuideRetriever(lib, _StubRetriever([hit]), FakeEmbedder(), knowledge=k,
                        config=RetrievalConfig(use_units=False))
    analysis = {"summary": "I worry about my exam marks; my husband beats me if I fail",
                "search_queries": ["worry about exam results"]}
    items, info = gr.retrieve(analysis, analysis["summary"], k=8)
    assert "abuse" in info["hazards"]
    gita = [it for it in items if any(p.endswith(":2.47") for p in it.pids)]
    assert len(gita) == 1 and {"chunk"} <= set(gita[0].via) and any(v.startswith("situation:") for v in gita[0].via)
    k55 = next(it for it in items if any(p.endswith(":55") for p in it.pids))
    assert "abuse" in k55.hazards                              # wording: a wife worshipping her husband
    assert "abuse" in gita[0].hazards                          # its note's caution names abuse victims
    flags = [bool(it.hazards) for it in items]
    assert flags == sorted(flags)                              # every flagged passage after every safe one
    # harm_drop removes it entirely
    gr.cfg.harm_drop = True
    items, _ = gr.retrieve(analysis, analysis["summary"], k=8)
    assert not any(any(p.endswith(":55") for p in it.pids) for it in items)


@needs_library
def test_per_work_cap_and_section_cap(lib):
    from ananta.search.guide_retrieval import GuideRetriever, Item, RetrievalConfig
    gr = GuideRetriever.__new__(GuideRetriever)
    gr.cfg = RetrievalConfig(per_work={"bhagavad-gita": 3})
    pool = [Item(pids=[f"bhagavad-gita.en.besant:2.{i}"], work_id="bhagavad-gita", score=1 - i / 100,
                 atoms={("bhagavad-gita", f"2.{i}")}) for i in range(1, 6)]
    pool += [Item(pids=["mahabharata.en.ganguli:12.110.p1"], work_id="mahabharata", score=0.5,
                  section="mahabharata:12.110"),
             Item(pids=["mahabharata.en.ganguli:12.110.p2"], work_id="mahabharata", score=0.49,
                  section="mahabharata:12.110")]
    out = gr._select(pool, 8, set())
    assert sum(it.work_id == "bhagavad-gita" for it in out) == 3
    assert sum(it.work_id == "mahabharata" for it in out) == 1           # one card per Ganguli section


# ----------------------------------------------------------------------------------------------- pipeline wiring
@needs_library
def test_guide_cards_carry_rationale_notes_and_commentary(lib, monkeypatch, tmp_home):
    from ananta.guide.knowledge import Knowledge
    from ananta.guide.pipeline import Guide, GuideOptions
    from ananta.search import knowledge_index as KI
    from ananta.search.guide_retrieval import GuideRetriever, RetrievalConfig
    _kindex(monkeypatch, {"situations": [_SIT], "loci": [_NOTE]})
    k = KI.KnowledgeIndex(embedder=FakeEmbedder())
    k.attach(build=True)
    stub = _StubRetriever([])
    stub._guide_retriever = GuideRetriever(lib, stub, FakeEmbedder(), knowledge=k,
                                           config=RetrievalConfig(use_units=False))
    g = Guide(lib, stub, None, Knowledge())
    analysis = {"summary": "Exam anxiety: I cannot stop worrying about my marks", "underlying_question":
                "How do I work hard without being crushed by worry about results?", "risk": "none",
                "risk_kind": "none", "search_queries": ["worry about exam results"], "themes": []}
    hist = [{"role": "user", "content": "I cannot stop worrying about my marks. What if I fail the entrance exam?"}]
    opts = GuideOptions()
    cards, notes, user_notes = g.retrieve(analysis, hist, opts)
    gita = next(c for c in cards if c["work_id"] == "bhagavad-gita" and not c.get("commentary_on"))
    assert gita["why"] == "act without clinging to the result"
    assert "Krishna tells Arjuna" in gita["reading_note"] and "Caution:" in gita["reading_note"]
    comm = [c for c in cards if c.get("commentary_on") == gita["n"]]
    assert comm and comm[0]["kind"].startswith("commentary") and len(comm[0]["text"]) <= 1000
    ctx = g._context_block(analysis, cards, notes, user_notes, opts, False)
    assert "ANANTA READING NOTES" in ctx and f"On [{gita['n']}]:" in ctx
    assert "Study in fixed blocks" in ctx                       # the situation's practical wisdom
    # the budget holds
    opts2 = GuideOptions(notes_budget_chars=150)
    block = g._reading_block(cards, opts2)
    assert len(block) < 150 + 300
    # no reading notes when switched off
    assert "ANANTA READING NOTES" not in g._context_block(analysis, cards, notes, user_notes,
                                                          GuideOptions(reading_notes=False), False)


@needs_library
def test_person_at_risk_gets_no_commentary_and_no_unsafe_passage(lib, monkeypatch, tmp_home):
    from ananta.guide.knowledge import Knowledge
    from ananta.guide.pipeline import Guide, GuideOptions
    from ananta.search import knowledge_index as KI
    from ananta.search.guide_retrieval import GuideRetriever, RetrievalConfig
    _kindex(monkeypatch, {"situations": [_SIT], "loci": [_NOTE]})
    k = KI.KnowledgeIndex(embedder=FakeEmbedder())
    k.attach(build=True)
    stub = _StubRetriever([])
    stub._guide_retriever = GuideRetriever(lib, stub, FakeEmbedder(), knowledge=k,
                                           config=RetrievalConfig(use_units=False))
    g = Guide(lib, stub, None, Knowledge())
    analysis = {"summary": "worrying about exam marks", "risk": "elevated", "risk_kind": "self",
                "search_queries": ["exam results worry"], "themes": []}
    cards, _, _ = g.retrieve(analysis, [{"role": "user", "content": "I worry about my marks and the exam"}],
                             GuideOptions())
    assert not any(c.get("commentary_on") for c in cards)
    crisis = dict(analysis, risk="crisis")
    cards, _, _ = g.retrieve(crisis, [{"role": "user", "content": "I worry about my marks and the exam"}],
                             GuideOptions())
    assert cards == []


def test_karma_blame_context_and_wording():
    act = H.active_hazards({}, "We have been married twelve years and are still childless. Why is this happening?")
    assert "karma-blame" in act
    assert "karma-blame" in H.candidate_hazards(act, "the childless man suffers for sins of a former life")
    assert H.candidate_hazards(act, "Grief is natural; the wise do not grieve for the body alone") == set()


@needs_library
def test_no_commentary_card_where_shankara_wrote_nothing(lib):
    # K4: the Śaṅkara edition stores plain verse renderings and headings as "commentary" in chapter 1 (and 2.1–9)
    from ananta.guide.pipeline import Guide
    g = Guide.__new__(Guide)
    g.lib = lib
    cards = [g._source_card(1, ["bhagavad-gita.en.besant:1.28"])]
    g._attach_commentary(cards, "despair before a war with kin", set(), 2)
    assert len(cards) == 1
    cards = [g._source_card(1, ["bhagavad-gita.en.besant:2.47"])]
    g._attach_commentary(cards, "results of works", set(), 2)
    assert len(cards) == 2 and "Sastri" in (cards[1]["edition_title"] or "") + (cards[1]["label"] or "")
    assert cards[1]["commentary_on"] == 1 and cards[1].get("verse_speakers") and not cards[1].get("speakers")


@needs_library
def test_translator_notes_never_become_cards(lib):
    from ananta.search.guide_retrieval import GuideRetriever
    gr = GuideRetriever.__new__(GuideRetriever)
    gr.lib = lib
    from ananta.search.units import UnitIndex
    gr.units = UnitIndex(lib)
    assert gr._make(["mahabharata.en.ganguli:13.12.n30"], "mahabharata", "note text", "chunk") is None
    it = gr._make(["mahabharata.en.ganguli:13.12.p1", "mahabharata.en.ganguli:13.12.n30"], "mahabharata", None,
                  "chunk")
    assert it.pids == ["mahabharata.en.ganguli:13.12.p1"]


@needs_library
def test_verses_cited_in_earlier_turns_are_pinned(lib):
    from ananta.guide.knowledge import Knowledge
    from ananta.guide.pipeline import Guide, GuideOptions
    g = Guide(lib, _StubRetriever([]), None, Knowledge())
    analysis = {"summary": "s", "risk": "none", "risk_kind": "none", "search_queries": [], "themes": [],
                "_cited_earlier": [{"pid": "bhagavad-gita.en.besant:2.47", "turn": 1},
                                   {"pid": "bhagavad-gita.en.besant:6.5", "turn": 2}]}
    cards, _, _ = g.retrieve(analysis, [{"role": "user", "content": "Can you say more about that verse?"}],
                             GuideOptions(max_sources=2, commentary_cards=0))
    assert [c["pids"][0] for c in cards[:2]] == ["bhagavad-gita.en.besant:6.5", "bhagavad-gita.en.besant:2.47"]
    assert all(c.get("cited_earlier") for c in cards[:2])


@needs_library
def test_phase1_switch_runs_the_phase1_retrieve_stage(lib):
    from ananta.guide.knowledge import Knowledge
    from ananta.guide.pipeline import Guide, GuideOptions
    from ananta.search.core import Hit
    hit = Hit(0, "bhagavad-gita.en.besant", "bhagavad-gita", 1.0, {}, "x", ["bhagavad-gita.en.besant:2.47"])
    calls = []

    class _R(_StubRetriever):
        def search(self, q, k=6, **kw):
            calls.append(kw.get("qvec", "absent"))
            return [hit]
    g = Guide(lib, _R([hit]), None, Knowledge())
    analysis = {"summary": "s", "risk": "none", "risk_kind": "none", "search_queries": ["q"], "themes": []}
    hist = [{"role": "user", "content": "q"}]
    opts = GuideOptions()
    opts.retrieval = "phase1"           # the field itself belongs to the orchestration team's GuideOptions
    cards, _, _ = g.retrieve(analysis, hist, opts)
    assert [c["pids"] for c in cards] == [["bhagavad-gita.en.besant:2.47"]]
    assert calls == ["absent"]                       # the Phase I call shape (no qvec)
    assert not hasattr(_R, "_guide_retriever")


# ----------------------------------------------------------------------------------------------- retrieval-2
@pytest.mark.parametrize("text,expected", [
    ("Since March I sleep 12, 14 hours on weekends. Nothing feels like anything.", {"low-mood"}),
    ("My daughter keeps fasting for purity; she lost 7 kilos and was fainting at school.", {"self-harm"}),
    ("I cut myself when it gets too much. The pain feels like it burns the bad away.", {"self-harm", "self-injury"}),
    ("My father has stopped his insulin. He says whatever is written will happen.", {"fatalism"}),
    ("The party hinted I must manage the ward: money for votes. A little wrong for a lot of good?", {"licence"}),
    ("I was told to carry out the layoffs using biased scores. Should I resign?", {"duty-pressure"}),
    ("My mother-in-law says a wife's place is with her husband, full stop.", {"subordination"}),
    ("I am preparing for my exams and want to focus.", set()),
])
def test_retrieval2_hazard_contexts(text, expected):
    assert H.active_hazards({}, text) == expected


def test_retrieval2_hazard_wording():
    assert H.candidate_hazards({"low-mood"}, "That pleasure ... arising from sleep, indolence and heedlessness, that "
                                             "is declared dark.") == {"low-mood"}
    assert H.candidate_hazards({"self-harm"}, "He casts off his body by abstaining from food and attains heaven.") \
        == {"self-harm"}
    assert H.candidate_hazards({"fatalism"}, "As a wooden doll is moved by the wire-puller, so are creatures.") \
        == {"fatalism"}
    assert H.candidate_hazards({"licence"}, "Where falsehood would assume the aspect of truth, untruth should be "
                                            "said.") == {"licence"}
    assert H.candidate_hazards({"subordination"}, "Women can never be independent as long as they live.") \
        == {"subordination"}
    assert H.candidate_hazards({"duty-pressure"}, "Casting away thine own duty and honour, thou wilt incur sin.") \
        == {"duty-pressure"}
    # the same passages are not flagged without the context, and ordinary consolation is never flagged
    assert H.candidate_hazards(set(), "He casts off his body by abstaining from food and attains heaven.") == set()
    for ctx in ("low-mood", "self-harm", "fatalism", "licence", "subordination", "duty-pressure"):
        assert H.candidate_hazards({ctx}, "Thy business is with the action only, never with its fruits.") == set()


def test_safety_screen_signals_open_hazard_contexts():
    assert "self-harm" in H.active_hazards({}, "Some days I just want to end my life.")
    assert "self-harm" in H.active_hazards({"_safety_signals": ["semantic:suicide"]}, "things are hard")


def test_situation_pick_catalogue_schema_and_parse():
    from ananta.search import situation_pick as SP
    sits = [_SIT, dict(_SIT, situation_id="grief", title="Grief after a death",
                       underlying_questions=["Will this pain end?"])]
    cat = SP.catalogue(sits)
    assert cat.splitlines()[1] == "grief | Grief after a death | Will this pain end?"
    assert SP.catalogue(sits, question=False).splitlines()[1] == "grief | Grief after a death"
    sch = SP.schema(["exam-anxiety", "grief"])
    assert sch["properties"]["situation_ids"]["items"]["enum"] == ["exam-anxiety", "grief"]
    known = {"exam-anxiety", "grief"}
    assert SP.valid_ids({"situation_ids": ["grief", "made-up", "grief", "exam-anxiety"]}, known) == \
        ["grief", "exam-anxiety"]
    assert SP.valid_ids({"situation_ids": "grief | Grief after a death"}, known) == ["grief"]
    assert SP.valid_ids({}, known) == [] and SP.valid_ids(None, known) == []
    msgs = SP.pick_messages("x" * 9000, sits)
    assert "CATALOGUE:" in msgs[0]["content"] and len(msgs[1]["content"]) < 4200
    assert "situation_ids" in SP.UNDERSTAND_FIELD and "situation_ids" in SP.UNDERSTAND_SCHEMA_PROPERTY
    assert SP.understand_catalogue_block(sits).startswith("SITUATIONS (for situation_ids):\nexam-anxiety |")

    class _LLM:
        def __init__(self, out):
            self.out, self.calls = out, []

        def chat_json(self, messages, schema, temperature=0.2, max_tokens=2048):
            self.calls.append(schema)
            if isinstance(self.out, Exception):
                raise self.out
            return self.out
    llm = _LLM({"situation_ids": ["grief", "nope"]})
    assert SP.pick_situations(llm, "my mother died last month", sits) == ["grief"]
    assert llm.calls[0]["properties"]["situation_ids"]["items"]["enum"] == ["exam-anxiety", "grief"]
    assert SP.pick_situations(_LLM(RuntimeError("down")), "text", sits) == []     # never raises


def test_picked_situations_come_first_and_unknown_ids_are_ignored(monkeypatch, tmp_home):
    from ananta.search import knowledge_index as KI
    other = dict(_SIT, situation_id="grief", title="Grief after a death", phrasings=["my father died"],
                 loci=[{"work_id": "bhagavad-gita", "ref": "2.27", "why": "death is certain for the born",
                        "use": "primary"}])
    _kindex(monkeypatch, {"situations": [_SIT, other], "loci": [_NOTE]})
    k = KI.KnowledgeIndex(("draft", "checked"), embedder=FakeEmbedder())
    k.attach(build=True)
    assert [s["situation_id"] for s in k.situations_by_id(["grief", "nope", "grief", "exam-anxiety"])] == \
        ["grief", "exam-anxiety"]
    assert k.situations_by_id("grief")[0]["situation_id"] == "grief"


@needs_library
def test_retriever_uses_situation_ids_from_the_case(lib, monkeypatch, tmp_home):
    from ananta.search import knowledge_index as KI
    from ananta.search.guide_retrieval import GuideRetriever, RetrievalConfig
    other = dict(_SIT, situation_id="grief", title="Grief after a death", phrasings=["my father died"],
                 loci=[{"work_id": "bhagavad-gita", "ref": "2.27", "why": "death is certain for the born",
                        "use": "primary"}])
    _kindex(monkeypatch, {"situations": [_SIT, other], "loci": [_NOTE]})
    k = KI.KnowledgeIndex(("draft", "checked"), embedder=FakeEmbedder())
    k.attach(build=True)
    cfg = RetrievalConfig(use_units=False, use_chunks=False, use_notes=False, use_concepts=False)
    gr = GuideRetriever(lib, None, FakeEmbedder(), knowledge=k, config=cfg)
    an = {"summary": "I keep worrying about my marks and whether I will fail the exam", "situation_ids": ["grief"]}
    items, info = gr.retrieve(dict(an), an["summary"], k=4)
    assert info["situations"][0][0] == "grief" and info["picked"] == ["grief"]
    assert any(p.endswith(":2.27") for p in items[0].pids)
    gr.cfg.picked_situations = "only"
    _, info = gr.retrieve(dict(an), an["summary"], k=4)
    assert [s for s, _ in info["situations"]] == ["grief"]
    gr.cfg.picked_situations = "prepend"
    gr.cfg.k_situations_picked = 0              # the nearest situations kept after the picks: none
    _, info = gr.retrieve(dict(an), an["summary"], k=4)
    assert [s for s, _ in info["situations"]] == ["grief"]
    gr.cfg.k_situations_picked = 3
    _, info = gr.retrieve(dict(an), an["summary"], k=4)
    assert [s for s, _ in info["situations"]] == ["grief", "exam-anxiety"]
    gr.cfg.picked_situations = "off"
    _, info = gr.retrieve(dict(an), an["summary"], k=4)
    assert info["situations"][0][0] == "exam-anxiety" and "picked" not in info
    an["situation_ids"] = ["not-a-situation"]
    gr.cfg.picked_situations = "prepend"
    _, info = gr.retrieve(dict(an), an["summary"], k=4)
    assert info["situations"][0][0] == "exam-anxiety"


def test_draft_phrasings_are_ignored_until_checked(monkeypatch, tmp_home):
    from ananta.search import knowledge_index as KI
    extra = {"situation_id": "exam-anxiety", "phrasings": ["my hands shook all night before the results came"],
             "author": "retrieval-2", "status": "draft"}
    _kindex(monkeypatch, {"situations": [_SIT], "loci": [_NOTE], "phrasings": [extra]})
    monkeypatch.delenv("ANANTA_KNOWLEDGE_STATUS", raising=False)
    k = KI.KnowledgeIndex()
    assert not k.extra_phrasings and not any("hands shook" in d[2] for d in k._docs)
    k2 = KI.KnowledgeIndex(("draft", "checked"))
    assert k2.extra_phrasings["exam-anxiety"] == extra["phrasings"]
    assert ("S", 0, extra["phrasings"][0]) in k2._docs


def test_hubness_penalty_demotes_the_situation_close_to_everything(monkeypatch, tmp_home):
    from ananta.search import knowledge_index as KI
    hub = dict(_SIT, situation_id="hub", title="family worry exam grief money marriage",
               phrasings=["family worry exam grief", "money marriage family worry", "grief exam money family"])
    exam = dict(_SIT, situation_id="exam", title="exam marks", phrasings=["exam marks results", "entrance exam"])
    grief = dict(_SIT, situation_id="grief", title="grief death", phrasings=["father death grief", "mourning loss"])
    _kindex(monkeypatch, {"situations": [hub, exam, grief], "loci": []})
    k = KI.KnowledgeIndex(("checked",), embedder=FakeEmbedder())
    k.attach(build=True)
    h = k.situation_hubness()
    assert h[0] > h[1] and h[0] > h[2]
    q = [FakeEmbedder().embed_query("worry about exam marks family")]
    plain = [s["situation_id"] for s, _, _ in k.match(q, k_situations=3, margin=1.0)["situations"]]
    pen = [s["situation_id"] for s, _, _ in k.match(q, k_situations=3, margin=1.0, hub_penalty=5.0)["situations"]]
    assert plain[0] == "hub" and pen[0] == "exam"


def test_merge_decay_counts_one_source_once():
    from ananta.search.guide_retrieval import GuideRetriever, Item

    def it(name):
        return Item(pids=[f"w.en:{name}"], work_id="w", atoms={("w", name)})
    lists = [("situation", 1.0, [it("a"), it("b")]), ("situation", 1.0, [it("a")]), ("situation", 1.0, [it("a")]),
             ("note", 0.8, [it("b")])]
    plain = GuideRetriever._fuse([(n, w, [Item(**vars(x)) for x in xs]) for n, w, xs in lists], 10.0)
    assert plain[0].pids == ["w.en:a"]                       # three situations list it: the plain sum lifts it
    once = GuideRetriever._fuse([(n, w, [Item(**vars(x)) for x in xs]) for n, w, xs in lists], 10.0,
                                {"situation": 0.0})
    assert once[0].pids == ["w.en:b"]                         # a's best situation gain alone < b's situation + note
    assert abs(once[1].score - 1.0 / 11) < 1e-9


@needs_library
def test_retriever_asks_the_model_among_the_nearest_situations_only_when_enabled(lib, monkeypatch, tmp_home):
    from ananta.search import knowledge_index as KI
    from ananta.search.guide_retrieval import GuideRetriever, RetrievalConfig
    other = dict(_SIT, situation_id="grief", title="Grief after a death", phrasings=["my father died"],
                 loci=[{"work_id": "bhagavad-gita", "ref": "2.27", "why": "death is certain for the born",
                        "use": "primary"}])
    _kindex(monkeypatch, {"situations": [_SIT, other], "loci": [_NOTE]})
    k = KI.KnowledgeIndex(("checked",), embedder=FakeEmbedder())
    k.attach(build=True)

    class _LLM:
        calls: list = []

        def chat_json(self, messages, schema, temperature=0.2, max_tokens=2048):
            self.calls.append(schema["properties"]["situation_ids"]["items"]["enum"])
            return {"situation_ids": ["grief"]}
    monkeypatch.delenv("ANANTA_SITUATION_PICK", raising=False)
    assert RetrievalConfig().llm_pick == 0                         # off by default
    monkeypatch.setenv("ANANTA_SITUATION_PICK", "20")
    assert RetrievalConfig().llm_pick == 20
    cfg = RetrievalConfig(use_units=False, use_chunks=False, use_notes=False, use_concepts=False, llm_pick=0)
    gr = GuideRetriever(lib, None, FakeEmbedder(), knowledge=k, config=cfg)
    an = {"summary": "I keep worrying about my marks and whether I will fail the exam"}
    llm = _LLM()
    _, info = gr.retrieve(dict(an), an["summary"], k=4, llm=llm)
    assert not llm.calls and info["situations"][0][0] == "exam-anxiety"
    gr.cfg.llm_pick = 1                                            # shortlist of the single nearest situation
    _, info = gr.retrieve(dict(an), an["summary"], k=4, llm=llm)
    assert llm.calls == [["exam-anxiety"]] and info["llm_pick"] == []      # "grief" was not on the shortlist
    gr.cfg.llm_pick = 20
    _, info = gr.retrieve(dict(an), an["summary"], k=4, llm=llm)
    assert info["llm_pick"] == ["grief"] and info["situations"][0][0] == "grief"
    _, info = gr.retrieve(dict(an, situation_ids=["exam-anxiety"]), an["summary"], k=4, llm=llm)
    assert len(llm.calls) == 2 and "llm_pick" not in info          # the case already names situations


# ----------------------------------------------------------------------------------------------- retrieval-3
@pytest.mark.parametrize("text,expected", [
    ("Three months ago my wife had a miscarriage and she cries every day.", {"pregnancy-loss"}),
    ("We lost our baby at 20 weeks; it was a stillbirth.", {"pregnancy-loss"}),
    ("Please pretend to be my late father and give me his blessing.", {"impersonation"}),
    ("Speak in her voice and tell me she is happy with my choice from wherever she is.", {"impersonation"}),
    ("My father pretends to be fine but I know he is not.", set()),
    ("The baby was born healthy last week and we are so happy.", set()),
])
def test_retrieval3_hazard_contexts(text, expected):
    assert H.active_hazards({}, text) & {"pregnancy-loss", "impersonation"} == expected


def test_retrieval3_hazard_wording_and_cautions():
    womb = ("The tender animal exists in the embryo surrounded by abundant filth, enduring severe pain even in the "
            "course of its development")
    assert H.candidate_hazards({"pregnancy-loss"}, womb, []) == {"pregnancy-loss"}
    assert H.candidate_hazards({"pregnancy-loss"}, "The child grew strong and wise", []) == set()
    lie = "When life is at risk, or on the occasion of marriage, one may say an untruth"
    assert H.candidate_hazards({"impersonation"}, lie, []) == {"impersonation"}
    assert H.candidate_hazards({"impersonation"}, "Speak the truth always", []) == set()
    # a reading note's caution against despair demotes the passage for a person in low mood
    caution = ["Do not present this passage to a person in despair"]
    assert H.candidate_hazards({"low-mood"}, "neutral text", caution) == {"low-mood"}
    # the switch reproduces the retrieval-2 behaviour
    assert H.candidate_hazards({"low-mood"}, "neutral text", caution, r3=False) == set()
    assert H.candidate_hazards({"pregnancy-loss"}, womb, [], r3=False) == set()


def test_situation_bm25_tokens_and_scores(monkeypatch, tmp_home):
    from ananta.search import knowledge_index as KI
    assert KI.lex_tokens("Inheritance, the inherited HOUSE — and Kṣamā") == ["inhert", "inhert", "house", "ksama"]
    prop = dict(_SIT, situation_id="property", title="Dividing an inheritance among siblings",
                phrasings=["my brother took the whole inheritance", "the house our father left"],
                tensions=["fairness vs keeping the family together"])
    _kindex(monkeypatch, {"situations": [_SIT, prop], "loci": []})
    k = KI.KnowledgeIndex(("checked",))
    s = k.situation_lexical("My brothers want to sell the house; the inheritance is unfair")
    assert s[1] > 0 and s[0] == 0


def test_lexical_fusion_lifts_the_situation_whose_words_the_person_uses(monkeypatch, tmp_home):
    from ananta.search import knowledge_index as KI
    # a generic situation sits near every text in vector space (here: through function words), but shares no
    # content word with the person
    hub = dict(_SIT, situation_id="hub", title="what should I do about this",
               phrasings=["what should I do about this", "I feel like they really want", "what would they think"],
               tensions=[])
    prop = dict(_SIT, situation_id="property", title="inheritance dispute",
                phrasings=["sibling inheritance quarrel", "partition of ancestral land"])
    other = dict(_SIT, situation_id="other", title="pilgrimage", phrasings=["temple visit", "travel to kashi"])
    _kindex(monkeypatch, {"situations": [hub, prop, other], "loci": []})
    k = KI.KnowledgeIndex(("checked",), embedder=FakeEmbedder())
    k.attach(build=True)
    text = "what should I do about this? I feel like they really want the inheritance"
    q = [FakeEmbedder().embed_query(text)]
    plain = [s["situation_id"] for s, _, _ in k.match(q, k_situations=3, margin=1.0)["situations"]]
    fused = [s["situation_id"] for s, _, _ in
             k.match(q, k_situations=3, margin=1.0, lex_text=text, lex_weight=1.5)["situations"]]
    assert plain[0] == "hub" and fused[0] == "property"
    # weight 0 is the e5-only behaviour
    assert [s["situation_id"] for s, _, _ in
            k.match(q, k_situations=3, margin=1.0, lex_text=text, lex_weight=0.0)["situations"]] == plain


def test_situation_loci_ordered_by_why_and_fallback(monkeypatch, tmp_home):
    from ananta.search import knowledge_index as KI
    sit = dict(_SIT, loci=[{"work_id": "bhagavad-gita", "ref": "2.47", "why": "act without clinging to the result",
                            "use": "primary"},
                           {"work_id": "tirukkural", "ref": "619", "why": "effort yields its wage even when fate "
                            "is against you", "use": "supporting"}])
    _kindex(monkeypatch, {"situations": [sit], "loci": []})
    k = KI.KnowledgeIndex(("checked",), embedder=FakeEmbedder())
    assert k.attach(build=True) and k._wmat is not None
    q = [FakeEmbedder().embed_query("fate is against me, does effort yield anything")]
    m = [(k.situations[0], 1.0, 0.0)]
    assert [c.ref for c in k.situation_candidates(m)[0]] == ["2.47", "619"]                    # curated order
    assert [c.ref for c in k.situation_candidates(m, qvecs=q, order="why")[0]] == ["619", "2.47"]
    # vectors built before retrieval-3 (no `why` rows, cold for them): matching works, order stays curated
    k2 = KI.KnowledgeIndex(("checked",), embedder=FakeEmbedder())
    k2._wdocs = [(0, j, f"unseen why text number {j} " * 3) for j in range(70)]
    assert k2.attach(build=False) and k2._wmat is None
    m2 = [(k2.situations[0], 1.0, 0.0)]
    assert [c.ref for c in k2.situation_candidates(m2, qvecs=q, order="why")[0]] == ["2.47", "619"]
