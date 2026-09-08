from __future__ import annotations


class UnsupportedClaimBlocked(Exception): pass
def require_evidence(claim: dict):
    if claim.get("claim_type","factual") == "factual" or True:
        if claim.get("evidence_count",0) <= 0:
            raise UnsupportedClaimBlocked(f"claim {claim.get('id')} has no evidence")
