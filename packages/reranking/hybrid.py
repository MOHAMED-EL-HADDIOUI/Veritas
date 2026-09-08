from __future__ import annotations

from packages.embeddings.local_tfidf import cosine


def cross_encoder_scores(query: str, docs: list[str], qvec, dvecs) -> list[float]:
    return [cosine(qvec, d) for d in dvecs]
def llm_rerank_scores(query: str, docs: list[str]) -> list[float]:
    qs = set(query.lower().split()); out = []
    for d in docs:
        ds = set(d.lower().split()); out.append(len(qs & ds)/max(1,len(qs)))
    return out
def hybrid_rerank(query, docs, qvec, dvecs, alpha=0.6):
    a = cross_encoder_scores(query, docs, qvec, dvecs); b = llm_rerank_scores(query, docs)
    return [alpha*x+(1-alpha)*y for x,y in zip(a,b)]
