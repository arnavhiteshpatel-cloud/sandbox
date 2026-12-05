"""Command-line interface. `signalengine --help`."""
from __future__ import annotations

import argparse
import json
import sys
import traceback
from datetime import date, timedelta
from pathlib import Path

from . import reports
from .adapters import ADAPTERS
from .adapters import fmcsa
from .db import connect, now_iso
from .scoring import score_all

ROOT = Path(__file__).resolve().parent.parent


def load_json(p):
    return json.loads(Path(p).read_text())


def _cfg(args):
    sources = load_json(args.sources)
    scoring = load_json(args.scoring)
    db = Path(args.db or (ROOT / sources.get("db_path", "data/signals.db")))
    return sources, scoring, connect(db)


def _db_dir(con) -> Path:
    f = next((r[2] for r in con.execute("PRAGMA database_list") if r[1] == "main"), "")
    return Path(f).parent if f else ROOT / "data"


def cmd_ingest(args, sources, con):
    until = date.fromisoformat(args.until) if args.until else date.today()
    since = date.fromisoformat(args.since) if args.since else until - timedelta(days=args.days)
    ok = True
    for src in sources["sources"]:
        if not src.get("enabled", True) or (args.source and src["id"] not in args.source.split(",")):
            continue
        run_id = con.execute("INSERT INTO runs(source_id, started_at, status) VALUES (?,?,?)",
                             (src["id"], now_iso(), "running")).lastrowid
        con.commit()
        try:
            st = ADAPTERS[src["kind"]](con, src, since, until)
            con.execute("UPDATE runs SET finished_at=?, status='ok', fetched=?, new_records=? WHERE id=?",
                        (now_iso(), st["fetched"], st["new_records"], run_id))
            print(f"[ok] {src['id']}: {json.dumps(st)}")
        except Exception as e:  # one failing source must not stop the others
            ok = False
            con.execute("UPDATE runs SET finished_at=?, status='error', error=? WHERE id=?",
                        (now_iso(), f"{type(e).__name__}: {e}"[:2000], run_id))
            print(f"[error] {src['id']}: {e}", file=sys.stderr)
            if args.verbose:
                traceback.print_exc()
        con.commit()
    return ok


