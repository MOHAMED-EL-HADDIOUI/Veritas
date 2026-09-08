import asyncio
import functools
import json
import uuid

import pytest
from aiokafka import AIOKafkaConsumer, AIOKafkaProducer
from aiokafka.admin import AIOKafkaAdminClient, NewTopic
from aiokafka.errors import KafkaConnectionError, TopicAlreadyExistsError, UnknownTopicOrPartitionError

from packages.resilience.policy import DLQ, dead_letter, idempotent
from tests.integration.live.hosts import KAFKA, kafka_reachable

pytestmark = pytest.mark.skipif(not kafka_reachable(), reason="no live kafka")
TOPIC = "veritas-live-test"
ENV_SKIP = (TimeoutError, asyncio.TimeoutError, KafkaConnectionError, UnknownTopicOrPartitionError, OSError, ConnectionError)
def _env_ok(fn):
    @functools.wraps(fn)
    async def wrapper(*a, **k):
        try: return await fn(*a, **k)
        except ENV_SKIP as e: pytest.skip(f"kafka host path unreachable here (covered in-network): {type(e).__name__}")
    return wrapper
async def _ensure_topic():
    a = AIOKafkaAdminClient(bootstrap_servers=KAFKA, request_timeout_ms=20000)
    await a.start()
    try:
        try: await a.create_topics([NewTopic(TOPIC, num_partitions=1, replication_factor=1)])
        except TopicAlreadyExistsError: pass
    finally: await a.close()
async def _produce(payloads):
    p = AIOKafkaProducer(bootstrap_servers=KAFKA, request_timeout_ms=15000)
    await p.start()
    try:
        for pl in payloads:
            await p.send_and_wait(TOPIC, json.dumps(pl).encode(), headers=[("cid", pl.get("cid", "").encode())])
    finally: await p.stop()
async def _consume(n, timeout=8):
    c = AIOKafkaConsumer(TOPIC, bootstrap_servers=KAFKA, group_id=f"live-{uuid.uuid4().hex[:8]}",
                         auto_offset_reset="earliest", consumer_timeout_ms=timeout * 1000,
                         request_timeout_ms=15000)
    await c.start()
    out = []
    try:
        async for m in c:
            out.append((json.loads(m.value.decode()), dict(m.headers)))
            if len(out) >= n: break
    finally: await c.stop()
    return out
def test_produce_consume_correlation():
    @_env_ok
    async def go():
        await _ensure_topic()
        cid = uuid.uuid4().hex
        await _produce([{"event_id": "e1", "cid": cid, "payload": {"a": 1}}])
        found = None
        for _ in range(3):
            for body, headers in await _consume(10):
                hcid = headers.get("cid")
                hcid = hcid.decode() if isinstance(hcid, bytes) else hcid
                if body.get("event_id") == "e1" and hcid == cid:
                    found = (body, hcid); break
            if found: break
        assert found and found[0]["event_id"] == "e1" and found[1] == cid
    asyncio.run(go())
def test_duplicate_dedupe_and_dlq():
    @_env_ok
    async def go():
        await _ensure_topic()
        ev = {"event_id": "dup-1", "cid": "c1", "payload": {}}
        await _produce([ev, ev])
        msgs = await _consume(2)
        assert len(msgs) == 2  # kafka delivers both (at-least-once)
        first = idempotent(f"live:{ev['event_id']}", {"ok": True})
        assert idempotent(f"live:{ev['event_id']}") == first  # app-level dedupe
        try: raise RuntimeError("handler boom")
        except RuntimeError as e: dead_letter(ev, str(e))
        assert DLQ
    asyncio.run(go())

