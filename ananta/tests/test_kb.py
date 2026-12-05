"""Phase II knowledge runtime (ananta/guide/kb.py): loading and status filtering, ref ranges, locus-note lookup,
situation matching (lexical, optional dense), the concept graph, prompt rendering and validation.

Most tests build a small knowledge directory in tmp_path, so they do not depend on files other teams are still
writing. The last tests read the real knowledge files (skipped when absent) and check matching accuracy on a
hand-written paraphrase set (tests/data/kb_situation_paraphrases.jsonl).

    PYTHONPATH=. python -m pytest -q tests/test_kb.py
"""
from __future__ import annotations

import json
import os
import sqlite3
import time
from pathlib import Path

import numpy as np
import pytest

from ananta.guide import kb as K

# ----------------------------------------------------------------------------------------------- fixtures
SANKARA = {"claim_type": "commentator", "who": "Śaṅkara", "school": "advaita", "reading": "Renounce the fruit.",
           "source": {"work_id": "bhagavad-gita", "edition_id": "bhagavad-gita.cm.en.shankara-mahadeva-sastri",
                      "ref": "2.47"}, "verified_in_library": True}
RAMANUJA = {"claim_type": "commentator", "who": "Rāmānuja", "school": "vishishtadvaita", "reading": "Action as worship.",
            "source": None, "verified_in_library": False, "reference": "Rāmānuja, Gītābhāṣya 2.47"}
TRADITION = {"claim_type": "tradition", "who": "Vedānta Deśika", "school": "Śrīvaiṣṇava",
             "reading": "Read with surrender.", "source": None, "verified_in_library": False,
             "reference": "Tātparyacandrikā 2.47"}
CONTESTED = {"claim_type": "contested", "who": "Advaita vs Viśiṣṭādvaita", "reading": "Whether action leads to knowledge.",
             "source": None, "verified_in_library": False, "reference": "standard"}
TEXT = {"claim_type": "text_says", "reading": "Your right is to action alone.",
        "source": {"work_id": "bhagavad-gita", "edition_id": "bhagavad-gita.en.besant", "ref": "2.47"},
        "verified_in_library": True}


def note(work_id, ref, ref_end=None, status="checked", **kw):
    d = {"work_id": work_id, "ref": ref, "ref_end": ref_end, "title": f"T {ref}", "plain": f"Plain {ref}.",
         "context": "ctx", "key_terms": [{"term": "karman", "gloss": "action"}],
         "readings": [TEXT, SANKARA, RAMANUJA, TRADITION, CONTESTED],
         "applies_to": [{"situation": "exam anxiety", "how": "Application: act, then let go.",
                         "limits": "not a reason to stop caring"}],
         "misreadings": [f"MISREAD-{ref}"], "cautions": [f"CAUTION-{ref}"], "concepts": ["karma-yoga"],
         "related": [], "author": "a", "checked_by": "b" if status == "checked" else None, "status": status}
    d.update(kw)
    return d


SITS = [
    {"situation_id": "betrayal", "title": "Betrayed by a trusted friend",
     "phrasings": ["my best friend cheated me", "dhokha diya yaar", "he took my money and vanished",
                   "I trusted him and he lied"],
     "underlying_questions": ["Must I forgive?"], "tensions": ["forgiveness vs accountability"],
     "concepts": ["kshama"],
     "loci": [{"work_id": "mahabharata", "ref": "3.29", "why": "forgiveness debate", "use": "primary",
               "caution": "SITCAUTION-3.29"},
              {"work_id": "bhagavad-gita", "ref": "2.47", "why": "act without clinging", "use": "supporting"}],
     "practical_wisdom": ["Separate forgiving from trusting again.", "Write down what happened.", "W3", "W4", "W5"],
     "questions_worth_asking": ["What do you want now?"], "pitfalls": ["PITFALL: 'it was your karma'"],
     "safety": ["SAFETY: threats come first"], "related_situations": [], "author": "a", "checked_by": "b",
     "status": "checked"},
    {"situation_id": "grief-parent", "title": "Grief after the death of a parent",
     "phrasings": ["my mother died last month", "papa nahi rahe", "I miss my dad every day"],
     "underlying_questions": ["Where is she now?"], "tensions": ["grief vs duty"], "concepts": ["shoka"],
     "loci": [{"work_id": "bhagavad-gita", "ref": "2.13", "why": "the self passes on", "use": "primary"}],
     "practical_wisdom": ["Let grief take time."], "questions_worth_asking": [], "pitfalls": ["Do not rush."],
     "safety": [], "related_situations": [], "author": "a", "checked_by": "b", "status": "checked"},
    {"situation_id": "exam-failure", "title": "Failing an exam",
     "phrasings": ["I failed my board exams", "my marks are terrible and my parents are angry", "NEET mein fail ho gaya"],
     "underlying_questions": ["Am I worthless?"], "tensions": ["effort vs result"], "concepts": [],
     "loci": [{"work_id": "bhagavad-gita", "ref": "2.47", "why": "right to action", "use": "primary"}],
     "practical_wisdom": ["Results are not worth."], "questions_worth_asking": [], "pitfalls": ["No shaming."],
     "safety": [], "related_situations": [], "author": "a", "checked_by": None, "status": "draft"},
]

