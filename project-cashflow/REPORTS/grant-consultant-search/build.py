#!/usr/bin/env python3
"""Findings report for the 2026-11-28 grant-consultant prospect search.

Input: research/v2/prospects_grants.jsonl (37 firms, each fact with its source URL).
Output: output/Grant_Consultant_Search_Findings.pdf + .xlsx
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "FULFILLMENT_TOOLKIT" / "report_engine"))
sys.path.insert(0, str(ROOT / "FULFILLMENT_TOOLKIT"))
import svgcharts as sc  # noqa: E402
from render import render  # noqa: E402
from build_databases import fix_price  # noqa: E402

ROWS = [json.loads(l) for l in (ROOT / "research" / "v2" / "prospects_grants.jsonl").read_text().splitlines() if l.strip()]
BY = {r["company"].split(" (")[0].split(",")[0].strip(): r for r in ROWS}
ACC = "2026-11-28"
SOURCES: list[dict] = []
_IDX: dict[str, str] = {}


def S(url: str, title: str = "", publisher: str = "") -> str:
    m = re.search(r"https?://[^\s)'\"]+", url or "")
    if not m:
        return ""
    url = m.group(0).rstrip(".,;")
    if url not in _IDX:
        sid = f"S{len(SOURCES) + 1}"
        _IDX[url] = sid
        host = urlparse(url).netloc.replace("www.", "")
        SOURCES.append({"id": sid, "publisher": publisher or host, "title": title or (urlparse(url).path.strip("/") or host), "url": url, "accessed": ACC})
    return f"[{_IDX[url]}]"


def short(t: str, n: int) -> str:
    t = re.sub(r"\s+", " ", t or "").strip()
    return t if len(t) <= n else t[: n - 1].rsplit(" ", 1)[0] + "…"


def channel(r: dict) -> str:
    c = r.get("public_contact") or ""
    em = re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", c)
    if em and not c.lower().startswith("schedule"):
        return em.group(0)
    if "form" in c.lower():
        return "Contact form"
    if "calendar" in c.lower() or "consultation" in c.lower():
        return "Booking link"
    return short(c, 40) or "None found"


TOP10 = ["fundRISING LLC", "Summit Grant Strategies", "Fund It Forward", "Aurora Grants & Consulting", "Boyd Grants",
         "Raise the Bar Consulting", "JAM Nonprofit Consulting LLC", "HC Growth Strategies", "Get Fully Funded", "Krista Kurlinkus"]
WHY = {
    "fundRISING LLC": "Open $50/h contract role to research funding for 8–12 clients. Priority review Nov 30, deadline Dec 11, 2026",
    "Summit Grant Strategies": "Expanding into Arizona; every engagement starts with funder research. Our Arizona sample fits exactly",
    "Fund It Forward": "Sells a standalone Grants Research Report whose fields are 990-PF fields",
    "Aurora Grants & Consulting": "Writers are independent contractors, so it already buys outside labour",
    "Boyd Grants": "Productised prospect research (about 8 weeks); runs a collective of grant writers",
    "Raise the Bar Consulting": "Prospecting is bundled into $2k–6k/month retainers, so research time is unbilled overhead",
    "JAM Nonprofit Consulting LLC": "Solo consultant whose first-listed service is grant prospect research; Phoenix-based",
    "HC Growth Strategies": "Recruits contractors for grant research; delivers prioritised opportunity lists",
    "Get Fully Funded": "Published $800 research report (about 10 foundation matches)",
    "Krista Kurlinkus": "Northern Illinois. 4-day funder search pre-qualifies funders by past recipients, which is our method",
}


def find(name: str) -> dict:
    for r in ROWS:
        if r["company"].startswith(name):
            return r
    raise KeyError(name)


def main() -> None:
    n = len(ROWS)
    ev = Counter(r["evidence_class"] for r in ROWS)
    fit = Counter(int(r["fit_score"]) for r in ROWS)
    hi_fit = sum(v for k, v in fit.items() if k >= 4)
    drafts = sum(1 for r in ROWS if r.get("outreach_draft"))

    ev_order = [("explicit-contractor-hiring", "Hires contractors for this work"), ("established-purchasing-behavior", "Already buys outside help"),
                ("credible-prospect", "Does the work in-house (credible prospect)"), ("speculative-target", "Speculative")]
    fig_ev = sc.hbar([lab for _, lab in ev_order], [ev.get(k, 0) for k, _ in ev_order], label_w=250, width=640,
                     highlight={ev_order[0][1], ev_order[1][1]})
    ev_rows = [[lab, ev.get(k, 0), {
        "explicit-contractor-hiring": "Public posting or careers page recruiting contractors for grant research or writing",
        "established-purchasing-behavior": "Site says it uses contract writers, partner firms or paid funder databases",
        "credible-prospect": "Sells funder research to clients but shows no outside purchasing",
        "speculative-target": "Plausible fit, thin evidence"}[k]] for k, lab in ev_order]

    top_rows = []
    for i, name in enumerate(TOP10, 1):
        r = find(name)
        e = r.get("evidence_outsourcing_or_hiring") or r.get("evidence_prospect_research") or {}
        top_rows.append([i, f"**{short(r['company'].split(' (')[0], 34)}**", short(re.sub(r" phone.*| \(.*", "", r["city_state"]).split(";")[0], 26),
                         WHY[name] + " " + S(e.get("url", ""), "Firm page or posting", short(r["company"], 30)),
                         channel(r), r["fit_score"]])
    xl_rows = [[r["company"], r["city_state"], r["evidence_class"], r["fit_score"], r.get("public_contact"), r.get("contact_source_url"),
                (r.get("evidence_prospect_research") or {}).get("url"), (r.get("evidence_outsourcing_or_hiring") or {}).get("url"),
                r.get("published_prices"), fix_price(r.get("pilot_project") or "")] for r in ROWS]

    gff, rpg, gg, rtb, pm, fr = (find(x) for x in ("Get Fully Funded", "Remote Professional", "Granting Growth", "Raise the Bar", "Purple Mama", "fundRISING"))
    s_gff = S(gff["evidence_prospect_research"]["url"], "Grant Research Service (PDF, 2019)", "Get Fully Funded")
    s_rpg = S(rpg["evidence_prospect_research"]["url"], "Thumbtack listing", "Thumbtack")
    s_gg = S(gg["evidence_prospect_research"]["url"], "Services available", "Granting Growth")
    s_rtb = S("https://raisethebarllc.com/pricing/", "Pricing", "Raise the Bar Consulting")
    s_pm = S(pm["evidence_prospect_research"]["url"], "Fee schedule", "Purple Mama Educational Consulting")
    s_fr = S(fr["evidence_outsourcing_or_hiring"]["url"], "Research and Grant Support Associate (Idealist)", "Idealist")
    price_rows = [
        ["Get Fully Funded (TN)", "Written research report, about 10 foundation matches", "$800", s_gff + " (2019, may be dated)"],
        ["Remote Professional Grant Writers (TX)", "Grant research package", "from $750", s_rpg],
        ["Granting Growth (DE)", "Prospect research report, 5–10 opportunities", "from $500", s_gg],
        ["Raise the Bar (AZ)", "Retainer that includes prospecting and a 12-month calendar", "$2,000–6,000/month", s_rtb],
        ["Purple Mama (TX)", "Research and consulting", "$75/hour", s_pm],
        ["fundRISING (DC/MD)", "What it pays a contractor for funding research", "$50/hour", s_fr],
    ]
    fig_price = sc.hbar(["Our client map (Starter)", "Granting Growth (from)", "Remote Professional GW (from)", "Get Fully Funded"],
                        [149, 500, 750, 800], fmt=lambda v: f"${v:,.0f}", label_w=210, highlight={"Our client map (Starter)"})

    spec = {
        "meta": {"title": "Grant Consultant Prospects: What the Search Found",
                 "subtitle": "37 small US grant consultancies that sell funder research to nonprofits, checked against their own websites and postings on 28 November 2026. Who they are, how strong the evidence is, what they charge, and what it means for the white-label funder-map offer.",
                 "doc_type": "Prospect research findings", "prepared_for": "Project Cashflow (internal)", "prepared_by": "Project Cashflow research desk",
                 "date": "November 2026", "scope": f"{n} firms · public sources only · checked 28 Nov 2026",
                 "banner": "INTERNAL: research only. No firm has been contacted. Contacts are as published by each firm; nothing here is a commitment to buy.",
                 "accent": "#1f3a5f"},
        "summary": {
            "headline": f"The search found {n} new grant consultancies, {hi_fit} of them strong fits. Only {ev['explicit-contractor-hiring']} show public evidence of hiring outside help for this work. They charge their own clients $500–800 for a research report, so a $149 white-label funder map leaves room to resell. No firm has yet shown it will buy one.",
            "bullets": [
                f"**Best lead: fundRISING.** It is recruiting a $50/hour contractor to research funding for 8–12 nonprofit clients {s_fr}. Priority review closes 30 November and the post closes 11 December 2026.",
                f"**Price room is real.** Published prices for a research report run from $500 {s_gg} to $800 {s_gff}. Retainers that include prospecting run $2,000–6,000 a month {s_rtb}.",
                "**Wholesale demand is unproven.** No firm publishes what it would pay a data supplier. Treat the 5 test emails as the experiment, not as a sales channel.",
                "**Contact is reachable.** 32 of 37 firms publish a channel on their own site: 19 an email, 13 a form or booking link.",
                "**Arizona and Illinois overlap.** 5 firms are in Arizona and one more is expanding there, which matches the Arizona sample. Krista Kurlinkus is in northern Illinois, near you.",
            ],
            "kpis": [{"label": "New firms found", "value": str(n), "note": "none overlap the 8 already on file"},
                     {"label": "Strong fits (4–5)", "value": str(hi_fit), "note": "of 37"},
                     {"label": "Hiring or buying evidence", "value": str(ev["explicit-contractor-hiring"] + ev["established-purchasing-behavior"]), "note": "contractor posts or outside partners"},
                     {"label": "Their price for a report", "value": "$500–800", "note": "published retail prices"}],
        },
        "sections": [
            {"title": "What we looked for", "blocks": [
                {"type": "p", "text": "The search targeted small US grant consultancies (solo to about 20 staff) that sell funder research, prospect lists or 12-month grant calendars to nonprofits. These are the firms most likely to resell a white-label funder map built from foundations' IRS 990-PF grant records."},
                {"type": "bullets", "items": [
                    "**Discovery:** about 25 web searches, consultant directories (AFP Greater Arizona, City of Boulder, Santa Barbara, NIU Illinois, Association of Consultants to Nonprofits Chicago), Idealist postings and Thumbtack listings.",
                    "**Verification:** each firm's own pages were fetched and quotes copied from the fetched text. Contacts come only from the firm's own site, never guessed from patterns or taken from third-party lists.",
                    "**Excluded:** the 8 grant consultancies already on file, and large firms (Smarter Good, Hanover Research, Grants Office), which are used only as price evidence.",
                ]},
            ]},
            {"title": "How strong the evidence is", "blocks": [
                {"type": "chart", "svg": fig_ev, "caption": "Firms by evidence class (highlighted: evidence of paying for outside help)",
                 "source": f"Project Cashflow prospect dataset, {n} firms, checked 28 Nov 2026."},
                {"type": "table", "columns": ["Evidence class", "Firms", "What it means"], "rows": ev_rows, "align": ["l", "r", "l"], "widths": ["32%", "8%", "60%"],
                 "caption": "Evidence classes", "sheet": "Evidence classes"},
                {"type": "callout", "title": "What this means", "text": "Most firms do this research themselves and bill for it. That makes them potential buyers of a faster input, not proven ones. The 9 firms with hiring or outside-partner evidence are the ones to try first."},
            ]},
            {"title": "The ten best leads", "new_page": True, "blocks": [
                {"type": "table", "columns": ["#", "Firm", "Location", "Why it fits", "Channel", "Fit"], "rows": top_rows,
                 "align": ["r", "l", "l", "l", "l", "r"], "widths": ["4%", "17%", "13%", "42%", "18%", "6%"],
                 "caption": "Top 10 by fit and evidence (all 37 firms are in the workbook)", "sheet": "Top 10",
                 "xlsx_columns": ["Firm", "Location", "Evidence class", "Fit (1–5)", "Public contact (as published)", "Contact source", "Research evidence URL",
                                  "Hiring / outsourcing evidence URL", "Published prices", "Suggested pilot"],
                 "xlsx_rows": xl_rows},
                {"type": "note", "text": "Honourable mentions: DH Leonard (pays for Foundation Directory Online and GrantStation), The Write Team (built a 34-funder tracker for Santa Barbara), Hayse Group (hired a contract writer whose duties included prospect research) and Communication Mark (sells targeted prospect research)."},
            ]},
            {"title": "What consultants charge", "blocks": [
                {"type": "chart", "svg": fig_price, "caption": "Price for one research report: our white-label map vs consultants' published prices",
                 "source": f"Firm pricing pages {s_gg} {s_rpg} {s_gff}; our price from SERVICE_OFFERINGS.md."},
                {"type": "table", "columns": ["Seller", "What", "Price", "Source"], "rows": price_rows, "align": ["l", "l", "r", "l"],
                 "widths": ["24%", "44%", "14%", "18%"], "caption": "Published prices for funder research", "sheet": "Prices"},
                {"type": "p", "text": "A consultant who resells a $149 map inside a $500–800 report keeps most of the fee and saves the 5–10 hours the research usually takes. That is the pitch. It is also untested: none of these firms states a supplier budget."},
            ]},
            {"title": "What this means for you", "blocks": [
                {"type": "bullets", "items": [
                    f"**Decide on email E5 (fundRISING) by 30 November** to land in priority review. The post closes 11 December {s_fr}. The draft in OUTREACH_APPROVAL_QUEUE.md offers fixed-price maps and says it is not an application. The hourly role would need 100–120 hours a month of your time.",
                    "**Keep the test to 5 emails.** Reserves if you skip one: Summit Grant Strategies, Aurora Grants and HC Growth Strategies.",
                    "**Price at $149 per client map, or 3 prepaid for $357.** The search's drafts priced a $99 first report. They were rewritten to match the offer sheet, because the published prices show no need to discount.",
                    "**Count it as a pass** if 1 of the 5 grant-line emails gets a paid pilot, or 2 get interested replies, by day 14. Otherwise drop wholesale outreach and keep grants as listings only.",
                    "**Illinois angle:** Krista Kurlinkus LLC is a reasonable sixth contact after the test. Being local is a natural opener.",
                ]},
            ]},
        ],
        "methodology": [f"The search agent compiled {n} firm records, each with a quoted evidence passage, its URL and the date checked (28 Nov 2026). Fit (1–5) weighs whether the firm sells funder research, buys outside help, publishes a reachable channel, and works in a state covered by an existing sample. This report reads those records directly. Counts are reproducible from research/v2/prospects_grants.jsonl with this build script."],
        "limitations": ["Hiring evidence for Hayse Group, The Word Woman and GrantWin comes from search snippets of listings that are now unpublished. Team size is unverified for most firms. Get Fully Funded's $800 price is from a 2019 document. The GPA consultant directory, BBB and Gusto pages were blocked, and the Puget Sound Grantwriters directory was not scraped. Several firms have their own research staff or AI tools and may build this in-house."],
        "sources": SOURCES,
    }
    out = HERE / "output" / "Grant_Consultant_Search_Findings"
    (HERE / "spec.json").write_text(json.dumps(spec, indent=1))
    print(render(spec, out))
    print("sources", len(SOURCES), "evidence", dict(ev), "fit", dict(fit), "drafts", drafts)


if __name__ == "__main__":
    main()
