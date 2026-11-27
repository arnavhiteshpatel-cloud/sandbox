"""View-recognition inference with calibration, OOD scoring and abstention.

Backends: PyTorch (default) or ONNX Runtime (``backend='onnx'``) from the same
checkpoint (see sonoguide.realtime.export).
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, asdict, field
from typing import Dict, List, Optional

import numpy as np
import torch

from ..eval.metrics import softmax
from ..preprocess.augment import to_input
from ..preprocess.fov import crop_resize, estimate_fov
from .models import build_model


@dataclass
class ViewPrediction:
    plane_probs: Dict[str, float]
    top_plane: str
    top_prob: float
    brain_probs: Dict[str, float]          # meaningful only if the image is a brain view
    ood_scores: Dict[str, float]
    ood_flags: Dict[str, bool]
    abstain: bool
    abstain_reasons: List[str] = field(default_factory=list)
    model_version: str = ""

    def to_dict(self):
        return asdict(self)


class ViewRecognizer:
    def __init__(self, ckpt_path: str, reliability_path: Optional[str] = None, backend: str = "torch",
                 min_confidence: float = 0.6):
        ck = torch.load(ckpt_path, map_location="cpu", weights_only=False)
        self.ck = ck
        self.size = ck["input_size"]
        self.T, self.Tb = ck["temperature_plane"], ck["temperature_brain"]
        self.classes, self.brain_classes = ck["plane_classes"], ck["brain_classes"]
        self.mu, self.prec = ck["maha_means"], ck["maha_prec"]
        self.name = os.path.splitext(os.path.basename(ckpt_path))[0]
        self.version = f"{self.name}@{ck.get('version', '0')}"
        self.min_confidence = min_confidence
        self.backend = backend
        self.thresholds = {"energy": np.inf, "mahalanobis": np.inf}
        self.ood_calibrated = False
        if reliability_path and os.path.exists(reliability_path):
            self.ood_calibrated = True
            rel = json.load(open(reliability_path))
            self.thresholds.update(rel.get("thresholds", {}))
            self.min_confidence = rel.get("min_confidence", min_confidence)
        if backend == "onnx":
            import onnxruntime as ort
            onnx_path = ckpt_path.replace(".pt", ".onnx")
            so = ort.SessionOptions(); so.intra_op_num_threads = 4
            self.sess = ort.InferenceSession(onnx_path, so, providers=["CPUExecutionProvider"])
        else:
            self.model = build_model(ck["arch"], pretrained=False)
            self.model.load_state_dict(ck["state_dict"])
            self.model.eval()

    def prepare(self, img: np.ndarray, already_cropped: bool = False) -> np.ndarray:
        if not already_cropped:
            fov = estimate_fov(img)
            img = crop_resize(np.where(fov.mask, img, 0).astype(np.uint8), 160, fov)
        return to_input(img, self.size)

    def raw(self, x: np.ndarray) -> Dict[str, np.ndarray]:
        """x: float32 (N, S, S) in [0,1]."""
        if self.backend == "onnx":
            o = self.sess.run(None, {"image": x[:, None].astype(np.float32)})
            return {"plane": o[0], "brain": o[1], "feat": o[2]}
        with torch.no_grad():
            o = self.model(torch.from_numpy(x[:, None].astype(np.float32)))
        return {k: v.numpy() for k, v in o.items()}

    def scores(self, out: Dict[str, np.ndarray]) -> Dict[str, np.ndarray]:
        lg = out["plane"] / self.T
        energy = -np.log(np.sum(np.exp(lg - lg.max(1, keepdims=True)), 1)) - lg.max(1)
        d = out["feat"][:, None, :] - self.mu[None]
        maha = np.einsum("nkd,de,nke->nk", d, self.prec, d).min(1)
        return {"energy": energy, "mahalanobis": maha}

    def predict(self, img: np.ndarray, already_cropped: bool = False) -> ViewPrediction:
        return self.predict_batch([img], already_cropped)[0]

    def predict_batch(self, imgs: List[np.ndarray], already_cropped: bool = False) -> List[ViewPrediction]:
        x = np.stack([self.prepare(i, already_cropped) for i in imgs])
        out = self.raw(x)
        P = softmax(out["plane"], self.T); Pb = softmax(out["brain"], self.Tb)
        sc = self.scores(out)
        res = []
        for k in range(len(imgs)):
            flags = {n: bool(sc[n][k] > self.thresholds[n]) for n in sc}
            reasons = []
            if not self.ood_calibrated:
                reasons.append("OOD thresholds not calibrated (reliability file missing) — cannot screen unsupported input")
            if flags["mahalanobis"]:
                reasons.append("input differs from training distribution (Mahalanobis OOD)")
            if flags["energy"]:
                reasons.append("low evidence for any known view (energy OOD)")
            top = int(P[k].argmax())
            if P[k, top] < self.min_confidence:
                reasons.append(f"calibrated confidence {P[k, top]:.2f} below {self.min_confidence:.2f}")
            res.append(ViewPrediction({c: float(P[k, i]) for i, c in enumerate(self.classes)}, self.classes[top],
                                      float(P[k, top]), {c: float(Pb[k, i]) for i, c in enumerate(self.brain_classes)},
                                      {n: float(sc[n][k]) for n in sc}, flags, bool(reasons), reasons, self.version))
        return res
