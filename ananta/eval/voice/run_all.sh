#!/usr/bin/env bash
# The voice benchmark exactly as run for README/results.json (CPU, faster-whisper int8, greedy).
# Took ~2 h on a contended 4-vCPU Linux box.  Audio lives in $ANANTA_VOICE_BENCH
# (default /home/user/ananta-data/voice-bench), models in $ANANTA_HOME/models/voice; nothing
# large is written into the repo.
set -u
cd "$(dirname "$0")"
export ANANTA_HOME="${ANANTA_HOME:-/home/user/ananta-data}"
python3 fetch_fleurs.py --langs en_us hi_in gu_in --n 10          # ~20 MB streamed, CC BY 4.0
python3 make_synthetic.py --voices af_heart bm_george             # SYNTHETIC test speech
# A. default configuration: vocabulary prompt on, language auto-detected among en/hi/gu
python3 bench_stt.py --auto-lang --models large-v3-turbo --sets fleurs_en_us fleurs_hi_in fleurs_gu_in
python3 bench_stt.py --auto-lang --models large-v3-turbo --sets synthetic --voices af_heart
python3 bench_stt.py --auto-lang --models small --sets fleurs_en_us fleurs_hi_in synthetic --voices af_heart
python3 bench_stt.py --auto-lang --models small --sets fleurs_gu_in --limit 3
python3 bench_stt.py --auto-lang --models tiny --sets fleurs_en_us synthetic --voices af_heart
# B. ablation: vocabulary prompt off
python3 bench_stt.py --auto-lang --no-prompt --models large-v3-turbo --sets synthetic --voices af_heart
python3 bench_stt.py --auto-lang --no-prompt --models small --sets synthetic --voices af_heart
python3 bench_stt.py --auto-lang --no-prompt --models large-v3-turbo --sets fleurs_hi_in --limit 5
# C. TTS speed, TTS->STT round trip, Hindi/Gujarati TTS intelligibility
python3 bench_tts.py speed
python3 bench_tts.py roundtrip --stt-model large-v3-turbo
python3 bench_tts.py indic --stt-model large-v3-turbo --n 4
# D. browser formats (tiny), long dictation with pauses (small), English/Hindi code-switching (turbo)
python3 bench_formats.py --model small --mixed-model large-v3-turbo --format-model tiny
python3 summarize.py
