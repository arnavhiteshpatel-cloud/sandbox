#!/usr/bin/env python3
"""Sample 1 — Competitive intelligence pack: field-service-management (FSM) software for small home-service contractors.

Input: data/sample_fsm_data.json (sourced facts gathered 2026-11-28; every fact carries its URL).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "FULFILLMENT_TOOLKIT" / "report_engine"))
import svgcharts as sc  # noqa: E402
from render import render  # noqa: E402

D = json.loads((HERE / "data" / "sample_fsm_data.json").read_text())
C = {c["name"]: c for c in D["competitors"]}
ORDER = ["Jobber", "Housecall Pro", "ServiceTitan", "Workiz", "FieldPulse"]
ACC = D.get("retrieved", "2026-11-28")

SOURCES: list[dict] = []
_IDX: dict[str, str] = {}


def S(url: str, title: str = "", publisher: str = "") -> str:
    if not url:
        return ""
    url = url.split(" ")[0]
    if url not in _IDX:
        sid = f"S{len(SOURCES) + 1}"
        _IDX[url] = sid
        host = urlparse(url).netloc.replace("www.", "")
        SOURCES.append({"id": sid, "publisher": publisher or host, "title": title or urlparse(url).path.strip("/") or host, "url": url, "accessed": ACC})
    return f"[{_IDX[url]}]"


def short(t: str, n=150) -> str:
    t = re.sub(r"\s+", " ", t or "").strip()
    return t if len(t) <= n else t[: n - 1].rsplit(" ", 1)[0] + "…"


def main() -> None:
    # ---------- positioning table
    pos_rows = []
    for n in ORDER:
        c = C[n]
        p = c["positioning"]
        seg = c.get("segments") or {}
        trial = (c.get("pricing") or {}).get("trial") or {}
        published = any(isinstance(t.get("price_monthly_usd"), (int, float, dict)) for t in c["pricing"]["tiers"])
        pos_rows.append([f"**{n}**", f"“{short(p['text'], 110)}” {S(p['url'], 'Homepage positioning', n)}", short(seg.get("summary", ""), 110),
                         "Yes" if published else "No (sales quote)", short(trial.get("text", ""), 70) + " " + S(trial.get("url", ""), "Trial terms", n)])

    # ---------- pricing
    def tier_rows(n):
        rows = []
        for t in C[n]["pricing"]["tiers"]:
            m, a = t.get("price_monthly_usd"), t.get("price_annual_monthly_usd")
            src = S(t.get("source_url", ""), "Pricing page", n)
            if isinstance(m, dict):
                for k in ("1_user", "5_users", "15_users"):
                    if k in m:
                        rows.append([n, f"{t['name']} ({k.replace('_', ' ')})", f"${m[k]:,}", f"${a[k]:,}" if isinstance(a, dict) and k in a else "—", src])
            elif isinstance(m, (int, float)):
                rows.append([n, t["name"], f"${m:,}", f"${a:,}" if isinstance(a, (int, float)) else "—", src])
            else:
                rows.append([n, t["name"], "Not published", "Not published", src])
        unpub = [r for r in rows if r[2] == "Not published"]
        if unpub and len(unpub) == len(rows):  # collapse vendors with no public prices into one row
            return [[n, "All plans (" + ", ".join(r[1] for r in unpub) + ")", "Sales quote only", "Sales quote only", unpub[0][4]]]
        return rows
    price_rows = [r for n in ORDER for r in tier_rows(n)]
    ladder = []
    for n in ORDER:
        pts = []
        for t in C[n]["pricing"]["tiers"]:
            a = t.get("price_annual_monthly_usd")
            if isinstance(a, dict):
                a = a.get("1_user") or a.get("5_users")
            if isinstance(a, (int, float)):
                pts.append((t["name"], a))
        ladder.append((n, pts))
    fig_ladder = sc.range_dots(ladder, label_w=120, width=640)
    pay_rows = []
    for n in ORDER:
        p = C[n].get("payments") or {}
        card = p.get("card_online") or p.get("card") or p.get("rates") or "not published"
        pay_rows.append([n, short(str(card), 60), short(str(p.get("ach_bank", "—")), 30)])
    pay_src = " ".join(filter(None, {S(C[n]["pricing"]["tiers"][0].get("source_url", ""), "Pricing page", n) for n in ("Jobber", "Housecall Pro")}))

    # ---------- features matrix
    feats = [("scheduling_dispatch", "Scheduling & dispatch"), ("quoting_estimates", "Quotes / estimates"), ("online_payments", "Online payments"),
             ("online_booking", "Online booking"), ("consumer_financing", "Consumer financing"), ("price_book", "Price book"),
             ("service_plans_memberships", "Memberships / service plans"), ("quickbooks_integration", "QuickBooks integration")]
    fmark = lambda v: "✓" if v is True else ("add-on" if isinstance(v, str) and "add" in v.lower() else ("—" if v is False else "n/a"))
    feat_rows = []
    for key, lab in feats:
        row = [lab]
        for n in ORDER:
            f = (C[n].get("features") or {}).get(key)
            row.append(fmark(f.get("value") if isinstance(f, dict) else f))
        feat_rows.append(row)

    # ---------- ratings
    def rating(n, plat):
        for r in C[n]["ratings"]:
            if r["platform"].startswith(plat) and isinstance(r.get("rating"), (int, float)):
                return r
        return None
    cap = {n: rating(n, "Capterra") for n in ORDER}
    ios = {n: rating(n, "Apple App Store") for n in ORDER}
    fig_ratings = sc.grouped_hbar(ORDER, {"Capterra": [cap[n]["rating"] if cap[n] else None for n in ORDER],
                                          "Apple App Store (US)": [ios[n]["rating"] if ios[n] else None for n in ORDER]},
                                  fmt=lambda v: f"{v:.1f}" if v is not None else "n/a", vmax=5, label_w=110)
    rat_rows = [[n, f"{cap[n]['rating']} ({cap[n]['count']:,}) {S(cap[n]['url'], 'Capterra reviews', 'Capterra')}" if cap[n] else "—",
                 f"{ios[n]['rating']} ({ios[n]['count']:,}) {S(ios[n]['url'], 'App Store listing', 'Apple')}" if ios[n] else "—"] for n in ORDER]

    # ---------- themes (one quote each, verbatim)
    theme_rows = []
    for n in ORDER:
        for t in C[n]["review_themes"][:4]:
            q = t["quotes"][0]
            theme_rows.append([n, t["theme"], t["sentiment"], f"“{short(q['text'], 120)}” {S(q['url'], 'Reviews', 'Capterra' if 'capterra' in q['url'] else '')}"])

    # ---------- moves
    raw_moves = []
    for n in ORDER:
        dated = sorted([m for m in C[n]["recent_moves"] if re.match(r"20(25|26)-\d\d", str(m.get("date", "")))],
                       key=lambda m: m["date"], reverse=True)[:3]  # 3 most recent per vendor keeps coverage balanced
        raw_moves += [(m["date"][:10], n, m) for m in dated]
    raw_moves.sort(key=lambda r: r[0], reverse=True)
    move_rows = [[re.match(r"\d{4}-\d{2}(?:-\d{2})?", d).group(0), n, short(m["event"], 150) + " " + S(m.get("url", ""), "Announcement", n)] for d, n, m in raw_moves]

    neg = {n: [t["theme"] for t in C[n]["review_themes"] if t["sentiment"] == "negative"] for n in ORDER}
    n_pub = sum(1 for n in ORDER if any(isinstance(t.get("price_monthly_usd"), (int, float, dict)) for t in C[n]["pricing"]["tiers"]))
    entry = {n: min([a for _, a in pts]) for n, pts in ladder if pts}
    hcp_q = next(t for t in C["Housecall Pro"]["review_themes"] if "add-on" in t["theme"].lower() or "price" in t["theme"].lower())["quotes"][0]
    job_q = next(t for t in C["Jobber"]["review_themes"] if "price" in t["theme"].lower())["quotes"][0]
    st_q = next(t for t in C["ServiceTitan"]["review_themes"] if "support" in t["theme"].lower())["quotes"][0]
    wk_note = next((x for x in C["Workiz"]["pricing"].get("notes", []) if "CONFLICT" in x), "")
    S("https://www.workiz.com/llms.txt", "Vendor llms.txt (machine-readable summary)", "Workiz")
    ai_moves = [r for r in move_rows if re.search(r"\bAI\b|Receptionist|assistant|agent", r[2])]

    spec = {
        "meta": {"title": "Field Service Software for Small Contractors: Competitive Intelligence Pack",
                 "subtitle": "Jobber, Housecall Pro, ServiceTitan, Workiz and FieldPulse compared on positioning, pricing, features, customer voice and 2025–26 moves, for a challenger (or the agency pitching one) targeting 1–15-person HVAC, plumbing and electrical shops.",
                 "doc_type": "Competitor intelligence pack", "prepared_for": "Sample deliverable (portfolio)", "prepared_by": "Project Cashflow research desk",
                 "date": "November 2026", "scope": "5 competitors · public sources only · retrieved 28 Nov 2026",
                 "banner": "SAMPLE DELIVERABLE: public sources only, not a client engagement. Prices are list prices on the retrieval date; Black Friday promotions are noted separately.",
                 "accent": "#1f3a5f"},
        "summary": {
            "headline": f"Only {n_pub} of these 5 widely used FSM vendors publish prices, and the two that do now push small contractors toward paid add-ons. Transparent, all-in pricing and real support are the clearest openings for a challenger.",
            "bullets": [
                f"Jobber's entry plan starts at ${entry['Jobber']:.0f}/month billed annually {S(C['Jobber']['pricing']['tiers'][0]['source_url'])}, and Housecall Pro's at ${entry['Housecall Pro']:.0f} {S(C['Housecall Pro']['pricing']['tiers'][0]['source_url'])}. ServiceTitan, Workiz and FieldPulse quote through sales only {S(C['ServiceTitan']['pricing']['tiers'][0].get('source_url', ''))}.",
                f"Customers praise ease of use but complain about add-ons and price creep. A Housecall Pro reviewer: “{short(hcp_q['text'], 90)}” {S(hcp_q['url'])}.",
                f"ServiceTitan wins on depth but loses small shops on price and onboarding. Support after the sale is a recurring complaint {S(st_q['url'])}.",
                f"AI is now table stakes: {len({r[1] for r in ai_moves})} of 5 vendors launched AI receptionists or assistants in 2025–26 (see Section 6).",
                "Openings: published all-in pricing, a free trial with no card, QuickBooks sync that works, and named-human support for 1–15-person shops.",
            ],
            "kpis": [{"label": "Vendors publishing prices", "value": f"{n_pub} of 5", "note": "list prices on pricing pages"},
                     {"label": "Lowest entry price (annual)", "value": f"${min(entry.values()):.0f}/mo", "note": "Jobber Core, 1 user"},
                     {"label": "Capterra rating range", "value": f"{min(c['rating'] for c in cap.values() if c):.1f}–{max(c['rating'] for c in cap.values() if c):.1f}", "note": "on 222–2,750 reviews"},
                     {"label": "Vendors with AI launches", "value": f"{len({r[1] for r in ai_moves})} of 5", "note": "2025–26 announcements"}],
        },
        "sections": [
            {"title": "Positioning and target customers", "blocks": [
                {"type": "table", "columns": ["Vendor", "Headline claim (verbatim)", "Who it targets", "Prices public?", "Trial"], "rows": pos_rows,
                 "align": ["l", "l", "l", "l", "l"], "widths": ["11%", "31%", "26%", "11%", "21%"], "caption": "How each vendor positions itself", "sheet": "Positioning"},
                {"type": "callout", "title": "What this means", "text": "Jobber and Housecall Pro sell simplicity to small owner-operators. ServiceTitan, Workiz and FieldPulse sell growth and AI to teams that will sit through a demo. The 1–5-person shop that wants a price and a trial without a sales call is served by only two vendors."},
            ]},
            {"title": "Pricing", "new_page": True, "blocks": [
                {"type": "chart", "svg": fig_ladder, "caption": "Published price ladders (per month, billed annually; 1-user price where tiered by team size)",
                 "source": "Vendor pricing pages, list prices excluding promotions " + " ".join({S(C[n]['pricing']['tiers'][0].get('source_url', '')) for n in ('Jobber', 'Housecall Pro')}) + "."},
                {"type": "table", "columns": ["Vendor", "Plan", "Monthly", "Annual (per month)", "Source"], "rows": price_rows, "align": ["l", "l", "r", "r", "l"],
                 "caption": "Published list prices (USD per month)", "sheet": "Pricing"},
                {"type": "note", "text": f"Workiz's pricing page says “Request pricing”, but the vendor's own machine-readable summary file lists Standard at $275/mo and Pro at $325/mo (annual, 5 users) [{_IDX['https://www.workiz.com/llms.txt']}]. We treat that as a possibly stale vendor statement, not a current list price. Promotions on the retrieval date (e.g. Housecall Pro 50% off for 3 months, Workiz 90% off for 3 months) are excluded {S(C['Housecall Pro']['pricing']['tiers'][0]['source_url'])}."},
                {"type": "table", "columns": ["Vendor", "Card processing (as published)", "ACH / bank"], "rows": pay_rows, "align": ["l", "l", "l"],
                 "caption": "Payment-processing rates", "source": "Vendor payments pages " + pay_src + ". Rates not published are marked as such."},
            ]},
            {"title": "Feature coverage for small contractors", "blocks": [
                {"type": "table", "columns": ["Feature"] + ORDER, "rows": feat_rows, "align": ["l", "c", "c", "c", "c", "c"],
                 "caption": "Feature availability (✓ included in at least one plan · add-on = paid extra · — = not offered · n/a = not verifiable from public pages)",
                 "source": "Vendor feature and pricing pages; per-cell source URLs are in the workbook.", "sheet": "Features"},
            ]},
            {"title": "Customer voice", "blocks": [
                {"type": "chart", "svg": fig_ratings, "caption": "Average ratings: Capterra vs Apple App Store (US)", "source": "Capterra and App Store listings, 28 Nov 2026 (see Table 5 for review counts)."},
                {"type": "table", "columns": ["Vendor", "Capterra rating (reviews)", "App Store rating (reviews)"], "rows": rat_rows, "align": ["l", "r", "r"],
                 "caption": "Ratings and review counts", "sheet": "Ratings"},
                {"type": "table", "columns": ["Vendor", "Theme", "Tone", "Representative review (verbatim)"], "rows": theme_rows, "align": ["l", "l", "l", "l"],
                 "widths": ["12%", "24%", "9%", "55%"], "caption": "Recurring review themes (4 per vendor; all quotes in the workbook)", "sheet": "Review themes"},
                {"type": "note", "text": "Review samples are not random. Many Capterra reviewers received incentives (flagged per quote in the workbook). Themes show patterns, not prevalence."},
            ]},
            {"title": "Openings for a challenger", "blocks": [
                {"type": "bullets", "items": [
                    f"**Publish one all-in price.** 3 of 5 hide prices, and the two that publish attract add-on complaints: “{short(job_q['text'], 80)}” {S(job_q['url'])}. A simple per-user price with no paid add-ons is a credible differentiator.",
                    f"**Trial without a sales call.** ServiceTitan offers a demo instead of a trial, and FieldPulse states plainly that it has no free trial {S(C['FieldPulse']['pricing']['trial']['url'])}. Small shops can't evaluate either without talking to sales.",
                    f"**Support as a product.** Support quality is a negative theme for ServiceTitan and Workiz {S(st_q['url'])}. A named-human support promise for small accounts directly answers that.",
                    "**QuickBooks that just works.** Sync friction appears in reviews of Housecall Pro and FieldPulse (Section 4). For owner-operators, bookkeeping reliability can tip the decision.",
                    "**Don't compete on 'AI' alone.** With AI receptionists and assistants now announced across the category, AI is expected, not a differentiator.",
                ]},
            ]},
            {"title": "Recent moves (2025–2026)", "blocks": [
                {"type": "table", "columns": ["Date", "Vendor", "Move"], "rows": move_rows, "align": ["l", "l", "l"], "widths": ["12%", "14%", "74%"],
                 "caption": "Product, pricing, leadership and partnership moves", "sheet": "Recent moves"},
            ]},
        ],
        "methodology": ["Facts were collected from each vendor's own website (positioning, pricing, trial, features, announcements), review platforms (Capterra; Apple App Store and Google Play via public listings), and the vendors' press releases. Every fact carries its URL and the retrieval date of 28 November 2026. Review themes were identified from the retrieved review text, and each quote was matched verbatim against it."],
        "limitations": ["G2 ratings could not be retrieved (access blocked). Pricing history could not be verified because archived snapshots were unreachable. Jobber's pages block scripted access, so its prices were extracted with a reading tool and cross-checked against Capterra. Spot-check in a browser before relying on exact figures. Prices change frequently, and the promotions observed expired on 30 November 2026."],
        "sources": SOURCES,
    }
    (HERE / "spec.json").write_text(json.dumps(spec, indent=1))
    print(render(spec, HERE / "output" / "FSM_Competitive_Intelligence_SAMPLE"))
    print("sources", len(SOURCES), "entry", entry, "ai vendors", {r[1] for r in ai_moves})


if __name__ == "__main__":
    main()
