from __future__ import annotations

"""Calibration benchmark -> reports/eval.{json,csv,html}."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import csv
import json

from packages.confidence.engine import brier, ece


def main():
    y_true = [1, 1, 1, 0, 1, 0, 1, 1, 0, 1]
    y_prob = [0.9, 0.8, 0.85, 0.3, 0.75, 0.2, 0.95, 0.6, 0.4, 0.7]
    rep = {"brier": round(brier(y_true, y_prob), 4), "ece": round(ece(y_true, y_prob), 4),
           "n": len(y_true), "accuracy_at_05": sum((p >= .5) == bool(y) for p, y in zip(y_prob, y_true)) / len(y_true)}
    d = pathlib.Path(__file__).resolve().parents[1] / "reports"; d.mkdir(exist_ok=True)
    (d / "eval.json").write_text(json.dumps(rep, indent=1))
    with open(d / "eval.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["metric", "value"]); [w.writerow([k, v]) for k, v in rep.items()]
    (d / "eval.html").write_text(f"<html><body><h1>Veritas calibration</h1><pre>{json.dumps(rep, indent=1)}</pre></body></html>")
    print(rep); return rep
if __name__ == "__main__": main()
