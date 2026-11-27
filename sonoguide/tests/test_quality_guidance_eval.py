import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import balanced_accuracy_score

from sonoguide.core.types import AcquisitionMode
from sonoguide.eval import metrics as M
from sonoguide.eval.splits import check_group_leakage, patient_split
from sonoguide.guidance.engine import build_guidance
from sonoguide.preprocess.augment import DEGRADATIONS
from sonoguide.preprocess.fov import estimate_fov
from sonoguide.quality.anatomical import Status, assess_tt_plane
from sonoguide.quality.technical import technical_quality
from sonoguide.quality.temporal import TemporalTracker, relative_trend
from sonoguide.seg.unet import fit_ellipse, ramanujan
from sonoguide.views.inference import ViewPrediction


def speckle_sector(seed=0, size=160):
    rng = np.random.default_rng(seed)
    img = np.clip(rng.rayleigh(40, (size, size)), 0, 255).astype(np.uint8)
    yy, xx = np.mgrid[:size, :size]
    ang = np.arctan2(xx - size / 2, yy + 20)
    mask = (np.abs(ang) < 0.6) & (yy > 5)
    return np.where(mask, img, 0).astype(np.uint8)


def test_fov_estimation_on_sector():
    img = speckle_sector()
    f = estimate_fov(img)
    assert f.reliable and 0.2 < f.area_fraction < 0.9


@pytest.mark.parametrize("deg,metric,sign", [("gain_low", "median_level", -1), ("gain_high", "saturation", +1),
                                             ("blur", "sharpness", -1), ("contact_loss", "echo_fill", -1), ("noise", "noise", +1)])
def test_technical_metrics_monotone(deg, metric, sign):
    img = speckle_sector(1)
    m = estimate_fov(img).mask
    vals = [getattr(technical_quality(DEGRADATIONS[deg](img, s, np.random.default_rng(0)), m), metric) for s in (0, 0.5, 1.0)]
    assert sign * (vals[-1] - vals[0]) > 0


def test_motion_metric_uses_previous_frame():
    a = speckle_sector(1); b = speckle_sector(2)
    assert technical_quality(a).motion is None
    assert technical_quality(b, prev=a).motion > technical_quality(a, prev=a).motion


def test_temporal_hysteresis_and_trend():
    tr = TemporalTracker(alpha=0.5, on=0.7, off=0.5, min_persist=3)
    states = [tr.update(p, i * 0.1) for i, p in enumerate([0.1] * 5 + [0.95] * 10 + [0.6] * 3 + [0.05] * 6)]
    acq = [s.acquired for s in states]
    assert not acq[4] and acq[12] and acq[16] and not acq[-1]  # stays on through 0.6 (hysteresis)
    assert states[12].persistent
    up = relative_trend([0.1] * 8 + [0.9] * 8, window=8)
    flat = relative_trend(list(np.random.default_rng(0).uniform(0.4, 0.6, 16)), window=8)
    assert up["trend"] == "improving" and flat["trend"] == "no_reliable_change"
    assert relative_trend([0.5] * 5)["trend"] == "insufficient_history"


def _vp(pb, ptt):
    probs = {"Fetal abdomen": 0, "Fetal brain": pb, "Fetal femur": 0, "Fetal thorax": 0, "Maternal cervix": 0, "Other": 1 - pb}
    return ViewPrediction(probs, "Fetal brain", pb, {"Trans-thalamic": ptt, "Trans-cerebellum": 1 - ptt, "Trans-ventricular": 0},
                          {}, {}, False, [], "test")


def test_tt_adequacy_uses_not_assessed_and_truncation():
    shape = (200, 200)
    mask = np.zeros(shape, bool); yy, xx = np.mgrid[:200, :200]
    mask[((yy - 100) / 60) ** 2 + ((xx - 100) / 75) ** 2 < 1] = True
    e = fit_ellipse(mask.astype(np.uint8))
    rep = assess_tt_plane(_vp(0.95, 0.9), {"mask": mask, "ellipse": e}, np.ones(shape, bool), shape)
    st = {c.key: c.status for c in rep.criteria}
    assert st["brain_view"] == Status.PASS and st["tt_level"] == Status.PASS and st["head_in_fov"] == Status.PASS
    assert any(s == Status.NOT_ASSESSED for s in st.values())
    assert rep.adequate is True
    trunc = mask.copy(); trunc[:, :40] = True
    fov = np.ones(shape, bool); fov[:, :30] = False
    rep2 = assess_tt_plane(_vp(0.95, 0.2), {"mask": trunc & fov, "ellipse": e}, fov, shape)
    assert rep2.adequate is False


