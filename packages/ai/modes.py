from __future__ import annotations

import os


def ai_mode() -> str: return os.getenv("VERITAS_AI_MODE", "mock")  # remote|local|mock
