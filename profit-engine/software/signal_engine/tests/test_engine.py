import json
from datetime import date

from conftest import load, src
from signalengine import reports
from signalengine.adapters import fmcsa, socrata, usaspending
from signalengine.normalize import norm_name, zip5
from signalengine.resolve import resolve
from signalengine.scoring import score_all, tier_of


def paged(rows):
    """Fake Socrata fetch: serves rows once, then empty."""
    calls = {"n": 0}

    def f(url, params=None, body=None, min_interval=0):
        calls["n"] += 1
        return rows if calls["n"] == 1 else []
    return f


# ---- normalisation / resolution -------------------------------------------------
def test_norm_name():
    assert norm_name("The O'Hare Plaza, L.L.C.") == "OHARE PLAZA"
    assert norm_name("Kalish Electric Co.") == "KALISH ELECTRIC"
    assert norm_name("ACME Services") == "ACME"
    assert norm_name("Services") == "SERVICES"          # never strips to nothing
    assert norm_name("Joe's Tacos DBA Taco King") == "JOES TACOS"
    assert zip5("60601-1234") == "60601" and zip5(None) == ""


def test_resolve_merges(con):
    a = resolve(con, "Kalish Electric Co.", state="IL", zip_code="60601")
    b = resolve(con, "KALISH ELECTRIC COMPANY", state="IL", zip_code="60622")
    c = resolve(con, "Kalish Electric", state="WI")
    assert a == b and a != c
    d = resolve(con, "Some Trucking LLC", state="IN", ids={"usdot": "123"})
    e = resolve(con, "Some Trucking Incorporated (renamed)", state="IN", ids={"usdot": "123"})
    assert d == e
    f = resolve(con, "Midwest Concrete Pumping", state="IL", zip_code="60007")
    g = resolve(con, "Midwest Concrete Pumpng", state="IL", zip_code="60007")   # typo, same zip -> fuzzy
    assert f == g


# ---- adapters ------------------------------------------------------------------
def test_socrata_permits(con, sources):
    rows = load("chi_permits.json")
    st = socrata.run(con, src(sources, "chi_permits"), date(2026, 11, 1), date(2026, 12, 4), fetch=paged(rows))
    assert st["fetched"] == len(rows) and st["new_records"] == len(rows)
    # idempotent: second run adds nothing
    st2 = socrata.run(con, src(sources, "chi_permits"), date(2026, 11, 1), date(2026, 12, 4), fetch=paged(rows))
    assert st2["new_records"] == 0 and st2["signals"] == 0
    names = [r[0] for r in con.execute("SELECT display_name FROM entities")]
    from signalengine.adapters.common import looks_like_person
    assert names and not [n for n in names if looks_like_person(n, strict=True)], names
    for s in con.execute("SELECT * FROM signals"):
        assert s["source_url"].startswith("https://data.cityofchicago.org/")
        assert json.loads(s["details_json"])["role"]


def test_socrata_licenses(con, sources):
    rows = load("chi_licenses.json")
    st = socrata.run(con, src(sources, "chi_business_licenses"), date(2026, 11, 1), date(2026, 12, 4), fetch=paged(rows))
    assert st["signals"] == len(rows)
    cats = {r[0] for r in con.execute("SELECT category FROM signals")}
    assert cats <= {"food_service", "auto_service", "medical", "industrial", "fitness", "general"}


def test_usaspending(con, sources):
    resp = load("usaspending_ky.json")
    cfg = dict(src(sources, "usaspending_awards"), states=["KY"])
    st = usaspending.run(con, cfg, date(2026, 11, 15), date(2026, 12, 3), fetch=lambda *a, **k: resp)
    assert st["signals"] == len(resp["results"]) > 0
    s = con.execute("SELECT * FROM signals LIMIT 1").fetchone()
    assert s["amount"] > 0 and s["source_url"].startswith("https://www.usaspending.gov/award/")
    assert json.loads(s["details_json"])["naics"]


