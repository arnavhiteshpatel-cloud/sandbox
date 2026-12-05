#!/usr/bin/env python3
"""Extract a subagent's hand-back reports (SubagentHandback tool input, else last assistant text) from its transcript.
Usage: extract_handback.py <transcript.output> <dest.md> <title>"""
import json, sys
src, dest, title = sys.argv[1], sys.argv[2], sys.argv[3]
handbacks, texts = [], []
for line in open(src, encoding="utf-8"):
    try:
        o = json.loads(line)
    except Exception:
        continue
    if o.get("type") != "assistant":
        continue
    for b in (o.get("message") or {}).get("content") or []:
        if not isinstance(b, dict):
            continue
        if b.get("type") == "tool_use" and "andback" in str(b.get("name")):
            inp = b.get("input") or {}
            t = inp.get("report") or inp.get("message") or inp.get("text") or json.dumps(inp)
            handbacks.append(t)
        elif b.get("type") == "text" and b.get("text", "").strip():
            texts.append(b["text"])
handbacks = ([h for h in handbacks if len(h) > 400] or handbacks)[-1:]
parts = handbacks or texts[-1:]
with open(dest, "w", encoding="utf-8") as fh:
    fh.write(f"# {title}\n\n> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write\n"
             "> .md files in this environment, so this condensed report is the team's narrative; the full structured record is\n"
             "> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.\n\n")
    for i, p in enumerate(parts, 1):
        if len(parts) > 1:
            fh.write(f"\n---\n\n## Hand-back {i}\n\n")
        fh.write(p.strip() + "\n")
print(dest, len(parts), "parts", sum(len(p) for p in parts), "chars")
