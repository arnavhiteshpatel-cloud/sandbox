import gzip
import http.client
import io
import json
import socket
import sqlite3
import ssl
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from buylist import cli, core, fetch, jsonstream, report, store  # noqa: E402

FIX = Path(__file__).resolve().parent / "fixtures"


def ck(name="Card", sid="s1", buy="6.00", qty=4, foil="false", variation="", edition="Set", url="mtg/set/card"):
    return {"name": name, "scryfall_id": sid, "price_buy": buy, "qty_buying": qty, "is_foil": foil,
            "variation": variation, "edition": edition, "url": url}


def mp(name="Card", sid="s1", price=300, finish="NF", lang="EN", cond="NM", qty=10, promos=(), url="https://manapool.com/card/x"):
    return {"product_type": "mtg_single", "product_id": f"{sid}{finish}{lang}{cond}{url}", "name": name, "scryfall_id": sid,
            "scryfall_ids": [sid], "language_id": lang, "condition_id": cond, "finish_id": finish, "low_price": price,
            "available_quantity": qty, "promo_types": list(promos), "is_oversized": False, "url": url}


# The tests were calibrated on $0.68 shipping a card (two cards per $1.35 package). The shipped default is now
# $1.35 (one card per package); tests pin the old figure so their expected values stay hand-checkable.
C = core.Costs(buy_ship_per_card=0.68)


def fo(ck_rows, mp_rows, costs=C, *a, **k):
    """find_opportunities without the watch list (most tests only need opportunities and stats)."""
    return core.find_opportunities(ck_rows, mp_rows, costs, *a, **k)[:2]


def expect_net(buy, ask, foil=False):
    ex = 0.75 if foil else 0.80
    return buy * (0.8 + 0.2 * ex) - (ask * (1 + 0.07 + 0.042) + 0.68 + 0.20)


def test_net_formula():
    assert core.Costs().buy_fee_rate == 0.042          # Mana Pool's buyer fee is in the default model
    assert C.net(5.0, 3.0) == pytest.approx(expect_net(5.0, 3.0))
    assert C.net(5.0, 3.0, foil=True) == pytest.approx(expect_net(5.0, 3.0, foil=True))


def test_basic_qualifies_and_rejects():
    opps, st = fo([ck(buy="6.00")], [mp(price=300)])
    assert len(opps) == 1 and opps[0].net == pytest.approx(expect_net(6, 3), abs=0.01)
    opps, _ = fo([ck(buy="3.70")], [mp(price=300)])        # margin too thin
    assert opps == []
    opps, _ = fo([ck(qty=0)], [mp(price=300)])  # CK not buying
    assert opps == []
    opps, _ = fo([ck(buy="150")], [mp(price=300)])         # above max_ck_buy
    assert opps == []
    opps, st = fo([ck()], [mp(cond="LP", price=100)])      # only a non-NM copy listed
    assert opps == [] and st["matched"] == 1 and st["no_nm_ask"] == 1


def test_language_must_match():
    # a cheap Italian NM copy must not be compared with CK's English printing
    opps, st = fo([ck()], [mp(lang="IT", price=100)])
    assert opps == [] and st["no_nm_ask"] == 1
    opps, _ = fo([ck()], [mp(lang="IT", price=100), mp(lang="EN", price=300)])
    assert len(opps) == 1 and opps[0].ask_nm == 3.0 and opps[0].language == "EN"
    # CK JPN printing uses the Japanese ask only
    jp = ck(edition="Strixhaven Mystical Archive", variation="JPN")
    opps, _ = fo([jp], [mp(lang="EN", price=100)])
    assert opps == []
    opps, _ = fo([jp], [mp(lang="JA", price=300)])
    assert len(opps) == 1 and opps[0].language == "JA" and opps[0].key.endswith("|JA")
    # Chinese can't be told apart (simplified vs traditional): skipped as ambiguous
    opps, st = fo([ck(variation="Chinese")], [mp(lang="CS", price=100)])
    assert opps == [] and st["ambiguous"] == 1
    assert core.ck_language({"edition": "Kaldheim Variants", "variation": "Phyrexian"}) == "PH"


