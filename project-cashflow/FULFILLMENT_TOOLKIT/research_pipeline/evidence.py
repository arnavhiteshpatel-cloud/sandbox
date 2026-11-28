"""Evidence log helpers: evidence.jsonl → numbered report sources + citation lookup.

evidence.jsonl line: {"id": "E1", "claim": "...", "value": "...", "url": "...", "quote": "...",
                      "publisher": "...", "title": "...", "accessed": "YYYY-MM-DD",
                      "source_type": "primary|secondary|review|data", "confidence": "high|medium|low"}
Several evidence lines may share one URL; they collapse into one numbered source.
"""
from __future__ import annotations

import json
from pathlib import Path


def load_evidence(path: Path) -> list[dict]:
    rows = []
    for line in Path(path).read_text().splitlines():
        if line.strip():
            rows.append(json.loads(line))
    ids = [r["id"] for r in rows]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        raise ValueError(f"duplicate evidence ids: {sorted(dup)}")
    for r in rows:
        missing = [k for k in ("id", "claim", "url", "accessed") if not r.get(k)]
        if missing:
            raise ValueError(f"evidence {r.get('id')} missing {missing}")
    return rows


def sources_from_evidence(ev: list[dict]):
    by_url: dict[str, str] = {}
    sources = []
    for r in ev:
        if r["url"] not in by_url:
            sid = f"S{len(sources) + 1}"
            by_url[r["url"]] = sid
            sources.append({"id": sid, "publisher": r.get("publisher", ""), "title": r.get("title", r["claim"][:80]),
                            "url": r["url"], "accessed": r["accessed"], "quote": r.get("quote", "")[:200]})
    e2s = {r["id"]: by_url[r["url"]] for r in ev}

    def cite(*eids: str) -> str:
        sids = sorted({e2s[e] for e in eids}, key=lambda s: int(s[1:]))
        return "[" + ", ".join(sids) + "]"
    return sources, cite
