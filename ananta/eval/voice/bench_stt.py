"""STT benchmark: FLEURS en/hi/gu (real speech, CC BY 4.0) + synthetic Sanskrit-term sentences.

Each (backend, model, vocab-prompt on/off) configuration runs in its own subprocess so that peak
memory (ru_maxrss) is attributable to that model.  Results are appended to
eval/voice/results/stt_runs.jsonl and summarised by summarize.py.

    python eval/voice/bench_stt.py --models tiny small large-v3-turbo --sets fleurs_en_us fleurs_hi_in fleurs_gu_in synthetic
    python eval/voice/bench_stt.py --models large-v3-turbo --sets synthetic --no-prompt
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time

from common import BENCH, HERE, RESULTS, load_manifest, peak_rss_mb, term_hits, wer_cer

LANG_OF = {"fleurs_en_us": "en", "fleurs_hi_in": "hi", "fleurs_gu_in": "gu", "synthetic": "en"}


def items_for(set_name: str, limit: int | None, voices: list[str]) -> list[dict]:
    if set_name.startswith("fleurs_"):
        m = load_manifest(set_name + ".json")
        lang = m["lang"]
        out = [{"id": it["file"], "path": str(BENCH / "fleurs" / lang / it["file"]),
                "ref": it["norm"], "duration_s": it["duration_s"], "terms": []} for it in m["items"]]
    else:
        terms = {s["id"]: s for s in load_manifest("sacred_terms.json")["sentences"]}
        audio = load_manifest("synthetic_terms_audio.json")["items"]
        out = [{"id": f"{a['voice']}/{a['id']}", "path": str(BENCH / a["file"]),
                "ref": terms[a["id"]]["text"], "duration_s": a["duration_s"],
                "terms": terms[a["id"]]["terms"]} for a in audio if a["voice"] in voices]
    return out[:limit] if limit else out


def worker(args) -> None:
    if args.no_prompt:
        os.environ["ANANTA_STT_VOCAB_PROMPT"] = "0"
    from ananta.voice.stt import STT
    stt = STT(args.backend, args.model)
    t0 = time.time()
    stt.load()
    load_s = time.time() - t0
    rss_after_load = peak_rss_mb()
    for set_name in args.sets:
        lang = LANG_OF[set_name]
        items = items_for(set_name, args.limit, args.voices)
        rows = []
        for it in items:
            data = open(it["path"], "rb").read()
            r = stt.transcribe(data, mime="audio/wav", language=None if args.auto_lang else lang)
            row = {"id": it["id"], "ref": it["ref"], "hyp": r["text"], "lang_detected": r["language"],
                   "duration_s": r["duration_s"], "elapsed_s": r["elapsed_s"],
                   "low_confidence": r["low_confidence"],
                   "low_conf_reasons": [d["reason"] for d in r["low_confidence_detail"]]}
            if it["terms"]:
                hits = [(t, *term_hits(t, r["text"])) for t in it["terms"]]
                row["terms"] = [{"term": t, "exact": e, "phonetic": p} for t, e, p in hits]
            rows.append(row)
            print(f"  [{args.model}|{set_name}] {it['id']}: {r['text'][:90]}", file=sys.stderr, flush=True)
        dur = sum(r["duration_s"] for r in rows)
        el = sum(r["elapsed_s"] for r in rows)
        summary = {"set": set_name, "lang": lang, "n": len(rows), "audio_s": round(dur, 1),
                   "elapsed_s": round(el, 1), "rtf": round(el / dur, 3) if dur else None,
                   **wer_cer([r["ref"] for r in rows], [r["hyp"] for r in rows], lang)}
        if args.auto_lang:
            summary["lang_id_acc"] = round(sum(r["lang_detected"] == lang for r in rows) / len(rows), 3)
        t_all = [t for r in rows for t in r.get("terms", [])]
        if t_all:
            summary["term_exact_acc"] = round(sum(t["exact"] for t in t_all) / len(t_all), 3)
            summary["term_phonetic_acc"] = round(sum(t["phonetic"] for t in t_all) / len(t_all), 3)
            summary["n_terms"] = len(t_all)
            summary["missed_terms"] = sorted({t["term"] for t in t_all if not t["phonetic"]})
        n_words = sum(len(r["hyp"].split()) for r in rows) or 1
        summary["flagged_word_rate"] = round(sum(len(r["low_confidence"]) for r in rows) / n_words, 3)
        rec = {"backend": stt.backend, "model": args.model, "vocab_prompt": not args.no_prompt,
               "auto_language": args.auto_lang, "beam_size": int(os.environ.get("ANANTA_STT_BEAM", "1")),
               "load_s": round(load_s, 1), "rss_after_load_mb": rss_after_load,
               "peak_rss_mb": peak_rss_mb(), "summary": summary, "rows": rows,
               "host": "linux x86_64, 4 shared vCPU (contended), CPU int8",
               "loadavg_1m": round(os.getloadavg()[0], 1),
               "time": time.strftime("%Y-%m-%d %H:%M:%S")}
        with open(RESULTS / "stt_runs.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(json.dumps({k: rec[k] for k in ("model", "vocab_prompt", "peak_rss_mb")} | summary,
                         ensure_ascii=False), flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="faster-whisper")
    ap.add_argument("--models", nargs="+", default=["tiny", "small", "large-v3-turbo"])
    ap.add_argument("--model")
    ap.add_argument("--sets", nargs="+", default=["fleurs_en_us", "fleurs_hi_in", "fleurs_gu_in", "synthetic"])
    ap.add_argument("--voices", nargs="+", default=["af_heart", "bm_george"])
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--no-prompt", action="store_true")
    ap.add_argument("--auto-lang", action="store_true", help="let STT detect the language")
    ap.add_argument("--worker", action="store_true")
    a = ap.parse_args()
    if a.worker:
        worker(a)
        return
    for m in a.models:
        cmd = [sys.executable, str(HERE / "bench_stt.py"), "--worker", "--backend", a.backend,
               "--model", m, "--sets", *a.sets, "--voices", *a.voices]
        if a.limit:
            cmd += ["--limit", str(a.limit)]
        if a.no_prompt:
            cmd.append("--no-prompt")
        if a.auto_lang:
            cmd.append("--auto-lang")
        subprocess.run(cmd, check=False)


if __name__ == "__main__":
    main()
