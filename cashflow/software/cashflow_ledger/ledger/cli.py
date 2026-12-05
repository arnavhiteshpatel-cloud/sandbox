"""Command line for the cashflow ledger. Everything is stored locally in data/ledger.sqlite.

  python3 -m ledger add income plasma 100 --note "visit 1 bonus"
  python3 -m ledger add expense mtg_buylist 148.37 --note "Mana Pool cart"
  python3 -m ledger add hours mtg_buylist 1.5
  python3 -m ledger count payroll_referrals sessions 37      (a counter used by a stop rule)
  python3 -m ledger visit --pay 100                          (plasma: checks the spacing rule, logs visit + pay)
  python3 -m ledger next-visit
  python3 -m ledger status | report | list | delete ID | export FILE.csv | backup
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

from . import calc, db, report

HOME = Path(__file__).resolve().parent.parent
DEFAULTS = {"target_monthly_net": 250.0, "tax_set_aside_rate": 0.25, "hour_value": 0.0, "data_dir": "data",
            "keep_backups": 30, "plasma": {"stream": "plasma", "min_gap_days": 2, "max_per_7_days": 2},
            "streams": {}}
STREAM_KEYS = {"name", "start", "status", "stop_rules", "notes"}
RULE_KEYS = {"metric", "min", "by_day", "why"}


def load_config(path: Path):
    cfg = json.loads(json.dumps(DEFAULTS))
    if path.exists():
        user = json.loads(path.read_text(encoding="utf-8"))
        unknown = [k for k in user if k not in DEFAULTS]
        if unknown:
            raise ValueError(f"unknown settings {unknown}")
        for k, v in user.items():
            if isinstance(v, dict) and k == "plasma":
                bad = [x for x in v if x not in DEFAULTS["plasma"]]
                if bad:
                    raise ValueError(f"unknown plasma settings {bad}")
                cfg[k].update(v)
            else:
                cfg[k] = v
    for sid, s in cfg["streams"].items():
        bad = [k for k in s if k not in STREAM_KEYS]
        if bad:
            raise ValueError(f"stream {sid!r} has unknown settings {bad}")
        if s.get("start"):
            try:
                db.check_date(s["start"])
            except ValueError:
                raise ValueError(f"stream {sid!r} start date must look like 2027-01-04, got {s['start']!r}")
        for r in s.get("stop_rules", []):
            bad = [k for k in r if k not in RULE_KEYS]
            missing = [k for k in ("metric", "min", "by_day") if k not in r]
            if bad or missing:
                raise ValueError(f"stream {sid!r} stop rule {r}: unknown {bad} / missing {missing}")
            calc.metric_value([], sid, r["metric"], "2000-01-01", "2000-01-01")   # validates the metric name
    return cfg


def _db_path(cfg):
    d = Path(cfg["data_dir"])
    return (d if d.is_absolute() else HOME / d) / "ledger.sqlite"


def _today(a):
    return db.check_date(a.date) if a.date else dt.date.today().isoformat()


def _check_stream(cfg, stream):
    if cfg["streams"] and stream not in cfg["streams"] and stream != cfg["plasma"]["stream"]:
        print(f"[warning] stream {stream!r} is not in config.json; it is recorded anyway", file=sys.stderr)


def _visits(con, cfg):
    return [e["day"] for e in db.entries(con, cfg["plasma"]["stream"]) if e["kind"] == "visit"]


def cmd_add(a, cfg, con):
    _check_stream(cfg, a.stream)
    i = db.add(con, _today(a), a.stream, a.kind, a.amount, note=a.note or "")
    print(f"entry {i}: {a.kind} {a.amount:g} for {a.stream} on {_today(a)}")
    return 0


def cmd_count(a, cfg, con):
    _check_stream(cfg, a.stream)
    i = db.add(con, _today(a), a.stream, "count", a.n, label=a.name, note=a.note or "")
    print(f"entry {i}: {a.name} +{a.n:g} for {a.stream}")
    return 0


def cmd_visit(a, cfg, con):
    p = cfg["plasma"]
    day = _today(a)
    why = calc.plasma_violation(_visits(con, cfg), day, p["min_gap_days"], p["max_per_7_days"])
    if why and not a.force:
        print(f"[refused] {why}. The federal limit is 2 donations in 7 days, at least 2 days apart "
              f"(21 CFR 640.65). Use --force only to record a visit that really happened.", file=sys.stderr)
        return 2
    rows = [(day, p["stream"], "visit", 1, "", a.note or "")]
    if a.pay:
        rows.append((day, p["stream"], "income", a.pay, "", a.note or "visit pay"))
    if a.hours:
        rows.append((day, p["stream"], "hours", a.hours, "", "visit door to door"))
    db.add_many(con, rows)           # all three or none: a bad --pay no longer leaves an orphan visit
    print(f"visit logged {day}" + (f", ${a.pay:.2f}" if a.pay else "") +
          f". Next allowed: {calc.plasma_next(_visits(con, cfg), p['min_gap_days'], p['max_per_7_days'])}")
    return 0


def cmd_next(a, cfg, con):
    p = cfg["plasma"]
    n = calc.plasma_next(_visits(con, cfg), p["min_gap_days"], p["max_per_7_days"])
    print(n or "no visits logged yet")
    return 0


def cmd_list(a, cfg, con):
    for e in db.entries(con, a.stream)[-a.last:]:
        lab = f" [{e['label']}]" if e["label"] else ""
        print(f"{e['id']:>5}  {e['day']}  {e['stream']:<20} {e['kind']:<8} {e['amount']:>9.2f}{lab}  {e['note']}")
    return 0


def cmd_delete(a, cfg, con):
    if db.delete(con, a.id):
        print(f"deleted entry {a.id}")
        return 0
    print(f"no entry {a.id}", file=sys.stderr)
    return 2


def _summaries(cfg, con, today):
    es = db.entries(con)
    months = calc.monthly(es, cfg["tax_set_aside_rate"], cfg["hour_value"])
    last30 = calc.window(es, today, 30, cfg["tax_set_aside_rate"], cfg["hour_value"])
    rules = calc.check_rules(es, cfg["streams"], today)
    p = cfg["plasma"]
    nxt = calc.plasma_next([e["day"] for e in es if e["stream"] == p["stream"] and e["kind"] == "visit"],
                           p["min_gap_days"], p["max_per_7_days"])
    return months, last30, rules, (nxt.isoformat() if nxt else None)


def target_line(cfg, con, today, t30):
    """Judge the target on after-tax net. With 90+ days of history, use the 90-day monthly average, so a month
    whose income was paid for by an earlier month's costs doesn't count as 'met' on its own."""
    goal = cfg["target_monthly_net"]
    es = db.entries(con)
    first = min((e["day"] for e in es), default=None)
    span = (dt.date.fromisoformat(today) - dt.date.fromisoformat(first)).days + 1 if first else 0
    if span >= 90:
        w = calc.window(es, today, 90, cfg["tax_set_aside_rate"], cfg["hour_value"])["total"]
        avg = w["after_tax"] / 3
        return (f"Target ${goal:.0f} net/month after tax: {'met' if avg >= goal else 'not yet'} "
                f"(90-day average ${avg:.2f}/month; last 30 days ${t30['after_tax']:.2f})")
    return (f"Target ${goal:.0f} net/month after tax, last 30 days: {'met' if t30['after_tax'] >= goal else 'not yet'} "
            f"(only {span} days of history; judged on the 90-day average from day 90)")


def cmd_status(a, cfg, con):
    today = _today(a)
    months, last30, rules, nxt = _summaries(cfg, con, today)
    t = last30["total"]
    print(f"Last 30 days to {today}: income ${t['income']:.2f}, costs ${t['expense']:.2f}, net ${t['net']:.2f}, "
          f"after year-to-date tax set-aside ${t['after_tax']:.2f}, {t['hours']:g} h"
          + (f", ${t['per_hour']:.2f}/h" if t["per_hour"] is not None else ""))
    print(target_line(cfg, con, today, t))
    for s, v in last30["streams"].items():
        print(f"  {s:<20} net ${v['net']:>8.2f}  {v['hours']:>5g} h")
    for r in rules:
        print(f"  [{r['status']}] {r['stream']}: {r['metric']} = {r['value']:g} (need {r['min']:g} by {r['by']}) {r['why']}")
    if nxt:
        print(f"Next plasma visit allowed: {nxt}")
    return 1 if any(r["status"] == "STOP" for r in rules) else 0


def cmd_report(a, cfg, con):
    today = _today(a)
    months, last30, rules, nxt = _summaries(cfg, con, today)
    out = _db_path(cfg).parent / "reports"
    out.mkdir(parents=True, exist_ok=True)
    report.write_html(out / "dashboard.html", today, cfg, months, last30, rules, nxt)
    db.backup(_db_path(cfg), cfg["keep_backups"])
    print(f"Dashboard: {out / 'dashboard.html'} (backup taken)")
    return 0


def cmd_export(a, cfg, con):
    report.write_csv(a.file, db.entries(con))
    print(f"wrote {a.file}")
    return 0


def cmd_backup(a, cfg, con):
    print(f"backup: {db.backup(_db_path(cfg), cfg['keep_backups'])}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ledger", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(HOME / "config.json"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("add", help="record income, an expense or hours")
    s.add_argument("kind", choices=["income", "expense", "hours"])
    s.add_argument("stream")
    s.add_argument("amount", type=float)
    s.add_argument("--date")
    s.add_argument("--note")
    s = sub.add_parser("count", help="add to a named counter (e.g. sessions, opt-ins, bookings)")
    s.add_argument("stream")
    s.add_argument("name")
    s.add_argument("n", type=float)
    s.add_argument("--date")
    s.add_argument("--note")
    s = sub.add_parser("visit", help="log a plasma visit (checks the spacing rule)")
    s.add_argument("--pay", type=float, default=0.0)
    s.add_argument("--hours", type=float, default=0.0, help="door-to-door time")
    s.add_argument("--date")
    s.add_argument("--note")
    s.add_argument("--force", action="store_true")
    sub.add_parser("next-visit")
    s = sub.add_parser("list")
    s.add_argument("--stream")
    s.add_argument("--last", type=int, default=50)
    s = sub.add_parser("delete")
    s.add_argument("id", type=int)
    for name in ("status", "report"):
        s = sub.add_parser(name)
        s.add_argument("--date", help="evaluate as of this date (YYYY-MM-DD)")
    s = sub.add_parser("export")
    s.add_argument("file")
    sub.add_parser("backup")
    a = ap.parse_args(argv)
    try:
        cfg = load_config(Path(a.config))
    except (ValueError, OSError) as e:     # includes broken JSON (JSONDecodeError is a ValueError)
        print(f"[error] config file {a.config}: {e}", file=sys.stderr)
        return 6
    con = db.connect(_db_path(cfg))
    fn = {"add": cmd_add, "count": cmd_count, "visit": cmd_visit, "next-visit": cmd_next, "list": cmd_list,
          "delete": cmd_delete, "status": cmd_status, "report": cmd_report, "export": cmd_export,
          "backup": cmd_backup}[a.cmd]
    try:
        return fn(a, cfg, con)
    except ValueError as e:
        print(f"[error] {e}", file=sys.stderr)
        return 2
