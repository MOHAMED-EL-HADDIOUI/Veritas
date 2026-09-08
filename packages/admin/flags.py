from __future__ import annotations

import os

DEFAULTS = {"ENABLE_GRAPH": True, "ENABLE_WEB_RESEARCH": True, "ENABLE_LOCAL_MODELS": True,
            "ENABLE_DEEP_RESEARCH": True, "ENABLE_HUMAN_REVIEW": True, "ENABLE_SEMANTIC_CACHE": True}
OVER: dict[str, bool] = {}
def enabled(name: str) -> bool:
    if name in OVER: return bool(OVER[name])
    return os.getenv(name, str(DEFAULTS.get(name, True))).lower() not in ("0", "false", "no")
def set_flag(name: str, value: bool): OVER[name] = value
