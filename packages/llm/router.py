from __future__ import annotations

import os

from packages.llm.providers import (
    AnthropicProvider,
    GoogleProvider,
    LocalLLM,
    OllamaProvider,
    OpenAIProvider,
    VLLMProvider,
)

# Cost control: cheap models for extraction/classification, strong models for synthesis/contradiction.
CHEAP_TASKS = {"extraction", "classification", "dedup", "nli", "rewrite", "metadata"}
STRONG_TASKS = {"synthesis", "ambiguity", "contradiction", "high_risk"}
def provider_for(task: str):
    backend = os.getenv("VERITAS_LLM", "local")
    if backend == "local": return LocalLLM()
    table = {"openai": OpenAIProvider, "anthropic": AnthropicProvider, "google": GoogleProvider,
             "ollama": OllamaProvider, "vllm": VLLMProvider}
    cls = table.get(backend, None)
    if cls is None: return LocalLLM()
    if task in CHEAP_TASKS and backend in ("openai",): return cls(model=os.getenv("VERITAS_CHEAP_MODEL", "gpt-4o-mini"))
    if task in STRONG_TASKS and backend in ("openai",): return cls(model=os.getenv("VERITAS_STRONG_MODEL", "gpt-4o"))
    return cls()
