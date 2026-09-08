from __future__ import annotations

import asyncio
import random
import time

"""Timeouts, retries w/ exponential backoff+jitter, circuit breakers, bulkheads, DLQ, idempotency, correlation IDs."""
SAFE_RETRY = {"GET": True, "PUT": True, "DELETE": False, "POST": False}  # POST needs idempotency key
class CircuitOpen(Exception): pass
class BudgetExceeded(Exception): pass
class Breaker:
    def __init__(self, name, threshold=5, cool=30.0):
        self.name = name; self.threshold = threshold; self.cool = cool
        self.fails = 0; self.opened_at: float | None = None
    def check(self):
        if self.opened_at and time.time() - self.opened_at < self.cool: raise CircuitOpen(self.name)
        if self.opened_at and time.time() - self.opened_at >= self.cool:
            self.opened_at = None; self.fails = 0
    def ok(self): self.fails = 0; self.opened_at = None
    def fail(self):
        self.fails += 1
        if self.fails >= self.threshold: self.opened_at = time.time()
BREAKERS: dict[str, Breaker] = {}
def breaker(name: str) -> Breaker: return BREAKERS.setdefault(name, Breaker(name))
async def with_retry(fn, *, retries=3, base=0.2, timeout=10.0, op="op", _attempt_test_hook=None):
    last = None
    for i in range(retries + 1):
        b = breaker(op); b.check()
        try:
            out = await asyncio.wait_for(fn(), timeout=timeout)
            b.ok(); return out
        except CircuitOpen: raise
        except Exception as e:
            last = e; b.fail()
            if _attempt_test_hook: _attempt_test_hook(i)
            if i == retries: break
            await asyncio.sleep(base * (2 ** i) + random.uniform(0, base))
    raise last
class Bulkhead:
    def __init__(self, n=16): self.sem = asyncio.Semaphore(n)
    async def run(self, fn):
        async with self.sem: return await fn()
DLQ: list[dict] = []
def dead_letter(event: dict, reason: str): DLQ.append({**event, "dlq_reason": reason, "dlq_at": time.time()})
IDEMPOTENCY: dict[str, dict] = {}  # key -> stored response (redis-backed in prod wiring)
def idempotent(key: str, response: dict | None = None):
    if response is None: return IDEMPOTENCY.get(key)
    IDEMPOTENCY.setdefault(key, response); return IDEMPOTENCY[key]
