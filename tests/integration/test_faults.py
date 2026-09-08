import asyncio

import pytest

from packages.adapters.queue import Queue
from packages.adapters.search import LexicalIndex
from packages.adapters.vector import VectorStore
from packages.common.events import Event
from packages.resilience.policy import DLQ, dead_letter, with_retry


def test_vector_pg_failure_falls_back_explicit(monkeypatch, capsys):
    import packages.adapters.settings as S
    monkeypatch.setattr(S, "USE_PG", True)
    v = VectorStore()
    assert v.backend == "pgvector"
    vecs = v.embed(["hello world"])
    assert vecs and (v.backend == "local-fallback")
def test_queue_kafka_failure_falls_back(monkeypatch):
    import packages.adapters.settings as S
    monkeypatch.setattr(S, "KAFKA_BOOTSTRAP", "localhost:1")
    class DeadProducer:
        def __init__(self, *a, **k): pass
        async def start(self): raise ConnectionError("kafka down")
        async def stop(self): pass
    import sys
    import types
    monkeypatch.setitem(sys.modules, "aiokafka", types.SimpleNamespace(AIOKafkaProducer=DeadProducer))
    async def go():
        q = Queue()
        assert q.backend in ("kafka", "memory")
        await q.publish(Event(event_type="source.created", payload={}))
    asyncio.run(go())
def test_search_opensearch_failure_raises(monkeypatch):
    import packages.adapters.settings as S
    monkeypatch.setattr(S, "OPENSEARCH_URL", "http://localhost:1")
    async def go():
        s = LexicalIndex(); assert s.backend == "opensearch"
        with pytest.raises(Exception): await s.add({"text": "x"})
    asyncio.run(go())
def test_retry_backoff_counts(monkeypatch):
    import packages.resilience.policy as P
    sleeps = []
    async def fake_sleep(x): sleeps.append(x)
    monkeypatch.setattr(P.asyncio, "sleep", fake_sleep)
    async def bad(): raise TimeoutError("t")
    with pytest.raises(TimeoutError): asyncio.run(with_retry(bad, retries=2, base=0.1, op="fx"))
    assert sleeps == [pytest.approx(0.1, abs=0.11), pytest.approx(0.2, abs=0.11)]
def test_no_silent_corruption():
    from packages.evidence.store import STORE
    before = len(STORE.chunks)
    dead_letter({"id": "z"}, "simulated")
    assert len(STORE.chunks) == before and DLQ
def test_malformed_and_corrupt_docs():
    from apps.api.service import ingest_text
    out = asyncio.run(ingest_text("empty.txt", ""))
    assert out["chunks"] >= 1
    out = asyncio.run(ingest_text("broken.pdf", "%PDF-1.4 broken %%EOF"))
    assert out["content_hash"]
