from __future__ import annotations

from typing import Literal

from pydantic import BaseModel

ClaimStatus = Literal["SUPPORTED","PARTIALLY_SUPPORTED","UNSUPPORTED","CONTRADICTED","UNCERTAIN","REQUIRES_REVIEW"]
Decision = Literal["ANSWER","ANSWER_WITH_CAVEATS","PARTIAL_ANSWER","UNCERTAIN","HUMAN_REVIEW_REQUIRED","REFUSE_UNSUPPORTED"]
class Source(BaseModel):
    id: str; type: str = "document"; uri: str = ""; provider: str = ""
    title: str = ""; author: str = ""; organization: str = ""
    published_at: str | None = None; retrieved_at: str | None = None
    language: str = "en"; trust_score: float = 0.5; authority_score: float = 0.5
    freshness_score: float = 0.5; metadata: dict = {}
class Document(BaseModel):
    id: str; source_id: str; external_id: str = ""; version: int = 1
    content_hash: str = ""; mime_type: str = "text/plain"; size: int = 0; language: str = "en"
    text: str = ""; tenant_id: str = "default"
class DocumentChunk(BaseModel):
    id: str; document_id: str; chunk_index: int; text: str; token_count: int = 0
    page_number: int | None = None; section: str | None = None; paragraph: int | None = None
    character_start: int = 0; character_end: int = 0; embedding: list[float] = []
class Claim(BaseModel):
    id: str; question_id: str = ""; text: str; normalized_text: str = ""
    claim_type: str = "factual"; subject: str = ""; predicate: str = ""; object: str = ""
    temporal_scope: str | None = None; geographic_scope: str | None = None
    status: ClaimStatus = "UNCERTAIN"; confidence: float = 0.0; evidence_count: int = 0
class Evidence(BaseModel):
    id: str; claim_id: str = ""; source_id: str; document_id: str; chunk_id: str
    exact_quote: str; location: dict = {}; relevance_score: float = 0.0
    entailment_score: float = 0.0; source_reliability: float = 0.5; evidence_weight: float = 0.0
    retrieved_at: str = ""; content_hash: str = ""
class Contradiction(BaseModel):
    id: str; claim_id: str = ""; kind: str = "TRUE_CONTRADICTION"; severity: str = "MEDIUM"
    description: str = ""; sources: list[str] = []
class Answer(BaseModel):
    answer: str; claims: list[dict] = []; overall_confidence: float = 0.0
    evidence_coverage: float = 0.0; contradictions: list[dict] = []
    decision: Decision = "UNCERTAIN"; human_review_required: bool = False
    answer_id: str = ""; verification_run_id: str = ""; trace_id: str = ""