PHASE2_KSHAMA = {
    "concept_id": "kshama-p2", "term_iast": "kṣamā", "english_glosses": ["forgiveness", "forbearance"],
    "definition": "Forbearance toward one who has wronged you.",
    "school_views": [{"school": "advaita", "view": "ADV-VIEW"}, {"school": "jaina", "view": "JAINA-VIEW"},
                     {"school": "scholarly-historical", "view": "HIST-VIEW"}],
    "misunderstandings": ["MISUNDERSTANDING: forgiving means staying"], "cautions": ["P2CAUTION: never in abuse"],
    "practical_relevance": "Separate inner release from outer decisions.", "key_loci": [],
    "author": "a", "checked_by": "b", "status": "checked"}

RELS = [
    {"from": "krodha", "to": "moha", "relation": "leads_to", "claim_type": "text_says", "note": "anger to delusion",
     "schools": ["all"], "source": "Gītā 2.63", "loci": [], "author": "a", "checked_by": "b", "status": "checked"},
    {"from": "kshama", "to": "krodha", "relation": "remedy_for", "claim_type": "text_says", "note": "forgiveness",
     "schools": ["all"], "source": "MBh 3.29", "loci": [], "author": "a", "checked_by": "b", "status": "checked"},
    {"from": "kama-desire", "to": "krodha", "relation": "leads_to", "claim_type": "text_says", "note": "x",
     "schools": ["all"], "source": None, "loci": [], "author": "a", "checked_by": None, "status": "draft"},
    {"from": "krodha", "to": "manyu", "relation": "often_confused_with", "claim_type": "tradition", "note": "y",
     "schools": ["advaita"], "source": None, "loci": [], "author": "a", "checked_by": "b", "status": "checked"},
]


