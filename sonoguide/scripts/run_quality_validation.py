#!/usr/bin/env python3
"""Phase 6 validation of technical-quality metrics.

A. Controlled degradation of real FETAL_PLANES_DB test images: does each metric move in the
   physically expected direction as severity increases? (Spearman ρ per image over 5 severities.)
   Also: false-flag rate on undegraded images.
B. Simulator: renderer gain sweep → median-level metric monotonicity (ground-truth setting known).
C. CAMUS (if downloaded): association of each metric with expert per-view image quality
   (Good/Medium/Poor), and a cross-validated logistic model combining metrics (patient-level CV).
   Also: fetal view model applied to cardiac images (out-of-scope exam) — abstention rate.
"""
import glob, json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score

from sonoguide import datasets as D
from sonoguide.preprocess.augment import DEGRADATIONS
from sonoguide.preprocess.fov import estimate_fov
from sonoguide.quality.technical import technical_quality

OUT = "results/quality"; os.makedirs(OUT, exist_ok=True)
arr, df = D.load_processed("fetal_planes", "160")
te = np.where(df.split == "test")[0]
rng = np.random.default_rng(0)
sub = rng.choice(te, 300, replace=False)
EXPECT = {("noise", "noise"): +1, ("gain_low", "median_level"): -1, ("gain_low", "echo_fill"): -1,
          ("gain_high", "median_level"): +1, ("gain_high", "saturation"): +1, ("blur", "sharpness"): -1,
          ("blur", "noise"): -1, ("shadow", "shadow_fraction"): +1, ("contact_loss", "echo_fill"): -1,
          ("contact_loss", "penetration"): -1}
FLAG = {"noise": "high_noise", "median_level": None, "echo_fill": "low_signal_fill", "saturation": "possible_overgain_or_saturation",
        "sharpness": "low_sharpness", "shadow_fraction": "potential_shadowing", "penetration": "limited_penetration"}
sev = [0.0, 0.25, 0.5, 0.75, 1.0]
mono = {}
for (dn, metric), sign in EXPECT.items():
    rhos, correct, flags_max = [], [], []
    for i in sub:
        im = arr["images"][i]
        fov = estimate_fov(im).mask
        vals = []
        for s in sev:
            t = technical_quality(DEGRADATIONS[dn](im, s, np.random.default_rng(int(i))), fov)
            vals.append(getattr(t, metric))
            if s == 1.0 and FLAG.get(metric):
                flags_max.append(FLAG[metric] in t.flags)
        r = spearmanr(sev, vals).statistic
        r = 0.0 if np.isnan(r) else r
        rhos.append(r); correct.append(np.sign(r) == sign)
    mono[f"{dn} → {metric}"] = {"expected": "increase" if sign > 0 else "decrease", "spearman_mean": float(np.mean(rhos)),
                                "frac_images_correct_direction": float(np.mean(correct)),
                                "flag_rate_at_max": float(np.mean(flags_max)) if flags_max else None, "n_images": len(sub)}
    print(dn, metric, mono[f"{dn} → {metric}"], flush=True)
clean_flags = {}
for i in sub:
    t = technical_quality(arr["images"][i], estimate_fov(arr["images"][i]).mask)
    for f in t.flags:
        clean_flags[f] = clean_flags.get(f, 0) + 1
res = {"monotonicity": mono, "flags_on_undegraded_test_images": {k: v / len(sub) for k, v in clean_flags.items()},
       "note": "Undegraded flag rates are not 'false' per se — clinical images can be genuinely suboptimal — but high rates indicate thresholds need calibration."}

# B. simulator gain sweep
from sonoguide.sim.phantom import Phantom, make_subject
from sonoguide.sim.render import Renderer, ImagingSettings, ProbeGeometry
from sonoguide.sim.env import plane_errors
from sonoguide.sim.probe import ProbePose, target_poses
gains = [-12, -6, 0, 6, 12]
rhos = []
for k in range(20):
    ph = Phantom(make_subject(3000 + k)); _, _, n, p = plane_errors(ph, ProbePose()); pose = target_poses(n, p)[0]
    v = [technical_quality(Renderer(ProbeGeometry(), ImagingSettings(gain_db=g)).render(ph, pose).image).median_level for g in gains]
    rhos.append(spearmanr(gains, v).statistic)
res["simulator_gain_sweep"] = {"gains_db": gains, "spearman_median_level_mean": float(np.nanmean(rhos)), "n_subjects": 20}

