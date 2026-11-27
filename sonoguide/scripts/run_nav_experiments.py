#!/usr/bin/env python3
"""Simulation navigation experiments (Phase 7–8).

1. Generate supervised data from TRAINING synthetic subjects (seeds 0..N-1); half use
   randomised imaging settings (domain randomisation).
2. Train a 3-member SimNet ensemble.
3. Benchmark all policies on HELD-OUT subjects (seeds 1000+) under nominal and shifted imaging.
4. Validate the Level-2 'relative improvement' signal against ground truth on random walks.
All results are simulation results.
"""
import argparse, json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np

from sonoguide.nav import data as ND
from sonoguide.nav.models import train_ensemble, load_ensemble, run_nets
from sonoguide.nav.policies import build_policies
from sonoguide.nav.benchmark import run_benchmark
from sonoguide.quality.temporal import relative_trend
from sonoguide.sim.env import NavigationEnv

ap = argparse.ArgumentParser()
ap.add_argument("--n_train_subjects", type=int, default=64)
ap.add_argument("--per_subject", type=int, default=300)
ap.add_argument("--n_test_subjects", type=int, default=30)
ap.add_argument("--epochs", type=int, default=8)
ap.add_argument("--stage", default="all")
a = ap.parse_args()
R = "results/nav"; os.makedirs(R, exist_ok=True)
dpath = "data/processed/sim_nav_train.npz"
t0 = time.time()
if a.stage in ("all", "data"):
    half = a.n_train_subjects // 2
    ND.generate(list(range(half)), a.per_subject, "data/processed/sim_nav_a.npz")
    ND.generate(list(range(half, a.n_train_subjects)), a.per_subject, "data/processed/sim_nav_b.npz", shift=True)
    da, db = np.load("data/processed/sim_nav_a.npz"), np.load("data/processed/sim_nav_b.npz")
    np.savez_compressed(dpath, **{k: np.concatenate([da[k], db[k]]) for k in da.files})
    print("data", time.time() - t0, flush=True)
if a.stage == "train_resume":
    # member 0 was recorded by the interrupted run; train the remaining members
    import json as _j
    rec = "models/simnet/simnet_training.json"
    if not os.path.exists(rec):   # the interrupted run wrote no record: reconstruct member 0's from its log line
        line = [l for l in open("results/logs/nav.log") if l.startswith('{"corr_mae')][0]
        d0 = np.load(dpath); _s = d0["subject"]; _us = np.unique(_s); _vs = set(_us[: max(1, len(_us) // 8)])
        _j.dump({"n_train": int((~np.isin(_s, list(_vs))).sum()), "n_val": int(np.isin(_s, list(_vs)).sum()),
                 "val_subjects": sorted(int(x) for x in _vs), "members": [{**_j.loads(line), "epochs": 6}]}, open(rec, "w"), indent=2)
    train_ensemble(dpath, "models/simnet", n_members=3, epochs=a.epochs, members=[1, 2])
    print("train", time.time() - t0, flush=True)
if a.stage in ("all", "train"):
    train_ensemble(dpath, "models/simnet", n_members=3, epochs=a.epochs)
    print("train", time.time() - t0, flush=True)
if a.stage in ("all", "bench"):
    nets = load_ensemble("models/simnet")
    d = np.load(dpath)
    sub = np.random.default_rng(0).choice(len(d["img"]), 6000, replace=False)
    pols = build_policies(nets, {"img": d["img"][sub], "corr": d["corr"][sub], "adequate": d["adequate"][sub]})
    test = list(range(1000, 1000 + a.n_test_subjects))
    run_benchmark(pols, test, 2, 80, False, f"{R}/benchmark_nominal.json")
    learned = [p for p in pols if not p.uses_gt]
    run_benchmark(learned, test, 2, 80, True, f"{R}/benchmark_shifted.json")
    print("bench", time.time() - t0, flush=True)
if a.stage in ("all", "level2"):
    # Level-2 validation: random-walk trajectories from held-out subjects; compare the learned
    # trend message with the true change in view_score over the same window.
    nets = load_ensemble("models/simnet")
    env = NavigationEnv(ND.NAV_GEOMETRY, max_steps=400)
    rng = np.random.default_rng(5)
    rows = []
    for ep in range(30):
        obs = env.reset(50_000 + ep, subject_seed=1100 + ep)
        pred, true = [], []
        # biased random walk: occasionally follow oracle to create improving segments
        for t in range(64):
            o = run_nets(nets, obs.image[None])
            pred.append(float(o["close"][0])); true.append(ND.view_score(obs.gt.plane_angle_deg, obs.gt.plane_dist_mm))
            if len(pred) >= 16:
                tr = relative_trend(pred, window=8, min_delta=0.3)
                tt = np.log(np.clip(true[-8:], 1e-6, 1)).mean() - np.log(np.clip(true[-16:-8], 1e-6, 1)).mean()
                rows.append({"trend": tr["trend"], "true_delta": float(tt)})
            phase = (t // 16) % 2
            act = ND.oracle_action(obs.gt.correction, False) if (phase == 0 and rng.random() < 0.8) else int(rng.integers(0, 10))
            if act == ND.STOP:
                act = int(rng.integers(0, 10))
            obs, *_ = env.step(act)
    tru = np.array([r["true_delta"] for r in rows]); tr = np.array([r["trend"] for r in rows])
    thr = 0.05
    out = {"disclaimer": "SIMULATION ONLY", "n_windows": len(rows), "true_change_threshold_logscore": thr,
           "fraction_reported": float(np.mean(tr != "no_reliable_change")),
           "precision_improving": float(np.mean(tru[tr == "improving"] > thr)) if (tr == "improving").any() else None,
           "precision_worsening": float(np.mean(tru[tr == "worsening"] < -thr)) if (tr == "worsening").any() else None,
           "n_improving": int((tr == "improving").sum()), "n_worsening": int((tr == "worsening").sum()),
           "recall_improving": float(np.mean(tr[tru > 0.3] == "improving")) if (tru > 0.3).any() else None,
           "recall_worsening": float(np.mean(tr[tru < -0.3] == "worsening")) if (tru < -0.3).any() else None,
           "wrong_direction_rate": float(np.mean(((tr == "improving") & (tru < -thr)) | ((tr == "worsening") & (tru > thr))))}
    json.dump(out, open(f"{R}/level2_validation.json", "w"), indent=2)
    print(json.dumps(out, indent=1))
print("total", time.time() - t0)
