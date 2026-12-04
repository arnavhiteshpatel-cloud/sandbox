"""Generate SYNTHETIC English test speech containing Sanskrit terms, using ananta.voice.tts (Kokoro).

The audio is machine-generated (clearly labelled synthetic in every manifest/result) and is
written under $ANANTA_VOICE_BENCH/synthetic/<voice>/<id>.wav, never into the repo.

    python eval/voice/make_synthetic.py --voices af_heart bm_george
"""
from __future__ import annotations

import argparse
import json
import time

from common import BENCH, MANIFESTS, load_manifest


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--voices", nargs="+", default=["af_heart", "bm_george"])
    a = ap.parse_args()
    from ananta.voice.tts import TTS
    tts = TTS("kokoro")
    m = load_manifest("sacred_terms.json")
    out = {"synthetic": True, "generator": "Kokoro-82M via ananta.voice.tts (kokoro-onnx)",
           "items": []}
    for voice in a.voices:
        d = BENCH / "synthetic" / voice
        d.mkdir(parents=True, exist_ok=True)
        for s in m["sentences"]:
            t0 = time.time()
            audio, _ = tts.synthesize(s["text"], voice=voice, speed=1.0)
            p = d / f"{s['id']}.wav"
            p.write_bytes(audio)
            dur = (len(audio) - 44) / 2 / 24000
            out["items"].append({"id": s["id"], "voice": voice, "file": str(p.relative_to(BENCH)),
                                 "duration_s": round(dur, 2), "synth_s": round(time.time() - t0, 2)})
            print(voice, s["id"], round(dur, 1), "s")
    (MANIFESTS / "synthetic_terms_audio.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
