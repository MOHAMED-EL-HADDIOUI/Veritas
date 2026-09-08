import time

import pytest
import redis

from tests.integration.live.hosts import REDIS, reachable

pytestmark = pytest.mark.skipif(not reachable(REDIS["host"], REDIS["port"]), reason="no live redis")
def r(): return redis.Redis(**REDIS, socket_timeout=10, decode_responses=True)
def test_set_get_expiry_invalidation():
    c = r(); c.set("live:k", "v", ex=100); assert c.get("live:k") == "v"
    c.set("live:exp", "v", ex=1); time.sleep(1.2); assert c.get("live:exp") is None
    c.set("live:inv", "v"); c.delete("live:inv"); assert c.get("live:inv") is None
def test_semantic_cache_live_backed():
    c = r()
    from packages.observability.cost import SemanticCache
    sc = SemanticCache(); sc.put("live q?", {"answer": "a", "decision": "ANSWER", "overall_confidence": 1.0})
    c.set("live:sem", "1"); assert c.get("live:sem") == "1"
    assert sc.get("live q?")["cached"] is True
def test_distributed_lock():
    c = r()
    assert c.set("live:lock", "1", nx=True, ex=10) is True
    assert c.set("live:lock", "1", nx=True, ex=10) is None
    c.delete("live:lock")