# C. CAMUS
camus = sorted(glob.glob("data/raw/camus/patient*/Info_4CH.cfg"))
if camus:
    import nibabel as nib
    from sonoguide.views.inference import ViewRecognizer
    vr = ViewRecognizer("models/views_mobilenet_v3s.pt", "models/views_mobilenet_v3s.reliability.json")
    rows = []
    for cfg in camus:
        pdir = os.path.dirname(cfg); pid = os.path.basename(pdir)
        for view in ("2CH", "4CH"):
            c = os.path.join(pdir, f"Info_{view}.cfg"); f = os.path.join(pdir, f"{pid}_{view}_ED.nii.gz")
            if not (os.path.exists(c) and os.path.exists(f)):
                continue
            info = dict(re.findall(r"(\w+):\s*(\S+)", open(c).read()))
            im = np.asarray(nib.load(f).dataobj).squeeze().T.astype(np.float32)
            im = np.clip(im, 0, 255).astype(np.uint8)
            t = technical_quality(im, estimate_fov(im).mask)
            rows.append({"patient": pid, "view": view, "quality": info.get("ImageQuality"), **{k: v for k, v in t.to_dict().items() if k not in ("flags", "motion")}, "img": im})
    q = {"Poor": 0, "Medium": 1, "Good": 2}
    rows = [r for r in rows if r["quality"] in q]
    y = np.array([q[r["quality"]] for r in rows]); groups = np.array([r["patient"] for r in rows])
    metrics = ["echo_fill", "median_level", "saturation", "contrast", "sharpness", "noise", "penetration", "shadow_fraction"]
    assoc = {}
    for m in metrics:
        x = np.array([r[m] for r in rows])
        gp = (y == 2) | (y == 0)
        assoc[m] = {"spearman_with_quality": float(spearmanr(x, y).statistic), "auroc_good_vs_poor": float(roc_auc_score(y[gp] == 2, x[gp]))}
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import GroupKFold
    from sklearn.preprocessing import StandardScaler
    from sklearn.pipeline import make_pipeline
    Xm = np.array([[r[m] for m in metrics] for r in rows]); yb = (y >= 1).astype(int)  # acceptable (Good/Medium) vs Poor
    pr = np.zeros(len(yb))
    for trn, tst in GroupKFold(5).split(Xm, yb, groups):
        clf = make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=1000)).fit(Xm[trn], yb[trn])
        pr[tst] = clf.predict_proba(Xm[tst])[:, 1]
    full = make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=1000)).fit(Xm, yb)
    # fetal view model on cardiac images (out-of-scope exam)
    preds = vr.predict_batch([r["img"] for r in rows[:400]])
    res["camus"] = {"licence": "CC BY-NC-SA 4.0 — non-commercial research use only (Leclerc et al., IEEE TMI 2019)",
                    "n_images": len(rows), "n_patients": int(len(set(groups))), "quality_counts": {k: int((y == v).sum()) for k, v in q.items()},
                    "per_metric": assoc,
                    "combined_logistic_acceptable_vs_poor": {"cv_auroc_patient_grouped_5fold": float(roc_auc_score(yb, pr)),
                                                            "weights_standardised": dict(zip(metrics, full[-1].coef_[0].round(3).tolist())),
                                                            "note": "Learned weighting for an aggregate score; one device (GE Vivid E95), cardiac; does not transfer automatically to other exams/devices."},
                    "fetal_model_on_cardiac": {"n": len(preds), "abstain_rate": float(np.mean([p.abstain for p in preds])),
                                              "ood_flag_rate_mahalanobis": float(np.mean([p.ood_flags["mahalanobis"] for p in preds])),
                                              "top_predictions": {k: int(v) for k, v in zip(*np.unique([p.top_plane for p in preds], return_counts=True))}}}
    res["camus"]["summary"] = {"n": len(rows), "best_single_metric_auroc_good_vs_poor": max((v["auroc_good_vs_poor"], k) for k, v in assoc.items()),
                               "combined_cv_auroc": res["camus"]["combined_logistic_acceptable_vs_poor"]["cv_auroc_patient_grouped_5fold"]}
    json.dump(res["camus"], open(f"{OUT}/camus_quality_association.json", "w"), indent=2, default=float)
    print(json.dumps(res["camus"], indent=1, default=float))
json.dump(res, open(f"{OUT}/degradation_validation.json", "w"), indent=2, default=float)
print("done")