def _write(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


@pytest.fixture
def kdir(tmp_path):
    root = tmp_path / "knowledge"
    _write(root / "loci" / "bhagavad-gita.test.jsonl", [
        note("bhagavad-gita", "2.47"), note("bhagavad-gita", "2.47", "2.48", title="wide"),
        note("bhagavad-gita", "2.13"), note("bhagavad-gita", "13.3"),
        note("bhagavad-gita", "2.10", status="draft"), note("bhagavad-gita", "2.9", status="rejected")])
    _write(root / "loci" / "mahabharata.test.jsonl", [note("mahabharata", "3.29"),
                                                      note("mahabharata", "3.27", "3.28")])
    _write(root / "loci" / "ramayana.test.jsonl", [
        note("ramayana-valmiki", "2.18", edition_hint="ramayana-valmiki.en.griffith", title="griffith"),
        note("ramayana-valmiki", "2.18", edition_hint="ramayana-valmiki.en.dutt", title="dutt")])
    _write(root / "situations.test.jsonl", SITS)
    _write(root / "concept_relations.jsonl", RELS)
    _write(root / "concepts.jsonl", [{"concept_id": c, "term_iast": c} for c in
                                     ("krodha", "moha", "kshama", "kama-desire", "manyu", "karma-yoga", "shoka")])
    _write(root / "concepts.phase2.jsonl", [PHASE2_KSHAMA, dict(PHASE2_KSHAMA, concept_id="viveka",
                                                                 status="draft", checked_by=None)])
    return root


# ----------------------------------------------------------------------------------------------- refs
@pytest.mark.parametrize("ref,lo,hi,want", [
    ("2.10", "2.9", "2.11", True), ("2.10", "2.1", "2.9", False),        # numeric, not string, comparison
    ("3.29.p4", "3.29", None, True), ("3.28.p3", "3.27", "3.28", True),   # sections cover their paragraphs
    ("3.29", "3.28.p3", None, False), ("3", "3.29", None, True),           # a coarser ref overlaps
    ("1.p5", "1.28", "1.47", False),                                       # Arnold's paragraphs are not verses
    ("505", "501", "510", True), ("511", "501", "510", False),
    ("2.1.p3", "2.1", None, True), ("1.1.n2", "1.1", None, True),
])
def test_ref_in_range(ref, lo, hi, want):
    assert K.ref_in_range(ref, lo, hi) is want


def test_gita_numbering_k1():
    assert K.gita_library_ref("13.2") == "13.3" and K.gita_library_ref("2.47") == "2.47"
    assert "13.2 in the common numbering" in K.locus_label("bhagavad-gita", "13.3")


# ----------------------------------------------------------------------------------------------- loading
def test_status_filter(kdir):
    kb = K.KB(kdir)
    refs = {n["ref"] for n in kb.loci}
    assert "2.10" not in refs and "2.9" not in refs and "2.47" in refs
    assert {s["situation_id"] for s in kb.situations} == {"betrayal", "grief-parent"}
    assert len(kb.relations) == 3
    kd = K.KB(kdir, include_drafts=True)
    assert "2.10" in {n["ref"] for n in kd.loci} and "2.9" not in {n["ref"] for n in kd.loci}   # rejected: never
    assert "exam-failure" in {s["situation_id"] for s in kd.situations}
    counts = kb.counts()
    assert counts["knowledge/loci/bhagavad-gita.test.jsonl"] == {"checked": 4, "draft": 1, "rejected": 1}


def test_partial_line_is_skipped(kdir):
    with open(kdir / "loci" / "mahabharata.test.jsonl", "a", encoding="utf-8") as f:
        f.write('{"work_id": "mahabharata", "ref": "5.33", "tit')        # a file being written by another agent
    kb = K.KB(kdir)
    assert len([n for n in kb.loci if n["work_id"] == "mahabharata"]) == 2
    assert any("invalid JSON" in p.message for p in kb.load_problems)


def test_get_kb_caches_by_mtime(kdir):
    a = K.get_kb(root=kdir)
    assert K.get_kb(root=kdir) is a
    p = kdir / "loci" / "mahabharata.test.jsonl"
    _write(p, [note("mahabharata", "3.29"), note("mahabharata", "5.33")])
    st = p.stat()
    os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns + 10_000_000))
    b = K.get_kb(root=kdir)
    assert b is not a and b.notes_for("mahabharata", "5.33")


# ----------------------------------------------------------------------------------------------- locus notes
def test_notes_for(kdir):
    kb = K.KB(kdir)
    ns = kb.notes_for("bhagavad-gita", "2.47")
    assert [n["title"] for n in ns] == ["T 2.47", "wide"]          # narrowest range first
    assert [n["title"] for n in kb.notes_for("bhagavad-gita", "2.48")] == ["wide"]
    assert kb.notes_for("bhagavad-gita", "2.49") == []
    assert kb.notes_for("mahabharata", "3.29.p4")[0]["ref"] == "3.29"
    assert kb.notes_for("mahabharata", "3.28.p2")[0]["ref"] == "3.27"
    assert kb.notes_for("bhagavad-gita", "13.2", numbering="common")[0]["ref"] == "13.3"
    assert kb.notes_for("bhagavad-gita", "13.2") == []


def test_edition_hint_separates_ramayana_editions(kdir):
    kb = K.KB(kdir)
    assert [n["title"] for n in kb.notes_for("ramayana-valmiki", "2.18.p3", edition_id="ramayana-valmiki.en.griffith")] \
        == ["griffith"]
    assert [n["title"] for n in kb.notes_for("ramayana-valmiki", "2.18.p3", edition_id="ramayana-valmiki.en.dutt")] \
        == ["dutt"]
    assert len(kb.notes_for("ramayana-valmiki", "2.18")) == 2