def test_fmcsa_new_and_growth(con, sources):
    cfg = src(sources, "fmcsa_census")
    rows = load("fmcsa_new_wi.json")

    def fetch(url, params=None, **k):
        if params.get("$offset", 0):
            return []
        return rows if "add_date" in params["$where"] else []
    st = fmcsa.run(con, cfg, date(2026, 11, 25), date(2026, 12, 3), fetch=fetch)
    assert st["signals"] == len(rows)
    # simulate a later MCS-150 filing by the first carrier with 3 more power units
    r0 = dict(rows[0], mcs150_date="20270115", power_units=str(int(rows[0].get("power_units") or 0) + 3))

    def fetch2(url, params=None, **k):
        if params.get("$offset", 0):
            return []
        return [r0] if "mcs150_date" in params["$where"] else []
    st2 = fmcsa.run(con, cfg, date(2027, 1, 10), date(2027, 1, 20), fetch=fetch2)
    assert st2["fleet_growth"] == 1
    g = con.execute("SELECT * FROM signals WHERE signal_type='fleet_growth'").fetchone()
    assert g["amount"] == 3
    # same filing seen again -> no duplicate signal
    st3 = fmcsa.run(con, cfg, date(2027, 1, 10), date(2027, 1, 20), fetch=fetch2)
    assert st3["fleet_growth"] == 0


def test_fmcsa_no_growth_without_baseline(con, sources):
    cfg = src(sources, "fmcsa_census")
    r = dict(load("fmcsa_new_wi.json")[0], mcs150_date="20270115", power_units="9")
    st = fmcsa.run(con, cfg, date(2027, 1, 10), date(2027, 1, 20),
                   fetch=lambda url, params=None, **k: [r] if "mcs150" in params["$where"] and not params["$offset"] else [])
    assert st["fleet_growth"] == 0                       # no false growth on first sight


# ---- scoring / reports ---------------------------------------------------------
def _seed(con, sources):
    socrata.run(con, src(sources, "chi_permits"), date(2026, 11, 1), date(2026, 12, 4), fetch=paged(load("chi_permits.json")))
    socrata.run(con, src(sources, "chi_business_licenses"), date(2026, 11, 1), date(2026, 12, 4), fetch=paged(load("chi_licenses.json")))
    resp = load("usaspending_ky.json")
    usaspending.run(con, dict(src(sources, "usaspending_awards"), states=["KY"]), date(2026, 11, 1), date(2026, 12, 4),
                    fetch=lambda *a, **k: resp)


def test_scores_are_explained(con, sources, scoring):
    _seed(con, sources)
    out = score_all(con, scoring)
    assert out["equipment_finance"] > 0
    for row in con.execute("SELECT * FROM scores"):
        exp = json.loads(row["explanation_json"])
        assert 0 < row["score"] <= 100 and row["tier"] == tier_of(row["score"])
        total = sum(p["points"] for p in exp["parts"])
        assert abs(max(0, min(100, total)) - row["score"]) < 0.6     # score == sum of explained parts
        assert all(p.get("url") for p in exp["parts"] if p["type"] not in ("bonus", "penalty"))


def test_ignored_rules_score_zero(con, sources, scoring):
    eid = resolve(con, "Plain Office Co", state="IL")
    con.execute("INSERT INTO signals(entity_id, source_id, signal_type, signal_date, category, title, details_json, created_at)"
                " VALUES (?,?,?,?,?,?,?,?)", (eid, "x", "building_permit", date.today().isoformat(), "office", "t",
                                              json.dumps({"role": "contractor-general"}), "now"))
    score_all(con, scoring, ["equipment_finance"])
    assert con.execute("SELECT COUNT(*) FROM scores WHERE entity_id=?", (eid,)).fetchone()[0] == 0


