from __future__ import annotations

import hashlib
import json
import time

from packages.common.ids import new_id

ALLOWED_SQL = ("SELECT", "WITH")
async def database_evidence(db_url: str, query: str, tenant_id="default") -> dict:
    """Direct DB evidence (spec #23): read-only query becomes immutable evidence."""
    if not query.strip().upper().startswith(ALLOWED_SQL):
        raise ValueError("only read-only SELECT/WITH queries allowed")
    if "://" in db_url and not db_url.startswith("sqlite"):  # never expose credentials
        safe = db_url.split("@")[-1]
    else: safe = db_url
    from sqlalchemy import create_engine, text
    eng = create_engine(db_url)
    with eng.connect() as cx:
        rows = [dict(r._mapping) for r in cx.execute(text(query)).fetchmany(100)]
    body = json.dumps(rows, default=str)
    return {"id": new_id("ev"), "database": safe.split("://")[0] if "://" in safe else "sqlite",
            "query": query, "timestamp": time.time(), "result_hash": hashlib.sha256(body.encode()).hexdigest(),
            "result": body[:8000], "permissions_context": {"tenant": tenant_id, "mode": "read-only"}}
async def api_evidence(url: str, params: dict | None = None, tenant_id="default") -> dict:
    """External API evidence (spec #24): response becomes immutable evidence."""
    from packages.connectors.web import fetch_url
    snap = await fetch_url(url)
    return {"id": new_id("ev"), "endpoint": url, "parameters": params or {},
            "timestamp": snap["timestamp"], "response_hash": snap["content_hash"],
            "response_body": snap["content"][:8000], "auth_class": "none-or-env"}
