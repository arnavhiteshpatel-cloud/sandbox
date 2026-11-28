#!/usr/bin/env python3
"""Scan live PeoplePerHour job listings (read-only, logged-out public pages).

Parses the job records PeoplePerHour embeds in its listing pages
(window.PPHReact.initialState), keeps work we can deliver and verify, and
writes JSONL in the shared opportunity schema.

Usage:
  python3 scan_pph.py --out ../opportunities/pph_scan.jsonl --pages 5
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone

UA = "Mozilla/5.0 (X11; Linux x86_64) cashflow-scanner/1.0 (read-only)"
BASE = "https://www.peopleperhour.com/freelance-jobs"
SECTIONS = [
    "technology-programming",
    "technology-programming/programming-coding",
    "technology-programming/website-development",
    "business",
    "admin-support",
    "office-admin",
    "data-entry",
]

RELEVANT = re.compile(
    r"\b(pdf|excel|spreadsheet|google sheets?|csv|xlsx|vba|macro|apps script|formula|pivot|dashboard|"
    r"power bi|looker|python|script|automat\w*|scrap\w*|extract\w*|ocr|parse|invoice|receipt|"
    r"data (entry|cleaning|cleanup|processing|migration)|dedup\w*|api|webhook|zapier|make\.com|n8n|"
    r"airtable|integration|shopify|wordpress|woocommerce|plugin|bug|fix|html|css|javascript|liquid|"
    r"database|sql|report)\b", re.I)
NOT_OUR_WORK = re.compile(
    r"\b(sales|commission|telemarket\w*|cold[- ]call\w*|appointment setter|recruit\w*|tutor|teacher|"
    r"photograph\w*|video|animat\w*|logo|graphic design|illustrat\w*|voice[- ]?over|translat\w*|"
    r"field trial|participants?|tester groups|virtual assistant|social media|influencer|ugc|"
    r"structural|architect\w*|cad\b|seo backlinks?|backlinks?|guest post|essay|assignment|dissertation|"
    r"thesis|homework)\b", re.I)
RECURRING = re.compile(r"\b(ongoing|recurring|weekly|monthly|daily|long[- ]term|regular|every (week|month|day)|retainer|more work|future)\b", re.I)


def fetch(url: str) -> str:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.read().decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001
        print(f"  ! {url}: {e}", file=sys.stderr)
        return ""


def projects_from(page: str) -> list[dict]:
    key = "window.PPHReact.initialState="
    i = page.find(key)
    if i < 0:
        return []
    try:
        state, _ = json.JSONDecoder().raw_decode(page[i + len(key):])
    except json.JSONDecodeError:
        return []
    projs = ((state.get("entities") or {}).get("projects")) or {}
    return [v.get("attributes") or {} for v in projs.values()]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="pph_scan.jsonl")
    ap.add_argument("--pages", type=int, default=5)
    ap.add_argument("--days", type=float, default=10)
    ap.add_argument("--sections", nargs="*", default=None, help="override listing sections (slugs under /freelance-jobs/)")
    args = ap.parse_args()

    now = datetime.now(timezone.utc)
    seen: dict = {}
    for sec in (args.sections or SECTIONS):
        for pg in range(1, args.pages + 1):
            url = f"{BASE}/{sec}" + (f"?page={pg}" if pg > 1 else "")
            page = fetch(url)
            batch = projects_from(page)
            if not batch:
                break
            fresh = 0
            for p in batch:
                pid = p.get("proj_id")
                if not pid or pid in seen:
                    continue
                try:
                    posted = datetime.strptime(p.get("posted_dt", ""), "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
                except ValueError:
                    posted = None
                age_d = (now - posted).total_seconds() / 86400 if posted else None
                if age_d is not None and age_d > args.days:
                    continue
                fresh += 1
                title = p.get("title") or ""
                desc = p.get("proj_desc") or ""
                text = f"{title} {desc}"
                c = p.get("client") or {}
                rec = {
                    "id": f"pph-{pid}",
                    "source_platform": "PeoplePerHour",
                    "title": title,
                    "url": p.get("url"),
                    "posted_date": posted.isoformat() if posted else None,
                    "age_days": round(age_d, 1) if age_d is not None else None,
                    "budget_min": None,
                    "budget_max": p.get("budget"),
                    "currency": p.get("currency"),
                    "budget_max_usd": round(p.get("budget_converted") or 0, 2) or None,
                    "payment_type": "hourly" if "hour" in (p.get("project_type") or "") else "fixed",
                    "prefunded": p.get("isPreFundedJob"),
                    "competition": p.get("proposalCount"),
                    "buyer_info": {
                        "name": c.get("public_name"), "country": c.get("country"),
                        "member_since": c.get("reg_dt"), "verified": c.get("verified"),
                    },
                    "where_can_bid": p.get("where_can_bid"),
                    "deliverable": desc[:600],
                    "description": desc[:4000],
                    "relevant": bool(RELEVANT.search(text)) and not NOT_OUR_WORK.search(title),
                    "recurring_signal": bool(RECURRING.search(text)),
                    "section": sec,
                    "evidence_confidence": "verified-live",
                    "checked_at": now.isoformat(timespec="seconds"),
                }
                seen[pid] = rec
            print(f"[{sec} p{pg}] +{fresh} total {len(seen)}", file=sys.stderr)
            time.sleep(1.0)
            if fresh == 0 and pg > 1:
                break

    recs = sorted(seen.values(), key=lambda r: ((r["competition"] or 0), -(r["budget_max_usd"] or 0)))
    with open(args.out, "w") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"wrote {len(recs)} ({sum(r['relevant'] for r in recs)} relevant) → {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
