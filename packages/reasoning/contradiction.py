from __future__ import annotations

import re

from packages.common.ids import new_id
from packages.reasoning.nli import TOK, entailment

YEAR = re.compile(r"\b(?:19|20)\d{2}\b")
FIGURE = re.compile(r"\$?\d[\d,.]*\s?(?:B\b|M\b|K\b|%|billion|million|trillion)", re.IGNORECASE)
SAME_EVENT = {"found", "establish", "born", "incorporat", "launch"}
SCOPE_WORDS = {"global", "worldwide", "europe", "european", "asia", "asian", "america", "american", "usa",
               "china", "chinese", "regional", "domestic", "international", "national", "local"}
def years(t: str) -> set[str]: return set(YEAR.findall(t))
def figures(t: str) -> set[str]:
    from packages.reasoning.nli import norm_num
    return {norm_num(x.strip()) for x in FIGURE.findall(t)}
def _stems(t: str) -> set[str]:
    out = set()
    for w in TOK.findall(t.lower()):
        if len(w) > 5 and w.endswith("ing"): w = w[:-3]
        if len(w) > 4 and w.endswith("ed"): w = w[:-2]
        out.add(w)
    return out
def classify(a: str, b: str) -> str:
    ya, yb = set(YEAR.findall(a)), set(YEAR.findall(b))
    fa, fb = figures(a), figures(b)
    if fa and fb and fa != fb and ya != yb and ya and yb: return "TEMPORAL_DIFFERENCE"
    if ya and yb and ya != yb and (_stems(a) & _stems(b) & SAME_EVENT):
        return "TRUE_CONTRADICTION"  # single-event attribute (founded/established) with conflicting value
    if ya and yb and ya != yb: return "TEMPORAL_DIFFERENCE"
    sa, sb = SCOPE_WORDS & set(TOK.findall(a.lower())), SCOPE_WORDS & set(TOK.findall(b.lower()))
    if sa and sb and sa != sb and fa and fb and fa != fb: return "SCOPE_DIFFERENCE"
    fa, fb = figures(a), figures(b)
    if fa and fb and fa != fb:
        # same scope + same period but different key figures -> true contradiction
        if entailment(a, b) > 0.2 or entailment(b, a) > 0.2: return "TRUE_CONTRADICTION"
        return "SCOPE_DIFFERENCE"
    ea, eb = entailment(a, b), entailment(b, a)
    if ea < 0.25 and eb < 0.25: return "UNRESOLVED_CONFLICT"
    return "APPARENT_CONTRADICTION"
def detect(claim: dict, evidences: list[dict]) -> list[dict]:
    out = []
    for i in range(len(evidences)):
        for j in range(i+1, len(evidences)):
            k = classify(evidences[i]["exact_quote"], evidences[j]["exact_quote"])
            if k in ("TRUE_CONTRADICTION","UNRESOLVED_CONFLICT"):
                out.append({"id": new_id("ct"), "claim_id": claim["id"], "kind": k, "severity": "HIGH" if k=="TRUE_CONTRADICTION" else "MEDIUM",
                  "description": f"{k}: E{i} vs E{j}", "sources": [evidences[i]["source_id"], evidences[j]["source_id"]],
                  "evidence_ids": [evidences[i]["id"], evidences[j]["id"]]})
    return out
