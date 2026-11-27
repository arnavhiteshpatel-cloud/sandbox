#!/usr/bin/env python3
"""Input-validity gate evaluation (complements classifier-based OOD scores).

Hypothesis: exported ultrasound frames contain an imaging FOV (sector/rectangle) inside a
dark canvas; photographs, screenshots and noise usually do not. The gate rejects a frame when
the FOV estimate is unreliable (FOV area fraction outside 0.15–0.98) or the echo-fill inside
the FOV is implausible. Evaluated on RAW (uncropped) frames from every source.
Note: a tightly-cropped ultrasound export (no border) would be rejected — reported as a limitation.
"""
import glob, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import cv2
import numpy as np
import pandas as pd
from skimage import data as skd

from sonoguide import datasets as D
from sonoguide.pipeline import input_validity

rng = np.random.default_rng(0)
sets = {}
df = pd.read_csv(os.path.join(D.PROC, "fetal_planes_160.csv"))
te = df[df.split == "test"].sample(400, random_state=0)
sets["FETAL_PLANES test (raw exports)"] = [cv2.imread(os.path.join(D.RAW, "fetal_planes", "Images", n + ".png"), 0) for n in te.Image_name]
af = pd.read_csv(os.path.join(D.RAW, "african_planes", "Zenodo_dataset", "African_planes_database.csv"))
sets["African planes (raw)"] = [cv2.imread(os.path.join(D.RAW, "african_planes", "Zenodo_dataset", c, f + ".png"), 0) for c, f in zip(af.Center, af.Filename)]
hc = sorted(glob.glob(os.path.join(D.RAW, "hc18", "training_set", "*_HC.png")))[::4]
sets["HC18 (raw)"] = [cv2.imread(p, 0) for p in hc]
cam = sorted(glob.glob(os.path.join(D.RAW, "camus", "patient*", "*_4CH_ED.nii.gz")))[:200]
if cam:
    import nibabel as nib
    sets["CAMUS cardiac (raw, out-of-scope exam)"] = [np.clip(np.asarray(nib.load(p).dataobj).squeeze().T, 0, 255).astype(np.uint8) for p in cam]
nat = []
for name in ["astronaut", "camera", "coffee", "chelsea", "rocket", "coins", "moon", "page", "text", "horse", "clock", "hubble_deep_field",
             "immunohistochemistry", "brick", "grass", "gravel", "retina", "cell", "colorwheel", "logo"]:
    try:
        im = getattr(skd, name)()
    except Exception:
        continue
    if im.ndim == 3:
        im = cv2.cvtColor(im[..., :3].astype(np.uint8), cv2.COLOR_RGB2GRAY)
    im = (im.astype(float) / max(1, im.max()) * 255).astype(np.uint8)
    for _ in range(10):
        h, w = im.shape; s = int(min(h, w) * rng.uniform(0.5, 1)); y0, x0 = rng.integers(0, h - s + 1), rng.integers(0, w - s + 1)
        nat.append(im[y0:y0 + s, x0:x0 + s])
sets["natural images (far OOD)"] = nat
sets["noise / gradients / blank"] = [np.clip(rng.normal(m, s, (300, 400)), 0, 255).astype(np.uint8) for m, s in zip(rng.uniform(0, 200, 60), rng.uniform(0, 80, 60))] + \
    [np.tile(np.linspace(0, 255, 400), (300, 1)).astype(np.uint8)] * 5 + [np.zeros((300, 400), np.uint8)] * 5
from sonoguide.sim.phantom import Phantom, make_subject
from sonoguide.sim.render import Renderer, ProbeGeometry
from sonoguide.sim.probe import ProbePose
r = Renderer(ProbeGeometry(out_size=256))
sets["simulator frames (synthetic US)"] = [r.render(Phantom(make_subject(6000 + k)), ProbePose(rng.uniform(-30, 30), rng.uniform(-30, 30), rng.uniform(0, 360), rng.uniform(-15, 15), 0)).image for k in range(60)]
res = {}
for k, imgs in sets.items():
    ok = [input_validity(im)["valid"] for im in imgs]
    reasons = {}
    for im in imgs:
        for rr in input_validity(im)["reasons"]:
            reasons[rr] = reasons.get(rr, 0) + 1
    res[k] = {"n": len(imgs), "accepted_rate": float(np.mean(ok)), "rejection_reasons": reasons}
    print(k, res[k], flush=True)
os.makedirs("results/views", exist_ok=True)
json.dump({"description": __doc__, "results": res}, open("results/views/input_validity_gate.json", "w"), indent=1)
