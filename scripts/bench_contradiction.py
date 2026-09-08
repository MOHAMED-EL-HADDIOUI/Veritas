from __future__ import annotations

"""Contradiction benchmark: precision/recall/F1 + confusion over 7 classes."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import json

from packages.reasoning.contradiction import classify


def main():
    _root = pathlib.Path(__file__).resolve().parents[1]
    rows = [json.loads(line) for line in (_root / "tests/evaluation/contradiction_cases.jsonl").read_text().splitlines()]
    labels = sorted({r["label"] for r in rows})
    conf = {t: {p: 0 for p in labels} for t in labels}
    for r in rows:
        pred = classify(r["a"], r["b"])
        if pred not in conf: pred = "UNRESOLVED_CONFLICT"
        conf[r["label"]][pred] += 1
    prec, rec = {}, {}
    for label in labels:
        tp = conf[label][label]
        prec[label] = tp / max(1, sum(conf[t][label] for t in labels))
        rec[label] = tp / max(1, sum(conf[label].values()))
    f1 = {label: (2*prec[label]*rec[label]/max(1e-9, prec[label]+rec[label])) for label in labels}
    out = {"precision": prec, "recall": rec, "f1": {k: round(v, 4) for k, v in f1.items()},
           "macro_f1": round(sum(f1.values())/len(f1), 4), "confusion": conf}
    print(out); return out
if __name__ == "__main__": main()
