import json
import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from buylist import cli, core, fetch, report, store  # noqa: E402

FIX = Path(__file__).resolve().parent / "fixtures"


def ck(name="Card", sid="s1", buy="5.00", qty=4, foil="false", variation="", edition="Set", url="mtg/set/card"):
    return {"name": name, "scryfall_id": sid, "price_buy": buy, "qty_buying": qty, "is_foil": foil,
            "variation": variation, "edition": edition, "url": url}


def mp(name="Card", sid="s1", nm=300, nm_foil=None, nm_etched=None, qty=10, promos=(), url="https://manapool.com/card/x"):
    return {"name": name, "scryfall_id": sid, "scryfall_ids": [sid], "price_cents_nm": nm, "price_cents_nm_foil": nm_foil,
            "price_cents_nm_etched": nm_etched, "available_quantity": qty, "promo_types": list(promos), "url": url}


def test_net_formula():
    c = core.Costs(sales_tax_rate=0.07, buy_ship_per_card=0.30, sell_ship_per_card=0.20, downgrade_share=0.2,
                   downgrade_factor=0.85)
    assert c.net(5.0, 3.0) == pytest.approx(5.0 * 0.97 - (3.0 * 1.07 + 0.5))


def test_basic_qualifies_and_rejects():
    opps, st = core.find_opportunities([ck(buy="5.00")], [mp(nm=300)])
    assert len(opps) == 1 and opps[0].net == pytest.approx(5 * 0.97 - (3 * 1.07 + 0.5), abs=0.01)
    opps, _ = core.find_opportunities([ck(buy="3.60")], [mp(nm=300)])          # margin too thin
    assert opps == []
    opps, _ = core.find_opportunities([ck(buy="5.00", qty=0)], [mp(nm=300)])   # CK not buying
    assert opps == []
    opps, _ = core.find_opportunities([ck(buy="150")], [mp(nm=300)])           # above max_ck_buy
    assert opps == []


def test_finish_matching_and_ambiguity():
    # foil uses the NM foil ask; missing foil ask -> skipped
    opps, st = core.find_opportunities([ck(foil="true")], [mp(nm=100, nm_foil=None)])
    assert opps == [] and st["no_nm_ask"] == 1
    opps, _ = core.find_opportunities([ck(foil="true")], [mp(nm=100, nm_foil=300)])
    assert len(opps) == 1 and opps[0].ask_nm == 3.0 and opps[0].finish == "foil"
    # raised foil shares a Scryfall id with plain foil: never compare
    opps, st = core.find_opportunities([ck(foil="true")], [mp(nm_foil=100, promos=["raisedfoil"])])
    assert opps == [] and st["ambiguous"] == 1
    opps, st = core.find_opportunities([ck(foil="true", variation="0096 - Raised Foil")], [mp(nm_foil=100)])
    assert opps == [] and st["ambiguous"] == 1
    # etched uses the etched ask
    opps, _ = core.find_opportunities([ck(foil="true", variation="Foil Etched")], [mp(nm_foil=100, nm_etched=300)])
    assert len(opps) == 1 and opps[0].finish == "etched" and opps[0].ask_nm == 3.0
    # name mismatch on a shared id is treated as a mapping error
    opps, st = core.find_opportunities([ck(name="Other")], [mp(name="Card")])
    assert opps == [] and st["ambiguous"] == 1


def test_scryfall_id_claimed_by_two_cards_is_skipped():
    a, b = mp(name="Card", url="https://a"), mp(name="Card", url="https://b")
    idx = core.index_mana_pool([a, b])
    assert idx["s1"] is None
    opps, _ = core.find_opportunities([ck()], [a, b])
    assert opps == []


def test_basket_respects_budget_and_caps():
    opps, _ = core.find_opportunities(
        [ck(sid="a", buy="6", qty=1), ck(sid="b", buy="12", qty=5, name="B"), ck(sid="c", buy="5", qty=9, name="C")],
        [mp(sid="a", nm=300), mp(sid="b", nm=700, name="B", qty=1), mp(sid="c", nm=250, name="C")])
    lines, tot = core.plan_basket(opps, budget=12.0, copies=2)
    assert tot["spend_at_ask"] <= 12.0
    by = {l["key"].split("|")[0]: l["qty"] for l in lines}
    assert by.get("a", 0) <= 1 and by.get("b", 0) <= 1     # capped by CK qty and by listings available
    assert tot["expected_net"] == pytest.approx(sum(l["qty"] * l["net_each"] for l in lines))


def test_real_fixture_snapshot():
    ckd = json.loads((FIX / "ck_pricelist.json").read_text())["data"]
    mpd = json.loads((FIX / "mp_prices.json").read_text())["data"]
    opps, st = core.find_opportunities(ckd, mpd)
    assert st["matched"] > 0 and len(opps) >= 5
    names = {o.name for o in opps}
    assert "Nissa, Who Shakes the World" not in names          # the known raised-foil artefact is excluded
    assert all(o.net >= 1.0 and o.margin >= 0.15 for o in opps)
    assert all(o.ck_url.startswith("https://www.cardkingdom.com/") for o in opps)


def test_persistence_runs(tmp_path):
    con = store.connect(tmp_path / "h.sqlite")
    mk = lambda k: core.Opportunity(k, "n", "e", "", "normal", 5, 1, 3, 1, 1.2, 0.3, "https://x", "https://y")
    meta, stats = {}, {"ck_rows": 1, "mp_rows": 1, "matched": 1, "ambiguous": 0, "qualifying": 1}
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
    rows = [{"name": "x"}] * 1500
    with pytest.raises(fetch.SourceChanged, match="fields missing"):
        fetch.check_shape({"data": rows}, fetch.CK_FIELDS, "CK")


def test_report_escaping_and_guard(tmp_path):
    o = core.Opportunity("k", "<script>alert(1)</script>", "=HYPERLINK(1)", "", "normal", 5, 1, 3, 1, 1.2, 0.3,
                         "javascript:alert(1)", "https://ok")
    report.write_csv(tmp_path / "r.csv", [o], {})
    txt = (tmp_path / "r.csv").read_text()
    assert "'=HYPERLINK" in txt
    report.write_html(tmp_path / "r.html", "2026-12-05", {}, {"qualifying": 1}, [o], {}, [], {"cards": 0, "spend_at_ask": 0,
                      "expected_net": 0}, {"per_day": []}, core.Costs().__dict__)
    h = (tmp_path / "r.html").read_text()
    assert "<script>alert(1)" not in h and 'href="javascript' not in h


def test_cli_offline_end_to_end(tmp_path):
    cfg = tmp_path / "config.json"
    cfg.write_text(json.dumps({"data_dir": str(tmp_path / "d"), "costs": {"buy_ship_per_card": 0.5}}))
    args = ["--config", str(cfg), "scan", "--offline", str(FIX / "ck_pricelist.json"), str(FIX / "mp_prices.json")]
    assert cli.main(args + ["--date", "2026-12-04"]) == 0
    assert cli.main(args + ["--date", "2026-12-05"]) == 0
    assert (tmp_path / "d" / "reports" / "latest.html").exists()
    con = sqlite3.connect(tmp_path / "d" / "history.sqlite")
    assert con.execute("SELECT COUNT(*) FROM scans").fetchone()[0] == 2
    assert cli.main(["--config", str(cfg), "stats"]) == 0
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"costs": {"typo_rate": 1}}))
    with pytest.raises(SystemExit):
        cli.main(["--config", str(bad), "stats"])
