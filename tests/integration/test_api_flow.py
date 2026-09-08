from fastapi.testclient import TestClient

from apps.api.main import app

c = TestClient(app)
def test_flow():
    r = c.post("/v1/ingestion/jobs", json={"filename":"a.txt","content":"Company X revenue was $4.2B in 2025. Audited annual report page 14.","source_title":"Annual Report"})
    assert r.status_code == 200, r.text
    r = c.post("/v1/research", json={"question":"What was revenue of Company X in 2025?"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert "claims" in body and "decision" in body and body["evidence_coverage"] >= 0
    assert all(len(x["evidence"])>0 for x in body["claims"] if x["status"]=="SUPPORTED")
