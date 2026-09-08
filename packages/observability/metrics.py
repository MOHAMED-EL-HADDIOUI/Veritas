from typing import Any

REQ: Any = None
LAT: Any = None
def _noop(*a: Any, **k: Any): return b""
generate_latest: Any = _noop
try:
    from prometheus_client import Counter, Histogram
    from prometheus_client import generate_latest as _gl
    REQ = Counter("veritas_requests_total","reqs",["route"])
    LAT = Histogram("veritas_latency_s","lat")
    generate_latest = _gl
except Exception:
    pass
