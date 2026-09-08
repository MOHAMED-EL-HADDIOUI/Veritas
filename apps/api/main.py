from __future__ import annotations
import time
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from apps.api.schemas import AskIn, IngestIn, ReviewDecision
from apps.api import service
from apps.api import db
from packages.common.errors import err
from packages.security.auth import decode
from packages.observability.metrics import REQ, LAT, generate_latest
from packages.graph.evidence_graph import CYPHER, G
from packages.common.events import BUS
import json
from apps.api.auth_routes import router as auth_router
from apps.api.evidence_modes_routes import router as modes_router
from packages.common.ids import new_id as _nid
from packages.security.idempotency_dec import idempotent_endpoint
app = FastAPI(title="Veritas", version="1.0.0", description="Evidence-Based AI Intelligence Platform. NEVER ANSWER WITHOUT EVIDENCE.")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
def tenant_of(auth: str | None) -> str:
    if not auth: return "default"
    try: return decode(auth.replace("Bearer ","")).get("tenant","default")
    except Exception: return "default"
@app.get("/health")
def health(): return {"ok": True, "mode": "local", "invariant": "NO EVIDENCE -> NO FACTUAL CLAIM"}
@app.get("/metrics")
def metrics(): return StreamingResponse(iter([generate_latest()]), media_type="text/plain")
@app.post("/v1/ingestion/jobs")
@idempotent_endpoint
async def ingest_ep(b: IngestIn, request: Request, authorization: str | None = Header(None)):
    t = tenant_of(authorization)
    if REQ: REQ.labels("ingest").inc()
    return await service.ingest_text(b.filename, b.content, b.source_title, b.strategy, t, b.published_at)
@app.post("/v1/questions")
@app.post("/v1/research")
@app.post("/v1/verify")
@idempotent_endpoint
async def ask_ep(b: AskIn, request: Request, authorization: str | None = Header(None)):
    if REQ: REQ.labels("ask").inc()
    t0 = time.time()
    out = await service.ask(b.question, b.mode, tenant_of(authorization), b.as_of)
    if LAT: LAT.observe(time.time()-t0)
    return out
@app.get("/v1/answers/{aid}")
def get_answer(aid: str):
    from packages.provenance import runs as RUNHIST
    rec = RUNHIST.get(aid)
    if rec: return {"answer_id": aid, **rec}
    s = db.Session()
    try:
        r = s.query(db.AnswerRow).filter(db.AnswerRow.id == aid).first()
        if r:
            from typing import Any as _Any
            _p: _Any = r.payload
            _p = json.loads(_p) if isinstance(_p, str) else (_p or {})
            return {"answer_id": aid, "question": str(r.question), "decision": str(r.decision),
                      "overall_confidence": r.confidence, "payload": _p}
    finally: s.close()
    raise HTTPException(404, detail=err("ANSWER_NOT_FOUND", aid, "-"))
@app.post("/v1/answers/{aid}/replay")
async def replay(aid: str, authorization: str | None = Header(None)):
    from packages.provenance import runs as RUNHIST
    rec = RUNHIST.get(aid)
    if not rec: raise HTTPException(404, "unknown answer id")
    out = await service.ask(rec["question"], rec.get("mode", "BALANCED"), tenant_of(authorization), rec.get("as_of"))
    return {"original": {"decision": rec["decision"], "overall_confidence": rec["overall_confidence"]},
            "replayed": {"decision": out["decision"], "overall_confidence": out["overall_confidence"]},
            "differences": {k: [rec.get(k), out.get(k)] for k in ("decision", "overall_confidence")
                            if rec.get(k) != out.get(k)}}
@app.get("/v1/answers/{aid}/diff/{other}")
def answer_diff(aid: str, other: str):
    from packages.provenance import runs as RUNHIST
    try: return RUNHIST.diff(aid, other)
    except KeyError: raise HTTPException(404, "unknown answer id")
@app.get("/v1/research/{rid}/retrieval-debug")
def retrieval_debug(rid: str):
    from packages.provenance import runs as RUNHIST
    rec = RUNHIST.get(rid)
    if not rec: raise HTTPException(404, "unknown research id")
    return {"answer_id": rid, "retrieval": rec.get("retrieval_debug", [])}
