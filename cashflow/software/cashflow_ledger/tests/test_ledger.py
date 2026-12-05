import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ledger import calc, cli, db, report  # noqa: E402


def E(day, stream, kind, amount, label=""):
    return {"day": day, "stream": stream, "kind": kind, "amount": amount, "label": label}


def test_monthly_and_window():
    es = [E("2026-12-01", "p", "income", 100), E("2026-12-03", "p", "income", 100), E("2026-12-03", "p", "hours", 3),
          E("2026-12-10", "m", "expense", 150), E("2026-12-28", "m", "income", 190), E("2027-01-02", "p", "income", 50)]
    m = calc.monthly(es, tax_rate=0.25, hour_value=10)
    assert list(m) == ["2026-12", "2027-01"]
    dec = m["2026-12"]
    assert dec["streams"]["p"]["net"] == 200 and dec["streams"]["p"]["per_hour"] == pytest.approx(66.67, abs=0.01)
    assert dec["streams"]["m"]["net"] == 40
    assert dec["total"]["net"] == 240 and dec["total"]["tax_set_aside"] == 60 and dec["total"]["after_tax"] == 180
    assert dec["total"]["net_after_labour"] == 210
    w = calc.window(es, "2027-01-02", 30)
    assert w["start"] == "2026-12-04" and w["total"]["net"] == 90       # 2026-12-01/03 fall outside
    neg = calc.monthly([E("2026-12-01", "m", "expense", 50)], 0.25)
    assert neg["2026-12"]["total"]["tax_set_aside"] == 0 and neg["2026-12"]["total"]["after_tax"] == -50
    # year to date: buy in January, get paid in February -> tax only on the $50 profit (audit A-25)
    ytd = calc.monthly([E("2027-01-10", "m", "expense", 350), E("2027-02-10", "m", "income", 400)], 0.25)
    assert ytd["2027-01"]["total"]["tax_set_aside"] == 0 and ytd["2027-02"]["total"]["tax_set_aside"] == 12.5
    # a loss month releases earlier set-aside; a new year starts fresh
    rel = calc.monthly([E("2027-01-10", "p", "income", 400), E("2027-02-10", "m", "expense", 200),
                        E("2028-01-10", "p", "income", 100)], 0.25)
    assert rel["2027-01"]["total"]["tax_set_aside"] == 100 and rel["2027-02"]["total"]["tax_set_aside"] == -50
    assert rel["2028-01"]["total"]["tax_set_aside"] == 25


def test_stop_rules():
    cfg = {"s": {"start": "2026-12-01", "stop_rules": [
        {"metric": "net", "min": 100, "by_day": 30, "why": "w"},
        {"metric": "count:leads", "min": 1, "by_day": 10},
        {"metric": "count_last_30:sessions", "min": 50, "by_day": 60}]},
        "off": {"start": None, "stop_rules": [{"metric": "net", "min": 1, "by_day": 1}]}}
    es = [E("2026-12-05", "s", "income", 60), E("2026-12-06", "s", "count", 40, "sessions"),
          E("2027-01-20", "s", "count", 20, "sessions")]
    r = {x["metric"]: x for x in calc.check_rules(es, cfg, "2026-12-15")}
    assert r["net"]["status"] == "pending" and r["count:leads"]["status"] == "STOP"
    r = {x["metric"]: x for x in calc.check_rules(es + [E("2026-12-20", "s", "income", 50)], cfg, "2026-12-31")}
    assert r["net"]["status"] == "pass" and r["net"]["value"] == 110
    late = es + [E("2027-01-05", "s", "income", 500)]                 # money after the day-30 deadline
    r = {x["metric"]: x for x in calc.check_rules(late, cfg, "2027-01-10")}
    assert r["net"]["status"] == "STOP" and r["net"]["value"] == 60
    r = {x["metric"]: x for x in calc.check_rules(es, cfg, "2027-01-30")}
    assert r["count_last_30:sessions"]["value"] == 20 and r["count_last_30:sessions"]["status"] == "STOP"
    assert all(x["stream"] == "s" for x in calc.check_rules(es, cfg, "2027-01-30"))   # no start date: not checked
    with pytest.raises(ValueError):
        calc.metric_value([], "s", "bogus", "2026-12-01", "2026-12-02")


