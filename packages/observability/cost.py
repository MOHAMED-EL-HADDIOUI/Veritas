from __future__ import annotations

# USD per 1M tokens (input, output). Local = 0.
PRICES = {"gpt-4o": (2.50, 10.00), "gpt-4o-mini": (0.15, 0.60), "claude-3-5-haiku-latest": (0.80, 4.00),
          "gemini-1.5-flash": (0.075, 0.30), "llama3.1": (0.0, 0.0), "local": (0.0, 0.0), "default": (0.0, 0.0)}
USAGE = {"prompt_tokens": 0, "completion_tokens": 0, "cost_usd": 0.0, "calls": 0}
def _tok(t: str) -> int: return max(1, len(t) // 4)
def log_usage(model: str, prompt: str, completion: str, task="synthesis") -> dict:
    pi, co = _tok(prompt), _tok(completion)
    pin, pout = PRICES.get(model, PRICES["default"])
    cost = pi / 1e6 * pin + co / 1e6 * pout
    USAGE["prompt_tokens"] += pi; USAGE["completion_tokens"] += co
    USAGE["cost_usd"] = round(USAGE["cost_usd"] + cost, 6); USAGE["calls"] += 1
    return {"model": model, "task": task, "prompt_tokens": pi, "completion_tokens": co, "cost_usd": round(cost, 6)}
class SemanticCache:
    """Result cache keyed by question similarity (cosine > threshold reuses answer)."""
    def __init__(self, threshold=0.97):
        from packages.embeddings.local_tfidf import TfidfEmbedder
        self.th = threshold; self._emb = TfidfEmbedder(); self._qs: list[str] = []; self._ans: list[dict] = []
    def get(self, q: str):
        if not self._qs: return None
        from packages.embeddings.local_tfidf import cosine
        self._emb.fit(self._qs + [q])
        qv = self._emb.embed([q])[0]
        best, bi = 0.0, -1
        for i, old in enumerate(self._qs):
            s = cosine(qv, self._emb.embed([old])[0])
            if s > best: best, bi = s, i
        return dict(self._ans[bi], cached=True) if best >= self.th else None
    def put(self, q: str, ans: dict):
        self._qs.append(q); self._ans.append({k: ans.get(k) for k in ("answer", "decision", "overall_confidence")})
    def reset(self): self._qs.clear(); self._ans.clear()
SEMCACHE = SemanticCache()
