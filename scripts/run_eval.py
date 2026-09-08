from __future__ import annotations
import asyncio
import json
import pathlib
from tests.evaluation.test_eval import test_metrics, test_recall
from apps.api.service import ingest_text, ask
from packages.evidence.store import STORE
from scripts.golden_demo import SEED
async def gold():
    STORE.reset()
    for fn, content, title in SEED: await ingest_text(fn, content, title)
    n_ok = n = 0
    for line in pathlib.Path("tests/evaluation/gold_factcheck.jsonl").read_text().splitlines():
        row = json.loads(line); n += 1
        out = await ask(row["question"])
        if row.get("expected_contains") and row["expected_contains"] in out["answer"] and out["overall_confidence"] >= row.get("min_confidence", 0): n_ok += 1
        elif row.get("expected_decision") and out["decision"] == row["expected_decision"]: n_ok += 1
    print(f"GOLD {n_ok}/{n} claim-support-rate={n_ok/max(1,n):.2f}")
test_metrics(); test_recall()
asyncio.run(gold())
print("EVAL OK: recall, faithfulness-proxy, calibration, gold factcheck computed")
