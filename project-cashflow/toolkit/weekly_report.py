#!/usr/bin/env python3
"""Recurring weekly report: order export (CSV) → formatted Excel report with KPIs,
week-over-week change, top products, channel mix, a native Excel chart, and
automatic anomaly notes. Re-run each week on the new export (cron, Task
Scheduler, or a Claude scheduled task) — the layout stays identical so the
client's eyes go to the same place every Monday.

Expected columns (rename with --map if the client's export differs):
  order_id, order_date, product, category, channel, quantity, unit_price, discount, refunded

Usage:
  python3 weekly_report.py orders.csv --out weekly_report.xlsx [--week-ending 2026-11-22]
  python3 weekly_report.py export.csv --out r.xlsx --map "Order #=order_id,Created at=order_date"
"""
from __future__ import annotations

import argparse
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import xlsxwriter

REQUIRED = ["order_id", "order_date", "product", "category", "channel", "quantity", "unit_price", "discount", "refunded"]


def load(path: Path, mapping: str) -> tuple[pd.DataFrame, list[str]]:
    df = pd.read_csv(path)
    if mapping:
        df = df.rename(columns=dict(p.split("=", 1) for p in mapping.split(",")))
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise SystemExit(f"missing columns: {missing}")
    notes = []
    n0 = len(df)
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    bad = df["order_date"].isna().sum()
    if bad:
        notes.append(f"{bad} row(s) with unreadable dates excluded")
    df = df.dropna(subset=["order_date"])
    dups = df.duplicated(subset=["order_id", "product"]).sum()
    if dups:
        notes.append(f"{dups} duplicate order line(s) excluded")
        df = df.drop_duplicates(subset=["order_id", "product"])
    for c in ("quantity", "unit_price", "discount"):
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    df["refunded"] = df["refunded"].astype(str).str.lower().isin({"1", "true", "yes", "y"})
    df["gross"] = df["quantity"] * df["unit_price"]
    df["net"] = df["gross"] - df["discount"]
    df["net_after_refunds"] = df["net"].where(~df["refunded"], 0)
    df["week_ending"] = (df["order_date"] + pd.to_timedelta(6 - df["order_date"].dt.weekday, unit="D")).dt.date
    notes.insert(0, f"{n0} rows read, {len(df)} used")
    return df, notes


