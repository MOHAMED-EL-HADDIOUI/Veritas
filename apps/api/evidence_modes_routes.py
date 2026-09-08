from __future__ import annotations

from fastapi import APIRouter, Header
from pydantic import BaseModel

from apps.api.service import ingest_text
from packages.connectors import web as W
from packages.evidence import db_api_modes as M
from packages.security.auth import decode

router = APIRouter()
class DBIn(BaseModel): db_url: str = "sqlite:///./veritas.db"; query: str = "SELECT 1"
class APIIn(BaseModel): url: str; params: dict = {}
class WebIn(BaseModel): url: str = ""; feed_url: str = ""; arxiv_query: str = ""; doi: str = ""; github_repo: str = ""; github_path: str = ""
def _tenant(auth):
    try: return decode((auth or "").replace("Bearer ", "")).get("tenant", "default")
    except Exception: return "default"
@router.post("/v1/evidence/database")
async def db_ev(b: DBIn, authorization: str | None = Header(None)):
    from fastapi import HTTPException
    try:
        return await M.database_evidence(b.db_url, b.query, _tenant(authorization))
    except ValueError as e:
        raise HTTPException(422, str(e))
    except Exception as e:
        raise HTTPException(422, f"query failed: {type(e).__name__}")
@router.post("/v1/evidence/api")
async def api_ev(b: APIIn, authorization: str | None = Header(None)):
    from fastapi import HTTPException
    try:
        return await M.api_evidence(b.url, b.params, _tenant(authorization))
    except ValueError as e:
        raise HTTPException(422, str(e))
    except Exception as e:
        raise HTTPException(422, f"fetch failed: {type(e).__name__}")
@router.post("/v1/research/web")
async def web_research(b: WebIn, authorization: str | None = Header(None)):
    from fastapi import HTTPException
    t = _tenant(authorization); out: dict = {}
    try:
        if b.url: out["page"] = await W.fetch_url(b.url)
        if b.feed_url: out["rss"] = await W.fetch_rss(b.feed_url)
        if b.arxiv_query:
            for p in await W.arxiv_search(b.arxiv_query):
                await ingest_text(p["url"] or p["title"][:60], f"{p['title']}\n{p['summary']}", p["title"][:80], tenant=t)
            out["arxiv_ingested"] = True
        if b.doi: out["crossref"] = await W.crossref_lookup(b.doi)
        if b.github_repo and b.github_path: out["github"] = await W.github_file(b.github_repo, b.github_path)
        return out
    except ValueError as e:
        raise HTTPException(422, str(e))
    except Exception as e:
        raise HTTPException(422, f"web research failed: {type(e).__name__}")
