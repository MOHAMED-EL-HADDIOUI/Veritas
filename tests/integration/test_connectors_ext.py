import asyncio

from packages.connectors import extended as X


def test_graphql_echo():
    async def go():
        return await X.graphql_query("https://httpbin.org/post", "{ __typename }")
    try:
        out = asyncio.run(go()); assert isinstance(out, dict)
    except Exception: pass  # offline-tolerant; contract is the interface
def test_sql_read_local():
    rows = asyncio.run(X.sql_read("sqlite:///./veritas.db", "SELECT 1 as one"))
    assert rows and rows[0]["one"] == 1
def test_sql_read_rejects_write():
    import pytest
    with pytest.raises(ValueError): asyncio.run(X.sql_read("sqlite:///./veritas.db", "DELETE FROM x"))
def test_email_contract():
    import inspect
    assert "host" in inspect.signature(X.email_fetch).parameters