def test_reports(con, sources, scoring, tmp_path):
    _seed(con, sources)
    score_all(con, scoring)
    rows = reports.query_leads(con, need="equipment_finance")
    assert rows and rows == sorted(rows, key=lambda r: -r["score"])
    p = reports.export(rows, str(tmp_path / "x.csv"))
    head = open(p).readline().strip().split(",")
    assert head == reports.EXPORT_COLS
    rows[0]["display_name"] = "</script><script>alert(1)</script>"
    html = open(reports.dashboard(rows, "equipment_finance", str(tmp_path / "d.html"), "now")).read()
    assert "</script><script>alert(1)" not in html
    md = reports.digest_markdown(rows, "equipment_finance", 7)
    assert "Evidence:" in md
    # outcome tracking hides closed leads
    con.execute("INSERT INTO lead_status VALUES (?,?,?,?,?)", (rows[1]["entity_id"], "equipment_finance", "ignore", "", "now"))
    assert rows[1]["entity_id"] not in [r["entity_id"] for r in reports.query_leads(con, need="equipment_finance")]


def test_blank_names_skipped(con, sources):
    cfg = dict(src(sources, "chi_business_licenses"))
    rows = [{"id": "x1", "date_issued": "2026-11-20T00:00:00", "legal_name": "   ", "license_description": "Retail Food"},
            {"id": "x2", "date_issued": "2026-11-20T00:00:00", "legal_name": "N/A"},
            {"id": "x3", "date_issued": "2026-11-20T00:00:00", "legal_name": "Real Diner LLC", "state": "IL"}]
    st = socrata.run(con, cfg, date(2026, 11, 1), date(2026, 12, 4), fetch=paged(rows))
    assert st["signals"] == 1
    assert [r[0] for r in con.execute("SELECT display_name FROM entities")] == ["Real Diner LLC"]


def test_same_address_flag_penalises_fleet(con, sources, scoring):
    """RT3: a 'new' fleet at the address of another active carrier is flagged and penalised (possible re-registration)."""
    cfg = src(sources, "fmcsa_census")
    rows = load("fmcsa_new_wi.json")
    r = dict(rows[0], power_units="12", classdef="PRIVATE PROPERTY", phy_street="100 MAIN ST", phy_zip="53202",
             add_date=date.today().strftime("%Y%m%d"))
    sibling = {"dot_number": "999", "legal_name": "OLD SISTER LLC", "add_date": "20150101", "power_units": "11", "status_code": "A"}

    def fetch(url, params=None, **k):
        w = params["$where"]
        if params.get("$offset", 0):
            return []
        if "upper(phy_street)" in w:
            assert "'100 MAIN ST'" in w and "53202" in w
            return [sibling]
        return [r] if "add_date between" in w else []
    st = fmcsa.run(con, dict(cfg, authority_feed=False), date.today(), date.today(), fetch=fetch)
    assert st["same_address_checked"] == 1
    sig = con.execute("SELECT * FROM signals WHERE signal_type='new_motor_carrier'").fetchone()
    d = json.loads(sig["details_json"])
    assert d["flags"] == ["same_address_carrier"] and d["same_address_carriers"][0]["usdot"] == "999"
    assert "shares address" in sig["title"]
    # idempotent: a second run does not look it up again
    assert fmcsa.annotate_same_address(con, cfg, fetch=lambda *a, **k: 1 / 0) == 0
    score_all(con, scoring, ["equipment_finance"])
    exp = json.loads(con.execute("SELECT explanation_json FROM scores WHERE entity_id=?", (sig["entity_id"],)).fetchone()[0])
    assert any(p["type"] == "penalty" and "same_address_carrier" in p["why"] for p in exp["parts"])


def test_pending_authority_ignored_for_equipment_finance(con, scoring):
    """RT3: start-up authorities are an insurance lead, not an equipment-finance lead."""
    eid = resolve(con, "Brand New Trucking LLC", state="IL", ids={"usdot": "123"})
    con.execute("INSERT INTO signals(entity_id, source_id, signal_type, signal_date, amount, category, title, details_json, created_at)"
                " VALUES (?,?,?,?,?,?,?,?,?)", (eid, "fmcsa", "authority_pending", date.today().isoformat(), 4, "trucking",
                                                "t", "{}", "now"))
    score_all(con, scoring)
    needs = {r[0] for r in con.execute("SELECT need FROM scores WHERE entity_id=?", (eid,))}
    assert "commercial_insurance" in needs and "equipment_finance" not in needs


