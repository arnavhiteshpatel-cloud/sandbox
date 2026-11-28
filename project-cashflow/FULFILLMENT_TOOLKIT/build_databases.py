#!/usr/bin/env python3
"""Build the evidence databases from research/v2 + research/raw + opportunities scans:
  IMMEDIATE_PAID_OPPORTUNITIES.xlsx, WHITE_LABEL_AGENCY_PROSPECTS.xlsx, MONETIZATION_CHANNELS.xlsx, RESEARCH_SOURCES.xlsx
Re-run any time new JSONL arrives (e.g. research/v2/prospects_grants.jsonl)."""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

import xlsxwriter

ROOT = Path(__file__).resolve().parents[1]
V2, RAW, OPP = ROOT / "research" / "v2", ROOT / "research" / "raw", ROOT / "opportunities"
NOW = datetime(2026, 11, 28, tzinfo=timezone.utc)


def jl(p: Path) -> list[dict]:
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text().split("\n") if l.strip()]


def flat(v):
    if v is None:
        return ""
    if isinstance(v, (list, dict)):
        return json.dumps(v, ensure_ascii=False)[:2000]
    return v


class Book:
    def __init__(self, path):
        self.wb = xlsxwriter.Workbook(str(path))
        self.H = self.wb.add_format({"bold": True, "bg_color": "#1F3A5F", "font_color": "white", "text_wrap": True, "valign": "top", "border": 1, "font_name": "Arial"})
        self.W = self.wb.add_format({"text_wrap": True, "valign": "top", "font_name": "Arial", "font_size": 9})
        self.L = self.wb.add_format({"font_color": "#0563C1", "underline": 1, "valign": "top", "font_name": "Arial", "font_size": 9})
        self.T = self.wb.add_format({"bold": True, "font_size": 13, "font_color": "#1F3A5F", "font_name": "Arial"})

    def sheet(self, name, cols, rows, widths, note=None):
        ws = self.wb.add_worksheet(name[:31])
        r0 = 0
        if note:
            ws.write(0, 0, note, self.W); ws.set_row(0, 30); r0 = 1
        ws.write_row(r0, 0, cols, self.H)
        for i, r in enumerate(rows, r0 + 1):
            for j, v in enumerate(r):
                v = flat(v)
                if isinstance(v, str) and v.startswith("http") and " " not in v.strip():
                    ws.write_url(i, j, v.strip()[:2000], self.L, string=v.strip()[:250])
                elif isinstance(v, (int, float)) and not isinstance(v, bool) and v == v:
                    ws.write_number(i, j, v, self.W)
                else:
                    ws.write(i, j, "" if v is None or (isinstance(v, float) and v != v) else str(v)[:3000], self.W)
        for j, w in enumerate(widths):
            ws.set_column(j, j, w)
        ws.freeze_panes(r0 + 1, 2)
        ws.autofilter(r0, 0, r0 + max(len(rows), 1), len(cols) - 1)
        return ws

    def close(self):
        self.wb.close()


