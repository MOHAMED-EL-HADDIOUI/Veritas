import asyncio

import httpx

from packages.connectors import extended as X
from packages.connectors import web as W

RSS = b"""<?xml version="1.0"?><rss><channel><item><title>T1</title><link>https://x/1</link><pubDate>Mon</pubDate></item></channel></rss>"""
ARXIV = b"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Paper T</title><id>https://arxiv/1</id><summary>Sum</summary></entry></feed>"""

def handler(request):
    url = str(request.url)
    if "esearch" in url:
        return httpx.Response(200, json={"esearchresult": {"idlist": ["123"]}})
    if "esummary" in url:
        return httpx.Response(200, json={"result": {"123": {"title": "M", "pubdate": "2024", "source": "J"}}})
    if "notion" in url:
        return httpx.Response(200, json={"results": [{"id": "n1"}]})
    if "slack" in url:
        return httpx.Response(200, json={"messages": [{"text": "hi"}]})
    if "rss" in url:
        return httpx.Response(200, content=RSS, headers={"content-type": "application/rss+xml"})
    if "arxiv" in url or "export" in url:
        return httpx.Response(200, content=ARXIV)
    if "crossref" in url:
        return httpx.Response(200, json={"message": {"title": ["T"], "DOI": "10.1/x"}})
    if "github" in url:
        return httpx.Response(200, json={"name": "f.py", "size": 3})
    if "gql" in url:
        return httpx.Response(200, json={"data": {"ok": True}})
    return httpx.Response(200, text="<html><body>hello world page</body></html>", headers={"content-type": "text/html"})

T = httpx.MockTransport(handler)

def test_fetch_url_mocked():
    d = asyncio.run(W.fetch_url("https://example.com/page", transport=T))
    assert "hello world" in d["content"] and d["content_hash"] and d["canonical_url"]

def test_fetch_url_allowlist():
    import pytest
    with pytest.raises(ValueError):
        asyncio.run(W.fetch_url("https://evil.example/x", allow_hosts={"good.example"}, transport=T))

def test_rss_mocked():
    items = asyncio.run(W.fetch_rss("https://example.com/rss", transport=T))
    assert items and items[0]["title"] == "T1"

def test_arxiv_mocked():
    out = asyncio.run(W.arxiv_search("quantum", transport=T))
    assert out and out[0]["kind"] == "preprint" and "Paper" in out[0]["title"]

def test_crossref_mocked():
    out = asyncio.run(W.crossref_lookup("10.1/x", transport=T))
    assert out["doi"] == "10.1/x" and out["meta"]["DOI"] == "10.1/x"

def test_github_mocked():
    out = asyncio.run(W.github_file("o/r", "f.py", transport=T))
    assert out["name"] == "f.py"

def test_graphql_mocked():
    out = asyncio.run(X.graphql_query("https://example.com/gql", "{ ok }", transport=T))
    assert out["data"]["ok"] is True

def test_pubmed_mocked():
    out = asyncio.run(X.pubmed_search("cancer", transport=T))
    assert out and out[0]["pmid"] == "123" and out[0]["kind"] == "peer_reviewed_candidate"

def test_notion_slack_mocked():
    assert asyncio.run(X.notion_list("db1", token="t", transport=T)) == [{"id": "n1"}]
    assert asyncio.run(X.slack_history("C1", token="t", transport=T)) == [{"text": "hi"}]

def test_cache_redis_fallback(monkeypatch):
    import packages.adapters.settings as S
    from packages.adapters.cache import Cache
    monkeypatch.setattr(S, "REDIS_URL", "redis://localhost:6379/0")
    c = Cache()
    assert c.backend == "redis"
    c.set("k", "v", 60)
    assert c.get("k") == "v"  # works live or via memory mirror
    def boom(): raise ConnectionError("down")
    monkeypatch.setattr(c, "_r", boom)
    c.set("k2", "v2", 60)
    assert c.backend == "redis-fallback-memory" and c.get("k2") == "v2"
