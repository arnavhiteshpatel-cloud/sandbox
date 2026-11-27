"""Evaluation metrics with uncertainty.

All headline metrics should be reported with the sample size and a bootstrap 95%
CI. When the unit of independence is the subject (patient), resample subjects
(``groups``) rather than images — images from one patient are correlated.
"""
from __future__ import annotations

from typing import Callable, Dict, Optional, Sequence

import numpy as np
from sklearn.metrics import (balanced_accuracy_score, confusion_matrix, f1_score, precision_recall_fscore_support,
                             roc_auc_score)


def softmax(z: np.ndarray, T: float = 1.0) -> np.ndarray:
    z = np.asarray(z, float) / T
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def expected_calibration_error(probs: np.ndarray, y: np.ndarray, n_bins: int = 15) -> float:
    conf = probs.max(1)
    pred = probs.argmax(1)
    acc = (pred == y).astype(float)
    bins = np.linspace(0, 1, n_bins + 1)
    ece = 0.0
    for lo, hi in zip(bins[:-1], bins[1:]):
        m = (conf > lo) & (conf <= hi)
        if m.any():
            ece += m.mean() * abs(acc[m].mean() - conf[m].mean())
    return float(ece)


def reliability_bins(probs: np.ndarray, y: np.ndarray, n_bins: int = 10):
    conf = probs.max(1); pred = probs.argmax(1); acc = (pred == y).astype(float)
    bins = np.linspace(0, 1, n_bins + 1)
    out = []
    for lo, hi in zip(bins[:-1], bins[1:]):
        m = (conf > lo) & (conf <= hi)
        out.append({"lo": float(lo), "hi": float(hi), "n": int(m.sum()),
                    "acc": float(acc[m].mean()) if m.any() else None, "conf": float(conf[m].mean()) if m.any() else None})
    return out


def brier_score(probs: np.ndarray, y: np.ndarray) -> float:
    oh = np.eye(probs.shape[1])[y]
    return float(np.mean(np.sum((probs - oh) ** 2, axis=1)))


def nll(probs: np.ndarray, y: np.ndarray) -> float:
    return float(-np.mean(np.log(np.clip(probs[np.arange(len(y)), y], 1e-12, 1))))


def macro_auroc(probs: np.ndarray, y: np.ndarray) -> Optional[float]:
    try:
        present = np.unique(y)
        if len(present) < 2:
            return None
        if probs.shape[1] == 2:
            return float(roc_auc_score(y, probs[:, 1]))
        aucs = [roc_auc_score((y == k).astype(int), probs[:, k]) for k in present]
        return float(np.mean(aucs))
    except ValueError:
        return None


def risk_coverage(confidence: np.ndarray, correct: np.ndarray, n_points: int = 50):
    """Selective classification: accept the most-confident fraction c; risk = error rate on accepted."""
    order = np.argsort(-confidence)
    c = np.asarray(correct, float)[order]
    n = len(c)
    cov, risk = [], []
    for k in np.unique(np.linspace(1, n, n_points).astype(int)):
        cov.append(k / n); risk.append(1 - c[:k].mean())
    aurc = float(np.trapezoid(risk, cov)) if len(cov) > 1 else float(risk[0])
    return {"coverage": cov, "risk": risk, "aurc": aurc}


def classification_report(probs: np.ndarray, y: np.ndarray, class_names: Sequence[str]) -> Dict:
    pred = probs.argmax(1)
    labels = list(range(len(class_names)))
    p, r, f, s = precision_recall_fscore_support(y, pred, labels=labels, zero_division=0)
    return {
        "n": int(len(y)),
        "accuracy": float((pred == y).mean()),
        "balanced_accuracy": float(balanced_accuracy_score(y, pred)),
        "macro_f1": float(f1_score(y, pred, labels=labels, average="macro", zero_division=0)),
        "macro_auroc": macro_auroc(probs, y),
        "ece": expected_calibration_error(probs, y),
        "brier": brier_score(probs, y),
        "nll": nll(probs, y),
        "per_class": {class_names[k]: {"precision": float(p[k]), "recall": float(r[k]), "f1": float(f[k]), "support": int(s[k])}
                      for k in labels},
        "confusion": confusion_matrix(y, pred, labels=labels).tolist(),
        "class_names": list(class_names),
    }


def bootstrap_ci(metric: Callable[[np.ndarray], float], n: int, groups: Optional[np.ndarray] = None,
                 n_boot: int = 1000, seed: int = 0, alpha: float = 0.05):
    """Percentile bootstrap. ``metric(idx)`` computes the metric on an index array.
    With ``groups`` the resampling unit is the group (e.g. patient)."""
    rng = np.random.default_rng(seed)
    vals = []
    if groups is None:
        for _ in range(n_boot):
            vals.append(metric(rng.integers(0, n, n)))
    else:
        ug = np.unique(groups)
        members = {g: np.where(groups == g)[0] for g in ug}
        for _ in range(n_boot):
            gs = rng.choice(ug, len(ug), replace=True)
            vals.append(metric(np.concatenate([members[g] for g in gs])))
    vals = np.asarray([v for v in vals if v is not None and np.isfinite(v)])
    return float(np.quantile(vals, alpha / 2)), float(np.quantile(vals, 1 - alpha / 2))


def with_ci(probs, y, groups=None, n_boot=500, seed=0) -> Dict:
    pred = probs.argmax(1)
    ba = lambda i: balanced_accuracy_score(y[i], pred[i]) if len(np.unique(y[i])) > 1 else np.nan
    mf = lambda i: f1_score(y[i], pred[i], average="macro", labels=np.unique(y), zero_division=0)
    ec = lambda i: expected_calibration_error(probs[i], y[i])
    return {"balanced_accuracy_ci": bootstrap_ci(ba, len(y), groups, n_boot, seed),
            "macro_f1_ci": bootstrap_ci(mf, len(y), groups, n_boot, seed),
            "ece_ci": bootstrap_ci(ec, len(y), groups, n_boot, seed)}


# ---- segmentation -------------------------------------------------------------------
def dice(a: np.ndarray, b: np.ndarray) -> float:
    a = a.astype(bool); b = b.astype(bool)
    s = a.sum() + b.sum()
    return float(2 * (a & b).sum() / s) if s else 1.0


def iou(a: np.ndarray, b: np.ndarray) -> float:
    a = a.astype(bool); b = b.astype(bool)
    u = (a | b).sum()
    return float((a & b).sum() / u) if u else 1.0


def hausdorff95(a: np.ndarray, b: np.ndarray, spacing: float = 1.0) -> float:
    from scipy import ndimage as ndi
    a = a.astype(bool); b = b.astype(bool)
    if not a.any() or not b.any():
        return float("inf")
    ea = a ^ ndi.binary_erosion(a); eb = b ^ ndi.binary_erosion(b)
    da = ndi.distance_transform_edt(~eb)[ea]; db = ndi.distance_transform_edt(~ea)[eb]
    return float(np.percentile(np.concatenate([da, db]), 95) * spacing)


# ---- OOD ----------------------------------------------------------------------------
def ood_auroc(score_in: np.ndarray, score_out: np.ndarray) -> float:
    """AUROC for separating OOD (positive) from in-distribution using a score where higher = more OOD."""
    y = np.r_[np.zeros(len(score_in)), np.ones(len(score_out))]
    return float(roc_auc_score(y, np.r_[score_in, score_out]))


def fpr_at_tpr(score_in, score_out, tpr=0.95) -> float:
    thr = np.quantile(score_out, 1 - tpr)
    return float(np.mean(np.asarray(score_in) >= thr))
