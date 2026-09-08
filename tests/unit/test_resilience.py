import asyncio
import pytest
from packages.resilience.policy import with_retry, Breaker, CircuitOpen, dead_letter, DLQ, idempotent
from packages.observability.budgets import charge, report, SPEND, LIMITS
from packages.resilience.policy import BudgetExceeded
def test_retry_then_success():
    calls = []
    async def flaky():
        calls.append(1)
        if len(calls) < 3: raise TimeoutError("t")
        return "ok"
    assert asyncio.run(with_retry(flaky, retries=3, base=0.01, op="t1")) == "ok"
    assert len(calls) == 3
def test_retry_exhausts():
    async def bad(): raise ConnectionError("x")
    with pytest.raises(ConnectionError): asyncio.run(with_retry(bad, retries=1, base=0.01, op="t2"))
def test_breaker_opens():
    b = Breaker("b", threshold=2, cool=1000)
    b.fail(); b.fail()
    with pytest.raises(CircuitOpen): b.check()
def test_dlq_and_idem():
    dead_letter({"id": 1}, "r"); assert DLQ
    assert idempotent("k") is None
    idempotent("k", {"a": 1}); assert idempotent("k") == {"a": 1}
def test_budgets():
    SPEND.clear(); LIMITS["hard_limit_usd"] = 10.0; LIMITS["monthly_usd"] = 5.0
    assert charge(tenant="t", cost_usd=1.0)["status"] in ("ok", "alert")
    charge(tenant="t", cost_usd=4.5)  # crosses alert threshold
    assert report("tenant")["t"] >= 5.0
    with pytest.raises(BudgetExceeded): charge(tenant="t", cost_usd=99.0)
    LIMITS["hard_limit_usd"] = 50.0; LIMITS["monthly_usd"] = 25.0
def test_ratelimit_unit():
    from packages.security.ratelimit import _hit
    for _ in range(3): assert _hit("u:zz9", 3, 60)[0]
    assert _hit("u:zz9", 3, 60)[0] is False
