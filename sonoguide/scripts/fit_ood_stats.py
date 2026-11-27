#!/usr/bin/env python3
"""Fit robust Mahalanobis OOD statistics for a view model: PCA (k dims) of penultimate
features from TRAINING images, class-conditional means, Ledoit–Wolf shrinkage covariance.
Writes models/<run>.ood.npz (used by ViewRecognizer when present).
Why: the full 576-D covariance from ~6k samples is near-singular, which inflated distances
and flagged ~50% of in-distribution test images in v0.1's first evaluation."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import numpy as np
from sklearn.covariance import LedoitWolf
from sklearn.decomposition import PCA
from sonoguide import datasets as D
from sonoguide.views.inference import ViewRecognizer
run = sys.argv[1] if len(sys.argv) > 1 else "views_mobilenet_v3s"
k = int(sys.argv[2]) if len(sys.argv) > 2 else 64
vr = ViewRecognizer(f"models/{run}.pt")
arr, df = D.load_processed("fetal_planes", "160")
tr = np.where(df.split == "train")[0]; y = df.y_plane.to_numpy()[tr]
F = np.concatenate([vr.raw(np.stack([vr.prepare(arr["images"][i], True) for i in tr[j:j + 256]]))["feat"] for j in range(0, len(tr), 256)])
pca = PCA(k, random_state=0).fit(F)
Z = pca.transform(F)
mu = np.stack([Z[y == c].mean(0) for c in range(len(D.PLANE_CLASSES))])
lw = LedoitWolf().fit(Z - mu[y])
np.savez(f"models/{run}.ood.npz", pca_mean=pca.mean_, pca_comp=pca.components_, mu=mu, prec=lw.precision_,
         explained_variance=pca.explained_variance_ratio_.sum(), shrinkage=lw.shrinkage_)
print("saved", f"models/{run}.ood.npz", "explained var", pca.explained_variance_ratio_.sum().round(3), "shrinkage", round(lw.shrinkage_, 3))
