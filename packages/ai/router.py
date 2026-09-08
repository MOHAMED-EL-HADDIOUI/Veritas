from __future__ import annotations

import os
import pathlib

"""Configurable model router (task -> tier -> model id). No hardcoded names."""
def _cfg() -> dict:
    import yaml
    p = pathlib.Path(__file__).with_name("model_config.yaml")
    try: return yaml.safe_load(p.read_text()) or {}
    except Exception: return {"task_routing": {}, "tiers": {}}
def model_for(task: str) -> str:
    cfg = _cfg()
    tier = cfg.get("task_routing", {}).get(task, "medium")
    remote = os.getenv("VERITAS_AI_MODE", "mock") == "remote"
    tiers = cfg.get("tiers_remote" if remote else "tiers", {})
    return tiers.get(tier, "local-deterministic")
async def llm_for(task: str):
    from packages.ai.deterministic import DeterministicLLM
    mid = model_for(task)
    if mid == "local-deterministic": return DeterministicLLM()
    from packages.llm import providers as P
    table = {"openai": P.OpenAIProvider, "anthropic": P.AnthropicProvider, "google": P.GoogleProvider,
             "ollama": P.OllamaProvider, "vllm": P.VLLMProvider}
    for name, cls in table.items():
        if name in mid: return cls()
    return DeterministicLLM()