def immediate():
    io = jl(V2 / "immediate_opps.jsonl")
    cols = ["Rank", "Title", "URL", "Platform", "Buyer", "Budget", "Posted", "Availability", "Competition", "Experience required", "Deliverables",
            "Claude hours", "Your hours", "Access needed", "Risks", "Win likelihood", "Est. net $", "Est. $/your hour", "Evidence class", "Why ranked here", "Line"]
    w = [5, 40, 30, 11, 30, 14, 10, 12, 16, 22, 40, 8, 8, 18, 30, 16, 9, 9, 16, 40, 10]

    def row(r, rank):
        budget = f"{r.get('budget_min') or ''}–{r.get('budget_max') or ''} {r.get('currency') or ''} {r.get('payment_type') or ''}".strip(" –")
        line = "PRIMARY" if "grant" in (r.get("category") or "") else "fallback"
        return [rank, r.get("title"), r.get("url"), r.get("platform"), r.get("buyer_description"), budget, (r.get("posted_date") or "")[:10],
                r.get("availability"), r.get("competition"), r.get("required_experience"), r.get("deliverables"), r.get("est_claude_hours"),
                r.get("est_personal_hours"), r.get("required_access"), r.get("risks"), r.get("win_likelihood"), r.get("est_net_usd"),
                r.get("est_effective_hourly_usd"), r.get("evidence_class"), r.get("ranking_reason"), line]

    live = [r for r in io if r.get("availability") in ("open-verified", "open-indexed", "unknown")]
    live.sort(key=lambda r: (r.get("availability") != "open-verified", r.get("availability") != "open-indexed", -(r.get("budget_max") or 0)))
    hist = [r for r in io if r.get("availability") == "expired"]
    grant_seen = [  # from WebSearch 2026-11-28 (indexed only; availability unverified)
        ("Grant Research Specialist", "https://www.upwork.com/freelance-jobs/apply/Grant-Research-Specialist_~022090461587643338535/"),
        ("I'm seeking a non-profit grant & funding research specialist", "https://www.upwork.com/freelance-jobs/apply/seeking-non-profit-grant-funding-research-specialist_~022078647877350761995/"),
        ("Grant Writer & Nonprofit Specialist (part-time, 1–3 months; includes foundation research)", "https://www.upwork.com/freelance-jobs/apply/Grant-Writer-Nonprofit-Specialist_~022109647823718602062/"),
        ("Grant Research & Proposal Specialist — Defense, Technology, Public Safety & Startup Funding", "https://www.upwork.com/freelance-jobs/apply/Grant-Research-Proposal-Specialist-Defense-Technology-Public-Safety-Startup-Funding_~022098934508258175821/"),
        ("Experienced Grant Researcher Needed to Build Funding Database for International Arts Project ($500 fixed, posted 2026-06-30)", "https://www.upwork.com/freelance-jobs/apply/Experienced-Grant-Researcher-Needed-Build-Funding-Database-for-International-Arts-Project_~022071994801544131405/"),
        ("Grant Writer & Funding Researcher – Nonprofit", "https://www.upwork.com/freelance-jobs/apply/Grant-Writer-Funding-Researcher-Nonprofit_~022062613462954994429/"),
        ("Experienced U.S. Grant Researcher & Grant Writer", "https://www.upwork.com/freelance-jobs/apply/Experienced-Grant-Researcher-Grant-Writer-Proven-Grant-Funding-Success-Required_~022065866241620016897/"),
        ("Grant Researcher / Grant Writer — Environmental Nonprofit Reforestation Project", "https://www.upwork.com/freelance-jobs/apply/Grant-Researcher-Grant-Writer-Needed-Environmental-Nonprofit-Reforestation-Project_~022055944247877303934/"),
    ]
    fl = [r for r in jl(OPP / "freelancer_research_scan.jsonl")
          if re.search(r"(research|analys|report|business plan|financial model|projection|forecast|deck|presentation|feasibility|competitor|due diligence|market|industry|white ?paper|dashboard|survey|supplier)", r.get("title", ""), re.I)
          and not re.search(r"(structural survey|tree report|cpa review|actor|recruit|screening|journalist|coordinator|tester|influencer|closer|partner|outreach|sales|BPO|trainer|research paper|article|biography|academic|thesis)", r.get("title", ""), re.I)
          and not r.get("excluded_reason") and (r.get("budget_max_usd") or 0) >= 150]
    b = Book(ROOT / "IMMEDIATE_PAID_OPPORTUNITIES.xlsx")
    b.sheet("Immediate queue", cols, [row(r, i) for i, r in enumerate(live, 1)], w,
            note="Open or possibly-open paid assignments (checked 2026-11-28). Upwork blocks automated access: 'open-indexed' = seen in search results only; verify each via the Upwork connector before applying. Kolabtree jobs require credentials the owner may not have.")
    b.sheet("Grant research (verify)", ["#", "Title (as indexed)", "URL", "Line", "Status"],
            [[i, t, u, "Fallback (grant)", "Indexed Sep–Nov 2026; availability unverified"] for i, (t, u) in enumerate(grant_seen, 1)], [4, 70, 70, 10, 36],
            note="Grant-research jobs seen in search indexes on 2026-11-28 — demand evidence for the fallback line; check live status via the Upwork connector.")
    b.sheet("Freelancer.com research (live)", ["ID", "Title", "URL", "Budget (USD est.)", "Bids", "Age (h)", "Client location", "Category", "Description"],
            [[r["id"], r["title"], r["url"], f"{r.get('budget_min_usd') or 0:.0f}–{r.get('budget_max_usd') or 0:.0f} ({r.get('currency')}, {r.get('payment_type')})",
              r.get("bid_count"), r.get("age_hours"), r.get("client_location"), r.get("category"), (r.get("description") or "")[:600]] for r in sorted(fl, key=lambda r: r.get("bid_count") or 0)],
            [12, 46, 40, 22, 6, 7, 18, 16, 80], note="Live Freelancer.com research-type projects ≥ $150 (public API, 2026-11-28). Median competition ~34 bids; most budgets are default bands.")
    b.sheet("Historical demand evidence", cols, [row(r, i) for i, r in enumerate(hist, 1)], w,
            note="Expired assignments kept as evidence of what buyers pay for (not for applying).")
    b.close()
    return len(live), len(grant_seen), len(fl), len(hist)


