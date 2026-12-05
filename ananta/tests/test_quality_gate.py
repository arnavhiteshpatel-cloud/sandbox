"""Passage-level OCR quality gate (ananta/ingest/quality_gate.py) and its library mechanism (ananta/library.py).

Synthetic fixtures only; no network, no real corpus needed."""
from __future__ import annotations

import gzip
import json
import sqlite3
from collections import Counter

import pytest

from ananta.ingest import quality_gate as Q

WORDS = """the a an and of to in is it that this he she they we you i his her their be was were are by with
from for on as at or not no all which who whom what when where so then there here one two three verily self
soul body mind breath food fire water earth sun moon god gods king law men man woman women world worlds
knowledge knows know desire desires light eater established established great fame offspring cattle death
immortal sage sages ever never peace love because thus also only even than other others him them its into upon
yonder space should make himself much rule becomes becoming become reverence brahma brahman atman truth real
ear eye speech do does said say says says unto thee thou thy declare student sacred teacher hunger thirst born
indeed out like house houses shall must let pure purity time times day days night nights gift gifts knew art teach""".split()

VOCAB = Q.RefVocab(Counter({w: 5000 for w in WORDS}), [], 2)
VOCAB.freq.update({"udgitha": 300, "born": 3000, "bom": 3, "brahmanas": 900, "wander": 50, "eliminate": 30})


def gate(text, kind="verse", names=None):
    return Q.assess(text, VOCAB, names or Counter(), kind)


# ------------------------------------------------------------------------------------------ detector

def test_clean_passages_pass():
    for t in ["The earth, verily, is food. Space is an eater of food.",
              "He who knows this becomes great in offspring, in cattle, in fame.",
              "Let him never desire the gifts of a king ; let him be pure.",
              "‘Thou art the Self,’ said the teacher."]:
        a = gate(t)
        assert a["pass"], (t, a["reasons"])
        assert a["score"] == 1.0


@pytest.mark.parametrize("text, reason", [
    ("The earth, verily, is fo^od.", "odd_char"),
    ("The earth, verily, is {food).", "odd_char"),
    ("The earth xqzv verily is food.", "nonword"),
    ("The earth tlie verily is food.", "ocr_confusion"),
    ("The earth is food. Space is an eater of fo0d.", "digit_in_word"),
    ("The earth is food. tHe space is food.", "mixed_case"),
    ("The earth is j food.", "stray_letter"),
    ("The earth is high- born food.", "broken_hyphen"),
    ("The earth is the -One food.", "broken_hyphen"),
    ("The earth is food,, verily.", "punct_run"),
    ("The earth is food पृथिवी verily.", "indic_debris"),
    ("The earth is food. KATHA UPANISHAD The sun is food.", "running_head"),
    ("The earth is food 234 and the sun is food.", "stray_number"),
    ("He knew the truth. what he knew is food.", "misplaced_stop"),
    ("For us two also ' find out food.", "stray_quote"),
    ("He knew the truth and the truth", "unterminated"),
    ("knew the truth.", "fragment_start"),
    ("He knew (the truth.", "unbalanced"),
    ("He said, 'the truth is food.", "unbalanced_quote"),
    ("He is bom of food.", "ocr_confusion"),
    ("He reverences the Udgltha as food.", "ocr_confusion"),
    ("He is good or or evil.", "repeated_word"),
    ("The arrow which Is shot is food.", "misread_capital"),
    ("Come I Let us teach him.", "misread_capital"),
    ("He knew the énd of food.", "odd_char"),
])
def test_defects_are_flagged(text, reason):
    kind = "prose" if reason == "fragment_start" else "verse"
    a = gate(text, kind)
    assert not a["pass"]
    assert any(r.startswith(reason + ":") for r in a["reasons"]), a["reasons"]


def test_regular_derivations_and_abbreviations_are_not_flagged():
    assert gate("He is unwandering and eliminating desires, i. e. the self.")["pass"]
    assert gate("Food, water, &c. are gifts, viz. the earth.")["pass"]


def test_book_names_are_accepted_only_when_consistent():
    names = Counter({"naciketas": 7})
    assert gate("Then Naciketas knew the truth.", names=names)["pass"]
    assert not gate("Then Nacikctas knew the truth.", names=names)["pass"]


