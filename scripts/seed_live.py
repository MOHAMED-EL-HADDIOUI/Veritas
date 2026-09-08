from __future__ import annotations

"""make seed: load deterministic golden fixtures (HTTP to live API if up, else in-process)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import asyncio
import json


async def main():
    import httpx
    corpus = json.loads((pathlib.Path(__file__).resolve().parents[1] / "tests/fixtures/golden/corpus.json").read_text())
    try:
        async with httpx.AsyncClient(timeout=30) as c:
            await c.get("http://localhost:8000/live")
            for d in corpus["docs"]:
                await c.post("http://localhost:8000/v1/ingestion/jobs",
                             json={"filename": d["filename"], "content": d["text"][:4000],
                                   "source_title": d["title"], "published_at": d["published_at"]})
            r = await c.post("http://localhost:8000/v1/research",
                             json={"question": corpus["questions"][0]["question"]})
            print("seeded via API, smoke decision:", r.json()["decision"])
            return
    except Exception as e:
        print("API not up, seeding in-process:", type(e).__name__)
    from apps.api.service import ask, ingest_text
    for d in corpus["docs"]:
        await ingest_text(d["filename"], d["text"], d["title"], tenant="live", published_at=d["published_at"])
    out = await ask(corpus["questions"][0]["question"], tenant="live")
    print("seeded docs:", len(corpus["docs"]), "smoke decision:", out["decision"])
if __name__ == "__main__": asyncio.run(main())