def fix_price(t: str) -> str:
    t = re.sub(r",? then \$150( each)?", " (or three prepaid for $357)", t)
    return t.replace("$99", "$149")


def prospects():
    v1 = [dict(r, segment=r.get("segment") or "agency-v1", company=r.get("company_name") or r.get("company"),
               evidence_of_outsourcing=r.get("evidence_url"), evidence_of_client_work=r.get("services"), public_contact=r.get("contact_channel"),
               pilot_project=r.get("offer"), potential_recurring_usd_month=r.get("est_value_per_month_usd"), why_need=r.get("approach"),
               evidence_class="explicit-contractor-hiring") for r in jl(RAW / "agencies.jsonl")]
    grants = jl(V2 / "prospects_grants.jsonl")
    for r in grants:
        r.setdefault("segment", "grant-consulting")
        r["evidence_of_client_work"] = r.get("evidence_prospect_research")
        r["evidence_of_outsourcing"] = r.get("evidence_outsourcing_or_hiring")
        r["industry"] = r.get("industry") or "Grant consulting"
        for k in ("pilot_project", "outreach_draft"):  # align the agent's $99/$150 wholesale idea with SERVICE_OFFERINGS.md (no wholesale tier)
            if r.get(k):
                r[k] = fix_price(r[k])
    allp = grants + jl(V2 / "prospects_advisory.jsonl") + jl(V2 / "prospects_marketing.jsonl") + v1
    seen, uniq = set(), []
    for r in allp:
        k = (r.get("company") or "").lower().strip()
        if k and k not in seen:
            seen.add(k); uniq.append(r)
    prim = lambda r: 2 if r.get("segment") == "grant-consulting" else 0
    uniq.sort(key=lambda r: (-(prim(r)), -(float(r.get("fit_score") or 0)), r.get("company") or ""))
    cols = ["Priority", "Company", "Website", "Segment", "Industry", "Services", "Evidence of relevant client work", "Evidence of outsourcing / contractor use",
            "Evidence class", "Public contact (as published)", "Decision-maker role", "Why they might need this", "Best deliverable", "Suggested pilot",
            "Potential recurring $/month", "Outreach channel", "Outreach draft (needs approval)", "Fit (1–5)", "Evidence confidence", "Line"]
    w = [7, 28, 26, 14, 16, 30, 36, 36, 16, 30, 16, 32, 22, 26, 12, 18, 60, 6, 14, 9]
    rows = []
    for i, r in enumerate(uniq, 1):
        line = "Fallback (grant)" if r.get("segment") == "grant-consulting" else "Primary (inbound only)"
        rows.append([i, r.get("company"), r.get("website"), r.get("segment"), r.get("industry"), r.get("services"), r.get("evidence_of_client_work"),
                     r.get("evidence_of_outsourcing"), r.get("evidence_class"), r.get("public_contact"), r.get("decision_maker_role"), r.get("why_need"),
                     r.get("best_deliverable"), r.get("pilot_project"), r.get("potential_recurring_usd_month"), r.get("outreach_channel"), r.get("outreach_draft"),
                     r.get("fit_score"), r.get("evidence_confidence"), line])
    b = Book(ROOT / "WHITE_LABEL_AGENCY_PROSPECTS.xlsx")
    b.sheet("All prospects", cols, rows, w, note=f"{len(rows)} organisations with public evidence (checked 2026-11-28). Grant consultancies (fallback line, the only segment with outreach evidence) first, then by fit. Pilot prices aligned to SERVICE_OFFERINGS.md: $149 per client map, white-label, or 3 prepaid for $357. Contacts copied exactly as published; nothing sent. Evidence classes distinguish hiring/outsourcing evidence from mere prospects.")
    best = [r for r in rows if r[17] and float(r[17]) >= 4][:30] if any(r[17] for r in rows) else rows[:30]
    b.sheet("Top 30", cols, best[:30], w)
    from collections import Counter
    cnt = Counter((r[3], r[8]) for r in rows)
    b.sheet("Evidence summary", ["Segment", "Evidence class", "Count"], [[s, e, n] for (s, e), n in sorted(cnt.items())], [22, 30, 8])
    b.close()
    return len(rows), sum(1 for r in rows if r[19].startswith("Fallback"))


