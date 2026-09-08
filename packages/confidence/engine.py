from __future__ import annotations


def compute(evidences, contradiction_penalty=0.0, coverage=1.0) -> dict:
    """Calibrated deterministic confidence.

    evidence_strength = mean weight of top-3 supporting evidences (weight = (rel+ent)/2).
    source_quality dampened via 0.6+0.4*q so a single mediocre source cannot veto
    strong corroboration; independence saturates at 3 distinct sources.
    """
    if not evidences: return {"confidence":0.0,"confidence_class":"LOW","coverage":0.0,"contradiction_penalty":contradiction_penalty,"evidence_count":0,"independent_sources":0}
    weights = sorted(((e.get("relevance_score",0)+e.get("entailment_score",0))/2 for e in evidences), reverse=True)
    k = min(3, len(weights))
    es = sum(weights[:k])/k
    sq = sum(e.get("source_reliability",0.5) for e in evidences)/len(evidences)
    nsrc = len({e.get("source_id") for e in evidences})
    indep = 0.85 + 0.15*min(1.0, nsrc/3)
    conf = es*(0.6+0.4*sq)*coverage*indep*max(0.0, 1-contradiction_penalty)
    conf = max(0.0, min(1.0, round(conf,4)))
    cls = "HIGH" if conf>=0.75 else ("MEDIUM" if conf>=0.5 else "LOW")
    return {"confidence": conf, "confidence_class": cls, "coverage": coverage, "contradiction_penalty": contradiction_penalty, "evidence_count": len(evidences), "independent_sources": nsrc}
def brier(y_true: list[int], y_prob: list[float]) -> float:
    return sum((p-y)**2 for p,y in zip(y_prob,y_true))/max(1,len(y_true))
def ece(y_true, y_prob, bins=10) -> float:
    import numpy as np
    y_true = np.array(y_true); y_prob = np.array(y_prob); e=0.0
    for b in range(bins):
        m = (y_prob>=b/bins)&(y_prob<(b+1)/bins)
        if m.sum(): e += abs(y_true[m].mean()-y_prob[m].mean())*m.mean()
    return float(e)
