from __future__ import annotations

STORE: dict[str, dict] = {}
def register(name: str, template: str, version: int = 1, model="local", temperature=0.0, system=""):
    STORE[name] = {"template": template, "version": version, "model": model, "temperature": temperature, "system": system}
    return STORE[name]
def get(name: str): return STORE.get(name)
register("planner","Decompose question: {question}",1)
register("extractor","Extract atomic claims: {text}",1)
register("verifier","Verify claim vs evidence: {claim} || {evidence}",1)
register("synthesizer","Synthesize with citations only: {claims}",1)
register("critic","Critique unsupported claims: {answer}",1)
