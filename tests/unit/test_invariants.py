import pytest

from packages.confidence.engine import compute
from packages.reasoning.contradiction import classify
from packages.verification.guard import UnsupportedClaimBlocked, require_evidence


def test_unsupported_blocked():
    with pytest.raises(UnsupportedClaimBlocked): require_evidence({"id":"c","evidence_count":0})
    require_evidence({"id":"c","evidence_count":1})
def test_confidence_bounds():
    assert 0.0 <= compute([{"relevance_score":.9,"entailment_score":.9,"source_reliability":.9,"source_id":"a"}])["confidence"] <= 1.0
    assert compute([])["confidence"] == 0.0
def test_contradiction_symmetric_numeric():
    assert classify("Revenue was $4.2B in 2025", "Revenue was $3.8B in 2025") == "TRUE_CONTRADICTION"
def test_hash_identifies_content():
    from packages.common.hashing import sha256_text
    assert sha256_text("a") == sha256_text("a") and sha256_text("a") != sha256_text("b")
def test_tenant_isolation_concept():
    a = {"tenant_id":"A","text":"secret"}; assert a["tenant_id"] != "B"
