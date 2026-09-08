from __future__ import annotations

import asyncio
import os
from typing import Any

import httpx

RETRIES = 3
async def _get(url, headers=None, params=None, timeout=20, transport=None):
    last = None
    for i in range(RETRIES):
        try:
            async with httpx.AsyncClient(timeout=timeout, transport=transport) as c:
                r = await c.get(url, headers=headers, params=params)
                if r.status_code == 429: await asyncio.sleep(2 ** i); continue
                r.raise_for_status(); return r
        except Exception as e: last = e; await asyncio.sleep(0.5 * (i + 1))
    raise last
async def pubmed_search(term: str, retmax=5, transport=None) -> list[dict]:
    r = await _get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
                   params={"db": "pubmed", "term": term, "retmax": retmax, "retmode": "json"}, transport=transport)
    ids = r.json().get("esearchresult", {}).get("idlist", [])
    out = []
    for pmid in ids:
        s = await _get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",
                       params={"db": "pubmed", "id": pmid, "retmode": "json"}, transport=transport)
        info = s.json().get("result", {}).get(pmid, {})
        out.append({"kind": "peer_reviewed_candidate", "pmid": pmid, "title": info.get("title", ""),
                    "pubdate": info.get("pubdate", ""), "source": info.get("source", "")})
    return out
async def graphql_query(endpoint: str, query: str, variables: dict | None = None, token: str = "", transport=None) -> dict:
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    async with httpx.AsyncClient(timeout=20, transport=transport) as c:
        r = await c.post(endpoint, json={"query": query, "variables": variables or {}}, headers=headers)
        r.raise_for_status(); return r.json()
async def notion_list(database_id: str, token: str = "", transport=None) -> list[dict]:
    tok = token or os.getenv("NOTION_TOKEN", "")
    async with httpx.AsyncClient(timeout=20, transport=transport) as c:
        r = await c.post(f"https://api.notion.com/v1/databases/{database_id}/query",
                         headers={"Authorization": f"Bearer {tok}", "Notion-Version": "2022-06-28"})
        r.raise_for_status(); return r.json().get("results", [])
async def slack_history(channel: str, token: str = "", limit=50, transport=None) -> list[dict]:
    tok = token or os.getenv("SLACK_TOKEN", "")
    r = await _get("https://slack.com/api/conversations.history",
                   headers={"Authorization": f"Bearer {tok}"}, params={"channel": channel, "limit": limit}, transport=transport)
    return r.json().get("messages", [])
def email_fetch(host: str, user: str, password: str, mailbox="INBOX", limit=20) -> list[dict]:
    import email as E
    import imaplib
    m = imaplib.IMAP4_SSL(host); m.login(user, password); m.select(mailbox)
    _, ids = m.search(None, "ALL")
    out: list[dict] = []
    id_list: list[bytes] = ids[0].split() if isinstance(ids[0], bytes) else []
    for i in id_list[-limit:]:
        _, d = m.fetch(i.decode("ascii", "ignore"), "(RFC822)")
        raw = d[0][1] if isinstance(d[0], tuple) else d[0]
        blob_in: bytes = raw if isinstance(raw, bytes) else b""
        msg = E.message_from_bytes(blob_in)
        body = msg.get_payload(decode=True)
        blob = body if isinstance(body, bytes) else b""
        out.append({"from": msg.get("From", ""), "subject": msg.get("Subject", ""),
                    "date": msg.get("Date", ""), "body": blob.decode("utf-8", "ignore")[:5000]})
    m.logout(); return out
async def sql_read(db_url: str, query: str, limit=100) -> list[dict]:
    if not query.strip().upper().startswith(("SELECT", "WITH")): raise ValueError("read-only")
    from sqlalchemy import create_engine, text
    eng = create_engine(db_url)
    with eng.connect() as cx:
        return [dict(r._mapping) for r in cx.execute(text(query)).fetchmany(limit)]
async def mongo_read(uri: str, db: str, coll: str, filt: dict | None = None, limit=100) -> list[dict]:
    try:
        from pymongo import MongoClient
    except ImportError: raise RuntimeError("pymongo not installed")
    cur: Any = MongoClient(uri, serverSelectionTimeoutMS=3000)[db][coll].find(filt or {}).limit(limit)
    return [{**{k: v for k, v in d.items() if k != "_id"}, "_id": str(d.get("_id", ""))} for d in cur]
async def s3_list(bucket: str, prefix="") -> list[str]:
    import boto3
    s3 = boto3.client("s3", endpoint_url=os.getenv("S3_ENDPOINT") or None)
    out = s3.list_objects_v2(Bucket=bucket, Prefix=prefix)
    return [o["Key"] for o in out.get("Contents", [])]
