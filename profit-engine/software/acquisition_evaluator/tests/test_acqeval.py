import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from acqeval.core import Listing, evaluate, screen, _band_median, _band_weight  # noqa: E402

EX = json.loads((Path(__file__).resolve().parent.parent / "examples" / "saas_example.json").read_text())


def test_example_math():
    r = evaluate(Listing(**EX))
    assert r.sde_ttm == 26000 - 3 * 40 * 52                     # owner hours above 1/wk charged at $40/h
    assert r.sde_conservative == min(r.sde_ttm, (6000 - 3 * 40 * 52 / 4) * 4)
    # base = blend of type median and interpolated band median; +0.5 recurring, -0.5 Google 55%; capped at 2.5x
    v = r.sde_conservative * 2.92
    w = _band_weight("saas", v)
    base = round(w * round(_band_median(v), 3) + (1 - w) * 2.92, 3)
    assert r.base_multiple == base
    assert r.multiple == round(min(base + 0.5 - 0.5, 2.5), 2)
    assert r.max_bid == round(r.multiple * r.sde_conservative, -2)
    assert not r.fatal and "ABOVE MAX BID" in r.verdict


def test_fatal_unverifiable():
    r = evaluate(Listing(**dict(EX, financials_verifiable=False)))
    assert r.max_bid == 0 and r.verdict.startswith("NO BID")


def test_small_saas_uses_small_band_and_cap_floor():
    r = evaluate(Listing(name="x", type="saas", asking_price=8000, ttm_net_profit=6000, last3m_net_profit=1500,
                         age_months=8, monthly_churn=0.12, financials_verifiable=True, google_organic_share=0.9))
    assert r.base_multiple == 2.08
    assert r.multiple == 0.8                                      # floored after -1 -0.75 -0.75
    assert any(a[0] == "floor" for a in r.adjustments)


def test_decline_and_concentration():
    r = evaluate(Listing(name="x", type="content", asking_price=30000, ttm_net_profit=15000, last3m_net_profit=2000,
                         top_customer_share=0.5, financials_verifiable=True))
    assert any("40%" in f for f in r.fatal)
    assert any(a[0] == "profit_decline" for a in r.adjustments)


def test_screening_rules():
    l = Listing(name="x", type="saas", asking_price=300, ttm_net_profit=2150 * 12,
                title="newbie friendly established profitable business $2,000/mo sign nda to watch", verification_badge=False)
    flags = screen(l)
    assert any(f.startswith("implausible_multiple") for f in flags)
    assert any("template_phrase" in f for f in flags)
    assert any(f.startswith("no_verification_badge") for f in flags)


def test_dd_plan_by_type():
    ids = lambda t: {d["id"] for d in evaluate(Listing(**dict(EX, type=t))).dd}
    assert "chrome_web_store" in ids("extension") and "chrome_web_store" not in ids("saas")
    assert "wporg_stats" in ids("wp_plugin") and "churn_cohorts" not in ids("content")


def test_bid_never_exceeds_policy_multiple():
    from acqeval.core import MAX_BID_MULTIPLE
    l = Listing(**EX)
    r = evaluate(l)
    assert r.multiple <= MAX_BID_MULTIPLE
    assert r.max_bid <= MAX_BID_MULTIPLE * r.sde_conservative + 50


def test_google_dependence_from_50_percent():
    l = Listing(**EX)
    l.google_organic_share = 0.55
    r = evaluate(l)
    assert any(a[0] == "google_dependence" for a in r.adjustments)


# ---- audit 09 (2026-12-05) regression tests: AE-01 .. AE-04 ----
import csv  # noqa: E402
import io  # noqa: E402

import pytest  # noqa: E402

from acqeval import cli  # noqa: E402
from acqeval.core import (MAX_BID_MULTIPLE, UNVERIFIED_VERDICT, classify_business_type,  # noqa: E402
                          payback_hurdle, restricted_categories)

LISTINGS = Path(__file__).resolve().parents[3] / "research" / "F_acquisitions" / "listings_observed.csv"
SCREENED = Path(__file__).resolve().parent.parent / "data" / "screened_listings_2026-12-05.csv"


def test_ae01_max_bid_invariant_to_ask():
    bids = {ask: evaluate(Listing(**dict(EX, asking_price=ask))).max_bid for ask in (49_999, 50_000, 5_000, 900_000)}
    assert bids[49_999] == bids[50_000] == bids[5_000] == bids[900_000]
    r = evaluate(Listing(**dict(EX, asking_price=49_999)))
    assert r.base_multiple == evaluate(Listing(**dict(EX, asking_price=2_000_000))).base_multiple


