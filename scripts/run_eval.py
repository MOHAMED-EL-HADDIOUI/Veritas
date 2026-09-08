from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

ROOT = pathlib.Path(__file__).resolve().parents[1]

import asyncio
import json

from apps.api.service import ask, ingest_text
from packages.evidence.store import STORE
from scripts.golden_demo import SEED
from tests.evaluation.test_eval import test_metrics, test_recall


async def gold():
    STORE.reset()
    for fn, content, title in SEED: await ingest_text(fn, content, title)
    n_ok = n = 0
    for line in (ROOT / "tests/evaluation/gold_factcheck.jsonl").read_text().splitlines():
        row = json.loads(line); n += 1
        out = await ask(row["question"])
        if row.get("expected_contains") and row["expected_contains"] in out["answer"] and out["overall_confidence"] >= row.get("min_confidence", 0) or row.get("expected_decision") and out["decision"] == row["expected_decision"]: n_ok += 1
    print(f"GOLD {n_ok}/{n} claim-support-rate={n_ok/max(1,n):.2f}")
test_metrics(); test_recall()
asyncio.run(gold())
print("EVAL OK: recall, faithfulness-proxy, calibration, gold factcheck computed")
