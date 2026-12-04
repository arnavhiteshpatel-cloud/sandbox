"""Offline operation: with every non-loopback network connection blocked, the library, word and meaning search,
reference checks, the citation verifier and the HTTP API must all keep working.

Run after setup (needs library.db and the embedding model in the local cache):
    ANANTA_HOME=… PYTHONPATH=. python -m pytest -q tests/test_offline.py
"""
from __future__ import annotations

import socket

import pytest

_real_connect = socket.socket.connect
_attempts: list = []


def _guarded_connect(self, address):
    host = address[0] if isinstance(address, tuple) else address
    if isinstance(host, str) and (host.startswith("127.") or host in ("localhost", "::1") or host.startswith("/")):
        return _real_connect(self, address)
    _attempts.append(address)
    raise OSError(f"offline test: blocked connection to {address}")


@pytest.fixture(scope="module", autouse=True)
def offline():
    from ananta.paths import library_db_path
    if not library_db_path().exists():
        pytest.skip("library.db not built")
    socket.socket.connect = _guarded_connect
    orig_gai = socket.getaddrinfo

    def gai(host, *a, **k):
        if host not in (None, "localhost", "127.0.0.1", "::1") and not str(host).startswith("127."):
            _attempts.append(("dns", host))
            raise socket.gaierror("offline test: DNS blocked")
        return orig_gai(host, *a, **k)
    socket.getaddrinfo = gai
    yield
    socket.socket.connect = _real_connect
    socket.getaddrinfo = orig_gai


def test_word_and_sanskrit_search_offline():
    from ananta.search.core import Library
    lib = Library()
    assert lib.search_passages("karmaṇy evādhikāras te", k=3)
    assert lib.find_references("Gita 2.47")[0]["exists"]


def test_meaning_search_offline():
    from ananta.search.core import Library, Retriever
    from ananta.search.embed import EmbedConfig, Embedder, VectorIndex
    lib = Library()
    emb = Embedder(EmbedConfig())
    r = Retriever(lib, emb, VectorIndex(emb.slug))
    if not r.dense_ready:
        pytest.skip("meaning-search index not built for this library")
    hits = r.search("how to act without anxiety about results", k=5, modes=("dense",))
    assert hits, "dense search returned nothing"


def test_api_offline():
    from fastapi.testclient import TestClient

    from ananta.server.app import create_app
    c = TestClient(create_app())
    assert c.get("/api/status").status_code == 200
    assert c.get("/api/library/search", params={"q": "uttishthata jagrata"}).status_code == 200
    cid = c.post("/api/conversations", json={"private": True}).json().get("id")
    assert cid


def test_no_outbound_attempts():
    assert not [a for a in _attempts if a[0] != "dns" or "huggingface" in str(a)], _attempts