def test_plasma_spacing():
    assert calc.plasma_next([]) is None
    assert str(calc.plasma_next(["2026-12-07"])) == "2026-12-09"                 # Mon -> Wed
    assert str(calc.plasma_next(["2026-12-07", "2026-12-10"])) == "2026-12-14"    # Mon, Thu -> next Mon
    assert str(calc.plasma_next(["2026-12-07", "2026-12-09"])) == "2026-12-14"    # 7 days after the first
    assert calc.plasma_violation(["2026-12-07"], "2026-12-08")                     # 1 day apart
    assert calc.plasma_violation(["2026-12-07", "2026-12-10"], "2026-12-12")       # third within 7 days
    assert calc.plasma_violation(["2026-12-07", "2026-12-10"], "2026-12-14") is None
    assert calc.plasma_violation(["2026-12-10", "2026-12-14"], "2026-12-07") is None  # 7th, 10th, 14th is legal
    assert calc.plasma_violation(["2026-12-10", "2026-12-14"], "2026-12-09")       # back-dated entry also checked
    # an old mistaken or forced pair doesn't block every later visit (audit A-09)
    assert calc.plasma_violation(["2027-01-04", "2027-01-05"], "2027-02-01") is None
    assert calc.plasma_violation(["2027-01-04", "2027-01-06", "2027-01-08"], "2027-01-20") is None
    assert calc.plasma_violation(["2027-01-04", "2027-01-07"], "2027-01-10")       # 3 in the 7 days from 01-04


def test_db_and_backup(tmp_path):
    p = tmp_path / "d" / "ledger.sqlite"
    con = db.connect(p)
    i = db.add(con, "2026-12-01", "p", "income", 10)
    with pytest.raises(ValueError):
        db.add(con, "2026-13-01", "p", "income", 10)
    with pytest.raises(ValueError):
        db.add(con, "2026-12-01", "p", "expense", -5)
    for bad in (float("nan"), float("inf")):
        with pytest.raises(ValueError):
            db.add(con, "2026-12-01", "p", "income", bad)
    with pytest.raises(ValueError):                          # all or nothing
        db.add_many(con, [("2026-12-03", "p", "visit", 1, "", ""), ("2026-12-03", "p", "income", -100, "", "")])
    assert not [e for e in db.entries(con) if e["day"] == "2026-12-03"]
    assert len(db.entries(con)) == 1 and db.delete(con, i) and not db.delete(con, i)
    db.add(con, "2026-12-02", "p", "income", 5)
    for k in range(3):
        b = db.backup(p, keep=2, stamp=f"2026-12-0{k + 1}_120000", keep_latest=1)
    assert b.exists() and len(list(b.parent.glob("*.sqlite"))) == 2


def test_report_escapes(tmp_path):
    es = [E("2026-12-01", "<b>x</b>", "income", 10), E("2026-12-02", "=cmd", "expense", 30)]
    cfg = {"target_monthly_net": 250, "tax_set_aside_rate": 0.25, "streams": {"<b>x</b>": {"name": "<img src=x>"}}}
    report.write_html(tmp_path / "r.html", "2026-12-05", cfg, calc.monthly(es), calc.window(es, "2026-12-05"),
                      [{"stream": "<s>", "metric": "net", "value": 1, "min": 2, "by": "x", "status": "STOP", "why": "<i>"}],
                      "2026-12-07")
    h = (tmp_path / "r.html").read_text()
    assert "<img src=x>" not in h and "<b>x</b>" not in h and "<i>" not in h and "■ STOP" in h
    report.write_csv(tmp_path / "e.csv", [dict(e, id=1, note="") for e in es])
    assert "'=cmd" in (tmp_path / "e.csv").read_text()


