"""Pure calculations: monthly and trailing summaries, stop rules, plasma visit spacing. No I/O."""
from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta


def _d(s):
    return s if isinstance(s, date) else date.fromisoformat(s)


def _blank():
    return {"income": 0.0, "expense": 0.0, "hours": 0.0, "visits": 0}


def _fold(acc, e):
    k = e["kind"]
    if k == "income":
        acc["income"] += e["amount"]
    elif k == "expense":
        acc["expense"] += e["amount"]
    elif k == "hours":
        acc["hours"] += e["amount"]
    elif k == "visit":
        acc["visits"] += int(e["amount"])


def _finish(acc, tax_rate, hour_value):
    net = acc["income"] - acc["expense"]
    out = dict(acc)
    out["net"] = round(net, 2)
    out["tax_set_aside"] = round(max(net, 0) * tax_rate, 2)
    out["after_tax"] = round(net - out["tax_set_aside"], 2)
    out["per_hour"] = round(net / acc["hours"], 2) if acc["hours"] else None
    out["net_after_labour"] = round(net - acc["hours"] * hour_value, 2)
    for k in ("income", "expense", "hours"):
        out[k] = round(out[k], 2)
    return out


def monthly(entries, tax_rate=0.25, hour_value=0.0):
    """{month: {"streams": {stream: summary}, "total": summary}} with months sorted."""
    acc = defaultdict(lambda: defaultdict(_blank))
    for e in entries:
        _fold(acc[e["day"][:7]][e["stream"]], e)
    out, year, ytd_net, ytd_reserved = {}, None, 0.0, 0.0
    for m in sorted(acc):
        tot = _blank()
        for s in acc[m].values():
            for k in tot:
                tot[k] += s[k]
        total = _finish(tot, tax_rate, hour_value)
        # Year-to-date set-aside: reserve rate x positive YTD net; a loss month releases part of earlier reserve.
        if m[:4] != year:
            year, ytd_net, ytd_reserved = m[:4], 0.0, 0.0
        ytd_net += total["net"]
        target = tax_rate * max(ytd_net, 0.0)
        total["tax_set_aside"] = round(target - ytd_reserved, 2)
        total["after_tax"] = round(total["net"] - total["tax_set_aside"], 2)
        ytd_reserved = target
        out[m] = {"streams": {s: _finish(v, tax_rate, hour_value) for s, v in sorted(acc[m].items())},
                  "total": total}
    return out


def ytd_reserve(entries, day, tax_rate=0.25):
    """Tax set-aside held at the end of `day`: rate x positive net from 1 January of that year through `day`."""
    day = _d(day)
    lo = date(day.year, 1, 1)
    net = 0.0
    for e in entries:
        d = _d(e["day"])
        if lo <= d <= day:
            net += e["amount"] if e["kind"] == "income" else -e["amount"] if e["kind"] == "expense" else 0.0
    return tax_rate * max(net, 0.0)


def window(entries, end, days=30, tax_rate=0.25, hour_value=0.0):
    """Summary of the `days` days ending on `end` (inclusive), per stream and total.

    The total's tax set-aside is the change in the year-to-date set-aside over the window (the same rule as the
    months table), so a cost bought before the window still reduces the tax on income received inside it."""
    end = _d(end)
    start = end - timedelta(days=days - 1)
    per, tot = defaultdict(_blank), _blank()
    for e in entries:
        if start <= _d(e["day"]) <= end:
            _fold(per[e["stream"]], e)
            _fold(tot, e)
    total = _finish(tot, tax_rate, hour_value)
    before = start - timedelta(days=1)
    if before.year == end.year:
        tax = ytd_reserve(entries, end, tax_rate) - ytd_reserve(entries, before, tax_rate)
    else:   # the window crosses 1 January: last year's increase up to 31 December, plus this year's reserve
        tax = (ytd_reserve(entries, date(before.year, 12, 31), tax_rate) - ytd_reserve(entries, before, tax_rate)
               + ytd_reserve(entries, end, tax_rate))
    total["tax_set_aside"] = round(tax, 2)
    total["after_tax"] = round(total["net"] - total["tax_set_aside"], 2)
    return {"start": start.isoformat(), "end": end.isoformat(),
            "streams": {s: _finish(v, tax_rate, hour_value) for s, v in sorted(per.items())},
            "total": total}


