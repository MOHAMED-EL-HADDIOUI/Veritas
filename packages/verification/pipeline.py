from __future__ import annotations


def decide(claims, contradictions, confidence, coverage) -> tuple[str,bool]:
    if not claims: return "REFUSE_UNSUPPORTED", True
    unsup = [c for c in claims if c.get("evidence_count",0)==0]
    if len(unsup)==len(claims): return "REFUSE_UNSUPPORTED", True
    if any(c.get("evidence_count",0)==0 for c in claims) or confidence<0.55 or len(contradictions)>0:
        if confidence<0.35 or coverage<0.5: return "HUMAN_REVIEW_REQUIRED", True
        return "ANSWER_WITH_CAVEATS", ("HUMAN_REVIEW_REQUIRED" in [c.get("status") for c in claims])
    if coverage<1.0: return "PARTIAL_ANSWER", False
    return ("ANSWER", False) if confidence>=0.75 else ("ANSWER_WITH_CAVEATS", False)
def coverage_of(claims) -> float:
    if not claims: return 0.0
    return sum(1 for c in claims if c.get("evidence_count",0)>0)/len(claims)