def test_ae01_band_follows_buyer_value():
    # same ask, larger SDE -> higher price band; the ask is irrelevant
    small = evaluate(Listing(name="x", type="content", asking_price=99_000, ttm_net_profit=10_000, financials_verifiable=True))
    big = evaluate(Listing(name="x", type="content", asking_price=99_000, ttm_net_profit=200_000, financials_verifiable=True))
    assert small.base_multiple < big.base_multiple
    assert "$29,200" in small.adjustments[0][2] and "$584,000" in big.adjustments[0][2]
    other_ask = evaluate(Listing(name="x", type="content", asking_price=20_000, ttm_net_profit=10_000, financials_verifiable=True))
    assert other_ask.max_bid == small.max_bid


def test_n3_no_cliff_at_band_edges():
    # a $50 change in SDE must never move the max bid by more than ~2.5% (it used to jump 20% at the $50k band
    # edge); what remains is rounding of the multiple to 0.01x and of the bid to $100
    for t in ("saas", "content", "subscription"):
        prev = None
        for sde in range(8_000, 420_000, 50):
            bid = evaluate(Listing(name="x", type=t, asking_price=100_000, ttm_net_profit=sde, financials_verifiable=True)).max_bid
            if prev:
                assert abs(bid - prev) <= max(300, 0.025 * prev), (t, sde, prev, bid)
            prev = bid
    assert _band_median(25_000) == 2.08 and _band_median(10_000) == 2.08 and _band_median(5_000_000) == 3.38
    assert 2.08 < _band_median(50_000) < 2.33


def test_ae03_small_band_rule_is_saas_only():
    sub = evaluate(Listing(name="s", type="subscription", asking_price=40_000, ttm_net_profit=7_000, financials_verifiable=True))
    assert sub.base_multiple == round((3.17 + 2.08) / 2, 3)          # 50/50 blend, not the small-SaaS rule
    saas = evaluate(Listing(name="s", type="saas", asking_price=40_000, ttm_net_profit=8_000, financials_verifiable=True))
    assert saas.base_multiple == 2.08                                # value 23.4k <= 35k: band median only
    assert _band_weight("saas", 50_000) == 0.75 and _band_weight("content", 10_000) == 0.5


def test_ae03_policy_cap_documented():
    r = evaluate(Listing(**EX))
    from acqeval.core import report_md
    assert f"buyer policy {MAX_BID_MULTIPLE}x" in report_md(r)
    method = json.loads((Path(__file__).resolve().parent.parent / "data" / "valuation_factors.json").read_text())["valuation_method"]
    assert "2.5x" in " ".join(method["steps"]) and "min(p75(type), 2.5)" in method["note"]


def test_ae04_unknown_verifiability_is_not_proceed():
    r = evaluate(Listing(**dict(EX, financials_verifiable=None, asking_price=30000, ttm_net_profit=30000, last3m_net_profit=7500)))
    assert r.verdict.startswith(UNVERIFIED_VERDICT) and "proceed" not in r.verdict
    assert not evaluate(Listing(**dict(EX, financials_verifiable=False))).verdict.startswith(UNVERIFIED_VERDICT)
    assert "proceed" in evaluate(Listing(**dict(EX, asking_price=10_000))).verdict


def test_ae04_hurdle_defined_above_100k():
    assert payback_hurdle(10_000) == 30 and payback_hurdle(60_000) == 36 and payback_hurdle(250_000) == 36
    r = evaluate(Listing(**dict(EX, asking_price=400_000)))
    assert any("36-month hurdle" in w for w in r.warnings)


def test_ae04_percent_shares_normalised_with_warning():
    r = evaluate(Listing(**dict(EX, google_organic_share=55)))
    assert r.listing.google_organic_share == 0.55
    assert any("google_organic_share given as 55" in w for w in r.warnings)
    assert [a for a in r.adjustments if a[0] == "google_dependence"][0][2].startswith("55%")
    with pytest.raises(ValueError):
        evaluate(Listing(**dict(EX, monthly_churn=-0.1)))
    with pytest.raises(ValueError):
        evaluate(Listing(**dict(EX, top_customer_share=140)))
    with pytest.raises(ValueError):
        evaluate(Listing(**dict(EX, asking_price=0)))


def test_ae04_cli_parses_money_strings_and_tristate_bool():
    assert cli.parse_number("$60,000") == 60000 and cli.parse_number(" 1,500.50 ") == 1500.5 and cli.parse_number("55%") == 0.55
    for bad in ("sixty", "1,50", "$", ""):
        with pytest.raises(ValueError):
            cli.parse_number(bad, "asking_price")
    l = cli._coerce(dict(EX, asking_price="$60,000", financials_verifiable="unknown"))
    assert l.asking_price == 60000 and l.financials_verifiable is None
    assert cli._coerce(dict(EX, financials_verifiable="no")).financials_verifiable is False


def test_ae04_empty_csv_has_message(tmp_path, capsys):
    p = tmp_path / "e.csv"
    p.write_text("listing_id,asking_price_usd\n")
    assert cli.main(["screen", str(p)]) == 1
    assert "no listings found" in capsys.readouterr().err
    p.write_text("")
    assert cli.main(["screen", str(p)]) == 1


