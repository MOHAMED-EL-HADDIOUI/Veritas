import asyncio

from packages.adapters.cache import Cache
from packages.adapters.graph_backend import GraphBackend
from packages.adapters.objectstore import ObjectStore
from packages.adapters.queue import Queue
from packages.adapters.search import LexicalIndex
from packages.adapters.vector import VectorStore
from packages.common.events import Event


def test_vector_local():
    v = VectorStore(); v.fit(["hello world"]); vecs = v.embed(["hello"])
    assert len(vecs[0]) == 256
def test_cache_mem():
    c = Cache(); c.backend = "memory"; c.set("k", "v", 60); assert c.get("k") == "v"
def test_objectstore_local():
    o = ObjectStore(); o.backend = "local"
    o.put("t/x.bin", b"data"); assert o.get("t/x.bin") == b"data"
def test_graph_memory():
    g = GraphBackend(); g.backend = "memory"
    g.upsert_node("n1", "Source", {"t": 1}); g.upsert_node("n2", "Claim"); g.link("n1", "n2", "SUPPORTS")
def test_search_memory():
    async def go():
        s = LexicalIndex(); s.backend = "memory"
        await s.add({"text": "revenue was high"}); return await s.search("revenue")
    assert asyncio.run(go())
def test_queue_memory():
    async def go():
        q = Queue(); q.backend = "memory"
        await q.publish(Event(event_type="source.created", payload={}))
    asyncio.run(go())