def test_finish_matching_and_ambiguity():
    # foil uses the NM foil ask; no foil listing -> skipped
    opps, st = fo([ck(foil="true")], [mp(finish="NF", price=100)])
    assert opps == [] and st["no_nm_ask"] == 1
    opps, _ = fo([ck(foil="true")], [mp(finish="NF", price=100), mp(finish="FO", price=300)])
    assert len(opps) == 1 and opps[0].ask_nm == 3.0 and opps[0].finish == "foil"
    assert opps[0].net == pytest.approx(expect_net(6, 3, foil=True), abs=0.01)
    # raised foil shares a Scryfall id with plain foil: never compare
    opps, st = fo([ck(foil="true")], [mp(finish="FO", price=100, promos=["raisedfoil"])])
    assert opps == [] and st["ambiguous"] == 1
    opps, st = fo([ck(foil="true", variation="0096 - Raised Foil")], [mp(finish="FO", price=100)])
    assert opps == [] and st["ambiguous"] == 1
    # etched uses the etched ask
    opps, _ = fo([ck(foil="true", variation="Foil Etched")],
                                      [mp(finish="FO", price=100), mp(finish="EF", price=300)])
    assert len(opps) == 1 and opps[0].finish == "etched" and opps[0].ask_nm == 3.0
    # name mismatch on a shared id is treated as a mapping error
    opps, st = fo([ck(name="Other")], [mp(name="Card")])
    assert opps == [] and st["ambiguous"] == 1


def test_scryfall_id_claimed_by_two_cards_is_skipped():
    a, b = mp(name="Card", url="https://a"), mp(name="Card", url="https://b")
    vx = core.VariantIndex.build([a, b])
    assert vx.idx[("s1", "NF", "EN")] is None
    opps, st = fo([ck()], vx)
    assert opps == [] and st["ambiguous"] == 1


def test_basket_respects_budget_and_caps():
    opps, _ = fo(
        [ck(sid="a", buy="6", qty=1), ck(sid="b", buy="12", qty=5, name="B"), ck(sid="c", buy="5.5", qty=9, name="C")],
        [mp(sid="a", price=300), mp(sid="b", price=700, name="B", qty=1), mp(sid="c", price=250, name="C")])
    lines, tot = core.plan_basket(opps, budget=12.0, copies=2, costs=C)
    cash_each = lambda ask: ask * (1 + 0.07 + 0.042) + 0.68
    # the budget is checked against what checkout really costs, not the bare ask
    assert tot["cash_out"] <= 12.0 and tot["cash_out"] == pytest.approx(sum(l["qty"] * cash_each(l["ask_nm"]) for l in lines), abs=0.02)
    assert tot["cash_out"] > tot["spend_at_ask"]
    by = {l["key"].split("|")[0]: l["qty"] for l in lines}
    assert by.get("a", 0) <= 1 and by.get("b", 0) <= 1     # capped by CK qty and by listings available
    assert tot["expected_net"] == pytest.approx(sum(l["qty"] * l["net_each"] for l in lines))
    one, _ = core.plan_basket(opps, budget=1000.0, costs=C)  # default: one copy of each printing
    assert all(l["qty"] == 1 for l in one)


