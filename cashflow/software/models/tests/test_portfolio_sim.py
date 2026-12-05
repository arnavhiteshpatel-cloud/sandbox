import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import portfolio_sim as ps  # noqa: E402

FLAT = {h: [100, 100, 100] for h in ps.HORIZONS}


def S(id, p, loss=0, group=None, net=FLAT, hours=1.0, **k):
    return dict(id=id, p_work=p, max_loss=loss, risk_group=group, monthly_net=net, hours_week=hours, **k)


def test_failure_books_capped_loss_once():
    d = ps.simulate([S("a", 0.0, loss=150)], {}, 2000, 1)["a"]
    assert all(-150 <= x <= 0 for x in d["d30"]) and min(d["d30"]) < -100
    assert all(x == 0 for h in ps.HORIZONS[1:] for x in d[h])
    d = ps.simulate([S("b", 0.0, loss=150, loss_horizon="d60")], {}, 500, 1)["b"]
    assert all(x == 0 for x in d["d30"]) and min(d["d60"]) < 0


def test_working_stream_and_probability():
    d = ps.simulate([S("a", 0.4)], {}, 20000, 2)["a"]["d365"]
    share = sum(1 for x in d if x == 100) / len(d)
    assert share == pytest.approx(0.4, abs=0.02)
    assert ps.summarise(d)["P>=250"] == 0 and ps.summarise(d)["P>=200"] == 0


def test_risk_group_correlates_failures():
    d = ps.simulate([S("a", 1.0, group="g"), S("b", 1.0, group="g")], {"g": 0.3}, 20000, 3)
    both_fail = sum(1 for x, y in zip(d["a"]["d90"], d["b"]["d90"]) if x == 0 and y == 0) / 20000
    assert both_fail == pytest.approx(0.3, abs=0.02)


def test_cli_tax_and_validation(tmp_path):
    f = tmp_path / "s.json"
    f.write_text(json.dumps({"streams": [S("a", 1.0, net={h: [400, 400, 400] for h in ps.HORIZONS}),
                                         S("b", 1.0, hours=4.5)]}))
    res = ps.main([str(f), "--runs", "200", "--tax-rate", "0.25", "--out", str(tmp_path / "o.json")])
    assert res["single"]["a"]["d365"]["median"] == 300
    combo = res["portfolios"][0]
    assert combo["d365"]["median"] == 375 and combo["within_hour_cap"] is False      # 5.5 h > 5 h cap
    f.write_text(json.dumps({"streams": [S("a", 1.2)]}))
    with pytest.raises(SystemExit):
        ps.main([str(f)])


def test_tail_risk_only_hits_working_runs():
    st = S("l", 0.5, loss=300, tail_risk={"p": 0.1, "max_loss": 6000, "horizon": "d90"})
    d = ps.simulate([st], {}, 20000, 4)["l"]["d90"]
    failed = [x for x in d if x == 0]
    big = [x for x in d if x < -300]                          # only the tail can lose more than $300
    assert len(failed) / 20000 == pytest.approx(0.5, abs=0.02)
    assert len(big) / 20000 == pytest.approx(0.5 * 0.1 * (5600 / 6000), abs=0.01)   # 100 + tail < -300


@pytest.mark.parametrize("bad", [
    {"risk_group": "typo"},
    {"monthly_net": {h: [300, 100, 50] for h in ps.HORIZONS}},
    {"monthly_net": {h: [100, 100] for h in ps.HORIZONS}},
    {"tail_risk": {"p": 2, "max_loss": 10}},
])
def test_bad_inputs_are_rejected(tmp_path, bad):
    f = tmp_path / "s.json"
    f.write_text(json.dumps({"risk_groups": {"g": 0.3}, "streams": [dict(S("a", 0.5), **bad)]}))
    with pytest.raises(SystemExit):
        ps.main([str(f)])
