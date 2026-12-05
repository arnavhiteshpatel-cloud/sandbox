"""Structural validation of corpus editions against canonical outlines.

Sets `completeness` and `validated` in <edition>.meta.json honestly:
  * complete   — every expected top-level unit (chapter/sarga/sūkta…) is present
  * partial    — some expected units are missing (the notes list how many)
  * unknown    — no canonical outline is recorded here for this work/edition (never guessed)
`validated: true` means only "structure checked against the outline below" — not that every word was proofread.

Outlines are recorded only where the count is standard for the edition family the source follows (the Pune
critical editions for the epics; the standard vulgate counts elsewhere). Add a work here only with a source.

    python -m ananta.validate            # validate all editions in ANANTA_HOME/corpus, rewrite meta files
"""
from __future__ import annotations

import gzip
import json
import re
from pathlib import Path

from .paths import corpus_dir

# work_id -> (unit name, how to derive the unit from a ref, expected units, source of the count)
OUTLINES: dict[str, dict] = {
    "mahabharata": {"unit": "adhyāya", "depth": 2, "expected": 1995, "sources": {"dcs", "gretil"},
                    "source": "Pune critical edition: 18 parvans, 1995 adhyāyas"},
    "ramayana-valmiki": {"unit": "sarga", "depth": 2, "expected": 606, "sources": {"dcs", "gretil"},
                         "source": "Baroda critical edition: 7 kāṇḍas, 606 sargas"},
    "rigveda-shakala": {"unit": "sūkta", "depth": 2, "expected": 1028,
                "source": "Śākala saṃhitā: 10 maṇḍalas, 1028 sūktas (incl. 11 Vālakhilya)"},
    "vishnu-purana": {"unit": "adhyāya", "depth": 2, "expected": 126,
                      "source": "Vulgate: 6 aṃśas, 126 adhyāyas"},
    "manusmriti": {"unit": "adhyāya", "depth": 1, "expected": 12, "sources": {"dcs"}, "source": "12 adhyāyas"},
    "bhagavad-gita": {"unit": "adhyāya", "depth": 1, "expected": 18, "source": "18 adhyāyas",
                      "verses": 701, "verse_source": "701-verse recension used by this library (ch. 13 has 35)"},
    "yoga-sutra": {"unit": "pāda", "depth": 1, "expected": 4, "source": "4 pādas"},
}


def _unit(ref: str, depth: int) -> str | None:
    parts = [p for p in re.split(r"[.]", ref.split("~")[0]) if p]
    if len(parts) < depth:
        return None
    return ".".join(parts[:depth])


def validate_edition(meta_path: Path) -> dict | None:
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    o = OUTLINES.get(meta.get("work_id"))
    if not o or meta.get("kind") not in ("original", "translation"):
        return None
    if o.get("sources") and meta.get("source_id") not in o["sources"]:
        return None   # a different edition family (e.g. vulgate sectioning) — its own ingester validates it
    data = meta_path.with_name(meta_path.name.replace(".meta.json", ".jsonl.gz"))
    units, n = set(), 0
    with gzip.open(data, "rt", encoding="utf-8") as fh:
        for line in fh:
            p = json.loads(line)
            if p.get("kind") in ("heading", "colophon", "note"):
                continue
            n += 1
            u = _unit(p["ref"], o["depth"])
            if u:
                units.add(u)
    got, exp = len(units), o["expected"]
    if got >= exp:
        comp, note = "complete", f"structure check: {got} {o['unit']}s present; expected {exp} ({o['source']})."
    elif got == 0:
        comp, note = "unknown", f"structure check: references do not follow the {o['unit']} outline; not assessed."
    else:
        comp, note = "partial", (f"structure check: {got} of {exp} {o['unit']}s present ({o['source']}); "
                                 f"{exp - got} missing.")
    if o.get("verses") and comp == "complete" and n < o["verses"]:
        comp, note = "partial", note + f" Only {n} of {o['verses']} verses ({o['verse_source']})."
    meta["completeness"] = comp
    meta["validated"] = comp in ("complete", "partial")
    old = meta.get("validation_notes") or ""
    old = re.sub(r"\s*structure check:.*$", "", old).strip()
    meta["validation_notes"] = (old + " " + note).strip()
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"edition_id": meta["edition_id"], "completeness": comp, "units": got, "expected": exp, "passages": n}


def validate_all(directory: Path | None = None) -> list[dict]:
    out = []
    for mp in sorted((directory or corpus_dir()).glob("*.meta.json")):
        r = validate_edition(mp)
        if r:
            out.append(r)
    return out


if __name__ == "__main__":
    for r in validate_all():
        print(f"{r['edition_id']:45} {r['completeness']:9} {r['units']}/{r['expected']}  ({r['passages']} passages)")
