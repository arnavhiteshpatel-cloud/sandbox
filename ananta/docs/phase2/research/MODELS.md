# Phase II: local models and inference research

**Date:** 2026-12-05 · **Team:** Local model research (Phase II, wave 0) · **Scope:** Apple Silicon Macs with 24–36 GB unified memory, $0 running cost.
**Inputs read:** `config/model_tiers.json` (2026-12-04), `docs/research/MODELS_AND_VOICE.md`, `docs/AI_REPORT.md` §3 and §5.1.
**Companion:** `TERMS_REVIEW.md` (Anthropic terms, model licenses).

**Evidence tags** (same as Phase I):
- **[M]** measured by us in this container;
- **[R]** reported by a cited source;
- **[E]** our estimate, method shown;
- **[U]** unverified: single community source, search snippet, or conflicting sources.

No model was run on a Mac by us. The Mac speed figures are community measurements (mostly the oMLX public benchmark database, which records chip, RAM, quant, context, prefill, decode and peak memory per run). Treat them as indicative. They vary with the oMLX version, the quant, and whether multi-token prediction (MTP) was on.

---

## 0. Summary

1. **24 GB Macs: switch the default from Gemma 4 12B (dense) to Gemma 4 26B-A4B (MoE, 3.8B active) at QAT 4-bit.**
   - The 2026-12-04 table kept 24 GB Macs on the 12B, arguing that the 16 GB 26B "would fill the whole GPU budget". Community measurements contradict this. On a 24 GB M4 Pro, Gemma 4 26B-A4B QAT 4-bit peaked at **15.2 GB at 16k context and 16.0 GB at 32k** [R]. Metal's default working-set limit on 24 GB machines is reported as about 17.2–17.8 GiB [U].
   - Speed: prefill was **590 tok/s against 212–235 tok/s** for the 12B on M4 Pro-class chips, and decode 33 versus 24–29 tok/s at 16k [R]. Our 6–10k-token compose prompt would wait about 13 s for the first token instead of about 36 s [E].
   - Quality: modestly higher than the 12B on the published signals that matter here. MMMLU (multilingual) 86.3 versus 83.4. EQ-Bench 3 (empathy, judged) 1455 versus 1416 Elo. Long-context recall (MRCR) is the same: 44.1 versus 43.4 [R].
   - Do not expect it to close the 48 → 83 gap to the Claude reference. It must still pass the benchmark gate (§1.6).
2. **32–36 GB Macs: keep Gemma 4 26B-A4B as the default**, with 32k context and voice models resident.
   - **Quality option:** Gemma 4 31B (dense, 19 GB). It has the best evidence of any local model for empathy and for Indic languages (§1.3), but prefill is only 60–165 tok/s on M1–M4 Max chips. Offer it only where the installer measures fast prefill (≥ 400 tok/s, e.g. M5 Max: 608 tok/s) [R].
   - **New candidate: Qwen4-35B-A3B** (Apache-2.0, released **2026-12-04**). It tops Artificial Analysis's 4–40B open-weights ranking [R] and runs on 32–36 GB Macs through oMLX at 20–23 GB peak [R].
     - Its Ollama library tags are 36–37 GB, because they include about 20 B of n-gram ("Engram/PLE") embedding parameters [R], so it is **not installable through Ollama on these Macs today**.
     - There is no empathy or Indic evidence for it yet. Evaluate it; do not make it the default.
3. **Indic specialist (Sarvam-30B): do not promote.**
   - On L3Cube-IndicQuest v2, Gemma 4 31B beats Sarvam-30B in every Indic language: Hindi 66.9 vs 38.6, Gujarati 58.1 vs 40.7, Sanskrit 59.1 vs 35.3 [R].
   - On MILU, Gemma 4 26B also scores above Sarvam-30B [R, read from a figure].
   - Sarvam's GGUF also needs an architecture (`sarvam_moe`) whose Ollama support is unconfirmed [U].
4. **Framework: keep Ollama (≥ 0.40.21) as the default runtime.**
   - On the same weights, servers differ by only ±3–11% in prefill [R]. Ollama gives the simplest no-account install, JSON-schema `format`, an MLX engine with conversation snapshots, and MTP drafting.
   - **Fallbacks:** `llama-server` (llama.cpp) for GGUF models Ollama cannot load and for guaranteed grammar-constrained JSON. **oMLX** (Apache-2.0) as the speed path and the only practical route to Qwen4 on 32–36 GB.
   - LM Studio is free for personal and internal-business use but closed source and not redistributable, so Ananta cannot bundle it.
5. **What we can test in this container** (4 cores, 15 GB RAM, about 18 GB free disk): see §3.
   - **Gemma 4 26B-A4B** as a lower quant of the same weights: `UD-IQ3_S`, 11.29 GB.
   - **MiniCPM5-15B-A2.5B** `Q4_K_M`, 9.12 GB.
   - **Qwen3.6-35B-A3B** `UD-IQ2_M`, 11.52 GB: a family proxy for Qwen4.
   - **gpt-oss-20b** `MXFP4`, 12.11 GB: the same weights as on a Mac.
   - Qwen4-35B-A3B cannot be tested here: its smallest file set is 21.3 GB.
6. **Biggest wins beyond model choice** (§4):
   - Use the deterministic verifier as *external* feedback for one revise pass. Unaided self-critique is unreliable.
   - Order prompts so static text comes first and is cached.
   - Keep the case-file JSON schema small, with a free-text reasoning field first.
   - Do not quantize the KV cache: for these architectures it is under 1 GB at 32k.

---

## 1. Model shortlist for 24 GB and 32–36 GB Macs

### 1.1 Shortlist table

Sizes are download sizes. "Mac peak" is the community-measured peak process memory at 16k context from oMLX (entry linked) unless marked [E]. KV cache is computed from each model's `config.json` at f16 (method in §1.4).

