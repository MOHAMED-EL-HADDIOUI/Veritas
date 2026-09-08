from __future__ import annotations

W = {"authority":0.25,"accuracy":0.20,"recency":0.15,"primary":0.15,"independence":0.10,"methodology":0.10,"citation":0.05}
def score(source: dict, accuracy_history=0.7, is_primary=True, independence=0.8, methodology=0.6, citation_q=0.6) -> float:
    return round(W["authority"]*source.get("authority_score",0.5)+W["accuracy"]*accuracy_history+W["recency"]*source.get("freshness_score",0.5)+W["primary"]*(1.0 if is_primary else 0.3)+W["independence"]*independence+W["methodology"]*methodology+W["citation"]*citation_q,4)
