import asyncio
import uuid

import pytest
from temporalio import activity, workflow
from temporalio.client import Client
from temporalio.worker import Worker

from tests.integration.live.hosts import TEMPORAL, reachable


def _hp():
    h, _, p = TEMPORAL.replace("://", "@").rsplit(":", 1) if "://" in TEMPORAL else ("", "", TEMPORAL)
    host, _, port = TEMPORAL.rpartition(":")
    return host or "localhost", int(port)
HOST, PORT = _hp()
pytestmark = pytest.mark.skipif(not reachable(HOST, PORT, timeout=5), reason="no live temporal")
STATE = {"tries": 0}
@activity.defn
async def flaky_activity(x: str) -> str:
    STATE["tries"] += 1
    if STATE["tries"] < 2:
        raise RuntimeError("boom-once")
    return f"ok:{x}"
@workflow.defn
class LiveWorkflow:
    @workflow.run
    async def run(self, x: str) -> str:
        from datetime import timedelta

        from temporalio.common import RetryPolicy
        return await workflow.execute_activity(
            flaky_activity, x, start_to_close_timeout=timedelta(seconds=20),
            retry_policy=RetryPolicy(maximum_attempts=3))
def test_workflow_retry_and_completion():
    async def go():
        STATE["tries"] = 0
        client = await Client.connect(f"{HOST}:{PORT}")
        wname = f"live-{uuid.uuid4().hex[:8]}"
        async with Worker(client, task_queue="veritas-live", workflows=[LiveWorkflow], activities=[flaky_activity]):
            out = await client.execute_workflow(LiveWorkflow.run, "ping", id=wname, task_queue="veritas-live")
        assert out == "ok:ping" and STATE["tries"] == 2
    asyncio.run(go())
@activity.defn
async def always_fails(x: str) -> str:
    raise RuntimeError("always")
@workflow.defn
class FailWorkflow:
    @workflow.run
    async def run(self, x: str) -> str:
        from datetime import timedelta

        from temporalio.common import RetryPolicy
        return await workflow.execute_activity(
            always_fails, x, start_to_close_timeout=timedelta(seconds=10),
            retry_policy=RetryPolicy(maximum_attempts=1))
def test_workflow_failure_propagates():
    async def go():
        try:
            from temporalio.client import WorkflowFailureError
        except ImportError:
            from temporalio.client._exceptions import WorkflowFailureError
        client = await Client.connect(f"{HOST}:{PORT}")
        wname = f"live-fail-{uuid.uuid4().hex[:8]}"
        async with Worker(client, task_queue="veritas-live-fail", workflows=[FailWorkflow], activities=[always_fails]):
            with pytest.raises(WorkflowFailureError):
                await client.execute_workflow(FailWorkflow.run, "x", id=wname, task_queue="veritas-live-fail")
    asyncio.run(go())
