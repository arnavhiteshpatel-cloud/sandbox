"""Command line: scan, report, stats, log trades.

  python3 -m buylist scan                 fetch both public price files, compute, store, write reports
  python3 -m buylist scan --offline CK MP use local JSON files instead of downloading
  python3 -m buylist stats                gap persistence + realised trade results
  python3 -m buylist trade-add ...        log a purchase (manual; the tool never buys or sells)
  python3 -m buylist trade-sold ID ...    log the Card Kingdom payout for a purchase
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from dataclasses import asdict, fields
from pathlib import Path

from . import core, fetch, report, store

HOME = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = {"costs": asdict(core.Costs()), "rules": asdict(core.Rules()), "basket_budget": 150.0,
                  "copies_per_printing": 1, "data_dir": "data", "keep_reports_days": 60,
                  "stage_a": {"min_net": 1.60, "min_new_per_week": 40, "kill_below": 25, "min_retained_48h": 0.5,
                              "lookback_days": 14, "hysteresis": 0.10}}


def load_config(path: Path):
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    if path.exists():
        user = json.loads(path.read_text())
        for k, v in user.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k].update(v)
            else:
                cfg[k] = v
    known_c = {f.name for f in fields(core.Costs)}
    known_r = {f.name for f in fields(core.Rules)}
    bad = [k for k in cfg["costs"] if k not in known_c] + [k for k in cfg["rules"] if k not in known_r]
    bad += [k for k in cfg["stage_a"] if k not in DEFAULT_CONFIG["stage_a"]]
    bad += [k for k in cfg if k not in DEFAULT_CONFIG]
    if bad:
        raise ValueError(f"unknown settings {bad}")
    return cfg


def _data_dir(cfg):
    d = Path(cfg["data_dir"])
    return d if d.is_absolute() else HOME / d


class ConfigError(Exception):
    pass


def _check_amounts(**vals):
    import math
    for k, v in vals.items():
        if v is None:
            continue
        if not math.isfinite(v) or v < 0:
            raise ConfigError(f"--{k.replace('_', '-')} must be a normal number of 0 or more, got {v}")


def cmd_scan(a, cfg):
    scan_date = a.date or dt.date.today().isoformat()
    dd = _data_dir(cfg)
    con = store.connect(dd / "history.sqlite")
    if a.skip_if_done and con.execute("SELECT 1 FROM scans WHERE scan_date=?", (scan_date,)).fetchone():
        print(f"{scan_date}: already scanned today; nothing to do.")
        return 0
    if a.offline:
        ck, ck_created = fetch.load_ck_path(a.offline[0], min_rows=1)
        mp, mp_as_of = fetch.load_mp_path(a.offline[1], min_rows=1)
        meta = {"ck_created": ck_created, "mp_as_of": mp_as_of}
    else:
        ck, mp, meta = fetch.fetch_all(work_dir=dd)
        prev = store.last_scan(con, before=scan_date)
        if prev and meta.get("ck_created") and (prev["ck_created"], prev["mp_as_of"]) == (meta["ck_created"], meta["mp_as_of"]):
            print(f"{scan_date}: both price files are unchanged since the {prev['scan_date']} scan "
                  f"(CK {meta['ck_created']}, Mana Pool {meta['mp_as_of']}); not recorded, so Stage A isn't inflated.")
            return 0
    costs, rules = core.Costs(**cfg["costs"]), core.Rules(**cfg["rules"])
    floor = min(cfg["stage_a"]["min_net"] - cfg["stage_a"]["hysteresis"], rules.min_net)
    opps, stats, watch = core.find_opportunities(ck, mp, costs, rules, watch_floor=floor)
    prev_day = con.execute("SELECT MAX(scan_date) FROM scans WHERE scan_date < ?", (scan_date,)).fetchone()[0]
    prev = {r[0] for r in con.execute("SELECT key FROM sightings WHERE scan_date=? AND qualifies=1", (prev_day,))} if prev_day else set()
    status = {o.key: ("still open" if o.key in prev else "new") for o in opps}
    store.record_scan(con, scan_date, meta, stats, watch, json.dumps(cfg["costs"]), json.dumps(cfg["rules"]))
    basket, totals = core.plan_basket(opps, cfg["basket_budget"], cfg["copies_per_printing"], costs)
    persist = store.persistence(con)
    persist["stage_a"] = store.stage_a(con, **cfg["stage_a"], end=scan_date)
    out = dd / "reports"
    out.mkdir(parents=True, exist_ok=True)
    report.write_csv(out / f"spreads_{scan_date}.csv", opps, status)
    args = (scan_date, meta, stats, opps, status, basket, totals, persist, cfg["costs"], cfg["copies_per_printing"])
    report.write_html(out / f"spreads_{scan_date}.html", *args)
    report.write_html(out / "latest.html", *args)
    cutoff = (dt.date.fromisoformat(scan_date) - dt.timedelta(days=int(cfg["keep_reports_days"]))).isoformat()
    for p in out.glob("spreads_*.*"):
        if p.stem.split("_", 1)[1] < cutoff:
            p.unlink()
    sa = persist["stage_a"]
    print(f"{scan_date}: {stats['qualifying']} qualifying of {stats['matched']} matched "
          f"({stats['ambiguous']} skipped as ambiguous); basket {totals['cards']} cards, ${totals['cash_out']:.2f} "
          f"at checkout, expected net ${totals['expected_net']:.2f}. Stage A: {sa['new_last_7_days']} new printings "
          f">= ${cfg['stage_a']['min_net']:.2f} in 7 days, retained after 48 h: {sa['retained_48h']} ({sa['status']}). "
          f"Report: {out / 'latest.html'}")
    return 0


def cmd_stats(a, cfg):
    con = store.connect(_data_dir(cfg) / "history.sqlite")
    p = store.persistence(con)
    t = store.trade_summary(con)
    p["stage_a"] = store.stage_a(con, **cfg["stage_a"])
    print(json.dumps({k: v for k, v in p.items() if k != "per_day"}, indent=1))
    for d in p["per_day"][-14:]:
        print(f"  {d['date']}: {d['qualifying']} qualifying, new {d['new']}, still open {d['persisting']}")
    print("trades:", json.dumps(t))
    return 0


def cmd_trade_add(a, cfg):
    _check_amounts(unit_cost=a.unit_cost, shipping_in=a.shipping_in)
    if a.qty < 1:
        raise ConfigError(f"--qty must be 1 or more, got {a.qty}")
    con = store.connect(_data_dir(cfg) / "history.sqlite")
    with con:
        cur = con.execute("INSERT INTO trades(key,name,qty,bought_date,unit_cost,shipping_in,note) VALUES (?,?,?,?,?,?,?)",
                          (a.key or "", a.name, a.qty, a.date or dt.date.today().isoformat(), a.unit_cost, a.shipping_in, a.note or ""))
    print("trade id", cur.lastrowid)
    return 0


def cmd_trade_sold(a, cfg):
    _check_amounts(unit_payout=a.unit_payout, shipping_out=a.shipping_out)
    con = store.connect(_data_dir(cfg) / "history.sqlite")
    with con:
        n = con.execute("UPDATE trades SET sold_date=?, unit_payout=?, downgraded=?, shipping_out=? WHERE id=?",
                        (a.date or dt.date.today().isoformat(), a.unit_payout, 1 if a.downgraded else 0, a.shipping_out, a.id)).rowcount
    if not n:
        print(f"no trade with id {a.id}", file=sys.stderr)
        return 2
    print(json.dumps(store.trade_summary(con)))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="buylist", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(HOME / "config.json"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan")
    s.add_argument("--offline", nargs=2, metavar=("CK_PRICELIST_JSON", "MP_VARIANTS_JSON"))
    s.add_argument("--date", help="override scan date (YYYY-MM-DD), for tests/backfills")
    s.add_argument("--skip-if-done", action="store_true", help="do nothing if today's scan is already recorded")
    sub.add_parser("stats")
    t = sub.add_parser("trade-add")
    t.add_argument("--name", required=True)
    t.add_argument("--qty", type=int, required=True)
    t.add_argument("--unit-cost", type=float, required=True)
    t.add_argument("--shipping-in", type=float, default=0.0)
    t.add_argument("--key")
    t.add_argument("--date")
    t.add_argument("--note")
    u = sub.add_parser("trade-sold")
    u.add_argument("id", type=int)
    u.add_argument("--unit-payout", type=float, required=True)
    u.add_argument("--shipping-out", type=float, default=0.0)
    u.add_argument("--downgraded", action="store_true")
    u.add_argument("--date")
    a = ap.parse_args(argv)
    for d in (getattr(a, "date", None),):  # scan, trade-add and trade-sold all take --date
        if d:
            try:
                if dt.date.fromisoformat(d).isoformat() != d:
                    raise ValueError
            except ValueError:
                ap.error(f"--date must look like 2026-12-05, got {d!r}")
    try:
        cfg = load_config(Path(a.config))
    except (ValueError, OSError) as e:   # JSONDecodeError is a ValueError
        print(f"[error] config file {a.config}: {e}", file=sys.stderr)
        return 6
    try:
        return {"scan": cmd_scan, "stats": cmd_stats, "trade-add": cmd_trade_add, "trade-sold": cmd_trade_sold}[a.cmd](a, cfg)
    except ConfigError as e:
        print(f"[error] {e}", file=sys.stderr)
        return 2
    except fetch.SourceChanged as e:
        print(f"[error] {e}", file=sys.stderr)
        return 3
    except RuntimeError as e:
        print(f"[error] {e}", file=sys.stderr)
        return 4
    except Exception as e:  # anything unexpected: one line in the log and a documented exit code, not a traceback
        print(f"[error] unexpected {type(e).__name__}: {e}", file=sys.stderr)
        return 5
