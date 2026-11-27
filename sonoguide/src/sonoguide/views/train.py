"""Train and evaluate view-recognition models on FETAL_PLANES_DB (patient-level splits).

Usage: python -m sonoguide.views.train --config configs/views_mobilenet.yaml

Writes results/views/<run>/ (metrics.json, predictions.npz, train_log.json) and
models/<run>.pt. Temperature scaling is fitted on the validation split only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import time
from typing import Dict

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import yaml

from .. import datasets as D
from ..eval import metrics as M
from ..preprocess.augment import augment, to_input
from .models import build_model, count_params

ROOT = D.ROOT


def _batches(n, bs, rng=None):
    idx = np.arange(n) if rng is None else rng.permutation(n)
    for i in range(0, n, bs):
        yield idx[i:i + bs]


@torch.no_grad()
def predict(model, images: np.ndarray, size: int, bs: int = 128) -> Dict[str, np.ndarray]:
    model.eval()
    out = {"plane": [], "brain": [], "feat": []}
    for b in _batches(len(images), bs):
        x = torch.from_numpy(np.stack([to_input(images[i], size) for i in b]))[:, None]
        o = model(x)
        for k in out:
            out[k].append(o[k].numpy())
    return {k: np.concatenate(v) for k, v in out.items()}


def fit_temperature(logits: np.ndarray, y: np.ndarray) -> float:
    t = torch.zeros(1, requires_grad=True)
    L = torch.from_numpy(logits).float(); Y = torch.from_numpy(y).long()
    opt = torch.optim.LBFGS([t], lr=0.1, max_iter=200)
    def closure():
        opt.zero_grad()
        loss = F.cross_entropy(L / torch.exp(t), Y)
        loss.backward()
        return loss
    opt.step(closure)
    return float(torch.exp(t).item())


def train(cfg: Dict) -> Dict:
    torch.set_num_threads(cfg.get("threads", 4))
    seed = cfg.get("seed", 0)
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    run = cfg["run"]
    size = cfg.get("input_size", 128)
    out_dir = os.path.join(ROOT, "results", "views", run); os.makedirs(out_dir, exist_ok=True)
    os.makedirs(os.path.join(ROOT, "models"), exist_ok=True)
    arr, df = D.load_processed("fetal_planes", "160")
    X = arr["images"]
    yp = df.y_plane.to_numpy(); yb = df.y_brain.to_numpy()
    tr = np.where(df.split == "train")[0]; va = np.where(df.split == "val")[0]; te = np.where(df.split == "test")[0]
    if cfg.get("train_machines"):  # device-shift experiment: restrict training/validation devices
        keep = df.US_Machine.isin(cfg["train_machines"]).to_numpy()
        tr = tr[keep[tr]]; va = va[keep[va]]
    if cfg.get("train_subset"):
        tr = rng.choice(tr, int(cfg["train_subset"]), replace=False)
    model = build_model(cfg["arch"], pretrained=cfg.get("pretrained", True))
    # class-balanced loss weights (inverse sqrt frequency) for the plane head
    cnt = np.bincount(yp[tr], minlength=6).astype(float)
    w_plane = torch.tensor((cnt.sum() / (6 * cnt)) ** 0.5, dtype=torch.float32)
    opt = torch.optim.AdamW(model.parameters(), lr=cfg.get("lr", 1e-3), weight_decay=cfg.get("wd", 1e-4))
    epochs = cfg.get("epochs", 10); bs = cfg.get("batch_size", 64)
    steps = epochs * int(np.ceil(len(tr) / bs))
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=cfg.get("lr", 1e-3), total_steps=steps, pct_start=0.15)
    log = []
    best = (-1, None)
    t0 = time.time()
    for ep in range(epochs):
        model.train()
        tl, nb = 0.0, 0
        for b in _batches(len(tr), bs, rng):
            ids = tr[b]
            x = torch.from_numpy(np.stack([augment(X[i], rng, size) for i in ids]))[:, None]
            o = model(x)
            loss = F.cross_entropy(o["plane"], torch.from_numpy(yp[ids]).long(), weight=w_plane, label_smoothing=0.05)
            mb = yb[ids] >= 0
            if mb.any():
                loss = loss + cfg.get("brain_weight", 0.5) * F.cross_entropy(o["brain"][torch.from_numpy(mb)],
                                                                            torch.from_numpy(yb[ids][mb]).long())
            opt.zero_grad(); loss.backward(); opt.step(); sched.step()
            tl += float(loss); nb += 1
        pv = predict(model, X[va], size)
        ba = M.classification_report(M.softmax(pv["plane"]), yp[va], D.PLANE_CLASSES)["balanced_accuracy"]
        log.append({"epoch": ep, "train_loss": tl / nb, "val_balanced_acc": ba, "elapsed_s": time.time() - t0})
        print(json.dumps(log[-1]), flush=True)
        if ba > best[0]:
            best = (ba, {k: v.clone() for k, v in model.state_dict().items()})
    model.load_state_dict(best[1])
    train_time = time.time() - t0
    # ---- evaluation --------------------------------------------------------------
    pv = predict(model, X[va], size); pt = predict(model, X[te], size)
    T = fit_temperature(pv["plane"], yp[va])
    mb_va = yb[va] >= 0
    Tb = fit_temperature(pv["brain"][mb_va], yb[va][mb_va])
    res = {"run": run, "config": cfg, "n_params": count_params(model), "train_time_s": train_time,
           "best_val_balanced_acc": best[0], "temperature_plane": T, "temperature_brain": Tb,
           "split_sizes": {"train": int(len(tr)), "val": int(len(va)), "test": int(len(te))},
           "test_patients": int(df.Patient_num.iloc[te].nunique())}
    P_raw = M.softmax(pt["plane"]); P = M.softmax(pt["plane"], T)
    res["test_plane_uncalibrated"] = {k: v for k, v in M.classification_report(P_raw, yp[te], D.PLANE_CLASSES).items() if k in ("ece", "brier", "nll")}
    res["test_plane"] = M.classification_report(P, yp[te], D.PLANE_CLASSES)
    res["test_plane"].update(M.with_ci(P, yp[te], df.Patient_num.to_numpy()[te], n_boot=300))
    res["test_plane_risk_coverage"] = M.risk_coverage(P.max(1), P.argmax(1) == yp[te])
    mb_te = yb[te] >= 0
    Pb = M.softmax(pt["brain"][mb_te], Tb)
    res["test_brain"] = M.classification_report(Pb, yb[te][mb_te], D.BRAIN_CLASSES)
    res["test_brain"].update(M.with_ci(Pb, yb[te][mb_te], df.Patient_num.to_numpy()[te][mb_te], n_boot=300))
    # per-device and per-operator
    for col in ("US_Machine", "Operator"):
        res[f"test_by_{col}"] = {}
        for v in sorted(df[col].iloc[te].unique()):
            m = (df[col].iloc[te] == v).to_numpy()
            if m.sum() >= 30:
                r = M.classification_report(P[m], yp[te][m], D.PLANE_CLASSES)
                res[f"test_by_{col}"][v] = {k: r[k] for k in ("n", "accuracy", "balanced_accuracy", "macro_f1", "ece")}
    # external: African dataset (4 classes present)
    arr_a, dfa = D.load_processed("african_planes", "160")
    pa = predict(model, arr_a["images"], size)
    Pa = M.softmax(pa["plane"], T); ya = dfa.y_plane.to_numpy()
    r6 = M.classification_report(Pa, ya, D.PLANE_CLASSES)
    present = [0, 1, 2, 3]
    Pa4 = Pa[:, present] / Pa[:, present].sum(1, keepdims=True)
    r4 = M.classification_report(Pa4, ya, [D.PLANE_CLASSES[i] for i in present])
    res["external_african"] = {
        "six_way": {k: r6[k] for k in ("n", "accuracy", "balanced_accuracy", "ece", "confusion")},
        "four_way_restricted": {k: r4[k] for k in ("n", "accuracy", "balanced_accuracy", "macro_f1", "ece")},
        "four_way_ci": M.with_ci(Pa4, ya, dfa.patient_key.to_numpy(), n_boot=300),
        "by_center": {c: float((Pa4[(dfa.Center == c).to_numpy()].argmax(1) == ya[(dfa.Center == c).to_numpy()]).mean())
                      for c in sorted(dfa.Center.unique())},
    }
    # Mahalanobis statistics (class-conditional means, shared covariance) from training features
    ptr = predict(model, X[tr], size)
    mus = np.stack([ptr["feat"][yp[tr] == k].mean(0) for k in range(6)])
    cov = np.cov((ptr["feat"] - mus[yp[tr]]).T) + 1e-3 * np.eye(ptr["feat"].shape[1])
    np.savez_compressed(os.path.join(out_dir, "predictions.npz"), val_logits=pv["plane"], test_logits=pt["plane"],
                        test_brain_logits=pt["brain"], test_feat=pt["feat"], val_feat=pv["feat"], val_idx=va, test_idx=te,
                        african_logits=pa["plane"], african_feat=pa["feat"], maha_means=mus, maha_prec=np.linalg.inv(cov))
    ckpt = os.path.join(ROOT, "models", f"{run}.pt")
    torch.save({"state_dict": model.state_dict(), "arch": cfg["arch"], "input_size": size, "temperature_plane": T,
                "temperature_brain": Tb, "plane_classes": D.PLANE_CLASSES, "brain_classes": D.BRAIN_CLASSES,
                "maha_means": mus, "maha_prec": np.linalg.inv(cov), "config": cfg, "version": "0.1.0"}, ckpt)
    with open(ckpt, "rb") as fh:
        res["checkpoint_sha256"] = hashlib.sha256(fh.read()).hexdigest()
    res["checkpoint"] = os.path.relpath(ckpt, ROOT)
    json.dump(log, open(os.path.join(out_dir, "train_log.json"), "w"), indent=2)
    json.dump(res, open(os.path.join(out_dir, "metrics.json"), "w"), indent=2, default=float)
    return res


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--config", required=True)
    a = ap.parse_args()
    cfg = yaml.safe_load(open(a.config))
    r = train(cfg)
    print(json.dumps({k: r[k] for k in ("run", "best_val_balanced_acc", "train_time_s")}, indent=1))
    print("test balanced acc", r["test_plane"]["balanced_accuracy"], r["test_plane"]["balanced_accuracy_ci"])


if __name__ == "__main__":
    main()
