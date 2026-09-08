from __future__ import annotations

import json
import pathlib

from packages.common.ids import new_id

DIR = pathlib.Path("datasets"); DIR.mkdir(exist_ok=True)
SETS: dict[str, dict] = {}
def create(name: str, examples: list[dict]) -> dict:
    ds = {"id": new_id("ds"), "name": name, "version": 1, "examples": examples}
    SETS[ds["id"]] = ds
    (DIR / f"{ds['id']}.json").write_text(json.dumps(ds))
    return ds
def add_version(ds_id: str, examples: list[dict]) -> dict:
    base = SETS[ds_id]; base["version"] += 1; base["examples"] = examples
    (DIR / f"{ds_id}.json").write_text(json.dumps(base)); return base
def list_all(): return list(SETS.values())
async def run_dataset(ds_id: str) -> dict:
    from apps.api.service import ask
    ds = SETS[ds_id]; ok = 0; rows = []
    for ex in ds["examples"]:
        out = await ask(ex["question"])
        good = True
        if ex.get("expected_contains") and ex["expected_contains"] not in out["answer"]: good = False
        if ex.get("expected_decision") and out["decision"] != ex["expected_decision"]: good = False
        ok += good; rows.append({"q": ex["question"], "pass": good, "decision": out["decision"]})
    return {"dataset": ds_id, "version": ds["version"], "pass_rate": ok / max(1, len(ds["examples"])), "rows": rows}