def test_brahmawas_style_garble_is_caught_even_when_frequent_in_the_book():
    a = gate("The Brahmawas know the law.", names=Counter({"brahmawas": 40}))
    assert not a["pass"] and any(r.startswith("ocr_confusion") for r in a["reasons"])


# ------------------------------------------------------------------------------------------ annotate / apply

def _rows():
    return [
        {"pid": "x.en.t:1", "ref": "1", "seq": 0, "kind": "verse", "text": "The earth, verily, is food.",
         "path": ["1"], "lang": "en", "script": "Latn", "extra": {"quality": {"ocr": "uncorrected"}}},
        {"pid": "x.en.t:2", "ref": "2", "seq": 1, "kind": "verse", "text": "The sun ^ is fo0d.",
         "path": ["2"], "lang": "en", "script": "Latn", "extra": {}},
        {"pid": "x.en.t:3", "ref": "3", "seq": 2, "kind": "verse", "text": "The moon, verily, is food.",
         "path": ["3"], "lang": "en", "script": "Latn"},
    ]


def test_annotate_never_changes_text_and_keeps_existing_quality():
    rows = _rows()
    out = Q.annotate(rows, VOCAB)
    assert [r["text"] for r in out] == [r["text"] for r in rows]
    assert out[0]["extra"]["quality"]["ocr"] == "uncorrected"
    assert [r["extra"]["quality"]["gate"]["pass"] for r in out] == [True, False, True]
    assert out[1]["extra"]["quality"]["gate"]["reasons"]
    assert out[1]["extra"]["quality"]["gate"]["version"] == Q.GATE_VERSION


def _write_edition(d, eid, rows, notes):
    d.mkdir(parents=True, exist_ok=True)
    meta = {"edition_id": eid, "work_id": eid.split(".")[0], "title": "T", "lang": "en", "kind": "translation",
            "source_id": "internet-archive", "source_url": "u", "license": "PD", "rights_class": "redistributable",
            "attribution": "a", "ref_system": "n", "notes": notes, "stats": {}}
    (d / f"{eid}.meta.json").write_text(json.dumps(meta), encoding="utf-8")
    with gzip.open(d / f"{eid}.jsonl.gz", "wt", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(dict(r, pid=f"{eid}:{r['ref']}")) + "\n")


def test_apply_admits_only_validated_units(tmp_path, monkeypatch):
    monkeypatch.setattr(Q, "REF_CONSUMERS_HONOUR_GATE", True)
    monkeypatch.setattr(Q, "UNITS", {"good": ["good-work.en.t"], "bad": ["bad-work.en.t"]})
    monkeypatch.setattr(Q, "VALIDATION", {
        "good": {"gate": Q.GATE_VERSION, "precision": 0.983, "n_admitted_checked": 60},
        "bad": {"gate": Q.GATE_VERSION, "precision": 0.93, "n_admitted_checked": 60}})
    for eid in ("good-work.en.t", "bad-work.en.t"):
        _write_edition(tmp_path, eid, _rows(), "Uncorrected OCR. retrieval=study")
    rep = Q.apply(["good-work.en.t", "bad-work.en.t"], [tmp_path], VOCAB)
    assert rep["good-work.en.t"]["admit"] and not rep["bad-work.en.t"]["admit"]
    good = json.loads((tmp_path / "good-work.en.t.meta.json").read_text())
    bad = json.loads((tmp_path / "bad-work.en.t.meta.json").read_text())
    assert "retrieval=passage-gated" in good["notes"] and "retrieval=study" not in good["notes"]
    assert "retrieval=study" in bad["notes"] and "passage-gated" not in bad["notes"]
    assert good["stats"]["quality_gate"]["pass"] == 2
    # idempotent: a second run does not stack summaries
    Q.apply(["good-work.en.t"], [tmp_path], VOCAB)
    assert json.loads((tmp_path / "good-work.en.t.meta.json").read_text())["notes"].count("[quality gate") == 1


