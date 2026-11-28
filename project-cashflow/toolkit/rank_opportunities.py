#!/usr/bin/env python3
"""Merge every opportunity source into one ranked database.

Inputs (JSONL, shared schema): research/raw/*_opps.jsonl, opportunities/*_scan.jsonl
Output: opportunities/opportunity_database.xlsx (+ .csv)

Scoring follows the brief's weights. Every assumption is a named constant
below so it can be argued with and changed — these are ESTIMATES for a new
profile with no reviews, not measured rates. Replace them with our own
observed rates as soon as we have any (see tracking/pipeline.csv).
"""
from __future__ import annotations

import csv
import json
import math
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import xlsxwriter

ROOT = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 11, 28, tzinfo=timezone.utc)

WEIGHTS = {"p_payment": .25, "net_income": .20, "low_labor": .20, "recurring": .15, "speed": .10, "low_cost": .05, "reliability": .05}

# Base chance that ONE well-targeted application from a no-review profile turns into paid work.
BASE_WIN = {"Upwork": .03, "Freelancer.com": .01, "PeoplePerHour": .03, "Reddit": .03, "HN": .02,
            "We Work Remotely": .02, "Algora": .15, "Bounty": .15, "Contest": .01, "Agency": .03, "default": .02}
# Chance the money actually arrives once won (escrow vs informal).
PAY_RELIABILITY = {"Upwork": .95, "Freelancer.com": .85, "PeoplePerHour": .9, "Reddit": .7, "HN": .85,
                   "We Work Remotely": .85, "Algora": .95, "Bounty": .9, "Contest": .9, "Agency": .85, "default": .8}
FEE = {"Upwork": .10, "Freelancer.com": .10, "PeoplePerHour": .20, "Reddit": .03, "Algora": .0,
       "Bounty": .0, "Contest": .0, "default": .05}
APP_COST_USD = {"Upwork": 2.0, "Freelancer.com": 1.0, "PeoplePerHour": 0.0, "default": 0.0}
PERSONAL_HOURS = {"data-extraction": 1.5, "spreadsheet-automation": 1.5, "data-cleaning": 1.0, "python-script": 2.0,
                  "scraping": 1.5, "web-fix": 2.0, "integration": 2.5, "reporting": 2.0, "research": 2.0,
                  "oss-bounty": 2.5, "shopify": 2.0, "contest": 4.0, "default": 2.5}
RELIABILITY = {"data-extraction": .9, "data-cleaning": .9, "spreadsheet-automation": .85, "scraping": .8,
               "reporting": .85, "python-script": .8, "research": .75, "web-fix": .7, "shopify": .7,
               "integration": .65, "oss-bounty": .6, "contest": .5, "default": .6}
RECURRING = {"none": 0, "low": .33, "medium": .66, "high": 1.0}

EXCLUDE_PATTERNS = [
    (r"\b(hack|emulator hack|cheat|bypass|crack)\b", "game cheating / circumvention"),
    (r"account holder|rent (your|an) account|use your account", "account renting (platform ToS violation)"),
    (r"\b(assignment|homework|dissertation|thesis|exam|coursework)\b", "academic work"),
    (r"identify the (shopify )?store behind|osint", "de-anonymising a person/business — privacy risk"),
    (r"fake review|review writing", "fake reviews"),
    (r"\bcasino|betting|gambl", "gambling"),
    (r"trading (bot|engine)|forex|crypto(currency)? trading", "trading systems (out of scope: user already tested; high support risk)"),
    (r"\bno ai\b|without ai|ai[- ]generated (work|content) (is )?not (allowed|accepted)", "buyer prohibits AI use"),
    (r"cold[- ]call|telecall|appointment setter|telemarket", "human calling work"),
    (r"\b(mail|post) .* via usps|physical|on[- ]?site", "physical presence required"),
]


def platform_key(src: str) -> str:
    s = (src or "").lower()
    for k in ("upwork", "freelancer.com", "peopleperhour", "reddit", "algora", "we work remotely"):
        if k in s:
            return {"upwork": "Upwork", "freelancer.com": "Freelancer.com", "peopleperhour": "PeoplePerHour",
                    "reddit": "Reddit", "algora": "Algora", "we work remotely": "We Work Remotely"}[k]
    if s.startswith("hn"):
        return "HN"
    if "bounty" in s or "opire" in s or "issuehunt" in s or "expensify" in s or "github" in s or "superteam" in s:
        return "Bounty"
    if any(k in s for k in ("contest", "hackathon", "devpost", "code4rena", "sherlock", "kaggle", "cantina", "codehawks")):
        return "Contest"
    return "default"


