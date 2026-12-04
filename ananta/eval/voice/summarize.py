"""Summarise results/*.jsonl into eval/voice/results.json and eval/voice/results.md."""
from __future__ import annotations

import json
import time

from common import HERE, RESULTS, norm_text


def _load(name: str) -> list[dict]:
    p = RESULTS / name
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def flag_quality(rows: list[dict], lang: str) -> dict:
    """How well low_confidence flags point at real recognition errors (word level)."""
    import jiwer
    tp = fp = errs = 0
    for r in rows:
        ref, hyp = norm_text(r["ref"], lang), norm_text(r["hyp"], lang)
        if not ref or not hyp:
            continue
        out = jiwer.process_words(ref, hyp)
        bad_hyp = set()
        for a in out.alignments[0]:
            if a.type in ("substitute", "insert"):
                bad_hyp.update(range(a.hyp_start_idx, a.hyp_end_idx))
        hyp_words = hyp.split()
        errs += len(bad_hyp)
        flagged = {norm_text(w, lang) for w in r.get("low_confidence", [])}
        for i, w in enumerate(hyp_words):
            if w in flagged:
                if i in bad_hyp:
                    tp += 1
                else:
                    fp += 1
    return {"error_words": errs, "flagged": tp + fp,
            "precision": round(tp / (tp + fp), 3) if tp + fp else None,
            "recall": round(tp / errs, 3) if errs else None}


def main() -> None:
    stt_runs = _load("stt_runs.jsonl")
    tts_runs = _load("tts_runs.jsonl")
    fmt_runs = _load("format_runs.jsonl")
    out = {"generated": time.strftime("%Y-%m-%d %H:%M"),
           "hardware": "Linux x86_64 container, 4 shared vCPUs (Xeon 2.3 GHz, AVX-512), heavily contended "
                       "(load average 6-12 from other jobs); 15 GB RAM. CPU only. Apple Silicon NOT measured.",
           "stt_decoding": "faster-whisper 1.2.1, int8, greedy (beam 1), temperature fallback (0, 0.4, 0.8), "
                           "Silero VAD, word timestamps",
           "data": {"fleurs": "google/fleurs test split, 10 utterances per language (CC BY 4.0)",
                    "synthetic": "24 English sentences x 2 Kokoro voices (af_heart, bm_george): SYNTHETIC speech"},
           "stt": [], "tts": [], "formats": []}
    for r in stt_runs:
        s = dict(r["summary"])
        s.update({"backend": r["backend"], "model": r["model"], "vocab_prompt": r["vocab_prompt"],
                  "auto_language": r.get("auto_language"), "peak_rss_mb": r["peak_rss_mb"],
                  "load_s": r["load_s"], "loadavg_1m": r.get("loadavg_1m")})
        if s["lang"] == "en":
            s["low_conf_flags"] = flag_quality(r["rows"], "en")
        if s["set"] == "synthetic":
            for v in ("af_heart", "bm_george"):
                t_all = [t for row in r["rows"] if row["id"].startswith(v) for t in row.get("terms", [])]
                if t_all:
                    s[f"term_phonetic_acc_{v}"] = round(sum(t["phonetic"] for t in t_all) / len(t_all), 3)
        out["stt"].append(s)
    for r in tts_runs:
        out["tts"].append({k: v for k, v in r.items() if k != "rows"})
    for r in fmt_runs:
        out["formats"].append({k: v for k, v in r.items() if k != "rows"})
    (HERE / "results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))

    md = [f"# Voice benchmark results ({out['generated']})", "", f"**Hardware:** {out['hardware']}", "",
          f"**STT decoding:** {out['stt_decoding']}", "",
          "## Speech-to-text", "",
          "| model | vocab prompt | set | n | audio s | WER | CER | term acc (exact / same-sound) | lang-id | RTF | peak RSS MB | flag precision / recall |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in out["stt"]:
        terms = (f"{s['term_exact_acc']:.2f} / {s['term_phonetic_acc']:.2f} (n={s['n_terms']})"
                 if "term_exact_acc" in s else "")
        fq = s.get("low_conf_flags") or {}
        fqs = f"{fq.get('precision')} / {fq.get('recall')}" if fq else ""
        md.append(f"| {s['model']} | {'on' if s['vocab_prompt'] else 'off'} | {s['set']} | {s['n']} | {s['audio_s']} | "
                  f"{s['wer']:.3f} | {s['cer']:.3f} | {terms} | {s.get('lang_id_acc', '')} | {s['rtf']} | "
                  f"{s['peak_rss_mb']} | {fqs} |")
    missed = [(s["model"], s["vocab_prompt"], s.get("missed_terms")) for s in out["stt"] if s.get("missed_terms")]
    if missed:
        md += ["", "Terms never recognised (same-sound match) in the synthetic set:", ""]
        md += [f"- {m} (prompt {'on' if p else 'off'}): {', '.join(t)}" for m, p, t in missed]
    md += ["", "## Text-to-speech", ""]
    for t in out["tts"]:
        if t["bench"] == "tts_speed":
            md.append(f"- Kokoro {t['variant']} ({t['voice']}): RTF {t['rtf']}, median sentence latency "
                      f"{t['median_sentence_latency_s']} s, load+first {t['load_and_first_s']} s, peak RSS {t['peak_rss_mb']} MB "
                      f"(load avg {t.get('loadavg_1m')})")
    md += ["", "### TTS -> STT round trip (10 IAST sentences, Kokoro af_heart -> faster-whisper)", "",
           "| pronunciation | STT vocab prompt | term exact | term same-sound | missed |", "|---|---|---|---|---|"]
    for t in out["tts"]:
        if t["bench"] == "tts_stt_roundtrip":
            md.append(f"| {t['pronunciation']} | {'on' if t['stt_vocab_prompt'] else 'off'} | {t['term_exact_acc']} | "
                      f"{t['term_phonetic_acc']} | {', '.join(t['missed'])} |")
    md += ["", "### Hindi / Gujarati TTS intelligibility (Kokoro hf_alpha -> Whisper, CER)", ""]
    for t in out["tts"]:
        if t["bench"] == "indic_tts_intelligibility":
            md.append(f"- {t['lang']} via {t['route']}: CER {t['cer']}, WER {t['wer']} (n={t['n']}, STT {t['stt_model']}, TTS RTF {t['tts_rtf']})")
    md += ["", "## Browser formats, long dictation, code-switching", ""]
    for f in out["formats"]:
        if f["bench"] == "browser_formats":
            for name, d in f["summary"].items():
                md.append(f"- {name}: decoded {d['ok']}/{d['n']}, mean WER vs 16 kHz wav transcript {d['mean_wer_vs_wav']}")
        elif f["bench"] == "long_dictation":
            md.append(f"- Long dictation ({f['audio_s']} s webm/opus with pauses {f['pauses_s']} s, {f['model']}): "
                      f"WER {f['wer']}, ref words {f['ref_words']} / hyp words {f['hyp_words']}, RTF {f['rtf']}, language {f['language']}")
        elif f["bench"] == "code_switch":
            md.append(f"- Code-switch {f['order']} ({f['model']}): language chosen `{f['language_chosen']}`; "
                      f"output: {f['text'][:200]}")
    (HERE / "results.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
