#!/usr/bin/env python3
"""Scan live Freelancer.com projects that fit Claude-assisted fulfillment.

Uses Freelancer's public (unauthenticated) project-search endpoint, then
optionally enriches each hit with buyer info scraped from the public project
page (location, rating, review count, member-since).

Read-only. It never bids, messages, or logs in.

Usage:
  python3 scan_freelancer.py --out ../opportunities/freelancer_scan.jsonl
  python3 scan_freelancer.py --hours 48 --min-usd 30 --enrich 40
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

API = "https://www.freelancer.com/api/projects/0.1/projects/active/"
UA = "Mozilla/5.0 (X11; Linux x86_64) cashflow-scanner/1.0 (read-only)"

# Skill-ID groups (Freelancer "jobs") aligned with service lines we can verify end to end.
SKILL_GROUPS = {
    "data-extraction": [158, 420, 1077, 36],            # PDF, OCR, Data Extraction, Data Processing
    "spreadsheet-automation": [55, 1658, 504, 2501],    # Excel, Google Sheets, VBA, Spreadsheets
    "data-cleaning": [1072, 39],                        # Data Cleansing, Data Entry
    "python-script": [13, 2528, 1977],                  # Python, Pandas, Automation
    "scraping": [95, 1075, 334, 1051, 1679],            # Web Scraping, Data Scraping, Mining, Scrapy, Selenium
    "web-fix": [502, 371, 69, 335, 77, 9, 788],         # Shopify, Shopify Templates, WordPress, HTML, CSS, JS, WooCommerce
    "integration": [1087, 2050, 2823, 3112, 1566, 901], # API, Zapier, Make, n8n, Airtable, JSON
    "reporting": [1503, 3285, 2568, 1383, 1420],        # Power BI, Looker, Data Studio, Data Viz, Data Analysis
}

# Research / analysis profile (v2): deliverables sold as outputs, not code.
SKILL_GROUPS_RESEARCH = {
    "market-research": [339, 2271, 692, 2708, 47, 3108],           # Market Research, Market Analysis, Internet/Product/AI-assisted Research
    "competitive-intel": [1028, 1484, 2270, 1829, 1307],          # Marketing/Business/Digital Strategy, Business/Management Consulting
    "financial-model": [1666, 1665, 1696, 680, 86, 2474, 332],    # Financial Modeling/Forecasting/Budgeting/Analysis/Research, Valuation
    "business-plan": [149, 2077, 2076],                           # Business Plans, Business Plan Writing, Pitch Deck Writing
    "presentation": [80, 436, 1418],                              # PowerPoint, Presentations, slide design
    "report": [123, 194, 2457, 245, 1420],                        # Report Writing, Research Writing, White Paper, Business/Data Analysis
    "ma-diligence": [1306, 3438, 2479, 706],                      # M&A, Due Diligence, Equity/Investment Research
    "grant-proposal": [246, 491],                                 # Grant Writing, Proposal Writing
}
RELEVANT_RESEARCH = re.compile(
    r"\b(research|analys[ie]s|analy[sz]e|report|competitor|competitive|market|industry|feasibility|business plan|"
    r"financial model|projection|forecast|valuation|pitch deck|presentation|deck|powerpoint|due diligence|acquisition|"
    r"m&a|cim|investor|supplier|sourcing|benchmark|landscape|strategy|dashboard|grant|proposal|white ?paper|survey)\b", re.I)
NOT_RESEARCH = re.compile(
    r"\b(spss .*thesis|tutor|teach|lecture|homework|assignment|essay|dissertation|thesis|coursework|exam|"
    r"cold[- ]call|telemarket|appointment|sales (agent|executive|rep)|commission|recruit|lead generation|data entry|"
    r"typing|transcri|translation|logo|video|animation|social media manager|seo backlinks)\b", re.I)

# A listing must mention at least one concrete deliverable we can build and test.
RELEVANT = re.compile(
    r"\b(pdf|excel|spreadsheet|google sheets?|sheet|csv|xlsx|vba|macro|apps script|formula|"
    r"pivot|dashboard|power bi|looker|data studio|python|pandas|script|automat\w*|scrap\w*|"
    r"extract\w*|ocr|parse|invoice|receipt|statement|data (entry|cleaning|cleanup|processing|migration)|"
    r"dedup\w*|clean(ing)? (up )?(the )?data|api|webhook|zapier|make\.com|n8n|airtable|integration|"
    r"shopify|wordpress|woocommerce|theme|plugin|bug|fix|html|css|javascript|liquid|json|database|sql)\b",
    re.I,
)
# Roles that are not deliverable work Claude can do (sales, calls, physical, creative-human, etc.).
NOT_OUR_WORK = re.compile(
    r"\b(sales (partner|closer|executive|agent|representative|manager)|commission[- ]only|commission based|"
    r"telemarket\w*|cold[- ]call\w*|appointment setter|business development (manager|executive)|bde\b|"
    r"recruiter|trainers?|tutor|teacher|photograph\w*|videograph\w*|video edit\w*|animator|animation|"
    r"3d model\w*|logo design|graphic design|illustrat\w*|voice[- ]?over|translator|translation|"
    r"field trial|survey participants?|tester participants?|account holder|virtual assistant|"
    r"social media (manager|management)|influencer|content creators?|ugc|model(s|ing)? needed|"
    r"structural survey|construction|sourcing agent|delivery app|trading bot|forex|crypto)\b",
    re.I,
)

# Currency → rough USD multiplier fallback (API also gives exchange_rate).
BAD_WORDS = re.compile(
    r"\b(assignment|homework|thesis|dissertation|exam|quiz|essay|coursework|university project|"
    r"fake reviews?|review writing|captcha|account creation|bypass|crack|hack into|"
    r"facebook accounts|gmail accounts|instagram followers|casino|betting)\b",
    re.I,
)
HUMAN_ONLY = re.compile(r"\b(no ai|without ai|not use ai|ai[- ]generated (is )?not|human[- ]written only|handwritten|phone calls?|cold call|on[- ]site|onsite|in person|native speaker)\b", re.I)
RECURRING = re.compile(r"\b(ongoing|recurring|weekly|monthly|daily|long[- ]term|regular basis|every (week|month|day)|repeat|more work|future projects|retainer)\b", re.I)


def get_json(url: str, retries: int = 3) -> dict:
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            if attempt == retries - 1:
                print(f"  ! {e} for {url[:90]}", file=sys.stderr)
                return {}
            time.sleep(2 * (attempt + 1))
    return {}


def get_text(url: str) -> str:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.read().decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001
        print(f"  ! page fetch failed {url[:80]}: {e}", file=sys.stderr)
        return ""


def search(job_ids: list[int], offset: int = 0, limit: int = 100) -> list[dict]:
    params = [("limit", limit), ("offset", offset), ("full_description", "true"),
              ("job_details", "true"), ("compact", "true"), ("sort_field", "time_submitted")]
    params += [("jobs[]", j) for j in job_ids]
    url = API + "?" + urllib.parse.urlencode(params)
    d = get_json(url)
    return (d.get("result") or {}).get("projects") or []


def enrich(seo_url: str) -> dict:
    """Pull client facts from the public, logged-out project page."""
    page = get_text("https://www.freelancer.com/projects/" + seo_url)
    out: dict = {}
    if not page:
        return out
    i = page.find("About the client")
    if i < 0:
        i = page.find("About the Client")
    if i >= 0:
        seg = re.sub(r"<script.*?</script>", "", page[i:i + 60000], flags=re.S)
        txt = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", seg)))
        m = re.search(r"About the client\s+(.*?)\s+(\d\.\d)\s+(\d+)\s+Member since ([A-Z][a-z]{2} \d{1,2}, \d{4})", txt, re.I)
        if m:
            out.update(client_location=m.group(1).strip(), client_rating=float(m.group(2)),
                       client_reviews=int(m.group(3)), client_member_since=m.group(4))
    return out


def usd(p: dict, v: float | None) -> float | None:
    if v is None:
        return None
    rate = ((p.get("currency") or {}).get("exchange_rate")) or 1.0
    return round(v * rate, 2)


def score(rec: dict) -> float:
    """0–100 heuristic: winnability × value × fit. Transparent on purpose."""
    s = 50.0
    bmax = rec.get("budget_max_usd") or 0
    bids = rec.get("bid_count") or 0
    age_h = rec.get("age_hours") or 999
    s += min(bmax, 500) / 500 * 15           # value, capped so huge budgets don't dominate
    s -= min(bids, 60) / 60 * 25             # competition
    s += 10 if age_h <= 6 else 5 if age_h <= 24 else 0 if age_h <= 72 else -10
    s += 8 if rec.get("recurring_signal") else 0
    s -= 30 if rec.get("human_only_signal") else 0
    s -= 50 if rec.get("excluded_reason") else 0
    if rec.get("payment_type") == "hourly" and (rec.get("budget_max_usd") or 0) < 10:
        s -= 15
    if rec.get("client_reviews"):
        s += min(rec["client_reviews"], 20) / 20 * 8
    if rec.get("client_rating") and rec["client_rating"] >= 4.5:
        s += 4
    return round(max(0, min(100, s)), 1)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="freelancer_scan.jsonl")
    ap.add_argument("--hours", type=float, default=72, help="max listing age")
    ap.add_argument("--min-usd", type=float, default=25, help="min budget_max in USD (fixed) or USD/h (hourly≥8)")
    ap.add_argument("--enrich", type=int, default=0, help="enrich top-N with client page data")
    ap.add_argument("--pages", type=int, default=3, help="pages of 100 per skill group")
    ap.add_argument("--profile", choices=["data", "research"], default="data")
    args = ap.parse_args()

    now = time.time()
    seen: dict[int, dict] = {}
    groups = SKILL_GROUPS_RESEARCH if args.profile == "research" else SKILL_GROUPS
    relevant = RELEVANT_RESEARCH if args.profile == "research" else RELEVANT
    not_ours = NOT_RESEARCH if args.profile == "research" else NOT_OUR_WORK
    for cat, jids in groups.items():
        for q in range(0, args.pages * 100, 100):
            batch = search(jids, offset=q)
            if not batch:
                break
            oldest_h = (now - min((p.get("time_submitted") or now) for p in batch)) / 3600
            for p in batch:
                pid = p["id"]
                if pid in seen:
                    seen[pid]["matched_groups"].append(cat)
                    continue
                age_h = (now - (p.get("time_submitted") or now)) / 3600
                if age_h > args.hours:
                    continue
                b = p.get("budget") or {}
                ptype = p.get("type")
                bmin, bmax = usd(p, b.get("minimum")), usd(p, b.get("maximum"))
                desc = p.get("description") or p.get("preview_description") or ""
                text = f"{p.get('title','')} {desc}"
                excluded = None
                if not relevant.search(text):
                    continue
                if not_ours.search(p.get("title") or ""):
                    continue
                if BAD_WORDS.search(text):
                    excluded = "academic/ToS-risk keyword: " + BAD_WORDS.search(text).group(0)
                if ptype == "fixed" and (bmax or 0) < args.min_usd:
                    continue
                if ptype == "hourly" and (bmax or 0) < 8:
                    continue
                rec = {
                    "id": f"fl-{pid}",
                    "source_platform": "Freelancer.com",
                    "title": p.get("title"),
                    "url": "https://www.freelancer.com/projects/" + (p.get("seo_url") or str(pid)),
                    "posted_date": datetime.fromtimestamp(p.get("time_submitted") or now, timezone.utc).isoformat(),
                    "age_hours": round(age_h, 1),
                    "budget_min": b.get("minimum"), "budget_max": b.get("maximum"),
                    "currency": (p.get("currency") or {}).get("code"),
                    "budget_min_usd": bmin, "budget_max_usd": bmax,
                    "payment_type": ptype,
                    "bid_count": (p.get("bid_stats") or {}).get("bid_count"),
                    "bid_avg": (p.get("bid_stats") or {}).get("bid_avg"),
                    "skills": [j.get("name") for j in (p.get("jobs") or [])],
                    "category": cat,
                    "matched_groups": [cat],
                    "language": p.get("language"),
                    "description": desc[:4000],
                    "recurring_signal": bool(RECURRING.search(text)),
                    "human_only_signal": bool(HUMAN_ONLY.search(text)),
                    "excluded_reason": excluded,
                    "nda": (p.get("upgrades") or {}).get("NDA"),
                    "sealed": (p.get("upgrades") or {}).get("sealed"),
                    "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "evidence_confidence": "verified-live",
                }
                seen[pid] = rec
            time.sleep(0.7)  # be polite
            if oldest_h > args.hours:
                break
        print(f"[{cat}] cumulative {len(seen)}", file=sys.stderr)

    recs = list(seen.values())
    # English-language only (we write proposals in English).
    recs = [r for r in recs if (r.get("language") or "en") == "en"]
    for r in recs:
        r["score"] = score(r)
    recs.sort(key=lambda r: r["score"], reverse=True)

    if args.enrich:
        for r in recs[: args.enrich]:
            r.update(enrich(r["url"].split("/projects/", 1)[1]))
            r["score"] = score(r)
            time.sleep(1.0)
        recs.sort(key=lambda r: r["score"], reverse=True)

    with open(args.out, "w") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"wrote {len(recs)} → {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