def weekly(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("week_ending")
    w = pd.DataFrame({
        "orders": g["order_id"].nunique(),
        "units": g["quantity"].sum(),
        "net_revenue": g["net_after_refunds"].sum().round(2),
        "refund_rate": (g["refunded"].mean() * 100).round(1),
    })
    w["aov"] = (w["net_revenue"] / w["orders"]).round(2)
    return w.sort_index()


def anomalies(w: pd.DataFrame, cur: date) -> list[str]:
    out = []
    if cur not in w.index or len(w) < 4:
        return out
    hist = w.loc[w.index < cur].tail(6)
    row = w.loc[cur]
    for col, label, fmt in (("net_revenue", "Net revenue", "{:,.0f}"), ("orders", "Orders", "{:,.0f}"),
                            ("refund_rate", "Refund rate %", "{:.1f}"), ("aov", "Average order value", "{:,.2f}")):
        mu, sd = hist[col].mean(), hist[col].std(ddof=0)
        if sd and abs(row[col] - mu) > 2 * sd:
            direction = "above" if row[col] > mu else "below"
            out.append(f"{label} {fmt.format(row[col])} is unusually {direction} the prior "
                       f"{len(hist)}-week average ({fmt.format(mu)}).")
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--week-ending", type=date.fromisoformat, default=None, help="Sunday; default = latest full week")
    ap.add_argument("--map", default="")
    ap.add_argument("--title", default="Weekly Sales Report")
    args = ap.parse_args()

    df, notes = load(args.src, args.map)
    w = weekly(df)
    cur = args.week_ending or max(d for d in w.index if d <= df["order_date"].max().date())
    prev = cur - timedelta(days=7)
    this = df[df["week_ending"] == cur]
    w = w[w.index <= cur]  # a report never shows weeks after its own week
    alerts = anomalies(w, cur)

    wb = xlsxwriter.Workbook(str(args.out))
    T = wb.add_format({"bold": True, "font_size": 16, "font_color": "#1f4e79"})
    sub = wb.add_format({"font_color": "#57606a", "italic": True})
    hdr = wb.add_format({"bold": True, "bg_color": "#1f4e79", "font_color": "white", "border": 1})
    kl = wb.add_format({"font_color": "#57606a", "font_size": 9})
    kv = wb.add_format({"bold": True, "font_size": 18, "num_format": "#,##0"})
    kvm = wb.add_format({"bold": True, "font_size": 18, "num_format": "#,##0.00"})
    up = wb.add_format({"font_color": "#0f5132", "num_format": '+0.0%;-0.0%;0.0%'})
    down = wb.add_format({"font_color": "#842029", "num_format": '+0.0%;-0.0%;0.0%'})
    up_pp = wb.add_format({"font_color": "#0f5132", "num_format": '+0.0" pp";-0.0" pp";0.0" pp"'})
    down_pp = wb.add_format({"font_color": "#842029", "num_format": '+0.0" pp";-0.0" pp";0.0" pp"'})
    money = wb.add_format({"num_format": "#,##0.00"})
    pct = wb.add_format({"num_format": "0.0"})
    dfmt = wb.add_format({"num_format": "yyyy-mm-dd"})
    alert = wb.add_format({"bg_color": "#fff3cd", "font_color": "#664d03", "text_wrap": True})
    wrap = wb.add_format({"text_wrap": True, "font_color": "#57606a"})

    s = wb.add_worksheet("Report")
    s.hide_gridlines(2)
    s.set_landscape(); s.fit_to_pages(1, 0); s.set_paper(9)  # one page wide when printed / previewed
    s.set_column(0, 0, 26); s.set_column(1, 6, 15)
    s.write(0, 0, args.title, T)
    s.write(1, 0, f"Week ending {cur:%a %d %b %Y} · compared with week ending {prev:%d %b %Y}", sub)

    def wow(col):
        a = w.loc[cur, col] if cur in w.index else 0
        b = w.loc[prev, col] if prev in w.index else None
        return a, (None if not b else (a - b) / b)

    kpis = [("Net revenue (after refunds)", "net_revenue", kvm), ("Orders", "orders", kv), ("Units", "units", kv),
            ("Average order value", "aov", kvm), ("Refund rate %", "refund_rate", kvm)]
    for i, (label, col, f) in enumerate(kpis):
        val, ch = wow(col)
        c = i + 1 if i else 0
        s.write(3, c, label, kl)
        s.write(4, c, float(val), f)
        if col == "refund_rate" and prev in w.index:  # a rate changes in percentage points, not percent
            diff = float(val - w.loc[prev, col])
            s.write(5, c, diff, up_pp if diff <= 0 else down_pp)
        elif ch is not None:
            s.write(5, c, ch, up if ch >= 0 else down)
    s.write(6, 0, "vs previous week", kl)

    r = 8
    s.write(r, 0, "Notes & anomalies", hdr); s.write_row(r, 1, [""] * 5, hdr)
    lines = alerts or ["No metric moved more than 2 standard deviations from its recent average."]
    for i, a in enumerate(lines, r + 1):
        s.merge_range(i, 0, i, 5, a, alert if alerts else wrap)
    r = r + 2 + len(lines)

    s.write_row(r, 0, ["Top products (this week)", "Units", "Net revenue", "Share %"], hdr)
    tp = this.groupby("product").agg(units=("quantity", "sum"), net=("net_after_refunds", "sum")).sort_values("net", ascending=False).head(8)
    tot = this["net_after_refunds"].sum() or 1
    for i, (prod, row) in enumerate(tp.iterrows(), r + 1):
        s.write(i, 0, prod); s.write(i, 1, int(row["units"])); s.write(i, 2, row["net"], money); s.write(i, 3, row["net"] / tot * 100, pct)
    r = r + 2 + len(tp)

    s.write_row(r, 0, ["Channel mix (this week)", "Orders", "Net revenue", "Share %"], hdr)
    ch = this.groupby("channel").agg(orders=("order_id", "nunique"), net=("net_after_refunds", "sum")).sort_values("net", ascending=False)
    for i, (name, row) in enumerate(ch.iterrows(), r + 1):
        s.write(i, 0, name); s.write(i, 1, int(row["orders"])); s.write(i, 2, row["net"], money); s.write(i, 3, row["net"] / tot * 100, pct)
    r = r + 2 + len(ch)
    s.write(r, 0, "Data notes: " + "; ".join(notes), wrap)

    t = wb.add_worksheet("Weekly Trend")
    t.write_row(0, 0, ["Week ending", "Orders", "Units", "Net revenue", "Refund rate %", "AOV", "Label"], hdr)
    for i, (wk, row) in enumerate(w.iterrows(), 1):
        t.write_datetime(i, 0, pd.Timestamp(wk).to_pydatetime(), dfmt)
        t.write(i, 1, int(row["orders"])); t.write(i, 2, int(row["units"]))
        t.write(i, 3, row["net_revenue"], money); t.write(i, 4, row["refund_rate"], pct); t.write(i, 5, row["aov"], money)
        t.write(i, 6, pd.Timestamp(wk).strftime("%d %b"))  # text categories → one bar per week in the chart
    t.set_column(0, 6, 14)
    chart = wb.add_chart({"type": "column"})
    chart.add_series({"name": "Net revenue", "categories": ["Weekly Trend", 1, 6, len(w), 6],
                      "values": ["Weekly Trend", 1, 3, len(w), 3], "fill": {"color": "#1f4e79"}})
    line = wb.add_chart({"type": "line"})
    line.add_series({"name": "Orders", "categories": ["Weekly Trend", 1, 6, len(w), 6],
                     "values": ["Weekly Trend", 1, 1, len(w), 1], "y2_axis": True, "line": {"color": "#c55a11", "width": 2.25}})
    chart.combine(line)
    chart.set_title({"name": "Net revenue and orders by week"})
    chart.set_legend({"position": "bottom"})
    chart.set_x_axis({"name": "Week ending"})
    chart.set_size({"width": 760, "height": 340})
    s.insert_chart(3, 7, chart)

    d = wb.add_worksheet("This Week Orders")
    cols = ["order_id", "order_date", "product", "category", "channel", "quantity", "unit_price", "discount", "refunded", "net_after_refunds"]
    d.write_row(0, 0, cols, hdr)
    for i, row in enumerate(this[cols].itertuples(index=False), 1):
        vals = list(row)
        vals[1] = vals[1].strftime("%Y-%m-%d %H:%M")
        d.write_row(i, 0, vals)
    d.freeze_panes(1, 0); d.autofilter(0, 0, len(this), len(cols) - 1); d.set_column(0, 9, 14)
    wb.close()
    print(f"week ending {cur}: net {w.loc[cur,'net_revenue']:,.2f}, orders {int(w.loc[cur,'orders'])}, "
          f"{len(alerts)} anomaly note(s) → {args.out}")


if __name__ == "__main__":
    main()
