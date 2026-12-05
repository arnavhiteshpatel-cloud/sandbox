import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from acqeval.core import Listing, evaluate, screen  # noqa: E402

EX = json.loads((Path(__file__).resolve().parent.parent / "examples" / "saas_example.json").read_text())


def test_example_math():
    r = evaluate(Listing(**EX))
    assert r.sde_ttm == 26000 - 3 * 40 * 52                     # owner hours above 1/wk charged at $40/h
    assert r.sde_conservative == min(r.sde_ttm, (6000 - 3 * 40 * 52 / 4) * 4)
    # +0.5 recurring, -0.5 Google 55%, then capped by the 2.5x buyer policy
    assert r.multiple == round(min((2.92 + 2.33) / 2 + 0.5 - 0.5, 2.5), 2)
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