def main(argv=None):
    ap = argparse.ArgumentParser(prog="signalengine", description=__doc__)
    ap.add_argument("--sources", default=str(ROOT / "config" / "sources.json"))
    ap.add_argument("--scoring", default=str(ROOT / "config" / "scoring.json"))
    ap.add_argument("--db", help="SQLite path (default from sources.json)")
    ap.add_argument("-v", "--verbose", action="store_true")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("ingest", help="fetch new records from enabled sources")
    p.add_argument("--source", help="comma-separated source ids (default: all enabled)")
    p.add_argument("--days", type=int, default=7)
    p.add_argument("--since"); p.add_argument("--until")
    sub.add_parser("fmcsa-bootstrap", help="one-time baseline snapshot of active carriers (enables fleet_growth)")
    p = sub.add_parser("score", help="recompute scores"); p.add_argument("--need", action="append")
    for name in ("leads", "export", "digest", "dashboard"):
        p = sub.add_parser(name)
        p.add_argument("--need", default="equipment_finance")
        p.add_argument("--state"); p.add_argument("--tier"); p.add_argument("--min-score", type=float, default=0)
        p.add_argument("--type", dest="signal_type"); p.add_argument("--category")
        p.add_argument("--days", type=int, help="only leads with a signal in the last N days")
        p.add_argument("--limit", type=int, default=50 if name in ("leads",) else 5000)
        p.add_argument("--all", action="store_true", help="include leads marked won/lost/ignore")
        if name == "export":
            p.add_argument("--format", choices=["csv", "json"], default="csv"); p.add_argument("--out", required=True)
        if name == "digest":
            p.add_argument("--out"); p.add_argument("--email-to")
        if name == "dashboard":
            p.add_argument("--out", default=str(ROOT / "data" / "dashboard.html"))
    p = sub.add_parser("mark", help="record outreach outcome for a lead")
    p.add_argument("entity_id", type=int); p.add_argument("status",
                   choices=["new", "contacted", "replied", "qualified", "won", "lost", "ignore", "do_not_contact"])
    p.add_argument("--need", default="equipment_finance"); p.add_argument("--note", default="")
    p = sub.add_parser("daily", help="ingest (7-day overlap) + score + dashboard + digest; for cron/launchd")
    p.add_argument("--days", type=int, default=7); p.add_argument("--email-to")
    sub.add_parser("status", help="source health and table counts")
    p = sub.add_parser("reprocess", help="rebuild signals for table sources (permits, licenses) from stored raw records "
                                         "after a config or code change; no network")
    p.add_argument("--source", help="comma-separated source ids (default: all socrata/arcgis sources)")
    p.add_argument("--rebuild", action="store_true", help="delete the source's signals first (after a filter change), "
                   "then drop entities left with no signals and no lead status")
    sub.add_parser("renormalize", help="recompute normalised names and merge duplicate entities; no network")
    args = ap.parse_args(argv)
    sources, scoring, con = _cfg(args)

    if args.cmd == "ingest":
        return 0 if cmd_ingest(args, sources, con) else 1
    if args.cmd == "fmcsa-bootstrap":
        src = next(s for s in sources["sources"] if s["kind"] == "fmcsa_census")
        print(f"baseline snapshots written: {fmcsa.bootstrap(con, src)}")
        return 0
    if args.cmd == "score":
        print(json.dumps(score_all(con, scoring, args.need)))
        return 0
    if args.cmd == "reprocess":
        from .adapters.socrata import process_rows
        for src in sources["sources"]:
            if src["kind"] not in ("socrata", "arcgis") or (args.source and src["id"] not in args.source.split(",")):
                continue
            if args.rebuild:
                con.execute("DELETE FROM signals WHERE source_id=?", (src["id"],))
            rows = [json.loads(r[0]) for r in con.execute("SELECT raw_json FROM records WHERE source_id=? ORDER BY id", (src["id"],))]
            print(f"{src['id']}: {json.dumps(process_rows(con, src, rows))}")
            con.commit()
        if args.rebuild:
            gone = con.execute("SELECT id FROM entities e WHERE NOT EXISTS (SELECT 1 FROM signals s WHERE s.entity_id=e.id) "
                               "AND NOT EXISTS (SELECT 1 FROM lead_status l WHERE l.entity_id=e.id)").fetchall()
            for (eid,) in gone:
                for t in ("scores", "entity_ids"):
                    con.execute(f"DELETE FROM {t} WHERE entity_id=?", (eid,))
                con.execute("DELETE FROM entities WHERE id=?", (eid,))
            con.commit()
            print(f"removed {len(gone)} entities left without signals")
        print("re-run `signalengine score` to update scores")
        return 0
    if args.cmd == "renormalize":
        from .resolve import renormalize
        print(json.dumps(renormalize(con)))
        return 0
    if args.cmd == "mark":
        if not con.execute("SELECT 1 FROM entities WHERE id=?", (args.entity_id,)).fetchone():
            print(f"no entity #{args.entity_id} (use the id shown by `signalengine leads`)", file=sys.stderr)
            return 2
        con.execute("INSERT OR REPLACE INTO lead_status(entity_id, need, status, note, updated_at) VALUES (?,?,?,?,?)",
                    (args.entity_id, args.need, args.status, args.note, now_iso()))
        con.commit()
        print("ok")
        return 0
    if args.cmd == "status":
        for t in ("records", "entities", "signals", "scores", "snapshots", "lead_status"):
            print(f"{t:12s} {con.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]:>9,}")
        print("\nsignals by type:")
        for r in con.execute("SELECT signal_type, COUNT(*) c, MAX(signal_date) latest FROM signals GROUP BY 1 ORDER BY 2 DESC"):
            print(f"  {r['signal_type']:32s} {r['c']:>7,}  latest {r['latest']}")
        print("\nlast run per source:")
        for r in con.execute("SELECT source_id, MAX(started_at) s, status, error FROM runs GROUP BY source_id"):
            print(f"  {r['source_id']:24s} {r['s']} {r['status']} {r['error'] or ''}")
        return 0
    if args.cmd == "daily":
        ns = argparse.Namespace(source=None, since=None, until=None, days=args.days, verbose=args.verbose)
        ok = cmd_ingest(ns, sources, con)
        score_all(con, scoring)
        ts = now_iso()
        email_failed = False
        out_dir = _db_dir(con)                 # audit SE-12: outputs go next to the database in use (--db)
        for need in scoring["needs"]:
            rows = reports.query_leads(con, need=need, limit=5000)
            reports.dashboard(rows, need, str(out_dir / f"dashboard_{need}.html"), ts)
            md = reports.digest_markdown(reports.query_leads(con, need=need, since=str(date.today() - timedelta(days=args.days)), limit=200), need, args.days)
            (out_dir / f"digest_{need}.md").write_text(md)
            if args.email_to and need == "equipment_finance":
                try:
                    reports.send_email(f"Signal digest {date.today()} ({need})", md, args.email_to)
                except Exception as e:  # email is optional: never lose the run over it
                    email_failed = True
                    print(f"[error] email not sent: {type(e).__name__}: {e}", file=sys.stderr)
        print(f"outputs in {out_dir}")
        print("daily run complete" + ("" if ok else " (with source errors; see `signalengine status`)")
              + (" (email not sent; see error above)" if email_failed else ""))
        return 0 if ok and not email_failed else 1
    since = str(date.today() - timedelta(days=args.days)) if args.days else None
    rows = reports.query_leads(con, need=args.need, state=args.state, tier=args.tier, min_score=args.min_score,
                               signal_type=args.signal_type, category=args.category, since=since,
                               include_closed=args.all, limit=args.limit)
    if args.cmd == "leads":
        for r in rows:
            print(f"{r['tier']} {r['score']:5.1f}  #{r['entity_id']:<6} {r['display_name'][:40]:40s} {r['city'][:14]:14s} {r['state']}  "
                  f"{r['last_signal']}  {r['top_signal'][:70]}")
        print(f"\n{len(rows)} leads")
    elif args.cmd == "export":
        print(reports.export(rows, args.out, args.format))
    elif args.cmd == "digest":
        md = reports.digest_markdown(rows, args.need, args.days or 0)
        if args.out:
            Path(args.out).write_text(md); print(args.out)
        else:
            print(md)
        if args.email_to:
            reports.send_email(f"Signal digest ({args.need})", md, args.email_to)
    elif args.cmd == "dashboard":
        print(reports.dashboard(rows, args.need, args.out, now_iso()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
