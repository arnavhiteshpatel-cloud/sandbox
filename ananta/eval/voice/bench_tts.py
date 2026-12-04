"""TTS benchmark + TTS->STT round trip.

1. speed:      Kokoro fp32 vs int8 ONNX, synthesis real-time factor and memory (subprocess each).
2. roundtrip:  10 IAST sentences ("Kṛṣṇa", "Gītā", ...) spoken three ways and transcribed by STT:
                 a. raw    - IAST text straight into Kokoro's espeak G2P (no lexicon)
                 b. ascii  - tier-1 lexicon only (IAST -> plain ASCII respelling)
                 c. full   - tier-1 + Kokoro IPA lexicon (what ananta.voice.tts ships)
               Term accuracy of the transcripts shows how intelligible the sacred names are.
3. indic:      FLEURS hi/gu reference sentences spoken by the Kokoro Hindi voice, transcribed by
               STT in hi/gu, CER reported.  For Gujarati two routes are compared: Gujarati ->
               Devanagari letter mapping + Hindi G2P (shipped) vs espeak-ng's Gujarati G2P.

All audio here is SYNTHETIC.  Results -> eval/voice/results/tts_runs.jsonl.

    python eval/voice/bench_tts.py speed
    python eval/voice/bench_tts.py roundtrip --stt-model large-v3-turbo
    python eval/voice/bench_tts.py indic --stt-model large-v3-turbo
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time

from common import BENCH, HERE, RESULTS, load_manifest, peak_rss_mb, term_hits, wer_cer


def _write(rec: dict) -> None:
    rec["time"] = time.strftime("%Y-%m-%d %H:%M:%S")
    rec["host"] = "linux x86_64, 4 shared vCPU (contended), onnxruntime CPU"
    rec["loadavg_1m"] = round(os.getloadavg()[0], 1)
    with open(RESULTS / "tts_runs.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in rec.items() if k != "rows"}, ensure_ascii=False), flush=True)


def speed_worker(variant: str, voice: str) -> None:
    os.environ["ANANTA_KOKORO_MODEL"] = variant
    from ananta.voice.tts import TTS
    tts = TTS("kokoro")
    t0 = time.time()
    tts.synthesize("Warm up.", voice=voice)
    load_s = time.time() - t0
    rows = []
    for s in load_manifest("sacred_terms.json")["sentences"]:
        t0 = time.time()
        audio, _ = tts.synthesize(s["text"], voice=voice)
        el = time.time() - t0
        dur = (len(audio) - 44) / 2 / 24000
        rows.append({"id": s["id"], "elapsed_s": round(el, 3), "audio_s": round(dur, 3)})
    el = sum(r["elapsed_s"] for r in rows)
    au = sum(r["audio_s"] for r in rows)
    first = sorted(r["elapsed_s"] for r in rows)
    _write({"bench": "tts_speed", "backend": "kokoro", "variant": variant, "voice": voice,
            "load_and_first_s": round(load_s, 2), "n": len(rows), "audio_s": round(au, 1),
            "elapsed_s": round(el, 1), "rtf": round(el / au, 3),
            "median_sentence_latency_s": first[len(first) // 2], "peak_rss_mb": peak_rss_mb(),
            "rows": rows})


def _kokoro_raw(tts, text: str, mode: str, voice: str) -> bytes:
    """Synthesize with a chosen pronunciation pipeline (for the ablation only)."""
    import numpy as np
    from ananta.voice import tts as T
    k = tts._impl._get()
    speed = T.CALM_BASE_SPEED
    if mode == "raw":
        samples, sr = k.create(text, voice=voice, speed=speed, lang="en-us")
    elif mode == "ascii":
        samples, sr = k.create(T.speech_text(text), voice=voice, speed=speed, lang="en-us")
    else:
        return tts.synthesize(text, voice=voice)[0]
    return T._wav_bytes(np.asarray(samples), sr)


def roundtrip(stt_model: str, voices: list[str]) -> None:
    from ananta.voice.stt import STT
    from ananta.voice.tts import TTS
    tts = TTS("kokoro")
    stt = STT("faster-whisper", stt_model)
    sents = load_manifest("sacred_terms.json")["roundtrip_iast"]
    out_dir = BENCH / "roundtrip"
    out_dir.mkdir(parents=True, exist_ok=True)
    for mode, prompt_on in (("raw", True), ("ascii", True), ("full", True)):
        os.environ["ANANTA_STT_VOCAB_PROMPT"] = "1" if prompt_on else "0"
        if True:
            rows = []
            for voice in voices:
                for s in sents:
                    p = out_dir / f"{voice}_{mode}_{s['id']}.wav"
                    if not p.exists():
                        p.write_bytes(_kokoro_raw(tts, s["text"], mode, voice))
                    r = stt.transcribe(p.read_bytes(), mime="audio/wav", language="en")
                    hits = [(t, *term_hits(t, r["text"])) for t in s["terms"]]
                    rows.append({"id": s["id"], "voice": voice, "text": s["text"], "hyp": r["text"],
                                 "terms": [{"term": t, "exact": e, "phonetic": ph} for t, e, ph in hits],
                                 "flagged": r["low_confidence"]})
                    print(f"  [{mode}|prompt={prompt_on}] {voice} {s['id']}: {r['text']}", file=sys.stderr, flush=True)
            t_all = [t for r in rows for t in r["terms"]]
            _write({"bench": "tts_stt_roundtrip", "pronunciation": mode, "stt_model": stt_model,
                    "stt_vocab_prompt": prompt_on, "voices": voices, "n_sentences": len(rows),
                    "n_terms": len(t_all),
                    "term_exact_acc": round(sum(t["exact"] for t in t_all) / len(t_all), 3),
                    "term_phonetic_acc": round(sum(t["phonetic"] for t in t_all) / len(t_all), 3),
                    "missed": sorted({t["term"] for t in t_all if not t["phonetic"]}), "rows": rows})


def indic(stt_model: str, n: int) -> None:
    import numpy as np
    from ananta.voice import tts as T
    from ananta.voice.stt import STT
    tts = T.TTS("kokoro")
    k = tts._impl._get()
    stt = STT("faster-whisper", stt_model)
    out_dir = BENCH / "indic_tts"
    out_dir.mkdir(parents=True, exist_ok=True)
    for lang, routes in (("hi", ("shipped",)), ("gu", ("shipped", "espeak-gu"))):
        items = load_manifest(f"fleurs_{lang}_in.json")["items"][:n]
        for route in routes:
            rows = []
            t_syn = a_syn = 0.0
            for it in items:
                p = out_dir / f"{lang}_{route}_{it['file']}"
                t0 = time.time()
                if route == "shipped":
                    audio = tts.synthesize(it["raw"], voice="hf_alpha")[0]
                else:
                    samples, sr = k.create(it["raw"], voice="hf_alpha", speed=T.CALM_BASE_SPEED, lang="gu")
                    audio = T._wav_bytes(np.asarray(samples), sr)
                t_syn += time.time() - t0
                a_syn += (len(audio) - 44) / 2 / 24000
                p.write_bytes(audio)
                r = stt.transcribe(audio, mime="audio/wav", language=lang)
                rows.append({"id": it["file"], "ref": it["norm"], "hyp": r["text"]})
                print(f"  [{lang}|{route}] {r['text'][:100]}", file=sys.stderr, flush=True)
            _write({"bench": "indic_tts_intelligibility", "lang": lang, "route": route, "voice": "hf_alpha",
                    "stt_model": stt_model, "n": len(rows), "tts_rtf": round(t_syn / a_syn, 3),
                    **wer_cer([r["ref"] for r in rows], [r["hyp"] for r in rows], lang), "rows": rows})


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["speed", "roundtrip", "indic", "_speed_worker"])
    ap.add_argument("--variant", default="fp32")
    ap.add_argument("--voice", default="af_heart")
    ap.add_argument("--voices", nargs="+", default=["af_heart"])
    ap.add_argument("--stt-model", default="large-v3-turbo")
    ap.add_argument("--n", type=int, default=5)
    a = ap.parse_args()
    if a.what == "speed":
        for v in ("fp32", "int8"):
            subprocess.run([sys.executable, str(HERE / "bench_tts.py"), "_speed_worker",
                            "--variant", v, "--voice", a.voice], check=False)
    elif a.what == "_speed_worker":
        speed_worker(a.variant, a.voice)
    elif a.what == "roundtrip":
        roundtrip(a.stt_model, a.voices)
    else:
        indic(a.stt_model, a.n)


if __name__ == "__main__":
    main()
