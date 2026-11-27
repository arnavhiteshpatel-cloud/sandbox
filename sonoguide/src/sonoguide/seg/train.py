"""Train/evaluate the head segmentation U-Net on HC18 (subject-level split).

Metrics: Dice, IoU, HD95 (mm), head-circumference absolute error (mm) vs the
HC18 reference HC, using HC18 per-image pixel sizes. Also evaluates the effect
of Monte-Carlo-dropout uncertainty on HC error (does uncertainty flag failures?).
"""
from __future__ import annotations

import argparse
import json
import os
import time

import cv2
import numpy as np
import torch
import torch.nn.functional as F

from .. import datasets as D
from ..eval import metrics as M
from .unet import UNet, fit_ellipse


def _aug(img, msk, rng):
    H, W = img.shape
    ang = rng.uniform(-20, 20); sc = rng.uniform(0.85, 1.15)
    Mx = cv2.getRotationMatrix2D((W / 2 + rng.uniform(-10, 10), H / 2 + rng.uniform(-8, 8)), ang, sc)
    a = cv2.warpAffine(img.astype(np.float32) / 255.0, Mx, (W, H), flags=cv2.INTER_LINEAR)
    m = cv2.warpAffine(msk.astype(np.float32), Mx, (W, H), flags=cv2.INTER_NEAREST)
    if rng.random() < 0.5:
        a, m = a[:, ::-1], m[:, ::-1]
    a = np.clip(a * rng.uniform(0.75, 1.3), 0, 1) ** rng.uniform(0.7, 1.4)
    if rng.random() < 0.4:
        a = a * rng.gamma(8.0, 1 / 8.0, a.shape)
    return np.ascontiguousarray(np.clip(a, 0, 1), dtype=np.float32), np.ascontiguousarray(m, dtype=np.float32)


def soft_dice_loss(logits, target):
    p = torch.sigmoid(logits)
    inter = (p * target).sum((1, 2, 3)); s = p.sum((1, 2, 3)) + target.sum((1, 2, 3))
    return (1 - (2 * inter + 1) / (s + 1)).mean()


