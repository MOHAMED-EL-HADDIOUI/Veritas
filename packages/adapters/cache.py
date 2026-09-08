from __future__ import annotations

import time

from packages.adapters import settings as S


class Cache:
    """Redis when REDIS_URL set, else in-memory TTL dict. Never source of truth."""
    def __init__(self):
        self.backend = "redis" if S.REDIS_URL else "memory"
        self._mem: dict[str, tuple[float, object]] = {}; self.hits = 0; self.misses = 0
    def _r(self):
        import redis
        return redis.Redis.from_url(S.REDIS_URL, decode_responses=True)
    def get(self, key: str):
        if self.backend == "redis":
            try:
                v = self._r().get(key)
                if v is None: self.misses += 1
                else: self.hits += 1
                return v
            except Exception: self.backend = "redis-fallback-memory"
        e = self._mem.get(key)
        if not e or e[0] < time.time(): self.misses += 1; return None
        self.hits += 1; return e[1]
    def set(self, key: str, value, ttl=300):
        if self.backend == "redis":
            try: self._r().setex(key, ttl, str(value)); return
            except Exception: self.backend = "redis-fallback-memory"
        self._mem[key] = (time.time() + ttl, value)
CACHE = Cache()
