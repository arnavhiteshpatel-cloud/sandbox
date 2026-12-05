"""Build tiny synthetic Internet Archive `_djvu.xml` documents for the scan-ingester tests (no network).

Body type: word height 30, line pitch 45. Foot-note type: word height 24, line pitch 34 (SBE notes are set at
about 80% of the body size; the classifier only uses the ratio).
"""
from __future__ import annotations

BODY_PITCH, BODY_H = 45.0, 30.0


def make_djvu(pages: list[list[tuple[str, list[str]]]]) -> str:
    """pages: [[(kind, [line, ...]), ...], ...] with kind 'body' or 'note' → djvu XML text."""
    out = ['<?xml version="1.0" encoding="UTF-8"?>', "<DjVuXML><BODY>"]
    for pg in pages:
        out.append('<OBJECT data="x" type="image/x.djvu" height="3000" width="2000">')
        y = 100
        for kind, lines in pg:
            h, pitch = (30, 45) if kind == "body" else (24, 34)
            out.append("<PARAGRAPH>")
            for ln in lines:
                x = 100
                out.append("<LINE>")
                for w in ln.split():
                    w2 = w.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                    out.append(f'<WORD coords="{x},{y + h},{x + 15 * len(w)},{y}" x-confidence="80">{w2}</WORD>')
                    x += 15 * len(w) + 12
                out.append("</LINE>")
                y += pitch
            out.append("</PARAGRAPH>")
            y += 20
        out.append("</OBJECT>")
    out.append("</BODY></DjVuXML>")
    return "\n".join(out)