def run(epochs=40, bs=16, lr=2e-3, base=16, seed=0, threads=4, out="seg_hc18_unet"):
    torch.set_num_threads(threads); torch.manual_seed(seed); rng = np.random.default_rng(seed)
    arr, df = D.load_processed("hc18", "256x176")
    X, Y = arr["images"], arr["masks"]
    H, W = X.shape[1:]
    tr = np.where(df.split == "train")[0]; va = np.where(df.split == "val")[0]; te = np.where(df.split == "test")[0]
    model = UNet(base)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    steps = epochs * int(np.ceil(len(tr) / bs))
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=steps, pct_start=0.1)
    best, log, t0 = (-1, None), [], time.time()

    def infer(idx):
        model.eval()
        with torch.no_grad():
            P = []
            for i in range(0, len(idx), 32):
                x = torch.from_numpy(X[idx[i:i + 32]].astype(np.float32) / 255.0)[:, None]
                P.append(torch.sigmoid(model(x))[:, 0].numpy())
        return np.concatenate(P)

    for ep in range(epochs):
        model.train(); tl = 0
        perm = rng.permutation(tr)
        for i in range(0, len(perm), bs):
            b = perm[i:i + bs]
            xs, ys = zip(*[_aug(X[j], Y[j], rng) for j in b])
            x = torch.from_numpy(np.stack(xs))[:, None]; y = torch.from_numpy(np.stack(ys))[:, None]
            lg = model(x)
            loss = F.binary_cross_entropy_with_logits(lg, y) + soft_dice_loss(lg, y)
            opt.zero_grad(); loss.backward(); opt.step(); sch.step(); tl += float(loss)
        if ep % 2 == 1 or ep == epochs - 1:
            pv = infer(va)
            dv = float(np.mean([M.dice(pv[k] > 0.5, Y[j]) for k, j in enumerate(va)]))
            log.append({"epoch": ep, "loss": tl / (len(perm) / bs), "val_dice": dv, "elapsed_s": time.time() - t0})
            print(json.dumps(log[-1]), flush=True)
            if dv > best[0]:
                best = (dv, {k: v.clone() for k, v in model.state_dict().items()})
    model.load_state_dict(best[1])
    train_time = time.time() - t0
    # ---- test evaluation ---------------------------------------------------------
    pt = infer(te)
    # MC-dropout uncertainty
    for m in model.modules():
        if isinstance(m, torch.nn.Dropout2d):
            m.train()
    with torch.no_grad():
        mc = []
        for _ in range(8):
            P = []
            for i in range(0, len(te), 32):
                x = torch.from_numpy(X[te[i:i + 32]].astype(np.float32) / 255.0)[:, None]
                P.append(torch.sigmoid(model(x))[:, 0].numpy())
            mc.append(np.concatenate(P))
    model.eval()
    mcs = np.stack(mc).std(0)
    rows = []
    for k, j in enumerate(te):
        r = df.iloc[j]
        sx, sy = r.orig_w / W, r.orig_h / H
        pm = pt[k] > 0.5
        e = fit_ellipse(pm.astype(np.uint8), sx, sy)
        e_gt = fit_ellipse(Y[j], sx, sy)
        hc_pred = e.circumference * r.pixel_mm if e.ok else np.nan
        spacing = r.pixel_mm * (sx + sy) / 2
        rows.append({"filename": r.filename, "dice": M.dice(pm, Y[j]), "iou": M.iou(pm, Y[j]),
                     "hd95_mm": M.hausdorff95(pm, Y[j], spacing), "hc_ref_mm": float(r.hc_mm), "hc_pred_mm": float(hc_pred),
                     "hc_abs_err_mm": float(abs(hc_pred - r.hc_mm)), "hc_gtmask_fit_err_mm": float(abs(e_gt.circumference * r.pixel_mm - r.hc_mm)),
                     "mc_uncertainty": float(mcs[k][pm].mean()) if pm.any() else 1.0})
    import pandas as pd
    rd = pd.DataFrame(rows)
    subj_te = df.subject.iloc[te].to_numpy()
    err = rd.hc_abs_err_mm.to_numpy()
    q = rd.mc_uncertainty.quantile(0.8)
    res = {"run": out, "n_test": int(len(te)), "n_test_subjects": int(df.subject.iloc[te].nunique()), "train_time_s": train_time,
           "best_val_dice": best[0], "test_dice_mean": float(rd.dice.mean()), "test_dice_median": float(rd.dice.median()),
           "test_dice_ci": M.bootstrap_ci(lambda i: float(rd.dice.to_numpy()[i].mean()), len(rd), groups=subj_te),
           "test_iou_mean": float(rd.iou.mean()), "test_hd95_mm_median": float(rd.hd95_mm.median()),
           "hc_abs_err_mm_mean": float(np.nanmean(err)), "hc_abs_err_mm_median": float(np.nanmedian(err)),
           "hc_abs_err_mm_ci": M.bootstrap_ci(lambda i: float(np.nanmean(err[i])), len(err), groups=subj_te),
           "ci_method": "percentile bootstrap resampling subjects (several HC18 subjects contribute multiple images)",
           "hc_abs_err_mm_p90": float(np.nanpercentile(err, 90)),
           "hc_gt_mask_refit_err_mm_mean": float(rd.hc_gtmask_fit_err_mm.mean()),
           "frac_hc_err_gt_5mm": float(np.mean(err > 5)),
           "uncertainty_flag": {"threshold_q80": float(q),
                                "hc_err_mean_flagged": float(rd.hc_abs_err_mm[rd.mc_uncertainty > q].mean()),
                                "hc_err_mean_unflagged": float(rd.hc_abs_err_mm[rd.mc_uncertainty <= q].mean()),
                                "spearman_unc_vs_err": float(rd[["mc_uncertainty", "hc_abs_err_mm"]].corr("spearman").iloc[0, 1])},
           "log": log}
    od = os.path.join(D.ROOT, "results", "seg"); os.makedirs(od, exist_ok=True)
    rd.to_csv(os.path.join(od, "hc18_test_cases.csv"), index=False)
    json.dump(res, open(os.path.join(od, "metrics.json"), "w"), indent=2)
    os.makedirs(os.path.join(D.ROOT, "models"), exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "base": base, "W": W, "H": H, "dataset": "HC18 (CC BY 4.0)", "version": "0.1.0"},
               os.path.join(D.ROOT, "models", f"{out}.pt"))
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--epochs", type=int, default=40)
    a = ap.parse_args()
    r = run(a.epochs)
    print(json.dumps({k: v for k, v in r.items() if k != "log"}, indent=1))


def regroup_cis(metrics_path: str, cases_csv: str) -> dict:
    """Recompute Dice / HC-error CIs with subject-level resampling from the per-case CSV."""
    import pandas as pd
    rd = pd.read_csv(cases_csv)
    subj = rd.filename.str.extract(r"(\d+)_")[0].astype(int).to_numpy()
    m = json.load(open(metrics_path))
    err = rd.hc_abs_err_mm.to_numpy()
    m["test_dice_ci"] = M.bootstrap_ci(lambda i: float(rd.dice.to_numpy()[i].mean()), len(rd), groups=subj)
    m["hc_abs_err_mm_ci"] = M.bootstrap_ci(lambda i: float(np.nanmean(err[i])), len(err), groups=subj)
    m["ci_method"] = "percentile bootstrap resampling subjects (several HC18 subjects contribute multiple images)"
    json.dump(m, open(metrics_path, "w"), indent=2)
    return m
