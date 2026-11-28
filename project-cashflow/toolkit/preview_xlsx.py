#!/usr/bin/env python3
"""Render worksheet(s) of an .xlsx to PNG (portfolio images, client previews, QA).

Reads CACHED cell values (what non-Excel viewers show), so it doubles as a QA
check: if a formula cell renders blank or 0 here, the client may see that too.

Usage:
  python3 preview_xlsx.py book.xlsx --sheets Invoices Exceptions --out preview.png [--rows 25] [--title "..."]
"""
from __future__ import annotations

import argparse
import html
import subprocess
from datetime import date, datetime
from pathlib import Path

from openpyxl import load_workbook

CSS = """
body{font-family:Inter,Segoe UI,Arial,sans-serif;margin:0;padding:22px;background:#f4f6f8;color:#1b1f23}
h1{font-size:19px;margin:0 0 4px} .sub{color:#57606a;font-size:12.5px;margin-bottom:14px}
h2{font-size:14px;margin:18px 0 6px;color:#1f4e79}
table{border-collapse:collapse;background:#fff;font-size:12px;box-shadow:0 1px 2px rgba(0,0,0,.08)}
th{background:#1f4e79;color:#fff;text-align:left;padding:6px 8px;font-weight:600;white-space:nowrap}
td{border-top:1px solid #e3e7eb;padding:5px 8px;vertical-align:top;max-width:520px}
td.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.REVIEW{background:#f8d7da;color:#842029;font-weight:600} .OK{background:#d1e7dd;color:#0f5132;font-weight:600}
.CHECK{background:#fff3cd;color:#664d03;font-weight:600} .ERROR{color:#842029;font-weight:600} .INFO{color:#57606a}
.more{color:#57606a;font-size:11.5px;padding:6px 2px}
"""


def fmt(v, numfmt: str = "") -> tuple[str, str]:
    if v is None:
        return "", ""
    if isinstance(v, (datetime, date)):
        return v.strftime("%Y-%m-%d"), ""
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        if "0.00" in (numfmt or "") or (isinstance(v, float) and not v.is_integer()):
            return f"{v:,.2f}", "num"
        return f"{int(v):,}", "num"
    s = str(v)
    return html.escape(s), (s if s in {"OK", "REVIEW", "CHECK", "ERROR", "INFO"} else "")


def sheet_html(ws, max_rows: int, max_cols: int | None) -> str:
    rows = [[(c.value, c.number_format) for c in r] for r in ws.iter_rows()]
    rows = [r for r in rows if any(v not in (None, "") for v, _ in r)]
    if not rows:
        return "<p>(empty)</p>"
    width = max_cols or max(len(r) for r in rows)
    out = ["<table>"]
    for i, r in enumerate(rows[: max_rows + 1]):
        cells = list(r)[:width] + [(None, "")] * (width - len(r))
        tag = "th" if i == 0 else "td"
        out.append("<tr>" + "".join(
            f"<{tag} class='{cls}'>{txt}</{tag}>" for txt, cls in (fmt(v, nf) for v, nf in cells)) + "</tr>")
    out.append("</table>")
    if len(rows) - 1 > max_rows:
        out.append(f"<div class='more'>… {len(rows) - 1 - max_rows} more rows</div>")
    return "".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("xlsx", type=Path)
    ap.add_argument("--sheets", nargs="+", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--rows", type=int, default=25)
    ap.add_argument("--cols", type=int, default=None)
    ap.add_argument("--title", default=None)
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--width", type=int, default=1400)
    ap.add_argument("--scale", type=float, default=2)
    args = ap.parse_args()

    wb = load_workbook(args.xlsx, data_only=True)
    body = [f"<h1>{html.escape(args.title or args.xlsx.name)}</h1><div class='sub'>{html.escape(args.subtitle)}</div>"]
    for name in args.sheets:
        body.append(f"<h2>Sheet: {html.escape(name)}</h2>" + sheet_html(wb[name], args.rows, args.cols))
    page = f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{''.join(body)}</body></html>"

    html_path = args.out.with_suffix(".html")
    html_path.write_text(page, encoding="utf-8")
    # Screenshot with Node Playwright (preinstalled in this environment); keep the HTML too.
    js = (
        "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
        f"const p=await b.newPage({{viewport:{{width:{args.width},height:800}},deviceScaleFactor:{args.scale}}});"
        f"await p.goto('file://{html_path.resolve()}');await p.screenshot({{path:'{args.out.resolve()}',fullPage:true}});"
        "await b.close();})().catch(e=>{console.error(e);process.exit(1)});"
    )
    subprocess.run(["node", "-e", js], check=True)
    print(f"wrote {args.out} (+ {html_path.name})")


if __name__ == "__main__":
    main()