@app.get("/v1/evidence/{eid}")
def get_evidence(eid: str):
    from packages.evidence.store import STORE
    for e in STORE.all_chunks():
        if e["id"] == eid: return e
    raise HTTPException(404, detail=err("EVIDENCE_NOT_FOUND", eid, "-"))
@app.get("/v1/claims/{cid}")
def get_claim(cid: str):
    try: neigh = list(G.neighbors(cid)) if cid in G else []
    except Exception: neigh = []
    return {"claim_id": cid, "graph_neighbors": neigh}
@app.get("/v1/graph/{entity}")
def graph(entity: str):
    return {"entity": entity, "neighbors": list(G.neighbors(entity)) if entity in G else [], "cypher": CYPHER}
@app.post("/v1/sources")
async def add_source(b: dict, authorization: str | None = Header(None)):
    from packages.common.ids import new_id
    from packages.evidence.store import STORE
    b["id"] = new_id("src"); STORE.add_source(b)
    BUS.publish(__import__("packages.common.events", fromlist=["Event"]).Event(event_type="source.created", payload={"source_id": b["id"]}))
    return b
@app.post("/v1/documents")
@idempotent_endpoint
async def add_doc(b: IngestIn, request: Request, authorization: str | None = Header(None)):
    return await service.ingest_text(b.filename, b.content, b.source_title, b.strategy, tenant_of(authorization), b.published_at)
@app.get("/v1/review/tasks")
def reviews(authorization: str | None = Header(None)):
    s = db.Session()
    try: return [{"id": r.id, "question": r.question, "status": r.status} for r in s.query(db.ReviewRow).all()]
    finally: s.close()
ALLOWED_TRANSITIONS = {"OPEN": {"IN_REVIEW", "REJECTED"}, "IN_REVIEW": {"APPROVED", "REJECTED", "ESCALATED"},
                       "ESCALATED": {"APPROVED", "REJECTED"}, "APPROVED": set(), "REJECTED": set()}
@app.post("/v1/review/tasks/{rid}/decision")
@idempotent_endpoint
async def decide(rid: str, b: ReviewDecision, request: Request):
    s = db.Session()
    try:
        r = s.query(db.ReviewRow).filter(db.ReviewRow.id==rid).first()
        if not r: raise HTTPException(404, "review not found")
        nxt = b.action.upper()
        cur = str(r.status)
        if nxt not in ALLOWED_TRANSITIONS.get(cur, set()):
            raise HTTPException(422, f"illegal transition {cur} -> {nxt}")
        setattr(r, "status", nxt); s.commit()
        BUS.publish(__import__("packages.common.events", fromlist=["Event"]).Event(event_type="review.completed", payload={"id": rid, "action": nxt, "note": b.note}))
        return {"id": rid, "status": nxt}
    finally: s.close()
@app.get("/v1/audit/{aid}")
def audit(aid: str):
    from packages.provenance.audit import LOG
    return {"entries": len(LOG), "tail": LOG[-5:]}
@app.get("/v1/stream")
async def stream(q: str):
    async def gen():
        for stage in ["Searching...","Analyzing...","Comparing...","Verifying...","Resolving contradictions...","Finalizing..."]:
            yield f"data: {json.dumps({'stage': stage, 'q': q})}\n\n"
        out = await service.ask(q)
        yield f"data: {json.dumps({'done': True, 'decision': out['decision'], 'confidence': out['overall_confidence']})}\n\n"
    return StreamingResponse(gen(), media_type="text/event-stream")
app.include_router(auth_router)
app.include_router(modes_router)
@app.get("/v1/system/models")
async def models():
    from packages.ai.registry import health_all
    return {"models": await health_all(), "ai_mode": __import__("os").getenv("VERITAS_AI_MODE", "mock")}
