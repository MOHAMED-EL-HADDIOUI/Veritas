from __future__ import annotations

import hashlib
import time

"""Deterministic mock AI: same interfaces as real providers, zero downloads.
Default for dev/CI/E2E/demo/offline (VERITAS_AI_MODE=mock)."""
from packages.embeddings.local_tfidf import TfidfEmbedder
from packages.reasoning import contradiction as C
from packages.reasoning.claims import extract_claims
from packages.reasoning.nli import entailment as local_nli


class DeterministicLLM:
    mode = "mock"
    async def generate(self, prompt: str, **kw) -> str:
        h = hashlib.sha256(prompt.encode()).hexdigest()[:8]
        return f"MOCK-ANSWER[{h}]: " + prompt[:300]
    async def structured_generate(self, prompt: str, schema: dict, **kw) -> dict:
        props = (schema or {}).get("properties", {}).keys()
        return {"mock": True, **{k: f"mock-{k}" for k in props}, "_prompt_hash": hashlib.sha256(prompt.encode()).hexdigest()[:8]}
    async def health(self) -> dict:
        return {"provider": "deterministic", "mode": "mock", "available": True, "latency_ms": 0}
class DeterministicEmbeddings:
    mode = "mock"
    def __init__(self, dim=256): self._e = TfidfEmbedder(dim); self.dim = dim
    async def embed(self, texts: list[str]) -> list[list[float]]:
        self._e.fit(texts); return self._e.embed(texts)
    async def embed_batch(self, batches: list[list[str]]) -> list[list[list[float]]]:
        return [await self.embed(b) for b in batches]
    async def health(self) -> dict:
        return {"provider": "deterministic", "mode": "mock", "dim": self.dim, "available": True}
class DeterministicReranker:
    mode = "mock"
    async def rerank(self, query: str, docs: list[str]) -> list[float]:
        qs = set(query.lower().split())
        return [len(qs & set(d.lower().split())) / max(1, len(qs)) for d in docs]
    async def health(self) -> dict:
        return {"provider": "deterministic", "mode": "mock", "available": True}
class DeterministicNLI:
    mode = "mock"
    async def entailment(self, premise: str, hypothesis: str) -> float:
        return local_nli(premise, hypothesis)
    async def contradiction(self, a: str, b: str) -> dict:
        return {"kind": C.classify(a, b), "checked_at": time.time()}
    async def health(self) -> dict:
        return {"provider": "deterministic", "mode": "mock", "available": True}
class DeterministicClaims:
    mode = "mock"
    async def extract(self, text: str, question_id="") -> list[dict]:
        return extract_claims(text, question_id)