# ---- audit regressions (deliverables/09_audit_technical_raw.md) ------------------
def test_se01_every_contact_on_a_permit_gets_a_signal(con, sources):
    cfg = src(sources, "chi_permits")
    row = dict(load("chi_permits.json")[0])
    for k in list(row):
        if k.startswith("contact_"):
            row.pop(k)
    row.update({"contact_1_type": "CONTRACTOR-ELECTRICAL", "contact_1_name": "SPARKY ELECTRIC INC",
                "contact_2_type": "OWNER", "contact_2_name": "TACO PALACE LLC",
                "contact_3_type": "CONTRACTOR-GENERAL CONTRACTOR", "contact_3_name": "BIG BUILD CORP"})
    socrata.process_rows(con, cfg, [row])
    names = {r[0] for r in con.execute("SELECT e.display_name FROM signals s JOIN entities e ON e.id=s.entity_id")}
    assert {"SPARKY ELECTRIC INC", "TACO PALACE LLC", "BIG BUILD CORP"} <= names


def test_se02_conflicting_ids_never_merge(con):
    a = resolve(con, "Same Name Trucking LLC", state="IL", ids={"usdot": "111"})
    b = resolve(con, "Same Name Trucking LLC", state="IL", ids={"usdot": "222"})
    assert a != b
    assert resolve(con, "anything", state="IL", ids={"usdot": "111"}) == a
    assert norm_name("PA Trucking LLC") == "PA TRUCKING"


def test_se03_abbreviations_and_ampersand_merge(con):
    a = resolve(con, "MK CONSTRUCTION & BUILDERS, INC.", state="IL", zip_code="60601")
    assert resolve(con, "MK CONSTRUCTION BUILDERS INC", state="IL", zip_code="60601") == a
    assert norm_name("ACME MECH SVCS") == norm_name("Acme Mechanical Services LLC")


def test_se04_csv_formula_injection(tmp_path):
    p = reports.export([{"display_name": "=HYPERLINK(\"x\")", "reasons": "+40 rule", "top_signal": "@SUM(1+1)"}],
                       str(tmp_path / "x.csv"))
    txt = open(p).read()
    assert "'=HYPERLINK" in txt and "'+40" in txt and "'@SUM" in txt


def test_se05_09_dashboard_is_inert(tmp_path):
    row = {"entity_id": 1, "display_name": "<!--<script>x</script>", "state": "IL", "city": "C", "zip": "", "email": "",
           "phone": "", "score": 50, "tier": "B", "flags": "", "status": "new", "last_signal": "2026-12-01",
           "signal_types": "t", "categories": "", "top_signal": "t", "reasons": "r",
           "evidence_urls": "javascript:alert(1) https://ok.example/x"}
    html_ = open(reports.dashboard([row], "equipment_finance", str(tmp_path / "d.html"), "now")).read()
    data = html_.split("const D=")[1].split(";const tb")[0]
    assert "<" not in data and "javascript:alert(1) https" in data   # data inert; JS filter drops non-http links
    assert "filter(u=>/^https?:[/][/]/i.test(u))" in html_


def test_se07_individuals_not_scored(con, scoring):
    eid = resolve(con, "DOUGLAS J MININGER", state="WI", ids={"usdot": "77"}, phone="6085551234")
    con.execute("INSERT INTO signals(entity_id, source_id, signal_type, signal_date, amount, category, title, details_json, created_at)"
                " VALUES (?,?,?,?,?,?,?,?,?)", (eid, "fmcsa", "authority_pending", date.today().isoformat(), 1, "trucking",
                                                "t", json.dumps({"org": "SOLE PROPRIETORSHIP"}), "now"))
    score_all(con, scoring)
    assert con.execute("SELECT COUNT(*) FROM scores WHERE entity_id=?", (eid,)).fetchone()[0] == 0


