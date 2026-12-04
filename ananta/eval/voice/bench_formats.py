"""Browser-format decoding, long dictation with pauses, and English+Hindi code-switching.

* formats: FLEURS clips re-encoded the way browsers record them (Chrome/Firefox webm/opus,
  iOS Safari fragmented mp4/aac, m4a, ogg/opus, 48 kHz stereo wav) are sent through
  STT.transcribe(bytes, mime) and compared with the 16 kHz wav transcript.
* long: ~2 minutes of English (8 FLEURS clips) with 2-6 s pauses of low-level room noise,
  encoded as webm/opus, to check that pauses do not produce hallucinated text.
* mixed: an English clip followed by a Hindi clip in one recording (auto language).

    python eval/voice/bench_formats.py --model small --mixed-model large-v3-turbo
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time

from common import BENCH, RESULTS, load_manifest, wer_cer

FORMATS = [
    ("webm/opus (Chrome, Firefox)", "audio/webm;codecs=opus", ["-c:a", "libopus", "-b:a", "32k", "-f", "webm"]),
    ("mp4/aac fragmented (iOS Safari MediaRecorder)", "audio/mp4",
     ["-c:a", "aac", "-b:a", "64k", "-movflags", "frag_keyframe+empty_moov", "-f", "mp4"]),
    ("m4a/aac (file upload)", "audio/x-m4a", ["-c:a", "aac", "-b:a", "64k", "-f", "mp4"]),
    ("ogg/opus", "audio/ogg", ["-c:a", "libopus", "-b:a", "32k", "-f", "ogg"]),
    ("wav 48 kHz stereo", "audio/wav", ["-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", "-f", "wav"]),
]


def encode(pcm_wav_path: str, args: list[str]) -> bytes:
    with tempfile.NamedTemporaryFile(suffix=".bin") as tf:
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", pcm_wav_path, *args, tf.name],
                       check=True)
        return open(tf.name, "rb").read()


def _write(rec: dict) -> None:
    rec["time"] = time.strftime("%Y-%m-%d %H:%M:%S")
    rec["loadavg_1m"] = round(os.getloadavg()[0], 1)
    with open(RESULTS / "format_runs.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in rec.items() if k not in ("rows", "text")}, ensure_ascii=False)[:800],
          flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="small")
    ap.add_argument("--mixed-model", default="large-v3-turbo")
    ap.add_argument("--format-model", default="tiny")
    ap.add_argument("--only", nargs="*", default=["formats", "long", "mixed"])
    a = ap.parse_args()
    import numpy as np
    import soundfile as sf
    from ananta.voice.stt import STT

    en = load_manifest("fleurs_en_us.json")["items"]
    hi = load_manifest("fleurs_hi_in.json")["items"]
    stt = STT("faster-whisper", a.model)
    stt_fmt = STT("faster-whisper", a.format_model)

    if "formats" in a.only:
        rows = []
        for it in en[:3]:
            path = str(BENCH / "fleurs" / "en_us" / it["file"])
            base = stt_fmt.transcribe(open(path, "rb").read(), mime="audio/wav", language="en")["text"]
            for name, mime, args in FORMATS:
                data = encode(path, args)
                try:
                    r = stt_fmt.transcribe(data, mime=mime, language="en")
                    rows.append({"clip": it["file"], "format": name, "mime": mime, "bytes": len(data),
                                 "ok": True, "duration_s": r["duration_s"], "text": r["text"],
                                 "wer_vs_wav": wer_cer([base], [r["text"]], "en")["wer"],
                                 "wer_vs_ref": wer_cer([it["norm"]], [r["text"]], "en")["wer"]})
                except Exception as e:
                    rows.append({"clip": it["file"], "format": name, "mime": mime, "ok": False, "error": str(e)})
                print("  ", name, rows[-1].get("ok"), rows[-1].get("text", rows[-1].get("error"))[:80],
                      file=sys.stderr, flush=True)
        by_fmt = {}
        for r in rows:
            d = by_fmt.setdefault(r["format"], {"ok": 0, "n": 0, "mean_wer_vs_wav": []})
            d["n"] += 1
            d["ok"] += r["ok"]
            if r["ok"]:
                d["mean_wer_vs_wav"].append(r["wer_vs_wav"])
        for d in by_fmt.values():
            d["mean_wer_vs_wav"] = round(sum(d["mean_wer_vs_wav"]) / max(1, len(d["mean_wer_vs_wav"])), 3)
        _write({"bench": "browser_formats", "model": a.format_model, "summary": by_fmt, "rows": rows})

    if "long" in a.only:
        rng = np.random.default_rng(0)
        parts, refs, pauses = [], [], []
        for i, it in enumerate(en[:8]):
            x, sr = sf.read(str(BENCH / "fleurs" / "en_us" / it["file"]), dtype="float32")
            x = x / (np.max(np.abs(x)) + 1e-9) * 0.5
            parts.append(x)
            refs.append(it["norm"])
            gap = [2.0, 4.0, 6.0, 3.0][i % 4]
            pauses.append(gap)
            parts.append((rng.standard_normal(int(gap * 16000)) * 0.001).astype(np.float32))  # ~-60 dBFS
        long = np.concatenate(parts)
        with tempfile.TemporaryDirectory() as td:
            wav = os.path.join(td, "long.wav")
            sf.write(wav, long, 16000)
            data = encode(wav, ["-c:a", "libopus", "-b:a", "32k", "-f", "webm"])
        r = stt.transcribe(data, mime="audio/webm", language=None)
        ref = " ".join(refs)
        _write({"bench": "long_dictation", "model": a.model, "audio_s": round(len(long) / 16000, 1),
                "pauses_s": pauses, "elapsed_s": r["elapsed_s"], "rtf": round(r["elapsed_s"] / r["duration_s"], 3),
                "language": r["language"], **wer_cer([ref], [r["text"]], "en"),
                "ref_words": len(ref.split()), "hyp_words": len(r["text"].split()),
                "n_segments": len(r["segments"]), "low_confidence": r["low_confidence"], "text": r["text"]})

    if "mixed" in a.only:
        stt2 = STT("faster-whisper", a.mixed_model)
        x1, _ = sf.read(str(BENCH / "fleurs" / "en_us" / en[0]["file"]), dtype="float32")
        x2, _ = sf.read(str(BENCH / "fleurs" / "hi_in" / hi[0]["file"]), dtype="float32")
        for order, (p1, p2) in {"en_then_hi": ((x1, en[0]["norm"]), (x2, hi[0]["norm"])),
                                "hi_then_en": ((x2, hi[0]["norm"]), (x1, en[0]["norm"]))}.items():
            mix = np.concatenate([p1[0], np.zeros(8000, np.float32), p2[0]])
            with tempfile.TemporaryDirectory() as td:
                wav = os.path.join(td, "mix.wav")
                sf.write(wav, mix, 16000)
                r = stt2.transcribe(open(wav, "rb").read(), mime="audio/wav", language=None)
            _write({"bench": "code_switch", "order": order, "model": a.mixed_model,
                    "language_chosen": r["language"], "text": r["text"],
                    "ref": p1[1] + " | " + p2[1], "segments": [s["text"] for s in r["segments"]]})


if __name__ == "__main__":
    main()
