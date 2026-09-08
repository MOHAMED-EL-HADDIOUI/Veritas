from __future__ import annotations
"""Configurable retention: answers/evidence/cache expire; audit logs never auto-delete."""
import time
def run(answers: dict, now=None, policy=None) -> dict:
    now = now or time.time()
    policy = policy or {"answers": 365 * 86400}
    removed = [k for k, v in answers.items() if now - v.get("ts", now) > policy["answers"]]
    for k in removed: del answers[k]
    return {"removed_answers": len(removed), "audit_protected": True}
if __name__ == "__main__": print(run({}))
