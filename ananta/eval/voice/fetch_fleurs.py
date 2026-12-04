"""Fetch a handful of Google FLEURS test utterances (CC BY 4.0) for the voice benchmark.

FLEURS ships each split as one big tar.gz.  We *stream* the archive and stop after N distinct
sentences, so only a few MB are downloaded instead of the full 250-550 MB file.

Audio goes to $ANANTA_VOICE_BENCH (default /home/user/ananta-data/voice-bench)/fleurs/<lang>/,
never into the repo.  A small manifest (ids + reference text, no audio) is written to
eval/voice/manifests/fleurs_<lang>.json so results are reproducible.

Usage:
    python eval/voice/fetch_fleurs.py --langs en_us hi_in gu_in --n 8

Licence: FLEURS is CC BY 4.0 (Conneau et al., 2022, "FLEURS: Few-shot Learning Evaluation of
Universal Representations of Speech").  Attribution is recorded in the manifest.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import tarfile
import urllib.request
from pathlib import Path

BASE = "https://huggingface.co/datasets/google/fleurs/resolve/main/data"
HERE = Path(__file__).resolve().parent
BENCH = Path(os.environ.get("ANANTA_VOICE_BENCH", "/home/user/ananta-data/voice-bench"))


def _read_tsv(lang: str, split: str) -> dict[str, dict]:
    with urllib.request.urlopen(f"{BASE}/{lang}/{split}.tsv", timeout=60) as r:
        text = r.read().decode("utf-8")
    rows = {}
    for rec in csv.reader(io.StringIO(text), delimiter="\t", quoting=csv.QUOTE_NONE):
        if len(rec) < 7:
            continue
        sid, fname, raw, norm, _phon, nsamp, gender = rec[:7]
        rows[fname] = {"sentence_id": sid, "file": fname, "raw": raw, "norm": norm,
                       "num_samples": int(nsamp), "gender": gender}
    return rows


def fetch(lang: str, n: int, split: str = "test") -> list[dict]:
    out_dir = BENCH / "fleurs" / lang
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = _read_tsv(lang, split)
    picked: list[dict] = []
    seen_sentences: set[str] = set()
    url = f"{BASE}/{lang}/audio/{split}.tar.gz"
    with urllib.request.urlopen(url, timeout=120) as resp:
        with tarfile.open(fileobj=resp, mode="r|gz") as tar:
            for member in tar:
                if not member.isfile() or not member.name.endswith(".wav"):
                    continue
                fname = os.path.basename(member.name)
                row = meta.get(fname)
                if row is None or row["sentence_id"] in seen_sentences:
                    continue
                seen_sentences.add(row["sentence_id"])
                data = tar.extractfile(member).read()  # type: ignore[union-attr]
                (out_dir / fname).write_bytes(data)
                row = dict(row, path=str(out_dir / fname), duration_s=row["num_samples"] / 16000)
                picked.append(row)
                print(f"  {lang}: {fname} {row['duration_s']:.1f}s")
                if len(picked) >= n:
                    break
    manifest = {
        "dataset": "google/fleurs",
        "license": "CC BY 4.0",
        "citation": "Conneau et al. 2022, FLEURS (arXiv:2205.12446)",
        "lang": lang,
        "split": split,
        "items": [{k: v for k, v in r.items() if k != "path"} for r in picked],
    }
    mdir = HERE / "manifests"
    mdir.mkdir(exist_ok=True)
    (mdir / f"fleurs_{lang}.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1))
    return picked


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--langs", nargs="+", default=["en_us", "hi_in", "gu_in"])
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--split", default="test")
    a = ap.parse_args()
    for lang in a.langs:
        fetch(lang, a.n, a.split)


if __name__ == "__main__":
    main()
