"""acqeval evaluate listing.json [--out report.md] | acqeval screen listings.csv [--out screened.csv]"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from dataclasses import fields

from .core import Listing, evaluate, report_md, screen

FIELD_NAMES = {f.name for f in fields(Listing)}


def _coerce(d: dict) -> Listing:
    kw = {}
    for f in fields(Listing):
        if f.name not in d or d[f.name] in ("", None):
            continue
        v = d[f.name]
        if f.type in ("float", "float | None") or "float" in str(f.type):
            v = float(v)
        elif "bool" in str(f.type):
            v = v if isinstance(v, bool) else str(v).strip().lower() in ("1", "true", "yes", "y")
        kw[f.name] = v
    unknown = set(d) - FIELD_NAMES
    if unknown:
        print(f"warning: ignored fields {sorted(unknown)}", file=sys.stderr)
    return Listing(**kw)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="acqeval", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("evaluate", help="full screen of one listing (JSON)"); p.add_argument("path"); p.add_argument("--out")
    p = sub.add_parser("screen", help="bulk red-flag + quick valuation of a CSV of observed listings (Team F format)")
    p.add_argument("path"); p.add_argument("--out")
    a = ap.parse_args(argv)
    if a.cmd == "evaluate":
        r = evaluate(_coerce(json.load(open(a.path))))
        md = report_md(r)
        if a.out:
            open(a.out, "w").write(md); print(a.out)
        else:
            print(md)
        return 0
    rows = list(csv.DictReader(open(a.path)))
    out = []
    for row in rows:
        try:
            ask = float(row.get("asking_price_usd") or 0)
            mp = float(row.get("claimed_monthly_profit_usd") or 0)
        except ValueError:
            continue
        typ = row.get("business_type", "").lower()
        t = ("saas" if "saas" in typ else "content" if "content" in typ or "blog" in typ else "ecommerce" if "commerce" in typ
             else "extension" if "extension" in typ else "wp_plugin" if "plugin" in typ else "digital_product" if "digital" in typ
             else "saas")
        l = Listing(name=row.get("listing_id", ""), type=t, asking_price=ask, ttm_net_profit=mp * 12, title=row.get("url", "").replace("-", " "),
                    url=row.get("url", ""), verification_badge=("verified" in (row.get("verification_badge_observed") or "").lower()
                                                                or "vetted" in (row.get("verification_badge_observed") or "").lower()))
        r = evaluate(l)
        out.append({"listing_id": l.name, "url": l.url, "type": t, "asking": ask, "claimed_annual_profit": mp * 12,
                    "asking_multiple": r.asking_multiple, "indicative_max_bid_if_verified": round(r.multiple * max(mp * 12, 0), -2),
                    "flags": " | ".join(r.screening_flags), "fatal": " | ".join(r.fatal),
                    "next": "skip" if r.fatal or r.screening_flags else "request read-only Stripe + bank statements"})
    w = csv.DictWriter(open(a.out, "w", newline="") if a.out else sys.stdout, fieldnames=list(out[0]))
    w.writeheader(); w.writerows(out)
    if a.out:
        print(f"{a.out}: {len(out)} listings, {sum(1 for o in out if o['next'] == 'skip')} flagged to skip")
    return 0


if __name__ == "__main__":
    sys.exit(main())
