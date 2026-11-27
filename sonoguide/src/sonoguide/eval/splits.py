"""Patient-level splitting and leakage detection."""
from __future__ import annotations

from typing import Dict, List, Sequence

import numpy as np
import pandas as pd


def patient_split(df: pd.DataFrame, group_col: str, stratify_col: str, fracs=(0.7, 0.15, 0.15), seed: int = 0) -> pd.Series:
    """Assign each *group* (patient) wholly to train/val/test, approximately stratified by the
    group's majority class. Returns a Series of 'train'/'val'/'test' aligned to df.index."""
    rng = np.random.default_rng(seed)
    g = df.groupby(group_col)[stratify_col].agg(lambda s: s.value_counts().index[0])
    out = {}
    for _, members in g.groupby(g):
        ids = members.index.to_numpy().copy()
        rng.shuffle(ids)
        n = len(ids)
        n_tr = int(round(fracs[0] * n)); n_va = int(round(fracs[1] * n))
        for i, pid in enumerate(ids):
            out[pid] = "train" if i < n_tr else ("val" if i < n_tr + n_va else "test")
    return df[group_col].map(out)


def check_group_leakage(df: pd.DataFrame, group_col: str, split_col: str) -> Dict:
    """Every group must appear in exactly one split."""
    per = df.groupby(group_col)[split_col].nunique()
    leaked = per[per > 1].index.tolist()
    return {"n_groups": int(len(per)), "n_leaked_groups": len(leaked), "leaked_examples": leaked[:10], "ok": len(leaked) == 0}


def dhash(img: np.ndarray, size: int = 8) -> int:
    import cv2
    s = cv2.resize(img, (size + 1, size), interpolation=cv2.INTER_AREA)
    bits = (s[:, 1:] > s[:, :-1]).flatten()
    return int(sum(1 << i for i, b in enumerate(bits) if b))


def near_duplicate_pairs(hashes_a: Sequence[int], hashes_b: Sequence[int], max_hamming: int = 2, limit: int = 100000) -> List:
    """Cross-split near-duplicate detection by perceptual hash Hamming distance (images that
    are re-exports/crops of each other leaking across splits)."""
    a = np.asarray(hashes_a, dtype=np.uint64); b = np.asarray(hashes_b, dtype=np.uint64)
    pairs = []
    for i, h in enumerate(a):
        x = np.bitwise_xor(b, h)
        d = np.array([bin(int(v)).count("1") for v in x])
        for j in np.where(d <= max_hamming)[0]:
            pairs.append((i, int(j), int(d[j])))
            if len(pairs) >= limit:
                return pairs
    return pairs
