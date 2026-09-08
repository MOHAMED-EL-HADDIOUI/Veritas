from __future__ import annotations

import hashlib
import math
import re
from collections import Counter

TOK = re.compile(r"[a-z0-9]+")
def tok(t: str): return TOK.findall(t.lower())
def _idx(word: str, dim: int) -> int:
    # stable across processes (Python hash() is salted per-process)
    return int(hashlib.md5(word.encode("utf-8")).hexdigest(), 16) % dim
class TfidfEmbedder:
    """Deterministic local embedding provider (swappable with hosted/open-source/multilingual)."""
    def __init__(self, dim: int = 256): self.dim = dim; self.df: Counter = Counter(); self.n = 0
    def fit(self, texts: list[str]):
        for t in texts:
            self.n += 1
            for w in set(tok(t)): self.df[w] += 1
    def embed(self, texts: list[str]) -> list[list[float]]:
        vecs = []
        for t in texts:
            c = Counter(tok(t)); v = [0.0]*self.dim
            for w, f in c.items():
                idf = math.log((1+self.n)/(1+self.df.get(w,0)))+1.0
                v[_idx(w, self.dim)] += f*idf
            n = math.sqrt(sum(x*x for x in v)) or 1.0
            vecs.append([x/n for x in v])
        return vecs
def cosine(a: list[float], b: list[float]) -> float:
    import math
    d = math.sqrt(sum(x*x for x in a))*math.sqrt(sum(x*x for x in b))
    return (sum(x*y for x,y in zip(a,b))/d) if d else 0.0