def test_notes_for_passages_accepts_cards_hits_and_dicts(kdir):
    kb = K.KB(kdir)

    class Hit:
        work_id = "mahabharata"
        pids = ["mahabharata.en.ganguli:3.29.p2", "mahabharata.en.ganguli:3.29.p3"]
    passages = [{"pids": ["bhagavad-gita.en.besant:2.47"], "work_id": "bhagavad-gita"}, Hit(),
                {"edition_id": "bhagavad-gita.cm.en.shankara-mahadeva-sastri", "ref": "2.13"},
                {"pids": ["bhagavad-gita.en.arnold:2.p5"]},                  # paragraph: no verse, no note
                {"pids": ["bhagavad-gita.en.besant:2.47"], "work_id": "bhagavad-gita"}]
    got = [(n["work_id"], n["ref"], n["ref_end"]) for n in kb.notes_for_passages(passages)]
    assert got == [("bhagavad-gita", "2.47", None), ("bhagavad-gita", "2.47", "2.48"), ("mahabharata", "3.29", None),
                   ("bhagavad-gita", "2.13", None)]


# ----------------------------------------------------------------------------------------------- situations
def test_match_situations(kdir):
    kb = K.KB(kdir)
    m = kb.match_situations("My closest friend lied to me and ran off with the money I lent him. Should I forgive?")
    assert m and m[0]["situation_id"] == "betrayal" and m[0]["score"] > 0 and m[0]["terms"]
    assert kb.match_situations("usne dhokha diya, I trusted him")[0]["situation_id"] == "betrayal"   # Hinglish
    assert kb.match_situations("My father passed away and I miss him")[0]["situation_id"] == "grief-parent"
    assert kb.match_situations("मेरे पापा नहीं रहे, I miss him so much")[0]["situation_id"] == "grief-parent"
    # drafts are not matched by default
    assert all(x["situation_id"] != "exam-failure" for x in kb.match_situations("I failed my board exams"))


@pytest.mark.parametrize("text", ["What is a good recipe for dal makhani?", "hello", "",
                                  "How far is Pune from Mumbai by train?"])
def test_unrelated_messages_match_nothing(kdir, text):
    assert K.KB(kdir).match_situations(text) == []


def test_case_file_contributes(kdir):
    kb = K.KB(kdir)
    case = {"summary": "Their mother died last month", "underlying_question": "Where is she now?",
            "values_in_tension": ["grief vs duty"], "themes": ["grief"]}
    assert kb.match_situations("I can't concentrate on anything", case_file=case)[0]["situation_id"] == "grief-parent"


class FakeEmbedder:
    """Bag-of-words hashing vectors: deterministic, no model."""
    slug = "fake"

    def __init__(self):
        self.calls = 0

    def _v(self, t):
        v = np.zeros(64, dtype=np.float32)
        for w in K.tokens(t):
            v[hash(w) % 64] += 1
        n = np.linalg.norm(v)
        return v / n if n else v

    def embed_docs(self, texts):
        self.calls += 1
        return np.stack([self._v(t) for t in texts])

    def embed_query(self, t):
        return self._v(t)


def test_dense_is_optional_and_cached(kdir, tmp_path):
    kb = K.KB(kdir)
    emb = FakeEmbedder()
    cache = tmp_path / "kb.npz"
    assert kb.attach_embedder(emb, build=False, cache_path=cache) is False       # nothing cached yet: lexical only
    assert kb.attach_embedder(emb, build=True, cache_path=cache) is True
    m = kb.match_situations("my best friend cheated me")
    assert m[0]["situation_id"] == "betrayal" and m[0]["dense"] is not None and m[0]["dense"] > 0.9
    kb2 = K.KB(kdir)
    emb2 = FakeEmbedder()
    assert kb2.attach_embedder(emb2, build=False, cache_path=cache) is True and emb2.calls == 0

    class Broken(FakeEmbedder):
        def embed_query(self, t):
            raise RuntimeError("model gone")
    kb3 = K.KB(kdir)
    kb3.attach_embedder(Broken(), build=False, cache_path=cache)
    assert kb3.match_situations("my best friend cheated me")[0]["dense"] is None    # falls back to lexical


def test_leave_one_out_runs(kdir):
    r = K.leave_one_out(K.KB(kdir))
    assert r["n"] == 7 and 0 <= r["top1"] <= r["top3"] <= 1


