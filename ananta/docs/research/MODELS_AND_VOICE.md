# Ananta: local models and voice research

**Date:** 2026-12-04 · **Team:** Local AI & Voice Research · **Companion file:** `config/model_tiers.json`

**How to read the evidence tags.** Our container is a 4-core Intel Xeon running Linux with no Apple hardware and no MLX, so most numbers here are *reported* by other people.
- **[M]** We measured it in our own container (only the CPU embedding and reranker tests in §C).
- **[R]** A cited source reported it.
- **[E]** Our own estimate, with the method shown.
- **[U]** Unverified: from a search snippet or an inconsistent source, so check it before relying on it.

Model IDs and tags in the JSON were each checked against their Ollama library page or the Hugging Face (HF) API on 2026-12-04.

---

## 0. Summary

1. **Use mixture-of-experts (MoE) models (3–10B active parameters) at every tier from 32 GB up.** An MoE model stores many parameters but uses only a few per token, so it runs much faster than a dense model of similar total size. That speed matters for retrieval (RAG) chat, because every turn adds several thousand tokens of retrieved passages that the model must read before it can answer (*prefill*).
   - On an M4 Max, a community benchmark measured high-power decode of 75–107 tok/s for MoE models: Qwen3.5/3.6-35B-A3B and Gemma 4 26B-A4B. The dense Qwen3.6-27B measured 22 tok/s, and Gemma 4 31B NVFP4 measured about 7 tok/s in low-power mode ([R], [blog](https://myblog-6mw.pages.dev/posts/local-llm-m4-max-benchmark-2026-05-10/)).
   - Prompt processing (prefill) speed scales with model compute. On base and Pro chips without M5 neural accelerators, long retrieved contexts on dense 27–31B models will feel slow ([llama.cpp Apple Silicon table](https://github.com/ggml-org/llama.cpp/discussions/4167)).
2. **Use the Ollama ≥ 0.40 MLX engine as the default runtime.** On Apple Silicon, Ollama now runs on MLX. In Ollama's own test of one model, decode went from 58 to 112 tok/s ([R], [Ollama blog](https://ollama.com/blog/mlx-apple-silicon)). Ollama can be installed headlessly, serves OpenAI-compatible endpoints, and supports JSON-schema output, embeddings, and audio endpoints.
3. **Primary LLM by RAM tier.** Every primary model is Apache-2.0.

| RAM | Primary | Main alternates |
|---|---|---|
| 8 GB | `qwen3.5:4b-q4_K_M` | `gemma4:e2b-it-qat` |
| 16 GB | `gemma4:12b-nvfp4` | `qwen3.5:9b` |
| 24 GB | `gemma4:12b-nvfp4` with a longer context | `gpt-oss:20b` for English-only sessions |
| 32 GB | `gemma4:26b-nvfp4` (MoE, 3.8B active) | Sarvam-30B (Indic specialist), `qwen3.8:27b` |
| 48 GB | `qwen3.6:35b-a3b-nvfp4` | Gemma 4 26B at 8-bit, `gemma4:31b` |
| 64–96 GB | `qwen3.6:35b-a3b-mxfp8` | `gemma4:31b-mxfp8`, `gpt-oss:120b`, Sarvam-105B |
| 128 GB+ | `qwen3.5:122b-a10b` | `gpt-oss:120b`, Sarvam-105B |

4. **Embeddings: `intfloat/multilingual-e5-base`** (MIT license, 768 dimensions).
   - It indexes 100k passages of about 170 tokens in about 2.5 h on our 4-core CPU [M].
   - BGE-M3 has the strongest published Indic retrieval evidence but measured 3.7× slower (about 9 h per 100k) [M]. Use it as the Mac-side upgrade.
   - **Reranker: `BAAI/bge-reranker-v2-m3`** (Apache-2.0). See §C.
5. **Speech-to-text (STT):** default is `mlx-whisper` with `whisper-large-v3-turbo` (MIT), plus a glossary prompt of Sanskrit names and terms. Optional Indic pack: **Indic-Transcribe** (custom license) or **IndicConformer** (MIT) for Hindi, Gujarati and code-mixed speech.
6. **Text-to-speech (TTS):** default is **Kokoro-82M** (Apache-2.0) with a calm English voice. Optional Indic pack: **Indic Parler-TTS** (Apache-2.0), which covers Hindi, Gujarati and Sanskrit. Fallback is macOS `say`. Avoid XTTS-v2, F5-TTS, Voxtral-TTS and Fish-S1 weights, and the Piper Hindi voices `pratham` and `priyamvada`: all carry non-commercial licenses (§E).
7. **Fine-tuning: do not fine-tune the LLM yet** (§F).
8. **The gap to cloud models is real.** In April 2026, the best sub-32B open models scored 39–42 on the Artificial Analysis (AA) Intelligence Index, against 57–60 for frontier models. On AA's factual-recall test the small models were much worse: −42/−45 versus −10 ([R], [AA](https://artificialanalysis.ai/articles/sub-32b-open-weights), [AA](https://www.artificialanalysis.ai/articles/recent-open-weights-model-launches)). Ananta therefore has to treat retrieved text as the authority and the LLM as an explainer, not an oracle.

---

## A. LLMs for grounded, multi-turn counsel

### A1. Candidate landscape (late 2026)

All sizes are Ollama download sizes from the tags pages unless marked otherwise.

| Model | Total / active | Ollama sizes (4-bit / 8-bit) | Context | License | Notes |
|---|---|---|---|---|---|
| **Qwen3.5** 0.8B–122B ([tags](https://ollama.com/library/qwen3.5/tags)) | 4B; 9B; 27B dense; 35B/3B; 122B/10B | 4b 3.3 GB; 9b 6.6/10 GB; 27b 17/30 GB; 35b-a3b 22/39 GB; 122b-a10b 81 GB | 256K | Apache-2.0 ([HF](https://huggingface.co/Qwen/Qwen3.5-35B-A3B)) | "201 languages and dialects." Hybrid Gated-DeltaNet/attention keeps long-context memory low. Thinking is on by default. |
| **Qwen3.6** 27B, 35B-A3B ([tags](https://ollama.com/library/qwen3.6/tags)) | 27B dense; 35B/3B | 27b 17 GB; 35b-a3b 24/39 GB; `-nvfp4` (MLX) 23 GB | 256K | Apache-2.0 ([HF](https://huggingface.co/Qwen/Qwen3.6-35B-A3B)) | Agentic and coding upgrade over 3.5. No multilingual table on the card. |
| **Qwen3.8-27B** ([tags](https://ollama.com/library/qwen3.8/tags)) | 27B dense | 18/30 GB | 256K | Apache-2.0 ([HF](https://huggingface.co/Qwen/Qwen3.8-27B)) | IFBench 79.5 (best listed). Exposes `reasoning_effort` and `preserve_thinking`. |
| **Qwen3.8-Flash-Next** ([Ollama](https://ollama.com/library/qwen3.8-flash-next)) | 125B/6B (+51B n-gram embedding) | 105 GB (MLX) | 256K | **Qwen Community License 1.0**: restrictive for assistant products ([analysis](https://www.digitalapplied.com/blog/qwen3-8-flash-next-open-weights-vs-hosted-api-split)) | Too big for most users, and the license is a risk. Avoid. |
| **Gemma 4** E2B/E4B/12B/26B-A4B/31B ([tags](https://ollama.com/library/gemma4/tags)) | E2B 2.3B eff.; E4B 4.5B eff.; 12B; 25.2B/3.8B; 30.7B dense | e2b-qat 4.3 GB; e4b-qat 6.1 GB; 12b-qat 7.2/13 GB; 26b-qat 16/28 GB; 31b-qat 19/34 GB | 128K (E-sizes) / 256K | Apache-2.0 ([HF](https://huggingface.co/google/gemma-4-31B-it)) | "Pre-trained on 140+ languages." MMMLU 67.4/76.6/83.4/86.3/88.4. Long-context recall (MRCR-128k) 19.1/25.4/43.4/44.1/66.4. |
| **gpt-oss** 20b/120b ([Ollama](https://ollama.com/library/gpt-oss)) | 21B/3.6B; 117B/5.1B | 14 GB; 65 GB (MXFP4) | 128K | Apache-2.0 | "Mostly English, text-only" training data ([OpenAI](https://openai.com/index/introducing-gpt-oss/)). Thinking can be lowered but not turned off. |
| **Sarvam-30B / 105B** ([HF](https://huggingface.co/sarvamai/sarvam-30b)) | ~32B/2.4B; 106B/10.3B | GGUF Q4_K_M 19.6 GB / 64.2 GB [M: summed from HF file list] | 105B: 128K | Apache-2.0 | 22 Indian languages, trained from scratch ([blog](https://www.sarvam.ai/blogs/sarvam-30b-105b)). Not in the Ollama library. Ollama is said to run it via `hf.co/sarvamai/sarvam-30b-gguf:Q4_K_M` [U: not tested]. |
| **Inkling 2 Mini** ([HF](https://huggingface.co/thinkingmachines/Inkling-2-Mini)) | 26.4B/3.4B (5.4B effective, looped layers) | 19–20 GB | 1M | Apache-2.0 | Released 2026-11-20. The card warns of lower quality outside English, and minimum reasoning effort still reasons. |
| **Muse Glimmer 30B** ([HF](https://huggingface.co/meta-models/Muse-Glimmer-30B)) | 29.6B dense | 18 GB | 128K | Apache-2.0 | "100+ languages." Reasoning strength is set in the system prompt. |
| **Llama 4 Scout** ([Ollama](https://ollama.com/library/llama4)) | 109B/17B | 67 GB | 10M (as listed) | **Llama 4 Community License** (custom, gated) | Lists Hindi as an official language. Old (April 2025) and heavy. |
| **Ministral 3** / **Granite 4.2** / **GLM-4.7-Flash** | 3–14B; 3–30B; 30B/3B | 3–9 GB; 2–18 GB; 19 GB | 256K; 128K; 198K | Apache-2.0; Apache-2.0; not stated | Hindi is not in the language lists of [Ministral 3](https://ollama.com/library/ministral-3) or [Granite 4.2](https://ollama.com/library/granite4.2). [GLM-4.7-Flash](https://ollama.com/library/glm-4.7-flash) is focused on coding. |

**Not recommended:**
- The DeepSeek-R1 distills and Phi-4 are now outclassed. In the Ollama library they show as updated "1 year ago" with no newer small releases ([library](https://ollama.com/library)).
- NVIDIA's `nemotron-3.5-lightning` (30B/3B) has no license stated on its Ollama page ([Ollama](https://ollama.com/library/nemotron-3.5-lightning)).
- Ollama lists many `-cloud` tags. **The app must never pull them**: they run remotely, which breaks the local-first promise.

### A2. Hindi, Gujarati and Sanskrit evidence (weak, so we must test ourselves)

- **MMMLU includes Hindi** (HI_IN, plus 13 other languages) but not Gujarati or Sanskrit ([dataset](https://huggingface.co/datasets/openai/MMMLU)). MMMLU is therefore only a Hindi-adjacent signal.
  - Gemma 4: 76.6 (E4B), 83.4 (12B), 86.3 (26B-A4B), 88.4 (31B).
  - Qwen3.5: 76.1 (4B), 81.2 (9B), 85.9 (27B), 85.2 (35B-A3B), 86.7 (122B).
  - Qwen3.5 also scores 71–83 on INCLUDE and 66.6–78.3 on WMT24++ (machine translation, 55-language average) ([9B card](https://huggingface.co/Qwen/Qwen3.5-9B), [122B card](https://huggingface.co/Qwen/Qwen3.5-122B-A10B)).
  - We found no per-language Gujarati or Sanskrit numbers for any open model.
- **Sarvam claims an Indic lead using LLM-judged win rates against unnamed baselines** (about 89–90%) ([blog](https://www.sarvam.ai/blogs/sarvam-30b-105b)). Its own card shows MILU (a multi-task Indic understanding benchmark) at 76.8 for Sarvam-30B, *below* Qwen3-30B-Thinking at 82.6 ([HF](https://huggingface.co/sarvamai/sarvam-30b)). Treat Sarvam as worth testing, not as proven better.
- **Sanskrit is hard even for frontier models.** On IndicParam (11 low-resource Indic languages including Sanskrit, plus a Sanskrit–English code-mixed set), the best model, Gemini-2.5, averages 58% and GPT-5 averages 45% ([arXiv 2512.00333](https://arxiv.org/abs/2512.00333v2)). Classical Sanskrit→English translation stays hard even after fine-tuning: compounds, philosophical concepts and metaphor are the problems ([Mitrasaṃgraha](https://arxiv.org/abs/2601.07314)). **Design implication:** never let the local LLM free-translate śloka. Show the stored, attributed translation and have the LLM explain it.
- **Action:** before locking defaults, build a 60–100 item Ananta evaluation set in Hindi, Gujarati and Sanskrit, covering explanation, transliteration, faithfulness to a given passage, and tone. Run it on the shortlisted models on a real Mac.

### A3. Long context and instruction following

- **Long-context recall varies widely.** On MRCR v2 8-needle at 128k: Gemma 4 31B 66.4% versus 26B-A4B 44.1% ([HF](https://huggingface.co/google/gemma-4-31B-it)). On AA-LCR, Qwen3.5 scores 58.5 (35B-A3B) versus 66.1 (27B) and 66.9 (122B) ([HF](https://huggingface.co/Qwen/Qwen3.5-122B-A10B)).
  - **Practical setting:** 16–64K working context, 4–8K tokens of retrieved passages per turn, and a rolling conversation summary. Do not stuff whole texts into the prompt.
- **Instruction following:** Qwen3.5 IFEval 89.8–95.0 and IFBench 59.2–76.5 ([cards](https://huggingface.co/Qwen/Qwen3.5-122B-A10B)); Qwen3.8-27B IFBench 79.5; Muse Glimmer 77.0 ([Ollama](https://ollama.com/library/muse-glimmer)).

### A4. Thinking modes: how to control them

- **Ollama native API:** set `"think": false|true|"low"|"medium"|"high"`. Models that cannot turn thinking off fall back to their lowest level ([docs](https://docs.ollama.com/capabilities/thinking)). On the OpenAI-compatible endpoint, `reasoning_effort: "none"` maps to `false` on models that only support on/off ([docs](https://docs.ollama.com/api/openai-compatibility)).
- **Qwen3.5/3.6/3.8:** thinking is on by default. Turn it off with `chat_template_kwargs: {"enable_thinking": false}`. The `/think` and `/nothink` switches are not officially supported. Non-thinking sampling: temperature 0.7, top_p 0.8, top_k 20, presence_penalty 1.5 ([HF](https://huggingface.co/Qwen/Qwen3.6-35B-A3B)).
- **Gemma 4:** thinking turns on when `<|think|>` starts the system prompt. With thinking off, the larger models still emit an empty thought block. Recommended sampling: temperature 1.0, top_p 0.95, top_k 64 ([Ollama](https://ollama.com/library/gemma4)).
- **gpt-oss:** reasoning effort low/medium/high only ([OpenAI](https://openai.com/index/introducing-gpt-oss/)). **Inkling 2 Mini** also cannot fully disable reasoning ([HF](https://huggingface.co/thinkingmachines/Inkling-2-Mini)).
- **Ananta default:** thinking **off** for conversational turns, for lower latency and fewer wasted tokens. Use thinking at low effort only for an optional "reflect deeper" button. Strip any thinking text before it reaches TTS.

### A5. Speed on M-series

**Reported speeds:**
- **llama.cpp, LLaMA-7B Q4_0, generation speed** ([discussion #4167](https://github.com/ggml-org/llama.cpp/discussions/4167)) [R]:

  | Chip | Generation (tok/s) |
  |---|---|
  | M1 | 14 |
  | M4 | 24 |
  | M4 Pro (20-core GPU) | 51 |
  | M4 Max (40-core) | 83 |
  | M5 | 32 |
  | M5 Max | 120 |

- **Prompt processing (PP512) on the same table:** M4 221 tok/s versus M5 723, and M4 Max 886 versus M5 Max 3,220. The M5 generation's GPU neural accelerators roughly triple to quadruple prefill. That directly cuts RAG time-to-first-token. Note that the M5 rows were measured on a different llama.cpp commit.
- **M4 Max, 128 GB, high-power mode** ([blog](https://myblog-6mw.pages.dev/posts/local-llm-m4-max-benchmark-2026-05-10/)):
  - Qwen3.5-35B-A3B NVFP4 on Ollama: 107 tok/s
  - Qwen3.6-35B-A3B 4-bit on oMLX: 78 tok/s
  - Gemma 4 26B-A4B q4_K_M on Ollama: 75 tok/s
  - Qwen3.6-27B dense: 22 tok/s
- **Ollama 0.19 MLX** (chip not stated): Qwen3.5-35B-A3B prefill 1,810 tok/s, decode 112 tok/s ([Ollama](https://ollama.com/blog/mlx-apple-silicon)).
- **Multi-token prediction (MTP) speculative decoding** reportedly brings Qwen3.6-27B from about 7 to about 18 tok/s on a 48 GB M4 Pro [U: search snippet only] ([post](https://vinoth12940.github.io/blog/articles/genai-20260519-local-mtp-speculative-decoding/)).

**Our estimates [E]:** we scaled the 7B Q4_0 row by model size.
- On a base M4, a 7 GB 12B model decodes at about 12 tok/s and prefills at about 130 tok/s. A 3,000-token RAG prompt then takes about 20+ s before the first token.
- The same model on an M5: about 400 tok/s prefill, so about 7 s.
- For 8–24 GB machines: keep retrieved context to about 2–3K tokens, reuse a fixed system-prompt prefix (Ollama's MLX engine caches shared prefixes), and stream the output.

### A6. Per-tier recommendations

**GPU memory budget.** By default macOS lets the GPU use roughly two-thirds to three-quarters of RAM. This limit is not officially documented, and it can be raised with the `iogpu.wired_limit_mb` setting (`sysctl`) ([note](https://github.com/ivanopcode/devnote-override-macos-metal-vram-cap), [MLX docs](https://ml-explore.github.io/mlx/build/html/python/_autosummary/mlx.core.set_wired_limit.html)) [R/U]. We assume about 3–4 GB is reserved for the embedding model, reranker, STT, TTS and the app, and we never ask users to change the limit.

**How the tiers fit [E]:**
- **8 GB:** the only Gemma 4 that fits is E2B. E4B QAT at 6.1 GB is too close to the roughly 5 GB GPU budget, so **Qwen3.5-4B** (3.3 GB) is primary.
- **16 GB:** Gemma 4 12B (7.2–7.7 GB) beats Qwen3.5-9B on MMMLU (83.4 vs 81.2) and has 256K context with documented long-context recall.
- **24 GB:** the 16 GB Gemma 4 26B-A4B would consume the whole roughly 16–18 GB budget. Stay on 12B with a larger context.
- **32 GB:** Gemma 4 26B-A4B fits with headroom and is fast.
- **48 GB and up:** Qwen3.6-35B-A3B. On AA's April index the Qwen3.5 35B-A3B predecessor scored 37 versus 31 for Gemma 4 26B-A4B ([AA](https://artificialanalysis.ai/articles/sub-32b-open-weights)). Gemma 4 31B stays the "quality over speed" alternate for its long-context recall.
- **128 GB+:** Qwen3.5-122B-A10B (81 GB) is the strongest Apache-2.0 model in the Qwen line-up. Its MMMLU and INCLUDE scores are also the highest in that line-up.

| Tier | Primary (Ollama tag) | num_ctx | Alternates |
|---|---|---|---|
| 8–15 GB | `qwen3.5:4b-q4_K_M` | 8K | `gemma4:e2b-it-qat`, `qwen3.5:2b-q4_K_M` |
| 16–23 | `gemma4:12b-nvfp4` (fallback `gemma4:12b-it-qat`) | 16K | `qwen3.5:9b-nvfp4`, `gemma4:e4b-it-qat` |
| 24–31 | `gemma4:12b-nvfp4` | 32K | `gpt-oss:20b` (English-only), `qwen3.5:9b-mxfp8` |
| 32–47 | `gemma4:26b-nvfp4` (fallback `gemma4:26b-a4b-it-qat`) | 32K | Sarvam-30B GGUF [U], `qwen3.8:27b-nvfp4`, `gpt-oss:20b` |
| 48–63 | `qwen3.6:35b-a3b-nvfp4` (fallback `-q4_K_M`) | 64K | `gemma4:26b-mxfp8`, `gemma4:31b-nvfp4`, Sarvam-30B |
| 64–95 | `qwen3.6:35b-a3b-mxfp8` (fallback `-q8_0`) | 64K | `gemma4:31b-mxfp8`, `qwen3.8:27b-mxfp8`, `inkling-2-mini:26b-a5b` |
| 96–127 | `qwen3.6:35b-a3b-mxfp8` | 128K | `gpt-oss:120b` (65 GB, English), Sarvam-105B GGUF (64 GB) [U], `gemma4:31b-mxfp8` |
| 128+ | `qwen3.5:122b-a10b` | 64K | `gpt-oss:120b`, Sarvam-105B, `qwen3.6:35b-a3b-mxfp8` (speed) |

`-nvfp4` and `-mxfp8` are Ollama's MLX-format tags. On Ollama's MLX engine, NVFP4 is said to be about 20% faster than q4_K_M and to "roughly halve" 4-bit quality loss ([Ollama](https://ollama.com/blog/mlx-performance)) [R]. Keep a GGUF fallback tag in case the MLX path misbehaves on a given model or OS.

### A7. Honest quality gap versus frontier cloud models

- **Overall capability:** on AA's April 2026 index, Qwen3.5-27B (reasoning) scored 42 and Gemma 4 31B scored 39, which matches GPT-5 at medium or low effort. The leading cloud models scored 57–60. Gemma 4 26B-A4B scored 31 and gpt-oss-20B about 24 ([AA](https://artificialanalysis.ai/articles/sub-32b-open-weights), [AA](https://www.artificialanalysis.ai/articles/recent-open-weights-model-launches)). The frontier has moved since then (GPT-6.2, Gemini 4) [U: search snippet].
- **Knowledge and hallucination is the bigger gap:** −42/−45 versus −10 on AA-Omniscience. Ask a local model to quote or attribute verses from memory and it will often be confidently wrong.
- **What users will notice:**
  - Thinner cultural and doctrinal nuance, especially across sampradāyas (traditions).
  - Weaker Gujarati and Sanskrit.
  - Repetition in long sessions.
  - Slower first tokens on small Macs.
- **Mitigations:**
  - Strict grounding: answer only from the retrieved passages, cite them, and say "I don't know."
  - Curated knowledge cards and short responses.
  - The optional consent-gated cloud model for "deep study" questions.

---

## B. Runtimes

| Runtime | Apple Silicon engine | Install | OpenAI-compatible features | Verdict |
|---|---|---|---|---|
| **Ollama** 0.40.19 (MIT) | MLX engine (preview in 0.19, March 2026; heavy MLX work through 0.40.x) plus a llama.cpp/Metal backend ([releases](https://github.com/ollama/ollama/releases)) | `curl -fsSL https://ollama.com/install.sh \| sh` (shown on the [macOS download page](https://ollama.com/download/mac)) or `brew install ollama && brew services start ollama` ([Homebrew](https://formulae.brew.sh/formula/ollama)); app requires macOS 14+ ([docs](https://docs.ollama.com/macos)) | `/v1/chat/completions` (stream, `response_format`, tools, `reasoning_effort`), `/v1/responses`, `/v1/embeddings`, `/v1/audio/speech\|transcriptions` ([docs](https://docs.ollama.com/api/openai-compatibility)) | **Default** |
| **llama.cpp** 1.1.0 (MIT) | Metal | `brew install llama.cpp` ([Homebrew](https://formulae.brew.sh/formula/llama.cpp)) | `llama-server`: chat, embeddings, `/v1/rerank`, `--json-schema`, `--grammar`, `--reasoning-budget`, `--chat-template-kwargs`, `--api-key`, `-c` ([README](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)) | Power-user fallback; can host the reranker |
| **LM Studio** (proprietary, free for work) | MLX engine plus llama.cpp | `curl -fsSL https://lmstudio.ai/install.sh \| bash`, then `lms daemon up` ("llmster") ([docs](https://lmstudio.ai/docs/developer/core/headless)) | `response_format` JSON schema (Outlines on MLX, grammar on GGUF) ([docs](https://lmstudio.ai/docs/developer/openai-compat/structured-output)) | Good GUI alternative. Not open source; redistribution terms unchecked ([blog](https://www.lmstudio.ai/blog/free-for-work)) |
| **mlx_lm.server** (MIT) | MLX | `pip install mlx-lm` (0.32.2) | `/v1/chat/completions` and `/v1/models` only. No documented `response_format`. `max_tokens` defaults to 512. Its own docs say it is not suited to production because its security checks are basic ([SERVER.md](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/SERVER.md)) | Development and experiments only |

**Speed versus simplicity.** MLX-based engines are fastest on Apple Silicon: 58 → 112 tok/s in Ollama's own A/B test of the same model ([Ollama](https://ollama.com/blog/mlx-apple-silicon)). Ollama is also the simplest for a non-technical user: one installer, a tagged model registry, `ollama pull`, and automatic engine selection. It also ships the MLX engine.

**Ollama settings Ananta should manage** ([FAQ](https://docs.ollama.com/faq), [context](https://docs.ollama.com/context-length)):
- **Context:** the default context is 4K under 24 GiB of GPU memory, 32K at 24–48 GiB, and **256K at 48 GiB or more**. On big Macs, the 256K default reserves memory needlessly.
  - The OpenAI-compatible API cannot set `num_ctx`. Either call native `/api/chat` with `options.num_ctx`, or create a derived model with a Modelfile `PARAMETER num_ctx`, or set `OLLAMA_CONTEXT_LENGTH`.
- **Keep-alive:** the default is 5 minutes. Set `OLLAMA_KEEP_ALIVE=30m`, or `keep_alive` per request, so a meditation pause doesn't reload a 20 GB model.
- **Network exposure:** keep `OLLAMA_HOST` at 127.0.0.1. Only the Ananta backend should be reachable on the LAN.
- **KV cache:** `OLLAMA_KV_CACHE_TYPE` is global (default f16).
- **Parallel requests:** with MLX on Metal, `OLLAMA_NUM_PARALLEL` is chosen automatically.
- **Environment variables for the Mac app** are set with `launchctl setenv`.
- **Structured output:** use native `format: <JSON schema>` (or `"json"`), or `response_format` on the OpenAI-compatible endpoint. Use temperature 0. Ollama's cloud does not support structured output ([docs](https://docs.ollama.com/capabilities/structured-outputs)). For extraction calls, disable thinking.

**Headless install plan (installer script):**
1. Detect `sysctl hw.memsize`, the chip, and the macOS version.
2. Install Ollama with the official script, or reuse an existing install. Start the service.
3. Run `ollama pull <tier primary>`, the embedding model if served by Ollama, and the voice packs (pip/MLX).
4. Create `ananta-llm` from a Modelfile that pins `num_ctx` and the sampling settings.
5. Run a 20-token smoke test and record tok/s, so the app can drop a tier if it is too slow.

**[U]:** it is unconfirmed whether the Homebrew-built formula includes the MLX engine. Prefer the official script or app.

---

## C. Embeddings and rerankers (multilingual hybrid retrieval)

| Model | Params / dims / max tokens | License | Indic evidence |
|---|---|---|---|
| **BAAI/bge-m3** ([HF](https://huggingface.co/BAAI/bge-m3)) | 568M / 1024 / 8192; dense + sparse + multi-vector | MIT | Hindi-BEIR average NDCG@10 about 47.3 versus about 39.9 for multilingual-e5; best in 8 of 13 languages on IndicRAGSuite [U: search snippets of [2408.09437](https://arxiv.org/abs/2408.09437), [2506.01615](https://arxiv.org/abs/2506.01615)] |
| **intfloat/multilingual-e5-small / base / large** ([HF](https://huggingface.co/intfloat/multilingual-e5-small)) | 118M/384, 278M/768, 560M/1024; 512 tokens; needs `query:` / `passage:` prefixes | MIT | Language tags include hi, gu, sa, ta. e5-large best for Hindi and Gujarati MRR on IndicRAGSuite [U] |
| **Qwen3-Embedding 0.6B / 4B / 8B** ([HF](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B)) | 1024 / 2560 / 4096 dims (adjustable down to 32); 32K tokens | Apache-2.0 | MTEB-multilingual 64.33 / 69.45 / 70.58. No Indic-specific numbers. Ollama `qwen3-embedding:0.6b` is 639 MB ([tags](https://ollama.com/library/qwen3-embedding/tags)) |
| **google/embeddinggemma-2** ([card](https://gemma.ai/models/embeddinggemma/model-card-v2/)) | 270M text-only (740M multimodal) / 768 (adjustable to 128) / 8K | Apache-2.0 (v1 was Gemma-licensed and gated) | MTEB-multilingual-v2 61.36. **Never run in float16** (it returns NaN) |
| **nomic-embed-text-v2-moe** ([HF](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe)) | 475M (305M active) / 768 / 512 | Apache-2.0 | MIRACL 65.8 |
| **Snowflake arctic-embed-l-v2.0** | — | Apache-2.0 (license tag via the HF API) | Not reviewed |
| **jina-embeddings-v3/v5**, **jina-reranker-v2/v3** | — | **CC-BY-NC-4.0** (HF API) | **Excluded**: non-commercial license |

**Rerankers.** A reranker re-scores the top retrieved passages with a heavier model.
- **bge-reranker-v2-m3:** Apache-2.0, 0.6B, built on bge-m3 ([HF](https://huggingface.co/BAAI/bge-reranker-v2-m3)).
- **Qwen3-Reranker 0.6B / 4B / 8B:** Apache-2.0. MMTEB-R 66.36 / 72.74 / 72.94. Uses yes/no logits plus an instruction ([HF](https://huggingface.co/Qwen/Qwen3-Reranker-0.6B)).
- **Jina rerankers:** non-commercial, excluded.
- **Serving:** Ollama documents no rerank endpoint. Run the reranker in-process (sentence-transformers `CrossEncoder`) or with `llama-server --reranking` (GGUF: `gpustack/bge-reranker-v2-m3-GGUF`).

**Our measurements on a 4-core Xeon @ 2.3 GHz** [M]
- **Setup:** torch 2.15 CPU, sentence-transformers 6.3, float32, batch 32, synthetic English passages of about 170 tokens. Throwaway script, not committed: `/tmp/claude-0/s/694067955099/scratchpad/scripts/embbench.py`.
- **Cross-lingual check:** one English query ("the soul is never born and never dies…") against Bhagavad Gītā 2.20 in Devanagari Sanskrit, IAST transliteration, and Hindi/Gujarati/Tamil paraphrases, plus three distractors. This is one query, so it is anecdotal, not a benchmark.

| Model (float32) | Params / dims | Passages/s | Est. hours for 100k passages | Query latency | Cross-lingual check: rank of Devanagari verse / IAST verse among 8 candidates |
|---|---|---|---|---|---|
| multilingual-e5-small | 118M / 384 | **37.7** | **0.74** | 17 ms | Devanagari above all 3 distractors; **IAST below one distractor** (Hindi) |
| **multilingual-e5-base** | 278M / 768 | **11.2** (10.8 in an earlier run) | **2.5** | 35 ms | Devanagari and IAST both above all distractors (IAST by a margin of only 0.004) |
| embeddinggemma-2 (text-only) | 271M / 768 | 5.2 | 5.4 | 83 ms | Both above all distractors (IAST by 0.001) |
| bge-m3 (dense only) | 568M / 1024 | 3.0 (0.9 under heavy contention from other jobs) | 9.2 | 126 ms | Devanagari above distractors by a margin of 0.19; **IAST below two distractors** |
| Qwen3-Embedding-0.6B (with instruction prefix) | 596M / 1024 | 1.7–2.0 | 14–16 | 200–550 ms | Both above all distractors; largest IAST margin (0.14) |
| bge-reranker-v2-m3 (CrossEncoder) | 568M | 20 pairs in **6.8 s** | — | — | For an English question about BG 2.47, the English translation scored 0.108, the Hindi 0.003, and the Devanagari original about 0.0. **Rerank on the translation text, not the Sanskrit** |

**Notes on the measurements.**
- **The container is shared with other agents' jobs.** The 1-minute load average was 2.6–4.0 during these runs, and above 5 in the earlier contended bge-m3 run. Treat the absolute numbers as pessimistic and the relative ordering as robust.
- **Load models in float32 on CPU.** Qwen3-Embedding's config says bfloat16, and recent transformers versions honor that by default, which runs very slowly on CPU. EmbeddingGemma-2 must not run in float16.
- **The cross-lingual "distractors" are hard negatives:** BG 2.47 in Devanagari and in Hindi, plus an English Gītā narrative line. With one query this is anecdotal. Still, every model placed the Devanagari verse above all of them, and IAST is the weak spot for bge-m3 and e5-small. That supports also indexing Devanagari and translations, and using BM25 for IAST.

**Recommendation.**
- **Default: `intfloat/multilingual-e5-base`** for dense vectors, plus **BM25 over both Devanagari and IAST** for the lexical side.
  - It fits the stated constraint (indexing 50k–150k passages on a 4-core dev CPU, about 1.2–3.7 h [M]).
  - It is MIT-licensed and explicitly covers hi/gu/sa/ta. Its larger sibling e5-large reportedly tops Hindi and Gujarati MRR on IndicRAGSuite [U]. On Hindi-BEIR, though, mE5 trails bge-m3 (about 39.9 vs 47.3) [U].
  - Its 512-token limit matches verse-sized chunks.
- **Mac upgrade path:** `BAAI/bge-m3` on the Mac via PyTorch on the Apple GPU (MPS) or ONNX. It has stronger published Hindi retrieval and supports 8K-token chunks.
- **Avoid mixed vectors.** Rebuild the index on whichever device will serve queries, and store the model name and version in the index. Vectors from different runtimes or quantizations (for example Ollama GGUF versus PyTorch float32) must not be mixed.
- **Development-only option:** `multilingual-e5-small` (37.7 passages/s) for fast iteration.
- **Reranker:** `bge-reranker-v2-m3` over the top 20 candidates, scored against each passage's **translation or commentary text**, not the Sanskrit original (see the test above).
  - Enable it by default only on Macs with ≥16 GB RAM, or when the user turns on "deep search". On the dev CPU it costs about 7 s per query.
  - Qwen3-Reranker-4B is the high-RAM upgrade.
- **Indexing tips:** index every verse in three forms: Devanagari, IAST, and the translation. Normalize IAST and Harvard-Kyoto transliteration with `indic_transliteration`. Query expansion can transliterate Latin-typed Sanskrit terms to Devanagari.

---

## D. Speech-to-text (offline, Mac)

| Option | Languages | Size | License | Python-callable? | Notes |
|---|---|---|---|---|---|
| **mlx-whisper** 0.4.3 + **whisper-large-v3-turbo** ([HF](https://huggingface.co/openai/whisper-large-v3-turbo)) | Whisper language codes include hi, gu, ta, sa ([tokenizer](https://raw.githubusercontent.com/openai/whisper/main/whisper/tokenizer.py)) | 1.6 GB MLX [M: HF file list] | MIT | Yes | Reportedly about 2× faster than whisper.cpp on turbo [U: search snippet] ([notes](https://notes.billmill.org/dev_blog/2026/01/updated_my_mlx_whisper_vs._whisper.cpp_benchmark.html)) |
| **whisper.cpp** ([repo](https://github.com/ggml-org/whisper.cpp)) | Same | large ≈ 2.9 GiB disk / 3.9 GB RAM | MIT | Via `pywhispercpp` (MIT) or `whisper-server` | Metal GPU. Core ML encoder ">3× faster than CPU". Voice-activity detection (VAD) via Silero |
| **faster-whisper** ([repo](https://github.com/SYSTRAN/faster-whisper)) | Same | — | MIT | Yes | CUDA or CPU only, no Metal. Best choice for the **Linux dev box** |
| **lightning-whisper-mlx** | Same | — | — | Yes | Last release April 2024 ([PyPI](https://pypi.org/project/lightning-whisper-mlx/)). **Stale; skip** |
| **WhisperKit / argmax-cli** ([repo](https://github.com/argmaxinc/WhisperKit)) | Whisper languages | — | MIT | Via the local OpenAI-style server: `argmax-cli serve` exposes `/v1/audio/transcriptions` | Swift. `brew install whisperkit-cli`. On an M4 16 GB, the `medium` model ran at 0.22–0.31× real time (RTF) on English [R] ([bench](https://larryxiao.github.io/openquack/blog/2026-05-whisper-mac-bench.html)) |
| **Parakeet-TDT-0.6B-v3** + `parakeet-mlx` 0.8.0 ([HF](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3), [repo](https://github.com/senstella/parakeet-mlx)) | 25 European languages; **no Hindi** | 2.5 GB MLX | CC-BY-4.0 | Yes | Fastest option; punctuation and capitalization; chunked long audio; streaming |
| **Canary-1B-v2** ([HF](https://huggingface.co/nvidia/canary-1b-v2)) | 25 European languages | 1B | CC-BY-4.0 | NeMo | Base model of Indic-Transcribe |
| **Indic-Transcribe core/flex** ([HF](https://huggingface.co/bodhan-ai/indic-transcribe-core)) | English (Indian accent) + 22 scheduled languages incl. **hi, gu, sa, ta**; Hinglish and code-mixing | 1.2B; 4.6 GB checkpoint | **Indic Open Model License v1.0**: gated; share-alike for derivatives; hosting as an API requires approval | transformers (`trust_remote_code`) or NeMo | Self-reported Voice-of-India word error rate (WER): hi 3.5, gu 9.2, ta 9.0. Clips over 45 s need chunking. Mac MPS support unverified; community Core ML ports exist |
| **IndicConformer-600M** ([HF](https://huggingface.co/ai4bharat/indic-conformer-600m-multilingual)) | 22 languages incl. hi, gu, **sa**, ta | 600M | MIT (gated) | transformers / ONNX | Hindi WER 13.2 (Vaani). Punctuation behavior undocumented |
| **Qwen3-ASR-1.7B / 0.6B** ([HF](https://huggingface.co/Qwen/Qwen3-ASR-1.7B)) | 30 languages incl. **Hindi**, not Gujarati | 2B | Apache-2.0 | `qwen-asr`; MLX ports `mlx-community/Qwen3-ASR-*` | Streaming only via vLLM |
| **Apple SpeechAnalyzer / SpeechTranscriber** (macOS 26) | Launch languages reportedly exclude Hindi [U] ([blog](https://blog.addpipe.com/apple-speechanalyzer-api/)) | System | — | **Swift-only**; needs a helper binary | Check `supportedLocales` at run time ([docs](https://developer.apple.com/documentation/speech/speechtranscriber)). An informal M2 Pro test: Apple 9 s, Whisper-turbo 40 s, Parakeet 2 s for 7.5 min of audio [R] ([9to5Mac](https://9to5mac.com/2025/07/03/how-accurate-is-apples-new-transcription-ai-we-tested-it-against-whisper-and-parakeet/)) |
| **SFSpeechRecognizer** (on-device mode) | Dictation locales | System | — | Via PyObjC (`pyobjc-framework-Speech` 13.1) | On-device Hindi unconfirmed; check `supportsOnDeviceRecognition` ([docs](https://developer.apple.com/documentation/speech/sfspeechrecognizer)). Permission prompts make it brittle for a server process |
| **Ollama `/v1/audio/transcriptions`** | Model-dependent | — | — | Yes | Endpoint exists ([docs](https://docs.ollama.com/api/openai-compatibility)), but which local models serve it, and how well they handle Hindi, is unclear [U] |

**Indic accuracy context.** On the Vistaar Hindi benchmark set (AI4Bharat), the Whisper fine-tune IndicWhisper averages 13.6% word error rate, versus 18.6–23.9 for Google, Azure and NVIDIA systems of that era ([Vistaar](https://github.com/AI4Bharat/vistaar), MIT). Its Gujarati average is still 22.8.
- We found no clean zero-shot whisper-large-v3 numbers for Hindi or Gujarati [U]. Expect Gujarati and Sanskrit dictation to need correction.
- Apache-2.0 fine-tunes exist: `vasista22/whisper-hindi-large-v2` and `vasista22/whisper-gujarati-medium` (verified via the HF API).

**Sanskrit terms.** Pass a glossary prompt to Whisper (Kṛṣṇa, Arjuna, dharma, Bhagavad Gītā, Upaniṣad…). Whisper follows the spelling and style of the prompt, and only the last 224 tokens are used ([OpenAI guide](https://developers.openai.com/cookbook/examples/whisper_prompting_guide)). After transcription, map common misspellings to canonical forms using the corpus glossary.

**Recommendation.**
- **Default:** `mlx-whisper` with `whisper-large-v3-turbo`, VAD-chunked, language auto-detected or user-chosen, plus the glossary prompt.
- **8 GB tier:** use `whisper-small`.
- **English-only speed path:** `parakeet-mlx` (CC-BY-4.0 requires attribution).
- **Optional "Indic voice pack":** IndicConformer (MIT) first, for simple licensing. Offer Indic-Transcribe-core for better Hindi, Gujarati and code-mixed accuracy only after a license review.
- **Linux dev:** `faster-whisper` on CPU.
- **Apple's native APIs:** postpone. A Swift sidecar is a reasonable later addition.
- **Critical for iPhone use:** browsers expose the microphone only in a *secure context* (HTTPS or localhost) ([MDN](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia)). Over the LAN, Ananta must serve HTTPS with a locally trusted certificate, or voice input on the iPhone will not work.

---

## E. Text-to-speech (offline)

| Option | Languages | Size | License | Notes |
|---|---|---|---|---|
| **Kokoro-82M** ([HF](https://huggingface.co/hexgrad/Kokoro-82M)); `kokoro-onnx` 0.6.1 (MIT) ([repo](https://github.com/thewh1teagle/kokoro-onnx)); also via mlx-audio | en-US/GB, hi, ja, zh, fr, es, it, pt | ~300 MB (~80 MB quantized) | Apache-2.0 | `af_heart` graded A, `bf_emma` B−. The **4 Hindi voices are graded C** ([VOICES](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md)). "Near real-time on M1" (CPU) |
| **Indic Parler-TTS** ([HF](https://huggingface.co/ai4bharat/indic-parler-tts)) | 21 languages incl. **hi, gu, sa**, Indian English | 0.9B | Apache-2.0 (gated) | Style set by a text description ("calm, slow, very clear audio"). Named voices: Rohit/Divya (hi), Yash/Neha (gu). Native-speaker score: Sanskrit 99.8, Hindi 84.8, Gujarati 75.4. Mac speed unmeasured |
| **Indic-Speak** ([HF](https://huggingface.co/bodhan-ai/indic-speak)) | 13 production languages incl. hi, gu, en; 10 preview incl. **sa** | ~3.8B (Llama-3.2-3B base) | Indic Open Model License, **plus Llama terms upstream** | About 95 library voices, no cloning. About 200 ms to first audio (hardware unstated) |
| **Maya2 Native** ([HF](https://huggingface.co/maya-research/maya2-native)) | 11 Indic languages + English (hi, gu, ta; **no sa**) | 2.5B | Apache-2.0 | 20 voices plus zero-shot cloning. The card does not establish Mac support; mlx-audio lists it ([mlx-audio](https://github.com/Blaizzy/mlx-audio)) [U] |
| **Piper** (`piper-tts` 1.9.0) ([repo](https://github.com/OHF-Voice/piper1-gpl)) | hi (pratham, priyamvada, rohan), gu, ta voices exist | small (medium quality, 22 kHz) | Code **GPL-3.0**. Voices: hi `pratham`/`priyamvada` **CC-BY-NC-SA**; hi `rohan` uses the IIT-M IndicTTS license; gu `google` CC-BY-SA ([model cards](https://huggingface.co/rhasspy/piper-voices)) | Light, but there are license traps. Run it as a separate process if used |
| **MeloTTS** ([repo](https://github.com/myshell-ai/MeloTTS)) | English incl. **Indian English** voice; es, fr, zh, ja, ko | small | MIT | A possible Indian-English voice; quality unassessed |
| **Kitten TTS nano** ([HF](https://huggingface.co/KittenML/kitten-tts-nano-0.2)) | English | 15M params, <25 MB | Apache-2.0 | 8 GB fallback |
| **Qwen3-TTS 0.6B/1.7B** ([HF](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice)) | 10 languages, **no Hindi** | 0.6–1.7B | Apache-2.0 | Instruction-controlled style. Base models do 3 s voice cloning |
| **Chatterbox** ([repo](https://github.com/resemble-ai/chatterbox)) | Multilingual V3 has 23 languages incl. hi | 0.5B | MIT | **Retired August 2026.** Built around cloning; audio is watermarked |
| **Orpheus 3B** (+ Hindi research release), **Sesame CSM-1B** | en (+hi) / en | 3B / 1B | Apache-2.0 tags but gated; Llama-based upstream [U] | Heavy and English-centric |
| **Avoid (non-commercial weights):** XTTS-v2 (Coqui Public Model License) ([HF](https://huggingface.co/coqui/XTTS-v2)), F5-TTS (CC-BY-NC-4.0), Fish S1-mini (CC-BY-NC-SA), Voxtral-4B-TTS (CC-BY-NC; has Hindi) ([HF](https://huggingface.co/mistralai/Voxtral-4B-TTS-2603)), rumik-oss-1 (NC), Ollama `phonon` 40M and multilingual checkpoints (CC-BY-NC; the 31M English checkpoint is Apache-2.0) ([Ollama](https://ollama.com/library/phonon)) | | | | |
| **macOS `say`** | Lekha (hi_IN), Rishi/Veena (en_IN) [U: community lists] ([gist](https://gist.github.com/mculp/4b95752e25c456d425c6)) | System | Built in | Zero install but robotic. Siri voices are not available to `say`. Check with `say -v '?'` |

**Voice cloning and consent.** Chatterbox, IndicF5, Qwen3-TTS-Base and Maya2 can clone a voice from a few seconds of audio. IndicF5's terms prohibit unauthorized cloning ([HF](https://huggingface.co/ai4bharat/IndicF5)). **Ananta should ship only built-in voices and no cloning feature**, especially to avoid imitating real gurus or reciters.

**Recommendation (calm default).**
1. **English:** Kokoro `af_heart` (or `bf_emma`) at about 0.9× speed. Synthesize sentence by sentence, streaming from the LLM output, so audio starts after the first sentence. Use mlx-audio's OpenAI-compatible `/v1/audio/speech` on the Mac and `kokoro-onnx` on Linux.
2. **Verses and Indic replies:** the optional Indic Parler-TTS pack, voice Divya or Rohit with the description "calm, slow, very clear audio".
   - Always send **Devanagari** text, never IAST, to Indic voices, and never send Sanskrit verses to the English voice. Play the stored translation in English instead.
   - Pre-render audio for popular verses offline to hide latency.
3. **Fallback:** macOS `say` with Lekha or Rishi when no neural voice is installed. Kitten TTS on 8 GB Macs.
4. **Later:** evaluate Maya2 Native (Apache-2.0) and Indic-Speak (license review needed) for warmer Hindi and Gujarati.

---

## F. Fine-tuning feasibility (MLX LoRA)

**Feasible.**
- `mlx_lm.lora` supports LoRA, DoRA, full fine-tuning, and QLoRA (LoRA on an already-quantized model), with chat, tools, completions and text formats.
- Memory tips: use a quantized base, a smaller batch, fewer layers, and gradient checkpointing. One cited figure: about 250 tok/s for Mistral-7B on an M1 Max 32 GB ([LORA.md](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/LORA.md)).
- QLoRA on Qwen3.5-4B/9B or Gemma 4 E4B/12B is plausible on 16–32 GB Macs [E].

**Caveats.**
- `mlx_lm.fuse` exports GGUF only for Llama, Mistral and Mixtral architectures.
- Ollama said in March 2026 that custom fine-tunes were "not yet easy to import" into its MLX engine ([Ollama](https://ollama.com/blog/mlx-apple-silicon)).
- So a tuned Qwen or Gemma adapter may force us onto `mlx_lm.server`, a runtime its own docs call not production-ready.

**When it would help:**
- A consistent voice and persona (gentle, non-dogmatic, avoids prescriptive religious rulings).
- Reliable citation formatting.
- Sanskrit transliteration conventions.
- Tradition-sensitive refusal style.

**When it would not help:**
- Factual knowledge of scriptures. RAG does this better, and fine-tuning can increase confident misquotation.
- Every model upgrade, which happens every 3–6 months and would mean retraining.

**Recommendation: do not fine-tune the LLM in v1.** Invest instead in:
1. Prompts, few-shot examples and output schemas.
2. An evaluation set (§A2).
3. Possibly **fine-tuning the embedding model** on (question → verse) pairs later. That is cheaper and directly improves retrieval. Mitrasaṃgraha shows domain fine-tuning helps Sanskrit tasks ([arXiv](https://arxiv.org/abs/2601.07314)).

Revisit LLM LoRA only if the evaluation shows persistent tone or format failures that prompting cannot fix.

---

## G. Hardware tier experience (what users should expect)

Speeds are [E] unless cited: estimated from the llama.cpp table ([#4167](https://github.com/ggml-org/llama.cpp/discussions/4167)) and the M4 Max blog. Assumes no other heavy apps are open. "TTFT" is time to first token with a 3K-token RAG prompt.

| RAM | LLM | Expected experience | Voice |
|---|---|---|---|
| **8 GB** | Qwen3.5-4B | About 15–25 tok/s on M1–M3 base chips [E]. TTFT about 5–10 s at 2K context. Simple, sometimes shallow answers. Hindi plausible (MMMLU 76); Gujarati and Sanskrit weak. Suggest the opt-in cloud model for deep questions | whisper-small; Kokoro or Kitten; no Indic TTS pack |
| **16 GB** | Gemma 4 12B | About 7 (M1) to 16 (M5) tok/s [E]. TTFT about 20 s on M4 and about 7 s on M5 at 3K context [E]. Coherent and warm, with occasional shallowness | whisper-turbo; Kokoro; Indic pack loaded on demand |
| **24 GB** | Gemma 4 12B with 32K context | As at 16 GB, with longer conversational memory and voice packs resident | Full voice |
| **32 GB** | Gemma 4 26B-A4B | MoE: roughly 25–35 tok/s on base chips [E]; about 42 (low-power) to 75 (high-power) tok/s reported on M4 Max. TTFT a few seconds. Clearly better nuance | Full voice plus Indic packs |
| **48 GB** | Qwen3.6-35B-A3B | 78–107 tok/s reported on M4 Max for this class; lower on Pro chips | Full |
| **64 GB** | Qwen3.6-35B-A3B at 8-bit, or Gemma 4 31B | Near-lossless quantization. Dense 31B gives better long-context recall at about 7–22 tok/s (reported range for dense 27–31B on M4 Max) | Full |
| **96 GB** | As 64 GB, or gpt-oss-120b / Sarvam-105B | Room for 128K context and parallel jobs (indexing while chatting) | Full |
| **128 GB+** | Qwen3.5-122B-A10B | Best local quality (MMMLU 86.7, INCLUDE 82.8). No Mac speed numbers found [U] | Full |

---

## H. Biggest uncertainties and what to verify on a real Mac

1. **Gujarati and Sanskrit quality of every candidate:** no public per-language evidence exists. Run the Ananta evaluation set.
2. **MLX-engine coverage:** whether each tag actually loads on Ollama's MLX engine, rather than silently falling back to llama.cpp. Also whether the brew build includes MLX.
3. **Sarvam GGUF on Ollama:** whether the `bailingmoe2` architecture runs under Ollama. It is untested.
4. **The real GPU memory cap per machine,** and the memory pressure with voice models resident.
5. **Voice-model speed on Mac:** Indic Parler-TTS, Indic-Transcribe and IndicConformer on MPS. Licensing of Indic-Transcribe and Indic-Speak (Indic Open Model License plus upstream Llama and NVIDIA terms) also needs review.
6. **Apple Speech APIs:** Hindi availability on macOS 26 must be checked at run time.
