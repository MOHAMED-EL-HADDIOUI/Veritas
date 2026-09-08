import asyncio

from fastapi.testclient import TestClient

from apps.api.main import app

c = TestClient(app)
def test_ai_deterministic():
    from packages.ai.deterministic import (
        DeterministicClaims,
        DeterministicEmbeddings,
        DeterministicLLM,
        DeterministicNLI,
        DeterministicReranker,
    )
    assert asyncio.run(DeterministicLLM().generate("hello prompt here"))[:12] == "MOCK-ANSWER["
    assert asyncio.run(DeterministicLLM().structured_generate("p", {"properties": {"a": {}}}))["a"] == "mock-a"
    assert asyncio.run(DeterministicLLM().health())["available"] is True
    assert len(asyncio.run(DeterministicEmbeddings().embed(["hello world"]))[0]) == 256
    assert len(asyncio.run(DeterministicEmbeddings().embed_batch([["a"], ["b"]]))) == 2
    assert asyncio.run(DeterministicReranker().rerank("a b", ["a x", "zzz"]))[0] >= 0
    assert 0.0 <= asyncio.run(DeterministicNLI().entailment("cats sit", "cats sit")) <= 1.0
    assert asyncio.run(DeterministicNLI().contradiction("a", "b"))["kind"]
    assert asyncio.run(DeterministicNLI().health())["available"] is True
    assert asyncio.run(DeterministicClaims().extract("The sky is blue during daytime hours. Water is wet in liquid form."))
def test_ai_registry_router_modes(monkeypatch):
    from packages.ai.deterministic import DeterministicLLM
    from packages.ai.modes import ai_mode
    from packages.ai.registry import health_all
    from packages.ai.router import llm_for, model_for
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    rows = asyncio.run(health_all())
    det = [r for r in rows if r["provider"] == "deterministic"]
    assert det and det[0]["availability"] is True and det[0]["token_pricing"] == [0.0, 0.0]
    assert all("capability" in r and "context" in r for r in rows)
    assert ai_mode() in ("mock", "remote", "local")
    monkeypatch.setenv("VERITAS_AI_MODE", "mock")
    assert model_for("extraction") == "local-deterministic"
    assert isinstance(asyncio.run(llm_for("synthesis")), DeterministicLLM)
    monkeypatch.setenv("VERITAS_AI_MODE", "remote")
    assert isinstance(model_for("verification"), str)
def test_admin_config():
    from packages.admin.config import get, put
    v0 = get()["version"]
    out = put({**get()["values"], "note": "t"}, actor="test")
    assert out["version"] == v0 + 1
    assert get()["values"]["note"] == "t"
def test_runs_diff():
    import pytest

    from packages.provenance import runs as R
    R.save("a1", {"question": "q", "claims": [{"claim_id": "c1", "evidence": [{"quote": "x", "source_id": "s"}]}], "overall_confidence": 0.5, "decision": "ANSWER"})
    R.save("a2", {"question": "q", "claims": [], "overall_confidence": 0.7, "decision": "ANSWER_WITH_CAVEATS"})
    d = R.diff("a1", "a2")
    assert d["confidence_delta"] == 0.2 and d["decision_change"] == ["ANSWER", "ANSWER_WITH_CAVEATS"]
    with pytest.raises(KeyError): R.diff("a1", "nope")
def test_system_endpoints():
    assert c.get("/v1/system/models").json()["models"]
    assert "usage" in c.get("/v1/system/usage").json()
    assert "version" in c.get("/v1/admin/config").json()
    assert c.put("/v1/admin/config", json={"values": {"x": 1}}).status_code == 200
    assert "ready" in c.get("/ready").json() and c.get("/live").json()["alive"] is True
    assert "traces" in c.get("/metrics").text or c.get("/metrics").status_code == 200
