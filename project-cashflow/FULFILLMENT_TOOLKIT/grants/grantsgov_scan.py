#!/usr/bin/env python3
"""Federal opportunity scan via the public Grants.gov API (no key needed).

  python3 grantsgov_scan.py --keywords "workforce development" "behavioral health" --applicant nonprofit501c3 \
      --out jobs/<job>/data/federal_opportunities.xlsx [--max 40]

Pulls posted + forecasted opportunities matching the keywords, fetches each opportunity's detail (eligibility,
award floor/ceiling, estimated total funding, close date, cost sharing, agency contact as published), filters to
the applicant type, and writes a sortable workbook with official links. Eligibility is reported exactly as the
notice states; the human gate re-reads each shortlisted notice before delivery.
"""
from __future__ import annotations

import argparse
import json
import time
import urllib.request
from datetime import datetime

import xlsxwriter

API = "https://api.grants.gov/v1/api"
APPLICANT_CODES = {  # Grants.gov eligibility codes
    "nonprofit501c3": {"12", "25", "99"},          # 501(c)(3) nonprofits (non-higher-ed), "Others", unrestricted
    "nonprofit_no501c3": {"13", "25", "99"},
    "smallbusiness": {"23", "25", "99"},
    "local_government": {"01", "02", "04", "05", "25", "99"},
    "tribal": {"06", "07", "11", "25", "99"},
    "higher_ed": {"20", "06", "25", "99"},
    "any": None,
}


def post(path: str, body: dict) -> dict:
    req = urllib.request.Request(f"{API}/{path}", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--keywords", nargs="+", required=True)
    ap.add_argument("--applicant", default="nonprofit501c3", choices=list(APPLICANT_CODES))
    ap.add_argument("--max", type=int, default=40, help="max opportunities to detail")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    hits = {}
    for kw in a.keywords:
        d = post("search2", {"keyword": kw, "oppStatuses": "forecasted|posted", "rows": 100})
        for h in (d.get("data") or {}).get("oppHits", []):
            hits.setdefault(h["id"], {**h, "matched": kw})
        time.sleep(0.5)
    rows = []
    for oid, h in list(hits.items())[: a.max * 3]:
        try:
            det = (post("fetchOpportunity", {"opportunityId": int(oid)}).get("data") or {})
        except Exception:  # noqa: BLE001
            continue
        syn = det.get("synopsis") or det.get("forecast") or {}
        elig = {e.get("id") for e in (syn.get("applicantTypes") or []) if isinstance(e, dict)}
        codes = APPLICANT_CODES[a.applicant]
        if codes is not None and elig and not (elig & codes):
            continue
        close = h.get("closeDate") or syn.get("responseDate") or syn.get("estApplicationResponseDate") or ""
        cdt = None
        for fmt in ("%m/%d/%Y", "%b %d, %Y %I:%M:%S %p %Z", "%b %d, %Y"):
            try:
                cdt = datetime.strptime(close.replace(" EST", "").replace(" EDT", "").strip(), fmt.replace(" %Z", ""))
                break
            except ValueError:
                continue
        try:
            odt = datetime.strptime(h.get("openDate") or "", "%m/%d/%Y")
        except ValueError:
            odt = None
        if cdt and cdt < datetime.now():
            continue  # closed
        if not cdt and odt and (datetime.now() - odt).days > 548:
            continue  # stale forecast with no date
        if not elig:
            fc = det.get("forecast") or {}
            elig = {e.get("id") for e in (fc.get("applicantTypes") or []) if isinstance(e, dict)}
            syn = syn or fc
        rows.append({
            "Title": h.get("title"), "Number": h.get("number"), "Agency": h.get("agency"), "Status": h.get("oppStatus"),
            "Open date": h.get("openDate"), "Close date (as posted)": cdt.strftime("%Y-%m-%d") if cdt else (close or "not stated"),
            "Award floor": syn.get("awardFloor"), "Award ceiling": syn.get("awardCeiling"), "Expected awards": syn.get("numberOfAwards"),
            "Total program funding": syn.get("estimatedFunding"), "Cost sharing required": syn.get("costSharing"),
            "Eligible applicants (as stated)": "; ".join(e.get("description", "") for e in (syn.get("applicantTypes") or []) if isinstance(e, dict)),
            "Eligibility notes": (syn.get("applicantEligibilityDesc") or "")[:500],
            "Assistance listing(s)": ", ".join(h.get("cfdaList") or []),
            "Matched keyword": h.get("matched"), "Official link": f"https://www.grants.gov/search-results-detail/{oid}",
        })
        if len(rows) >= a.max:
            break
        time.sleep(0.4)
    rows.sort(key=lambda r: r["Close date (as posted)"] if r["Close date (as posted)"][:2] == "20" else "9999")
    wb = xlsxwriter.Workbook(a.out)
    H = wb.add_format({"bold": True, "bg_color": "#1F3A5F", "font_color": "white", "text_wrap": True, "font_name": "Arial"})
    Wf = wb.add_format({"text_wrap": True, "valign": "top", "font_name": "Arial", "font_size": 9})
    ws = wb.add_worksheet("Federal opportunities")
    cols = list(rows[0].keys()) if rows else ["Title"]
    ws.write_row(0, 0, cols, H)
    for i, r in enumerate(rows, 1):
        for j, c in enumerate(cols):
            v = r.get(c)
            ws.write(i, j, "" if v in (None, "none") else v, Wf)
    for j, wdt in enumerate([50, 18, 28, 11, 11, 14, 11, 11, 9, 13, 9, 40, 50, 14, 18, 44][: len(cols)]):
        ws.set_column(j, j, wdt)
    ws.freeze_panes(1, 1)
    ws.autofilter(0, 0, max(len(rows), 1), len(cols) - 1)
    ws2 = wb.add_worksheet("About")
    ws2.write(0, 0, f"Source: Grants.gov public API (search2 + fetchOpportunity), retrieved {datetime.now():%Y-%m-%d}. Keywords: {', '.join(a.keywords)}. Applicant filter: {a.applicant}. Eligibility as stated in each notice; confirm on the official link before applying.", Wf)
    ws2.set_column(0, 0, 120)
    wb.close()
    print(f"{len(hits)} hits → {len(rows)} eligible opportunities detailed → {a.out}")


if __name__ == "__main__":
    main()
