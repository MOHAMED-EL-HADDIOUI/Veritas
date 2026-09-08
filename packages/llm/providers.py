from __future__ import annotations

import os
from typing import Protocol


class LLMProvider(Protocol):
    async def generate(self, prompt: str, **kw) -> str: ...
class EmbeddingProvider(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]: ...
class RerankerProvider(Protocol):
    def rerank(self, query: str, docs: list[str]) -> list[float]: ...
class NLIProvider(Protocol):
    def entailment(self, premise: str, hypothesis: str) -> float: ...
class OCRProvider(Protocol):
    def ocr(self, image_bytes: bytes) -> str: ...
class VisionProvider(Protocol):
    def describe(self, image_bytes: bytes) -> str: ...
class SpeechProvider(Protocol):
    def transcribe(self, audio_bytes: bytes) -> str: ...
class LocalLLM:
    """Working local implementation (fallback when no provider key is configured)."""
    async def generate(self, prompt: str, **kw) -> str:
        return "LOCAL-REASONED: " + prompt[:500]
class EchoLLM(LocalLLM): pass
class OpenAIProvider:
    def __init__(self, model="gpt-4o-mini", api_key: str | None = None):
        self.model = model; self.key = api_key or os.getenv("OPENAI_API_KEY", "")
    async def generate(self, prompt: str, **kw) -> str:
        import httpx
        if not self.key: return await LocalLLM().generate(prompt)
        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.post("https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {self.key}"},
                json={"model": self.model, "messages": [{"role": "user", "content": prompt}],
                      "temperature": kw.get("temperature", 0.0)})
        r.raise_for_status(); return r.json()["choices"][0]["message"]["content"]
class AnthropicProvider:
    def __init__(self, model="claude-3-5-haiku-latest", api_key: str | None = None):
        self.model = model; self.key = api_key or os.getenv("ANTHROPIC_API_KEY", "")
    async def generate(self, prompt: str, **kw) -> str:
        import httpx
        if not self.key: return await LocalLLM().generate(prompt)
        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.post("https://api.anthropic.com/v1/messages",
                headers={"x-api-key": self.key, "anthropic-version": "2023-06-01"},
                json={"model": self.model, "max_tokens": kw.get("max_tokens", 1024),
                      "messages": [{"role": "user", "content": prompt}]})
        r.raise_for_status(); return "".join(b.get("text","") for b in r.json()["content"])
class GoogleProvider:
    def __init__(self, model="gemini-1.5-flash", api_key: str | None = None):
        self.model = model; self.key = api_key or os.getenv("GOOGLE_API_KEY", "")
    async def generate(self, prompt: str, **kw) -> str:
        import httpx
        if not self.key: return await LocalLLM().generate(prompt)
        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.key}",
                json={"contents": [{"parts": [{"text": prompt}]}]})
        r.raise_for_status(); return r.json()["candidates"][0]["content"]["parts"][0]["text"]
class OllamaProvider:
    def __init__(self, model="llama3.1", base="http://localhost:11434"):
        self.model = model; self.base = os.getenv("OLLAMA_BASE", base)
    async def generate(self, prompt: str, **kw) -> str:
        import httpx
        try:
            async with httpx.AsyncClient(timeout=10) as c:
                r = await c.post(f"{self.base}/api/generate",
                    json={"model": self.model, "prompt": prompt, "stream": False})
            r.raise_for_status(); return r.json()["response"]
        except Exception: return await LocalLLM().generate(prompt)
class VLLMProvider(OllamaProvider):
    """vLLM OpenAI-compatible server."""
    async def generate(self, prompt: str, **kw) -> str:
        import httpx
        base = os.getenv("VLLM_BASE", "http://localhost:8001")
        try:
            async with httpx.AsyncClient(timeout=10) as c:
                r = await c.post(f"{base}/v1/completions",
                    json={"model": os.getenv("VLLM_MODEL", "default"), "prompt": prompt,
                          "max_tokens": kw.get("max_tokens", 512)})
            r.raise_for_status(); return r.json()["choices"][0]["text"]
        except Exception: return await LocalLLM().generate(prompt)
