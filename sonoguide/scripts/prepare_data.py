#!/usr/bin/env python3
"""Build processed caches from the raw CC BY 4.0 datasets (run scripts/download_data.sh first)."""
import argparse, json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from sonoguide import datasets as D
from sonoguide.eval.splits import check_group_leakage
import pandas as pd

ap = argparse.ArgumentParser(); ap.add_argument("--only", nargs="*", default=["fetal_planes", "african", "hc18"])
a = ap.parse_args()
log = {}
t = time.time()
if "fetal_planes" in a.only:
    D.build_fetal_planes(160)
    df = pd.read_csv(os.path.join(D.PROC, "fetal_planes_160.csv"))
    log["fetal_planes"] = {"n": len(df), "split_counts": df.split.value_counts().to_dict(),
                           "patient_leakage": check_group_leakage(df, "Patient_num", "split"),
                           "official_split_leakage": check_group_leakage(df, "Patient_num", "official_split")}
if "african" in a.only:
    D.build_african(160)
    log["african"] = {"n": int(len(pd.read_csv(os.path.join(D.PROC, "african_planes_160.csv"))))}
if "hc18" in a.only:
    D.build_hc18()
    df = pd.read_csv(os.path.join(D.PROC, "hc18_256x176.csv"))
    log["hc18"] = {"n": len(df), "subjects": int(df.subject.nunique()), "split_counts": df.split.value_counts().to_dict(),
                   "subject_leakage": check_group_leakage(df, "subject", "split")}
log["seconds"] = round(time.time() - t, 1)
os.makedirs("results", exist_ok=True)
json.dump(log, open("results/data_preparation.json", "w"), indent=2, default=str)
print(json.dumps(log, indent=2, default=str))
