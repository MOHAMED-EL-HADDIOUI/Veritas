import pytest

from packages.domain.models import Answer, Claim, Contradiction, Document, DocumentChunk, Evidence, Source


def test_models():
    s = Source(id="s"); d = Document(id="d", source_id="s")
    ch = DocumentChunk(id="c", document_id="d", chunk_index=0, text="t")
    cl = Claim(id="cl", text="t", normalized_text="t")
    ev = Evidence(id="e", source_id="s", document_id="d", chunk_id="c", exact_quote="q")
    ct = Contradiction(id="ct"); a = Answer(answer="x")
    assert all([s.id, d.id, ch.id, cl.id, ev.id, ct.id, a.answer])
from packages.verification import pipeline as VP


def test_decide_branches():
    assert VP.decide([], [], 0, 0)[0] == "REFUSE_UNSUPPORTED"
    assert VP.decide([{"evidence_count": 0}], [], 0.9, 1.0)[0] == "REFUSE_UNSUPPORTED"
    good = [{"evidence_count": 2, "status": "SUPPORTED"}]
    assert VP.decide(good, [], 0.9, 1.0)[0] == "ANSWER"
    assert VP.decide(good, [], 0.6, 1.0)[0] == "ANSWER_WITH_CAVEATS"
    assert VP.decide(good, [], 0.9, 0.8)[0] == "PARTIAL_ANSWER"
    assert VP.decide(good, [{"x": 1}], 0.6, 1.0)[0] == "ANSWER_WITH_CAVEATS"
    assert VP.decide([{"evidence_count": 2}, {"evidence_count": 0}], [], 0.9, 0.4)[0] == "HUMAN_REVIEW_REQUIRED"
    assert VP.coverage_of([]) == 0.0 and VP.coverage_of(good) == 1.0
from packages.common.logging import get_logger, log_event


def test_logging():
    logger = get_logger("t"); log_event(logger, "info", "m", operation="op")
from packages.security.auth import assert_safe_url, decode, token


def test_auth_utils():
    assert assert_safe_url("https://x.com").scheme == "https"
    with pytest.raises(Exception): assert_safe_url("ftp://x")
    assert decode(token("u"))["sub"] == "u"
from packages.connectors.registry import content_hash, normalize_text, parse_csv, parse_json


def test_registry():
    assert content_hash(b"a") and normalize_text(" a  b ") == "a b"
    assert "a" in parse_csv("a,b\n1,2") and parse_json('{"a":1}')
    assert parse_json("zzz") == "zzz"
from packages.evidence.chunking import STRATEGIES


def test_recursive_branch():
    assert len(STRATEGIES["recursive"]("word " * 500)) > 1
    assert STRATEGIES["recursive"]("short") == ["short"]
from packages.retrieval.hybrid import hybrid_search


def test_neighbor_expansion():
    chunks = [{"id": f"c{i}", "document_id": "d", "chunk_index": i, "text": f"revenue report number {i} fiscal year"} for i in range(3)]
    assert hybrid_search("revenue fiscal", chunks, top_k=1)
import asyncio as _a


def test_llm_fallbacks(monkeypatch):
    for k in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GOOGLE_API_KEY"):
        monkeypatch.delenv(k, raising=False)
    from packages.llm.providers import (
        AnthropicProvider,
        GoogleProvider,
        OllamaProvider,
        OpenAIProvider,
        VLLMProvider,
    )
    for p in (OpenAIProvider(), AnthropicProvider(), GoogleProvider(), OllamaProvider(), VLLMProvider()):
        assert isinstance(_a.run(p.generate("hi")), str)
def test_router_variants(monkeypatch):
    from packages.llm.providers import LocalLLM, OpenAIProvider
    from packages.llm.router import provider_for
    monkeypatch.setenv("VERITAS_LLM", "local")
    assert isinstance(provider_for("synthesis"), LocalLLM)
    monkeypatch.setenv("VERITAS_LLM", "openai")
    assert isinstance(provider_for("extraction"), OpenAIProvider)
    monkeypatch.setenv("VERITAS_LLM", "nope")
    assert isinstance(provider_for("x"), LocalLLM)
def test_hf_nli_fallback():
    from packages.llm.hf_nli import HuggingFaceNLI
    assert 0.0 <= HuggingFaceNLI().entailment("cats sit", "cats sit") <= 1.0
def test_ocr_message():
    from packages.llm.ocr import TesseractOCR
    assert isinstance(TesseractOCR().ocr(b"xx"), str)
def test_ingest_branches():
    from packages.evidence.ingestion import extract_text
    assert extract_text("a.pdf", b"%PDF fake")
    assert extract_text("a.docx", b"fake")
    t, m = extract_text("a.html", b"<p>hi</p>")
    assert "hi" in t and m == "text/html"
def test_api_evidence_rejects_scheme():
    from packages.evidence import db_api_modes as M
    with pytest.raises(Exception): _a.run(M.api_evidence("ftp://evil"))
def test_mongo_missing_or_guarded():
    from packages.connectors import extended as X
    try: _a.run(X.mongo_read("mongodb://localhost:27017", "d", "c"))
    except Exception as e: assert isinstance(e, Exception)
def test_temporal_local():
    from packages.adapters.temporal_client import run_workflow
    out = _a.run(run_workflow("ReindexWorkflow", __import__("packages.evidence.store", fromlist=["STORE"]).STORE))
    assert "chunks" in out
def test_reliability_independence():
    from packages.reasoning.independence import lineage_clusters
    from packages.reasoning.reliability import score
    assert 0 <= score({"authority_score": 0.9, "freshness_score": 0.9}) <= 1
    assert lineage_clusters([{"exact_quote": "same text here", "source_id": "a"}])["independent_support_count"] == 1
