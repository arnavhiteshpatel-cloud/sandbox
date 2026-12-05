import json
import sqlite3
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


C = core.Costs()


def expect_net(buy, ask, foil=False):
    ex = 0.75 if foil else 0.80
    return buy * (0.8 + 0.2 * ex) - (ask * (1 + 0.07 + 0.042) + 0.68 + 0.20)


def test_net_formula():
    assert core.Costs().buy_fee_rate == 0.042          # Mana Pool's buyer fee is in the default model
    assert C.net(5.0, 3.0) == pytest.approx(expect_net(5.0, 3.0))
    assert C.net(5.0, 3.0, foil=True) == pytest.approx(expect_net(5.0, 3.0, foil=True))


def test_basic_qualifies_and_rejects():
    opps, st = core.find_opportunities([ck(buy="6.00")], [mp(price=300)])
    assert len(opps) == 1 and opps[0].net == pytest.approx(expect_net(6, 3), abs=0.01)
    opps, _ = core.find_opportunities([ck(buy="3.70")], [mp(price=300)])        # margin too thin
    assert opps == []
    opps, _ = core.find_opportunities([ck(qty=0)], [mp(price=300)])  # CK not buying
    assert opps == []
    opps, _ = core.find_opportunities([ck(buy="150")], [mp(price=300)])         # above max_ck_buy
    assert opps == []
    opps, st = core.find_opportunities([ck()], [mp(cond="LP", price=100)])      # only a non-NM copy listed
    assert opps == [] and st["matched"] == 1 and st["no_nm_ask"] == 1


def test_language_must_match():
    # a cheap Italian NM copy must not be compared with CK's English printing
    opps, st = core.find_opportunities([ck()], [mp(lang="IT", price=100)])
    assert opps == [] and st["no_nm_ask"] == 1
    opps, _ = core.find_opportunities([ck()], [mp(lang="IT", price=100), mp(lang="EN", price=300)])
    assert len(opps) == 1 and opps[0].ask_nm == 3.0 and opps[0].language == "EN"
    # CK JPN printing uses the Japanese ask only
    jp = ck(edition="Strixhaven Mystical Archive", variation="JPN")
    opps, _ = core.find_opportunities([jp], [mp(lang="EN", price=100)])
    assert opps == []
    opps, _ = core.find_opportunities([jp], [mp(lang="JA", price=300)])
    assert len(opps) == 1 and opps[0].language == "JA" and opps[0].key.endswith("|JA")
    # Chinese can't be told apart (simplified vs traditional): skipped as ambiguous
    opps, st = core.find_opportunities([ck(variation="Chinese")], [mp(lang="CS", price=100)])
    assert opps == [] and st["ambiguous"] == 1
    assert core.ck_language({"edition": "Kaldheim Variants", "variation": "Phyrexian"}) == "PH"


def test_finish_matching_and_ambiguity():
    # foil uses the NM foil ask; no foil listing -> skipped
    opps, st = core.find_opportunities([ck(foil="true")], [mp(finish="NF", price=100)])
    assert opps == [] and st["no_nm_ask"] == 1
    opps, _ = core.find_opportunities([ck(foil="true")], [mp(finish="NF", price=100), mp(finish="FO", price=300)])
    assert len(opps) == 1 and opps[0].ask_nm == 3.0 and opps[0].finish == "foil"
    assert opps[0].net == pytest.approx(expect_net(6, 3, foil=True), abs=0.01)
    # raised foil shares a Scryfall id with plain foil: never compare
    opps, st = core.find_opportunities([ck(foil="true")], [mp(finish="FO", price=100, promos=["raisedfoil"])])
    assert opps == [] and st["ambiguous"] == 1
    opps, st = core.find_opportunities([ck(foil="true", variation="0096 - Raised Foil")], [mp(finish="FO", price=100)])
    assert opps == [] and st["ambiguous"] == 1
    # etched uses the etched ask
    opps, _ = core.find_opportunities([ck(foil="true", variation="Foil Etched")],
                                      [mp(finish="FO", price=100), mp(finish="EF", price=300)])
    assert len(opps) == 1 and opps[0].finish == "etched" and opps[0].ask_nm == 3.0
    # name mismatch on a shared id is treated as a mapping error
    opps, st = core.find_opportunities([ck(name="Other")], [mp(name="Card")])
    assert opps == [] and st["ambiguous"] == 1