def g(d: dict, k: str, default):
    return d.get(k, default.get("default"))


def usd_value(r: dict) -> float | None:
    if r.get("budget_max_usd"):
        lo_usd = r.get("budget_min_usd") or r["budget_max_usd"]
        v = (float(lo_usd) + float(r["budget_max_usd"])) / 2  # platform budget bands: use the midpoint, not the max
        if (r.get("payment_type") or "") == "hourly":
            v *= r.get("assumed_hours", 8)
        return round(v, 2)
    lo, hi = r.get("budget_min"), r.get("budget_max")
    vals = [float(v) for v in (lo, hi) if isinstance(v, (int, float))]
    if not vals:
        return None
    v = sum(vals) / len(vals)
    cur = (r.get("currency") or "USD").upper()
    rate = {"USD": 1, "GBP": 1.31, "EUR": 1.16, "AUD": .66, "CAD": .72, "INR": .0108}.get(cur, 1)
    v *= rate
    if (r.get("payment_type") or "") == "hourly":
        v *= r.get("assumed_hours", 8)  # small first engagement
    return round(v, 2)


def competition_count(r: dict) -> int | None:
    for k in ("bid_count", "competition"):
        v = r.get(k)
        if isinstance(v, (int, float)):
            return int(v)
        if isinstance(v, str):
            m = re.findall(r"\d+", v)
            if m:
                return int(m[-1]) if "+" not in v else int(m[0]) + 10
    return None


