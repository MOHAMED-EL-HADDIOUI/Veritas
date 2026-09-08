from __future__ import annotations

import re

from packages.common.ids import new_id

SENT = re.compile(r"(?<=[.!?])\s+")
def extract_claims(answer_text: str, question_id="") -> list[dict]:
    out = []
    for s in [x.strip() for x in SENT.split(answer_text) if len(x.strip())>20]:
        out.append({"id": new_id("cl"), "question_id": question_id, "text": s, "normalized_text": s.lower(),
          "claim_type": "factual", "subject": s[:40], "predicate": "", "object": "", "temporal_scope": None,
          "geographic_scope": None, "status": "UNCERTAIN", "confidence": 0.0, "evidence_count": 0})
    return out
