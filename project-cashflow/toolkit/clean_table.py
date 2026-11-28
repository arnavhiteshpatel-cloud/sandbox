#!/usr/bin/env python3
"""Clean and de-duplicate a messy table (CSV/XLSX) with a full audit trail.

Column roles are declared on the command line, e.g.
  python3 clean_table.py contacts.csv --out cleaned.xlsx \
      --name full_name --email email --phone phone --date signup_date \
      --state state --title company --key email,phone --fuzzy full_name

Output workbook sheets:
  Cleaned        one row per surviving record (+ source row numbers)
  Duplicates     every duplicate group: which row was kept and why
  Change Log     every cell changed: row, column, before, after, rule
  Issues         values that could not be fixed automatically (bad email, unparseable date…)
  Summary        counts by rule, rows in/out
Nothing is dropped silently: removed rows appear in Duplicates, unfixable values in Issues.
"""
from __future__ import annotations

import argparse
import re
from collections import defaultdict
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path

import pandas as pd
import xlsxwriter

US_STATES = {
    "alabama": "AL", "alaska": "AK", "arizona": "AZ", "arkansas": "AR", "california": "CA", "colorado": "CO",
    "connecticut": "CT", "delaware": "DE", "florida": "FL", "georgia": "GA", "hawaii": "HI", "idaho": "ID",
    "illinois": "IL", "indiana": "IN", "iowa": "IA", "kansas": "KS", "kentucky": "KY", "louisiana": "LA",
    "maine": "ME", "maryland": "MD", "massachusetts": "MA", "michigan": "MI", "minnesota": "MN",
    "mississippi": "MS", "missouri": "MO", "montana": "MT", "nebraska": "NE", "nevada": "NV",
    "new hampshire": "NH", "new jersey": "NJ", "new mexico": "NM", "new york": "NY", "north carolina": "NC",
    "north dakota": "ND", "ohio": "OH", "oklahoma": "OK", "oregon": "OR", "pennsylvania": "PA",
    "rhode island": "RI", "south carolina": "SC", "south dakota": "SD", "tennessee": "TN", "texas": "TX",
    "utah": "UT", "vermont": "VT", "virginia": "VA", "washington": "WA", "west virginia": "WV",
    "wisconsin": "WI", "wyoming": "WY", "district of columbia": "DC",
}
EMAIL_RE = re.compile(r"^[a-z0-9._%+'-]+@[a-z0-9.-]+\.[a-z]{2,}$")
DATE_FORMATS = ["%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%d-%b-%Y", "%b %d, %Y", "%B %d, %Y", "%Y/%m/%d", "%m-%d-%Y"]
PARTICLES = {"van", "von", "de", "da", "del", "di", "la", "le", "bin"}


class Cleaner:
    def __init__(self) -> None:
        self.changes: list[tuple] = []   # (src_row, column, before, after, rule)
        self.issues: list[tuple] = []    # (src_row, column, value, problem)

    def log(self, row, col, before, after, rule):
        if (before if before == before else None) != after:  # NaN-safe compare
            self.changes.append((row, col, before, after, rule))

    # ---- rules -------------------------------------------------------
    @staticmethod
    def ws(v):
        return re.sub(r"\s+", " ", str(v)).strip() if isinstance(v, str) else v

    def name(self, v):
        if not isinstance(v, str) or not v.strip():
            return v
        parts = []
        for w in self.ws(v).split(" "):
            lw = w.lower()
            if lw in PARTICLES and parts:
                parts.append(lw)
            elif re.match(r"^(mc|mac)[a-z]{3,}$", lw):
                parts.append(lw[:2].title() + lw[2:].title() if lw.startswith("mc") else lw.title())
            else:
                parts.append("-".join("'".join(p.capitalize() for p in seg.split("'")) for seg in lw.split("-")))
        return " ".join(parts)

    def email(self, v, row, col):
        if not isinstance(v, str) or not v.strip():
            return v
        e = v.strip().lower().replace(" ", "").rstrip(".,;")
        e = re.sub(r"^mailto:", "", e)
        if not EMAIL_RE.match(e):
            self.issues.append((row, col, v, "Invalid email format — left as-is for review"))
            return v.strip()
        return e

    def phone(self, v, row, col, default_cc="1"):
        if v is None or (isinstance(v, float) and v != v) or not str(v).strip():
            return v
        s = str(v)
        ext = ""
        m = re.search(r"(?:x|ext\.?|extension)\s*(\d{1,6})\s*$", s, re.I)
        if m:
            ext, s = m.group(1), s[: m.start()]
        d = re.sub(r"\D", "", s)
        if len(d) == 10:
            out = f"+{default_cc} {d[:3]}-{d[3:6]}-{d[6:]}"
        elif len(d) == 11 and d.startswith(default_cc):
            out = f"+{default_cc} {d[1:4]}-{d[4:7]}-{d[7:]}"
        else:
            self.issues.append((row, col, v, f"Phone has {len(d)} digits — cannot normalise confidently"))
            return str(v).strip()
        return out + (f" x{ext}" if ext else "")

    def date(self, v, row, col):
        if v is None or (isinstance(v, float) and v != v) or not str(v).strip():
            return v
        if isinstance(v, (pd.Timestamp, datetime)):
            return v.strftime("%Y-%m-%d")
        s = self.ws(str(v))
        for f in DATE_FORMATS:
            try:
                return datetime.strptime(s, f).strftime("%Y-%m-%d")
            except ValueError:
                pass
        self.issues.append((row, col, v, "Unrecognised date format — left as-is"))
        return v

    def state(self, v, row, col):
        if not isinstance(v, str) or not v.strip():
            return v
        s = self.ws(v)
        if s.upper() in US_STATES.values():
            return s.upper()
        code = US_STATES.get(s.lower().rstrip("."))
        if code:
            return code
        self.issues.append((row, col, v, "Unknown state/region — left as-is"))
        return s

    def title(self, v):
        if not isinstance(v, str) or not v.strip():
            return v
        s = self.ws(v)
        return s if (any(c.islower() for c in s) and any(c.isupper() for c in s)) else s.title()


