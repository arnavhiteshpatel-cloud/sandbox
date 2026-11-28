#!/usr/bin/env python3
"""Automated quality control for research deliverables (spec JSON + PDF + XLSX).

  python3 qc.py all  <deliverable_stem> [--spec spec.json] [--forbid "Client X,Secret Co"] [--no-net]
  python3 qc.py lint <file...>          # generic-AI language + unsupported superlatives
  python3 qc.py sources <spec.json>     # URL reachability + optional quote presence
  python3 qc.py xlsx <book.xlsx>        # formula errors / missing cached values
  python3 qc.py pdf  <report.pdf>       # placeholders, leaks, page count

Writes <stem>.QC_REPORT.md. Automated checks catch mechanical problems; they do NOT
establish factual accuracy. A human must still do the review gates in QC_CHECKLIST.md.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"

GENERIC = [
    r"\bdelve\b", r"\btapestry\b", r"in today'?s (fast-paced|ever-changing|rapidly evolving|digital)", r"\bever-evolving\b",
    r"\bgame[- ]changer\b", r"\bunlock(s|ing)? (the )?(full )?potential\b", r"\bseamless(ly)?\b", r"\bcutting[- ]edge\b",
    r"\brobust\b", r"\bleverag(e|es|ing) (our|your|their|the power|ai|data|synerg)", r"\bsynerg", r"\bholistic\b", r"\bparadigm\b", r"\bit'?s (important|worth) (to note|noting)\b",
    r"\bin conclusion\b", r"\bin summary\b", r"\bnavigat(e|ing) the (complex|landscape)", r"\blandscape is (evolving|changing)\b",
    r"\belevate\b", r"\bempower", r"\bstreamline", r"\bharness(ing)? the power\b", r"\bbest[- ]in[- ]class\b", r"\bworld[- ]class\b",
    r"\bstate[- ]of[- ]the[- ]art\b", r"\brevolutioni[sz]", r"\bmyriad\b", r"\bplethora\b", r"\bcrucial\b", r"\bpivotal\b",
    r"\bvibrant\b", r"\bfostering\b", r"\bembark\b", r"\bnot only .{3,60} but also\b", r"\bas an ai\b", r"\bI hope this helps\b",
]
SUPERLATIVE = [r"\b(the )?(best|leading|largest|fastest|cheapest|most popular|number one|#1|market leader)\b"]
PLACEHOLDER = [r"\bTODO\b", r"\bTBD\b", r"lorem ipsum", r"\[S\d+\]", r"\bNone\b", r"\bnan\b", r"\{\{|\}\}", r"\bXX+\b", r"\[(NAME|CLIENT|DATE)\]"]
NUM = re.compile(r"(\$\s?\d[\d,.]*\s?(k|m|bn|million|billion)?|\d[\d,.]*\s?%|\b\d{1,3}(,\d{3})+\b|\b\d+(\.\d+)?\s?(x|times)\b)", re.I)
CITE = re.compile(r"\[S\d+(?:\s*,\s*S\d+)*\]")


def iter_text_blocks(spec: dict):
    """Yield (location, text) for every prose string in a report spec."""
    sm = spec.get("summary") or {}
    if sm.get("headline"):
        yield "summary.headline", sm["headline"]
    for i, b in enumerate(sm.get("bullets", [])):
        yield f"summary.bullet{i+1}", b

    def walk(blocks, loc):
        for j, b in enumerate(blocks):
            t = b.get("type")
            here = f"{loc}.b{j+1}:{t}"
            if t in ("p", "note", "callout", "h3"):
                yield here, b.get("text", "")
            elif t == "bullets":
                for k, it in enumerate(b["items"]):
                    yield f"{here}.{k+1}", it
            elif t == "two_col":
                yield from walk(b["left"], here + ".L")
                yield from walk(b["right"], here + ".R")
            elif t == "kpis":
                for k, it in enumerate(b["items"]):
                    yield f"{here}.{k+1}", f"{it.get('value','')} {it.get('label','')} {it.get('note','') or ''}"
    for i, s in enumerate(spec.get("sections", [])):
        yield from walk(s["blocks"], f"s{i+1} '{s['title'][:30]}'")


def lint_text(text: str) -> list[tuple[str, str]]:
    out = []
    for pat in GENERIC:
        for m in re.finditer(pat, text, re.I):
            out.append(("generic-language", m.group(0)))
    for pat in SUPERLATIVE:
        for m in re.finditer(pat, text, re.I):
            ctx = text[max(0, m.start() - 40): m.end() + 60]
            if not CITE.search(ctx):
                out.append(("superlative-without-citation", m.group(0)))
    for sent in re.split(r"(?<=[.!?])\s+", text):
        if len(sent.split()) > 42:
            out.append(("long-sentence", f"{len(sent.split())} words: {sent[:60]}…"))
    return out


def check_spec(spec: dict) -> dict:
    """meta.model_outputs = true marks a model memo: numbers come from the companion workbook, so
    number-without-citation is reported as INFO (still listed) rather than a warning."""
    issues = []
    model_memo = bool((spec.get("meta") or {}).get("model_outputs"))
    for loc, text in iter_text_blocks(spec):
        for kind, s in lint_text(text):
            issues.append((loc, kind, s))
        if loc.endswith(":callout") or ":p" in loc or "summary" in loc or ".b" in loc:
            for sent in re.split(r"(?<=[.!?])\s+", text):
                if NUM.search(sent) and not CITE.search(sent) and not re.search(r"\b(see|Table|Figure|sample|synthetic|illustrative|assum)", sent, re.I):
                    issues.append((loc, "info-model-output-number" if model_memo else "number-without-citation", sent[:110]))
    src_ids = {s["id"] for s in spec.get("sources", [])}
    cited = set()
    for _, text in iter_text_blocks(spec):
        for m in CITE.finditer(text):
            cited.update(x.strip() for x in m.group(0)[1:-1].split(","))
    for s in spec.get("sections", []):
        for b in s["blocks"]:
            for k in ("source", "caption"):
                for m in CITE.finditer(str(b.get(k, ""))):
                    cited.update(x.strip() for x in m.group(0)[1:-1].split(","))
            if b.get("type") == "table":
                for r in b["rows"]:
                    for v in r:
                        for m in CITE.finditer(str(v)):
                            cited.update(x.strip() for x in m.group(0)[1:-1].split(","))
    return {"issues": issues, "missing_sources": sorted(cited - src_ids), "uncited_sources": sorted(src_ids - cited)}


def fetch(url: str, timeout=25) -> tuple[int | None, str]:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(3_000_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:  # noqa: BLE001
        return None, str(e)[:120]


def norm(s: str) -> str:
    s = re.sub(r"<[^>]+>", " ", s)
    s = s.replace("&amp;", "&").replace("&#39;", "'").replace("&quot;", '"').replace("&nbsp;", " ").replace("’", "'")
    return re.sub(r"\s+", " ", s).lower()


def check_sources(spec: dict, net=True) -> list[dict]:
    rows = []
    for s in spec.get("sources", []):
        row = {"id": s["id"], "url": s["url"], "status": None, "quote_found": None, "verdict": ""}
        if not re.match(r"^https?://[^\s/$.?#].[^\s]*$", s["url"]):
            row["verdict"] = "MALFORMED URL"
            rows.append(row); continue
        if not net:
            row["verdict"] = "not checked (--no-net)"; rows.append(row); continue
        code, body = fetch(s["url"])
        row["status"] = code
        if code and 200 <= code < 400:
            q = s.get("quote")
            if q:
                row["quote_found"] = norm(q)[:80] in norm(body)
                row["verdict"] = "OK" if row["quote_found"] else "REACHABLE, QUOTE NOT FOUND (JS-rendered page or changed text) — manual check"
            else:
                row["verdict"] = "OK (reachable)"
        elif code in (401, 403, 429):
            row["verdict"] = "BLOCKS AUTOMATED CHECK — open manually"
        elif code == 404:
            row["verdict"] = "NOT FOUND — fix or remove"
        else:
            row["verdict"] = f"UNREACHABLE ({code or body}) — manual check"
        rows.append(row)
    return rows


def check_xlsx(path: Path) -> list[str]:
    from openpyxl import load_workbook
    out = []
    wbf = load_workbook(path, data_only=False)
    wbv = load_workbook(path, data_only=True)
    nform = nmissing = 0
    for ws in wbf.worksheets:
        wv = wbv[ws.title]
        if ws.sheet_state != "visible":
            out.append(f"hidden sheet: {ws.title}")
        for row in ws.iter_rows():
            for c in row:
                v = c.value
                if isinstance(v, str) and v.startswith("="):
                    nform += 1
                    cv = wv[c.coordinate].value
                    if cv is None:
                        nmissing += 1
                    elif isinstance(cv, str) and cv.startswith("#"):
                        out.append(f"{ws.title}!{c.coordinate}: formula error {cv}")
                    if "[" in v and ".xls" in v:
                        out.append(f"{ws.title}!{c.coordinate}: external link")
                elif isinstance(v, str) and re.match(r"^#(REF!|VALUE!|DIV/0!|NAME\?|N/A|NUM!|NULL!)", v):
                    out.append(f"{ws.title}!{c.coordinate}: error literal {v}")
    if nmissing:
        out.append(f"{nmissing} of {nform} formulas have no cached value — non-Excel viewers will show blanks/0 (recalculate before delivery)")
    out.insert(0, f"{nform} formulas scanned")
    return out


def check_pdf(path: Path, forbid: list[str]) -> list[str]:
    from pypdf import PdfReader
    r = PdfReader(str(path))
    text = "\n".join((p.extract_text() or "") for p in r.pages)
    out = [f"{len(r.pages)} pages, {len(text.split())} words"]
    for pat in PLACEHOLDER:
        if pat == r"\[S\d+\]":
            continue  # rendered citations appear as [n]
        for m in re.finditer(pat, text):
            out.append(f"placeholder/leftover: '{m.group(0)}' near '{text[max(0, m.start()-30): m.end()+30]!r}'")
    for term in forbid:
        if term and term.lower() in text.lower():
            out.append(f"CONFIDENTIALITY: forbidden term present: {term}")
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["all", "lint", "sources", "xlsx", "pdf"])
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--spec")
    ap.add_argument("--forbid", default="")
    ap.add_argument("--no-net", action="store_true")
    a = ap.parse_args()
    forbid = [x.strip() for x in a.forbid.split(",") if x.strip()]

    if a.cmd == "lint":
        for p in a.paths:
            t = Path(p).read_text(errors="replace")
            for kind, s in lint_text(t):
                print(f"{p}: {kind}: {s}")
        return
    if a.cmd == "sources":
        for row in check_sources(json.loads(Path(a.paths[0]).read_text()), not a.no_net):
            print(f"{row['id']:>4} {str(row['status']):>4} {row['verdict']}  {row['url']}")
        return
    if a.cmd == "xlsx":
        print("\n".join(check_xlsx(Path(a.paths[0]))))
        return
    if a.cmd == "pdf":
        print("\n".join(check_pdf(Path(a.paths[0]), forbid)))
        return

    stem = Path(a.paths[0])
    spec = json.loads(Path(a.spec).read_text()) if a.spec else None
    lines = [f"# QC report — {stem.name}", "", "Automated checks only. They catch mechanical problems, not factual errors; complete the human gates in QUALITY_CONTROL/QC_CHECKLIST.md.", ""]
    blockers = 0
    if spec:
        res = check_spec(spec)
        lines += ["## Spec: citations and language", f"- Missing source IDs (cited but not listed): {res['missing_sources'] or 'none'}",
                  f"- Listed but never cited: {res['uncited_sources'] or 'none'}"]
        blockers += len(res["missing_sources"])
        by = {}
        for loc, kind, s in res["issues"]:
            by.setdefault(kind, []).append((loc, s))
        for kind, items in by.items():
            lines.append(f"- **{kind}**: {len(items)}")
            for loc, s in items[:25]:
                lines.append(f"  - {loc}: {s}")
        lines.append("")
        rows = check_sources(spec, not a.no_net)
        lines += ["## Sources", "| ID | HTTP | Verdict | URL |", "|---|---|---|---|"]
        for r in rows:
            lines.append(f"| {r['id']} | {r['status']} | {r['verdict']} | {r['url']} |")
            if r["verdict"].startswith(("NOT FOUND", "MALFORMED")):
                blockers += 1
        lines.append("")
    pdf = stem.with_suffix(".pdf")
    if pdf.exists():
        res = check_pdf(pdf, forbid)
        lines += ["## PDF", *[f"- {x}" for x in res], ""]
        blockers += sum(1 for x in res if x.startswith(("placeholder", "CONFIDENTIALITY")))
    xl = stem.with_suffix(".xlsx")
    if xl.exists():
        res = check_xlsx(xl)
        lines += ["## Workbook", *[f"- {x}" for x in res], ""]
        blockers += sum(1 for x in res if "error" in x or "no cached value" in x)
    lines.insert(2, f"**Automated blockers: {blockers}** (must be 0 before delivery)\n")
    out = stem.parent / (stem.name + ".QC_REPORT.md")
    out.write_text("\n".join(lines))
    print(f"QC → {out} | blockers: {blockers}")


if __name__ == "__main__":
    main()