def test_two_ck_skus_on_one_scryfall_id_are_skipped_and_never_crash(tmp_path):
    # Card Kingdom gives two different physical cards one Scryfall id (e.g. two World Championship Wastelands)
    rows = [ck(name="Wasteland", buy="11", edition="Promotional", variation="Randy Buehler"),
            ck(name="Wasteland", buy="10", edition="Promotional", variation="Ben Rubin")]
    opps, st = fo(rows, [mp(name="Wasteland", price=600, qty=3)])
    assert opps == [] and st["ambiguous"] == 2
    # a SKU that Card Kingdom isn't buying still makes the key ambiguous
    opps, _ = fo([rows[0], dict(rows[1], qty_buying=0)], [mp(name="Wasteland", price=600)])
    assert opps == []
    # The List / Mystery Booster and World Championship editions match only the same set family on Mana Pool
    lst = ck(edition="Mystery Booster/The List")
    assert fo([lst], [mp(price=300)])[0] == []
    assert len(fo([lst], [dict(mp(price=300), set_code="PLST")])[0]) == 1
    wc = ck(edition="World Championships Seattle 1998")
    assert fo([wc], [mp(price=300)])[0] == [] and len(fo([wc], [dict(mp(price=300), set_code="wc98")])[0]) == 1
    # duplicate keys in a scan are stored once instead of crashing the day
    con = store.connect(tmp_path / "h.sqlite")
    o = core.Opportunity("k", "n", "e", "", "normal", 5, 1, 3, 1, 1.2, 0.3, "https://x", "https://y")
    stats = {"ck_rows": 1, "mp_rows": 1, "matched": 1, "ambiguous": 0, "qualifying": 1}
    store.record_scan(con, "2026-12-05", {}, stats, [o, o], "{}", "{}")
    assert con.execute("SELECT COUNT(*) FROM sightings").fetchone()[0] == 1


def test_language_and_treatment_patterns():
    assert core.ck_language({"edition": "Khans of Tarkir", "variation": "Yefim Kligerman"}) == "EN"
    assert core.ck_language({"edition": "Prerelease Cards", "variation": "Prerelease Foil - Non-English"}) is None
    assert core.ck_language({"edition": "Tales of Middle-earth Commander", "variation": "Elven"}) is None
    # set names that contain a treatment word are not ambiguous; the treatment in the variation is
    assert len(fo([ck(edition="Kamigawa: Neon Dynasty")], [mp(price=300)])[0]) == 1
    assert fo([ck(variation="Neon Ink Yellow")], [mp(price=300)])[0] == []


def test_watch_rows_ignore_rule_changes():
    rules = core.Rules(min_net=2.50)
    opps, st, watch = core.find_opportunities([ck(buy="6.00")], [mp(price=300)], C, rules, watch_floor=1.50)
    assert opps == [] and len(watch) == 1 and watch[0].qualifies is False and watch[0].net >= 1.50


def test_watch_band_ignores_price_and_quantity_rules():
    # audit A-19: max_ck_buy / min_ck_qty / min_ask_qty must not shrink what Stage A counts
    tight = core.Rules(max_ck_buy=5, min_ck_qty=10, min_ask_qty=5)
    opps, _, watch = core.find_opportunities([ck(buy="6.00", qty=2)], [mp(price=300, qty=1)], C, tight, watch_floor=1.50)
    assert opps == [] and len(watch) == 1 and watch[0].qualifies is False
    _, _, watch = core.find_opportunities([ck(buy="150")], [mp(price=300)], C, core.Rules(), watch_floor=1.50)
    assert watch == []                                          # outside the fixed $1-$100 band

def test_real_fixture_snapshot():
    ckd, _ = fetch.load_ck_path(FIX / "ck_pricelist.json", min_rows=1)
    vx, as_of = fetch.load_mp_path(FIX / "mp_variants.json", min_rows=1)
    opps, st = fo(ckd, vx)
    assert as_of and st["matched"] > 0 and len(opps) >= 3
    names = {o.name for o in opps}
    assert "Nissa, Who Shakes the World" not in names          # the known raised-foil artefact is excluded
    assert all(o.net >= 1.0 and o.margin >= 0.15 for o in opps)
    assert all(o.ck_url.startswith("https://www.cardkingdom.com/") for o in opps)
    assert all(o.mp_url.startswith("https://manapool.com/") for o in opps)


