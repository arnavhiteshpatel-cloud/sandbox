# Voice benchmark results (2026-12-04 02:58)

**Hardware:** Linux x86_64 container, 4 shared vCPUs (Xeon 2.3 GHz, AVX-512), heavily contended (load average 6-12 from other jobs); 15 GB RAM. CPU only. Apple Silicon NOT measured.

**STT decoding:** faster-whisper 1.2.1, int8, greedy (beam 1), temperature fallback (0, 0.4, 0.8), Silero VAD, word timestamps

## Speech-to-text

| model | vocab prompt | set | n | audio s | WER | CER | term acc (exact / same-sound) | lang-id | RTF | peak RSS MB | flag precision / recall |
|---|---|---|---|---|---|---|---|---|---|---|---|
| large-v3-turbo | on | fleurs_en_us | 10 | 91.0 | 0.047 | 0.025 |  | 1.0 | 2.367 | 2047.5 | 0.5 / 0.125 |
| large-v3-turbo | on | fleurs_hi_in | 10 | 113.6 | 0.315 | 0.096 |  | 1.0 | 2.663 | 2216.3 |  |
| large-v3-turbo | on | fleurs_gu_in | 10 | 107.4 | 1.111 | 0.891 |  | 0.0 | 2.614 | 2216.3 |  |
| large-v3-turbo | on | synthetic | 24 | 83.0 | 0.033 | 0.006 | 0.94 / 0.96 (n=69) | 1.0 | 7.236 | 2026.0 | 1.0 / 0.167 |

Terms never recognised (same-sound match) in the synthetic set:

- large-v3-turbo (prompt on): Nachiketa, Samkhya, Sanjaya

## Text-to-speech


### TTS -> STT round trip (10 IAST sentences, Kokoro af_heart -> faster-whisper)

| pronunciation | STT vocab prompt | term exact | term same-sound | missed |
|---|---|---|---|---|

### Hindi / Gujarati TTS intelligibility (Kokoro hf_alpha -> Whisper, CER)


## Browser formats, long dictation, code-switching

