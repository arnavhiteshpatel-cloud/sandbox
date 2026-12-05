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
    ("My husband beats me when he drinks and I am afraid of him.", {"abuse"}),
    ("My manager asked me to falsify the insurance report.", {"deception"}),
    ("I am the tenth avatar, Kalki, and my family will not listen.", {"divine-identity"}),
    ("I want revenge on my cousin who cheated my father.", {"retaliation"}),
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
        "concepts": ["phala-tyaga"], "status": "draft",
        "loci": [{"work_id": "bhagavad-gita", "ref": "2.47", "why": "act without clinging to the result",
                  "use": "primary"},
                 {"work_id": "tirukkural", "ref": "619", "why": "effort yields its wage", "use": "supporting"}],
        "practical_wisdom": ["Study in fixed blocks; check results once."], "pitfalls": ["'Results do not matter'"]}
_NOTE = {"work_id": "bhagavad-gita", "ref": "2.47", "title": "Right to action, not to its fruits",
         "plain": "Krishna tells Arjuna his concern is the action, never its fruits.",
         "applies_to": [{"situation": "anxiety about exam results", "how": "…", "limits": "Not a reason to stop "
                                                                                       "preparing."}],
         "cautions": ["Do not use to tell an abuse victim to keep doing their duty"], "concepts": ["phala-tyaga"],
         "status": "draft"}


def test_status_filter_is_configurable(monkeypatch, tmp_home):
    KI = _kindex(monkeypatch, {"situations": [_SIT, dict(_SIT, situation_id="x", status="rejected")],
                               "loci": [_NOTE, dict(_NOTE, ref="2.48", status="checked")]})
    k = KI.KnowledgeIndex()
    assert [s["situation_id"] for s in k.situations] == ["exam-anxiety"]       # rejected never used
    assert len(k.notes) == 2
    k2 = KI.KnowledgeIndex(statuses=("checked",))
    assert [n["ref"] for n in k2.notes] == ["2.48"] and not k2.situations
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
    assert k55.hazards == {"abuse"}                            # wording: a wife worshipping her husband
    assert gita[0].hazards == {"abuse"}                        # its note's caution names abuse victims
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
