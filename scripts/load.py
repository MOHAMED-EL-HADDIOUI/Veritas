from __future__ import annotations

"""Load test (no GPU, deterministic AI): N concurrent users, p50/p95/throughput/errors."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import asyncio
import time


async def main(n=10, q="What was the revenue of Company X in 2025?"):
    from fastapi.testclient import TestClient

    from apps.api.main import app
    c = TestClient(app)
    c.post("/v1/ingestion/jobs", json={"filename": "load.txt", "content": "Company X revenue was $4.2B in 2025. Audited. " * 5})
    lat = []; err = 0; t0 = time.time()
    async def one():
        nonlocal err
        s = time.time()
        try:
            r = c.post("/v1/research", json={"question": q})
            lat.append((time.time() - s) * 1000)
            assert r.status_code == 200
        except Exception: err += 1
    await asyncio.gather(*[one() for _ in range(n)])
    dt = time.time() - t0; lat.sort()
    print({"n": n, "p50_ms": round(lat[len(lat)//2], 1) if lat else -1,
           "p95_ms": round(lat[int(len(lat)*0.95)-1], 1) if lat else -1,
           "throughput_rps": round(n/dt, 2), "errors": err})
if __name__ == "__main__": asyncio.run(main(int(sys.argv[1]) if len(sys.argv) > 1 else 10))
