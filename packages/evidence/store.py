from __future__ import annotations

from packages.embeddings.local_tfidf import TfidfEmbedder


class EvidenceStore:
    def __init__(self):
        self.sources: dict[str,dict] = {}; self.documents: dict[str,dict] = {}
        self.chunks: dict[str,dict] = {}; self.embedder = TfidfEmbedder()
        self.versions: dict[tuple, list[dict]] = {}
    def add_source(self, s: dict): self.sources[s["id"]] = s; return s
    def add_document(self, d: dict, chunks: list[dict]):
        self.documents[d["id"]] = d
        texts = [c["text"] for c in chunks]
        self.embedder.fit(texts)
        vecs = self.embedder.embed(texts)
        for c, v in zip(chunks, vecs):
            c["embedding"] = v; self.chunks[c["id"]] = c
        return d
    def all_chunks(self): return list(self.chunks.values())
    def reset(self):
        self.sources.clear(); self.documents.clear(); self.chunks.clear(); self.versions.clear()
        self.embedder = TfidfEmbedder()
STORE = EvidenceStore()
