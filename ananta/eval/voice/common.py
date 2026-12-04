"""Shared helpers for the voice benchmarks (text normalisation, WER/CER, term matching)."""
from __future__ import annotations

import json
import os
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
# Benchmarks keep their data outside the repo.  Models go to $ANANTA_HOME/models/voice.
os.environ.setdefault("ANANTA_HOME", "/home/user/ananta-data")
BENCH = Path(os.environ.get("ANANTA_VOICE_BENCH", "/home/user/ananta-data/voice-bench"))
MANIFESTS = HERE / "manifests"
RESULTS = HERE / "results"
RESULTS.mkdir(exist_ok=True)

_PUNCT = re.compile(r"[ -⁯।॥!-/:-@\[-`{-~«»“”‘’…]")


def norm_text(s: str, lang: str = "en") -> str:
    s = unicodedata.normalize("NFC", s)
    if lang == "en":
        s = s.lower().replace("-", " ")
        s = s.replace("'s ", " ").replace("’s ", " ")
    s = _PUNCT.sub(" ", s)
    return re.sub(r"\s+", " ", s).strip()


def wer_cer(refs: list[str], hyps: list[str], lang: str) -> dict:
    import jiwer
    r = [norm_text(x, lang) or "<empty>" for x in refs]
    h = [norm_text(x, lang) for x in hyps]
    return {"wer": round(jiwer.wer(r, h), 4), "cer": round(jiwer.cer(r, h), 4)}


def term_hits(term: str, hyp: str) -> tuple[bool, bool]:
    """(exact spelling found, same-sound spelling found) for ``term`` in ``hyp``."""
    from ananta.voice.stt import _phonetic_key
    h = norm_text(hyp)
    t = norm_text(term)
    exact = re.search(r"(?<!\w)" + re.escape(t) + r"(?!\w)", h) is not None
    hk = [_phonetic_key(w) for w in h.split()]
    tk = [_phonetic_key(w) for w in t.split()]
    phon = any(hk[i:i + len(tk)] == tk for i in range(len(hk) - len(tk) + 1))
    if not phon and len(tk) > 1:  # "Bhagavadgita" written as one word
        joined = _phonetic_key("".join(t.split()))
        phon = joined in hk
    return exact, exact or phon


def load_manifest(name: str) -> dict:
    return json.loads((MANIFESTS / name).read_text(encoding="utf-8"))


def peak_rss_mb() -> float:
    import resource
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(r / 1024 if sys.platform != "darwin" else r / 1e6, 1)
