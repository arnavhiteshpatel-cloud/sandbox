#!/usr/bin/env python3
"""Compile every Project Atlas output into one PDF.

Markdown -> HTML (markdown-it via node) -> per-document PDF (Chromium via playwright)
-> merge with pypdf, stamp global page numbers, prepend TOC, add bookmarks.
"""
import csv, glob, html, io, json, os, subprocess, sys, datetime
import openpyxl
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
D = f"{ROOT}/deliverables"
B = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("ATLAS_PDF_WORK", f"{B}/work")
RECALC = os.environ.get("ATLAS_RECALC_DIR", f"{B}/recalc")  # LibreOffice-recalculated copies of deliverables/08 *.xlsx (cached values)
OUT = f"{D}/Atlas60M_Complete_Report.pdf"
os.makedirs(WORK, exist_ok=True)
for f in glob.glob(f"{WORK}/*.pdf"):
    os.remove(f)

esc = lambda s: html.escape("" if s is None else str(s))


def read(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


def fmt(v, money=False):
    if v is None or v == "":
        return ""
    if isinstance(v, str):
        try:
            v = float(v) if any(c in v for c in ".eE") else int(v)
        except ValueError:
            return v
    if isinstance(v, bool):
        return str(v)
    if isinstance(v, int):
        return f"{v:,}"
    if isinstance(v, float):
        if abs(v) >= 100:
            return f"{v:,.0f}"
        if abs(v) >= 1:
            return f"{v:,.2f}".rstrip("0").rstrip(".")
        return f"{v:.3f}".rstrip("0").rstrip(".") if v else "0"
    return str(v)


def table_html(header, rows, dense=False, maxlen=None):
    h = [f'<table class="{"dense" if dense else ""}"><thead><tr>']
    h += [f"<th>{esc(c)}</th>" for c in header]
    h.append("</tr></thead><tbody>")
    for r in rows:
        h.append("<tr>")
        for c in r:
            s = fmt(c)
            if maxlen and isinstance(s, str) and len(s) > maxlen:
                s = s[: maxlen - 1] + "…"
            if isinstance(s, str) and s.startswith(("http://", "https://")) and " " not in s:
                h.append(f'<td><a href="{esc(s)}">{esc(s)}</a></td>')
            else:
                h.append(f"<td>{esc(s)}</td>")
        h.append("</tr>")
    h.append("</tbody></table>")
    return "".join(h)


def csv_rows(p):
    with open(p, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


# ---------------------------------------------------------------- documents
# Each doc: key, title, part, and either md (markdown text) or html (prebuilt) or both (md then html)
docs = []
parts = []


def part(title, blurb):
    parts.append(title)
    key = f"p{len(parts):02d}"
    docs.append(dict(key=key, title=title, part=title, is_part=True,
                     html=f'<div class="part-page"><div class="partlabel">Part {len(parts)}</div>'
                          f"<h1>{esc(title)}</h1><p>{blurb}</p></div>"))


def short(t, n=95):
    t = t.strip()
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(" ,;:-(") + " …"


def add(title, md=None, html_=None, note=None):
    title = short(title)
    key = f"d{len(docs):03d}"
    docs.append(dict(key=key, title=title, part=parts[-1], md=md, html=html_, note=note))


# Part 1: deliverables
part("Deliverables 00–15",
     "The sixteen numbered deliverables, in order. Spreadsheets are shown as tables; the formula-live "
     "workbooks themselves remain in <code>deliverables/</code>.")
add("00 — Read me", read(f"{D}/00_READ_ME/00_READ_ME.md"))
add("01 — Executive decision report", read(f"{D}/01_EXECUTIVE_DECISION_REPORT/01_EXECUTIVE_DECISION_REPORT.md"))

# 02 master DB (condensed)
rows = csv_rows(f"{D}/02_MASTER_OPPORTUNITY_DATABASE/Atlas60M_Master_Opportunity_Database.csv")
cols = ["id", "name", "final_stage", "stage_reason", "CAP_author", "ENT_author", "CAP_blind", "ENT_blind",
        "y3_owner_income_base_author", "startup_capital_usd", "evidence_grade"]
hdr = ["ID", "Name", "Final stage", "Stage reason", "CAP auth", "ENT auth", "CAP blind", "ENT blind",
       "Y3 income (author, $)", "Start capital ($)", "Grade"]
md02 = (f"# 02 — Master opportunity database\n\nAll **{len(rows)} records** from the 27 research teams. "
        "This is a condensed view: the full database "
        "(`Atlas60M_Master_Opportunity_Database.xlsx/.csv`) has 46 columns per record, including description, "
        "who pays, price evidence, margins, sales cycle, licences, competitors, risks and both blind scorers' "
        "fatal-flaw notes. Stage reasons are truncated to 220 characters here.\n")
add("02 — Master opportunity database", md02,
    table_html(hdr, [[r.get(c, "") for c in cols] for r in rows], dense=True, maxlen=220))

for n, sub in [("03", "CAPITAL_GENERATION_BUSINESSES"), ("04", "MAJOR_ENTERPRISE_OPPORTUNITIES"),
               ("05", "UGC_HIGGSFIELD_AND_AI_ADVERTISING"), ("06", "REAL_ECOMMERCE"),
               ("07", "TRADITIONAL_BUSINESS_AND_MIDDLEMAN_MODELS")]:
    t = read(f"{D}/{n}_{sub}/{n}_{sub}.md")
    add(t.splitlines()[0].lstrip("# ").strip(), t)

# 08 financial models
add("08 — Financial models (README)", read(f"{D}/08_FINANCIAL_MODELS/README.md"))
dt = csv_rows(f"{D}/08_FINANCIAL_MODELS/Atlas60M_Decision_Table.csv")
c = ["id", "founder_case", "hiring_policy", "sde_y1", "sde_y3", "sde_y5", "sde_y10", "ebitda_after_wage_y10",
     "cum_sde_10y", "min_cum_cash", "ev_y10", "month_sde_5k", "month_sde_10k", "pess_sde_y3", "opt_sde_y3"]
h = ["ID", "Founder case", "Hiring policy", "SDE y1", "SDE y3", "SDE y5", "SDE y10", "EBITDA-wage y10",
     "Cum SDE 10y", "Min cum cash", "EV y10", "Month SDE≥$5k", "Month SDE≥$10k", "Pess SDE y3", "Opt SDE y3"]
names = "".join(f"<tr><td>{esc(r['id'])}</td><td>{esc(r['name'])}</td></tr>"
                for r in dt if r["founder_case"].startswith("student"))
add("08 — Decision table",
    "# 08 — Atlas60M decision table\n\nFrom `Atlas60M_Decision_Table.csv`. Corrected base inputs; for each option and "
    "founder case the better of the analyst's hiring plan and \"no hired sellers\" by 10-year cumulative SDE. "
    "All $ values are model outputs on E-graded drivers.\n",
    table_html(h, [[r[k] for k in c] for r in dt], dense=True)
    + '<h3>Option names</h3><table class="dense"><thead><tr><th>ID</th><th>Name</th></tr></thead><tbody>'
    + names + "</tbody></table>")
sen = csv_rows(f"{D}/08_FINANCIAL_MODELS/Atlas60M_Sensitivity.csv")
add("08 — Sensitivity table",
    "# 08 — Atlas60M sensitivity table\n\nFrom `Atlas60M_Sensitivity.csv`. One driver flexed at a time from the "
    "corrected student base. `d_y3` and `d_y10` are changes against BASE.\n",
    table_html(["ID", "Driver flex", "SDE y3", "SDE y10", "Cum SDE 10y", "Δ y3", "Δ y10"],
               [[r[k] for k in ["id", "driver", "y3", "y10", "cum10", "d_y3", "d_y10"]] for r in sen], dense=True))
ver = json.load(open(f"{D}/08_FINANCIAL_MODELS/model_verification.json"))
vrows = []
for mid in sorted({k.rsplit("_", 1)[0] for k in ver if k.endswith(("_analyst", "_corrected"))}):
    for kind in ("analyst", "corrected"):
        v = ver.get(f"{mid}_{kind}")
        if isinstance(v, dict):
            vrows.append([mid, kind, v.get("checked"), v.get("mismatches"), v.get("n_errors"),
                          ", ".join(ver.get(f"{mid}_corrections_applied", [])) if kind == "corrected" else ""])
add("08 — Model verification", "# 08 — Model verification\n\nSummary of `model_verification.json`: each workbook "
    "was recalculated in LibreOffice and 96 cells compared with the Python mirror. This checks spreadsheet "
    "mechanics, not whether inputs are right.\n",
    table_html(["Model", "Version", "Cells checked", "Mismatches", "Formula errors", "Corrections applied"],
               vrows, dense=True))

add("09 — Independent red-team audit", read(f"{D}/09_INDEPENDENT_RED_TEAM_AUDIT/09_INDEPENDENT_RED_TEAM_AUDIT.md"))
add("10 — Primary business launch kit (F04)", read(f"{D}/10_PRIMARY_BUSINESS_LAUNCH_KIT/10_PRIMARY_BUSINESS_LAUNCH_KIT.md"))
add("11 — Capital-generation launch kit (F01)", read(f"{D}/11_CAPITAL_GENERATION_LAUNCH_KIT/11_CAPITAL_GENERATION_LAUNCH_KIT.md"))
add("11 — Appendix: F05 door-opener kit", read(f"{D}/11_CAPITAL_GENERATION_LAUNCH_KIT/APPENDIX_F05_door_opener_kit.md"))
add("12 — Investor readiness playbook", read(f"{D}/12_INVESTOR_READINESS_PLAYBOOK/12_INVESTOR_READINESS_PLAYBOOK.md"))
add("13 — Wealth roadmap", read(f"{D}/13_WEALTH_ROADMAP/13_WEALTH_ROADMAP.md"))
src = csv_rows(f"{D}/14_SOURCE_DATABASE/Atlas60M_Source_Database.csv")
from collections import Counter
gc = Counter(r["grade"] for r in src)
add("14 — Source database",
    f"# 14 — Source database\n\n**{len(src)} source records.** Grades: "
    + " · ".join(f"{g} {gc[g]}" for g in sorted(gc)) +
    ". Condensed view (ID, grade, title, publisher, URL, observed). The full CSV/XLSX also holds each source's "
    "finding and limitations.\n",
    table_html(["Source ID", "Grade", "Title", "Publisher", "URL", "Published / observed"],
               [[r["source_id"], r["grade"], r["title"], r["publisher"], r["url"], r["published_or_observed"]]
                for r in src], dense=True, maxlen=180))
add("15 — Independent execution handbook", read(f"{D}/15_INDEPENDENT_EXECUTION_HANDBOOK/15_INDEPENDENT_EXECUTION_HANDBOOK.md"))

# Part 2: deep dives
part("Deep dives (18)",
     "Full Stage-4 deep dives: ten finalists (F01–F10), three benchmarks (C01–C03) and five re-entry "
     "options ordered by the red team (R01–R05). Each answers the 28 research questions.")
for p in sorted(glob.glob(f"{D}/DEEP_DIVES/*_DEEP_DIVE.md")):
    t = read(p)
    add(t.splitlines()[0].lstrip("# ").strip() or os.path.basename(p), t)

# Part 3: financial model workbooks (corrected)
part("Corrected financial models (workbook tables)",
     "For each of the 18 corrected models: README, inputs (pessimistic/base/optimistic with grade and source), "
     "annual roll-up, milestones, what-must-be-true, capital ladder and valuation, read from the "
     "LibreOffice-recalculated workbooks. The 120-month sheets are omitted.")


def sheet_html(ws, dense=True, maxlen=260):
    rows = [list(r) for r in ws.iter_rows(values_only=True)]
    rows = [r for r in rows if any(v not in (None, "") for v in r)]
    if not rows:
        return ""
    ncol = max(i + 1 for r in rows for i, v in enumerate(r) if v not in (None, ""))
    rows = [r[:ncol] + [None] * (ncol - len(r[:ncol])) for r in rows]
    return table_html(rows[0], rows[1:], dense=dense, maxlen=maxlen)


ids = sorted({os.path.basename(p).split("_")[0] for p in glob.glob(f"{RECALC}/*_CORRECTED.xlsx")},
             key=lambda s: ({"F": 0, "C": 1, "R": 2}[s[0]], s))
for i in ids:
    wb = openpyxl.load_workbook(f"{RECALC}/{i}_model_CORRECTED.xlsx", data_only=True)
    ws = wb["README"]
    readme = [str(r[0]) for r in ws.iter_rows(values_only=True) if r and r[0]]
    body = f"<h1>{esc(i)} — corrected model</h1>" + "".join(f"<p>{esc(x)}</p>" for x in readme)
    for s, label in [("Inputs", "Inputs"), ("Annual", "Annual roll-up (years 1–10)"), ("Milestones", "Milestones"),
                     ("WhatMustBeTrue", "What must be true"), ("CapitalLadder", "Capital ladder"),
                     ("Valuation", "Valuation")]:
        if s in wb.sheetnames:
            body += f"<h3>{label}</h3>" + sheet_html(wb[s])
    add(f"{i} — corrected model", None, body)

# Part 4: research team reports
part("Research team reports (27)",
     "Stage-1 reports from the 27 research teams. Each team's structured records are in the master database "
     "(deliverable 02); their sources are in deliverable 14.")
for p in sorted(glob.glob(f"{ROOT}/research/teams/T*/TEAM_REPORT.md")):
    t = read(p)
    add(t.splitlines()[0].lstrip("# ").strip() or p.split("/")[-2], t)

# Part 5: method
part("Method, briefs and progress ledger",
     "The briefs every team, analyst and auditor worked from, the coordinator's draft thesis that the red team "
     "attacked, and the dated progress ledger.")
for name, title in [("BRIEF.md", "Research team brief"), ("DEEPDIVE_BRIEF.md", "Deep-dive analyst brief"),
                    ("RED_TEAM_BRIEF.md", "Red-team brief"),
                    ("COORDINATOR_DRAFT_THESIS.md", "Coordinator draft thesis (pre-audit)"),
                    ("PROGRESS_LEDGER.md", "Progress ledger")]:
    add(title, read(f"{ROOT}/research/{name}"))

# ------------------------------------------------------------- md -> html
md_in = [dict(key=d["key"], md=d["md"]) for d in docs if d.get("md")]
json.dump(md_in, open(f"{WORK}/md_in.json", "w"))
subprocess.run(["node", f"{B}/md2html.js", f"{WORK}/md_in.json", f"{WORK}/md_out.json"], check=True, cwd=B)
conv = {x["key"]: x["html"] for x in json.load(open(f"{WORK}/md_out.json"))}
for d in docs:
    body = conv.get(d["key"], "") + (d.get("html") or "")
    if not d.get("is_part"):
        body = f'<div class="partlabel">{esc(d["part"])}</div>' + body
    d["body"] = body


def render(items):
    man = [dict(key=x["key"], title=x["title"], part=x.get("part", ""), html_body=x["body"],
                footer=x.get("footer", True)) for x in items]
    json.dump(man, open(f"{WORK}/manifest.json", "w"))
    subprocess.run(["node", f"{B}/render.js", f"{WORK}/manifest.json", WORK], check=True, cwd=B)


render(docs)
for d in docs:
    d["pages"] = len(PdfReader(f"{WORK}/{d['key']}.pdf").pages)
total_body = sum(d["pages"] for d in docs)
print("body pages", total_body)

# ------------------------------------------------------------- cover + toc
today = datetime.date(2026, 12, 5).strftime("%B %-d, %Y")
cover = dict(key="a_cover", title="Cover", footer=False, body=f"""
<div class="cover"><div class="partlabel">Project Atlas</div>
<h1>The $60 Million Wealth Initiative</h1>
<div class="sub">Complete report: every deliverable, deep dive, model, audit and research file</div>
<table><tbody>
<tr><td><b>Compiled</b></td><td>{today}</td></tr>
<tr><td><b>Scope</b></td><td>480 records from 27 research teams → blind screening → 18 deep dives with
formula-live models → 5 independent red-team audits → analyst responses → re-entry deep dives → final picks</td></tr>
<tr><td><b>Sources</b></td><td>{len(src)} graded source records (A primary … U unknown)</td></tr>
<tr><td><b>Read first</b></td><td>00 Read me, then 01 Executive decision report</td></tr>
<tr><td><b>Status of actions</b></td><td>No outreach sent, nothing bought, nothing registered, no money spent,
no commitment made</td></tr>
<tr><td><b>Evidence caution</b></td><td>Every close rate, churn rate, founder-hours figure and accepted price in the
models is an estimate (grade E). The $1,000 tests exist to replace them with measurements.</td></tr>
</tbody></table></div>""")
render([cover])
cover_pages = len(PdfReader(f"{WORK}/a_cover.pdf").pages)


def toc_body(toc_pages):
    start = cover_pages + toc_pages + 1
    rows = []
    for d in docs:
        d["start"] = start
        if d.get("is_part"):
            rows.append(f'<tr class="part"><td>{esc(d["title"])}</td><td class="pg">{start}</td></tr>')
        else:
            rows.append(f'<tr><td class="ind">{esc(d["title"])}</td><td class="pg">{start}</td></tr>')
        start += d["pages"]
    return f'<h1>Contents</h1><table class="toc"><tbody>{"".join(rows)}</tbody></table>'


toc_pages = 2
for _ in range(4):
    render([dict(key="b_toc", title="Contents", part="Contents", body=toc_body(toc_pages))])
    n = len(PdfReader(f"{WORK}/b_toc.pdf").pages)
    if n == toc_pages:
        break
    toc_pages = n
else:
    sys.exit("toc did not converge")

# ------------------------------------------------------------- merge + stamp + outline
order = ["a_cover", "b_toc"] + [d["key"] for d in docs]
writer = PdfWriter()
for k in order:
    for pg in PdfReader(f"{WORK}/{k}.pdf").pages:
        writer.add_page(pg)
N = len(writer.pages)

buf = io.BytesIO()
c = canvas.Canvas(buf, pagesize=letter)
W, H = letter
for i in range(N):
    if i >= cover_pages:
        c.setFont("Helvetica", 7.5)
        c.setFillGray(0.45)
        c.drawRightString(W - 0.65 * 72, H - 0.4 * 72, f"{i + 1} / {N}")
    c.showPage()
c.save()
stamps = PdfReader(io.BytesIO(buf.getvalue()))
for i in range(cover_pages, N):
    writer.pages[i].merge_page(stamps.pages[i])
    writer.pages[i].compress_content_streams()

writer.add_outline_item("Cover", 0)
writer.add_outline_item("Contents", cover_pages)
cur = None
for d in docs:
    if d.get("is_part"):
        cur = writer.add_outline_item(d["title"], d["start"] - 1)
    else:
        writer.add_outline_item(d["title"], d["start"] - 1, parent=cur)
writer.add_metadata({"/Title": "Project Atlas — The $60 Million Wealth Initiative: Complete Report",
                     "/Subject": "All deliverables, deep dives, models, red-team audit and research reports"})
writer.page_mode = "/UseOutlines"
writer.compress_identical_objects(remove_identicals=True, remove_orphans=True)
with open(OUT, "wb") as fh:
    writer.write(fh)
print("wrote", OUT, N, "pages", round(os.path.getsize(OUT) / 1e6, 1), "MB")