def test_cli_end_to_end(tmp_path, capsys):
    cfg = json.loads((Path(__file__).resolve().parent.parent / "config.example.json").read_text())
    cfg["data_dir"] = str(tmp_path / "data")
    cfg["streams"]["plasma"]["start"] = "2026-12-07"
    c = tmp_path / "config.json"
    c.write_text(json.dumps(cfg))
    run = lambda *a: cli.main(["--config", str(c), *a])
    assert run("visit", "--pay", "100", "--hours", "2", "--date", "2026-12-07") == 0
    assert run("visit", "--pay", "100", "--date", "2026-12-08") == 2               # refused: 1 day later
    assert run("visit", "--pay", "-100", "--date", "2026-12-09") == 2              # bad pay: nothing saved
    assert run("add", "income", "plasma", "nan") == 2
    assert run("visit", "--pay", "100", "--date", "2026-12-09") == 0
    assert run("next-visit") == 0 and capsys.readouterr().out.strip().endswith("2026-12-14")
    assert run("add", "expense", "mtg_buylist", "20", "--date", "2026-12-10") == 0
    assert run("count", "payroll_referrals", "sessions", "12", "--date", "2026-12-10") == 0
    assert run("add", "income", "plasma", "10", "--date", "2026-99-01") == 2       # bad date reported, not a crash
    assert run("status", "--date", "2027-01-07") == 1                              # day-30 rule: $200 < $350 -> STOP
    out = capsys.readouterr().out
    assert "[STOP] plasma" in out
    assert run("report", "--date", "2026-12-20") == 0
    assert (tmp_path / "data" / "reports" / "dashboard.html").exists()
    assert list((tmp_path / "data" / "backups").glob("ledger_*.sqlite"))
    assert run("export", str(tmp_path / "x.csv")) == 0
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"streams": {"x": {"stop_rules": [{"metric": "nett", "min": 1, "by_day": 1}]}}}))
    assert cli.main(["--config", str(bad), "status"]) == 6           # misspelt metric: one line, exit 6
    bad.write_text(json.dumps({"targett": 1}))
    assert cli.main(["--config", str(bad), "status"]) == 6
    bad.write_text("{broken")
    assert cli.main(["--config", str(bad), "status"]) == 6
    bad.write_text(json.dumps({"streams": {"x": {"start": "2027-1-1"}}}))
    assert cli.main(["--config", str(bad), "status"]) == 6
    # Python 3.11 accepts these ISO forms; the ledger must not (audit B-06)
    assert run("add", "income", "plasma", "10", "--date", "20270104") == 2
    assert run("visit", "--date", "2027-W02-3") == 2
    with pytest.raises(ValueError):
        db.add(db.connect(tmp_path / "x.sqlite"), "20270104", "p", "income", 1)


def test_after_tax_is_year_to_date_everywhere(tmp_path, capsys):
    # audit A-25: buy $350 in January, get $400 in February -> $12.50 tax, not $100, in every view
    es = [E("2027-01-02", "c", "expense", 350), E("2027-02-10", "c", "income", 400)]
    w = calc.window(es, "2027-02-10", 30)["total"]
    assert w["net"] == 400 and w["tax_set_aside"] == 12.5 and w["after_tax"] == 387.5
    assert calc.monthly(es)["2027-02"]["total"]["after_tax"] == 387.5
    # across new year: December profit, January window
    es2 = [E("2026-12-20", "c", "income", 100), E("2027-01-05", "c", "income", 100)]
    assert calc.window(es2, "2027-01-10", 30)["total"]["tax_set_aside"] == 50.0
    cfg = {"data_dir": str(tmp_path / "d"), "streams": {}}
    c = tmp_path / "c.json"
    c.write_text(json.dumps(cfg))
    run = lambda *a: cli.main(["--config", str(c), *a])
    assert run("add", "expense", "c", "350", "--date", "2027-01-02") == 0
    assert run("add", "income", "c", "400", "--date", "2027-02-10") == 0
    capsys.readouterr()
    run("status", "--date", "2027-02-10")
    out = capsys.readouterr().out
    assert "$387.50" in out and "only 40 days of history" in out
    run("status", "--date", "2027-04-10")                      # 90-day average: (400 - 350 - 12.5) / 3 < 250
    assert "not yet (90-day average" in capsys.readouterr().out


def test_backups_keep_one_per_day(tmp_path):
    p = tmp_path / "ledger.sqlite"
    db.connect(p)
    for day in range(1, 8):
        db.backup(p, keep=5, stamp=f"2027-01-0{day}_090000")
    for k in range(10):                                      # a burst of manual runs on one day
        db.backup(p, keep=5, stamp=f"2027-01-07_1{k}0000")
    names = sorted(f.stem for f in (tmp_path / "backups").glob("*.sqlite"))
    days = {n[7:17] for n in names}
    assert days == {f"2027-01-0{d}" for d in range(3, 8)}       # the newest 5 days are still covered
