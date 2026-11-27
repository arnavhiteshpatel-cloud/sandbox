"""Dataset registry, raw-format parsers and processed-cache builders.

Only datasets whose licence permits this use are wired in. All three below are
CC BY 4.0 (attribution required; commercial use permitted by the licence — but
check the hospitals' consent scope stated in the papers before any commercial
product claims). See docs/research/datasets.md for the full survey.
"""
from __future__ import annotations

import os
import re
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
import pandas as pd
from scipy import ndimage as ndi

from .preprocess.fov import crop_resize, estimate_fov

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW = os.path.join(ROOT, "data", "raw")
PROC = os.path.join(ROOT, "data", "processed")

PLANE_CLASSES = ["Fetal abdomen", "Fetal brain", "Fetal femur", "Fetal thorax", "Maternal cervix", "Other"]
BRAIN_CLASSES = ["Trans-thalamic", "Trans-cerebellum", "Trans-ventricular"]


@dataclass
class DatasetInfo:
    key: str
    name: str
    url: str
    doi: str
    license: str
    citation: str
    exam: str
    modality: str
    annotations: str
    pose: bool = False


REGISTRY: Dict[str, DatasetInfo] = {
    "fetal_planes": DatasetInfo(
        "fetal_planes", "FETAL_PLANES_DB", "https://zenodo.org/records/3904280", "10.5281/zenodo.3904280", "CC BY 4.0",
        "Burgos-Artizzu XP et al. Sci Rep 10, 10200 (2020). doi:10.1038/s41598-020-67076-5",
        "obstetric (2nd/3rd trimester screening)", "2D still images (12,400; 1,792 patients; Voluson E6/S10, Aloka, other)",
        "6 plane classes; 3 brain sub-planes (TT/TC/TV); operator; machine; official train/test split"),
    "african_planes": DatasetInfo(
        "african_planes", "African fetal planes (5 countries)", "https://zenodo.org/records/7540448", "10.5281/zenodo.7540448",
        "CC BY 4.0", "Sendra-Balcells C et al. Sci Rep 13, 2728 (2023). doi:10.1038/s41598-023-29490-3",
        "obstetric", "2D still images (450; 125 patients; Algeria, Egypt, Ghana, Malawi, Uganda)",
        "4 plane classes (abdomen, brain, femur, thorax); centre"),
    "hc18": DatasetInfo(
        "hc18", "HC18 head circumference", "https://zenodo.org/records/1327317", "10.5281/zenodo.1327317", "CC BY 4.0",
        "van den Heuvel TLA et al. PLoS ONE 13(8): e0200412 (2018). doi:10.1371/journal.pone.0200412",
        "obstetric (fetal biometry, all trimesters)", "2D still images (999 training with annotations)",
        "fetal skull ellipse annotation; pixel size (mm); reference HC (mm)"),
}


# ------------------------------------------------------------------------------------
def _prep_one(args) -> np.ndarray:
    path, size = args
    im = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    fov = estimate_fov(im)
    im = np.where(fov.mask, im, 0).astype(np.uint8)
    return crop_resize(im, size, fov)


def build_fetal_planes(size: int = 160, workers: int = 4, val_frac: float = 0.15, seed: int = 0) -> str:
    src = os.path.join(RAW, "fetal_planes")
    df = pd.read_csv(os.path.join(src, "FETAL_PLANES_DB_data.csv"), sep=";")
    df.columns = [c.strip() for c in df.columns]
    df["official_split"] = np.where(df["Train"].astype(str).str.strip() == "1", "train", "test")
    # validation: patient-level hold-out from the official training patients
    rng = np.random.default_rng(seed)
    tr_p = df.loc[df.official_split == "train", "Patient_num"].unique()
    rng.shuffle(tr_p)
    val_p = set(tr_p[: int(len(tr_p) * val_frac)])
    df["split"] = df["official_split"]
    df.loc[df.Patient_num.isin(val_p) & (df.official_split == "train"), "split"] = "val"
    df["y_plane"] = df["Plane"].map({c: i for i, c in enumerate(PLANE_CLASSES)})
    df["y_brain"] = df["Brain_plane"].map({c: i for i, c in enumerate(BRAIN_CLASSES)}).fillna(-1).astype(int)
    paths = [(os.path.join(src, "Images", f"{n}.png"), size) for n in df.Image_name]
    with ProcessPoolExecutor(workers) as ex:
        imgs = list(ex.map(_prep_one, paths, chunksize=64))
    os.makedirs(PROC, exist_ok=True)
    out = os.path.join(PROC, f"fetal_planes_{size}.npz")
    np.savez_compressed(out, images=np.stack(imgs))
    df.to_csv(os.path.join(PROC, f"fetal_planes_{size}.csv"), index=False)
    return out


