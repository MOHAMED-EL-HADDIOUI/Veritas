from __future__ import annotations

"""Lexical index: OpenSearch REST when OPENSEARCH_URL set, else in-memory BM25 (retrieval.hybrid)."""
from packages.adapters import settings as S


class LexicalIndex:
    def __init__(self, index="veritas-chunks"):
        self.index = index; self.backend = "opensearch" if S.OPENSEARCH_URL else "memory"
        self._docs: list[dict] = []
    async def add(self, doc: dict):
        if self.backend == "opensearch":
            import httpx
            async with httpx.AsyncClient(timeout=15) as c:
                await c.post(f"{S.OPENSEARCH_URL}/{self.index}/_doc", json=doc)
            return
        self._docs.append(doc)
    async def search(self, query: str, top_k=10) -> list[dict]:
        if self.backend == "opensearch":
            import httpx
            async with httpx.AsyncClient(timeout=15) as c:
                r = await c.post(f"{S.OPENSEARCH_URL}/{self.index}/_search",
                                 json={"query": {"match": {"text": query}}, "size": top_k})
                r.raise_for_status()
                return [h["_source"] for h in r.json()["hits"]["hits"]]
        from packages.retrieval.hybrid import bm25
        texts = [d.get("text", "") for d in self._docs]
        scores = bm25(query, texts)
        order = sorted(range(len(texts)), key=lambda i: scores[i], reverse=True)[:top_k]
        return [self._docs[i] for i in order]
