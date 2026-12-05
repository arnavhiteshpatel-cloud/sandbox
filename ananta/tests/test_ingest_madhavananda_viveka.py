"""Madhavananda's Vivekacūḍāmaṇi (IA OCR) parser — synthetic fixture, no network."""
import gzip
import json

from ananta.ingest import ia_ocr
from ananta.ingest import madhavananda_viveka as M

FIXTURE = """VIVEKACHUDAMANI
OF
SRI SANKARACHARYA

1.  I  bow  to  Govinda,  whose  nature  is
Bliss  Supreme,  who  is  the  Sadguru.

[ Govinda — the  Guru,  who  is  Bliss  Supreme. ]

^Tfar  m^T^t  g%t^^  II  ^  II

2.  For  all  beings  a  human  birth  is  difficult
to  obtain,  more  so  is  a  male  body,  rarer

VIVEKACHUDAMANI  3

than  that  is  Brahminhood.

3$.  There  are  three  things  which  are  rare
indeed  and  are  due  to  the  grace  of  God.

4-5.  Those  who  have  been  born  as
men  and  do  not  strive  for  Liberation.

\\_Born  as  men — the  rare  human  birth.  ]

6  Let  people  quote  the  Scriptures  and  the  human  birth.

INDEX

Atman,  3
"""


def _vocab():
    return set(ia_ocr.words(FIXTURE.replace("^Tfar  m^T^t  g%t^^", "")))


def test_parse_numbers_ranges_gaps_and_notes():
    P = M.parse(FIXTURE, ia_ocr.Vocab(FIXTURE.splitlines(), _vocab()))
    V = P["verses"]
    assert sorted(V) == [1, 2, 3, 4, 6] and P["missing"] == []
    assert V[4]["end"] == 5                                   # '4-5.' covers verses 4 and 5
    assert V[3]["how"] == "by sequence"                       # '3$.' garbled, filled by sequence
    assert V[6]["how"] == "printed"                           # '6  Let' (period lost) as the next number
    assert len(V[1]["notes"]) == 1 and len(V[4]["notes"]) == 1   # '[' and the OCR form '\\_' open a note
    assert P["stats"]["running_heads"] == 1
    assert P["stats"]["devanagari_debris_lines_dropped"] >= 1


def test_build_writes_edition_with_covers_and_note_refs(tmp_path):
    r = M.build(FIXTURE, "https://archive.org/x", "abc", "MAYAVATI 1921", out_dir=tmp_path, ref_vocab=_vocab(),
                sanskrit_dir=tmp_path)
    assert r["verses"] == 5 and r["notes"] == 2 and r["missing"] == []
    rows = [json.loads(x) for x in gzip.open(tmp_path / f"{M.EID}.jsonl.gz", "rt", encoding="utf-8")]
    by = {x["ref"]: x for x in rows}
    assert by["2"]["text"] == ("For all beings a human birth is difficult to obtain, more so is a male body, rarer "
                               "than that is Brahminhood.")          # re-joined across the page break
    assert by["4"]["extra"]["covers"] == ["4", "5"]
    assert by["1.n1"]["kind"] == "note" and by["1.n1"]["extra"]["anchor_ref"] == "1"
    assert "^" not in by["1"]["text"]
    meta = json.loads((tmp_path / f"{M.EID}.meta.json").read_text())
    assert "retrieval=study" in meta["notes"] and "1–6" in meta["validation_notes"]
    assert meta["rights_class"] == "redistributable" and "1965" in meta["license"]


def test_running_head_fuzzy():
    assert M._is_head("20 VlVEKACmJDAMANI")
    assert M._is_head("VIVEKACIIUDAMANI 1 39")
    assert not M._is_head("Vivekachudamani is a great book of Advaita")
