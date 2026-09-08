from __future__ import annotations

from typing import Any

"""Versioned runtime configuration (providers, weights, budgets, limits, retention, flags)."""
STORE: dict[str, Any] = {"version": 1, "history": [], "values": {
    "trust_weights": {"authority": 0.25, "accuracy": 0.20, "recency": 0.15, "primary": 0.15, "independence": 0.10, "methodology": 0.10, "citation": 0.05},
    "budgets": {"monthly_usd": 25.0, "alert_threshold": 0.8, "hard_limit_usd": 50.0},
    "rate_limits": {"ip": [100, 60], "user": [200, 60], "tenant": [1000, 60]},
    "retention_days": {"answers": 365, "evidence": 730, "audit": 2555},
    "flags": {}}}
def get(): return {"version": STORE["version"], "values": STORE["values"]}
def put(values: dict, actor="admin"):
    STORE["history"].append({"version": STORE["version"], "values": STORE["values"], "actor": actor})
    STORE["values"] = values; STORE["version"] += 1
    return get()