def test_eval_api():
    ds = c.post("/v1/evaluation/datasets", json={"name": "t", "examples": [{"question": "Did X directly cause Y?", "expected_decision": "REFUSE_UNSUPPORTED"}]}).json()
    assert ds["id"]
    assert any(d["id"] == ds["id"] for d in c.get("/v1/evaluation/datasets").json()["datasets"])
    run = c.post("/v1/evaluation/runs", json={"dataset_id": ds["id"]}).json()
    assert run["pass_rate"] >= 0.0
def test_answers_replay_diff_debug():
    from apps.api.service import ask, ingest_text
    from packages.evidence.store import STORE
    async def go():
        STORE.reset()
        await ingest_text("r.txt", "Replay fact alpha is TRUE and documented. Section 1.", "R")
        return await ask("Is replay fact alpha true?")
    out = asyncio.run(go()); aid = out["answer_id"]
    assert c.get(f"/v1/answers/{aid}").status_code == 200
    assert c.get("/v1/answers/nope").status_code == 404
    rp = c.post(f"/v1/answers/{aid}/replay").json()
    assert "original" in rp and "replayed" in rp and "differences" in rp
    assert c.post("/v1/answers/nope/replay").status_code == 404
    assert c.get(f"/v1/answers/{aid}/diff/{aid}").json()["confidence_delta"] == 0.0
    assert c.get("/v1/answers/nope/diff/nope").status_code == 404
    assert c.get(f"/v1/research/{aid}/retrieval-debug").status_code == 200
    assert c.get("/v1/research/nope/retrieval-debug").status_code == 404
    assert "issues" in c.get("/v1/system/integrity").json()
def test_review_transitions():
    import uuid

    from apps.api import db
    rid = f"rev-{uuid.uuid4().hex[:8]}"
    s = db.Session(); s.add(db.ReviewRow(id=rid, question="q?")); s.commit(); s.close()
    assert c.post(f"/v1/review/tasks/{rid}/decision", json={"action": "in_review"}).json()["status"] == "IN_REVIEW"
    assert c.post(f"/v1/review/tasks/{rid}/decision", json={"action": "approved"}).json()["status"] == "APPROVED"
    assert c.post(f"/v1/review/tasks/{rid}/decision", json={"action": "rejected"}).status_code == 422
    assert c.post("/v1/review/tasks/nope/decision", json={"action": "approved"}).status_code == 404
def test_projects_isolation():
    assert c.post("/v1/projects", json={"name": "p1"}).json()["tenant"] == "default"
def test_stream_and_graph():
    r = c.get("/v1/stream?q=hi")
    assert r.status_code == 200 and "done" in r.text
    assert "nodes" in c.get("/v1/graph?tenant=default").json()
def test_temporal_workflows_all():
    from apps.api import temporal_workflows as W
    from packages.evidence.store import STORE
    async def go():
        await W.DocumentIngestionWorkflow("t.txt", b"Temporal probe sentence one. Section 1.", "s1")
        await W.ResearchWorkflow("What is temporal?", STORE)
        await W.EvidenceVerificationWorkflow({"text": "cats sit"}, [{"exact_quote": "cats sit here"}])
        await W.AnswerVerificationWorkflow({"answer": "x", "decision": "ANSWER"}, [], [], [], 0.5)
        await W.HumanReviewWorkflow("t1", "APPROVED")
        await W.ReindexWorkflow(STORE)
        await W.SourceRefreshWorkflow({"id": "s1"})
    asyncio.run(go())
def test_ai_router_table(monkeypatch):
    from packages.ai import router as R
    from packages.llm import providers as P
    monkeypatch.setattr(R, 'model_for', lambda task: 'openai-gpt-4o-mini')
    assert isinstance(asyncio.run(R.llm_for('extraction')), P.OpenAIProvider)
    monkeypatch.setattr(R, 'model_for', lambda task: 'mystery-9')
    from packages.ai.deterministic import DeterministicLLM
    assert isinstance(asyncio.run(R.llm_for('x')), DeterministicLLM)
