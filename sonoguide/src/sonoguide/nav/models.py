"""Simulator perception network (multi-task) and its training loop.

Heads: pose correction (5-D, in step units) with heteroscedastic log-variance,
adequacy logit, closeness score, oracle-action logits (11 = 10 moves + stop).
Trained ONLY on synthetic images from training subjects. Its outputs are
meaningless on real ultrasound (domain gap) — enforced in the UI by mode.
"""
from __future__ import annotations

import json
import os
import time
from typing import Dict, List

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from .data import STEP_VEC


class SimNet(nn.Module):
    def __init__(self, w: int = 24):
        super().__init__()
        def blk(i, o):
            return nn.Sequential(nn.Conv2d(i, o, 3, padding=1, bias=False), nn.BatchNorm2d(o), nn.ReLU(inplace=True),
                                 nn.Conv2d(o, o, 3, padding=1, bias=False), nn.BatchNorm2d(o), nn.ReLU(inplace=True), nn.MaxPool2d(2))
        self.f = nn.Sequential(blk(1, w), blk(w, 2 * w), blk(2 * w, 4 * w), blk(4 * w, 4 * w), blk(4 * w, 4 * w),
                               nn.AdaptiveAvgPool2d(1), nn.Flatten())
        d = 4 * w
        self.trunk = nn.Sequential(nn.Linear(d, 128), nn.ReLU(inplace=True), nn.Dropout(0.1))
        self.corr = nn.Linear(128, 5); self.logvar = nn.Linear(128, 5)
        self.adeq = nn.Linear(128, 1); self.close = nn.Linear(128, 1); self.act = nn.Linear(128, 11)

    def forward(self, x):
        f = self.f(x); h = self.trunk(f)
        return {"corr": self.corr(h), "logvar": self.logvar(h).clamp(-6, 6), "adeq": self.adeq(h)[:, 0],
                "close": torch.sigmoid(self.close(h)[:, 0]), "act": self.act(h), "feat": f}


def _aug(x: np.ndarray, rng) -> np.ndarray:
    a = x.astype(np.float32) / 255.0
    a = np.clip(a * rng.uniform(0.8, 1.25), 0, 1) ** rng.uniform(0.8, 1.25)
    return a


def train_ensemble(data_path: str, out_dir: str, n_members: int = 3, epochs: int = 12, bs: int = 128, threads: int = 4, members=None) -> Dict:
    torch.set_num_threads(threads)
    d = np.load(data_path)
    X = d["img"]; C = d["corr"] / STEP_VEC; A = d["adequate"].astype(np.float32); Q = d["close"].astype(np.float32); Y = d["action"]
    subj = d["subject"]; us = np.unique(subj)
    val_s = set(us[: max(1, len(us) // 8)])
    va = np.where(np.isin(subj, list(val_s)))[0]; tr = np.where(~np.isin(subj, list(val_s)))[0]
    os.makedirs(out_dir, exist_ok=True)
    rp = os.path.join(out_dir, "simnet_training.json")
    report = {"n_train": int(len(tr)), "n_val": int(len(va)), "val_subjects": sorted(int(s) for s in val_s), "members": []}
    if members is not None and os.path.exists(rp):   # resume: keep already-trained members' records
        report["members"] = [x for x in json.load(open(rp))["members"] if x["member"] not in members]
    for m in (members if members is not None else range(n_members)):
        torch.manual_seed(m); rng = np.random.default_rng(m)
        net = SimNet()
        opt = torch.optim.AdamW(net.parameters(), lr=2e-3, weight_decay=1e-4)
        sch = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=epochs * int(np.ceil(len(tr) / bs)))
        t0 = time.time()
        for ep in range(epochs):
            net.train()
            perm = rng.permutation(tr)
            for i in range(0, len(perm), bs):
                b = perm[i:i + bs]
                x = torch.from_numpy(np.stack([_aug(X[j], rng) for j in b]))[:, None]
                o = net(x)
                c = torch.from_numpy(C[b]).float()
                c_cl = c.clamp(-15, 15)
                nll = 0.5 * (torch.exp(-o["logvar"]) * (o["corr"] - c_cl) ** 2 + o["logvar"]).mean()
                loss = nll + F.binary_cross_entropy_with_logits(o["adeq"], torch.from_numpy(A[b])) \
                    + F.mse_loss(o["close"], torch.from_numpy(Q[b])) * 5 + F.cross_entropy(o["act"], torch.from_numpy(Y[b]).long())
                opt.zero_grad(); loss.backward(); opt.step(); sch.step()
        ev = evaluate_net(net, X[va], C[va], A[va], Y[va])
        ev.update({"member": m, "train_time_s": time.time() - t0, "epochs": epochs})
        print(json.dumps(ev), flush=True)
        torch.save(net.state_dict(), os.path.join(out_dir, f"simnet_{m}.pt"))
        report["members"].append(ev) if ev not in report["members"] else None
        json.dump(report, open(rp, "w"), indent=2)   # written after every member (survives interruption)
    return report


@torch.no_grad()
def run_nets(nets: List[SimNet], imgs: np.ndarray) -> Dict[str, np.ndarray]:
    x = torch.from_numpy(imgs.astype(np.float32) / 255.0)
    if x.ndim == 3:
        x = x[:, None]
    outs = []
    for n in nets:
        n.eval(); outs.append({k: v.numpy() for k, v in n(x).items()})
    corr = np.stack([o["corr"] for o in outs])
    return {"corr_mean": corr.mean(0), "corr_epistemic_std": corr.std(0),
            "corr_aleatoric_std": np.sqrt(np.exp(np.stack([o["logvar"] for o in outs])).mean(0)),
            "p_adequate": (1 / (1 + np.exp(-np.stack([o["adeq"] for o in outs])))).mean(0),
            "close": np.stack([o["close"] for o in outs]).mean(0),
            "act_probs": np.stack([np.exp(o["act"] - o["act"].max(1, keepdims=True)) /
                                   np.exp(o["act"] - o["act"].max(1, keepdims=True)).sum(1, keepdims=True) for o in outs]).mean(0),
            "feat": outs[0]["feat"]}


def evaluate_net(net, X, C, A, Y) -> Dict:
    o = run_nets([net], X)
    err = np.abs(o["corr_mean"] - np.clip(C, -15, 15))
    sign_ok = np.sign(o["corr_mean"]) == np.sign(C)
    big = np.abs(C) >= 1
    from sklearn.metrics import roc_auc_score
    return {"corr_mae_steps": err.mean(0).tolist(), "sign_acc_when_|c|>=1step": [float(sign_ok[big[:, k], k].mean()) for k in range(5)],
            "adequacy_auroc": float(roc_auc_score(A, o["p_adequate"])) if 0 < A.mean() < 1 else None,
            "action_acc": float((o["act_probs"].argmax(1) == Y).mean())}


def load_ensemble(model_dir: str, n: int = 3) -> List[SimNet]:
    nets = []
    for m in range(n):
        p = os.path.join(model_dir, f"simnet_{m}.pt")
        if os.path.exists(p):
            net = SimNet(); net.load_state_dict(torch.load(p, map_location="cpu")); net.eval(); nets.append(net)
    return nets
