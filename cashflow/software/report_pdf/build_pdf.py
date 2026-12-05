"""Build one PDF of all Operation Cashflow results from the markdown deliverables.

Usage:  python3 build_pdf.py [OUT.pdf]
Needs:  markdown-it-py (pip install markdown-it-py) and Playwright with Chromium (for HTML -> PDF).
This is a one-off publishing helper, not part of the tools that run on the Mac.
"""
import html
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "deliverables"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else D / "Operation_Cashflow_Results.pdf"

SECTIONS = [  # (file, short title, css class)
    ("01_executive_decision_report.md", "Executive decision report", ""),
    ("13_final_decision.md", "Final decision", ""),
    ("04_ranked_comparison.md", "Ranked comparison", ""),
    ("06_financial_models.md", "Financial models", ""),
    ("07_customer_acquisition_plans.md", "Customer acquisition plans", ""),
    ("10_first_30_days.md", "The first 30 days", ""),
    ("05_red_team_reports.md", "Red-team reports", "dense wide"),
    ("03_research_findings.md", "Research findings", ""),
    ("08_software.md", "Software", ""),
    ("09_install_and_deploy.md", "Install and deploy guide", ""),
    ("11_maintenance_without_claude.md", "Running it without Claude", ""),
    ("12_rejected_opportunities.md", "Appendix: rejected opportunities", "dense"),
]

md = MarkdownIt("commonmark").enable("table").enable("strikethrough")


def section(i, fname, title, cls):
    text = (D / fname).read_text(encoding="utf-8")
    text = re.sub(r"\A#\s+[^\n]*\n", "", text)               # the file's own "# NN: title" line
    body = md.render(text)
    # keep opportunity IDs such as N-01, W3b-05 or K-01 on one line in narrow table columns
    body = re.sub(r"(?<![\w/.-])((?:[A-O]|W\d[ab]?|C2|RT\d)-\d{2,3}(?:/[A-Z]-?\d{2})?)(?![\w-])",
                  r'<span class=id>\1</span>', body)
    body = re.sub(r"<h([1-5])>", lambda m: f"<h{min(int(m.group(1)) + 1, 6)}>", body)
    body = re.sub(r"</h([1-5])>", lambda m: f"</h{min(int(m.group(1)) + 1, 6)}>", body)
    return (f'<section class="doc {cls}" id="s{i}"><h1><span class=num>{i}</span>{html.escape(title)}'
            f'<span class=src>{html.escape(fname)}</span></h1>{body}</section>')


CSS = """
@page { size: Letter; margin: 0.65in 0.6in 0.7in 0.6in; }
* { box-sizing: border-box; }
body { font-family: "Helvetica Neue", Helvetica, Arial, "DejaVu Sans", sans-serif; font-size: 9.6pt; line-height: 1.42;
       color: #1d2433; margin: 0; }
h1 { font-size: 19pt; margin: 0 0 14pt; padding-bottom: 6pt; border-bottom: 2px solid #1d4e89; color: #12305a; }
h1 .num { display: inline-block; min-width: 24pt; color: #1d4e89; }
h1 .src { float: right; font-size: 8pt; font-weight: normal; color: #7a8499; margin-top: 10pt; }
h2 { font-size: 13pt; margin: 16pt 0 6pt; color: #12305a; }
h3 { font-size: 11pt; margin: 12pt 0 4pt; color: #12305a; }
h4, h5, h6 { font-size: 10pt; margin: 10pt 0 4pt; }
h2, h3, h4 { break-after: avoid; }
p { margin: 0 0 6pt; }
ul, ol { margin: 0 0 6pt; padding-left: 16pt; }
li { margin: 1pt 0; }
code { font-family: Menlo, "DejaVu Sans Mono", monospace; font-size: 8.4pt; background: #eef1f6; padding: 0 2pt;
       border-radius: 2pt; overflow-wrap: anywhere; }
pre { background: #eef1f6; padding: 6pt 8pt; border-radius: 3pt; white-space: pre-wrap; font-size: 8.2pt; }
pre code { background: none; padding: 0; }
table { border-collapse: collapse; width: 100%; margin: 4pt 0 10pt; font-size: 8.3pt; line-height: 1.3; }
th { background: #e3e9f2; color: #12305a; text-align: left; font-weight: 600; }
th, td { border: 0.6pt solid #c5cedb; padding: 3pt 4pt; vertical-align: top; overflow-wrap: break-word;
         word-break: normal; hyphens: manual; }
td code { overflow-wrap: anywhere; }
tr { break-inside: avoid; }
tbody tr:nth-child(even) td { background: #f7f9fc; }
section.doc { break-before: page; }
@page wide { size: Letter landscape; margin: 0.55in 0.55in 0.65in 0.55in; }
section.wide { page: wide; }
section.dense table { font-size: 7.2pt; }
section.dense th, section.dense td { padding: 2pt 3pt; }
strong { color: #0f1b2e; }
.id { white-space: nowrap; }
hr { border: none; border-top: 0.6pt solid #c5cedb; margin: 10pt 0; }

.cover { height: 9.4in; display: flex; flex-direction: column; }
.cover .kicker { font-size: 10pt; letter-spacing: 2pt; text-transform: uppercase; color: #1d4e89; margin-top: 0.6in; }
.cover .title { font-size: 30pt; font-weight: 700; color: #12305a; margin: 6pt 0 4pt; line-height: 1.1; }
.cover .sub { font-size: 13pt; color: #475069; margin-bottom: 22pt; }
.cover .answer { border-left: 4pt solid #1d4e89; background: #f1f5fb; padding: 12pt 14pt; font-size: 10.5pt; }
.cover .answer p { margin: 0 0 6pt; }
.cover table { font-size: 9pt; margin-top: 14pt; }
.cover .meta { margin-top: auto; font-size: 8.5pt; color: #6b7487; border-top: 0.6pt solid #c5cedb; padding-top: 8pt; }
.toc { break-before: page; }
.toc h1 { border-bottom: 2px solid #1d4e89; }
.toc ol { list-style: none; padding: 0; font-size: 11pt; }
.toc li { display: flex; padding: 5pt 0; border-bottom: 0.5pt dotted #c5cedb; }
.toc li .n { width: 28pt; color: #1d4e89; font-weight: 700; }
.toc li .t { flex: 1; }
.toc li .pg { width: 30pt; text-align: right; font-weight: 600; }
.toc li .f { color: #7a8499; font-size: 8.5pt; font-family: Menlo, "DejaVu Sans Mono", monospace; }
.toc .note { margin-top: 16pt; font-size: 9pt; color: #475069; }
"""