def test_unvalidated_or_content_held_editions_stay_study(monkeypatch):
    monkeypatch.setattr(Q, "UNITS", {"u": ["e.en.t"], "v": ["f.en.t"]})
    monkeypatch.setattr(Q, "VALIDATION", {"v": {"gate": Q.GATE_VERSION, "precision": 1.0}})
    monkeypatch.setattr(Q, "STUDY_FOR_CONTENT", {"f.en.t": "content"})
    assert Q.decision("e.en.t")[0] is False
    assert Q.decision("f.en.t") == (False, "content")
    monkeypatch.setattr(Q, "VALIDATION", {"v": {"gate": "qg0", "precision": 1.0}})
    monkeypatch.setattr(Q, "STUDY_FOR_CONTENT", {})
    assert Q.decision("f.en.t")[0] is False            # validated for an older detector


def test_qualified_edition_held_until_ref_consumers_honour_the_gate(tmp_path, monkeypatch):
    monkeypatch.setattr(Q, "UNITS", {"good": ["good-work.en.t"]})
    monkeypatch.setattr(Q, "VALIDATION", {"good": {"gate": Q.GATE_VERSION, "precision": 0.983,
                                                   "n_admitted_checked": 60}})
    monkeypatch.setattr(Q, "STUDY_FOR_CONTENT", {})
    monkeypatch.setattr(Q, "REF_CONSUMERS_HONOUR_GATE", False)
    admit, why = Q.decision("good-work.en.t")
    assert admit is False and "qualifies" in why and "passage_in_conversation" in why
    _write_edition(tmp_path, "good-work.en.t", _rows(), "Uncorrected OCR. retrieval=study")
    Q.apply(["good-work.en.t"], [tmp_path], VOCAB)
    notes = json.loads((tmp_path / "good-work.en.t.meta.json").read_text())["notes"]
    assert "retrieval=study" in notes and "passage-gated" not in notes
    monkeypatch.setattr(Q, "REF_CONSUMERS_HONOUR_GATE", True)
    assert Q.decision("good-work.en.t")[0] is True


def test_recorded_validations_meet_their_own_numbers():
    for unit, v in Q.VALIDATION.items():
        assert unit in Q.UNITS
        if v.get("n_admitted_fit") is not None:
            assert round(v["n_admitted_fit"] / v["n_admitted_checked"], 3) == round(v["precision"], 3)


def test_estimate_precision_and_recall():
    e = Q.estimate(n_adm=1000, n_rej=1000, adm_fit=60, adm_checked=60, rej_fit=5, rej_checked=20)
    assert e["precision"] == 1.0 and e["recall"] == 0.8


def test_validation_sample_is_seeded_and_skips_notes(tmp_path, monkeypatch):
    rows = _rows() + [{"pid": "n", "ref": "1.n1", "seq": 3, "kind": "note", "text": "A clean note.", "path": []}]
    _write_edition(tmp_path, "s-work.en.t", rows, "")
    monkeypatch.setattr(Q, "UNITS", {"s": ["s-work.en.t"]})
    a = Q.validation_sample("s", tmp_path, VOCAB, n_admitted=5, n_rejected=5, seed=1)
    b = Q.validation_sample("s", tmp_path, VOCAB, n_admitted=5, n_rejected=5, seed=1)
    assert a == b
    assert all(p["kind"] != "note" for p in a["admitted"] + a["rejected"])
    assert a["n_admitted"] == 2 and a["n_rejected"] == 1
    c = Q.validation_sample("s", tmp_path, VOCAB, exclude={"s-work.en.t:1"})
    assert c["n_admitted"] == 1


# ------------------------------------------------------------------------------------------ library mechanism

