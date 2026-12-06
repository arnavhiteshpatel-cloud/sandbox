# Hardware report: Ananta on Apple Silicon Macs

**Status (2026-12-05): no measurement on a Mac exists yet.** Ananta was built and tested in a Linux container (4
CPU cores, no GPU). Nobody on the team has run it on a Mac or an iPhone. This page keeps three kinds of numbers
apart:

- **MEASURED**: taken on a real Mac with `scripts/validate_mac.sh` (`ananta validate-hardware`). There are none
  yet. The section is a template to fill in from the reports people send back.
- **ESTIMATED**: derived from published community measurements and model sizes (cited), using the method in
  `docs/phase2/research/MODELS.md` §1.4. These are what the installer currently uses to decide what fits.
- **UNKNOWN**: questions that only a Mac can answer.

Evidence tags follow MODELS.md: [R] reported by a cited source, [E] our estimate, [U] unverified or single source.

---

## 1. MEASURED

### 1.1 On a Mac

None. The table below is the template. Each row comes from one `hardware-report-*.json`; the field names are those
in that file.

| Mac (chip, GPU cores, RAM) | macOS | Ollama | Model, num_ctx | Cold load (s) `llm.load_s` | Prompt processing tok/s at ~1k / 4k / 8k / 16k `llm.runs[].pp_tok_s` | Generation tok/s `llm.runs[].tg_tok_s` | On GPU `llm.gpu.gpu_fraction` | JSON valid `llm.json_schema_ok` | Peak Ollama RSS GB `memory.peak_ollama_rss_gb` | Peak system used GB `memory.peak_used_gb_approx` | Swap-outs `memory.swapouts_during_run` | Guide turn: first word / total (s) `guide_turn.ttft_s` / `total_s` | Hybrid search median ms `search.hybrid_search_ms.median` | TTS / STT warm (s) `voice.tts_warm_s` / `stt_warm_s` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| *(no reports yet)* | | | | | | | | | | | | | | |

How to read a report:

- **Peak Ollama RSS** is the resident memory of Ollama's processes from `ps`. Whether Metal buffers count towards
  it on Apple Silicon is UNKNOWN (§3), so also look at `llm.gpu.size_vram_gb`, which is Ollama's own figure.
- **System memory in use** is computed from `vm_stat` like Activity Monitor's "Memory Used": app memory (anonymous
  pages minus purgeable) plus wired plus compressed. It is approximate.
- **gpu_fraction = 1.0** is `ollama ps` saying "100% GPU". Anything less means part of the model runs on the CPU.
  The fix is then a smaller context or model.

### 1.2 In the Linux container (not Mac measurements)

| What | Result | Meaning for the Mac |
|---|---|---|
| `tests/test_hardware.py` (21 tests) | pass | Parsers, tier choice, fit refusal, installer checks and the report writer behave as designed on **illustrative** `sysctl`, `vm_stat`, `system_profiler`, `memory_pressure` and `ps` output. Says nothing about speed or memory on a Mac. |
| `test_validation_measures_and_writes_a_report_without_network` | pass | The validation run talks only to 127.0.0.1 (fake Ollama and Ananta servers; all other connections blocked) and writes the JSON and Markdown report. |
| `test_a_guide_turn_runs_with_the_network_blocked` | pass | A full guide turn (with a stand-in for Ollama on 127.0.0.1) and the library work with no network. |
| `bash -n` on both `.command` files and `scripts/validate_mac.sh` | pass | Syntax only. `shellcheck` was not available here. |

## 2. ESTIMATED

### 2.1 What fits: estimated peak memory against the GPU budget

The estimate is computed by `ananta/hardware.py`:

```
peak = download size (GB → GiB) + KV cache (fixed + per-1k-tokens × num_ctx/1000) + 0.8 GiB runtime overhead
```

