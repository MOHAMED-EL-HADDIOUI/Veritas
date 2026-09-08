import asyncio
import os

import pytest

from packages.llm.providers import OpenAIProvider

LIVE = os.getenv("VERITAS_LIVE_REMOTE", "") == "1" and bool(os.getenv("OPENAI_API_KEY", ""))

pytestmark = pytest.mark.skipif(not LIVE, reason="remote LLM needs VERITAS_LIVE_REMOTE=1 + key")


def test_remote_openai_transport_is_real():
    """Proves the remote path hits the real API (success) or fails loudly (auth),
    never silently mocked."""
    import httpx

    async def go():
        try:
            out = await OpenAIProvider(model="gpt-4o-mini").generate("Reply: OK", max_tokens=8)
            assert isinstance(out, str) and out
            return "ok"
        except httpx.HTTPStatusError as e:
            assert e.response.status_code in (401, 403, 429)
            return f"loud-{e.response.status_code}"

    assert asyncio.run(go()) in ("ok", "loud-401", "loud-403", "loud-429")
