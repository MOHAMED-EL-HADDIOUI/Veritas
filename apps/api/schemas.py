from __future__ import annotations

from pydantic import BaseModel


class AskIn(BaseModel):
    question: str; mode: str = "BALANCED"; top_k: int = 6; as_of: str | None = None
class IngestIn(BaseModel):
    filename: str; content: str; source_title: str = ""; strategy: str = "semantic"; published_at: str | None = None
class ReviewDecision(BaseModel):
    action: str; note: str = ""