def test_ae02_business_type_map():
    assert classify_business_type("Amazon KDP (children niche)") == "kdp"
    assert classify_business_type("ebook catalogue") == "kdp"
    assert classify_business_type("SaaS (AI KDP puzzle-book generator)") == "saas"     # a tool for KDP authors
    assert classify_business_type("Content (SEO directory)") == "content"
    assert classify_business_type("Content (Windows affiliate)") == "affiliate"
    assert classify_business_type("Content site + WP affiliate plugin") == "affiliate"
    assert classify_business_type("WordPress theme/plugin") == "wp_plugin"
    assert classify_business_type("Chrome extension (AI homework answers)") == "extension"
    assert classify_business_type("Google Workspace add-on (payments)") == "marketplace_app"
    assert classify_business_type("Something unusual") is None                         # never defaults to SaaS


def test_ae02_restricted_keywords_whole_word_in_type_and_notes():
    assert restricted_categories("Content (sponsored-post/link selling)") == ["sponsored post", "link selling"]
    assert "rewriter" in restricted_categories('SaaS ("rewriting" engine)')
    assert "rewriter" in restricted_categories("article spinning tool")
    assert restricted_categories("SaaS (IPTV)") == ["iptv"]
    assert restricted_categories("Signalsmith audio", "crypto signal bot") == ["signals"]
    assert restricted_categories("SaaS (churn flows)", "Romanian trade-registry certificates") == []
    l = Listing(name="x", type="content", asking_price=20000, ttm_net_profit=22920, notes="Content (sponsored-post/link selling)")
    assert evaluate(l).fatal


def _screen(rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
    return {r["listing_id"]: r for r in cli.screen_rows(list(csv.DictReader(io.StringIO(buf.getvalue()))))}


def test_ae02_screen_audit_rows():
    base = dict(marketplace="Flippa", url="", verification_badge_observed="Vetted", red_flags="", note="")
    out = _screen([
        dict(base, listing_id="98280", business_type="Amazon KDP (children niche)", asking_price_usd="56294", claimed_monthly_profit_usd="2760"),
        dict(base, listing_id="12207526", business_type="Content (sponsored-post/link selling)", asking_price_usd="20000", claimed_monthly_profit_usd="1910"),
        dict(base, listing_id="13434962", business_type='SaaS ("rewriting" engine)', asking_price_usd="37306", claimed_monthly_profit_usd="14100"),
        dict(base, listing_id="12266720", business_type="SaaS (IPTV)", asking_price_usd="20500", claimed_monthly_profit_usd="814"),
        dict(base, listing_id="n1", business_type="SaaS", asking_price_usd="$1,000", claimed_monthly_profit_usd="100",
             red_flags="sells links to SEOs (link selling)"),
        dict(base, listing_id="bad", business_type="SaaS", asking_price_usd="ask me", claimed_monthly_profit_usd="100"),
        dict(base, listing_id="odd", business_type="Mystery", asking_price_usd="1000", claimed_monthly_profit_usd="100"),
    ])
    assert out["98280"]["type"] == "kdp" and "Stripe" not in out["98280"]["next"]
    for lid in ("12207526", "13434962", "12266720", "n1"):
        assert out[lid]["fatal"] and out[lid]["indicative_max_bid_if_verified"] == "" and out[lid]["next"].startswith("skip"), lid
    assert out["bad"]["fatal"].startswith("input error") and out["bad"]["indicative_max_bid_if_verified"] == ""
    assert out["odd"]["type"] == "unclassified" and out["odd"]["indicative_max_bid_if_verified"] == ""


@pytest.mark.skipif(not LISTINGS.exists(), reason="Team F listings not present")
def test_ae02_committed_screen_is_current():
    import contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        assert cli.main(["screen", str(LISTINGS)]) == 0
    assert buf.getvalue() == SCREENED.read_text()
    rows = list(csv.DictReader(io.StringIO(buf.getvalue())))
    for r in rows:
        if r["fatal"]:
            assert r["indicative_max_bid_if_verified"] == ""


def test_n4_specific_types_beat_store():
    from acqeval.core import classify_business_type as c
    assert c("SaaS app store listing") == "saas"
    assert c("Ebook store") == "kdp"
    assert c("Shopify store") == "ecommerce" and c("Online store (pet supplies)") == "ecommerce"
    assert c("Chrome extension") == "extension" and c("WordPress plugin") == "wp_plugin"


def test_n5_ambiguous_churn_warns():
    from acqeval.core import validate
    _, w = validate(Listing(name="x", type="saas", asking_price=10_000, ttm_net_profit=5_000, monthly_churn=0.5))
    assert any("monthly_churn" in m and "50%" in m for m in w)
    _, w = validate(Listing(name="x", type="saas", asking_price=10_000, ttm_net_profit=5_000, monthly_churn=0.05))
    assert not any("monthly_churn" in m for m in w)
