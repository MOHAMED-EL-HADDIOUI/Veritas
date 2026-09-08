from __future__ import annotations

"""Temporal client when TEMPORAL_HOST set, else direct local execution of workflows."""
from packages.adapters import settings as S


async def run_workflow(name: str, *args, **kwargs):
    if S.TEMPORAL_HOST:
        try:
            from temporalio.client import Client
            c = await Client.connect(S.TEMPORAL_HOST)
            return await c.execute_workflow(name, args=args, id=f"veritas-{name}", task_queue="veritas")
        except Exception: pass  # fall through to local
    import apps.api.temporal_workflows as W
    fn = getattr(W, name)
    return await fn(*args, **kwargs)
