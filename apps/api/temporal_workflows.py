from __future__ import annotations

"""Durable workflows (run locally; Temporal server adapter in infrastructure/)."""
async def DocumentIngestionWorkflow(filename, raw: bytes, source_id):
    from packages.evidence.ingestion import ingest
    return await ingest(filename, raw, source_id)
async def ResearchWorkflow(question, store, mode="BALANCED"):
    from packages.reasoning.agents import run_pipeline
    return await run_pipeline(question, store, mode)
async def EvidenceVerificationWorkflow(claim, evidences):
    from packages.reasoning.nli import entailment
    return [entailment(e["exact_quote"], claim["text"]) for e in evidences]
async def AnswerVerificationWorkflow(answer, claims, evidences, contradictions, conf):
    from packages.verification.auditor import audit
    return audit(answer, claims, evidences, contradictions, conf)
async def HumanReviewWorkflow(task_id, decision): return {"task_id": task_id, "decision": decision}
async def ReindexWorkflow(store): return {"chunks": len(store.all_chunks())}
async def SourceRefreshWorkflow(source): return {"source_id": source["id"], "freshness": "fresh"}