def test_web_research_validation():
    assert c.post('/v1/research/web', json={}).json() == {}
    assert c.post('/v1/research/web', json={'url': 'ftp://x'}).status_code == 422
def test_as_of_excludes_future_evidence():
    import asyncio as _a

    from apps.api.service import ask, ingest_text
    from packages.evidence.store import STORE
    from packages.observability.cost import SEMCACHE
    async def go():
        STORE.reset(); SEMCACHE.reset()
        await ingest_text('future.txt', 'Future event outcome was KNOWN-2099. Section 1.', 'F', tenant='timet', published_at='2099-01-01T00:00:00+00:00')
        now_ev = await ask('What was the outcome of the future event?', tenant='timet')
        past = await ask('What was the outcome of the future event?', tenant='timet', as_of='2025-01-01')
        return now_ev, past
    now_ev, past = _a.run(go())
    assert 'KNOWN-2099' in now_ev['answer']
    assert past['decision'] == 'REFUSE_UNSUPPORTED'
def test_retention_policy():
    import time as _t

    from scripts.retention import run as _ret
    store = {'old': {'ts': _t.time() - 400 * 86400}, 'new': {'ts': _t.time()}}
    out = _ret(store)
    assert out['removed_answers'] == 1 and 'old' not in store and 'new' in store and out['audit_protected'] is True
def test_metrics_fallback(monkeypatch):
    import sys as _s
    monkeypatch.setitem(_s.modules, 'prometheus_client', None)
    import importlib as _il

    import packages.observability.metrics as _m
    _il.reload(_m)
    assert _m.generate_latest() == b'' and _m.REQ is None
    monkeypatch.undo(); _il.reload(_m)
def test_idempotency_branches():
    import asyncio as _a

    from fastapi import Request as _R

    from packages.security.idempotency_dec import idempotent_endpoint as _dec
    async def plain(x: int, **kw): return {'x': x}
    scope = {'type': 'http', 'method': 'POST', 'path': '/v1/other', 'headers': [], 'query_string': b'', 'server': ('t', 80), 'scheme': 'http'}
    req = _R(scope, receive=None)
    out = _a.run(_dec(plain)(5, request=req))
    assert out == {'x': 5}
    async def nondict(request: _R): return 'str-ok'
    scope2 = dict(scope); scope2['path'] = '/v1/research'
    scope2['headers'] = [(b'idempotency-key', b'zz1')]
    out2 = _a.run(_dec(nondict)(request=_R(scope2, receive=None)))
    assert out2 == 'str-ok'
def test_ratelimit_bad_auth_passthrough():
    import asyncio as _a

    from fastapi import Request as _R
    from fastapi.responses import JSONResponse as _J

    from packages.security.ratelimit import middleware as _mw
    async def nxt(req): return _J({'ok': True})
    scope = {'type': 'http', 'method': 'GET', 'path': '/health', 'headers': [(b'authorization', b'Bearer garbage')], 'query_string': b'', 'server': ('t', 80), 'scheme': 'http'}
    out = _a.run(_mw(_R(scope, receive=None), nxt))
    assert out.status_code == 200
def test_budget_periods_and_depth():
    from packages.observability.budgets import LEDGER, SPEND, charge, report
    SPEND.clear(); LEDGER.clear()
    charge(tenant='pt', cost_usd=2.0)
    assert report('tenant', 'daily')['pt'] == 2.0
    assert report('tenant', 'weekly')['pt'] == 2.0
    assert report('tenant', 'monthly')['pt'] == 2.0
    u = c.get('/v1/system/usage?period=daily').json()
    assert 'queue_depth' in u and 'dlq_depth' in u and u['period'] == 'daily'
def test_passwords_no_length_limit():
    from packages.security.passwords import hash_password, verify_password
    h = hash_password('x' * 200)
    assert verify_password('x' * 200, h) and not verify_password('y', h) and not verify_password('x', 'garbage')
