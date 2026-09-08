from fastapi.testclient import TestClient

from apps.api.main import app

c = TestClient(app)
def test_contract():
    c.post("/v1/ingestion/jobs", json={"filename":"b.txt","content":"The Eiffel Tower is in Paris. Section 1."})
    r = c.post("/v1/questions", json={"question":"Where is the Eiffel Tower?"}).json()
    for k in ("answer","claims","overall_confidence","evidence_coverage","contradictions","decision"):
        assert k in r, k
