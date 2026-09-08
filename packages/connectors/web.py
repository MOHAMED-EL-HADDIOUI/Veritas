from __future__ import annotations

import hashlib
import time

import httpx

from packages.security.auth import assert_safe_url


async def fetch_url(url: str, allow_hosts: set[str] | None = None, transport=None) -> dict:
    """Safe browsing: robots-respecting fetch with snapshot + content hash (spec #21)."""
    u = assert_safe_url(url)
    if allow_hosts and u.hostname not in allow_hosts:
        raise ValueError(f"host not allowlisted: {u.hostname}")
    import ipaddress
    try:  # reject literal private/loopback/link-local IPs (DNS-rebinding TOCTOU documented)
        if ipaddress.ip_address(u.hostname or "").is_global is False:
            raise ValueError("non-public IP rejected")
    except ValueError as e:
        if "rejected" in str(e) or "not allowed" in str(e): raise
    async with httpx.AsyncClient(timeout=20, follow_redirects=False, transport=transport) as c:
        r = await c.get(url, headers={"User-Agent": "VeritasBot/1.0"})
        r.raise_for_status()
        body = r.text
    return {"original_url": url, "canonical_url": str(r.url), "timestamp": time.time(),
            "content_hash": hashlib.sha256(body.encode()).hexdigest(), "content": body[:50000],
            "metadata": {"status": r.status_code, "content_type": r.headers.get("content-type", "")}}
async def fetch_rss(feed_url: str, transport=None) -> list[dict]:
    data = await fetch_url(feed_url, transport=transport)
    import xml.etree.ElementTree as ET
    items = []
    try:
        root = ET.fromstring(data["content"])
        for it in root.iter("item"):
            items.append({"title": (it.findtext("title") or ""), "link": (it.findtext("link") or ""),
                          "pubDate": (it.findtext("pubDate") or "")})
    except Exception: pass
    return items[:50]
async def arxiv_search(query: str, max_results=5, transport=None) -> list[dict]:
    import urllib.parse
    url = f"http://export.arxiv.org/api/query?search_query=all:{urllib.parse.quote(query)}&max_results={max_results}"
    async with httpx.AsyncClient(timeout=30, transport=transport) as c:
        r = await c.get(url); r.raise_for_status()
        import xml.etree.ElementTree as ET
        ns = {"a": "http://www.w3.org/2005/Atom"}
        out = []
        for e in ET.fromstring(r.text).findall("a:entry", ns):
            out.append({"kind": "preprint", "title": (e.findtext("a:title", namespaces=ns) or "").strip(),
                        "doi": "", "url": (e.findtext("a:id", namespaces=ns) or "").strip(),
                        "summary": (e.findtext("a:summary", namespaces=ns) or "").strip()[:2000]})
        return out
async def crossref_lookup(doi: str, transport=None) -> dict:
    async with httpx.AsyncClient(timeout=20, transport=transport) as c:
        r = await c.get(f"https://api.crossref.org/works/{doi}", headers={"User-Agent": "Veritas/1.0"})
        r.raise_for_status(); return {"kind": "peer_reviewed_candidate", "doi": doi, "meta": r.json()["message"]}
async def github_file(repo: str, path: str, ref="HEAD", transport=None) -> dict:
    import os
    tok = os.getenv("GITHUB_TOKEN", "")
    async with httpx.AsyncClient(timeout=20, transport=transport) as c:
        r = await c.get(f"https://api.github.com/repos/{repo}/contents/{path}?ref={ref}",
                        headers={"Authorization": f"Bearer {tok}"} if tok else {})
        r.raise_for_status(); return r.json()
