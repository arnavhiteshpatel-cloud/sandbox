"""Regenerate corpus/SOURCES.md (licence and attribution of every bundled edition) from the .meta.json files."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "corpus"


def main() -> None:
    rows = [json.loads(m.read_text(encoding="utf-8")) for m in sorted(ROOT.glob("*.meta.json"))]
    cell = lambda s: (s or "").replace("|", "/").replace("\n", " ")
    out = ["# Texts bundled with Ananta", "",
           "These editions ship in this folder because their licences allow redistribution. They are copied into the "
           "app's data",
           "folder on install. Texts that are free to read but not to redistribute (GRETIL, the Digital Corpus of "
           "Sanskrit,",
           "Project Madurai) are not here: the installer downloads them on your own Mac from their publishers "
           "(`ananta fetch-texts`).", "",
           "Each edition's `.meta.json` file holds its full licence, source URLs, completeness and validation notes. "
           "This file",
           "is generated from those files (`tools/corpus_sources.py`); do not edit it by hand.", "",
           f"{len(rows)} editions.", "",
           "| Edition | Language | Kind | Passages | Licence | Attribution |", "|---|---|---|---|---|---|"]
    for d in rows:
        out.append(f"| `{d['edition_id']}` — {cell(d.get('title'))} | {d.get('lang')} | {d.get('kind')} | "
                   f"{(d.get('stats') or {}).get('passages', '')} | {cell(d.get('license'))} | "
                   f"{cell(d.get('attribution'))} |")
    (ROOT / "SOURCES.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{len(rows)} editions")


if __name__ == "__main__":
    main()