def test_jsonstream_matches_json_loads():
    doc = {"meta": {"as_of": "x"}, "data": [{"a": 1, "b": [1, {"c": "]},"}]}, {"d": None}, {}], "tail": [1, 2]}
    for text in (json.dumps(doc), json.dumps(doc, indent=2), " \n" + json.dumps(doc) + " \n"):
        got = []
        other, found = jsonstream.each_item(text, "data", got.append)
        assert found and got == doc["data"] and other == {"meta": {"as_of": "x"}, "tail": [1, 2]}
    other, found = jsonstream.each_item('{"data": []}', "data", got.append)
    assert found and other == {}
    _, found = jsonstream.each_item('{"rows": [1]}', "data", got.append)
    assert not found
    for bad in ('{"data": [1 2]}', '[1]', '{"data": [1,]}', '{"data": [1]'):
        with pytest.raises(ValueError):
            jsonstream.each_item(bad, "data", lambda x: None)


def test_persistence_runs(tmp_path):
    con = store.connect(tmp_path / "h.sqlite")
    mk = lambda k: core.Opportunity(k, "n", "e", "", "normal", 5, 1, 3, 1, 1.2, 0.3, "https://x", "https://y")
    meta, stats = {}, {"ck_rows": 1, "mp_rows": 1, "matched": 1, "ambiguous": 0, "qualifying": 1}  # noqa: E501
    store.record_scan(con, "2026-12-01", meta, stats, [mk("a"), mk("b")], "{}", "{}")
    store.record_scan(con, "2026-12-02", meta, stats, [mk("a"), mk("c")], "{}", "{}")
    store.record_scan(con, "2026-12-03", meta, stats, [mk("c")], "{}", "{}")
    p = store.persistence(con)
    assert [d["new"] for d in p["per_day"]] == [None, 1, 0]
    # b ran 1 scan, a ran 2 scans (both closed); c is still open
    assert p["closed_runs"] == 2 and p["median_run_scans"] == 2 and p["share_runs_ge_2"] == 0.5 and p["open_runs"] == 1
    # re-recording a day replaces it (idempotent)
    store.record_scan(con, "2026-12-03", meta, stats, [mk("c")], "{}", "{}")
    assert con.execute("SELECT COUNT(*) FROM sightings WHERE scan_date='2026-12-03'").fetchone()[0] == 1


def test_trade_log(tmp_path):
    con = store.connect(tmp_path / "h.sqlite")
    with con:
        con.execute("INSERT INTO trades(key,name,qty,bought_date,unit_cost,shipping_in,sold_date,unit_payout,downgraded,shipping_out)"
                    " VALUES ('k','n',4,'2026-12-01',3.0,2.0,'2026-12-10',5.0,0,1.0)")
    t = store.trade_summary(con)
    assert t["cards_sold"] == 4 and t["realised_net"] == pytest.approx(4 * 5 - 1 - (4 * 3 + 2))


def test_fetch_shape_check():
    with pytest.raises(fetch.SourceChanged):
        fetch.check_shape({"data": []}, fetch.CK_FIELDS, "CK")
    with pytest.raises(fetch.SourceChanged, match="fields missing"):
        fetch.check_shape({"data": [{"name": "x"}] * 1500}, fetch.CK_FIELDS, "CK")
    with pytest.raises(fetch.SourceChanged, match="many rows"):
        fetch.load_mp(json.dumps({"data": [mp()] * 10}))
    with pytest.raises(fetch.SourceChanged, match="fields missing"):
        fetch.load_mp(json.dumps({"data": [{"name": "x"}] * 1500}))
    with pytest.raises(fetch.SourceChanged, match="not valid JSON"):
        fetch.load_mp('{"data": [')
    vx, _ = fetch.load_mp(json.dumps({"meta": {"as_of": "t"}, "data": [mp(sid=str(i)) for i in range(1200)]}))
    assert vx.rows == 1200 and len(vx.idx) == 1200


class _Resp(io.BytesIO):
    def __init__(self, body, fail=None):
        super().__init__(body)
        self.headers, self.fail = {}, fail

    def read(self, *a):
        if self.fail:
            raise self.fail
        return super().read(*a)


