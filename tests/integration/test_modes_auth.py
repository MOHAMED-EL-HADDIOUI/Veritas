from fastapi.testclient import TestClient

from apps.api.main import app

c = TestClient(app)
def test_auth_flow():
    assert c.post("/v1/auth/register", json={"user_id":"u1","password":"pw123456"}).status_code == 200
    r = c.post("/v1/auth/login", json={"user_id":"u1","password":"pw123456"})
    assert r.status_code == 200 and r.json()["access_token"]
    assert c.post("/v1/auth/login", json={"user_id":"u1","password":"wrong"}).status_code == 401
def test_db_evidence_mode():
    r = c.post("/v1/evidence/database", json={"db_url":"sqlite:///./veritas.db","query":"SELECT 1 as one"})
    assert r.status_code == 200 and "result_hash" in r.json()
    bad = c.post("/v1/evidence/database", json={"db_url":"sqlite:///./veritas.db","query":"DROP TABLE x"})
    assert bad.status_code in (400, 422, 500)
def test_provider_router_fallback():
    import asyncio

    from packages.llm.router import provider_for
    out = asyncio.run(provider_for("synthesis").generate("hello"))
    assert isinstance(out, str) and len(out) > 0
def test_workers_idempotent():
    import asyncio

    from apps.api.workers import main as wmain
    asyncio.run(wmain()); asyncio.run(wmain())
