"""acqeval evaluate listing.json [--out report.md] | acqeval screen listings.csv [--out screened.csv]"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from dataclasses import fields

from .core import SHARE_FIELDS, Listing, classify_business_type, evaluate, report_md, screen  # noqa: F401

FIELD_NAMES = {f.name for f in fields(Listing)}
TRUE_WORDS = {"1", "true", "yes", "y", "verified"}
FALSE_WORDS = {"0", "false", "no", "n", "unverifiable", "not verifiable"}


def parse_number(v, name: str = "value") -> float:
    """'60000', '$60,000', ' 1,500.50 ', 60000 -> float. '55%' -> 0.55. Raises ValueError with the field name."""
    if isinstance(v, bool):
        raise ValueError(f"{name}: expected a number, got {v!r}")
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip()
    pct = s.endswith("%")
    s = re.sub(r"^\$\s*|\s*%$", "", s).replace(" ", "")
    if not re.fullmatch(r"-?(\d{1,3}(,\d{3})+|\d+)(\.\d+)?|-?\.\d+", s):
        raise ValueError(f"{name}: cannot read {v!r} as a number")
    x = float(s.replace(",", ""))
    return x / 100 if pct else x


def parse_bool(v, name: str = "value"):
    """True / False / None (unknown). Anything that is not clearly yes or no is unknown, never False."""
    if v is None or isinstance(v, bool):
        return v
    s = str(v).strip().lower()
    if s in TRUE_WORDS:
        return True
    if s in FALSE_WORDS:
        return False
    if s in ("", "unknown", "?", "null", "none", "n/a", "tbd"):
        return None
    raise ValueError(f"{name}: expected true/false/unknown, got {v!r}")


def _coerce(d: dict) -> Listing:
    if not isinstance(d, dict):
        raise ValueError("listing JSON must be an object")
    kw = {}
    for f in fields(Listing):
        if f.name not in d or d[f.name] in ("", None):
            continue
        v = d[f.name]
        if "float" in str(f.type):
            v = parse_number(v, f.name)
        elif "bool" in str(f.type):
            v = parse_bool(v, f.name)
        kw[f.name] = v
    missing = [n for n in ("name", "type", "asking_price", "ttm_net_profit") if n not in kw]
    if missing:
        raise ValueError(f"missing required field(s): {', '.join(missing)}")
    unknown = set(d) - FIELD_NAMES
    if unknown:
        print(f"warning: ignored fields {sorted(unknown)}", file=sys.stderr)
    return Listing(**kw)


# What "read-only revenue access" means per type (the next step for a listing that passes the screen).
REVENUE_SOURCE = {
    "kdp": "read-only KDP reports", "fba": "read-only Seller Central", "amazon_associates": "read-only Associates reports",
    "content": "read-only ad-network + GA4 access", "affiliate": "read-only affiliate-network + GA4 access",
    "youtube": "read-only YouTube Studio", "ecommerce": "read-only store admin + payment processor",
    "dropshipping": "read-only store admin + payment processor", "digital_product": "read-only sales-platform access",
    "marketplace_app": "read-only marketplace/app-store payouts", "agency": "client contracts + invoices",
}
SCREEN_COLUMNS = ["listing_id", "url", "business_type", "type", "asking", "claimed_annual_profit", "asking_multiple",
                  "indicative_max_bid_if_verified", "flags", "fatal", "next"]


def screen_rows(rows: list[dict]) -> list[dict]:
    """Bulk screen of Team F observed listings. A row that is ruled out (fatal flag, unclassifiable type or bad input)
    gets a blank indicative bid; the evaluator never prices a business it would not buy."""
    out = []
    for row in rows:
        rec = {k: "" for k in SCREEN_COLUMNS}
        rec.update(listing_id=row.get("listing_id", ""), url=row.get("url", ""), business_type=row.get("business_type", ""))
        try:
            ask = parse_number(row.get("asking_price_usd") or "", "asking_price_usd")
            mp_raw = row.get("claimed_monthly_profit_usd")
            mp = parse_number(mp_raw, "claimed_monthly_profit_usd") if (mp_raw or "").strip() else 0.0
        except ValueError as e:
            rec.update(fatal=f"input error: {e}", next="skip — fix the input row")
            out.append(rec)
            continue
        t = classify_business_type(rec["business_type"])
        title = (row.get("url", "").rsplit("/", 1)[-1]).replace("-", " ")
        notes = " | ".join(x for x in (rec["business_type"], row.get("red_flags", ""), row.get("note", "")) if x)
        rec.update(type=t or "unclassified", asking=ask, claimed_annual_profit=mp * 12)
        if t is None:
            rec.update(fatal="business type not recognised", next="skip — classify the business type manually")
            out.append(rec)
            continue
        badge = (row.get("verification_badge_observed") or "").lower()
        try:
            l = Listing(name=rec["listing_id"], type=t, asking_price=ask, ttm_net_profit=mp * 12, title=title,
                        url=rec["url"], notes=notes, verification_badge=("verified" in badge or "vetted" in badge))
            r = evaluate(l)
        except ValueError as e:
            rec.update(fatal=f"input error: {e}", next="skip — fix the input row")
            out.append(rec)
            continue
        rec.update(asking_multiple=r.asking_multiple, flags=" | ".join(r.screening_flags), fatal=" | ".join(r.fatal))
        if r.fatal:
            rec["next"] = "skip — ruled out"
        else:
            rec["indicative_max_bid_if_verified"] = round(r.multiple * max(mp * 12, 0), -2)
            rec["next"] = ("skip — listing red flags" if r.screening_flags
                           else f"request {REVENUE_SOURCE.get(t, 'read-only Stripe/Paddle')} + bank statements before any bid")
        out.append(rec)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="acqeval", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("evaluate", help="full screen of one listing (JSON)"); p.add_argument("path"); p.add_argument("--out")
    p = sub.add_parser("screen", help="bulk red-flag + quick valuation of a CSV of observed listings (Team F format)")
    p.add_argument("path"); p.add_argument("--out")
    a = ap.parse_args(argv)
    if a.cmd == "evaluate":
        try:
            with open(a.path) as f:
                r = evaluate(_coerce(json.load(f)))
        except (ValueError, TypeError) as e:
            print(f"error: {a.path}: {e}", file=sys.stderr)
            return 2
        md = report_md(r)
        if a.out:
            with open(a.out, "w") as f:
                f.write(md)
            print(a.out)
        else:
            print(md)
        return 0
    with open(a.path, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        header = reader.fieldnames or []
    if not rows:
        print(f"error: {a.path}: no listings found (file is empty or has only a header)", file=sys.stderr)
        return 1
    missing = [c for c in ("listing_id", "asking_price_usd", "business_type") if c not in header]
    if missing:
        print(f"error: {a.path}: missing column(s) {', '.join(missing)}", file=sys.stderr)
        return 1
    out = screen_rows(rows)
    fh = open(a.out, "w", newline="") if a.out else sys.stdout
    try:
        w = csv.DictWriter(fh, fieldnames=SCREEN_COLUMNS, lineterminator="\n")
        w.writeheader(); w.writerows(out)
    finally:
        if a.out:
            fh.close()
    if a.out:
        print(f"{a.out}: {len(out)} listings, {sum(1 for o in out if o['next'].startswith('skip'))} flagged to skip, "
              f"{sum(1 for o in out if o['fatal'])} ruled out (no bid)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
