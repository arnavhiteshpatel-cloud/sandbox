#!/usr/bin/env python3
"""Render a research-report spec (dict / JSON) into a professional PDF + companion XLSX.

Spec shape (all keys optional except meta.title and sections):
{
  "meta": {"title", "subtitle", "doc_type", "prepared_for", "prepared_by", "date",
           "banner" (e.g. "SAMPLE — public sources, not a client engagement"),
           "accent": "#1f3a5f", "white_label": false, "confidential": false},
  "summary": {"headline": str, "bullets": [str], "kpis": [{"label","value","note"}]},
  "sections": [{"title": str, "blocks": [block, ...]}],
  "methodology": [str], "limitations": [str],
  "sources": [{"id": "S1", "title", "publisher", "url", "accessed", "note"}]
}
Blocks: {"type": "p", "text"} | {"type": "bullets", "items"} | {"type": "callout", "title", "text"} |
        {"type": "kpis", "items"} | {"type": "table", "columns", "rows", "caption", "source", "align", "sheet", "widths"} |
        {"type": "chart", "svg", "caption", "source"} | {"type": "two_col", "left": [blocks], "right": [blocks]} |
        {"type": "pagebreak"} | {"type": "note", "text"}
Inline text: **bold**, *italic*, citations [S1] or [S1, S4] → linked superscripts.

Usage (python):  from render import render; render(spec, "out/report")  → out/report.pdf, out/report.xlsx, out/report.html
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from datetime import date
from html import escape
from pathlib import Path

import xlsxwriter

CITE = re.compile(r"\[(S\d+(?:\s*,\s*S\d+)*)\]")

CSS = """
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body { font-family: Inter, 'Segoe UI', Arial, sans-serif; color: #191919; font-size: 10pt; line-height: 1.5;
       -webkit-print-color-adjust: exact; print-color-adjust: exact; background: #fff; }
.page { padding: 0; }
h1, h2, h3 { font-weight: 650; letter-spacing: -0.01em; color: #111; }
h2 { font-size: 15pt; margin: 22pt 0 6pt; padding-bottom: 4pt; border-bottom: 1.5pt solid var(--accent); break-after: avoid; }
h2 .num { color: var(--accent); margin-right: 8pt; font-variant-numeric: tabular-nums; }
h3 { font-size: 11.5pt; margin: 14pt 0 4pt; break-after: avoid; }
p { margin: 0 0 7pt; text-align: left; orphans: 3; widows: 3; }
ul { margin: 0 0 8pt 0; padding-left: 15pt; } li { margin: 0 0 3pt; }
sup.cite a { color: var(--accent); text-decoration: none; font-size: 7pt; font-weight: 600; }
a { color: var(--accent); }
.callout { border-left: 3pt solid var(--accent); background: #f4f7fb; padding: 8pt 12pt; margin: 8pt 0 10pt; break-inside: avoid; }
.callout .ct { font-weight: 650; font-size: 9.5pt; text-transform: uppercase; letter-spacing: 0.04em; color: var(--accent); margin-bottom: 3pt; }
.note { font-size: 8.5pt; color: #666; margin: 2pt 0 10pt; }
.kpis { display: flex; gap: 8pt; margin: 8pt 0 12pt; break-inside: avoid; }
.kpi { flex: 1; border: 1px solid rgba(11,11,11,0.10); border-radius: 6pt; padding: 8pt 10pt; }
.kpi .v { font-size: 17pt; font-weight: 650; color: #111; line-height: 1.15; font-variant-numeric: tabular-nums; }
.kpi .l { font-size: 8.5pt; color: #444; margin-top: 2pt; }
.kpi .n { font-size: 7.5pt; color: #777; margin-top: 2pt; }
table { width: 100%; border-collapse: collapse; font-size: 8.6pt; margin: 4pt 0 2pt; break-inside: auto; }
thead th { background: #eef1f5; color: #222; font-weight: 600; text-align: left; padding: 5pt 6pt; border-bottom: 1px solid #c2c2c2; vertical-align: bottom; }
tbody td { padding: 4.5pt 6pt; border-bottom: 1px solid #e7e7e7; vertical-align: top; }
tbody tr { break-inside: avoid; }
td.r, th.r { text-align: right; font-variant-numeric: tabular-nums; }
td.c, th.c { text-align: center; }
.cap { font-size: 8.6pt; color: #333; font-weight: 600; margin: 10pt 0 2pt; break-after: avoid; }
.src { font-size: 7.8pt; color: #666; margin: 3pt 0 12pt; }
figure { margin: 6pt 0 4pt; break-inside: avoid; } figure svg { max-width: 100%; height: auto; }
.two { display: flex; gap: 16pt; } .two > div { flex: 1; min-width: 0; }
.pb { break-after: page; }
.summary { border: 1px solid rgba(11,11,11,0.10); border-radius: 8pt; padding: 12pt 14pt; margin: 4pt 0 12pt; background: #fbfcfe; }
.summary .hl { font-size: 12.5pt; font-weight: 600; line-height: 1.4; margin-bottom: 6pt; color: #111; }
.toc { margin: 6pt 0 14pt; columns: 2; font-size: 9.5pt; } .toc div { margin: 0 0 3pt; } .toc .n { color: var(--accent); font-weight: 600; margin-right: 6pt; }
.sources li { font-size: 8.2pt; margin-bottom: 4pt; word-break: break-word; }
.sources .sid { font-weight: 650; color: var(--accent); margin-right: 4pt; }
.banner { background: #fff6e0; border: 1px solid #f2c867; color: #5a4300; font-size: 8.5pt; padding: 5pt 8pt; border-radius: 4pt; margin: 0 0 10pt; }
/* cover */
.cover { height: 11in; position: relative; overflow: hidden; }
.cover .band { position: absolute; left: 0; top: 0; right: 0; height: 4.6in; background: var(--accent); }
.cover .inner { position: absolute; left: 0.85in; right: 0.85in; top: 1.15in; color: #fff; }
.cover .type { font-size: 10pt; letter-spacing: 0.14em; text-transform: uppercase; opacity: 0.85; }
.cover h1 { color: #fff; font-size: 30pt; line-height: 1.12; margin: 14pt 0 10pt; font-weight: 700; }
.cover .sub { font-size: 13pt; opacity: 0.92; line-height: 1.4; max-width: 6in; }
.cover .meta { position: absolute; left: 0.85in; right: 0.85in; top: 5.2in; font-size: 10pt; color: #333; }
.cover .meta div { margin-bottom: 5pt; } .cover .meta b { display: inline-block; width: 1.35in; color: #666; font-weight: 500; }
.cover .foot { position: absolute; left: 0.85in; right: 0.85in; bottom: 0.8in; font-size: 8pt; color: #777; border-top: 1px solid #ddd; padding-top: 8pt; }
.cover .banner { position: absolute; left: 0.85in; right: 0.85in; top: 7.4in; }
"""


def inline(text: str, src_ids: set) -> str:
    s = escape(text or "")
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<i>\1</i>", s)

    def cite(m):
        ids = [x.strip() for x in m.group(1).split(",")]
        links = ",".join(f'<a href="#{i}">{i[1:]}</a>' for i in ids)
        for i in ids:
            src_ids.add(i)
        return f'<sup class="cite">[{links}]</sup>'
    return CITE.sub(cite, s)


class Ctx:
    def __init__(self):
        self.fig = 0
        self.tab = 0
        self.cited: set = set()


def block_html(b: dict, ctx: Ctx) -> str:
    t = b.get("type")
    if t == "p":
        return f"<p>{inline(b['text'], ctx.cited)}</p>"
    if t == "note":
        return f'<div class="note">{inline(b["text"], ctx.cited)}</div>'
    if t == "h3":
        return f"<h3>{inline(b['text'], ctx.cited)}</h3>"
    if t == "bullets":
        return "<ul>" + "".join(f"<li>{inline(i, ctx.cited)}</li>" for i in b["items"]) + "</ul>"
    if t == "callout":
        return (f'<div class="callout"><div class="ct">{escape(b.get("title", "Key finding"))}</div>'
                f'{inline(b["text"], ctx.cited)}</div>')
    if t == "kpis":
        return '<div class="kpis">' + "".join(
            f'<div class="kpi"><div class="v">{escape(str(k["value"]))}</div><div class="l">{inline(k["label"], ctx.cited)}</div>'
            + (f'<div class="n">{inline(k["note"], ctx.cited)}</div>' if k.get("note") else "") + "</div>"
            for k in b["items"]) + "</div>"
    if t == "table":
        ctx.tab += 1
        al = b.get("align") or ["l"] * len(b["columns"])
        cls = lambda i: {"r": ' class="r"', "c": ' class="c"'}.get(al[i] if i < len(al) else "l", "")
        widths = b.get("widths")
        col = "".join(f'<col style="width:{w}">' for w in widths) if widths else ""
        head = "".join(f"<th{cls(i)}>{escape(str(c))}</th>" for i, c in enumerate(b["columns"]))
        body = "".join("<tr>" + "".join(f"<td{cls(i)}>{inline(str(v) if v is not None and v == v else '—', ctx.cited)}</td>"
                                         for i, v in enumerate(r)) + "</tr>" for r in b["rows"])
        cap = f'<div class="cap">Table {ctx.tab}. {inline(b["caption"], ctx.cited)}</div>' if b.get("caption") else ""
        src = f'<div class="src">Source: {inline(b["source"], ctx.cited)}</div>' if b.get("source") else ""
        return f"{cap}<table><colgroup>{col}</colgroup><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>{src}"
    if t == "chart":
        ctx.fig += 1
        cap = f'<div class="cap">Figure {ctx.fig}. {inline(b["caption"], ctx.cited)}</div>' if b.get("caption") else ""
        src = f'<div class="src">Source: {inline(b["source"], ctx.cited)}</div>' if b.get("source") else ""
        return f"{cap}<figure>{b['svg']}</figure>{src}"
    if t == "two_col":
        return ('<div class="two"><div>' + "".join(block_html(x, ctx) for x in b["left"]) + "</div><div>"
                + "".join(block_html(x, ctx) for x in b["right"]) + "</div></div>")
    if t == "pagebreak":
        return '<div class="pb"></div>'
    raise ValueError(f"unknown block type {t}")


def build_html(spec: dict) -> tuple[str, str, Ctx]:
    m = spec["meta"]
    accent = m.get("accent", "#1f3a5f")
    ctx = Ctx()
    css = CSS.replace("var(--accent)", accent)
    cover_meta = []
    if m.get("prepared_for"):
        cover_meta.append(f"<div><b>Prepared for</b>{escape(m['prepared_for'])}</div>")
    if m.get("prepared_by") and not m.get("white_label"):
        cover_meta.append(f"<div><b>Prepared by</b>{escape(m['prepared_by'])}</div>")
    cover_meta.append(f"<div><b>Date</b>{escape(m.get('date') or date.today().isoformat())}</div>")
    if m.get("scope"):
        cover_meta.append(f"<div><b>Scope</b>{escape(m['scope'])}</div>")
    cover = (f'<div class="cover"><div class="band"></div><div class="inner"><div class="type">{escape(m.get("doc_type", "Research report"))}</div>'
             f'<h1>{escape(m["title"])}</h1><div class="sub">{escape(m.get("subtitle", ""))}</div></div>'
             f'<div class="meta">{"".join(cover_meta)}</div>'
             + (f'<div class="banner">{escape(m["banner"])}</div>' if m.get("banner") else "")
             + f'<div class="foot">{escape(m.get("cover_footer", "Every factual claim is linked to a numbered source listed at the end of this document. Figures are as published on the access date shown."))}</div></div>')

    body = []
    if m.get("banner"):
        body.append(f'<div class="banner">{escape(m["banner"])}</div>')
    sm = spec.get("summary")
    secs = spec["sections"]
    extra = [("Methodology", spec.get("methodology")), ("Limitations", spec.get("limitations"))]
    toc_items = (["Executive summary"] if sm else []) + [s["title"] for s in secs] + [n for n, v in extra if v] + ["Sources"]
    body.append("<h2 style='margin-top:0'>Contents</h2><div class='toc'>" + "".join(
        f"<div><span class='n'>{i}</span>{escape(t)}</div>" for i, t in enumerate(toc_items, 1)) + "</div>")
    n = 0
    if sm:
        n += 1
        body.append(f'<h2><span class="num">{n}</span>Executive summary</h2><div class="summary">'
                    f'<div class="hl">{inline(sm.get("headline", ""), ctx.cited)}</div>'
                    + ("<ul>" + "".join(f"<li>{inline(x, ctx.cited)}</li>" for x in sm.get("bullets", [])) + "</ul>" if sm.get("bullets") else "")
                    + "</div>")
        if sm.get("kpis"):
            body.append(block_html({"type": "kpis", "items": sm["kpis"]}, ctx))
    for s in secs:
        n += 1
        pre = '<div class="pb"></div>' if s.get("new_page") else ""
        body.append(f'{pre}<h2><span class="num">{n}</span>{escape(s["title"])}</h2>' + "".join(block_html(b, ctx) for b in s["blocks"]))
    for name, items in extra:
        if items:
            n += 1
            body.append(f'<h2><span class="num">{n}</span>{name}</h2>' + "".join(f"<p>{inline(x, ctx.cited)}</p>" for x in items))
    n += 1
    srcs = spec.get("sources", [])
    body.append(f'<h2><span class="num">{n}</span>Sources</h2><ol class="sources" style="list-style:none;padding-left:0">' + "".join(
        f'<li id="{escape(s["id"])}"><span class="sid">[{escape(s["id"][1:])}]</span>{escape(s.get("publisher", ""))}'
        f'{" — " if s.get("publisher") else ""}{escape(s.get("title", ""))}. <a href="{escape(s["url"])}">{escape(s["url"])}</a>'
        f'{" (accessed " + escape(s["accessed"]) + ")" if s.get("accessed") else ""}{". " + escape(s["note"]) if s.get("note") else ""}</li>'
        for s in srcs) + "</ol>")
    head = f"<!doctype html><html><head><meta charset='utf-8'><title>{escape(m['title'])}</title><style>{css}</style></head>"
    cover_head = head.replace("<style>", "<style>@page { size: Letter; margin: 0; } ")
    cover_html = cover_head + f"<body>{cover}</body></html>"
    body_html = f"{head}<body><div class='page'>{''.join(body)}</div></body></html>"
    return cover_html, body_html, ctx


PDF_JS = r"""
const {chromium} = require('playwright');
(async () => {
  const [,, coverHtml, bodyHtml, coverPdf, bodyPdf, title] = process.argv;
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + coverHtml, {waitUntil: 'load'});
  await p.pdf({path: coverPdf, format: 'Letter', printBackground: true, margin: {top: '0', bottom: '0', left: '0', right: '0'}});
  await p.goto('file://' + bodyHtml, {waitUntil: 'load'});
  const hdr = `<div style="font-family:Inter,Arial;font-size:7.5pt;color:#888;width:100%;padding:0 0.75in;display:flex;justify-content:space-between"><span>${title}</span><span></span></div>`;
  const ftr = `<div style="font-family:Inter,Arial;font-size:7.5pt;color:#888;width:100%;padding:0 0.75in;display:flex;justify-content:space-between"><span></span><span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>`;
  await p.pdf({path: bodyPdf, format: 'Letter', printBackground: true, displayHeaderFooter: true, headerTemplate: hdr, footerTemplate: ftr,
               margin: {top: '0.75in', bottom: '0.7in', left: '0.75in', right: '0.75in'}});
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
"""


def to_pdf(cover_html: str, body_html: str, out_pdf: Path, title: str) -> None:
    from pypdf import PdfReader, PdfWriter
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "c.html").write_text(cover_html, encoding="utf-8")
        (td / "b.html").write_text(body_html, encoding="utf-8")
        (td / "pdf.js").write_text(PDF_JS)
        safe_title = title.replace("`", "'").replace("$", "")
        subprocess.run(["node", str(td / "pdf.js"), str(td / "c.html"), str(td / "b.html"), str(td / "c.pdf"), str(td / "b.pdf"), safe_title],
                       check=True, cwd="/tmp")
        w = PdfWriter()
        for f in ("c.pdf", "b.pdf"):
            for pg in PdfReader(str(td / f)).pages:
                w.add_page(pg)
        w.add_metadata({"/Title": title})
        with open(out_pdf, "wb") as fh:
            w.write(fh)


def write_xlsx(spec: dict, out: Path) -> None:
    """Companion workbook: every table block with a `sheet` key becomes a sheet; plus Sources + About."""
    wb = xlsxwriter.Workbook(str(out))
    H = wb.add_format({"bold": True, "bg_color": "#1f3a5f", "font_color": "white", "text_wrap": True, "valign": "top", "border": 1})
    W = wb.add_format({"text_wrap": True, "valign": "top"})
    T = wb.add_format({"bold": True, "font_size": 14})
    L = wb.add_format({"font_color": "#0563c1", "underline": 1})
    m = spec["meta"]
    a = wb.add_worksheet("About")
    a.set_column(0, 0, 110)
    rows = [m["title"], m.get("subtitle", ""), f"Date: {m.get('date', '')}"]
    if m.get("banner"):
        rows.append(m["banner"])
    rows += ["", "Sheets: each data table from the report, then Sources. Citations like [S3] refer to the Sources sheet."]
    for i, r in enumerate(rows):
        a.write(i, 0, r, T if i == 0 else W)
    used = set()

    def walk(blocks):
        for b in blocks:
            if b.get("type") == "two_col":
                yield from walk(b["left"]); yield from walk(b["right"])
            elif b.get("type") == "table" and b.get("sheet"):
                yield b

    for s in spec["sections"]:
        for b in walk(s["blocks"]):
            name = re.sub(r"[\[\]:*?/\\]", "", b["sheet"])[:31]
            base, k = name, 2
            while name in used:
                name = f"{base[:28]}_{k}"; k += 1
            used.add(name)
            ws = wb.add_worksheet(name)
            cols = b.get("xlsx_columns") or b["columns"]
            rows_ = b.get("xlsx_rows") or b["rows"]
            ws.write_row(0, 0, cols, H)
            for i, r in enumerate(rows_, 1):
                for j, v in enumerate(r):
                    if isinstance(v, float) and v != v:  # NaN → blank (never "nan" in a client file)
                        ws.write_blank(i, j, None)
                    elif isinstance(v, (int, float)) and not isinstance(v, bool):
                        ws.write_number(i, j, v)
                    else:
                        ws.write(i, j, re.sub(r"\*\*|(?<!\w)\*|\*(?!\w)", "", str(v)) if v is not None else "", W)
            for j, c in enumerate(cols):
                ws.set_column(j, j, max(12, min(48, len(str(c)) + 4)))
            ws.freeze_panes(1, 1)
            if b.get("caption"):
                ws.write(len(rows_) + 2, 0, b["caption"], W)
            if b.get("source"):
                ws.write(len(rows_) + 3, 0, "Source: " + b["source"], W)
    s = wb.add_worksheet("Sources")
    s.write_row(0, 0, ["ID", "Publisher", "Title", "URL", "Accessed", "Note"], H)
    for i, src in enumerate(spec.get("sources", []), 1):
        s.write(i, 0, src["id"]); s.write(i, 1, src.get("publisher", "")); s.write(i, 2, src.get("title", ""), W)
        s.write_url(i, 3, src["url"], L, string=src["url"][:250]); s.write(i, 4, src.get("accessed", "")); s.write(i, 5, src.get("note", ""), W)
    s.set_column(0, 0, 6); s.set_column(1, 1, 22); s.set_column(2, 2, 50); s.set_column(3, 3, 60); s.set_column(4, 4, 12); s.set_column(5, 5, 40)
    wb.close()


def render(spec: dict, out_stem: str | Path) -> dict:
    out_stem = Path(out_stem)
    out_stem.parent.mkdir(parents=True, exist_ok=True)
    cover_html, body_html, ctx = build_html(spec)
    (out_stem.with_suffix(".html")).write_text(body_html, encoding="utf-8")
    to_pdf(cover_html, body_html, out_stem.with_suffix(".pdf"), spec["meta"]["title"])
    write_xlsx(spec, out_stem.with_suffix(".xlsx"))
    src_ids = {s["id"] for s in spec.get("sources", [])}
    report = {"missing_sources": sorted(ctx.cited - src_ids), "uncited_sources": sorted(src_ids - ctx.cited),
              "figures": ctx.fig, "tables": ctx.tab}
    (out_stem.parent / (out_stem.name + ".render.json")).write_text(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    spec = json.loads(Path(sys.argv[1]).read_text())
    print(render(spec, sys.argv[2]))