def channels():
    ch = sorted(jl(V2 / "channels.jsonl"), key=lambda r: -(float(r.get("score_1_to_10") or 0)))
    cols = ["Rank", "Platform", "Type", "Score (1–10)", "Buyer traffic evidence", "Competition", "Cost to participate", "Time to first sale", "Reputation barrier",
            "AI policy", "Payment reliability", "Repeat potential", "Personal effort", "Est. monthly profit range", "Rationale", "Sources"]
    w = [5, 22, 14, 8, 40, 30, 22, 16, 22, 34, 22, 14, 14, 16, 50, 50]
    b = Book(ROOT / "MONETIZATION_CHANNELS.xlsx")
    b.sheet("Channels ranked", cols, [[i, r.get("platform"), r.get("channel_type"), r.get("score_1_to_10"), r.get("buyer_traffic_evidence"), r.get("competition"),
                                       r.get("participation_cost"), r.get("time_to_first_sale"), r.get("reputation_barrier"), r.get("ai_policy"), r.get("payment_reliability"),
                                       r.get("repeat_potential"), r.get("personal_effort"), r.get("est_monthly_profit_range_usd"), r.get("rationale"), r.get("sources")]
                                      for i, r in enumerate(ch, 1)], w,
            note="Where customers already buy research, analysis, spreadsheets, data and documents (research/v2/channels.jsonl, 2026-11-28). Used in the plan: Upwork proposals + Project Catalog, PPH Offers, direct outreach.")
    b.close()
    return len(ch)


def sources():
    rows = []
    url_re = re.compile(r"https?://[^\s\)\]\"'<>|,]+")
    for p in sorted(list(V2.glob("*.md")) + list(RAW.glob("*.md")) + list(V2.glob("*.jsonl")) + list(RAW.glob("*.jsonl"))):
        if p.name in ("CONTEXT.md", "SCHEMA.md"):
            continue
        for line in p.read_text(errors="replace").splitlines():
            for u in url_re.findall(line):
                u = u.rstrip(".;:")
                ctx = re.sub(r"\s+", " ", url_re.sub("", line))[:220]
                rows.append((u, p.name, ctx))
    seen, out = {}, []
    for u, f, c in rows:
        if u not in seen:
            seen[u] = len(out); out.append([u, re.sub(r"^https?://(www\.)?", "", u).split("/")[0], f, c, 1])
        else:
            out[seen[u]][4] += 1
    for s in ("01-competitive-intelligence-fsm", "02-market-opportunity-hvac", "03-acquisition-model", "04-grant-funder-report"):
        spec = ROOT / "PORTFOLIO" / s / "spec.json"
        if spec.exists():
            for src in json.loads(spec.read_text()).get("sources", []):
                if src["url"] not in seen:
                    seen[src["url"]] = len(out); out.append([src["url"], re.sub(r"^https?://(www\.)?", "", src["url"]).split("/")[0], f"PORTFOLIO/{s}", src.get("title", ""), 1])
    out.sort(key=lambda r: (r[2], r[1]))
    b = Book(ROOT / "RESEARCH_SOURCES.xlsx")
    b.sheet("Sources", ["URL", "Domain", "Used in", "Context (first mention)", "Mentions"], out, [60, 26, 34, 80, 8],
            note="Every URL cited across research notes, databases and portfolio samples (deduplicated). Evidence quality is recorded per row in the underlying files (verified-live / indexed / secondhand).")
    b.close()
    return len(out)


if __name__ == "__main__":
    print("immediate (live, grant-indexed, freelancer, historical):", immediate())
    print("prospects (total, primary):", prospects())
    print("channels:", channels())
    print("sources:", sources())
