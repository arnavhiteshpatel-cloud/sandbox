"""Richards' Aṣṭāvakra Gītā (IA text) parser — synthetic fixture, no network."""
import gzip
import json

from ananta.corpus import Edition, EditionWriter, Passage
from ananta.ingest import richards_ashtavakra as R

FIXTURE = """AshtavakraGita

The Heart of Awareness: Ashtavakra Gita

Translated by JOHN RICHARDS 1996

Translator’s Introduction

The translation here is by John Richards, and is presented to the public domain
with his affection.

The Heart of Awareness: Ashtavakra Gita

Contents

1. Instruction on self-realization
2. Joy of self-realization
""" + "\n" * 30 + """
Chapter 1 Self-realization

Janaka said:

How is one to acquire knowledge? Tell me this, sir. 1.1

Ashtavakra said:

If you are seeking liberation, my son, avoid the objects of the senses like poison
and cultivate tolerance as the antidote. 1.2

You are the one witness of everything and are always completely free. The cause of your bondage is that you
see the witness as something other than this.

1.3

Chapter 2 Joy of Self-realization

Janaka said:

Truly I am spotless and at peace, the awareness beyond natural causality. 2.1

Whether feted or tormented, the wise man is always aware of his supreme self¬
nature. 2.2
"""


def test_parse_refs_speakers_and_intro():
    P = R.parse(FIXTURE)
    refs = [(x["c"], x["v"]) for x in P["verses"]]
    assert refs == [(1, 1), (1, 2), (1, 3), (2, 1), (2, 2)] and P["issues"] == []
    assert [x["speaker"] for x in P["verses"]] == ["Janaka", "Aṣṭāvakra", "Aṣṭāvakra", "Janaka", "Janaka"]
    assert P["chapters"] == {1: "Self-realization", 2: "Joy of Self-realization"}
    assert "presented to the public domain" in " ".join(P["intro"])


def test_build_and_compare_with_sanskrit(tmp_path):
    sa = Edition(edition_id=R.SA_ED, work_id="ashtavakra-gita", title="t", lang="sa", kind="original",
                 source_id="dcs", source_url="u", license="l", rights_class="redistributable", attribution="a",
                 ref_system="chapter.verse")
    with EditionWriter(sa, tmp_path) as w:
        for ref in ("1.1", "1.2", "1.3", "2.1", "2.2", "2.3"):
            w.add(Passage(ref=ref, text="x", path=[ref], kind="verse"))
    out = tmp_path / "out"
    out.mkdir()
    r = R.build(FIXTURE, "https://archive.org/x", "abc", out_dir=out, sanskrit_dir=tmp_path,
                ref_vocab={"self", "nature", "supreme"})
    assert r["verses"] == 5 and r["vs_sanskrit"] == ["ch.2: 2 vs 3"]
    rows = {json.loads(x)["ref"]: json.loads(x) for x in gzip.open(out / f"{R.EID}.jsonl.gz", "rt")}
    assert rows["1.1"]["text"] == "How is one to acquire knowledge? Tell me this, sir."
    assert rows["2.2"]["text"].endswith("supreme self-nature.")           # '¬' read as a line-end hyphen
    assert rows["1.2"]["extra"]["speaker"] == "Aṣṭāvakra" and rows["intro"]["kind"] == "prose"
    meta = json.loads((out / f"{R.EID}.meta.json").read_text())
    assert meta["validated"] is False and "ch.2: 2 vs 3" in meta["validation_notes"]
    assert "retrieval=study" not in meta["notes"]
