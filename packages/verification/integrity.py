from __future__ import annotations

"""EvidenceIntegrityWorkflow: periodic consistency checker + reports."""
from packages.common.hashing import sha256_text
from packages.evidence.store import STORE
from packages.graph import evidence_graph as G


def check() -> dict:
    issues = []
    chunk_ids = set(STORE.chunks)  # snapshot guard for iteration stability
    for cid in chunk_ids:
        c = STORE.chunks[cid]
        if c["document_id"] not in STORE.documents: issues.append({"type": "chunk_missing_document", "id": cid})
        d = STORE.documents.get(c["document_id"])
        if d and d["source_id"] not in STORE.sources: issues.append({"type": "evidence_missing_source", "id": cid})
        if d and sha256_text(d["text"]) != d["content_hash"]: issues.append({"type": "invalid_hash", "id": d["id"]})
        if not G.G.has_node(cid): issues.append({"type": "orphaned_chunk_node", "id": cid})
    for did, d in STORE.documents.items():
        if d.get("version", 1) < 1: issues.append({"type": "invalid_version", "id": did})
    for n, attrs in G.G.nodes(data=True):
        if G.G.degree(n) == 0: issues.append({"type": "orphaned_graph_node", "id": n})
        if attrs.get("kind") == "Claim" and not any(
                d.get("rel") in ("SUPPORTS", "CORROBORATES") for _, _, d in G.G.in_edges(n, data=True)):
            issues.append({"type": "claim_without_evidence", "id": n})
    return {"checked_at": __import__("time").time(), "issues": issues, "ok": not issues,
            "counts": {"chunks": len(STORE.chunks), "documents": len(STORE.documents), "sources": len(STORE.sources)}}
async def EvidenceIntegrityWorkflow() -> dict: return check()
