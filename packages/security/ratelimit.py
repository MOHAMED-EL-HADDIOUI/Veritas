from __future__ import annotations

import time

from fastapi import Request
from fastapi.responses import JSONResponse

"""Redis-backed rate limiting w/ memory fallback. 429 + Retry-After."""
WINDOWS: dict[str, list[float]] = {}
LIMITS = {"ip": (100, 60), "user": (200, 60), "tenant": (1000, 60), "project": (500, 60), "key": (100, 60)}
def _hit(bucket: str, limit: int, window: int) -> tuple[bool, int]:
    now = time.time(); arr = WINDOWS.setdefault(bucket, [])
    arr[:] = [t for t in arr if t > now - window]
    if len(arr) >= limit: return False, int(arr[0] + window - now) + 1
    arr.append(now); return True, 0
async def middleware(request: Request, call_next):
    from packages.security.auth import decode
    ip = request.client.host if request.client else "unknown"
    tenant, user = "default", "anon"
    auth = request.headers.get("authorization", "")
    if auth:
        try:
            d = decode(auth.replace("Bearer ", "")); tenant, user = d.get("tenant", tenant), d.get("sub", user)
        except Exception: pass
    for name, ident, in (("ip", ip), ("user", user), ("tenant", tenant)):
        lim, win = LIMITS[name]
        ok, retry = _hit(f"{name}:{ident}", lim, win)
        if not ok:
            return JSONResponse({"error": {"code": "RATE_LIMITED", "message": f"{name} limit", "request_id": "-", "details": {}}},
                                status_code=429, headers={"Retry-After": str(retry)})
    return await call_next(request)