def metric_value(entries, stream, metric, start, today):
    """Cumulative value of a stop-rule metric for one stream from its start date to today."""
    start, today = _d(start), _d(today)
    rows = [e for e in entries if e["stream"] == stream and start <= _d(e["day"]) <= today]
    if metric in ("net", "income", "expense", "hours"):
        a = _blank()
        for e in rows:
            _fold(a, e)
        return round(a["income"] - a["expense"], 2) if metric == "net" else round(a[metric], 2)
    if metric == "net_last_30":
        w = window(rows, today, 30)
        return w["total"]["net"]
    if metric.startswith("count_last_30:"):
        label = metric.split(":", 1)[1]
        lo = today - timedelta(days=29)
        return sum(e["amount"] for e in rows if e["kind"] == "count" and e["label"] == label and _d(e["day"]) >= lo)
    if metric.startswith("count:"):
        label = metric.split(":", 1)[1]
        return sum(e["amount"] for e in rows if e["kind"] == "count" and e["label"] == label)
    raise ValueError(f"unknown stop-rule metric {metric!r} (use net, income, expense, hours, net_last_30, count:<name> or count_last_30:<name>)")


def check_rules(entries, streams_cfg, today):
    """Evaluate every stream's stop rules. Status per rule: 'pass', 'pending' (deadline not reached) or 'STOP'."""
    today = _d(today)
    out = []
    for sid, cfg in streams_cfg.items():
        if cfg.get("status") == "stopped" or not cfg.get("start"):
            continue
        start = _d(cfg["start"])
        age = (today - start).days
        for r in cfg.get("stop_rules", []):
            due = start + timedelta(days=int(r["by_day"]))
            # Cumulative metrics are judged on what had happened by the deadline (later money can't rescue a
            # missed deadline). Trailing-30-day metrics are ongoing tests from the deadline on, judged today.
            ongoing = "_last_30" in r["metric"]
            v = metric_value(entries, sid, r["metric"], start, today if ongoing else min(today, due))
            if v >= r["min"]:
                st = "pass"
            elif today >= due:
                st = "STOP"
            else:
                st = "pending"
            out.append({"stream": sid, "metric": r["metric"], "value": v, "min": r["min"], "by": due.isoformat(),
                        "day": age, "status": st, "why": r.get("why", "")})
    return out


def plasma_next(visit_days, min_gap_days=2, max_per_7_days=2):
    """Earliest next visit date allowed by spacing rules, given past visit dates.

    Defaults follow 21 CFR 640.65(b): at least 2 days between donations and no more than 2 in any 7-day period.
    Centres may apply stricter rules of their own; theirs win."""
    days = sorted(_d(x) for x in visit_days)
    if not days:
        return None
    nxt = days[-1] + timedelta(days=min_gap_days)
    if len(days) >= max_per_7_days:
        nxt = max(nxt, days[-max_per_7_days] + timedelta(days=7))
    return nxt


def plasma_violation(visit_days, new_day, min_gap_days=2, max_per_7_days=2):
    """Return a reason string if adding new_day breaks the spacing rules, else None.

    Only gaps and 7-day windows that include the new visit are checked, so an old mistaken or forced entry can't
    block every later visit."""
    new = _d(new_day)
    days = sorted(_d(x) for x in visit_days)
    for d in days:
        if abs((new - d).days) < min_gap_days:
            return f"{min(d, new)} and {max(d, new)} are less than {min_gap_days} days apart"
    for start in (new - timedelta(days=k) for k in range(7)):
        n = 1 + sum(1 for x in days if start <= x < start + timedelta(days=7))
        if n > max_per_7_days:
            return f"more than {max_per_7_days} visits in the 7 days from {start}"
    return None
