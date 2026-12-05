#!/usr/bin/env python3
"""Build the retrieval layer's vectors (knowledge docs + verse units) for the open library.

    flock /home/user/ananta-data/cpu.lock env ANANTA_HOME=... PYTHONPATH=. python3 tools/retrieval_lab/build_vectors.py
"""
import time

from ananta.search.core import Library
from ananta.search.embed import EmbedConfig, Embedder
from ananta.search.guide_retrieval import build_vectors

t = time.time()
lib = Library()
emb = Embedder(EmbedConfig())
print(build_vectors(lib, emb, progress=lambda m: print(m, flush=True)), f"{time.time() - t:.0f}s")