@app.get("/v1/system/usage")
def usage(groupby: str = "tenant", period: str = "total"):
    from packages.observability.budgets import report, LIMITS, ALERTS
    from packages.observability.cost import USAGE
    from packages.common.events import BUS as _BUS
    return {"usage": USAGE, "by": report(groupby, period), "period": period,
            "limits": LIMITS, "alerts": ALERTS[-10:], "queue_depth": len(_BUS.events), "dlq_depth": len(_BUS.dlq)}
@app.get("/v1/admin/config")
def admin_get():
    from packages.admin.config import get
    return get()
@app.put("/v1/admin/config")
def admin_put(b: dict, authorization: str | None = Header(None)):
    from packages.admin.config import put
    from packages.security.auth import decode as _dec
    actor = "admin"
    try: actor = _dec((authorization or "").replace("Bearer ", "")).get("sub", actor)
    except Exception: pass
    return put(b.get("values", {}), actor)
@app.post("/v1/evaluation/datasets")
def ds_create(b: dict):
    from packages.evaluation.datasets import create
    return create(b.get("name", "ds"), b.get("examples", []))
@app.get("/v1/evaluation/datasets")
def ds_list():
    from packages.evaluation.datasets import list_all
    return {"datasets": list_all()}
@app.post("/v1/evaluation/runs")
async def ds_run(b: dict):
    from packages.evaluation.datasets import run_dataset
    return await run_dataset(b["dataset_id"])
@app.get("/v1/system/integrity")
async def integrity():
    from packages.verification.integrity import EvidenceIntegrityWorkflow
    return await EvidenceIntegrityWorkflow()
PROJECTS: dict[str, dict] = {}
@app.post("/v1/projects")
def project_create(b: dict, authorization: str | None = Header(None)):
    from packages.common.ids import new_id as _n
    pid = _n("prj"); PROJECTS[pid] = {"id": pid, "tenant": tenant_of(authorization), **b}
    return PROJECTS[pid]
@app.get("/v1/projects")
def project_list(authorization: str | None = Header(None)):
    t = tenant_of(authorization)
    return {"projects": [p for p in PROJECTS.values() if p.get("tenant") == t]}
@app.get("/ready")
def ready():
    import os as _o
    import time as _t
    import sqlite3
    deps = {}
    try:
        _c = sqlite3.connect("./veritas.db"); _c.execute("SELECT 1"); deps["sqlite"] = "up"
    except Exception as e: deps["sqlite"] = f"down: {e}"
    for name, probe in (("postgres", None), ("redis", None), ("kafka", None), ("neo4j", None),
                        ("opensearch", None), ("s3", None), ("temporal", None)):
        env = {"postgres": "DATABASE_URL", "redis": "REDIS_URL", "kafka": "KAFKA_BOOTSTRAP",
               "neo4j": "NEO4J_URI", "opensearch": "OPENSEARCH_URL", "s3": "S3_ENDPOINT",
               "temporal": "TEMPORAL_HOST"}[name]
        deps[name] = "configured" if _o.getenv(env) else "not-configured(mock)"
    overall = deps["sqlite"] == "up"
    return {"ready": overall, "dependencies": deps, "ts": _t.time()}
@app.get("/live")
def live(): return {"alive": True}
@app.get('/v1/graph')
def graph_dump(tenant: str | None = None):
    nodes=[{'id': n, **{k: (v if isinstance(v,(str,int,float,bool)) else str(v)) for k,v in G.nodes[n].items()}} for n in G.nodes]
    if tenant: nodes=[x for x in nodes if x.get("tenant", "default")==tenant]
    keep={x["id"] for x in nodes}
    edges=[{'from': a, 'to': b, 'rel': d.get('rel')} for a,b,d in G.edges(data=True) if a in keep and b in keep]
    return {'nodes': nodes, 'edges': edges}
@app.middleware('http')
async def request_ids(request: Request, call_next):
    rid = request.headers.get('X-Request-ID', _nid('req'))
    request.state.request_id = rid; request.state.trace_id = _nid('tr')
    resp = await call_next(request)
    resp.headers['X-Request-ID'] = rid
    return resp
import os as _os2
if _os2.getenv('VERITAS_RATE_LIMIT', '1') == '1':
    from packages.security.ratelimit import middleware as _rl
    app.middleware('http')(_rl)
