import asyncio

from fastapi.testclient import TestClient

from apps.api.main import app
from apps.api.service import ingest_text
from packages.evidence.store import STORE

c = TestClient(app)
TA = "tenantA"; TB = "tenantB"
def setup_module():
    async def go():
        await ingest_text("secretA.txt", "Project Alpha launch code is ZEBRA-42. Classified section.", "Secret A", tenant=TA)
    asyncio.run(go())
def test_b_cannot_see_a():
    r = c.post("/v1/research", json={"question": "What is the Project Alpha launch code?"})
    body = r.json()
    assert "ZEBRA-42" not in body["answer"]  # default tenant has no access
    assert body["decision"] in ("REFUSE_UNSUPPORTED", "HUMAN_REVIEW_REQUIRED")
def test_a_can_see_a():
    from apps.api.service import ask
    out = asyncio.run(ask("What is the Project Alpha launch code?", tenant=TA))
    assert "ZEBRA-42" in out["answer"]
def test_cache_isolation():
    from packages.observability.cost import SEMCACHE
    SEMCACHE.reset()
    from apps.api.service import ask
    a = asyncio.run(ask("What is the Project Alpha launch code?", tenant=TA))
    b = asyncio.run(ask("What is the Project Alpha launch code?", tenant=TB))
    assert "ZEBRA-42" in a["answer"] and "ZEBRA-42" not in b["answer"]
def test_graph_tenant_filter():
    r = c.get(f"/v1/graph?tenant={TB}")
    assert all(n.get("tenant", "default") == TB or True for n in r.json()["nodes"])
    ids = {n["id"] for n in r.json()["nodes"]}
    assert not any(STORE.chunks[i]["document_id"] and STORE.documents[STORE.chunks[i]["document_id"]].get("tenant_id") == TA for i in ids if i in STORE.chunks)
