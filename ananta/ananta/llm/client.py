"""Language-model providers.

  * ollama    — local, native API (/api/chat): JSON-schema structured output, `think` control, num_ctx,
                keep_alive. The default on the Mac.
  * openai    — any OpenAI-compatible server: LM Studio, llama.cpp `llama-server`, mlx_lm.server, vLLM.
  * anthropic — OPTIONAL external model. Only used when the user has explicitly enabled it in Settings and
                accepted the disclosure of exactly what is sent. Never a default; never silently used.

All providers expose:
    chat(messages, json_schema=None, temperature, max_tokens) -> str
    stream(messages, temperature, max_tokens) -> iterator of text deltas
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Iterator

import httpx

_THINK = re.compile(r"<think>.*?</think>\s*", re.S)


def strip_think(s: str) -> str:
    return _THINK.sub("", s)


@dataclass
class LLMConfig:
    provider: str = "ollama"                 # ollama | openai | anthropic
    model: str = "qwen3:8b"
    host: str = "http://127.0.0.1:11434"
    api_key: str | None = None
    num_ctx: int = 16384
    keep_alive: str = "30m"
    think: bool = False                      # reasoning models: hidden reasoning off by default (latency)
    timeout: float = 900.0


class LLMError(RuntimeError):
    pass


class LLM:
    def __init__(self, cfg: LLMConfig):
        self.cfg = cfg
        self.http = httpx.Client(timeout=httpx.Timeout(cfg.timeout, connect=10))

    # ------------------------------------------------------------------ public
    def chat(self, messages: list[dict], json_schema: dict | None = None, temperature: float = 0.4,
             max_tokens: int = 2048) -> str:
        p = self.cfg.provider
        if p == "ollama":
            return self._ollama(messages, json_schema, temperature, max_tokens)
        if p == "openai":
            return self._openai(messages, json_schema, temperature, max_tokens)
        if p == "anthropic":
            return self._anthropic(messages, json_schema, temperature, max_tokens)
        raise LLMError(f"unknown provider {p}")

    def chat_json(self, messages: list[dict], schema: dict, temperature: float = 0.2, max_tokens: int = 2048) -> dict:
        raw = self.chat(messages, json_schema=schema, temperature=temperature, max_tokens=max_tokens)
        return parse_json_loose(raw)

    def stream(self, messages: list[dict], temperature: float = 0.6, max_tokens: int = 2500) -> Iterator[str]:
        p = self.cfg.provider
        if p == "ollama":
            yield from self._ollama_stream(messages, temperature, max_tokens)
        elif p == "openai":
            yield from self._openai_stream(messages, temperature, max_tokens)
        elif p == "anthropic":
            yield from self._anthropic_stream(messages, temperature, max_tokens)
        else:
            raise LLMError(f"unknown provider {p}")

    def health(self) -> dict:
        try:
            if self.cfg.provider == "ollama":
                r = self.http.get(f"{self.cfg.host}/api/tags", timeout=5)
                names = [m["name"] for m in r.json().get("models", [])]
                return {"ok": self.cfg.model in names or any(n.split(":")[0] == self.cfg.model for n in names),
                        "models": names}
            if self.cfg.provider == "openai":
                r = self.http.get(f"{self.cfg.host}/v1/models", timeout=5, headers=self._oa_headers())
                return {"ok": r.status_code == 200}
            return {"ok": bool(self.cfg.api_key)}
        except Exception as ex:
            return {"ok": False, "error": str(ex)}

    # ------------------------------------------------------------------ ollama
    def _ollama_body(self, messages, temperature, max_tokens, stream, fmt=None):
        body = {"model": self.cfg.model, "messages": messages, "stream": stream,
                "keep_alive": self.cfg.keep_alive, "think": self.cfg.think,
                "options": {"temperature": temperature, "num_ctx": self.cfg.num_ctx, "num_predict": max_tokens}}
        if fmt is not None:
            body["format"] = fmt
        return body

    def _ollama(self, messages, schema, temperature, max_tokens) -> str:
        body = self._ollama_body(messages, temperature, max_tokens, False, schema if schema else None)
        r = self.http.post(f"{self.cfg.host}/api/chat", json=body)
        if r.status_code == 400 and "think" in r.text:
            body.pop("think")  # model without thinking support
            r = self.http.post(f"{self.cfg.host}/api/chat", json=body)
        if r.status_code != 200:
            raise LLMError(f"ollama {r.status_code}: {r.text[:300]}")
        return strip_think(r.json()["message"]["content"])

    def _ollama_stream(self, messages, temperature, max_tokens) -> Iterator[str]:
        body = self._ollama_body(messages, temperature, max_tokens, True)
        with self.http.stream("POST", f"{self.cfg.host}/api/chat", json=body) as r:
            if r.status_code != 200:
                r.read()
                raise LLMError(f"ollama {r.status_code}: {r.text[:300]}")
            in_think = False
            for line in r.iter_lines():
                if not line:
                    continue
                d = json.loads(line)
                piece = d.get("message", {}).get("content", "")
                if piece:
                    # defensively hide any inline reasoning blocks
                    if "<think>" in piece:
                        in_think = True
                        piece = piece.split("<think>")[0]
                    if in_think:
                        if "</think>" in piece:
                            in_think = False
                            piece = piece.split("</think>", 1)[1]
                        else:
                            continue
                    if piece:
                        yield piece
                if d.get("done"):
                    break

    # ------------------------------------------------------------------ openai-compatible
    def _oa_headers(self):
        return {"Authorization": f"Bearer {self.cfg.api_key}"} if self.cfg.api_key else {}

    def _openai(self, messages, schema, temperature, max_tokens) -> str:
        body = {"model": self.cfg.model, "messages": messages, "temperature": temperature, "max_tokens": max_tokens}
        if schema:
            body["response_format"] = {"type": "json_schema", "json_schema": {"name": "out", "schema": schema}}
        r = self.http.post(f"{self.cfg.host}/v1/chat/completions", json=body, headers=self._oa_headers())
        if r.status_code == 400 and schema:
            body["response_format"] = {"type": "json_object"}
            r = self.http.post(f"{self.cfg.host}/v1/chat/completions", json=body, headers=self._oa_headers())
        if r.status_code != 200:
            raise LLMError(f"openai-compatible {r.status_code}: {r.text[:300]}")
        return strip_think(r.json()["choices"][0]["message"]["content"] or "")

    def _openai_stream(self, messages, temperature, max_tokens) -> Iterator[str]:
        body = {"model": self.cfg.model, "messages": messages, "temperature": temperature,
                "max_tokens": max_tokens, "stream": True}
        with self.http.stream("POST", f"{self.cfg.host}/v1/chat/completions", json=body,
                              headers=self._oa_headers()) as r:
            if r.status_code != 200:
                r.read()
                raise LLMError(f"openai-compatible {r.status_code}: {r.text[:300]}")
            for line in r.iter_lines():
                if not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    break
                d = json.loads(data)
                delta = d["choices"][0].get("delta", {}).get("content")
                if delta:
                    yield delta

    # ------------------------------------------------------------------ anthropic (optional, consented)
    def _anthropic_split(self, messages):
        system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
        msgs = [{"role": m["role"], "content": m["content"]} for m in messages if m["role"] != "system"]
        return system, msgs

    def _anthropic(self, messages, schema, temperature, max_tokens) -> str:
        system, msgs = self._anthropic_split(messages)
        if schema:
            system += ("\n\nRespond with ONLY a JSON object matching this JSON Schema, no prose:\n"
                       + json.dumps(schema))
        r = self.http.post("https://api.anthropic.com/v1/messages", headers={
            "x-api-key": self.cfg.api_key or "", "anthropic-version": "2023-06-01", "content-type": "application/json"},
            json={"model": self.cfg.model, "system": system, "messages": msgs, "max_tokens": max_tokens,
                  "temperature": temperature})
        if r.status_code != 200:
            raise LLMError(f"anthropic {r.status_code}: {r.text[:300]}")
        return "".join(b.get("text", "") for b in r.json()["content"] if b.get("type") == "text")

    def _anthropic_stream(self, messages, temperature, max_tokens) -> Iterator[str]:
        system, msgs = self._anthropic_split(messages)
        with self.http.stream("POST", "https://api.anthropic.com/v1/messages", headers={
            "x-api-key": self.cfg.api_key or "", "anthropic-version": "2023-06-01", "content-type": "application/json"},
            json={"model": self.cfg.model, "system": system, "messages": msgs, "max_tokens": max_tokens,
                  "temperature": temperature, "stream": True}) as r:
            if r.status_code != 200:
                r.read()
                raise LLMError(f"anthropic {r.status_code}: {r.text[:300]}")
            for line in r.iter_lines():
                if line.startswith("data:"):
                    d = json.loads(line[5:])
                    if d.get("type") == "error":
                        raise LLMError(f"anthropic stream error: {str(d.get('error'))[:300]}")
                    if d.get("type") == "content_block_delta" and d["delta"].get("type") == "text_delta":
                        yield d["delta"]["text"]


def parse_json_loose(raw: str) -> dict:
    """Parse model JSON output, tolerating code fences and leading/trailing prose."""
    s = strip_think(raw).strip()
    s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s)
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        pass
    start, end = s.find("{"), s.rfind("}")
    if start >= 0 and end > start:
        try:
            return json.loads(s[start:end + 1])
        except json.JSONDecodeError:
            pass
    raise LLMError(f"could not parse JSON from model output: {s[:200]!r}")