# ----------------------------------------------------------------------------------------------- concept graph
def test_related_concepts(kdir):
    kb = K.KB(kdir)
    rel = kb.related_concepts(["krodha"])
    assert [(e["from"], e["to"], e["relation"]) for e in rel] == [
        ("kshama", "krodha", "remedy_for"), ("krodha", "manyu", "often_confused_with"),
        ("krodha", "moha", "leads_to")] or len(rel) == 3
    out = kb.related_concepts("krodha", relations=("leads_to",), direction="out")
    assert [(e["to"], e["other"]) for e in out] == [("moha", "moha")]
    assert [e["from"] for e in kb.related_concepts("krodha", relations=("remedy_for",), direction="in")] == ["kshama"]
    assert all(e["from"] != "kama-desire" for e in rel)                          # draft edge not used
    assert len(K.KB(kdir, include_drafts=True).related_concepts("krodha")) == 4


def test_phase2_concepts_and_comparison_schools(kdir):
    kb = K.KB(kdir)
    assert [c["concept_id"] for c in kb.concepts_for(["viveka", "kshama-p2", "krodha"])] == ["kshama-p2"]
    assert kb.phase2_concept("viveka") is None and kb.concept("viveka")              # draft: name only
    assert K.KB(kdir, include_drafts=True).phase2_concept("viveka")
    out = K.concept_note(kb.phase2_concept("kshama-p2"))
    for want in ("CONCEPT: kṣamā (forgiveness, forbearance)", "Tradition — Advaita: ADV-VIEW",
                 "Comparison — Jaina (not a Hindu school): JAINA-VIEW", "Scholarship (historical scholarship): HIST-VIEW",
                 "Application (Ananta's suggestion, not scripture): Separate", "P2CAUTION", "MISUNDERSTANDING"):
        assert want in out, want
    c = [kb.phase2_concept("kshama-p2")]
    smallest = next(b for b in range(50, 400) if K.render_for_prompt([], [], concepts=c, budget_words=b))
    r = K.render_for_prompt([], [], concepts=c, budget_words=smallest)
    assert "P2CAUTION" in r and "MISUNDERSTANDING" in r and "ADV-VIEW" not in r     # core + always-kept tail
    for sid, name in (("jaina", "Jaina"), ("buddhist", "Buddhist"), ("lokayata", "Lokāyata")):
        assert K._school(sid) == f"{name} — a comparison position, not a Hindu school"
        assert K.reading_label({"claim_type": "tradition", "school": sid}).startswith(f"Tradition — {name} — a comp")
    assert K._school("shaiva") == "Śaiva"
    line = K._relation_line({"from": "a", "to": "b", "relation": "disputed_between", "claim_type": "contested",
                             "schools": ["advaita", "buddhist"]})
    assert "Advaita, Buddhist [comparison]" in line


# ----------------------------------------------------------------------------------------------- rendering
def test_render_labels_every_claim(kdir):
    kb = K.KB(kdir)
    n = kb.notes_for("bhagavad-gita", "2.47")[0]
    out = K.render_for_prompt([], [n], budget_words=2000)
    assert "not scripture" in out.lower().split("\n")[0] or "NOT scripture" in out
    for label in ("Text (plain sense):", "Text (Gītā 2.47):", "Śaṅkara (Advaita):",
                  "Rāmānuja (Viśiṣṭādvaita; from scholarship, not in Ananta's library):", "Tradition — Śrīvaiṣṇava:",
                  "Contested (Advaita vs Viśiṣṭādvaita):",
                  "Application (Ananta's suggestion; limits: not a reason to stop caring): when exam anxiety — act",
                  "Misreadings to avoid: MISREAD-2.47", "Cautions: CAUTION-2.47", "Key terms: karman (action)"):
        assert label in out, label


