from __future__ import annotations

import functools
import inspect
import types
import typing
from functools import wraps

from fastapi import Request
from fastapi.responses import JSONResponse

from packages.resilience.policy import idempotent

PATHS = ("/v1/research", "/v1/questions", "/v1/verify", "/v1/documents", "/v1/ingestion/jobs",
         "/v1/review/tasks", "/v1/answers")

def idempotent_endpoint(func):
    """Cache endpoint dict results by Idempotency-Key (replay-safe, no body sniffing)."""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        req = kwargs.get("request")
        if req is None:
            req = next((a for a in list(args) + list(kwargs.values()) if isinstance(a, Request)), None)
        key = req.headers.get("Idempotency-Key", "") if req is not None else ""
        ckey = f"{req.url.path}:{key}" if (req is not None and key) else ""
        if ckey and not any(req.url.path.startswith(p) for p in PATHS):
            ckey = ""
        if ckey:
            hit = idempotent(ckey)
            if hit is not None:
                return JSONResponse(hit, headers={"Idempotent-Replayed": "true"})
        out = await func(*args, **kwargs)
        if ckey and isinstance(out, dict):
            idempotent(ckey, out)
        return out
    wrapper.__signature__ = inspect.signature(func)
    try: wrapper.__annotations__ = dict(typing.get_type_hints(func))
    except Exception: pass
    # FastAPI resolves string annotations in fn.__globals__: rebuild wrapper
    # with merged globals so endpoint models (IngestIn, ...) evaluate correctly.
    merged = dict(getattr(func, "__globals__", {}))
    merged.update(wrapper.__globals__)
    rebuilt = types.FunctionType(wrapper.__code__, merged, wrapper.__name__,
                                 wrapper.__defaults__, wrapper.__closure__)
    rebuilt.__dict__.update(wrapper.__dict__)
    functools.update_wrapper(rebuilt, func)
    rebuilt.__signature__ = wrapper.__signature__
    rebuilt.__annotations__ = dict(getattr(wrapper, "__annotations__", {}))
    return rebuilt