def test_level3_abstains_outside_simulation():
    g = build_guidance(AcquisitionMode.RECORDED, {"adequate": False, "criteria": [], "visible": [], "missing": []}, None, False, [],
                       policy_output={"action": 3, "text": "Tilt", "abstain": False})
    l3 = [m for m in g.messages if m.level == 3][0]
    assert l3.abstained and "simulation" in l3.reason
    g2 = build_guidance(AcquisitionMode.SIMULATION, None, None, False, [], {"action": 3, "text": "Tilt", "abstain": False})
    assert not [m for m in g2.messages if m.level == 3][0].abstained
    g3 = build_guidance(AcquisitionMode.RECORDED, None, None, True, ["OOD"])
    assert all(m.abstained for m in g3.messages)


def test_metrics_match_sklearn_and_calibration():
    rng = np.random.default_rng(0)
    y = rng.integers(0, 3, 500)
    logits = rng.normal(size=(500, 3)); logits[np.arange(500), y] += 1.5
    P = M.softmax(logits)
    r = M.classification_report(P, y, ["a", "b", "c"])
    assert r["balanced_accuracy"] == pytest.approx(balanced_accuracy_score(y, P.argmax(1)))
    onehot = np.eye(3)[y]
    assert M.expected_calibration_error(onehot * 0.999 + 0.0005, y) < 0.01
    assert M.brier_score(np.eye(3)[y], y) == 0
    rc = M.risk_coverage(P.max(1), P.argmax(1) == y)
    assert rc["risk"][0] <= rc["risk"][-1] + 1e-9
    lo, hi = M.bootstrap_ci(lambda i: float((P.argmax(1)[i] == y[i]).mean()), 500, n_boot=200)
    assert lo < (P.argmax(1) == y).mean() < hi
    assert M.dice(np.ones((4, 4)), np.ones((4, 4))) == 1.0
    assert M.ood_auroc(np.zeros(10), np.ones(10)) == 1.0


def test_patient_split_has_no_leakage():
    df = pd.DataFrame({"pid": np.repeat(np.arange(100), 5), "y": np.repeat(np.arange(100) % 4, 5)})
    df["split"] = patient_split(df, "pid", "y", seed=1)
    assert check_group_leakage(df, "pid", "split")["ok"]
    assert set(df.split) == {"train", "val", "test"}
    bad = df.copy(); bad.loc[0, "split"] = "test" if bad.loc[1, "split"] != "test" else "train"
    assert not check_group_leakage(bad, "pid", "split")["ok"]


def test_ellipse_fit_and_circumference():
    assert ramanujan(10, 10) == pytest.approx(2 * np.pi * 10, rel=1e-6)
    m = np.zeros((300, 400), np.uint8); yy, xx = np.mgrid[:300, :400]
    m[((xx - 200) / 120) ** 2 + ((yy - 150) / 80) ** 2 < 1] = 1
    e = fit_ellipse(m)
    assert e.ok and e.major == pytest.approx(240, rel=0.02) and e.minor == pytest.approx(160, rel=0.02)
    assert e.circumference == pytest.approx(ramanujan(120, 80), rel=0.02)
    e2 = fit_ellipse(m[::2, ::2], sx=2, sy=2)
    assert e2.circumference == pytest.approx(e.circumference, rel=0.03)


def test_checkpoint_rebuild_preserves_input_normalisation(tmp_path):
    """Regression test for the v0.1 bug: inference must normalise inputs exactly as training did."""
    import torch
    from sonoguide.views.models import build_model, model_from_checkpoint
    m = build_model("mobilenet_v3_small", pretrained=False, imagenet_norm=True)
    ck = {"arch": "mobilenet_v3_small", "state_dict": m.state_dict(), "config": {"pretrained": True}}
    r = model_from_checkpoint(ck)
    assert r.normalize_imagenet is True
    m.eval()
    x = torch.rand(2, 1, 96, 96)
    with torch.no_grad():
        assert torch.allclose(m(x)["plane"], r(x)["plane"], atol=1e-5)
    assert model_from_checkpoint({"arch": "smallcnn", "state_dict": build_model("smallcnn", False).state_dict(), "config": {"pretrained": False}}).normalize_imagenet is False


def test_view_checkpoint_reproduces_reported_accuracy():
    """End-to-end: the shipped checkpoint, through the inference path, matches its reported test accuracy."""
    import json, os
    from sonoguide import datasets as D
    from sonoguide.views.inference import ViewRecognizer
    ck = os.path.join(D.ROOT, "models", "views_mobilenet_v3s.pt")
    if not (os.path.exists(ck) and os.path.exists(os.path.join(D.PROC, "fetal_planes_160.npz"))):
        pytest.skip("checkpoint or processed data not available")
    arr, df = D.load_processed("fetal_planes", "160")
    te = np.where(df.split == "test")[0][:400]
    vr = ViewRecognizer(ck)
    P = M.softmax(vr.raw(np.stack([vr.prepare(arr["images"][i], True) for i in te]))["plane"], vr.T)
    acc = float((P.argmax(1) == df.y_plane.to_numpy()[te]).mean())
    reported = json.load(open(os.path.join(D.ROOT, "results", "views", "views_mobilenet_v3s", "metrics.json")))["test_plane"]["accuracy"]
    assert abs(acc - reported) < 0.05