def build_african(size: int = 160, workers: int = 4) -> str:
    src = os.path.join(RAW, "african_planes", "Zenodo_dataset")
    df = pd.read_csv(os.path.join(src, "African_planes_database.csv"))
    df["path"] = [os.path.join(src, c, f + ".png") for c, f in zip(df.Center, df.Filename)]
    df["y_plane"] = df["Plane"].map({c: i for i, c in enumerate(PLANE_CLASSES)})
    df["patient_key"] = df.Center + "_" + df.Patient_num.astype(str)
    with ProcessPoolExecutor(workers) as ex:
        imgs = list(ex.map(_prep_one, [(p, size) for p in df.path], chunksize=16))
    out = os.path.join(PROC, f"african_planes_{size}.npz")
    np.savez_compressed(out, images=np.stack(imgs))
    df.drop(columns=["path"]).to_csv(os.path.join(PROC, f"african_planes_{size}.csv"), index=False)
    return out


def _hc18_one(args):
    img_path, ann_path, W, H = args
    im = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
    ann = cv2.imread(ann_path, cv2.IMREAD_GRAYSCALE) > 127
    mask = ndi.binary_fill_holes(ann)
    h0, w0 = im.shape
    imr = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
    mr = cv2.resize(mask.astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST)
    return imr, mr, (h0, w0)


def build_hc18(W: int = 256, H: int = 176, workers: int = 4, seed: int = 0) -> str:
    src = os.path.join(RAW, "hc18")
    df = pd.read_csv(os.path.join(src, "training_set_pixel_size_and_HC.csv"))
    df.columns = ["filename", "pixel_mm", "hc_mm"]
    df["subject"] = df.filename.map(lambda f: int(re.match(r"(\d+)_", f).group(1)))
    args = [(os.path.join(src, "training_set", f), os.path.join(src, "training_set", f.replace(".png", "_Annotation.png")), W, H)
            for f in df.filename]
    with ProcessPoolExecutor(workers) as ex:
        res = list(ex.map(_hc18_one, args, chunksize=16))
    df["orig_h"] = [r[2][0] for r in res]; df["orig_w"] = [r[2][1] for r in res]
    rng = np.random.default_rng(seed)
    subj = df.subject.unique(); rng.shuffle(subj)
    n = len(subj)
    sp = {s: ("train" if i < 0.7 * n else "val" if i < 0.85 * n else "test") for i, s in enumerate(subj)}
    df["split"] = df.subject.map(sp)
    out = os.path.join(PROC, f"hc18_{W}x{H}.npz")
    np.savez_compressed(out, images=np.stack([r[0] for r in res]), masks=np.stack([r[1] for r in res]))
    df.to_csv(os.path.join(PROC, f"hc18_{W}x{H}.csv"), index=False)
    return out


def load_processed(key: str, tag: str) -> Tuple[Dict[str, np.ndarray], pd.DataFrame]:
    z = np.load(os.path.join(PROC, f"{key}_{tag}.npz"))
    return {k: z[k] for k in z.files}, pd.read_csv(os.path.join(PROC, f"{key}_{tag}.csv"))