def test_render_budget_priority_and_cautions(kdir):
    kb = K.KB(kdir)
    g = kb.gather("my best friend cheated me and took my money", passages=[{"pids": ["bhagavad-gita.en.besant:2.13"],
                                                                           "work_id": "bhagavad-gita"}])
    assert g["situations"][0]["situation_id"] == "betrayal"
    # primary locus of the situation first, then the retrieved passage, then supporting loci
    assert [(n["work_id"], n["ref"]) for n in g["notes"]][:3] == [("mahabharata", "3.29"), ("bhagavad-gita", "2.13"),
                                                                  ("bhagavad-gita", "2.47")]
    assert g["relations"] and g["relations"][0]["from"] == "kshama"
    for budget in (60, 120, 200, 300, 450, 2000):
        out = K.render_for_prompt(g["situations"], g["notes"], budget_words=budget, relations=g["relations"])
        assert len(out.split()) <= budget
        assert out == K.render_for_prompt(g["situations"], g["notes"], budget_words=budget,
                                          relations=g["relations"])           # deterministic
        if "SITUATION: Betrayed" in out:
            assert "PITFALL" in out and "SAFETY" in out
        for ref in ("3.29", "2.13", "2.47"):
            if f"PASSAGE NOTE: {K.locus_label('mahabharata' if ref == '3.29' else 'bhagavad-gita', ref)} " in out:
                assert f"CAUTION-{ref}" in out and f"MISREAD-{ref}" in out
    small = K.render_for_prompt(g["situations"], g["notes"], budget_words=200)
    assert "SITUATION: Betrayed" in small and "SITUATION: Grief" not in small
    big = K.render_for_prompt(g["situations"], g["notes"], budget_words=2000, relations=g["relations"])
    assert big.index("Mahābhārata 3.29") < big.index("PASSAGE NOTE: Gītā 2.13")
    assert "CONCEPT LINKS" in big and "kshama remedy for krodha" in big
    assert K.render_for_prompt(g["situations"], g["notes"], budget_words=10) == ""


def test_render_keeps_situation_caution_for_shown_passage(kdir):
    kb = K.KB(kdir)
    sit = kb.match_situations("my best friend cheated me")[:1]
    without = K.render_for_prompt(sit, [], budget_words=400)
    with_card = K.render_for_prompt(sit, [], budget_words=400,
                                    shown_passages=[{"pids": ["mahabharata.en.ganguli:3.29.p5"]}])
    # the remark (and caution) on a passage the model is shown is core: before the optional extras
    assert with_card.index("SITCAUTION-3.29") < with_card.index("Questions beneath it")
    assert without.index("SITCAUTION-3.29") > without.index("Questions beneath it")
    tail = len("- Pitfalls to avoid: PITFALL: 'it was your karma'\n- Safety: SAFETY: threats come first".split())
    tight = K.render_for_prompt(sit, [], budget_words=len(with_card.split("- Questions beneath it")[0].split()) + tail,
                                shown_passages=[{"pids": ["mahabharata.en.ganguli:3.29.p5"]}])
    assert "SITCAUTION-3.29" in tight and "Questions beneath it" not in tight and "PITFALL" in tight


# ----------------------------------------------------------------------------------------------- validation
def _fake_library():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE editions(edition_id TEXT, work_id TEXT, lang TEXT, retrieval TEXT)")
    db.execute("CREATE TABLE passages(edition_id TEXT, work_id TEXT, ref TEXT, text TEXT)")
    eds = [("bhagavad-gita.en.besant", "bhagavad-gita"), ("bhagavad-gita.cm.en.shankara-mahadeva-sastri",
                                                          "bhagavad-gita"),
           ("mahabharata.en.ganguli", "mahabharata"), ("ramayana-valmiki.en.griffith", "ramayana-valmiki"),
           ("ramayana-valmiki.en.dutt", "ramayana-valmiki")]
    db.executemany("INSERT INTO editions VALUES (?,?, 'en', 'conversation')", eds)
    rows = [("bhagavad-gita.en.besant", "bhagavad-gita", r) for r in ("2.13", "2.47", "2.48", "13.3", "2.10", "2.9")]
    rows += [("bhagavad-gita.cm.en.shankara-mahadeva-sastri", "bhagavad-gita", "2.47")]
    rows += [("mahabharata.en.ganguli", "mahabharata", r) for r in ("3.27.p1", "3.28.p1", "3.29.p1")]
    rows += [("ramayana-valmiki.en.griffith", "ramayana-valmiki", "2.18.p1")]      # Dutt has no 2.18 here
    db.executemany("INSERT INTO passages VALUES (?,?,?, 'x')", rows)
    return db


def test_validate_clean_fixture_and_ref_checks(kdir):
    kb, probs = K.validate(kdir, db=_fake_library())
    errs = [str(p) for p in probs if p.severity == "error"]
    # the only reference error: the Dutt-hinted note whose canto is not in the (fake) Dutt edition
    assert len(errs) == 1 and "ramayana-valmiki 2.18 in ramayana-valmiki.en.dutt not found" in errs[0], errs