def norm_key(v) -> str:
    return re.sub(r"[^a-z0-9]", "", str(v).lower()) if v is not None and v == v else ""


def completeness(row: pd.Series) -> int:
    return int(row.notna().sum() - (row.astype(str).str.strip() == "").sum())


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    for role in ("name", "email", "phone", "date", "state", "title"):
        ap.add_argument(f"--{role}", nargs="*", default=[], help=f"columns treated as {role}")
    ap.add_argument("--key", default="", help="comma-separated columns: rows equal on ANY one of these (normalised) are duplicates")
    ap.add_argument("--fuzzy", default="", help="column for near-duplicate names within the same key block")
    ap.add_argument("--fuzzy-threshold", type=float, default=0.88)
    args = ap.parse_args()

    df = pd.read_excel(args.src) if args.src.suffix.lower() in {".xlsx", ".xls"} else pd.read_csv(args.src, dtype=str, keep_default_na=False)
    df = df.replace({"": None})
    df.insert(0, "_source_row", range(2, len(df) + 2))  # spreadsheet row numbers (header = row 1)
    c = Cleaner()

    for col in df.columns[1:]:
        for i in df.index:
            v0 = df.at[i, col]
            v = c.ws(v0)
            row = df.at[i, "_source_row"]
            rule = "trim/whitespace"
            if col in args.name:
                v, rule = c.name(v), "name case"
            elif col in args.email:
                v, rule = c.email(v, row, col), "email normalise"
            elif col in args.phone:
                v, rule = c.phone(v, row, col), "phone normalise"
            elif col in args.date:
                v, rule = c.date(v, row, col), "date → ISO"
            elif col in args.state:
                v, rule = c.state(v, row, col), "state → 2-letter"
            elif col in args.title:
                v, rule = c.title(v), "title case"
            if v is not v0 and v != v0:
                c.log(row, col, v0, v, rule)
                df.at[i, col] = v

    # ---- de-duplication: union-find over shared normalised keys, then fuzzy names
    keys = [k.strip() for k in args.key.split(",") if k.strip()]
    parent = list(range(len(df)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    reason: dict[tuple[int, int], str] = {}
    for k in keys:
        buckets = defaultdict(list)
        for pos, v in enumerate(df[k].tolist()):
            nk = norm_key(v)
            if nk:
                buckets[nk].append(pos)
        for members in buckets.values():
            for m in members[1:]:
                a, b = find(members[0]), find(m)
                if a != b:
                    parent[b] = a
                    reason[(members[0], m)] = f"same {k}"
    if args.fuzzy:
        names = [norm_key(v) for v in df[args.fuzzy].tolist()]
        comp = defaultdict(list)
        for pos in range(len(df)):
            # block by company or first letter to keep this O(n·k)
            block = (norm_key(df.iloc[pos].get(args.title[0])) if args.title else "") or names[pos][:1]
            comp[block].append(pos)
        for members in comp.values():
            for x in range(len(members)):
                for y in range(x + 1, len(members)):
                    a, b = members[x], members[y]
                    if names[a] and names[b] and find(a) != find(b):
                        r = SequenceMatcher(None, names[a], names[b]).ratio()
                        if r >= args.fuzzy_threshold:
                            c.issues.append((df.iloc[b]["_source_row"], args.fuzzy, df.iloc[b][args.fuzzy],
                                             f"Possible duplicate of row {df.iloc[a]['_source_row']} "
                                             f"('{df.iloc[a][args.fuzzy]}', similarity {r:.2f}) — NOT merged, please confirm"))

    groups = defaultdict(list)
    for pos in range(len(df)):
        groups[find(pos)].append(pos)
    keep, dup_rows = [], []
    for gid, members in groups.items():
        if len(members) == 1:
            keep.append(members[0])
            continue
        best = max(members, key=lambda p: (completeness(df.iloc[p]), -p))
        keep.append(best)
        for m in members:
            dup_rows.append((gid, df.iloc[m]["_source_row"], "KEPT" if m == best else "removed",
                             "most complete record" if m == best else
                             next((v for (a, b), v in reason.items() if b == m or a == m), "same key"),
                             *[df.iloc[m][k] for k in keys]))
    cleaned = df.iloc[sorted(keep)].copy()
    # merged-in source rows for traceability
    src_map = {find(p): ",".join(str(df.iloc[m]["_source_row"]) for m in groups[find(p)]) for p in keep}
    cleaned.insert(1, "_merged_rows", [src_map[find(p)] for p in sorted(keep)])

    # ---- workbook
    wb = xlsxwriter.Workbook(str(args.out))
    hdr = wb.add_format({"bold": True, "bg_color": "#1f4e79", "font_color": "white", "border": 1})
    title = wb.add_format({"bold": True, "font_size": 14})
    kept = wb.add_format({"bg_color": "#d1e7dd"})
    rem = wb.add_format({"bg_color": "#f8d7da"})

    def sheet(name, cols, rows, widths=None):
        ws = wb.add_worksheet(name)
        ws.write_row(0, 0, cols, hdr)
        for r, row in enumerate(rows, 1):
            ws.write_row(r, 0, ["" if (v is None or (isinstance(v, float) and v != v)) else v for v in row])
        ws.freeze_panes(1, 0)
        ws.autofilter(0, 0, max(len(rows), 1), len(cols) - 1)
        for i, w in enumerate(widths or [16] * len(cols)):
            ws.set_column(i, i, w)
        return ws

    summary = wb.add_worksheet("Summary")
    sheet("Cleaned", list(cleaned.columns), cleaned.values.tolist(), [11, 14] + [22] * (len(cleaned.columns) - 2))
    dws = sheet("Duplicates", ["Group", "Source Row", "Action", "Reason"] + keys, dup_rows, [8, 11, 10, 22] + [28] * len(keys))
    dws.conditional_format(1, 2, len(dup_rows), 2, {"type": "cell", "criteria": "==", "value": '"KEPT"', "format": kept})
    dws.conditional_format(1, 2, len(dup_rows), 2, {"type": "cell", "criteria": "==", "value": '"removed"', "format": rem})
    sheet("Change Log", ["Source Row", "Column", "Before", "After", "Rule"], c.changes, [11, 16, 34, 34, 18])
    sheet("Issues", ["Source Row", "Column", "Value", "Problem"], c.issues, [11, 16, 30, 90])

    by_rule = defaultdict(int)
    for *_, rule in c.changes:
        by_rule[rule] += 1
    summary.write(0, 0, "Data cleanup summary", title)
    stats = [("Rows in", len(df)), ("Rows out (unique records)", len(cleaned)),
             ("Duplicate rows removed", len(df) - len(cleaned)), ("Cells changed", len(c.changes)),
             ("Values needing human review", len(c.issues))]
    for i, (k, v) in enumerate(stats, 2):
        summary.write(i, 0, k); summary.write(i, 1, v)
    summary.write_row(8, 0, ["Rule", "Cells changed"], hdr)
    for i, (k, v) in enumerate(sorted(by_rule.items(), key=lambda x: -x[1]), 9):
        summary.write(i, 0, k); summary.write(i, 1, v)
    summary.set_column(0, 0, 32); summary.set_column(1, 1, 14)
    wb.close()
    print(f"{len(df)} rows → {len(cleaned)} unique | {len(c.changes)} cells changed | "
          f"{len(df) - len(cleaned)} duplicates removed | {len(c.issues)} issues for review → {args.out}")


if __name__ == "__main__":
    main()
