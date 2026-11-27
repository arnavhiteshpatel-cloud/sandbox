#!/usr/bin/env python3
"""Phase 9: inference optimisation and real-time replay measurements on THIS machine.

1. Export the view model to ONNX FP32 and static INT8; measure single-frame latency per
   backend and the accuracy change on 1,000 test images.
2. Replay at 15/30 fps through the full AnalysisEngine (technical + view + seg + quality +
   guidance) and report end-to-end latency, throughput, drops, memory and CPU.
"""
import json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
import torch

from sonoguide import datasets as D
from sonoguide.core.types import Frame, MetaField
from sonoguide.eval import metrics as M
from sonoguide.pipeline import AnalysisEngine
from sonoguide.preprocess.augment import to_input
from sonoguide.realtime.export import export_onnx, quantize_int8
from sonoguide.realtime.pipeline import hardware_info, run_realtime
from sonoguide.views.inference import ViewRecognizer

RUN = sys.argv[1] if len(sys.argv) > 1 else "views_mobilenet_v3s"
ck = f"models/{RUN}.pt"
torch.set_num_threads(4)
arr, df = D.load_processed("fetal_planes", "160")
X = arr["images"]; y = df.y_plane.to_numpy()
te = np.where(df.split == "test")[0][:1000]; va = np.where(df.split == "val")[0]
res = {"hardware": hardware_info(), "model": RUN,
       "note": "Measured in a Linux cloud container (x86-64 CPU, no GPU/NPU). NOT measured on Apple Silicon or mobile devices."}
onnx = export_onnx(ck)
calib = np.stack([to_input(X[i], 128) for i in np.random.default_rng(0).choice(va, 200, replace=False)])
int8 = quantize_int8(onnx, calib)
res["model_sizes_mb"] = {"pytorch_ckpt": os.path.getsize(ck) / 1e6, "onnx_fp32": os.path.getsize(onnx) / 1e6, "onnx_int8": os.path.getsize(int8) / 1e6}
import onnxruntime as ort
xt = np.stack([to_input(X[i], 128) for i in te])
backends = {}
vr = ViewRecognizer(ck)
def bench(fn, n=200):
    one = xt[:1]
    for _ in range(10): fn(one)
    ts = []
    for i in range(n):
        t = time.perf_counter(); fn(xt[i % len(xt)][None]); ts.append((time.perf_counter() - t) * 1000)
    return {"p50_ms": float(np.percentile(ts, 50)), "p95_ms": float(np.percentile(ts, 95))}
for name, path in (("onnx_fp32", onnx), ("onnx_int8", int8)):
    so = ort.SessionOptions(); so.intra_op_num_threads = 4
    sess = ort.InferenceSession(path, so, providers=["CPUExecutionProvider"])
    f = lambda x, s=sess: s.run(None, {"image": x[:, None].astype(np.float32)})
    lat = bench(f)
    logits = np.concatenate([f(xt[i:i + 100])[0] for i in range(0, len(xt), 100)])
    P = M.softmax(logits, vr.T)
    backends[name] = {**lat, "balanced_accuracy_1000": float(M.balanced_accuracy_score(y[te], P.argmax(1))),
                      "agreement_with_torch": None, "_pred": P.argmax(1)}
lat = bench(lambda x: vr.raw(x))
pt = np.concatenate([vr.raw(xt[i:i + 100])["plane"] for i in range(0, len(xt), 100)])
backends["pytorch_fp32"] = {**lat, "balanced_accuracy_1000": float(M.balanced_accuracy_score(y[te], pt.argmax(1)))}
for k in ("onnx_fp32", "onnx_int8"):
    backends[k]["agreement_with_torch"] = float(np.mean(backends[k].pop("_pred") == pt.argmax(1)))
res["single_frame_inference"] = backends
print(json.dumps(backends, indent=1), flush=True)

# full pipeline replay (real test images presented as an image sequence — NOT a real video)
frames = [Frame(i, MetaField.estimated(i / 30, "replay"), X[te[i]]) for i in range(120)]
for backend in ("torch", "onnx"):
    eng = AnalysisEngine(backend=backend)
    for fps in (15, 30):
        eng.reset()
        rep = run_realtime(frames, lambda f: eng.process(f), fps, duration_s=20)
        res[f"replay_{backend}_{fps}fps"] = rep.to_dict()
        print(backend, fps, {k: v for k, v in rep.to_dict().items() if k not in ("hardware",)}, flush=True)
os.makedirs("results/realtime", exist_ok=True)
json.dump(res, open("results/realtime/benchmark.json", "w"), indent=1, default=float)
