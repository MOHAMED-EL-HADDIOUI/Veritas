from __future__ import annotations

"""Immutable research run history for replay + diff."""
RUNS: dict[str, dict] = {}
def save(answer_id: str, record: dict): RUNS[answer_id] = record; return record
def get(answer_id: str): return RUNS.get(answer_id)
def diff(a: str, b: str) -> dict:
    ra, rb = RUNS.get(a), RUNS.get(b)
    if not ra or not rb: raise KeyError("unknown answer id")
    ca = {c["claim_id"]: c for c in ra.get("claims", [])}; cb = {c["claim_id"]: c for c in rb.get("claims", [])}
    ea = {e["quote"] for c in ra.get("claims", []) for e in c.get("evidence", [])}
    eb = {e["quote"] for c in rb.get("claims", []) for e in c.get("evidence", [])}
    return {"added_claims": [c for i, c in cb.items() if i not in ca],
            "removed_claims": [c for i, c in ca.items() if i not in cb],
            "confidence_delta": round(rb.get("overall_confidence", 0) - ra.get("overall_confidence", 0), 4),
            "new_evidence": sorted(eb - ea)[:10], "lost_evidence": sorted(ea - eb)[:10],
            "sources_a": sorted({e.get("source_id") for c in ra.get("claims", []) for e in c.get("evidence", [])}),
            "sources_b": sorted({e.get("source_id") for c in rb.get("claims", []) for e in c.get("evidence", [])}),
            "decision_change": [ra.get("decision"), rb.get("decision")]}