def test_scryfall_id_claimed_by_two_cards_is_skipped():
    a, b = mp(name="Card", url="https://a"), mp(name="Card", url="https://b")
    vx = core.VariantIndex.build([a, b])
    assert vx.idx[("s1", "NF", "EN")] is None
    opps, st = core.find_opportunities([ck()], vx)
    assert opps == [] and st["ambiguous"] == 1


def test_basket_respects_budget_and_caps():
    opps, _ = core.find_opportunities(
        [ck(sid="a", buy="6", qty=1), ck(sid="b", buy="12", qty=5, name="B"), ck(sid="c", buy="5.5", qty=9, name="C")],
        [mp(sid="a", price=300), mp(sid="b", price=700, name="B", qty=1), mp(sid="c", price=250, name="C")])
    lines, tot = core.plan_basket(opps, budget=12.0, copies=2)
    assert tot["spend_at_ask"] <= 12.0
    by = {l["key"].split("|")[0]: l["qty"] for l in lines}
    assert by.get("a", 0) <= 1 and by.get("b", 0) <= 1     # capped by CK qty and by listings available
    assert tot["expected_net"] == pytest.approx(sum(l["qty"] * l["net_each"] for l in lines))


def test_real_fixture_snapshot():
    ckd, _ = fetch.load_ck((FIX / "ck_pricelist.json").read_text(), min_rows=1)
    vx, as_of = fetch.load_mp((FIX / "mp_variants.json").read_text(), min_rows=1)
    opps, st = core.find_opportunities(ckd, vx)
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


class _Resp:
    def __init__(self, body):
        self.body, self.headers = body, {}

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self):
        return self.body


def test_fetch_all_with_stub_opener():
    ck_doc = {"meta": {"created_at": "c"}, "data": [ck(sid=str(i), name=f"N{i}") for i in range(1100)]}
    mp_doc = {"meta": {"as_of": "m"}, "data": [mp(sid=str(i), name=f"N{i}") for i in range(1100)]}
    bodies = {fetch.CK_URL: json.dumps(ck_doc).encode(), fetch.MP_URL: json.dumps(mp_doc).encode()}
    ck_rows, vx, meta = fetch.fetch_all(opener=lambda req, timeout: _Resp(bodies[req.full_url]))
    assert len(ck_rows) == 1100 and vx.rows == 1100 and meta == {"ck_created": "c", "mp_as_of": "m"}
    opps, st = core.find_opportunities(ck_rows, vx)
    assert st["qualifying"] == 1100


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
    args = ["--config", str(cfg), "scan", "--offline", str(FIX / "ck_pricelist.json"), str(FIX / "mp_variants.json")]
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


def test_stage_a(tmp_path):
    con = store.connect(tmp_path / "h.sqlite")
    mk = lambda k, net: core.Opportunity(k, "n", "e", "", "normal", 5, 1, 3, 1, net, 0.3, "https://x", "https://y")
    stats = {"ck_rows": 1, "mp_rows": 1, "matched": 1, "ambiguous": 0, "qualifying": 1}

    def run(n_new, lifetime, days=8):
        c = store.connect(tmp_path / f"h{n_new}_{lifetime}.sqlite")
        for i in range(days):
            # each day n_new fresh keys appear and each lasts `lifetime` days; one key below the bar is ignored
            opps = [mk(f"d{j}k{x}", 2.0) for j in range(max(0, i - lifetime + 1), i + 1) for x in range(n_new)]
            store.record_scan(c, f"2026-12-{i + 1:02d}", {}, stats, opps + [mk(f"low{i}", 1.2)], "{}", "{}")
        return store.stage_a(c, 1.60, 40)

    assert run(6, 3, days=5)["status"].startswith("collecting")
    a = run(6, 3)
    assert a["new_last_7_days"] == 42 and a["retained_48h"] == 1.0 and a["status"] == "PASS"
    a = run(6, 1)                                     # gaps that close the next day
    assert a["retained_48h"] == 0.0 and a["status"] == "BORDERLINE"
    assert run(3, 3)["status"] == "KILL"              # 21 a week
    store.record_scan(con, "2026-12-01", {}, stats, [mk("a", 2.0)], "{}", "{}")
    assert store.stage_a(con, end="2026-11-30")["status"] == "no data"
