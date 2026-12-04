"""Dense embeddings: pluggable backends + a simple, exact (brute-force) vector index.

Backends
  * ollama  — POST {host}/api/embed (default model bge-m3). Used on the Mac: no Python ML stack needed.
  * openai  — any OpenAI-compatible /v1/embeddings endpoint (LM Studio, llama.cpp server, mlx servers).

Index
  vectors/<model-slug>.f16.npy  float16 matrix, L2-normalized rows
  vectors/<model-slug>.ids.npy  int64 chunk ids aligned with the rows
  vectors/<model-slug>.json     metadata (model, dim, count, built_at)

Brute-force cosine over ≤ a few hundred thousand rows is a single matrix–vector product (milliseconds on
Apple Silicon), exact, and has no index-maintenance failure modes — simpler than an ANN library at this scale.
"""
from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass
from pathlib import Path

import httpx
import numpy as np

from ..paths import vectors_dir

# e5 models are trained with instruction prefixes; bge-m3 needs none.
QUERY_PREFIX: dict[str, str] = {"intfloat/multilingual-e5-base": "query: ", "intfloat/multilingual-e5-small": "query: ",
                                "intfloat/multilingual-e5-large": "query: "}
DOC_PREFIX: dict[str, str] = {"intfloat/multilingual-e5-base": "passage: ", "intfloat/multilingual-e5-small": "passage: ",
                              "intfloat/multilingual-e5-large": "passage: "}

# ONNX models usable through fastembed (CPU on Linux; fast on Apple Silicon CPUs too). No PyTorch needed.
ONNX_MODELS = {
    "intfloat/multilingual-e5-base": {"dim": 768, "file": "onnx/model.onnx", "license": "MIT"},
    "intfloat/multilingual-e5-small": {"dim": 384, "file": "onnx/model.onnx", "license": "MIT"},
}


@dataclass
class EmbedConfig:
    backend: str = "onnx"              # onnx | ollama | openai
    model: str = "intfloat/multilingual-e5-base"
    host: str = "http://127.0.0.1:11434"
    api_key: str | None = None
    batch: int = 32


class Embedder:
    def __init__(self, cfg: EmbedConfig):
        self.cfg = cfg
        self.client = httpx.Client(timeout=600)
        self._onnx = None

    def _onnx_model(self):
        if self._onnx is None:
            from fastembed import TextEmbedding
            from fastembed.common.model_description import ModelSource, PoolingType
            from ..paths import ananta_home
            spec = ONNX_MODELS[self.cfg.model]
            try:
                TextEmbedding.add_custom_model(model=self.cfg.model, pooling=PoolingType.MEAN, normalization=True,
                                               sources=ModelSource(hf=self.cfg.model), dim=spec["dim"],
                                               model_file=spec["file"])
            except ValueError:
                pass  # already registered
            cache = ananta_home() / "models" / "embeddings"
            cache.mkdir(parents=True, exist_ok=True)
            self._onnx = TextEmbedding(self.cfg.model, cache_dir=str(cache))
        return self._onnx

    @property
    def slug(self) -> str:
        return re.sub(r"[^a-z0-9]+", "-", self.cfg.model.lower()).strip("-")

    def _embed(self, texts: list[str]) -> np.ndarray:
        c = self.cfg
        if c.backend == "onnx":
            vecs = [v.tolist() for v in self._onnx_model().embed(texts, batch_size=c.batch)]
        elif c.backend == "ollama":
            r = self.client.post(f"{c.host}/api/embed", json={"model": c.model, "input": texts, "truncate": True})
            r.raise_for_status()
            vecs = r.json()["embeddings"]
        else:
            headers = {"Authorization": f"Bearer {c.api_key}"} if c.api_key else {}
            r = self.client.post(f"{c.host}/v1/embeddings", json={"model": c.model, "input": texts}, headers=headers)
            r.raise_for_status()
            vecs = [d["embedding"] for d in sorted(r.json()["data"], key=lambda d: d["index"])]
        a = np.asarray(vecs, dtype=np.float32)
        n = np.linalg.norm(a, axis=1, keepdims=True)
        n[n == 0] = 1
        return a / n

    def embed_docs(self, texts: list[str]) -> np.ndarray:
        p = DOC_PREFIX.get(self.cfg.model, "")
        return self._embed([p + t for t in texts])

    def embed_query(self, text: str) -> np.ndarray:
        p = QUERY_PREFIX.get(self.cfg.model, "")
        return self._embed([p + text])[0]

    def available(self) -> bool:
        try:
            self._embed(["ping"])
            return True
        except Exception:
            return False


