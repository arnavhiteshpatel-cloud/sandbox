#!/usr/bin/env python3
"""Compare abstention rules on RAW inputs: classifier-only, geometry-gate-only, and combinations."""
import glob, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import cv2, numpy as np, pandas as pd
from skimage import data as skd
from sonoguide import datasets as D
from sonoguide.pipeline import input_validity
from sonoguide.views.inference import ViewRecognizer
vr = ViewRecognizer("models/views_mobilenet_v3s.pt", "models/views_mobilenet_v3s.reliability.json")
rng = np.random.default_rng(0)
df = pd.read_csv(os.path.join(D.PROC, "fetal_planes_160.csv")); te = df[df.split == "test"].sample(400, random_state=0)
sets = {"FETAL_PLANES test (raw)": [cv2.imread(os.path.join(D.RAW, "fetal_planes", "Images", n + ".png"), 0) for n in te.Image_name]}
ys = {"FETAL_PLANES test (raw)": te.y_plane.to_numpy()}
af = pd.read_csv(os.path.join(D.RAW, "african_planes", "Zenodo_dataset", "African_planes_database.csv"))
sets["African (raw)"] = [cv2.imread(os.path.join(D.RAW, "african_planes", "Zenodo_dataset", c, f + ".png"), 0) for c, f in zip(af.Center, af.Filename)]
ys["African (raw)"] = af.Plane.map({c: i for i, c in enumerate(D.PLANE_CLASSES)}).to_numpy()
cam = sorted(glob.glob(os.path.join(D.RAW, "camus", "patient*", "*_4CH_ED.nii.gz")))[:200]
if cam:
    import nibabel as nib
    sets["CAMUS cardiac (out-of-scope)"] = [np.clip(np.asarray(nib.load(p).dataobj).squeeze().T, 0, 255).astype(np.uint8) for p in cam]
nat = []
for name in ["astronaut", "camera", "coffee", "chelsea", "rocket", "coins", "moon", "page", "text", "horse", "clock", "hubble_deep_field", "immunohistochemistry", "brick", "grass", "gravel", "retina", "cell", "colorwheel", "logo"]:
    try: im = getattr(skd, name)()
    except Exception: continue
    if im.ndim == 3: im = cv2.cvtColor(im[..., :3].astype(np.uint8), cv2.COLOR_RGB2GRAY)
    im = (im.astype(float) / max(1, im.max()) * 255).astype(np.uint8)
    for _ in range(10):
        h, w = im.shape; s = int(min(h, w) * rng.uniform(0.5, 1)); y0, x0 = rng.integers(0, h - s + 1), rng.integers(0, w - s + 1)
        nat.append(im[y0:y0 + s, x0:x0 + s])
sets["natural images"] = nat
sets["noise/gradients/blank"] = [np.clip(rng.normal(m, s, (300, 400)), 0, 255).astype(np.uint8) for m, s in zip(rng.uniform(0, 200, 60), rng.uniform(0, 80, 60))]
out = {}
for k, imgs in sets.items():
    preds = []
    for i in range(0, len(imgs), 64):
        preds += vr.predict_batch(imgs[i:i + 64])
    gate = np.array([not input_validity(im)["valid"] for im in imgs])
    clf = np.array([p.abstain for p in preds]); conf = np.array([p.top_prob for p in preds])
    rules = {"classifier_only": clf, "gate_only": gate, "gate_or_classifier": gate | clf,
             "classifier_or_(gate_and_conf<0.9)": clf | (gate & (conf < 0.9))}
    e = {"n": len(imgs)}
    for rn, ab in rules.items():
        e[rn] = {"abstain_rate": float(ab.mean())}
        if k in ys:
            pr = np.array([D.PLANE_CLASSES.index(p.top_plane) for p in preds]); y = ys[k]
            e[rn]["acc_accepted"] = float((pr[~ab] == y[~ab]).mean()) if (~ab).any() else None
    out[k] = e
    print(k, {r: round(v["abstain_rate"], 3) for r, v in e.items() if r != "n"}, flush=True)
json.dump(out, open("results/views/abstention_rules_raw_inputs.json", "w"), indent=1)
