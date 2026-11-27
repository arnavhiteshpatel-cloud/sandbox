import os

import numpy as np
import pytest

from sonoguide.nav.benchmark import run_episode
from sonoguide.nav.data import NAV_GEOMETRY, oracle_action, STOP
from sonoguide.nav.policies import OraclePosePolicy, RandomPolicy
from sonoguide.sim.env import NavigationEnv, evaluate, plane_errors
from sonoguide.sim.phantom import SID, Phantom, make_subject
from sonoguide.sim.probe import ProbePose, apply_action, relative_correction, target_poses
from sonoguide.sim.render import Renderer


def _target(seed=3):
    ph = Phantom(make_subject(seed))
    _, _, n, p = plane_errors(ph, ProbePose())
    return ph, target_poses(n, p)


def test_target_pose_lies_on_tt_plane_and_is_adequate():
    ph, tg = _target()
    assert len(tg) == 2
    for t in tg:
        ang, dist, _, _ = plane_errors(ph, t)
        assert ang < 1e-3 and dist < 1e-3
    rr = Renderer(NAV_GEOMETRY).render(ph, tg[0])
    gt = evaluate(ph, tg[0], rr)
    assert gt.adequate and gt.criteria["thalami_visible"] and gt.criteria["cerebellum_absent"]


def test_tc_plane_shows_cerebellum():
    ph = Phantom(make_subject(3)); s = ph.subject
    n, p = ph.planes["TC"]
    t = target_poses(s.R_head @ n, s.head_center_w + s.R_head @ p)[0]
    rr = Renderer(NAV_GEOMETRY).render(ph, t)
    assert (rr.structures == SID["cerebellum"]).any()


def test_actions_are_invertible_and_correction_consistent():
    p = ProbePose(3, -4, 20, 5, -3)
    for a in range(10):
        q = apply_action(apply_action(p, a), a ^ 1)
        assert np.allclose(q.as_array(), p.as_array(), atol=1e-9)
    assert np.allclose(relative_correction(p, p), 0)
    m = ProbePose.from_matrix(p.R, p.t)
    assert np.allclose(m.as_array(), p.as_array(), atol=1e-9)


def test_renderer_deterministic_and_shadowing():
    ph, tg = _target(5)
    r = Renderer(NAV_GEOMETRY)
    a, b = r.render(ph, tg[0]).image, r.render(ph, tg[0]).image
    assert np.array_equal(a, b) and a.dtype == np.uint8 and a.max() > 100


def test_oracle_reaches_target_random_does_not_usually():
    env = NavigationEnv(NAV_GEOMETRY, max_steps=60)
    pol = OraclePosePolicy()
    ep = run_episode(env, pol, seed=1, subject=1001, max_steps=60, post_hold=2)
    assert ep["success"] and ep["moves"] < 60
    assert oracle_action(np.zeros(5), True) == STOP


def test_api_smoke():
    from fastapi.testclient import TestClient
    from sonoguide.app.server import app
    c = TestClient(app)
    s = c.get("/api/status").json()
    assert "NOT FOR CLINICAL USE" in s["notice"]
    p = c.post("/api/sim/new", json={"subject_seed": 1001, "seed": 2}).json()
    assert p["mode"] == "simulation" and "image_png" in p
    l3 = [m for m in p["guidance"]["messages"] if m["level"] == 3][0]
    assert isinstance(l3["abstained"], bool)
    p2 = c.post(f"/api/sim/{p['id']}/action", json={"action": 0}).json()
    assert p2["step"] == 1
    assert c.get("/api/hardware").status_code == 200
    assert c.post("/api/session", json={"source": "/etc/passwd"}).status_code == 400


def test_api_rejects_unsafe_sources_and_bad_actions():
    from fastapi.testclient import TestClient
    from sonoguide.app.server import app, ROOT
    c = TestClient(app)
    for bad in ("igtl://203.0.113.5:80", "capture:0", ROOT + "_evil/x.png", os.path.join(ROOT, "src", "sonoguide", "cli.py")):
        assert c.post("/api/session", json={"source": bad}).status_code == 400
    p = c.post("/api/sim/new", json={"subject_seed": 1001, "seed": 2}).json()
    assert c.post(f"/api/sim/{p['id']}/action", json={"action": 10}).status_code == 422
    assert c.post(f"/api/sim/{p['id']}/action", json={"action": -1}).status_code == 422
    assert c.post("/api/sim/new", json={"policy": "nope"}).status_code == 422
    assert c.post("/api/hardware/test-igtl", json={"host": "8.8.8.8", "port": 1}).status_code == 400
    assert c.get("/api/status", headers={"host": "evil.example.com"}).status_code == 403


def test_tilt_text_matches_geometry():
    from sonoguide.sim.probe import ACTION_TEXT
    p = ProbePose(0, 0, 0, 0, 0)
    q = apply_action(p, 6)  # tilt+
    assert q.R[:, 2] @ p.R[:, 1] < 0 and "−elevation" in ACTION_TEXT["tilt+"]


def test_relative_correction_exact_with_tilt_and_rock():
    cur = ProbePose(0, 0, 10, 35, 35)
    R = cur.R
    u = R[:2, 0] / np.linalg.norm(R[:2, 0]); e = R[:2, 1] / np.linalg.norm(R[:2, 1])
    tgt = ProbePose(*(10 * u + 6 * e), 10, 35, 35)
    c = relative_correction(cur, tgt)
    assert np.allclose(c[:2], [10, 6], atol=1e-6)
    after = apply_action(cur, 0)  # one lateral slide step
    assert np.allclose(relative_correction(after, tgt)[:2], [8, 6], atol=1e-6)


def test_start_poses_show_skull_and_are_not_adequate():
    env = NavigationEnv(NAV_GEOMETRY)
    for s in range(8):
        o = env.reset(s, subject_seed=1000 + s)
        assert not o.gt.adequate and o.gt.visible["skull"] > 0.002


def test_engine_handles_changing_frame_sizes():
    from sonoguide.core.types import Frame, MetaField
    from sonoguide.pipeline import AnalysisEngine
    eng = AnalysisEngine(view_ckpt=None, seg_ckpt=None)
    rng = np.random.default_rng(0)
    for i in range(12):
        h = 120 if i % 2 else 140
        eng.process(Frame(i, MetaField.unavailable(), rng.integers(0, 255, (h, 160)).astype(np.uint8)))