def test_library_builds_chunks_only_from_admitted_passages(tmp_path, monkeypatch):
    monkeypatch.setenv("ANANTA_HOME", str(tmp_path))
    from ananta import library
    corpus = tmp_path / "corpus"
    rows = Q.annotate([
        {"ref": str(i), "seq": i, "kind": "verse", "path": ["c"], "lang": "en", "script": "Latn",
         "text": t} for i, t in enumerate([
            "The earth, verily, is food.", "The sun, verily, is food.", "The m^oon is fo0d.",
            "The fire, verily, is food.", "The water, verily, is food."])], VOCAB)
    _write_edition(corpus, "gated-work.en.t", rows, "OCR. retrieval=passage-gated")
    _write_edition(corpus, "study-work.en.t", rows, "OCR. retrieval=study")
    _write_edition(corpus, "plain-work.en.t", rows, "")
    db_path = library.build(tmp_path / "library.db", verbose=False)
    db = sqlite3.connect(db_path)
    scope = dict(db.execute("SELECT edition_id, retrieval FROM editions"))
    assert scope == {"gated-work.en.t": "conversation", "study-work.en.t": "study",
                     "plain-work.en.t": "conversation"}
    # every passage stays in the library
    assert db.execute("SELECT count(*) FROM passages WHERE edition_id='gated-work.en.t'").fetchone()[0] == 5
    gated = [json.loads(p) for (p,) in db.execute("SELECT pids FROM chunks WHERE edition_id='gated-work.en.t'")]
    pids = [p for c in gated for p in c]
    assert "gated-work.en.t:2" not in pids and len(pids) == 4
    # no chunk spans the rejected passage
    assert not any("gated-work.en.t:1" in c and "gated-work.en.t:3" in c for c in gated)
    texts = " ".join(t for (t,) in db.execute("SELECT text FROM chunks WHERE edition_id='gated-work.en.t'"))
    assert "^" not in texts
    # an ungated edition keeps all its passages in chunks (no behaviour change)
    plain = [p for (c,) in db.execute("SELECT pids FROM chunks WHERE edition_id='plain-work.en.t'")
             for p in json.loads(c)]
    assert len(plain) == 5
    # the per-passage helper for ref-based consumers
    ed = {"retrieval": "conversation"}
    row = db.execute("SELECT extra FROM passages WHERE pid='gated-work.en.t:2'").fetchone()
    assert library.passage_in_conversation(ed, {"extra": row[0]}) is False
    row = db.execute("SELECT extra FROM passages WHERE pid='gated-work.en.t:1'").fetchone()
    assert library.passage_in_conversation(ed, {"extra": row[0]}) is True
    assert library.passage_in_conversation({"retrieval": "study"}, {"extra": row[0]}) is False
    assert library.passage_admitted({"extra": None}) is True


class _FakeLib:
    """Two passages of one passage-gated edition: 1.1 passed the OCR gate, 1.2 was rejected."""
    def __init__(self):
        gate = lambda ok: json.dumps({"quality": {"gate": {"version": Q.GATE_VERSION, "pass": ok}}})
        self.ps = {f"w.en.t:1.{i}": {"pid": f"w.en.t:1.{i}", "edition_id": "w.en.t", "work_id": "w", "ref": f"1.{i}",
                                      "ref_label": f"W 1.{i}", "lang": "en", "path": "[]", "text": f"text {i}",
                                      "translit": None, "extra": gate(i == 1)} for i in (1, 2)}
        self.ed = {"edition_id": "w.en.t", "kind": "translation", "lang": "en", "retrieval": "conversation",
                   "ref_system": "n", "title": "W"}

        class _Spk:
            def for_refs(self, *a):
                return None
        self.speakers = _Spk()

    def passage(self, pid):
        return self.ps.get(pid)

    def edition(self, eid):
        return self.ed

    def work(self, wid):
        return {"title": "W"}

    def aligned(self, wid, ref):
        return [p for p in self.ps.values() if p["ref"] == ref]


def test_rejected_passage_is_never_a_source_card():
    from ananta.guide.pipeline import Guide
    from ananta.library import passage_admitted, passage_in_conversation
    lib = _FakeLib()
    g = Guide.__new__(Guide)
    g.lib = lib
    assert g._source_card(1, ["w.en.t:1.2"]) is None
    c = g._source_card(1, ["w.en.t:1.1", "w.en.t:1.2"], text="text 1\ntext 2")
    assert c["pids"] == ["w.en.t:1.1"] and c["text"] == "text 1"
    assert passage_admitted(lib.ps["w.en.t:1.1"]) and not passage_admitted(lib.ps["w.en.t:1.2"])
    assert not passage_in_conversation(lib.ed, lib.ps["w.en.t:1.2"])
