"""Optional cross-encoder reranking (ONNX via fastembed; no PyTorch).

A cross-encoder reads the query and a passage together, so it judges relevance far better than vector similarity
— at a cost of milliseconds per pair on Apple Silicon (seconds on a slow CPU). It always scores the translation /
modern-language text of a chunk (rerankers do poorly on Sanskrit originals; see docs/research/MODELS_AND_VOICE.md).

Default model: BAAI/bge-reranker-v2-m3 (int8 ONNX, Apache-2.0, multilingual). Fallback for slow machines:
Xenova/ms-marco-MiniLM-L-12-v2 (Apache-2.0, English).
"""
from __future__ import annotations

from ..paths import ananta_home

DEFAULT_RERANKER = "BAAI/bge-reranker-v2-m3-int8"


class Reranker:
    def __init__(self, model: str = DEFAULT_RERANKER):
        self.model_name = model
        self._m = None

    def _model(self):
        if self._m is None:
            from fastembed.rerank.cross_encoder import TextCrossEncoder
            cache = ananta_home() / "models" / "rerankers"
            cache.mkdir(parents=True, exist_ok=True)
            self._m = TextCrossEncoder(self.model_name, cache_dir=str(cache))
        return self._m

    def scores(self, query: str, texts: list[str]) -> list[float]:
        if not texts:
            return []
        return [float(s) for s in self._model().rerank(query, [t[:1500] for t in texts], batch_size=16)]

    def available(self) -> bool:
        try:
            self.scores("test", ["test passage"])
            return True
        except Exception:
            return False