def test_fetch_all_with_stub_opener(tmp_path):
    ck_doc = {"meta": {"created_at": "c"}, "data": [ck(sid=str(i), name=f"N{i}") for i in range(1100)]}
    mp_doc = {"meta": {"as_of": "m"}, "data": [mp(sid=str(i), name=f"N{i}") for i in range(1100)]}
    bodies = {fetch.CK_URL: json.dumps(ck_doc).encode(), fetch.MP_URL: json.dumps(mp_doc).encode()}
    ckl, vx, meta = fetch.fetch_all(tmp_path, opener=lambda req, timeout: _Resp(bodies[req.full_url]))
    assert len(ckl.rows) == 1100 and vx.rows == 1100 and meta == {"ck_created": "c", "mp_as_of": "m"}
    opps, st = fo(ckl, vx)
    assert st["qualifying"] == 1100
    assert [p.name for p in tmp_path.iterdir()] == []          # downloads are cleaned up
    # gzip bodies are decompressed while streaming
    gz = {k: gzip.compress(v) for k, v in bodies.items()}

    def gz_open(req, timeout):
        r = _Resp(gz[req.full_url])
        r.headers = {"Content-Encoding": "gzip"}
        return r
    assert fetch.fetch_all(tmp_path, opener=gz_open)[1].rows == 1100


@pytest.mark.parametrize("err", [socket.timeout("t"), http.client.IncompleteRead(b"x"), EOFError("e"),
                                 ssl.SSLError("s"), ConnectionResetError("r"), __import__("zlib").error("bad block")])
def test_download_errors_are_retried_then_reported(tmp_path, err):
    calls, sleeps = [], []

    def opener(req, timeout):
        calls.append(1)
        return _Resp(b"{}", fail=err)
    with pytest.raises(RuntimeError, match="could not fetch"):
        fetch.download("https://x", tmp_path / "f", opener=opener, sleep=sleeps.append)
    assert len(calls) == 3 and sleeps == [10, 20]           # no pointless sleep after the last attempt


def test_stale_download_folders_are_removed(tmp_path):
    import os, time
    old = tmp_path / "download_old"
    old.mkdir()
    (old / "mp.json").write_text("x")
    os.utime(old, (time.time() - 86400, time.time() - 86400))
    with pytest.raises(RuntimeError):
        fetch.fetch_all(tmp_path, opener=lambda req, timeout: _Resp(b"{}", fail=EOFError("e")), sleep=lambda s: None)
    assert not old.exists() and not list(tmp_path.glob("download_*"))


def test_cli_maps_download_failure_to_exit_4(tmp_path, monkeypatch):
    cfg = tmp_path / "c.json"
    cfg.write_text(json.dumps({"data_dir": str(tmp_path / "d")}))
    monkeypatch.setattr(fetch, "fetch_all", lambda **k: (_ for _ in ()).throw(RuntimeError("could not fetch x")))
    assert cli.main(["--config", str(cfg), "scan"]) == 4
    monkeypatch.setattr(fetch, "fetch_all", lambda **k: (_ for _ in ()).throw(KeyError("boom")))
    assert cli.main(["--config", str(cfg), "scan"]) == 5


def test_unchanged_sources_are_not_recorded(tmp_path, monkeypatch):
    cfg = tmp_path / "c.json"
    cfg.write_text(json.dumps({"data_dir": str(tmp_path / "d")}))
    ckl, _ = fetch.load_ck_path(FIX / "ck_pricelist.json", min_rows=1)
    vx, _ = fetch.load_mp_path(FIX / "mp_variants.json", min_rows=1)
    monkeypatch.setattr(fetch, "fetch_all", lambda **k: (ckl, vx, {"ck_created": "c1", "mp_as_of": "m1"}))
    assert cli.main(["--config", str(cfg), "scan", "--date", "2026-12-04"]) == 0
    assert cli.main(["--config", str(cfg), "scan", "--date", "2026-12-05"]) == 0
    con = sqlite3.connect(tmp_path / "d" / "history.sqlite")
    assert [r[0] for r in con.execute("SELECT scan_date FROM scans")] == ["2026-12-04"]


