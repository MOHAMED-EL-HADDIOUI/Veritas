from __future__ import annotations

import time

LEDGER: list[dict] = []
def record(input_ids: list[str], output_ids: list[str], code_version="1.0", model_version="local-1", parameters: dict | None = None):
    LEDGER.append({"input_ids": input_ids, "output_ids": output_ids, "timestamp": time.time(), "code_version": code_version, "model_version": model_version, "parameters": parameters or {}})
