from __future__ import annotations

import os
from typing import Any

"""Model registry: no hardcoded model names in business logic. YAML-configured."""
MODELS: list[dict[str, Any]] = [
    {"id": "local-deterministic", "provider": "deterministic", "mode": "mock", "capability": "extraction,verification", "context": 8192, "price_in": 0.0, "price_out": 0.0},
    {"id": "ollama-llama3.1", "provider": "ollama", "mode": "local", "capability": "reasoning,synthesis", "context": 128000, "price_in": 0.0, "price_out": 0.0},
    {"id": "openai-gpt-4o-mini", "provider": "openai", "mode": "remote", "capability": "extraction", "context": 128000, "price_in": 0.15, "price_out": 0.60},
    {"id": "openai-gpt-4o", "provider": "openai", "mode": "remote", "capability": "synthesis,contradiction", "context": 128000, "price_in": 2.50, "price_out": 10.00},
    {"id": "claude-haiku", "provider": "anthropic", "mode": "remote", "capability": "synthesis", "context": 200000, "price_in": 0.80, "price_out": 4.00},
    {"id": "gemini-flash", "provider": "google", "mode": "remote", "capability": "extraction,synthesis", "context": 1000000, "price_in": 0.075, "price_out": 0.30},
]
async def health_all() -> list[dict]:
    from packages.ai.deterministic import DeterministicLLM
    out = []
    for m in MODELS:
        if m["provider"] == "deterministic":
            h = await DeterministicLLM().health()
            out.append({**m, "availability": h["available"], "latency": 0, "token_pricing": [m["price_in"], m["price_out"]]})
        else:
            avail = bool(os.getenv(f"{m['provider'].upper()}_API_KEY", "") or m["mode"] == "local")
            out.append({**m, "availability": avail, "latency": None, "token_pricing": [m["price_in"], m["price_out"]]})
    return out
