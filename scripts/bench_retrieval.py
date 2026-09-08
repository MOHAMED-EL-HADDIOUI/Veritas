from __future__ import annotations

"""Retrieval benchmark: Recall@5/10, MRR, NDCG, P@K, citation P/R on deterministic mini-corpus."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import asyncio
import math

DOCS = [("d1", "Helios revenue was $8.4B in fiscal 2025 with audited statements."),
        ("d2", "Helios was founded in 1998 in Berlin by engineers."),
        ("d3", "Mara Voss served as chief executive of Helios since 2021."),
        ("d4", "Helios employed 12000 people at end of 2025."),
        ("d5", "Helios Grid OS launched in 2020 reached version 6."),
        ("d6", "Baking sourdough requires flour water salt and patience.")]
QUERIES = [("What was Helios revenue in 2025?", "d1"), ("Where was Helios founded?", "d2"),
           ("Who leads Helios?", "d3"), ("Helios headcount 2025?", "d4")]
def dcg(rs): return sum(r / math.log2(i + 2) for i, r in enumerate(rs))
async def main():
    from packages.evidence.store import EvidenceStore
    from packages.retrieval.hybrid import hybrid_search
    s = EvidenceStore(); s.add_source({"id": "sx", "authority_score": 0.5, "freshness_score": 0.5})
    for did, t in DOCS:
        s.add_document({"id": did, "source_id": "sx", "content_hash": did, "text": t, "mime_type": "t", "size": 1, "tenant_id": "b"},
                       [{"id": f"c{did}", "document_id": did, "chunk_index": 0, "text": t, "token_count": 9}])
    r5 = r10 = mrr = ndcg = p = cit_r = 0; n = len(QUERIES)
    for q, gold in QUERIES:
        hits = hybrid_search(q, s.all_chunks(), top_k=10)
        ids = [h["document_id"] for h in hits]
        r5 += gold in ids[:5]; r10 += gold in ids[:10]
        rank = ids.index(gold) + 1 if gold in ids else 99
        mrr += 1 / rank; ndcg += dcg([1 if i == gold else 0 for i in ids]) / dcg([1])
        p += (1 if ids and ids[0] == gold else 0); cit_r += gold in ids[:3]
    out = {"recall@5": r5/n, "recall@10": r10/n, "mrr": round(mrr/n, 4), "ndcg": round(ndcg/n, 4),
           "precision@1": p/n, "citation_recall@3": cit_r/n}
    print(out); return out
if __name__ == "__main__": asyncio.run(main())
