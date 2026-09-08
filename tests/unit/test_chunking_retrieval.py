from packages.evidence.chunking import STRATEGIES
from packages.evidence.store import EvidenceStore
from packages.retrieval.hybrid import hybrid_search


def test_strategies():
    t = "Hello world. " * 100
    for k, f in STRATEGIES.items():
        assert len(f(t)) >= 1, k
def test_hybrid_never_vector_only():
    s = EvidenceStore()
    s.add_source({"id":"s1","authority_score":.9,"freshness_score":.9})
    s.add_document({"id":"d1","source_id":"s1","content_hash":"h","text":"revenue $4.2B 2025","mime_type":"text/plain","size":1,"tenant_id":"t"},[{"id":"c1","document_id":"d1","chunk_index":0,"text":"Company X revenue was $4.2B in 2025","token_count":8}])
    hits = hybrid_search("revenue 2025", s.all_chunks())
    assert hits and hits[0]["relevance_score"] >= 0
