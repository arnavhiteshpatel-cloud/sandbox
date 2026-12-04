"""Deterministic citation verification and repair.

Runs on every generated reply before it is shown as final:
  1. Citation markers [n] / [Nn] / [Cn] must refer to a provided source; unknown markers are removed.
  2. Every quotation ("…" or “…”) of four or more words must appear verbatim (modulo punctuation/case/whitespace,
     ellipses allowed) in a provided source — preferably the one it cites. Otherwise the quotation marks are
     removed and the span is marked as a paraphrase, so a generated sentence is never presented as scripture.
  3. Scripture references written in prose ("Gita 2.47", "Katha Upanishad 1.2.20") are resolved against the
     corpus. Non-existent references are flagged in the text; existing ones not among the sources are attached as
     extra source cards so the reader can check them.
The report is stored with the message, so failures are auditable.
"""
from __future__ import annotations

import re

from ..textutil import quote_key

_MARK = re.compile(r"\[(N|C)?(\d{1,2})\]")
_QUOTE = re.compile(r"[\"“]([^\"“”]{3,600}?)[\"”]")


def _source_keys(src: dict) -> list[str]:
    keys = [quote_key(src.get("text", ""))]
    for k in ("translit", "original_text", "original_translit"):
        if src.get(k):
            keys.append(quote_key(src[k]))
    return keys


def _matches(quote: str, keys: list[str]) -> bool:
    frags = [quote_key(f) for f in re.split(r"\s*(?:\.\.\.|…)\s*", quote) if f.strip()]
    frags = [f for f in frags if len(f) >= 6]
    if not frags:
        return True
    return all(any(f in k for k in keys) for f in frags)


def verify(text: str, sources: list[dict], notes: dict[str, dict], lib=None) -> tuple[str, dict]:
    """sources: list in marker order ([1] = sources[0]); notes: {'N1': {...}, 'C1': {...}}."""
    report = {"markers_removed": [], "quotes_checked": 0, "quotes_unverified": [], "refs_checked": 0,
              "refs_not_found": [], "refs_attached": [], "used": []}
    n_src = len(sources)

    # 1. markers
    def fix_marker(m):
        prefix, num = m.group(1), int(m.group(2))
        tag = f"{prefix or ''}{num}"
        if prefix is None and 1 <= num <= n_src:
            report["used"].append(tag)
            return m.group(0)
        if prefix and tag in notes:
            report["used"].append(tag)
            return m.group(0)
        report["markers_removed"].append(tag)
        return ""
    text = _MARK.sub(fix_marker, text)

    # 2. quotations
    all_keys = [k for s in sources for k in _source_keys(s)]
    out, last = [], 0
    for m in _QUOTE.finditer(text):
        q = m.group(1)
        if len(re.findall(r"\w+", q)) < 4:
            continue
        report["quotes_checked"] += 1
        after = text[m.end():m.end() + 12]
        cited = _MARK.search(after)
        keys = all_keys
        if cited and cited.group(1) is None:
            idx = int(cited.group(2)) - 1
            if 0 <= idx < n_src:
                keys = _source_keys(sources[idx]) + all_keys
        if _matches(q, keys):
            continue
        report["quotes_unverified"].append(q)
        out.append(text[last:m.start()])
        out.append(q.strip() + " (paraphrase)")
        last = m.end()
    out.append(text[last:])
    text = "".join(out)

    # 3. prose references
    if lib is not None:
        cited_refs = {(s.get("work_id"), s.get("ref")) for s in sources}
        shift = 0
        for r in lib.find_references(text):
            report["refs_checked"] += 1
            if not r["in_corpus"]:
                continue  # a work we do not hold: cannot verify either way; left as is
            if not r["exists"]:
                report["refs_not_found"].append(r["text"])
                a, b = r["span"]
                insert = " (this reference could not be verified in the library)"
                text = text[:b + shift] + insert + text[b + shift:]
                shift += len(insert)
            elif (r["work_id"], r["ref"]) not in cited_refs and r["passages"]:
                report["refs_attached"].append({"text": r["text"], "pid": r["passages"][0]["pid"]})
    text = re.sub(r"[ \t]+([.,;:])", r"\1", text)
    text = re.sub(r"  +", " ", text)
    return text.strip(), report
