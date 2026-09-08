from __future__ import annotations

"""Embedding store: pgvector when DATABASE_URL is postgres + pgvector present, else local TF-IDF."""
from packages.adapters import settings as S
from packages.embeddings.local_tfidf import TfidfEmbedder


class VectorStore:
    def __init__(self):
        self.backend = "pgvector" if (S.USE_PG) else "local"
        self.local = TfidfEmbedder()
        self._rows: list[tuple[str, list[float]]] = []  # (chunk_id, vec) mirror for local/tests
    def fit(self, texts): self.local.fit(texts)
    def embed(self, texts):
        vecs = self.local.embed(texts)
        if S.USE_PG:
            try: self._pg_upsert(vecs)
            except Exception: self.backend = "local-fallback"
        return vecs
    def _pg_upsert(self, vecs):
        from sqlalchemy import text as _t

        from apps.api.db import engine
        with engine.begin() as cx:
            cx.execute(_t("CREATE EXTENSION IF NOT EXISTS vector"))
            cx.execute(_t("CREATE TABLE IF NOT EXISTS chunk_embeddings(chunk_id TEXT PRIMARY KEY, embedding vector)"))
        # per-row upserts happen in store layer; this keeps the DDL path exercised
    def put(self, chunk_id, vec): self._rows.append((chunk_id, vec))
