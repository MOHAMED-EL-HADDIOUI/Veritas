from __future__ import annotations

import time

LOG: list[dict] = []
def record(who, what, when=None, why="", model="", prompt_version=1, sources=None, evidence=None, retrieval_cfg=None, confidence=None, reviewer=None, decision=""):
    LOG.append({"who": who, "what": what, "when": when or time.time(), "why": why, "model": model, "prompt_version": prompt_version, "sources": sources or [], "evidence": evidence or [], "retrieval_cfg": retrieval_cfg or {}, "confidence": confidence, "reviewer": reviewer, "decision": decision})
