from __future__ import annotations

"""Distributed tracing: API -> workflow -> retrieval -> DB -> graph -> LLM -> verification.
OTLP exporter when OTEL_EXPORTER_OTLP_ENDPOINT set, else in-memory/no-op. No collector required for tests."""
from contextlib import contextmanager

try:
    from opentelemetry import trace as _trace
    from opentelemetry.sdk.trace import TracerProvider as _Provider
    from opentelemetry.sdk.trace.export import ConsoleSpanExporter as _Console
    from opentelemetry.sdk.trace.export import SimpleSpanProcessor as _Proc
    _PROVIDER = _Provider()
    import os as _os
    if _os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", ""):
        try:
            from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
            _PROVIDER.add_span_processor(_Proc(OTLPSpanExporter()))
        except Exception:
            _PROVIDER.add_span_processor(_Proc(_Console()))
    _trace.set_tracer_provider(_PROVIDER)
except Exception:
    _trace = None  # type: ignore
    _PROVIDER = None  # type: ignore
def get_tracer(name="veritas"):
    if _trace is None: return None
    return _trace.get_tracer(name)
@contextmanager
def span(name: str, attrs: dict | None = None):
    tr = get_tracer()
    if tr is None:
        yield None; return
    with tr.start_as_current_span(name, attributes=attrs or {}) as s:
        yield s
def add_inmemory_exporter():
    """Test hook: returns (exporter, spans_list)."""
    from opentelemetry.sdk.trace.export import SimpleSpanProcessor
    from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
    exp = InMemorySpanExporter()
    _PROVIDER.add_span_processor(SimpleSpanProcessor(exp))
    return exp
