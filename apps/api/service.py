from __future__ import annotations

import time

from apps.api import db
from packages.common.events import BUS, Event
from packages.common.ids import new_id
from packages.evidence.ingestion import ingest
from packages.evidence.store import STORE
from packages.graph import evidence_graph as G
from packages.provenance import audit as AUD
from packages.provenance import lineage
from packages.reasoning.agents import run_pipeline
from packages.verification import auditor as AU
from packages.verification import pipeline as VP


async def ingest_text(filename, content, title="", strategy="semantic", tenant="default", published_at=None, authority=0.7):
    import datetime
    if len(content.encode("utf-8")) > 25 * 1024 * 1024: raise ValueError("document too large")
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    sid = next((s["id"] for s in STORE.sources.values()
                if s.get("tenant_id") == tenant and s.get("title") == (title or filename)), None)
    is_new_source = sid is None
    if is_new_source:
        sid = new_id("src")
    src = {"id": sid, "type": "document", "uri": filename, "title": title or filename, "authority_score": authority,
           "freshness_score": 0.8, "tenant_id": tenant, "published_at": published_at or now,
           "retrieved_at": now, "effective_at": published_at or now}
    STORE.add_source(src)
    doc, chunks = await ingest(filename, content.encode("utf-8"), sid, strategy, tenant)
    # true version semantics: same external key + new hash -> version bump, old kept
    key = (tenant, filename)
    prev = STORE.versions.get(key, [])
    doc["version"] = len(prev) + 1
    doc["published_at"] = src["published_at"]; doc["retrieved_at"] = now
    STORE.add_document(doc, chunks)
    STORE.versions.setdefault(key, []).append(doc)
    G.add_node(sid, "Source", title=src["title"], tenant=tenant); G.add_node(doc["id"], "Document", tenant=tenant)
    G.add_edge(sid, doc["id"], "SOURCE_OF")
    for c in chunks: G.add_node(c["id"], "Evidence", tenant=tenant); G.add_edge(doc["id"], c["id"], "CONTAINS")
    lineage.record([sid], [doc["id"]])
    BUS.publish(Event(event_type="document.ingested", payload={"document_id": doc["id"]}))
    s = db.Session()
    try:
        if is_new_source:
            s.add(db.SourceRow(id=sid, title=src["title"], data=src))
        s.add(db.DocumentRow(id=doc["id"], source_id=sid, content_hash=doc["content_hash"], text=doc["text"][:8000])); s.commit()
    finally: s.close()
    return {"source_id": sid, "document_id": doc["id"], "chunks": len(chunks), "content_hash": doc["content_hash"]}