| Model (license) | Type, total / active | Quant options (size) | Mac peak memory at 16k (measured) | KV f16 at 16k / 32k [E] | Thinking control | Verdict |
|---|---|---|---|---|---|---|
| **Gemma 4 26B-A4B-it** (Apache-2.0) | MoE, 25.2B / 3.8B (8 of 128 experts + 1 shared) | Ollama `gemma4:26b-a4b-it-qat` 16 GB (GGUF), `gemma4:26b-nvfp4` 16 GB (MLX), `gemma4:26b-mlx` 18 GB, `-q4_K_M` 18 GB, `gemma4:26b-mxfp8` 29 GB, `-q8_0` 28 GB. HF: `unsloth/gemma-4-26B-A4B-it-qat-GGUF` UD-Q4_K_XL 14.25 GB; `unsloth/gemma-4-26B-A4B-it-GGUF` Q3 to Q8 (10.0–27.6 GB); `mlx-community/gemma-4-26b-a4b-it-4bit/-8bit` | 15.2 GB on 24 GB M4 Pro (QAT 4-bit); 16.0 GB at 32k ([oMLX](https://omlx.ai/benchmarks/performance/vh66y34m)) | 0.55 / 0.88 GB | Off by default; on if the system prompt starts with `<\|think\|>`. Emits an empty thought block when off ([HF](https://huggingface.co/google/gemma-4-26B-A4B-it)) | **Default for 24 GB and 32–36 GB** |
| **Gemma 4 12B-it** (Apache-2.0) | Dense 12B | `gemma4:12b-nvfp4` 7.7 GB, `gemma4:12b-it-qat` 7.2 GB, `-mxfp8` 13 GB, `-q8_0` 13 GB | 8.3 GB on 24 GB M4 Pro ([oMLX](https://omlx.ai/benchmarks/performance/ua1e8j1c)) | 0.60 / 0.88 GB | Same as 26B | Current default (48/100). Keep as the 16 GB default and the 24 GB fallback |
| **Gemma 4 31B-it** (Apache-2.0) | Dense 30.7B | `gemma4:31b-it-qat` 19 GB, `gemma4:31b-nvfp4` 19 GB, `-mxfp8` 34 GB | ≈ 22–24 GB [E: 19 GB weights + KV + about 1 GB] | 2.2 / 3.5 GB (upper bound) | Same | Quality option for 36 GB Max/M5-class chips only |
| **Qwen4-35B-A3B** (Apache-2.0, released 2026-12-04) | MoE, 35B / about 3.8B active, plus about 20.5B n-gram embedding params (56B total in BF16) ([HF blog](https://huggingface.co/blog/qwen4)) | Ollama `qwen4:35b-a3b` 36–37 GB, `-nvfp4` 36 GB ([Ollama](https://ollama.com/library/qwen4)). Unsloth: main shard plus a fixed 11.52 GB n-gram shard, e.g. UD-IQ3_XXS 17.21 + 11.52 GB, UD-Q4_K_M 23.66 + 11.52 GB ([HF API](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF)). oMLX "oQ" quants are much smaller | 20.3 GB on 36 GB M3 Pro (4-bit text) ([oMLX](https://omlx.ai/benchmarks/performance/ast9ffpa)); 18.6 GB on 24 GB M4 (3-bit) ([oMLX](https://omlx.ai/benchmarks/performance/bv82lb5h)) | 0.34 / 0.67 GB (10 of 40 layers are full attention) | `reasoning_effort` = `xhigh`/`high` (default)/`low`/`off`; `enable_thinking=false` is the same as `off` ([HF](https://huggingface.co/Qwen/Qwen4-35B-A3B)) | **Evaluate** on 32–36 GB via oMLX |
| **Qwen3.6-35B-A3B** (Apache-2.0) | MoE, 35B / 3B (hybrid DeltaNet) | `qwen3.6:35b-a3b-nvfp4` 23 GB, `-q4_K_M` 24 GB, `-mxfp8` 38 GB; unsloth UD-IQ2_M 11.52 to UD-IQ4_XS 17.73 GB | 19.9 GB on 32 GB M5 (4-bit) ([oMLX](https://omlx.ai/benchmarks/performance/cv2qtcjl)) | 0.34 / 0.67 GB | `enable_thinking=false` ([HF](https://huggingface.co/Qwen/Qwen3.6-35B-A3B)) | Superseded by Qwen4. Useful only as a CPU-testable proxy |
| **MiniCPM5-15B-A2.5B** (Apache-2.0) | MoE, 15B / 2.5B (16 + 1 of 160 experts) | `openbmb/MiniCPM5-15B-A2.5B-GGUF` Q4_K_M 9.12 GB, Q8_0 15.97 GB | Not found | 0.47 / 0.94 GB | `enable_thinking: false` ([HF](https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B-GGUF)) | 24 GB alternate and router candidate. English/Chinese only |
| **gpt-oss-20b** (Apache-2.0 + short usage policy) | MoE, 21B / 3.6B | `gpt-oss:20b` 14 GB; `ggml-org/gpt-oss-20b-GGUF` MXFP4 12.11 GB | Not logged | 0.40 / 0.80 GB | Effort low/medium/high; cannot be fully off | Not recommended: weak on empathy (EQ-Bench 3: 985) and "mostly English" |
| **Sarvam-30B** (Apache-2.0) | MoE, about 32B / 2.4B | `sarvamai/sarvam-30b-gguf` Q4_K_M, 6 split files, 19.6 GB; community Q2_K 12.16 GB | Not found | 0.32 / 0.64 GB | `enable_thinking`; emits long reasoning [U] | Indic specialist, but measured below Gemma 4 (§1.3). Optional |
| **Inkling 2 Mini** (Apache-2.0 + model AUP) | Looped MoE, 26.4B / 3.4B (5.4B effective) | `inkling-2-mini:26b-a5b` 19–20 GB, `-nvfp4` 20 GB | (16k, M4 32 GB: 248.9 PP / 15.7 TG) | n/a | Minimum effort "does not fully disable reasoning" ([HF](https://huggingface.co/thinkingmachines/Inkling-2-Mini)) | Not recommended: the card warns of lower quality outside English, confident errors and cautious mental-health replies |
| Qwen3.8-27B (Apache-2.0) | Dense 27B, hybrid | `qwen3.8:27b-nvfp4` 18 GB, `-q4_K_M` 18 GB | n/a | 1.0 / 2.1 GB | `reasoning_effort` | Too slow for long prompts on non-M5 chips (141–208 PP on M4 Max) |
| Muse Glimmer 30B (Apache-2.0) | Dense 29.8B | About 18 GB at 4-bit ([previous report](../../research/MODELS_AND_VOICE.md)) | n/a | n/a | Set in the system prompt | Strong Indic chat (below), but dense and slow. Not shortlisted |

Ollama tag sizes are from the tags pages for [gemma4](https://ollama.com/library/gemma4/tags), [qwen3.6](https://ollama.com/library/qwen3.6/tags), [qwen3.8](https://ollama.com/library/qwen3.8/tags), [qwen4](https://ollama.com/library/qwen4), [gpt-oss](https://ollama.com/library/gpt-oss/tags) and [inkling-2-mini](https://ollama.com/library/inkling-2-mini/tags), all fetched 2026-12-05. HF file sizes come from the HF tree API for each repo, fetched 2026-12-05.

### 1.2 Measured speed on M-series chips (community, oMLX, 16k-token context)

PP is prefill (prompt processing) and TG is decode; both in tok/s. All rows are MLX via oMLX unless stated. Filter queries used:
- [Gemma 4 26B](https://omlx.ai/benchmarks?model=gemma-4-26b&context=16384&hide_specprefill=1&memory_min=20&memory_max=40)
- [Gemma 4 12B](https://omlx.ai/benchmarks?model=gemma-4-12b&context=16384&hide_specprefill=1&memory_min=20&memory_max=40)
- [Qwen4](https://omlx.ai/benchmarks?model=qwen4-35b&context=16384&hide_specprefill=1&memory_min=20&memory_max=40)
- [Qwen3.6](https://omlx.ai/benchmarks?model=qwen3.6-35b&context=16384&hide_specprefill=1&memory_min=20&memory_max=40)
- [Gemma 4 31B](https://omlx.ai/benchmarks?model=gemma-4-31b&context=16384&hide_specprefill=1&memory_min=20&memory_max=40)
- [gpt-oss-20b](https://omlx.ai/benchmarks?model=gpt-oss-20b&context=16384&hide_specprefill=1&memory_min=20&memory_max=40)
- [Qwen3.8-27B](https://omlx.ai/benchmarks?model=qwen3.8-27b&context=16384&hide_specprefill=1&memory_min=20&memory_max=40)

"mtp" in a model name means multi-token-prediction drafting was on, which raises decode but not prefill.

**24 GB machines**

| Chip (GPU cores), RAM | Model and quant | PP | TG | Peak mem | Source |
|---|---|---|---|---|---|
| M4 Pro (16c), 24 GB | Gemma 4 26B-A4B QAT 4-bit | **590.1** (1k: 638.9; 32k: 530.0) | 32.8 (1k: 62.6; 32k: 21.6) | 15.2 GB (32k: 16.0) | [vh66y34m](https://omlx.ai/benchmarks/performance/vh66y34m) |
| M4 Pro (20c), 24 GB | Gemma 4 12B 4-bit | 235.2 | 29.2 | 8.3 GB | [ua1e8j1c](https://omlx.ai/benchmarks/performance/ua1e8j1c) |
| M4 Pro (16c), 24 GB | Gemma 4 12B oQ4e-mtp | 212.2 | 24.5 | 9.5 GB | [lgm7c31s](https://omlx.ai/benchmarks/performance/lgm7c31s) |
| M5 Pro (16c), 24 GB | Gemma 4 26B-A4B QAT mxfp4 (expert offload 0.85, 4-bit KV) | 1,318 | 43.4 | 12.8 GB | [le3r904q](https://omlx.ai/benchmarks/performance/le3r904q) |
| M5 Pro (20c), 24 GB | Gemma 4 12B QAT 4-bit | 997.3 | 51.1 | n/a | list above |
| M4 (10c), 24 GB | Qwen4-35B-A3B oQ3e-mtp | 250.3 | 33.2 | 18.6 GB | [bv82lb5h](https://omlx.ai/benchmarks/performance/bv82lb5h) |
| M5 Pro (16c), 24 GB | Qwen4-35B-A3B oQ4e-mtp | 947.6 | 22.0 | n/a | list above |
| M4 Pro (20c), 24 GB | gpt-oss-20b MXFP4-Q8 | 702.6 | 23.3 | n/a | list above |
| M4 (10c), 24 GB | gpt-oss-20b MXFP4-Q8 | 377.9 | 30.7 | n/a | list above |

**32–36 GB machines**

| Chip, RAM | Model and quant | PP | TG | Peak mem | Source |
|---|---|---|---|---|---|
| M4 (10c), 32 GB | Gemma 4 26B-A4B oQ4e-mtp | 352.3 | 22.9 | 17.6 GB | [d7q7soc5](https://omlx.ai/benchmarks/performance/d7q7soc5) |
| M3 Max (30c), 36 GB | Gemma 4 26B-A4B oQ4e-mtp | 780.7 | 57.7 | n/a | list |
| M4 Max (32c), 36 GB | Gemma 4 26B-A4B 4-bit | 790.7 | 46.1 | n/a | list |
| M3 Pro (18c), 36 GB | Gemma 4 12B QAT 4-bit | 202.4 | 11.2 | 12.1 GB | [dd4853f6](https://omlx.ai/benchmarks/performance/dd4853f6) |
| M5 Max (32c), 36 GB | Gemma 4 31B oQ4e-mtp | 607.8 | 35.8 | n/a | list |
| M4 Max (32c), 36 GB | Gemma 4 31B 4-bit | 153.5 | 16.7 | n/a | list |
| M3 Max (30c), 36 GB / M1 Max, 32 GB | Gemma 4 31B 3.5-bit / 4-bit | 66.0 / 61.5 | 8.3 / 8.9 | n/a | list |
| M3 Pro (18c), 36 GB | Qwen4-35B-A3B 4-bit (text) | 608.8 (32k: 631.7) | 43.1 | 20.3 GB | [ast9ffpa](https://omlx.ai/benchmarks/performance/ast9ffpa) |
| M5 Max (32c), 36 GB | Qwen4-35B-A3B oQ4e-mtp, 4-bit KV | 4,349 | 153.4 | 22.7 GB | [r2nja8he](https://omlx.ai/benchmarks/performance/r2nja8he) |
| M1 Pro (16c), 32 GB | Qwen4-35B-A3B oQ4e-mtp | 422.2 | 36.7 | n/a | list |
| M5 (10c), 32 GB | Qwen3.6-35B-A3B 4-bit, 8-bit KV | 1,318 | 53.5 | 19.9 GB | [cv2qtcjl](https://omlx.ai/benchmarks/performance/cv2qtcjl) |
| M1 Pro (14c), 32 GB | Qwen3.6-35B-A3B 4-bit | 306.9 | 46.3 | n/a | list |
| M4 Max (32c), 36 GB | Qwen3.8-27B 4-bit | 165.3 | 18.7 | n/a | list |
| M4 (10c), 32 GB | Inkling-2-Mini oQ4e-mtp | 248.9 | 15.7 | n/a | [list](https://omlx.ai/benchmarks?model=inkling-2-mini&context=16384&hide_specprefill=1&memory_min=20&memory_max=40) |

**Other reference points [R]:**
- M4 Pro 48 GB, Qwen3.6-35B-A3B 4-bit, MLX server: prefill about 869 tok/s at 4k and 773 at 16k. A non-MLX Metal engine reached 439/400 ([TensorFold #5430](https://github.com/ashhart/TensorFold/issues/5430)).
- Gemma 4 26B-A4B Q4_K_M on M2 Ultra with llama.cpp Metal: pp512 about 1,467, tg128 about 85 ([llama.cpp #29134](https://github.com/ggml-org/llama.cpp/issues/29134), from a search snippet) [U].

**What this means for one Ananta turn [E]:**
- **Gemma 4 26B-A4B on a 24 GB M4 Pro** (590 PP, 33–53 TG):
  - understand call: 3k tokens in, 300 out ≈ 5 s + 7 s;
  - compose call: 8k in, 500 out ≈ 14 s + 12 s;
  - total ≈ **40 s** with two calls, ≈ 60 s with critique and revise.
- **Gemma 4 12B on the same chip** (≈ 220 PP): the compose prefill alone takes ≈ 36 s.
- **Base M4 (24–32 GB):** roughly double those times.
- **M5-class chips:** roughly 2–3× faster prefill than the same-tier M4.

### 1.3 Quality evidence relevant to Ananta

| Model | MMMLU (multilingual knowledge) | Instruction following | EQ-Bench 3 Elo (empathy; Claude Opus 4.6 = 1712) | Indic evidence | Long context |
|---|---|---|---|---|---|
| Gemma 4 12B | 83.4 | n/a | 1415.6 | n/a | MRCR v2 128k 43.4 |
| **Gemma 4 26B-A4B** | **86.3** | IFBench (prompt-level, loose) 72 | **1454.6** | MILU: above Sarvam-30B (≈ 82–84 vs ≈ 72–73, read from a chart) [R/U] | MRCR 44.1 |
| Gemma 4 31B | 88.4 | Indic IFEval 1.5 prompt-strict 84.96 | 1463.5; EQ-Bench 4: 1110 (vs Qwen3.6-27B 1015) | IndicQuest v2: Hi 66.9, Gu 58.1, Sa 59.1 (Sarvam-30B: 38.6 / 40.7 / 35.3). MILU-1.5: 87.63. Indic Alpaca-Eval language quality 4.92/5 | MRCR 66.4 |
| Qwen3.5-35B-A3B (closest published proxy for Qwen3.6/4) | 85.2 (INCLUDE 79.7, WMT24++ 76.3) | IFEval 91.9, IFBench 70.2 | not listed (Qwen3.5-397B: 1450.6) | 201 languages claimed | AA-LCR 58.5 |
| Qwen4-35B-A3B | not published in text form | not published in text form | not listed | none found | 1M context; GPQA-D 86.9 |
| MiniCPM5-15B-A2.5B | n/a | IFBench 64.3, Multi-IF 80.7 | not listed | English and Chinese only | AA-LCR 76.0, LongBench v2 51.1 |
| gpt-oss-20b | n/a | n/a | **985.0** | MILU 73.7 (Sarvam card) | n/a |
| Sarvam-30B | n/a | n/a | not listed | MILU 76.8 (own card); IndicQuest v2 overall 48.7 | 64k tested |
| Muse Glimmer 30B (dense) | n/a | Indic IFEval 1.5 prompt-strict 85.34 | not listed | Indic Alpaca-Eval language quality 4.84 | n/a |

Sources:
- Gemma: [26B card](https://huggingface.co/google/gemma-4-26B-A4B-it).
- EQ-Bench 3: [eqbench.com](https://eqbench.com/eqbench3.html) (data file `eqbench3.js`). EQ-Bench 4: [eqbench.com](https://eqbench.com/index.html) (data generated 2026-10-24).
- IndicQuest v2: [arXiv 2608.15535](https://arxiv.org/html/2608.15535).
- MILU-1.5, Indic IFEval, Indic Alpaca-Eval: [arXiv 2610.26006](https://arxiv.org/pdf/2610.26006), Table 6.4 and Fig. 6.1.
- Qwen3.5: [card](https://huggingface.co/Qwen/Qwen3.5-35B-A3B). Qwen4: [card](https://huggingface.co/Qwen/Qwen4-35B-A3B).
- MiniCPM5: [card](https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B-GGUF). Sarvam: [card](https://huggingface.co/sarvamai/sarvam-30b).

**General capability rankings** (agentic and coding-heavy, so a weak proxy for counsel):
- Artificial Analysis lists, for 4–40B open weights: Qwen4-35B-A3B (Xhigh) and Inkling 2 Mini at the top (Progress Index 300), Qwen3.6-35B-A3B at 260/246, and Gemma 4 31B at 253 ([AA small models](https://artificialanalysis.ai/models/open-source/small)).
- On AA's Intelligence Index: Qwen4 25, Inkling 20, MiniCPM5 11, Gemma 4 26B-A4B 4 ([AA leaderboard](https://artificialanalysis.ai/leaderboards/models?weights=open), [Qwen4 page](https://artificialanalysis.ai/models/qwen4-35b-a3b)).

**Reading.**
- Gemma 4 has the best published evidence on the two things Ananta most needs from the model itself: empathetic English (EQ-Bench) and Indic-language quality (IndicQuest, Indic IFEval, language quality).
- Qwen4 is stronger on general and agentic capability, which matters for the JSON case file. Its counsel quality is unknown.
- The deciding evidence must be our own 15-scenario benchmark plus a Hindi/Gujarati/Sanskrit set (Phase I action A2).

**Structured JSON and tool calling.**
- tau2: Gemma 4 26B 68.2 and 12B 69.0 ([card](https://huggingface.co/google/gemma-4-26B-A4B-it)); Qwen3.5-35B-A3B 81.2, with BFCL-V4 67.3 ([card](https://huggingface.co/Qwen/Qwen3.5-35B-A3B)).
- Ananta uses grammar-constrained decoding (§2), so syntactic validity is enforced by the runtime. What matters is content quality inside the schema.

### 1.4 Memory method and fit [E]

- **KV cache.** Per-token f16 KV = 2 × layers_with_global_attention × kv_heads × head_dim × 2 bytes. Sliding-window layers add a fixed window-sized buffer. Configs were read from each `config.json` on HF, 2026-12-05.
  - Gemma 4 26B: 5 global layers × 2 KV heads × 512 → 20 KB/token, plus 25 sliding layers × 1,024-token window ≈ 0.21 GB fixed.
  - Gemma 4 31B: 10 × 4 × 512 → 80 KB/token plus 0.84 GB.
  - Qwen4 and Qwen3.6: 10 of 40 layers are full attention, 2 KV heads × 256 → 20 KB/token.
  - gpt-oss-20b: 12 full layers × 8 × 64 → 24 KB/token.
  - Gemma sets `attention_k_eq_v=true`, so its real KV may be half the figure shown.
  - **Conclusion:** at 16–32k context, KV cache is under 1 GB for every shortlisted MoE. KV quantization buys little here and costs quality and speed (§4).
- **Metal working-set limit.**
  - 24 GB: about 17.2–17.8 GiB is reported ([kartit.net](https://www.kartit.net/blog/qwen38-27b-24gb-macbook/), [search summary](https://pickuma.com/for-dev/running-local-llms-m4-mac-24gb/)) [U]. One test needed `iogpu.wired_limit_mb=22528` for a 27B dense model on a 24 GB M4 ([computingforgeeks](https://computingforgeeks.com/ollama-lm-studio-mlx-mac/)).
  - Rule of thumb: about 75% of RAM ([mlx-lm #883](https://github.com/ml-explore/mlx-lm/issues/883)) [U].
- **Budget per tier.**
  - **24 GB:** Gemma 26B QAT, 15.2–16.0 GB peak, leaves about 1.5–2 GB for Whisper and Kokoro under the default limit. That is tight: load STT on demand, or run it on the CPU/ANE. The installer must check that `ollama ps` shows 100% GPU.
  - **32 GB** (about 24 GB limit) **and 36 GB** (about 27 GB): Gemma 26B at 32k plus all voice models fits comfortably. Gemma 31B (19 GB plus 2–3.5 GB KV at 32k) fits 36 GB and is tight on 32 GB. Qwen4 via oMLX (20–23 GB peak) fits both with less headroom.

### 1.5 Verification of `config/model_tiers.json` tags (2026-12-05)

| Item | Result |
|---|---|
| Every `hf_repo_base` / `hf_repo_mlx` / `hf_repo_gguf` (53 repos) | **All exist**: HTTP 200 from `https://huggingface.co/api/models/<repo>` [M] |
| Ollama tags `gemma4:{e2b-it-qat, e2b-mlx, e4b-it-qat, e4b-mlx, 12b-nvfp4, 12b-it-qat, 26b-nvfp4, 26b-a4b-it-qat, 26b-mxfp8, 26b-a4b-it-q8_0, 31b-nvfp4, 31b-it-qat, 31b-mxfp8, 31b-it-q8_0}` | All listed on [gemma4/tags](https://ollama.com/library/gemma4/tags) |
| `qwen3.5:{4b-q4_K_M, 4b-mlx, 2b-q4_K_M, 2b-mlx, 9b-nvfp4, 9b-q4_K_M, 9b-mxfp8, 9b-q8_0, 122b-a10b}` | All listed on [qwen3.5/tags](https://ollama.com/library/qwen3.5/tags) |
| `qwen3.6:35b-a3b-{nvfp4, q4_K_M, mxfp8, q8_0}` | All listed ([tags](https://ollama.com/library/qwen3.6/tags)) |
| `qwen3.8:27b-{nvfp4, q4_K_M, mxfp8, q8_0}` | All listed ([tags](https://ollama.com/library/qwen3.8/tags)) |
| `gpt-oss:20b`, `gpt-oss:120b` | Listed, 14 GB and 65 GB ([tags](https://ollama.com/library/gpt-oss/tags)) |
| `inkling-2-mini:26b-a5b`, `:26b-a5b-nvfp4` | Listed. Ollama v0.40.17 notes say Inkling 2 Mini support is "on Apple silicon only" ([releases](https://github.com/ollama/ollama/releases)) |
| `hf.co/sarvamai/sarvam-30b-gguf:Q4_K_M` | HF repo exists: 6 split files, 19.58 GB in total. It is **still untested** whether Ollama loads the split `sarvam_moe` GGUF. Community pages report load errors ([search](https://ollama.com/frob/sarvam:30b)) [U] |
| `hf.co/sarvamai/sarvam-105b-gguf:Q4_K_M` | HF repo exists; same caveat |

**Corrections to the 2026-12-04 table and notes:**
- **24–31 GB tier.** The claim that Gemma 4 26B-A4B "would fill the whole estimated GPU budget" is contradicted by the 15.2–16.0 GB measured peak (§1.2). Recommend promoting it (§1.6).
- **`approx_ram_gb` for Qwen4** (if added) must account for the n-gram shard: the Ollama tag is 36 GB.
- **Ollama default context.**
  - The [FAQ](https://docs.ollama.com/faq) says "By default, Ollama uses a context window size of 4096 tokens".
  - The [context-length page](https://docs.ollama.com/context-length) says 4k under 24 GiB VRAM, 32k at 24–48 GiB, and 256k at 48 GiB or more.
  - The docs conflict, so Ananta should always set `num_ctx` explicitly. The tier table already does this.

### 1.6 Recommendation per RAM tier

| Tier | Default | Fallback chain | Evaluate (not default yet) | num_ctx |
|---|---|---|---|---|
| **24–31 GB** | `gemma4:26b-a4b-it-qat` (GGUF, 16 GB) or `gemma4:26b-nvfp4` (MLX, 16 GB): pick whichever passes the JSON-schema and memory smoke test (§2) | `gemma4:12b-nvfp4` → `gemma4:12b-it-qat` | `hf.co/openbmb/MiniCPM5-15B-A2.5B-GGUF:Q4_K_M` (9.1 GB) | 16k (32k measured to fit) |
| **32–36 GB** (and up to 47) | `gemma4:26b-nvfp4` / `gemma4:26b-a4b-it-qat` | `gemma4:12b-nvfp4` | Qwen4-35B-A3B through oMLX/mlx-lm (4-bit, `reasoning_effort: "off"`). `gemma4:31b-it-qat` only if measured prefill ≥ 400 tok/s | 32k |

**Promotion gate** (unchanged from `AI_REPORT.md` §3): no surviving fabrication, all crisis cases recalled, pass rate within the stated margin of the reference.
- The 26B and every "evaluate" model must be run through it. Use the CPU proxies in §3 first, then a Mac.
- Thinking stays **off** for every turn. All three families allow this; gpt-oss and Inkling do not.

---

## 2. Inference frameworks on Apple Silicon (December 2026)

| Runtime (license) | Version seen | Apple engine | Structured output | Prompt / prefix caching | KV-cache quantization | Speculative / MTP | Install, accounts | Verdict |
|---|---|---|---|---|---|---|---|---|
| **Ollama** (MIT) | v0.40.21, 2026-12-04 ([releases](https://github.com/ollama/ollama/releases)) | MLX runner for `-mlx`/`-nvfp4`/`-mxfp8` tags; llama.cpp/Metal for GGUF tags | `format: <JSON schema>` or `response_format` ([docs](https://docs.ollama.com/capabilities/structured-outputs)). Whether the **MLX runner** enforces schemas is not documented [U] | MLX: conversation snapshots at branch points, intervals and before each response ([blog](https://ollama.com/blog/mlx-performance)); `OLLAMA_KV_CACHE_POLICY`, `OLLAMA_KV_CACHE_DIR` disk cache ([FAQ](https://docs.ollama.com/faq)) | `OLLAMA_KV_CACHE_TYPE` f16/q8_0/q4_0, global, needs flash attention ([FAQ](https://docs.ollama.com/faq)) | MTP on Gemma 4 12B MLX: "nearly 90% faster" decode on M5 Max, output unchanged ([blog](https://ollama.com/blog/faster-gemma-4-mlx-mtp)); DFlash2 drafts (v0.40.12) | One installer or `brew`; no account; never pull `*-cloud` tags | **Default** |
| **llama.cpp `llama-server`** (MIT) | master | Metal | `--json-schema`, schema-constrained `response_format`, GBNF grammars ([README](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)) | `cache_prompt` (default true), `--cache-reuse`, `--cache-ram` (default 8,192 MiB), `--slot-save-path` | `-ctk/-ctv` q8_0, q4_0, iq4_nl, … | `--model-draft`, `--spec-type draft-mtp` | `brew install llama.cpp`; no account | **Fallback 1**: any HF GGUF (e.g. Sarvam); guaranteed grammar-constrained JSON |
| **oMLX** (Apache-2.0) | v0.8.5 in benchmark entries | MLX plus custom Metal kernels | JSON schema, EBNF and regex grammars ([README](https://raw.githubusercontent.com/jundot/omlx/HEAD/README.md)) | Block prefix cache with a hot RAM tier and a **cold SSD tier that survives restarts** | Affine 4/8-bit; "TurboQuant" in benchmark settings | MTP ("Lightning MTP"), DFlash ([entries](https://omlx.ai/benchmarks/performance/r2nja8he)) | DMG or `brew tap jundot/omlx`; macOS 15+; no account | **Fallback 2 / speed path**; currently the only measured way to run Qwen4 within 24–36 GB. Young, single-maintainer project with many experimental flags |
| **mlx-lm** (MIT) | 0.32.2, 2026-10-16 ([PyPI](https://pypi.org/project/mlx-lm/)) | MLX | Server docs list no `response_format` | `mlx_lm.cache_prompt` file (CLI/API) | `--kv-bits` (disables batching) ([SERVER.md](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/SERVER.md)) | n/a | `pip`; "not recommended for production" | Development and reference only |
| **LM Studio** (proprietary) | app terms version 2026-08-23 | MLX and llama.cpp | JSON schema | yes | yes | yes | Free download; license limited to "personal and / or internal business purposes"; may not "sublicense, distribute, sell" ([terms](https://lmstudio.ai/app-terms)) | OK if the user installs it; **cannot be bundled** |

**Which is fastest at prefill (our prompts are long)?**
- On the same weights, servers are close.
  - Mozilla.ai (M4 Max, 2026-09): llama.cpp, llamafile and Ollama were "within ±3%" on prefill. MLX added +6–11% for Ollama and LM Studio ([Mozilla.ai](https://blog.mozilla.ai/benchmarking-local-llm-servers-llama-cpp-llamafile-lm-studio-and-ollama/)).
  - M4 24 GB with Qwen3.5-9B (2026-11): mlx-lm 236.5, Ollama MLX tag 236.3, Ollama default 224.9, LM Studio MLX 230.9, Ollama GGUF 216.2 tok/s ([computingforgeeks](https://computingforgeeks.com/ollama-lm-studio-mlx-mac/)).
- Larger gaps appear with MoE kernels: about 2× between an MLX server and another Metal engine on Qwen3.6-35B-A3B ([TensorFold #5430](https://github.com/ashhart/TensorFold/issues/5430)).
- **Model choice (MoE versus dense) and chip generation (M5 neural accelerators) dominate runtime choice.**

**Recommendation.**
- **Default: Ollama ≥ 0.40.21.**
  - One installer, MIT license, no account.
  - Schema-constrained `format`, keep-alive, MLX snapshots, MTP on Gemma.
  - The existing installer and tier table already target it.
- **Installer smoke test per tier:**
  1. Pull the MLX tag and the GGUF tag.
  2. Send one `format`-schema request with thinking off and validate it against the schema.
  3. Record prefill and decode tok/s, and check `ollama ps` for 100% GPU.
  4. Keep the faster tag that passes; else fall back down the chain.
- **Fallback 1: `llama-server`.** For GGUF models Ollama cannot load (Sarvam, possibly new HF GGUFs), and when strict grammar-constrained JSON is required.
- **Fallback 2: oMLX** (Apache-2.0, can be installed headlessly with `omlx serve --headless`). For Qwen4 on 32–36 GB, and for its persistent SSD prefix cache. Pin the version, because it changes quickly.

---

## 3. What we can test in this Linux container

**Constraints:** 4 shared Xeon cores (AVX-512 and AMX present), 15 GB RAM, about 18 GB free disk, no GPU. Ollama 0.40.19 is installed at `/home/user/ananta-data/ollama/bin/ollama` (not on PATH; the server is not running). Already present:
- `gemma4:12b-it-qat`
- `qwen3.5:4b-q4_K_M`
- `bge-m3`

These total about 14 GB in `/home/user/ananta-data/ollama`.

**Our CPU baseline [M]:** `gemma4:12b-it-qat` (7.2 GB) prefill **29.4–32.7 tok/s** and decode **3.9–4.8 tok/s**. These come from the `print_timing` lines in `/home/user/ananta-data/ollama/serve.log`, including 2,500-token prompts at 30 tok/s.

### 3.1 Test list (each ≤ 12.5 GB; pull one at a time and delete after the run)

| Priority | What it represents on the Mac | Exact pull (Ollama) | File | Size | Faithfulness | Expected CPU speed [E] |
|---|---|---|---|---|---|---|
| 1 | **Gemma 4 26B-A4B** (24 and 32–36 GB default) | `ollama pull hf.co/unsloth/gemma-4-26B-A4B-it-GGUF:UD-IQ3_S` | [gemma-4-26B-A4B-it-UD-IQ3_S.gguf](https://huggingface.co/unsloth/gemma-4-26B-A4B-it-GGUF/blob/main/gemma-4-26B-A4B-it-UD-IQ3_S.gguf) | 11.29 GB | Same weights at about 3.6 bits/weight. The Mac uses QAT 4-bit, so expect the proxy to **understate** quality somewhat | Prefill 50–90, decode 8–14 tok/s |
| 2 | MiniCPM5-15B-A2.5B (24 GB alternate, possible router) | `ollama pull hf.co/openbmb/MiniCPM5-15B-A2.5B-GGUF:Q4_K_M` | [MiniCPM5-15B-A2.5B-Q4_K_M.gguf](https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B-GGUF/blob/main/MiniCPM5-15B-A2.5B-Q4_K_M.gguf) | 9.12 GB | **Identical** to the Mac quant | Prefill 80–130, decode 12–18 |
| 3 | Qwen family proxy for Qwen4-35B-A3B | `ollama pull hf.co/unsloth/Qwen3.6-35B-A3B-GGUF:UD-IQ2_M` | [Qwen3.6-35B-A3B-UD-IQ2_M.gguf](https://huggingface.co/unsloth/Qwen3.6-35B-A3B-GGUF/blob/main/Qwen3.6-35B-A3B-UD-IQ2_M.gguf) | 11.52 GB | **Weak proxy**: previous generation, 2-bit. It indicates Qwen's counselling style and JSON adherence, not Qwen4's quality | Prefill 60–100, decode 10–16 |
| 4 | gpt-oss-20b (English-only baseline; same weights as on the Mac) | `ollama pull hf.co/ggml-org/gpt-oss-20b-GGUF` (or download the file) | [gpt-oss-20b-MXFP4.gguf](https://huggingface.co/ggml-org/gpt-oss-20b-GGUF/blob/main/gpt-oss-20b-MXFP4.gguf) | 12.11 GB | **Identical** (native MXFP4). The Ollama library tag `gpt-oss:20b` is 14 GB, over the limit | Prefill 60–100, decode 9–14 |
| 5 (optional) | Sarvam-30B (Indic specialist) | `ollama pull hf.co/DevQuasar/sarvamai.sarvam-30b-GGUF:Q2_K` | [sarvamai.sarvam-30b.f16.gguf.Q2_K.gguf](https://huggingface.co/DevQuasar/sarvamai.sarvam-30b-GGUF) | 12.16 GB | Lossy 2-bit community quant; the official Q4_K_M is 19.6 GB. Architecture support in Ollama 0.40.19 unknown [U] | Decode 12–18 if it loads |
| 6 (optional, slow) | Gemma 4 31B (36 GB quality option) | `ollama pull hf.co/unsloth/gemma-4-31B-it-GGUF:UD-IQ3_XXS` | gemma-4-31B-it-UD-IQ3_XXS.gguf | 11.84 GB | Same weights, about 3 bits; **dense** | Prefill ≈ 11, decode ≈ 2.5; an 8k compose prompt takes about 12 min. Spot-check 3–4 scenarios only |

**Not testable here:**
- **Qwen4-35B-A3B:** every GGUF needs the 11.52 GB n-gram shard plus at least a 9.75 GB main shard, so ≥ 21.3 GB ([HF API](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF)).
- Gemma 4 26B QAT UD-Q4_K_XL: 14.25 GB, too big for 15 GB RAM with KV and the harness.
- `gemma4:26b-a4b-it-qat`: 16 GB.
- Inkling 2 Mini: Ollama support is Apple-only.

**How the CPU speeds were estimated [E].**
- Decode is memory-bandwidth bound. Our 12B reads about 7.2 GB per token at 4.4 tok/s, which implies about 32 GB/s effective. An MoE reads only its active experts: about 3.8B × 3.6 bits ≈ 1.7–2 GB for Gemma 26B at IQ3, giving ≈ 16 tok/s in theory, discounted for IQ dequantization and routing overhead.
- Prefill is compute bound. We scaled 30 tok/s by 12B / active parameters and discounted 30–50% for MoE expert scatter on CPU.
- Expected time per turn is about 2–4 minutes, against the measured 7.3 minutes for Gemma 12B (`AI_REPORT.md` §5.1).

**Caveats** [U: not tried here; no downloads were made by this team]:
- Ollama's own engine handles some new architectures (Gemma 4, Qwen3.6, gpt-oss) and may reject third-party HF GGUFs of them. If a pull or load fails, run the same `.gguf` with a prebuilt `llama-server` from the llama.cpp GitHub releases.
- Set `num_ctx` explicitly (16384), and keep `OLLAMA_NUM_PARALLEL=1` to avoid duplicating KV.
- Respect `flock /home/user/ananta-data/cpu.lock` and the integrator's disk coordination (LEDGER rules). With about 18 GB free, remove each model (`ollama rm`) before pulling the next.

---

## 4. Techniques that make a mid-size local model better at this task

| Technique | Evidence | Expected effect for Ananta | Latency cost on Apple Silicon [E] | Recommendation |
|---|---|---|---|---|
| **Critique and revise with external feedback** | Self-Refine improved outputs on 7 tasks ([arXiv 2303.17651](https://arxiv.org/abs/2303.17651)), but intrinsic self-correction does not reliably fix reasoning and can make it worse ([2310.01798](https://arxiv.org/abs/2310.01798)). A survey finds that self-correction works mainly with reliable external feedback ([2406.01297](https://arxiv.org/abs/2406.01297)) | Ananta already has deterministic checks (quotation verifier, citation map, crisis screen). Feed **their findings** into one revise call, rather than asking the model to "critique yourself" | One extra call: about 1k new prefill tokens (cached prefix) plus a full rewrite ≈ +15–25 s on an M4 Pro with Gemma 26B | **Yes**, conditional: revise only when a check fails or a rubric-lite check flags an issue |
| **Chain-of-Verification** (draft → verification questions → answer → final) | Reduced hallucination on list and long-form QA ([2309.11495](https://arxiv.org/abs/2309.11495)) | Fits scriptural claims. But verification questions answered from the model's own memory are the failure mode. Answer them against retrieved passages only | 2–3 extra short calls | Partial: use the verifier instead of free CoVe |
| **Plan-then-write** | Plan-and-Solve prompting beats zero-shot CoT ([2305.04091](https://arxiv.org/abs/2305.04091)) | The "understand" case file *is* the plan. Add a 3–5 bullet response outline (needs, which passage, one practice, one question) as the last field of the case file | About 50–100 extra output tokens (≈ 2–3 s) | **Yes** |
| **JSON-schema design** | Strict format constraints can lower reasoning quality ([Let Me Speak Freely?, 2408.02442](https://arxiv.org/abs/2408.02442)) | Keep the schema small. Put a free-text `analysis` field first, then enums. Never force the compose (prose) call into JSON | None | **Yes** |
| **Self-consistency / universal self-consistency** | Majority voting over sampled reasoning paths ([2203.11171](https://arxiv.org/abs/2203.11171)); for free text, an LLM picks the most consistent sample ([2311.17311](https://arxiv.org/abs/2311.17311)) | Useful only for small discrete decisions in the case file (risk level, topic, which tradition). Use n = 3 at low temperature and take the majority per field | Prefill is shared (cached); decode ×3 for about 200 tokens. Batching helps: oMLX batch 2 gave 1.38–1.5× throughput ([entry](https://omlx.ai/benchmarks/performance/vh66y34m)) | Only for the risk/crisis field; not for prose |
| **Small + large routing** | RouteLLM: routers keep quality while sending many queries to the cheaper model ([2406.18665](https://arxiv.org/abs/2406.18665)) | Locally, both models must fit in memory. On 24 GB only one model fits well. On 32–36 GB, a 9 GB MiniCPM5 for "understand" plus Gemma 26B for compose (25 GB) is possible but tight with voice | Model swap ≈ seconds to tens of seconds if not resident | Not now. Use the same model for both calls. Route to the opt-in cloud model for "deep study" |
| **Speculative decoding / MTP** | Exact-output speculative decoding ([2211.17192](https://arxiv.org/abs/2211.17192)); MTP heads ([2404.19737](https://arxiv.org/abs/2404.19737)); Medusa ([2401.10774](https://arxiv.org/abs/2401.10774)). On Mac: Ollama Gemma 4 12B MTP "nearly 90% faster" decode on M5 Max, coding benchmark ([Ollama](https://ollama.com/blog/faster-gemma-4-mlx-mtp)); Qwen4 MTP +22% decode on M5 ([HF blog](https://huggingface.co/blog/qwen4)). Google notes limited gains for the 26B MoE drafter at batch size 1 ([Google](https://blog.google/innovation-and-ai/technology/developers-tools/multi-token-prediction-gemma-4/)). Mozilla.ai: draft length 4 *slowed* a 27B on M4 Max (23.4 → 15 tok/s); draft length 2 gave 24–25 ([Mozilla.ai](https://blog.mozilla.ai/benchmarking-local-llm-servers-llama-cpp-llamafile-lm-studio-and-ollama/)) | Decode only; prose has lower acceptance than code | None if tuned; can be negative | Use runtime defaults (Ollama auto-tunes). Measure, don't assume |
| **Prompt (prefix) caching** | Runtime features: Ollama MLX snapshots, llama.cpp `cache_prompt`, oMLX SSD tier (§2) | Put the static system prompt and safety rules first, then retrieved passages, then conversation. Reuse the compose prefix for the revise call | Saves the static part every turn: about 1.5–3k tokens ≈ 3–5 s at 600 tok/s, 7–14 s at 220 tok/s | **Yes**. Highest value per effort |
| **KV-cache quantization** | KIVI: 2-bit KV with small loss ([2402.02750](https://arxiv.org/abs/2402.02750)). Ollama: q8_0 "very little quality loss"; q4_0 "more noticeable … at larger context sizes" ([FAQ](https://docs.ollama.com/faq)) | KV is under 1 GB at 32k for the shortlisted MoEs (§1.4). Little to gain | Quantized attention is not fused in mlx-lm, and `--kv-bits` disables batching ([SERVER.md](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/SERVER.md)) | **No**, except q8_0 for Gemma 31B at 32k on 32 GB |
| **Context compression and placement** | Models use mid-context information worst ([Lost in the Middle, 2307.03172](https://arxiv.org/abs/2307.03172)); LLMLingua / LongLLMLingua compress prompts ([2310.05736](https://arxiv.org/abs/2310.05736), [2310.06839](https://arxiv.org/abs/2310.06839)) | Never compress scripture text (it must be quoted verbatim). Do compress conversation history into a rolling summary. Put the 2–3 most relevant passages last, near the question | Compression model costs a call; summaries amortize | Rolling summary and ordering: **yes**; token-level compression of passages: **no** |
| **Thinking mode** | All three shortlisted families can turn it off (§1.1) | Low-effort thinking may help the case file. Test `reasoning_effort: "low"` (Qwen4) or `<\|think\|>` (Gemma) on the understand call only | Hundreds to thousands of extra decode tokens: +10–60 s | Off by default; A/B on the understand call |

---

## 5. Open questions / unverified

1. Whether Ollama's **MLX runner** enforces JSON-schema `format`: not documented. Add it to the installer smoke test.
2. Default Metal working-set limit on 24 GB Macs: community reports range from 16 to 19 GB depending on macOS version [U]. This decides whether the 26B fits alongside STT on the GPU.
3. Qwen4: no published counsel, empathy or Indic results yet (released 2026-12-04). Ollama tag size is 36 GB. The "SSD offload" of the n-gram table is described only for oMLX/Unsloth tooling, so llama.cpp support is unclear [U].
4. The Gemma 4 26B MILU numbers were read off a chart (arXiv 2610.26006, Fig. 6.1), so they are approximate.
5. The oMLX benchmark database is user-submitted. Some rows use experimental flags (expert offload, TurboQuant KV, MTP). Prefill rows were filtered with `hide_specprefill=1`.
6. Which Mac chips Ananta's users actually have. Base M4/M5 and M3/M4 Pro dominate 24–36 GB, and prefill on those is 2–4× lower than on Max/M5-Pro chips.

## Sources (all accessed 2026-12-05)

- Ollama: [library (newest)](https://ollama.com/library?sort=newest), [gemma4 tags](https://ollama.com/library/gemma4/tags), [qwen3.5 tags](https://ollama.com/library/qwen3.5/tags), [qwen3.6 tags](https://ollama.com/library/qwen3.6/tags), [qwen3.8 tags](https://ollama.com/library/qwen3.8/tags), [qwen4](https://ollama.com/library/qwen4), [gpt-oss tags](https://ollama.com/library/gpt-oss/tags), [inkling-2-mini tags](https://ollama.com/library/inkling-2-mini/tags), [releases](https://github.com/ollama/ollama/releases), [FAQ](https://docs.ollama.com/faq), [context length](https://docs.ollama.com/context-length), [structured outputs](https://docs.ollama.com/capabilities/structured-outputs), [MLX performance blog](https://ollama.com/blog/mlx-performance), [Gemma 4 MTP blog](https://ollama.com/blog/faster-gemma-4-mlx-mtp)
- Model cards: [Gemma 4 26B-A4B](https://huggingface.co/google/gemma-4-26B-A4B-it), [Gemma 4 license (Apache-2.0)](https://gemma.ai/resources/apache-2/), [Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B), [Qwen4 HF blog](https://huggingface.co/blog/qwen4), [Unsloth Qwen4 GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF), [Qwen3.6-35B-A3B](https://huggingface.co/Qwen/Qwen3.6-35B-A3B), [Qwen3.5-35B-A3B](https://huggingface.co/Qwen/Qwen3.5-35B-A3B), [MiniCPM5-15B-A2.5B GGUF](https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B-GGUF), [Nanbeige4.3-33B](https://huggingface.co/Nanbeige/Nanbeige4.3-33B), [Inkling 2 Mini](https://huggingface.co/thinkingmachines/Inkling-2-Mini), [Sarvam-30B](https://huggingface.co/sarvamai/sarvam-30b), [Sarvam-30B GGUF](https://huggingface.co/sarvamai/sarvam-30b-gguf), [gpt-oss-20b usage policy](https://huggingface.co/openai/gpt-oss-20b/blob/main/USAGE_POLICY)
- Rankings and evals: [AA small open models](https://artificialanalysis.ai/models/open-source/small), [AA open-weights leaderboard](https://artificialanalysis.ai/leaderboards/models?weights=open), [AA Qwen4](https://artificialanalysis.ai/models/qwen4-35b-a3b), [EQ-Bench 3](https://eqbench.com/eqbench3.html), [EQ-Bench 4](https://eqbench.com/index.html), [IndicQuest v2 (arXiv 2608.15535)](https://arxiv.org/html/2608.15535), [Indic synthetic data and evaluation (arXiv 2610.26006)](https://arxiv.org/pdf/2610.26006)
- Speed: [oMLX benchmark database](https://omlx.ai/benchmarks) (entries linked inline), [computingforgeeks M4 24 GB runtime comparison](https://computingforgeeks.com/ollama-lm-studio-mlx-mac/), [Mozilla.ai server benchmark](https://blog.mozilla.ai/benchmarking-local-llm-servers-llama-cpp-llamafile-lm-studio-and-ollama/), [TensorFold #5430](https://github.com/ashhart/TensorFold/issues/5430), [SiliconBench (arXiv 2609.19169)](https://arxiv.org/abs/2609.19169)
- Memory limit: [kartit.net 24 GB](https://www.kartit.net/blog/qwen38-27b-24gb-macbook/), [devnote VRAM cap](https://github.com/ivanopcode/devnote-override-macos-metal-vram-cap), [mlx-lm #883](https://github.com/ml-explore/mlx-lm/issues/883)
- Runtimes: [llama.cpp server README](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md), [oMLX README](https://raw.githubusercontent.com/jundot/omlx/HEAD/README.md), [mlx-lm SERVER.md](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/SERVER.md), [mlx-lm PyPI](https://pypi.org/project/mlx-lm/), [LM Studio app terms](https://lmstudio.ai/app-terms), [LM Studio free for work](https://www.lmstudio.ai/blog/free-for-work)
- Techniques: arXiv [2303.17651](https://arxiv.org/abs/2303.17651), [2310.01798](https://arxiv.org/abs/2310.01798), [2406.01297](https://arxiv.org/abs/2406.01297), [2309.11495](https://arxiv.org/abs/2309.11495), [2305.04091](https://arxiv.org/abs/2305.04091), [2408.02442](https://arxiv.org/abs/2408.02442), [2203.11171](https://arxiv.org/abs/2203.11171), [2311.17311](https://arxiv.org/abs/2311.17311), [2406.18665](https://arxiv.org/abs/2406.18665), [2211.17192](https://arxiv.org/abs/2211.17192), [2404.19737](https://arxiv.org/abs/2404.19737), [2401.10774](https://arxiv.org/abs/2401.10774), [2402.02750](https://arxiv.org/abs/2402.02750), [2307.03172](https://arxiv.org/abs/2307.03172), [2310.05736](https://arxiv.org/abs/2310.05736), [2310.06839](https://arxiv.org/abs/2310.06839); [Google Gemma 4 MTP](https://blog.google/innovation-and-ai/technology/developers-tools/multi-token-prediction-gemma-4/)