class VectorIndex:
    def __init__(self, slug: str, directory: Path | None = None):
        d = directory or vectors_dir()
        self.base = d / slug
        self.mat: np.ndarray | None = None
        self.ids: np.ndarray | None = None
        self.meta: dict = {}

    def exists(self) -> bool:
        return Path(str(self.base) + ".f16.npy").exists()

    def load(self) -> "VectorIndex":
        self.mat = np.load(str(self.base) + ".f16.npy", mmap_mode="r")
        self.ids = np.load(str(self.base) + ".ids.npy")
        mp = Path(str(self.base) + ".json")
        self.meta = json.loads(mp.read_text()) if mp.exists() else {}
        return self

    def save(self, mat: np.ndarray, ids: np.ndarray, meta: dict) -> None:
        tmp_m, tmp_i = str(self.base) + ".f16.tmp.npy", str(self.base) + ".ids.tmp.npy"
        np.save(tmp_m, mat.astype(np.float16))
        np.save(tmp_i, ids.astype(np.int64))
        Path(tmp_m).replace(str(self.base) + ".f16.npy")
        Path(tmp_i).replace(str(self.base) + ".ids.npy")
        Path(str(self.base) + ".json").write_text(json.dumps(meta, indent=1))

    def search(self, q: np.ndarray, k: int = 50, allowed: np.ndarray | None = None) -> list[tuple[int, float]]:
        if self.mat is None:
            self.load()
        scores = np.asarray(self.mat @ q.astype(np.float16), dtype=np.float32)
        if allowed is not None:
            scores = np.where(allowed, scores, -1.0)
        k = min(k, len(scores))
        top = np.argpartition(-scores, k - 1)[:k]
        top = top[np.argsort(-scores[top])]
        return [(int(self.ids[i]), float(scores[i])) for i in top]


def build_index(db, embedder: Embedder, progress=print, resume: bool = True) -> VectorIndex:
    """Embed every chunk in library.db. Resumable: keeps a partial file and continues."""
    idx = VectorIndex(embedder.slug)
    rows = db.execute("SELECT c.id, c.text, e.title FROM chunks c JOIN editions e ON e.edition_id=c.edition_id"
                      " WHERE e.retrieval='conversation' ORDER BY c.id").fetchall()
    partial = Path(str(idx.base) + ".partial.npz")
    done_ids: list[int] = []
    done_vecs: list[np.ndarray] = []
    if resume and partial.exists():
        z = np.load(partial)
        done_ids, done_vecs = list(z["ids"]), [z["vecs"]]
    have = set(int(i) for i in done_ids)
    todo = [r for r in rows if int(r[0]) not in have]
    t0 = time.time()
    b = embedder.cfg.batch
    for i in range(0, len(todo), b):
        batch = todo[i:i + b]
        # light context: the edition title helps disambiguate short verse chunks
        texts = [f"{r[2]}\n{r[1]}" for r in batch]
        vecs = embedder.embed_docs(texts)
        done_vecs.append(vecs.astype(np.float16))
        done_ids.extend(int(r[0]) for r in batch)
        if (i // b) % 20 == 0:
            np.savez(partial, ids=np.asarray(done_ids, dtype=np.int64), vecs=np.concatenate(done_vecs))
            rate = (i + len(batch)) / max(time.time() - t0, 1e-6)
            progress(f"embedded {len(done_ids)}/{len(rows)}  ({rate:.1f}/s)")
    mat = np.concatenate(done_vecs) if done_vecs else np.zeros((0, 1), dtype=np.float16)
    idx.save(mat, np.asarray(done_ids, dtype=np.int64), {
        "model": embedder.cfg.model, "backend": embedder.cfg.backend, "dim": int(mat.shape[1]) if len(mat) else 0,
        "count": len(done_ids), "built_at": time.strftime("%Y-%m-%dT%H:%M:%S")})
    partial.unlink(missing_ok=True)
    return idx