COVER = """
<div class=cover>
  <div class=kicker>Operation Cashflow · results</div>
  <div class=title>Finding $250 a month of net profit</div>
  <div class=sub>Research, red-team review, financial models, software and a 30-day plan</div>
  <div class=answer>
    <p><b>Bottom line.</b> No lead earned a BUILD AND LAUNCH verdict: nothing found is a hands-off system that reliably
    nets $250 a month. The best plan anyone near a plasma centre can start this week is <b>plasma donation plus paid
    user-research studies</b>: $0 up front, about 4.5 hours a week, and about a 46% chance of at least $250 a month after a
    25% tax set-aside at 12 months.</p>
    <p><b>A spare room changes the answer.</b> If you may rent one, a lodger alone has about a 73% chance for about half an
    hour a week, and about 81–86% combined with plasma. It needs your insurer's written OK and a check of your state's
    tenant rules.</p>
    <p>All probabilities are ESTIMATES from red-team inputs, propagated by a Monte Carlo model.</p>
  </div>
  <table>
    <tr><th>Your situation</th><th>Plan</th><th>Hours/week</th><th>Up-front cash</th><th>Chance of ≥$250/month after tax, 12 months</th></tr>
    <tr><td>Plasma centre within ~20 min, plus a rentable spare room</td><td>Plasma + lodger (+ user research)</td><td>4–5</td><td>~$300</td><td>0.81–0.86</td></tr>
    <tr><td>Centre nearby, no room</td><td>Plasma + user research</td><td>4.5</td><td>$0</td><td>0.46</td></tr>
    <tr><td>No centre, rentable room</td><td>Lodger + user research</td><td>1.5</td><td>~$300</td><td>0.74</td></tr>
    <tr><td>Neither</td><td>Free tests only</td><td>2–5</td><td>$0</td><td>about 0.26 at best</td></tr>
  </table>
  <div class=meta>Prepared 2026-12-05. 382 opportunities from 15 research teams and three follow-up waves; 29 leads reviewed
  by five red teams; two independent software audits. Nothing outward-facing has been done: no accounts, messages,
  listings, spending or trades. The master opportunity database (deliverable 02) is a separate SQLite / CSV / XLSX file in
  <code>cashflow/deliverables/02_master_opportunity_database/</code>.</div>
</div>
"""


def start_pages(pdf):
    """Page where each section starts, found by its title line (needs pypdf; empty if unavailable)."""
    try:
        from pypdf import PdfReader
    except ImportError:
        return {}
    found = {}
    for n, page in enumerate(PdfReader(str(pdf)).pages, 1):
        first = (page.extract_text() or "").lstrip().split("\n")[0]
        for i, (fname, t, _) in enumerate(SECTIONS, 1):
            if i not in found and (f"{fname}{i}{t}".replace(" ", "") in first.replace(" ", "")):
                found[i] = n
    return found


def build(pages=None):
    pages = pages or {}
    toc = "".join(f'<li><span class=n>{i}</span><span class=t>{html.escape(t)}</span><span class=f>{html.escape(f)}</span>'
                  f'<span class=pg>{pages.get(i, "")}</span></li>'
                  for i, (f, t, _) in enumerate(SECTIONS, 1))
    toc_html = (f'<div class=toc><h1>Contents</h1><ol>{toc}</ol><p class=note>Labels used throughout: VERIFIED (checked on '
                f'primary data), OBSERVED (seen on the payer\'s own page), THIRD-PARTY (news or review site), ESTIMATED '
                f'(subjective), UNKNOWN. Money figures are net profit, after fees, shipping, sales tax on purchases and expected '
                f'losses, and before income tax unless they say "after tax".</p></div>')
    body = "".join(section(i, f, t, c) for i, (f, t, c) in enumerate(SECTIONS, 1))
    doc = (f"<!doctype html><html lang=en><meta charset=utf-8><title>Operation Cashflow: results</title>"
           f"<style>{CSS}</style><body>{COVER}{toc_html}{body}</body></html>")
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "results.html"
        src.write_text(doc, encoding="utf-8")
        js = f"""
const {{ chromium }} = require('playwright');
(async () => {{
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://{src}');
  await p.pdf({{ path: {str(OUT)!r}, format: 'Letter', printBackground: true, preferCSSPageSize: true,
    displayHeaderFooter: true,
    headerTemplate: '<span></span>',
    footerTemplate: '<div style="font-size:7.5pt;color:#7a8499;width:100%;padding:0 0.6in;display:flex;justify-content:space-between;font-family:Helvetica,Arial,sans-serif"><span>Operation Cashflow · results · 2026-12-05</span><span>Page <span class=pageNumber></span> of <span class=totalPages></span></span></div>' }});
  await b.close();
}})();"""
        subprocess.run(["node", "-e", js], check=True)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    build()
    found = start_pages(OUT)
    if found:
        build(found)        # second pass puts page numbers in the contents (the contents stay one page)
