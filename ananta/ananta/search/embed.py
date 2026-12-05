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

import hashlib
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

    def embed_queries(self, texts: list[str]) -> np.ndarray:
        """Several queries in one batch (the guide's case file, search plan and the person's words)."""
        p = QUERY_PREFIX.get(self.cfg.model, "")
        return self._embed([p + t for t in texts]) if texts else np.zeros((0, 1), dtype=np.float32)

    def available(self) -> bool:
        try:
            self._embed(["ping"])
            return True
        except Exception:
            return False


class VectorIndex:
    """Exact cosine index over chunk embeddings.

    Files: <slug>.f16.npy (rows), <slug>.ids.npy (chunk ids of the library build the index belongs to),
    <slug>.keys.npy (content keys: sha1(edition_id|text) — stable across rebuilds), <slug>.json (meta, including
    `library_build_id`). Chunk ids change whenever library.db is rebuilt, so the retriever only uses an index whose
    library_build_id matches the open library; rebuilding re-uses the vectors of unchanged chunks via their keys.
    """

    def __init__(self, slug: str, directory: Path | None = None):
        d = directory or vectors_dir()
        self.base = d / slug
        self.mat: np.ndarray | None = None
        self.ids: np.ndarray | None = None
        self.keys: np.ndarray | None = None
        self.meta: dict = {}
        mp = Path(str(self.base) + ".json")
        if mp.exists():
            try:
                self.meta = json.loads(mp.read_text())
            except Exception:
                self.meta = {}

    def exists(self) -> bool:
        return Path(str(self.base) + ".f16.npy").exists()

    def load(self) -> "VectorIndex":
        self.mat = np.load(str(self.base) + ".f16.npy", mmap_mode="r")
        self.ids = np.load(str(self.base) + ".ids.npy")
        kp = Path(str(self.base) + ".keys.npy")
        self.keys = np.load(kp) if kp.exists() else None
        mp = Path(str(self.base) + ".json")
        self.meta = json.loads(mp.read_text()) if mp.exists() else {}
        return self

    def save(self, mat: np.ndarray, ids: np.ndarray, keys: np.ndarray, meta: dict) -> None:
        tmp = {s: str(self.base) + f".{s}.tmp.npy" for s in ("f16", "ids", "keys")}
        np.save(tmp["f16"], mat.astype(np.float16))
        np.save(tmp["ids"], ids.astype(np.int64))
        np.save(tmp["keys"], keys.astype("S16"))
        for s_, t in tmp.items():
            Path(t).replace(str(self.base) + f".{s_}.npy")
        Path(str(self.base) + ".json").write_text(json.dumps(meta, indent=1))
        self.mat, self.ids, self.keys, self.meta = None, None, None, meta

    def matches(self, library_build_id: str | None) -> bool:
        return self.exists() and bool(library_build_id) and self.meta.get("library_build_id") == library_build_id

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


def chunk_key(edition_id: str, text: str) -> bytes:
    return hashlib.sha1(f"{edition_id}|{text}".encode("utf-8")).digest()[:16]


def library_build_id(db) -> str | None:
    row = db.execute("SELECT value FROM meta WHERE key='build_id'").fetchone()
    return row[0] if row else None


def build_index(db, embedder: Embedder, progress=print, seeds: list[Path] | None = None) -> VectorIndex:
    """Embed every conversation-scope chunk of library.db, re-using vectors of unchanged chunks.

    Re-use sources (by content key): the current index file, `seeds` (e.g. vectors shipped with the app) and a
    `.partial.npz` checkpoint from an interrupted run. Only new or changed chunks are embedded.
    """
    idx = VectorIndex(embedder.slug)
    rows = db.execute("SELECT c.id, c.edition_id, c.text, e.title FROM chunks c JOIN editions e "
                      "ON e.edition_id=c.edition_id WHERE e.retrieval='conversation' ORDER BY c.id").fetchall()
    keys = [chunk_key(r[1], r[2]) for r in rows]
    cache: dict[bytes, np.ndarray] = {}

    def absorb(base: Path):
        try:
            kp, mp = Path(str(base) + ".keys.npy"), Path(str(base) + ".f16.npy")
            if kp.exists() and mp.exists():
                ks, m = np.load(kp), np.load(mp)
                for k_, v in zip(ks, m):
                    cache[bytes(k_)] = v
        except Exception as e:  # a damaged cache only costs re-embedding
            progress(f"(ignoring unreadable vector cache {base.name}: {e})")

    for sd in (seeds or []):
        absorb(sd)
    absorb(idx.base)
    partial = Path(str(idx.base) + ".partial.npz")
    if partial.exists():
        try:
            z = np.load(partial)
            for k_, v in zip(z["keys"], z["vecs"]):
                cache[bytes(k_)] = v
        except Exception:
            pass
    todo = [i for i, k_ in enumerate(keys) if k_ not in cache]
    progress(f"{len(rows) - len(todo)} of {len(rows)} passages already embedded; embedding {len(todo)}")
    t0 = time.time()
    b = embedder.cfg.batch
    new_k: list[bytes] = []
    new_v: list[np.ndarray] = []
    for i in range(0, len(todo), b):
        batch = [rows[j] for j in todo[i:i + b]]
        texts = [f"{r[3]}\n{r[2]}" for r in batch]       # edition title helps short verse chunks
        vecs = embedder.embed_docs(texts).astype(np.float16)
        for j, v in zip(todo[i:i + b], vecs):
            cache[keys[j]] = v
            new_k.append(keys[j])
            new_v.append(v)
        if (i // b) % 20 == 0:
            np.savez(partial, keys=np.asarray(new_k, dtype="S16"), vecs=np.asarray(new_v, dtype=np.float16))
            rate = (i + len(batch)) / max(time.time() - t0, 1e-6)
            progress(f"embedded {i + len(batch)}/{len(todo)}  ({rate:.1f}/s)")
    if rows:
        mat = np.stack([cache[k_] for k_ in keys]).astype(np.float16)
    else:
        mat = np.zeros((0, 1), dtype=np.float16)
    idx.save(mat, np.asarray([r[0] for r in rows], dtype=np.int64), np.asarray(keys, dtype="S16"), {
        "model": embedder.cfg.model, "backend": embedder.cfg.backend, "dim": int(mat.shape[1]) if len(mat) else 0,
        "count": len(rows), "embedded_now": len(todo), "library_build_id": library_build_id(db),
        "built_at": time.strftime("%Y-%m-%dT%H:%M:%S")})
    partial.unlink(missing_ok=True)
    return idx
