from packages.observability.cost import USAGE, SemanticCache, log_usage


def test_cost_local_free():
    r = log_usage("local", "hi", "hello world")
    assert r["cost_usd"] == 0.0 and USAGE["calls"] >= 1
def test_semantic_cache():
    c = SemanticCache()
    assert c.get("anything at all") is None
    c.put("What is revenue?", {"answer": "4.2B", "decision": "ANSWER", "overall_confidence": 0.9})
    hit = c.get("What is revenue?")
    assert hit and hit["cached"] is True
    assert c.get("How to bake bread from scratch?") is None
