from __future__ import annotations

import math
import re
from collections import Counter

from packages.embeddings.local_tfidf import TfidfEmbedder, cosine
from packages.reranking.hybrid import hybrid_rerank

TOK = re.compile(r"[a-z0-9]+")
def bm25(query, docs, k1=1.5, b=0.75):
    N = len(docs) or 1
    df = Counter()
    tokd = []
    for d in docs:
        t = TOK.findall(d.lower()); tokd.append(t)
        for x in set(t): df[x] += 1
    avg = sum(len(t) for t in tokd)/N
    q = TOK.findall(query.lower()); out = []
    for t in tokd:
        c = Counter(t); s = 0.0
        for qq in q:
            f = c.get(qq, 0)
            idf = math.log(1+(N-df.get(qq,0)+0.5)/(df.get(qq,0)+0.5))
            s += idf*f*(k1+1)/(f+k1*(1-b+b*len(t)/avg))
        out.append(s)
    return out
def rrf(ranks: list[list[int]], k=60):
    s: dict[int,float] = {}
    for r in ranks:
        for i, idx in enumerate(r): s[idx] = s.get(idx,0)+1/(k+i+1)
    return s
def hybrid_search(query, chunks: list[dict], top_k=8, filters: dict | None = None, expand_neighbors=True):
    if filters:
        chunks = [c for c in chunks if all(str(c.get(k,""))==str(v) for k,v in filters.items())]
    if not chunks: return []
    texts = [c["text"] for c in chunks]
    emb = TfidfEmbedder(); emb.fit(texts+[query])
    qv = emb.embed([query])[0]; dvs = emb.embed(texts)
    dense = [cosine(qv, d) for d in dvs]
    sparse = bm25(query, texts)
    order_d = sorted(range(len(texts)), key=lambda i: dense[i], reverse=True)
    order_s = sorted(range(len(texts)), key=lambda i: sparse[i], reverse=True)
    fused = rrf([order_d, order_s])
    rer = hybrid_rerank(query, texts, qv, dvs)
    scored = []
    for i, c in enumerate(chunks):
        score = 0.5*fused.get(i,0)+0.5*rer[i]
        scored.append({**c, "relevance_score": round(float(score),4)})
    scored.sort(key=lambda x: x["relevance_score"], reverse=True)
    top = scored[:top_k]
    if expand_neighbors:  # neighbor chunk expansion: include adjacent chunk text
        by_doc: dict[str,list[dict]] = {}
        for c in chunks: by_doc.setdefault(c["document_id"], []).append(c)
        for t in top:
            sibs = sorted(by_doc.get(t["document_id"],[]), key=lambda x: x["chunk_index"])
            idx = [s["chunk_index"] for s in sibs]
            if t["chunk_index"] in idx:
                j = idx.index(t["chunk_index"])
                if j+1 < len(sibs): t["text"] = t["text"]+" "+sibs[j+1]["text"][:300]
    return top
