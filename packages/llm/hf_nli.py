from __future__ import annotations


class HuggingFaceNLI:
    """Optional hosted NLI (cross-encoder). Falls back to local heuristic when unavailable."""
    def __init__(self, model="cross-encoder/nli-deberta-v3-small"):
        self.model = model; self._pipe = None
    def _load(self):
        import os
        if os.getenv("VERITAS_HF_NLI", "") != "1":
            return None  # explicit opt-in; default is the local heuristic (no downloads)
        if self._pipe is None:
            try:
                from transformers import pipeline
                self._pipe = pipeline("text-classification", model=self.model)
            except Exception: self._pipe = False
        return self._pipe or None
    def entailment(self, premise: str, hypothesis: str) -> float:
        pipe = self._load()
        if not pipe:
            from packages.reasoning.nli import entailment as local
            return local(premise, hypothesis)
        out = pipe(f"{premise} [SEP] {hypothesis}")[0]
        return round(float(out["score"]) if "ENTAIL" in out["label"].upper() else 1-float(out["score"]), 4)
