# Phase II experiment log

Every experiment: id, date, question, setup (code commit, model, data), result with the file it is in, and the
decision it led to. Failed experiments stay here.

## E1 — Gemma 4 26B-A4B (UD-IQ3_S) on the frozen Phase I pipeline, 15 scenarios
- 2026-12-05 00:58: the first attempt was OOM-killed in the 15 GB container (llama-server anon-rss 12.4 GB at load: Ollama repacks
  weights into anonymous memory for CPU). Restarted 01:05 with the runner option `use_mmap: true`, passed through a
  benchmark-only env hook (`ANANTA_OLLAMA_OPTIONS`) added to the frozen worktree's `llm/client.py`. The hook changes memory
  handling only, not prompts or sampling. This container is not a Mac; speeds here say nothing about Apple Silicon.