def test_bad_date_is_rejected_before_anything_is_written(tmp_path):
    cfg = tmp_path / "c.json"
    cfg.write_text(json.dumps({"data_dir": str(tmp_path / "d")}))
    with pytest.raises(SystemExit):
        cli.main(["--config", str(cfg), "scan", "--offline", str(FIX / "ck_pricelist.json"),
                  str(FIX / "mp_variants.json"), "--date", "2026-12-7"])
    assert not (tmp_path / "d").exists()


def test_report_escaping_and_guard(tmp_path):
    o = core.Opportunity("k", "<script>alert(1)</script>", "=HYPERLINK(1)", "", "normal", 5, 1, 3, 1, 1.2, 0.3,
                         "javascript:alert(1)", "https://ok")
    report.write_csv(tmp_path / "r.csv", [o], {})
    txt = (tmp_path / "r.csv").read_text()
    assert "'=HYPERLINK" in txt
    report.write_html(tmp_path / "r.html", "2026-12-05", {}, {"qualifying": 1}, [o], {}, [], {"cards": 0, "spend_at_ask": 0,
                      "cash_out": 0, "expected_net": 0}, {"per_day": []}, core.Costs().__dict__)
    h = (tmp_path / "r.html").read_text()
    assert "<script>alert(1)" not in h and 'href="javascript' not in h


def test_cli_offline_end_to_end(tmp_path):
    cfg = tmp_path / "config.json"
    cfg.write_text(json.dumps({"data_dir": str(tmp_path / "d"), "costs": {"buy_ship_per_card": 0.5}}))
    args = ["--config", str(cfg), "scan", "--offline", str(FIX / "ck_pricelist.json"), str(FIX / "mp_variants.json")]
    assert cli.main(args + ["--date", "2026-12-04"]) == 0
    assert cli.main(args + ["--date", "2026-12-05"]) == 0
    assert (tmp_path / "d" / "reports" / "latest.html").exists()
    con = sqlite3.connect(tmp_path / "d" / "history.sqlite")
    assert con.execute("SELECT COUNT(*) FROM scans").fetchone()[0] == 2
    csv2 = (tmp_path / "d" / "reports" / "spreads_2026-12-05.csv").read_text()
    csv1 = (tmp_path / "d" / "reports" / "spreads_2026-12-04.csv").read_text()
    assert "still open" in csv2 and ",new," not in csv2       # same data twice: nothing is new on day 2
    assert "still open" not in csv1
    assert cli.main(["--config", str(cfg), "stats"]) == 0
    assert cli.main(args + ["--date", "2026-12-05", "--skip-if-done"]) == 0
    assert con.execute("SELECT COUNT(*) FROM scans").fetchone()[0] == 2
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"costs": {"typo_rate": 1}}))
    assert cli.main(["--config", str(bad), "stats"]) == 6           # unknown setting: one line, exit 6
    bad.write_text("{not json")
    assert cli.main(["--config", str(bad), "stats"]) == 6           # syntax error: one line, exit 6


def test_trade_log_rejects_bad_numbers(tmp_path, capsys):
    cfg = tmp_path / "config.json"
    cfg.write_text(json.dumps({"data_dir": str(tmp_path / "d")}))
    base = ["--config", str(cfg), "trade-add", "--name", "X", "--qty", "4", "--unit-cost"]
    assert cli.main(base + ["nan"]) == 2
    assert cli.main(base + ["-1"]) == 2
    assert cli.main(["--config", str(cfg), "trade-add", "--name", "X", "--qty", "0", "--unit-cost", "1"]) == 2
    assert cli.main(base + ["2"]) == 0
    assert cli.main(["--config", str(cfg), "trade-sold", "1", "--unit-payout", "inf"]) == 2
    con = sqlite3.connect(tmp_path / "d" / "history.sqlite")
    assert con.execute("SELECT COUNT(*) FROM trades").fetchone()[0] == 1