def test_validate_reports_schema_problems(kdir):
    bad = [note("bhagavad-gita", "2.47", readings=[{"claim_type": "opinion", "reading": "x"}]),
           note("bhagavad-gita", "2.48", status="checked", checked_by=None),
           note("bhagavad-gita", "2.13", applies_to=[{"situation": "s", "how": "h", "limits": ""}]),
           note("bhagavad-gita", "2.47", readings=[dict(RAMANUJA, reference=None)]),
           note("bhagavad-gita", "2.47", readings=[{"claim_type": "contested", "reading": "x"}]),
           note("bhagavad-gita", "4.99"),
           note("bhagavad-gita", "2.48", "2.47"),
           {"work_id": "bhagavad-gita", "ref": "2.47", "status": "checked", "checked_by": "b"},
           note("bhagavad-gita", "2.47", status="final")]
    _write(kdir / "loci" / "bad.jsonl", bad)
    _write(kdir / "concept_relations.jsonl", RELS + [dict(RELS[0], relation="causes", to="nonexistent")])
    _, probs = K.validate(kdir, db=_fake_library(), only_file="knowledge/loci/bad.jsonl")
    msgs = "\n".join(str(p) for p in probs if p.severity == "error")
    for want in ("bad claim_type 'opinion'", "status 'checked' without checked_by", "needs situation, how and limits",
                 "not verified in library and without a 'reference'", "must name the parties",
                 "bhagavad-gita 4.99 not found", "ref_end 2.47 precedes ref 2.48", "missing field plain",
                 "bad status 'final'"):
        assert want in msgs, want
    _, probs = K.validate(kdir, db=_fake_library())
    msgs = "\n".join(str(p) for p in probs if p.severity == "error")
    assert "bad relation 'causes'" in msgs and "to concept 'nonexistent'" in msgs


def test_validate_cli_exit_code(kdir, capsys):
    assert K._main(["validate", "--no-refs", "--root", str(kdir)]) == 0
    out = capsys.readouterr().out
    assert "knowledge/loci/bhagavad-gita.test.jsonl" in out and "checked=4" in out
    _write(kdir / "loci" / "bad.jsonl", [note("bhagavad-gita", "2.47", readings=[{"claim_type": "x", "reading": "y"}])])
    assert K._main(["validate", "--no-refs", "--root", str(kdir)]) == 1


def test_loading_never_writes(kdir):
    before = {p: p.stat().st_mtime_ns for p in kdir.rglob("*") if p.is_file()}
    K.validate(kdir, db=_fake_library())
    K.KB(kdir, include_drafts=True).gather("my friend cheated me")
    assert before == {p: p.stat().st_mtime_ns for p in kdir.rglob("*") if p.is_file()}


# ----------------------------------------------------------------------------------------------- real files
REAL = K.knowledge_files()


@pytest.mark.skipif(not REAL["situations"], reason="no situation files yet")
def test_real_situations_paraphrase_accuracy():
    """30 messages written for this test (not copied from the situation files or any evaluation set) and 10
    unrelated ones. Drafts are included so the test measures the matcher, not the review progress."""
    kb = K.KB(include_drafts=True)
    for path in (K.PARAPHRASE_FILE, K.FRESH_PARAPHRASE_FILE):     # the second was never used for tuning
        items = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
        r = K.eval_paraphrases(kb, items)
        assert r["n"] >= 15
        assert r["top3"] >= 0.75 and r["top1"] >= 0.6, r["rows"]
        assert r["negatives_rejected"] >= 0.7, r["rows"]


@pytest.mark.skipif(not REAL["loci"], reason="no locus files yet")
def test_real_files_load_fast_and_render():
    t = time.perf_counter()
    kb = K.KB(include_drafts=True)
    assert time.perf_counter() - t < 5
    g = kb.gather("My father died suddenly last month and I keep thinking I should have done more.", k=2)
    out = K.render_for_prompt(g["situations"], g["notes"], budget_words=700, relations=g["relations"])
    assert len(out.split()) <= 700
    t = time.perf_counter()
    for _ in range(5):
        kb.gather("My father died suddenly last month and I keep thinking I should have done more.", k=2)
    assert (time.perf_counter() - t) / 5 < 0.5
