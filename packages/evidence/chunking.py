from __future__ import annotations

import re
from collections.abc import Callable

SENT = re.compile(r"(?<=[.!?])\s+")
def fixed_token(text, size=200):
    toks = text.split(); return [" ".join(toks[i:i+size]) for i in range(0, len(toks), size)] or [text]
def recursive(text, sizes=(400,200,100)):
    for s in sizes:
        parts = fixed_token(text, s)
        if len(parts) > 1: return parts
    return [text]
def sentence_aware(text): return SENT.split(text) or [text]
def section_aware(text):
    parts = re.split(r"\n#{1,3} |\n\n", text); return [p.strip() for p in parts if p.strip()] or [text]
def semantic(text, max_tokens=220):
    sents = sentence_aware(text); chunks, cur = [], ""
    for s in sents:
        if len((cur+" "+s).split()) > max_tokens: chunks.append(cur); cur = s
        else: cur = (cur+" "+s).strip()
    if cur: chunks.append(cur)
    return chunks or [text]
def doctype_aware(text, mime="text/plain"):
    if "csv" in mime or "json" in mime: return fixed_token(text, 300)
    if "html" in mime: return section_aware(text)
    return semantic(text)
STRATEGIES: dict[str, Callable[..., list[str]]] = {"fixed": fixed_token, "recursive": recursive, "semantic": semantic,
"section": section_aware, "sentence": sentence_aware, "doctype": doctype_aware}
