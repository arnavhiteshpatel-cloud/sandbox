#!/usr/bin/env python3
"""View-recognition extras (Phase 4/11): handcrafted baseline, reliability calibration,
OOD evaluation, abstention under degradation, failure-case export.

Usage: python scripts/run_view_extras.py --run views_mobilenet_v3s [--baseline]
"""
import argparse, json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import cv2
import numpy as np

from sonoguide import datasets as D
from sonoguide.eval import metrics as M
from sonoguide.preprocess.augment import DEGRADATIONS
from sonoguide.views.inference import ViewRecognizer

ap = argparse.ArgumentParser(); ap.add_argument("--run", default="views_mobilenet_v3s"); ap.add_argument("--baseline", action="store_true")
a = ap.parse_args()
OUT = f"results/views/{a.run}"; os.makedirs(OUT, exist_ok=True)
arr, df = D.load_processed("fetal_planes", "160")
X = arr["images"]; y = df.y_plane.to_numpy()
va = np.where(df.split == "val")[0]; te = np.where(df.split == "test")[0]; tr = np.where(df.split == "train")[0]
res = {}

# ---- 1. handcrafted baseline ---------------------------------------------------------
if a.baseline:
    from skimage.feature import hog, local_binary_pattern, graycomatrix, graycoprops
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler
    from sklearn.pipeline import make_pipeline
    def feats(im):
        s = cv2.resize(im, (64, 64), interpolation=cv2.INTER_AREA)
        h = np.histogram(s, 16, (0, 256))[0] / s.size
        lbp = local_binary_pattern(s, 8, 1, "uniform"); hl = np.histogram(lbp, 10, (0, 10))[0] / s.size
        g = graycomatrix((s // 32).astype(np.uint8), [1, 3], [0, np.pi / 2], 8, symmetric=True, normed=True)
        gl = np.concatenate([graycoprops(g, p).ravel() for p in ("contrast", "homogeneity", "energy", "correlation")])
        ho = hog(s, 9, (8, 8), (2, 2))
        return np.concatenate([h, hl, gl, ho])
    t0 = time.time()
    F = np.stack([feats(X[i]) for i in range(len(X))])
    clf = make_pipeline(StandardScaler(), LogisticRegression(C=0.05, max_iter=3000, class_weight="balanced"))
    clf.fit(F[tr], y[tr])
    P = clf.predict_proba(F[te])
    r = M.classification_report(P, y[te], D.PLANE_CLASSES); r.update(M.with_ci(P, y[te], df.Patient_num.to_numpy()[te], 300))
    r["train_time_s"] = time.time() - t0; r["features"] = "intensity hist(16)+LBP(10)+GLCM(16)+HOG(64px) → logistic regression"
    os.makedirs("results/views/baseline_handcrafted", exist_ok=True)
    json.dump({"test_plane": r}, open("results/views/baseline_handcrafted/metrics.json", "w"), indent=2)
    print("baseline balanced acc", r["balanced_accuracy"], r["balanced_accuracy_ci"], flush=True)

# ---- 2. reliability calibration on validation set -----------------------------------
vr = ViewRecognizer(f"models/{a.run}.pt")
def raw(imgs):
    outs = []
    for i in range(0, len(imgs), 256):
        x = np.stack([vr.prepare(im, already_cropped=True) for im in imgs[i:i + 256]])
        outs.append(vr.raw(x))
    return {k: np.concatenate([o[k] for o in outs]) for k in outs[0]}
ov = raw(X[va]); sv = vr.scores(ov)
thr = {k: float(np.quantile(sv[k], 0.95)) for k in sv}
rel = {"thresholds": thr, "min_confidence": 0.6, "calibrated_on": "validation split (patient-level), 95th percentile of in-distribution scores",
       "run": a.run}
json.dump(rel, open(f"models/{a.run}.reliability.json", "w"), indent=2)
vr = ViewRecognizer(f"models/{a.run}.pt", f"models/{a.run}.reliability.json")
res["reliability_thresholds"] = thr

# ---- 3. OOD evaluation ---------------------------------------------------------------
from skimage import data as skd
rng = np.random.default_rng(0)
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
        h, w = im.shape; s = int(min(h, w) * rng.uniform(0.5, 1))
        y0, x0 = rng.integers(0, h - s + 1), rng.integers(0, w - s + 1)
        nat.append(cv2.resize(im[y0:y0 + s, x0:x0 + s], (160, 160)))
from sonoguide.sim.phantom import Phantom, make_subject
from sonoguide.sim.render import Renderer, ProbeGeometry
from sonoguide.sim.probe import ProbePose
from sonoguide.preprocess.fov import estimate_fov, crop_resize
rend = Renderer(ProbeGeometry(out_size=160))
sim = []
for k in range(150):
    ph = Phantom(make_subject(5000 + k))
    im = rend.render(ph, ProbePose(rng.uniform(-30, 30), rng.uniform(-30, 30), rng.uniform(0, 360), rng.uniform(-20, 20), rng.uniform(-15, 15))).image
    f = estimate_fov(im); sim.append(crop_resize(np.where(f.mask, im, 0).astype(np.uint8), 160, f))
synth = [np.clip(rng.normal(m, s, (160, 160)), 0, 255).astype(np.uint8) for m, s in zip(rng.uniform(0, 200, 60), rng.uniform(0, 80, 60))]
synth += [np.tile(np.linspace(0, 255, 160), (160, 1)).astype(np.uint8)] * 5
hc_arr, hc_df = D.load_processed("hc18", "256x176")
hc = [crop_resize(im, 160) for im in hc_arr["images"][::4]]
af_arr, af_df = D.load_processed("african_planes", "160")
ood_sets = {"far_natural_images": nat, "synthetic_simulator_images": sim, "noise_and_gradients": synth}
shift_sets = {"hc18_external_brain": hc, "african_external": list(af_arr["images"])}
st = vr.scores(raw(X[te]))
ood = {"in_distribution_test_flag_rate": {k: float(np.mean(st[k] > thr[k])) for k in st}}
for name, imgs in {**ood_sets, **shift_sets}.items():
    o = raw(np.stack(imgs)); s = vr.scores(o)
    P = M.softmax(o["plane"], vr.T)
    ent = {"n": len(imgs)}
    for k in s:
        ent[k + "_auroc_vs_test"] = M.ood_auroc(st[k], s[k])
        ent[k + "_flag_rate"] = float(np.mean(s[k] > thr[k]))
    msp_in = 1 - M.softmax(raw(X[te[:2000]])["plane"], vr.T).max(1)
    ent["msp_auroc_vs_test"] = M.ood_auroc(msp_in, 1 - P.max(1))
    ent["any_flag_or_lowconf_rate"] = float(np.mean((s["energy"] > thr["energy"]) | (s["mahalanobis"] > thr["mahalanobis"]) | (P.max(1) < 0.6)))
    ent["predicted_class_distribution"] = {D.PLANE_CLASSES[c]: int(n) for c, n in zip(*np.unique(P.argmax(1), return_counts=True))}
    if name == "hc18_external_brain":
        ent["predicted_brain_rate"] = float(np.mean(P.argmax(1) == 1))
    if name == "african_external":
        ya = af_df.y_plane.to_numpy(); pr = P[:, :4].argmax(1)
        flag = (s["mahalanobis"] > thr["mahalanobis"]) | (P.max(1) < 0.6)
        ent["acc_4way_unflagged"] = float(np.mean(pr[~flag] == ya[~flag])) if (~flag).any() else None
        ent["acc_4way_flagged"] = float(np.mean(pr[flag] == ya[flag])) if flag.any() else None
        ent["n_flagged"] = int(flag.sum())
    ood[name] = ent
    print(name, {k: v for k, v in ent.items() if "auroc" in k or "rate" in k}, flush=True)
res["ood"] = ood

# ---- 4. abstention under controlled degradation --------------------------------------
sub = rng.choice(te, 600, replace=False)
deg = {}
for dn, fn in DEGRADATIONS.items():
    deg[dn] = []
    for sev in (0.0, 0.25, 0.5, 0.75, 1.0):
        imgs = np.stack([fn(X[i], sev, np.random.default_rng(int(i))) for i in sub])
        o = raw(imgs); s = vr.scores(o); P = M.softmax(o["plane"], vr.T)
        abst = (s["energy"] > thr["energy"]) | (s["mahalanobis"] > thr["mahalanobis"]) | (P.max(1) < 0.6)
        corr = P.argmax(1) == y[sub]
        deg[dn].append({"severity": sev, "balanced_accuracy": float(M.balanced_accuracy_score(y[sub], P.argmax(1))),
                        "accuracy": float(corr.mean()), "abstain_rate": float(abst.mean()),
                        "accuracy_on_accepted": float(corr[~abst].mean()) if (~abst).any() else None,
                        "accuracy_on_abstained": float(corr[abst].mean()) if abst.any() else None})
    print(dn, [(d["severity"], round(d["accuracy"], 3), round(d["abstain_rate"], 3)) for d in deg[dn]], flush=True)
res["degradation"] = deg

# ---- 5. failure cases (highest-confidence errors + abstained) ------------------------
o = raw(X[te]); P = M.softmax(o["plane"], vr.T)
pred = P.argmax(1); wrong = np.where(pred != y[te])[0]
order = wrong[np.argsort(-P[wrong].max(1))]
fdir = "results/failures"; os.makedirs(fdir, exist_ok=True)
cases = []
for j in order[:48]:
    i = te[j]
    fn = f"fail_{df.Image_name.iloc[i]}.png"
    cv2.imwrite(os.path.join(fdir, fn), X[i])
    cases.append({"file": fn, "image_name": df.Image_name.iloc[i], "true": D.PLANE_CLASSES[y[i]], "pred": D.PLANE_CLASSES[pred[j]],
                  "confidence": float(P[j].max()), "machine": df.US_Machine.iloc[i], "operator": df.Operator.iloc[i],
                  "brain_plane": df.Brain_plane.iloc[i]})
json.dump({"run": a.run, "n_errors": int(len(wrong)), "n_test": int(len(te)),
           "error_pairs": {f"{t}->{p}": int(n) for (t, p), n in zip(*np.unique(np.stack([[D.PLANE_CLASSES[k] for k in y[te][wrong]],
                                                                                           [D.PLANE_CLASSES[k] for k in pred[wrong]]], 1), axis=0, return_counts=True))},
           "highest_confidence_errors": cases}, open(os.path.join(fdir, "view_failures.json"), "w"), indent=1)
json.dump(res, open(f"{OUT}/reliability_ood_robustness.json", "w"), indent=1, default=float)
print("done")