def _scans(tmp_path, name, days, todays_keys):
    """Record scans on the given dates; todays_keys(i) returns [(key, net), ...] for scan i."""
    c = store.connect(tmp_path / f"{name}.sqlite")
    stats = {"ck_rows": 1, "mp_rows": 1, "matched": 1, "ambiguous": 0, "qualifying": 1}
    for i, d in enumerate(days):
        opps = [core.Opportunity(k, "n", "e", "", "normal", 5, 1, 3, 1, net, 0.3, "https://x", "https://y")
                for k, net in todays_keys(i)]
        store.record_scan(c, d, {}, stats, opps, "{}", "{}")
    return c


DAYS = [f"2026-12-{i:02d}" for i in range(1, 22)]          # 21 consecutive daily scans: 14 look-back + 7


def test_stage_a_pass_borderline_kill(tmp_path):
    life = lambda n, life: (lambda i: [(f"d{j}k{x}", 2.0) for j in range(max(0, i - life + 1), i + 1) for x in range(n)])
    a = store.stage_a(_scans(tmp_path, "pass", DAYS, life(6, 3)), 1.60, 40)
    assert a["new_last_7_days"] == 42 and a["retained_48h"] == 1.0 and a["status"] == "PASS"
    a = store.stage_a(_scans(tmp_path, "short", DAYS, life(6, 1)), 1.60, 40)   # gaps close the next day
    assert a["retained_48h"] == 0.0 and a["status"] == "BORDERLINE"
    assert store.stage_a(_scans(tmp_path, "kill", DAYS, life(3, 3)), 1.60, 40)["status"] == "KILL"
    assert store.stage_a(_scans(tmp_path, "few", DAYS[:5], life(6, 3)), 1.60, 40)["status"].startswith("insufficient")


def test_stage_a_wobbling_prices_are_not_new(tmp_path):
    # 24 fixed printings whose net alternates 1.61 / 1.59: nothing is ever new (audit A-05)
    c = _scans(tmp_path, "wobble", DAYS, lambda i: [(f"k{x}", 1.61 if i % 2 == 0 else 1.59) for x in range(24)])
    a = store.stage_a(c, 1.60, 40)
    assert a["new_last_7_days"] == 0 and a["status"] == "KILL"


def test_stage_a_waits_for_full_look_back(tmp_path):
    # audit B-01: the same 50 printings wobbling 1.55 / 1.62 looked "new" on day 8 with one day of history
    c = _scans(tmp_path, "thin", DAYS, lambda i: [(f"k{x}", 1.62 if i % 2 else 1.55) for x in range(50)])
    for n in range(8, 19):
        a = store.stage_a(c, 1.60, 40, end=DAYS[n - 1])
        assert a["status"].startswith(("collecting history", "insufficient")), (n, a)
    for n in range(19, 22):
        assert store.stage_a(c, 1.60, 40, end=DAYS[n - 1])["status"] == "KILL"


def test_stage_a_tolerates_one_missed_day(tmp_path):
    # audit B-07: a single missed scan (Mac off) doesn't take the verdict away for a week
    days = [d for d in DAYS if d != "2026-12-18"]
    life = lambda i: [(f"d{j}k{x}", 2.0) for j in range(max(0, i - 2), i + 1) for x in range(6)]
    a = store.stage_a(_scans(tmp_path, "missed", days, life), 1.60, 40)
    assert a["window_scans"] == 6 and a["status"] in ("PASS", "BORDERLINE")


def test_stage_a_needs_recent_scans(tmp_path):
    # 8 scans early in November, then one in December: no verdict from a single in-window scan (audit A-08)
    days = [f"2026-11-{i:02d}" for i in range(1, 9)] + ["2026-12-01"]
    c = _scans(tmp_path, "gap", days, lambda i: [(f"d{i}k{x}", 2.0) for x in range(50)])
    a = store.stage_a(c, 1.60, 40)
    assert a["status"].startswith("insufficient") and a["window_scans"] == 1
    assert store.stage_a(c, end="2026-10-30")["status"] == "no data"
