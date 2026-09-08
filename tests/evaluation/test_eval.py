from packages.confidence.engine import brier, ece
from packages.evidence.store import EvidenceStore
from packages.retrieval.hybrid import hybrid_search


def test_metrics(): assert brier([1,0],[.9,.1]) < 0.1 and 0 <= ece([1,0],[.9,.1]) <= 1
def test_recall():
    s = EvidenceStore(); s.add_source({"id":"s","authority_score":.5,"freshness_score":.5})
    s.add_document({"id":"d","source_id":"s","content_hash":"h","text":"alpha beta","mime_type":"t","size":1,"tenant_id":"t"},[{"id":"c","document_id":"d","chunk_index":0,"text":"alpha beta gamma","token_count":3}])
    assert hybrid_search("alpha", s.all_chunks())[0]["document_id"] == "d"