def test_se08_schema_change_fails_loudly(con, sources):
    import pytest
    cfg = src(sources, "chi_permits")
    with pytest.raises(RuntimeError):
        socrata.process_rows(con, cfg, [{"renamed_id": "1", "renamed_date": "2026-12-01"}])
    with pytest.raises(RuntimeError):
        usaspending.run(con, dict(src(sources, "usaspending_awards"), states=["KY"]), date(2026, 11, 1), date(2026, 12, 4),
                        fetch=lambda *a, **k: {"data": []})


def test_se10_suppressed_signal_adds_no_penalty(con, scoring):
    eid = resolve(con, "Acme Fleet Inc", state="IL", ids={"usdot": "55"})
    ins = lambda t, title, amt: con.execute(
        "INSERT INTO signals(entity_id, source_id, signal_type, signal_date, amount, category, title, details_json, created_at)"
        " VALUES (?,?,?,?,?,?,?,?,?)", (eid, "fmcsa", t, date.today().isoformat(), amt, "trucking", title, "{}", "now"))
    ins("new_motor_carrier", "New USDOT 55: PRIVATE PROPERTY, 10 power unit(s)", 10)
    score_all(con, scoring, ["equipment_finance"])
    s1 = con.execute("SELECT score FROM scores WHERE entity_id=?", (eid,)).fetchone()[0]
    ins("new_motor_carrier", "New USDOT 55: AUTHORIZED FOR HIRE, 10 power unit(s)", 10)   # weaker same-event signal with startup flag
    con.execute("UPDATE signals SET record_id=id")
    score_all(con, scoring, ["equipment_finance"])
    assert con.execute("SELECT score FROM scores WHERE entity_id=?", (eid,)).fetchone()[0] >= s1


def test_cli_smoke(tmp_path):
    """Every CLI command parses and runs against an empty database (catches syntax/regression errors in cli.py)."""
    from signalengine.cli import main
    db = str(tmp_path / "t.db")
    assert main(["--db", db, "status"]) == 0
    assert main(["--db", db, "score"]) == 0
    assert main(["--db", db, "reprocess"]) == 0
    assert main(["--db", db, "renormalize"]) == 0
    assert main(["--db", db, "mark", "99999", "contacted"]) == 2
    assert main(["--db", db, "export", "--out", str(tmp_path / "x.csv")]) == 0


def test_n1_merge_keeps_opt_out(con):
    from signalengine.resolve import _merge_into
    a = resolve(con, "Opt Out Paving LLC", state="IL")
    b = con.execute("INSERT INTO entities(norm_name, display_name, state, first_seen, last_seen, ids_json) "
                    "VALUES ('X','Opt-Out Paving','IL','t','t','{}')").lastrowid
    con.execute("INSERT INTO lead_status VALUES (?, 'equipment_finance', 'new', '', 't')", (a,))
    con.execute("INSERT INTO lead_status VALUES (?, 'equipment_finance', 'do_not_contact', 'asked us to stop', 't')", (b,))
    _merge_into(con, a, b, {})
    assert con.execute("SELECT status FROM lead_status WHERE entity_id=?", (a,)).fetchone()[0] == "do_not_contact"


def test_se06_reprocess_refreshes_links(con, sources):
    cfg = src(sources, "chi_permits")
    row = load("chi_permits.json")[0]
    socrata.process_rows(con, dict(cfg, url_template="", source_page="https://old.example/x y"), [row])
    socrata.process_rows(con, cfg, [row])
    urls = {r[0] for r in con.execute("SELECT source_url FROM signals")}
    assert urls and all(u.startswith("https://data.cityofchicago.org/") for u in urls)


def test_n2_small_window_without_contact_1_is_ok(con, sources):
    cfg = src(sources, "chi_permits")
    row = {k: v for k, v in load("chi_permits.json")[0].items() if not k.startswith("contact_1")}
    socrata.process_rows(con, cfg, [row])          # must not raise "schema changed"


def test_se07_people_vs_businesses():
    from signalengine.adapters.common import looks_like_person as p
    assert p("KENNETH DEAN TAYLOR", strict=True) and p("KAM YIU E WONG", strict=True)
    assert not p("NOYOLA INFRASTRUCTURE", strict=True) and not p("DIAMOND STRUCTURES", strict=True)