async def ask(question, mode="BALANCED", tenant="default", as_of=None):
    from packages.admin.flags import enabled
    from packages.observability.cost import SEMCACHE, log_usage
    _ckey = f"{tenant}:{mode}:{as_of}:{question}"
    if enabled("ENABLE_SEMANTIC_CACHE"):
        hit = SEMCACHE.get(_ckey)
        if hit: return hit
    t0 = time.time(); trace = new_id("tr")
    from packages.observability.tracing import span as _span
    with _span("research", {"question": question[:200], "tenant": tenant, "mode": mode}):
        st = await run_pipeline(question, STORE, mode, tenant=tenant, as_of=as_of)
        with _span("verification", {"claims": len(st.claims)}):
            cov = sum(1 for c in st.claims if c.get("evidence_count",0)>0)/max(1,len(st.claims))
            decision, review = VP.decide(st.claims, st.contradictions, st.confidence, cov)
    with _span("synthesis"):
        if st.review_required: decision, review = (decision, True) if decision not in ("REFUSE_UNSUPPORTED","HUMAN_REVIEW_REQUIRED") else (decision, True)
        claims_out = []
        for c in st.claims:
            evs = c.get("_ev", [])
            strong = [e for e in evs if not e.get("contested")]
            status = "SUPPORTED" if len(strong)>=2 else ("PARTIALLY_SUPPORTED" if len(evs)>=1 else "UNSUPPORTED")
            if any(str(x.get("claim_id"))==c["id"] for x in st.contradictions): status = "CONTRADICTED"
            c["status"] = status
            if evs:
                G.add_node(c["id"], "Claim", text=c["text"][:120], tenant=tenant)
                for e in evs:
                    G.add_node(e["id"], "Evidence", tenant=tenant); G.add_edge(e["id"], c["id"], "SUPPORTS")
            shown = (sorted(strong, key=lambda e: e.get("source_reliability", 0.5), reverse=True)[:3]
                     + [e for e in evs if e.get("contested")][:1])
            claims_out.append({"claim_id": c["id"], "text": c["text"], "status": status, "confidence": round(min(0.99, st.confidence+0.05*len(strong)),4),
              "evidence": [{"source_id": e["source_id"], "citation": e["document_id"], "quote": e["exact_quote"][:300], "location": e["location"], "contested": bool(e.get("contested"))} for e in shown]})
        ans = {"answer": st.answer, "claims": claims_out, "overall_confidence": st.confidence, "evidence_coverage": round(cov,4),
          "contradictions": st.contradictions, "decision": decision, "human_review_required": review,
          "answer_id": new_id("ans"), "verification_run_id": new_id("vr"), "trace_id": trace}
        au = AU.audit(ans, st.claims, st.evidence, st.contradictions, st.confidence)
        ans["audit"] = au
        if not au["passed"]: ans["decision"] = "HUMAN_REVIEW_REQUIRED"; ans["human_review_required"] = True
        if review or ans["human_review_required"]:
            s = db.Session()
            try: s.add(db.ReviewRow(id=new_id("rev"), question=question, payload={"decision": ans["decision"], "confidence": ans["overall_confidence"]})); s.commit()
            finally: s.close()
            BUS.publish(Event(event_type="review.created", trace_id=trace, payload={"question": question}))
        AUD.record("api", "answer", why=question, sources=[e["source_id"] for e in st.evidence], evidence=[e["id"] for e in st.evidence], confidence=st.confidence, decision=ans["decision"])
        lineage.record([e["id"] for e in st.evidence], [ans["answer_id"]])
        BUS.publish(Event(event_type="answer.generated", trace_id=trace, payload={"answer_id": ans["answer_id"]}))
        ans["latency_ms"] = round((time.time()-t0)*1000, 1)
        ans["usage"] = log_usage("local", question, ans["answer"][:2000])
        try:
            from packages.observability.budgets import charge
            ans["budget"] = charge(tenant=tenant, model="local-deterministic", task="research", cost_usd=ans["usage"]["cost_usd"])
        except Exception as e:
            ans["budget"] = {"status": f"exceeded: {e}"}
        if ans["decision"] not in ("REFUSE_UNSUPPORTED",) and enabled("ENABLE_SEMANTIC_CACHE"):
            SEMCACHE.put(_ckey, ans)
    from packages.provenance import runs as RUNHIST
    RUNHIST.save(ans["answer_id"], {"question": question, "mode": mode, "tenant": tenant, "as_of": as_of,
        "answer": ans["answer"], "claims": claims_out, "overall_confidence": ans["overall_confidence"],
        "decision": ans["decision"], "retrieval_debug": getattr(st, "retrieval_debug", []),
        "model": "local-deterministic", "prompt_version": 1, "confidence_cfg": "mult-v1",
        "retrieval_cfg": {"top_k": 6, "mode": mode}})
    with _span("persistence"):
        s = db.Session()
        try:
            s.add(db.AnswerRow(id=ans["answer_id"], question=question, decision=ans["decision"],
                               confidence=ans["overall_confidence"], latency_ms=ans["latency_ms"],
                               cost_usd=ans["usage"]["cost_usd"], model="local-deterministic",
                               payload={k: ans.get(k) for k in ("answer", "claims", "contradictions")}))
            s.commit()
        finally: s.close()
    return ans