def age_days(r: dict) -> float | None:
    if r.get("age_hours") is not None:
        return r["age_hours"] / 24
    if r.get("age_days") is not None:
        return r["age_days"]
    p = r.get("posted_date")
    if not p:
        return None
    try:
        dt = datetime.fromisoformat(str(p).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return max((NOW - dt).total_seconds() / 86400, 0)
    except ValueError:
        return None


def recurring_level(r: dict) -> str:
    v = (r.get("recurring_potential") or "").lower()
    if v in RECURRING:
        return v
    return "medium" if r.get("recurring_signal") else "low"


def score(r: dict) -> dict:
    pk = platform_key(r.get("source_platform", ""))
    cat = (r.get("category") or "default").lower()
    text = f"{r.get('title','')} {r.get('deliverable') or ''} {r.get('description') or ''} {r.get('notes') or ''}"
    excluded = next((why for pat, why in EXCLUDE_PATTERNS if re.search(pat, text, re.I)), None)
    if r.get("excluded_reason"):
        excluded = excluded or r["excluded_reason"]

    comp = competition_count(r)
    p = g(BASE_WIN, pk, BASE_WIN)
    if pk == "Contest" and re.search(r"audit|security|smart contract|immunefi|cantina|sherlock", text, re.I):
        p = .002  # newcomers rarely place in audit contests (see research/raw/contests_notes.md)
    if comp is not None:
        if pk in ("Algora", "Bounty"):
            p *= 1.6 if comp == 0 else 1.0 if comp <= 2 else .5 if comp <= 5 else .25
        else:
            p *= 2.0 if comp <= 5 else 1.5 if comp <= 15 else 1.0 if comp <= 30 else .6 if comp <= 60 else .35
    age = age_days(r)
    if age is not None and pk not in ("Algora", "Bounty", "Contest"):
        p *= 1.3 if age <= 1 else 1.0 if age <= 3 else .6 if age <= 7 else .3 if age <= 14 else .1
    if (r.get("evidence_confidence") or "") == "indexed":
        p *= .7  # may already be filled/closed
    p = min(p, .6)
    p_pay = p * g(PAY_RELIABILITY, pk, PAY_RELIABILITY)

    gross = usd_value(r)
    net = gross * (1 - g(FEE, pk, FEE)) if gross else None
    hours = r.get("est_personal_hours") or g(PERSONAL_HOURS, cat, PERSONAL_HOURS)
    try:
        hours = float(re.findall(r"[\d.]+", str(hours))[0])
    except (IndexError, ValueError):
        hours = g(PERSONAL_HOURS, cat, PERSONAL_HOURS)
    rec = recurring_level(r)
    speed = .2 if (r.get("payment_type") == "salary-contract") else (
        1.0 if age is not None and age <= 2 else .7 if age is not None and age <= 7 else .4 if age is not None and age <= 14 else .15)
    app_cost = g(APP_COST_USD, pk, APP_COST_USD)

    comps = {
        # log scale: 0.2% → 0, 30% → 1. A likely $150 win must beat a long-shot $5,000.
        "p_payment": max(0.0, min(1.0, (math.log10(max(p_pay, 1e-4)) - math.log10(.002)) / (math.log10(.3) - math.log10(.002)))),
        "net_income": min(math.log10(1 + (net or 0)) / math.log10(1001), 1),  # $1,000 net ≈ full marks
        "low_labor": 1 / (1 + hours / 2),
        "recurring": RECURRING[rec],
        "speed": speed,
        "low_cost": 1 - min(app_cost / 10, 1),
        "reliability": g(RELIABILITY, cat, RELIABILITY),
    }
    total = round(100 * sum(WEIGHTS[k] * v for k, v in comps.items()), 1)
    if excluded:
        total = 0.0
    ev = round((net or 0) * p_pay, 2)
    return {"platform": pk, "category": cat, "competition_n": comp, "age_days": round(age, 1) if age is not None else None,
            "value_usd": gross, "net_if_won_usd": round(net, 2) if net else None, "p_win_est": round(p, 3),
            "p_paid_est": round(p_pay, 3), "expected_value_usd": ev, "personal_hours_est": hours,
            "recurring": rec, "score": total, "excluded": excluded,
            "ev_per_personal_hour": round(ev / (hours + .3), 2) if hours else None,  # +0.3h to write/approve the application
            **{f"c_{k}": round(v, 2) for k, v in comps.items()}}


def load_all() -> list[dict]:
    files = sorted((ROOT / "research" / "raw").glob("*_opps.jsonl")) + sorted((ROOT / "opportunities").glob("*_scan.jsonl"))
    rows = []
    for f in files:
        for line in f.read_text().split("\n"):  # not splitlines(): descriptions contain U+2028
            if not line.strip():
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                print(f"  ! skipped malformed line in {f.name}", file=sys.stderr)
                continue
            if f.name == "freelancer_scan.jsonl" and not strong_fit(r):
                continue
            if f.name == "pph_scan.jsonl" and not (r.get("relevant") and strong_fit(r)):
                continue
            r["_file"] = f.name
            rows.append(r)
    return rows


STRONG = re.compile(r"(pdf|excel|sheet|csv|spreadsheet|vba|macro|script|python|scrap|extract|invoice|automat|dashboard|power bi|"
                    r"shopify|wordpress|woocommerce|bug|fix|api|integrat|n8n|zapier|airtable|data (entry|clean|migration)|report)", re.I)
NOT_FIT = re.compile(r"(lead gen|leads|email research|emails|typing|transcrib|telecall|sales|copywrit|growth|kubernetes|USPS|"
                     r"music contract|legal pa|tamil|layout typing|photo|video|sourcing|platform with me|MVP|website build|redesign|"
                     r"subscription website|web app|marketing|seo|\bads\b|figma|animation|matchmaking|auction|ios|android|paid media|web design|penetration|thermograph|drawings|accounts signed|growth|cartoon|cgi|warrant|quality control|football)", re.I)


def strong_fit(r: dict) -> bool:
    return bool(STRONG.search(r.get("title", ""))) and not NOT_FIT.search(r.get("title", ""))


def main() -> None:
    rows = load_all()
    out = []
    for r in rows:
        s = score(r)
        out.append({
            "rank": None, "score": s["score"], "id": r.get("id"), "platform": s["platform"], "source": r.get("source_platform"),
            "title": r.get("title"), "url": r.get("url"), "posted": (r.get("posted_date") or "")[:10], "age_days": s["age_days"],
            "budget": f"{r.get('budget_min') or ''}–{r.get('budget_max') or ''} {r.get('currency') or ''} {r.get('payment_type') or ''}".strip(),
            "value_usd": s["value_usd"], "net_if_won_usd": s["net_if_won_usd"], "competition": s["competition_n"],
            "p_win_est": s["p_win_est"], "p_paid_est": s["p_paid_est"], "expected_value_usd": s["expected_value_usd"],
            "personal_hours_est": s["personal_hours_est"], "ev_per_personal_hour": s["ev_per_personal_hour"],
            "recurring": s["recurring"], "category": s["category"],
            "buyer_info": json.dumps(r.get("buyer_info"), ensure_ascii=False) if isinstance(r.get("buyer_info"), dict) else (r.get("buyer_info") or
                          ", ".join(f"{k}={r[k]}" for k in ("client_location", "client_reviews", "client_member_since") if r.get(k) is not None)),
            "ai_policy_notes": r.get("ai_policy_notes") or "",
            "deliverable": (r.get("deliverable") or r.get("description") or "")[:500],
            "evidence_confidence": r.get("evidence_confidence"), "excluded": s["excluded"] or "",
            "checked_at": r.get("checked_at"), "notes": r.get("notes") or "", "file": r["_file"],
            **{k: v for k, v in s.items() if k.startswith("c_")},
        })
    out.sort(key=lambda x: (-(x["score"]), -(x["expected_value_usd"] or 0)))
    for i, o in enumerate(out, 1):
        o["rank"] = i

    odir = ROOT / "opportunities"
    with open(odir / "opportunity_database.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)

    wb = xlsxwriter.Workbook(str(odir / "opportunity_database.xlsx"))
    hdr = wb.add_format({"bold": True, "bg_color": "#1f4e79", "font_color": "white", "text_wrap": True, "valign": "top", "border": 1})
    link = wb.add_format({"font_color": "#0563c1", "underline": 1})
    wrap = wb.add_format({"text_wrap": True, "valign": "top"})
    cols = ["rank", "score", "platform", "title", "url", "posted", "age_days", "budget", "value_usd", "competition",
            "p_win_est", "expected_value_usd", "personal_hours_est", "ev_per_personal_hour", "recurring", "category",
            "evidence_confidence", "buyer_info", "ai_policy_notes", "excluded", "deliverable", "notes", "id"]
    widths = [5, 6, 13, 46, 30, 10, 7, 22, 9, 9, 8, 9, 8, 9, 9, 15, 12, 30, 30, 26, 60, 40, 22]

    def sheet(name, rows_):
        ws = wb.add_worksheet(name)
        ws.write_row(0, 0, cols, hdr)
        for i, o in enumerate(rows_, 1):
            for j, c in enumerate(cols):
                v = o.get(c)
                if c == "url" and v:
                    ws.write_url(i, j, v, link, string=v[:60])
                elif v is None:
                    ws.write_blank(i, j, None)
                else:
                    ws.write(i, j, v)
        for j, wdt in enumerate(widths):
            ws.set_column(j, j, wdt, wrap if wdt >= 40 else None)
        ws.freeze_panes(1, 4)
        ws.autofilter(0, 0, max(len(rows_), 1), len(cols) - 1)
        ws.conditional_format(1, 1, max(len(rows_), 1), 1, {"type": "data_bar", "bar_color": "#7fb3e0"})

    live = [o for o in out if not o["excluded"]]
    sheet("Ranked", live)
    sheet("Excluded", [o for o in out if o["excluded"]])
    m = wb.add_worksheet("Method")
    m.set_column(0, 0, 130)
    lines = [
        "How opportunities are scored (0–100). All rates are ESTIMATES for a no-review profile; replace with observed rates.",
        "Weights: " + ", ".join(f"{k} {int(v*100)}%" for k, v in WEIGHTS.items()),
        "p_win_est = platform base rate × competition factor × freshness factor × 0.7 if only seen in search snippets.",
        "Base win rates: " + ", ".join(f"{k} {v:.0%}" for k, v in BASE_WIN.items()),
        "expected_value_usd = net-if-won (after platform fee) × p_win × payment reliability. ev_per_personal_hour includes 0.3h to approve an application.",
        "Hourly jobs are valued at 8 hours for a first engagement. Currency converted at approximate late-2026 rates.",
        "Excluded = scored 0 with the reason shown (academic work, ToS violations, privacy risk, no-AI buyers, human-only work, trading).",
        f"Sources: {', '.join(sorted({o['file'] for o in out}))}. Generated {datetime.now():%Y-%m-%d %H:%M} UTC.",
        f"Counts: {len(out)} relevant opportunities kept ({len(live)} ranked, {len(out) - len(live)} excluded).",
    ]
    for i, t in enumerate(lines):
        m.write(i, 0, t, wrap)
    wb.close()
    print(f"{len(out)} opportunities → {len(live)} ranked, {len(out)-len(live)} excluded", file=sys.stderr)
    for o in live[:25]:
        print(f"{o['rank']:>3} {o['score']:5} {o['platform'][:10]:10} ${o['value_usd'] or 0:>7.0f} c={o['competition']} "
              f"p={o['p_win_est']:.3f} EV=${o['expected_value_usd']:.1f} {o['title'][:60]}")


if __name__ == "__main__":
    main()
