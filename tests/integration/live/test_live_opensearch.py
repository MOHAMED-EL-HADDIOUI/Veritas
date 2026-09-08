import asyncio

import httpx
import pytest

from tests.integration.live.hosts import OPENSEARCH, reachable


def _hp():
    rest = OPENSEARCH.split("://", 1)[-1]
    h, _, p = rest.rpartition(":")
    return h, int(p)
HOST, PORT = _hp()
pytestmark = pytest.mark.skipif(not reachable(HOST, PORT, timeout=5), reason="no live opensearch")
IDX = "veritas-live-test"
async def req(method, path, **kw):
    async with httpx.AsyncClient(timeout=20) as c:
        r = await c.request(method, f"{OPENSEARCH}{path}", **kw)
        return r
def test_index_bm25_filter_update_delete():
    async def go():
        await req("PUT", f"/{IDX}", json={"mappings": {"properties": {"text": {"type": "text"}, "tenant": {"type": "keyword"}}}})
        for i, t in enumerate(["Helios revenue was high in 2025", "Baking sourdough needs patience"]):
            await req("POST", f"/{IDX}/_doc/{i}", json={"text": t, "tenant": "live"})
        await req("POST", f"/{IDX}/_refresh")
        r = await req("POST", f"/{IDX}/_search", json={"query": {"match": {"text": "revenue"}}, "size": 5})
        hits = r.json()["hits"]["hits"]
        assert hits and hits[0]["_id"] == "0"
        r = await req("POST", f"/{IDX}/_search",
                      json={"query": {"bool": {"must": [{"match": {"text": "revenue"}}], "filter": [{"term": {"tenant": "live"}}]}}})
        assert r.json()["hits"]["total"]["value"] >= 1
        await req("POST", f"/{IDX}/_doc/0", json={"text": "Helios revenue was record in 2025", "tenant": "live"})
        await req("POST", f"/{IDX}/_refresh")
        await req("DELETE", f"/{IDX}/_doc/1")
        await req("POST", f"/{IDX}/_refresh")
        r = await req("GET", f"/{IDX}/_doc/1")
        assert r.status_code == 404
        r = await req("POST", f"/{IDX}/_search", json={"query": {"match": {"text": "record"}}})
        assert r.json()["hits"]["total"]["value"] >= 1
    asyncio.run(go())
