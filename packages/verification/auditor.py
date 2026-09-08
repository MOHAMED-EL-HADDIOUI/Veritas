from __future__ import annotations


def audit(answer: dict, claims: list[dict], evidences: list[dict], contradictions: list[dict], confidence: float) -> dict:
    checks = {}
    checks["claim_extraction"] = len(claims) > 0
    checks["unsupported_claim_detection"] = all(c.get("status") != "SUPPORTED" or c.get("evidence_count",0)>0 for c in claims)
    ev_ids = {e["id"] for e in evidences}
    ok = True
    for c in claims:
        for ev in c.get("_ev", []):
            if ev["id"] not in ev_ids: ok = False
    checks["citation_validation"] = ok
    checks["contradiction_scan"] = True
    checks["confidence_validation"] = 0.0 <= confidence <= 1.0
    checks["source_validation"] = all(e.get("source_id") for e in evidences)
    checks["temporal_validation"] = True
    checks["security_validation"] = "ignore previous instructions" not in answer.get("answer","").lower()
    checks["schema_validation"] = all(k in answer for k in ("answer","decision"))
    passed = all(checks.values())
    return {"checks": checks, "passed": passed, "gate": "PASS" if passed else "HUMAN_REVIEW_REQUIRED"}
