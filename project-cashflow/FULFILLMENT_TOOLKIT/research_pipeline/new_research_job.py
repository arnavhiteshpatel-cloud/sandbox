#!/usr/bin/env python3
"""Scaffold a research job from a brief, ready for Claude to run the pipeline stages.

  python3 new_research_job.py --package competitor-pack --client "Acme Agency (white-label)" \
      --subject "Acme Plumbing, Phoenix AZ" --decision "pitch the prospect on Dec 4" \
      --companies "Competitor A|https://a.com;Competitor B|https://b.com" --due 2026-12-04 --price 249 [--white-label]

Creates jobs/<date>-<slug>/ with:
  brief.json          normalised brief (single source of truth for scope)
  RESEARCH_PLAN.md    package-specific questions + data points to collect (tick as you go)
  evidence.jsonl      evidence log: one line per fact {id,claim,value,url,quote,accessed,source_type,confidence}
  build.py            turns brief + evidence + analysis into spec.json → PDF + XLSX via report_engine
  DELIVERY_NOTE.md    pre-filled delivery message
  input/ (git-ignored) for client files
"""
from __future__ import annotations

import argparse
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

PLANS = {
    "competitor-pack": {
        "title": "Competitor Intelligence Pack",
        "questions": [
            "Who are the 5 most relevant competitors for this decision (direct + 1–2 indirect)? Confirm the list with the client before deep research.",
            "Offer & pricing: tiers, list prices, billing basis, add-ons, trials/guarantees: exact text + URL + access date.",
            "Positioning: tagline/headline claim, target segment, proof points (logos, numbers) as published.",
            "Customer voice: rating + review count per platform; 4–6 recurring themes with ≥2 verbatim quotes each.",
            "Go-to-market signals: channels in use (ads library, SEO pages, partnerships), recent launches (last 12 months).",
            "Gaps & openings: where the client can credibly differ (evidence-backed), with a 'what to do Monday' list.",
        ],
        "outputs": "8–14 page PDF (exec summary, comparison table, pricing ladder chart, ratings chart, themes, openings) + XLSX (pricing, features, reviews, sources).",
    },
    "market-report": {
        "title": "Market Opportunity Report",
        "questions": [
            "Define the market precisely (NAICS/product category, geography, customer type).",
            "Size & growth from primary public data (Census CBP/SUSB, BLS, permits, trade associations): state the vintage.",
            "Structure: fragmentation, firm-size distribution, notable players/consolidators (cited).",
            "Demand indicators: population, housing, spending, search/interest proxies (cited, no invented market sizes).",
            "Customer segments and buying triggers (cited evidence or clearly labelled hypothesis).",
            "Risks & unknowns; opportunities ranked with a transparent scoring method.",
        ],
        "outputs": "10–16 page PDF + XLSX with every table, the scoring model and sources.",
    },
    "acquisition-pack": {
        "title": "Acquisition / Industry Research Pack",
        "questions": [
            "Industry snapshot: size, growth, structure, wages, consolidation activity (cited).",
            "Screening criteria agreed with client (geography, size band, service mix, ownership signals).",
            "Target list from public sources only (company name, city, website, public signals like years in business, licence status, review count), with no personal data beyond business contacts published by the business.",
            "Valuation context: published market multiples ranges (cited), without opining on any specific company's value.",
            "Diligence question list specific to the industry.",
        ],
        "outputs": "PDF brief + XLSX target list (with source column per row) + optional screening model.",
    },
    "monitor": {
        "title": "Monthly Competitive Monitor",
        "questions": [
            "Watchlist: competitors, pages (pricing, plans, product, careers, blog), review profiles, keywords.",
            "Baseline snapshot (month 0) stored; each month: what changed (price, packaging, claims, launches, hiring, reviews).",
            "So-what for the client: 3–5 actions max, each tied to a change.",
        ],
        "outputs": "3–5 page monthly PDF + updated XLSX change log; baseline pack in month 1.",
    },
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--package", choices=list(PLANS), required=True)
    ap.add_argument("--client", required=True)
    ap.add_argument("--subject", required=True, help="company/market the report is about")
    ap.add_argument("--decision", default="")
    ap.add_argument("--companies", default="", help="'Name|url;Name|url'")
    ap.add_argument("--geo", default="")
    ap.add_argument("--due", default="")
    ap.add_argument("--price", type=float, default=0)
    ap.add_argument("--white-label", action="store_true")
    a = ap.parse_args()

    slug = re.sub(r"[^a-z0-9]+", "-", f"{a.package}-{a.subject}".lower()).strip("-")[:48]
    d = ROOT / "jobs" / f"{date.today():%Y-%m-%d}-{slug}"
    (d / "input").mkdir(parents=True, exist_ok=True)
    (d / "output").mkdir(exist_ok=True)
    (d / ".gitignore").write_text("input/\n")
    comps = [dict(zip(("name", "url"), c.split("|"))) for c in a.companies.split(";") if c.strip()]
    brief = {"package": a.package, "title": PLANS[a.package]["title"], "client": a.client, "subject": a.subject, "decision": a.decision,
             "companies": comps, "geography": a.geo, "due": a.due, "price_usd": a.price, "white_label": a.white_label,
             "created": date.today().isoformat(), "status": "scoping"}
    (d / "brief.json").write_text(json.dumps(brief, indent=2))
    p = PLANS[a.package]
    (d / "RESEARCH_PLAN.md").write_text(
        f"# Research plan — {p['title']}: {a.subject}\n\nClient: {a.client} · Decision: {a.decision or '(ask)'} · Due: {a.due}\n\n"
        "## Questions (each must be answered with cited evidence or marked 'not publicly available')\n"
        + "\n".join(f"- [ ] {q}" for q in p["questions"])
        + f"\n\n## Outputs\n{p['outputs']}\n\n## Evidence rules\n- Every fact → one line in evidence.jsonl with URL, verbatim quote/value, access date.\n"
          "- Prefer primary sources (company page, filing, government data) over aggregators.\n- If sources disagree, log both and note which is used.\n"
          "- Never fill a gap with a guess. Write 'not publicly available'.\n")
    (d / "evidence.jsonl").write_text("")
    (d / "build.py").write_text(f'''#!/usr/bin/env python3
"""Build the {p['title']} deliverable from brief.json + evidence.jsonl + analysis in this file."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path("{ROOT}") / "FULFILLMENT_TOOLKIT" / "report_engine"))
sys.path.insert(0, str(Path("{ROOT}") / "FULFILLMENT_TOOLKIT" / "research_pipeline"))
import svgcharts as sc
from render import render
from evidence import load_evidence, sources_from_evidence

brief = json.loads((HERE / "brief.json").read_text())
ev = load_evidence(HERE / "evidence.jsonl")
sources, cite = sources_from_evidence(ev)   # cite("E3") -> "[S2]"

spec = {{
  "meta": {{"title": brief["title"] + ": " + brief["subject"], "subtitle": "", "doc_type": brief["title"],
           "prepared_for": brief["client"], "prepared_by": "" if brief["white_label"] else "Project Cashflow research desk",
           "white_label": brief["white_label"], "date": "", "accent": "#1f3a5f"}},
  "summary": {{"headline": "", "bullets": [], "kpis": []}},
  "sections": [],          # Claude fills sections from the analysis stage
  "methodology": [], "limitations": [],
  "sources": sources,
}}
(HERE / "spec.json").write_text(json.dumps(spec, indent=1))
print(render(spec, HERE / "output" / "deliverable"))
''')
    (d / "DELIVERY_NOTE.md").write_text(
        f"Hi {{first_name}},\n\nAttached: {p['title']} for {a.subject} (PDF) + the Excel workbook with every table and source link.\n\n"
        "**Headline:** {one sentence}\n\n**Worth your attention first:** {2–3 bullets}\n\n"
        "**How it was checked:** every fact links to a public source with an access date; I spot-checked {n} sources and recomputed the key numbers. "
        "Research and drafting were AI-assisted and reviewed by me.\n\n**Not covered / caveats:** {items}\n\n"
        "One round of corrections is included. Reply with anything you'd like adjusted.\n")
    print(f"created {d}")


if __name__ == "__main__":
    main()