- The model sizes come from Ollama's tags pages, and the KV figures from MODELS.md §1.4.
- The **GPU budget** is taken as 71% of RAM up to 31 GB and 75% above that. Reports for 24 GB Macs put it at
  about 17.2–17.8 GiB [U] ([kartit.net](https://www.kartit.net/blog/qwen38-27b-24gb-macbook/)); the 75% figure
  is from [mlx-lm #883](https://github.com/ml-explore/mlx-lm/issues/883) [U].
- A model is **refused** when its peak exceeds the budget, or when peak plus Ananta's own memory exceeds RAM.

| RAM | Model (profile) | num_ctx | Estimated peak (GiB) [E] | GPU budget (GiB) [E] | Verdict |
|---|---|---|---|---|---|
| 8 | qwen3.5:4b-q4_K_M (balanced) | 8k | 4.6 | 5.7 | fits, tight (little left for other apps) |
| 16 | gemma4:12b-nvfp4 (balanced) | 16k | 8.6 | 11.4 | fits |
| 16 | gemma4:26b-a4b-it-qat | 16k | 16.2 | 11.4 | **refused** |
| 24 | gemma4:26b-a4b-it-qat (balanced) | 16k | 16.2 | 17.0 | fits, about 0.8 GiB headroom |
| 24 | gemma4:26b-a4b-it-qat (quality) | 32k | 16.6 | 17.0 | fits, about 0.4 GiB headroom |
| 32 | gemma4:26b-a4b-it-qat (balanced) | 32k | 16.6 | 24.0 | fits |
| 36 | gemma4:26b-a4b-it-qat (balanced) | 32k | 16.6 | 27.0 | fits |
| 36 | gemma4:31b-it-qat (evaluate only) | 32k | 22.0 | 27.0 | fits; offered only if prompt processing ≥ 400 tok/s is measured |

Cross-check with the one community measurement of the same weights:

- Gemma 4 26B-A4B QAT 4-bit (MLX, via oMLX) on a 24 GB M4 Pro peaked at **15.2 GB at 16k** and **16.0 GB at 32k**
  [R] ([oMLX vh66y34m](https://omlx.ai/benchmarks/performance/vh66y34m)).
- Our GGUF estimate is about 1 GB higher. That is deliberate: Ollama's GGUF tag is 16 GB, and the GGUF build's
  peak has not been measured.

### 2.2 Speed (community measurements, MLX via oMLX, 16k context) [R]

Source: MODELS.md §1.2.

| Mac | Model | Prompt processing tok/s | Generation tok/s |
|---|---|---|---|
| M4 Pro (16-core GPU), 24 GB | Gemma 4 26B-A4B QAT 4-bit | 590.1 (32k: 530.0) | 32.8 (32k: 21.6) |
| M4 Pro (20-core GPU), 24 GB | Gemma 4 12B 4-bit | 235.2 | 29.2 |
| M4 (10-core GPU), 32 GB | Gemma 4 26B-A4B oQ4e-mtp | 352.3 | 22.9 |
| M4 Max (32-core GPU), 36 GB | Gemma 4 26B-A4B 4-bit | 790.7 | 46.1 |
| M4 Max (32-core GPU), 36 GB | Gemma 4 31B 4-bit | 153.5 | 16.7 |
| M5 Max (32-core GPU), 36 GB | Gemma 4 31B oQ4e-mtp | 607.8 | 35.8 |

These are MLX numbers. Ananta's default tag is the **GGUF** build run by Ollama's llama.cpp engine. On the same
weights, servers were within ±3–11% of each other in prefill in one comparison [R] (Mozilla.ai, MODELS.md §2).
The GGUF figure on these Macs is not measured.

### 2.3 One guide turn [E]

From MODELS.md §1.2:

- **Gemma 4 26B-A4B on a 24 GB M4 Pro:**
  - UNDERSTAND (3k tokens in, 300 out): about 5 s + 7 s;
  - COMPOSE (8k in, 500 out): about 14 s + 12 s;
  - about **40 s per turn**, and about 60 s with the `deep` self-review.
  - Time to the first word of the reply is roughly UNDERSTAND plus retrieval plus the COMPOSE prefill: about
    25–30 s [E].
- **Base M4:** roughly double these times.
- **12B on the same M4 Pro:** about 36 s for the COMPOSE prefill alone.

These estimates predate Phase II and count two model calls. Phase II adds a PLAN call every turn (up to 900 output
tokens, roughly 10–30 s more at the speeds in §2.2 [E]) and extra calls in long conversations (fact extraction and
summaries; `docs/MAINTENANCE.md`, "Orchestration" and "Conversation memory"). For scale only, on the 4-core Linux
container (not a Mac) a Phase II 12B turn took 23–29 minutes and a Phase I 26B-proxy turn a median of about 8½
minutes (EXPERIMENTS E-orch-2/3; FINISH_EVALUATION.md §1).

### 2.4 Search and speech

- **Query embedding (multilingual-e5-base):** measured at about 35 ms per query **on the Linux container's 4-core
  Xeon CPU** [M, container, `config/model_tiers.json`]. The Mac figure is not measured; it is expected to be no
  slower [E].
- **Speech (mlx-whisper large-v3-turbo, Kokoro):** no latency figure on a Mac is known to us. UNKNOWN.

## 3. UNKNOWN (needs a Mac)

1. The real Metal working-set limit on each Mac size. The 71–75% figures are assumptions, and a few hundred MB
   decide whether the 26B fits a 24 GB Mac at 32k.
2. The real peak memory of `gemma4:26b-a4b-it-qat` (GGUF) in Ollama 0.40.21 at 16k and 32k, and whether `ollama ps`
   shows 100% GPU on a 24 GB Mac with Ananta, the search model and the speech model loaded.
3. Whether Ollama's MLX runner (`gemma4:26b-nvfp4`) enforces JSON schemas, and whether it is faster than the GGUF
   on these chips (MODELS.md §2, [U]).
4. GGUF prompt-processing and generation speed in Ollama for the 26B and the 12B on M1–M5 chips.
5. Time to first token and total time of a real guide turn, at 16k and 32k, in standard and deep mode.
6. Speech recognition and speech synthesis latency on the Mac, and their memory next to the 26B on 24 GB.
7. Whether `ps` RSS reflects Metal (GPU) allocations on Apple Silicon. The report records `ollama ps`'s
   `size_vram` too.
8. That the installer works end to end on macOS 14 and 15:
   - the Gatekeeper prompts;
   - `system_profiler -json` field names on each macOS version;
   - Ollama's signature check;
   - `uv sync --extra voice-mac`;
   - the launchd service.
9. iPhone behaviour:
   - whether iOS enforces the certificate's name constraints;
   - the home-screen app;
   - the microphone over the LAN;
   - the optional Tailscale route.

## 4. How to add a measurement

1. On the Mac: `bash ~/Library/Application\ Support/Ananta/app/scripts/validate_mac.sh`.
2. Send `~/Library/Application Support/Ananta/reports/hardware-report-*.json` and `.md`. They hold no
   conversation text, names or paths.
3. Maintainer:
   - add a row to §1.1;
   - if the measured peak or speed contradicts §2, correct `config/model_tiers.json` (`download_gb`, the
     `kv_*_est` fields, `memory_model.gpu_budget_fraction`, a tier's `default_model` or its `profiles`);
   - note the change and the report it came from.
