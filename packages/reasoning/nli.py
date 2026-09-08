from __future__ import annotations

import re

NUM = re.compile(r"\$?\d[\d,.]*\s?[BMKbmk%]?")
TOK = re.compile(r"[a-z0-9]+")
def norm_num(x: str) -> str: return re.sub(r"[$,\s]", "", x).lower()
def entailment(premise: str, hypothesis: str) -> float:
    p = set(TOK.findall(premise.lower())); h = set(TOK.findall(hypothesis.lower()))
    if not h: return 0.0
    base = len(p & h)/len(h)
    pn, hn = {norm_num(x) for x in NUM.findall(premise)}, {norm_num(x) for x in NUM.findall(hypothesis)}
    if hn and not set(hn) <= set(pn): base *= 0.6  # hypothesis numbers not covered by premise
    return round(min(1.0, base), 4)
