from __future__ import annotations

import hashlib
import re

TOK = re.compile(r"[a-z0-9]+")
def cluster(evidences: list[dict]) -> list[dict]:
    """Assign lineage_cluster_id, parent_source_id, derived_from, similarity."""
    groups: dict[str, list[dict]] = {}
    for e in evidences:
        key = hashlib.sha256(e["exact_quote"][:80].lower().encode()).hexdigest()[:12]
        groups.setdefault(key, []).append(e)
    out = []
    for cid, members in groups.items():
        members = sorted(members, key=lambda x: x.get("retrieved_at", ""))
        parent = members[0]
        for m in members:
            pt, mt = set(TOK.findall(parent["exact_quote"].lower())), set(TOK.findall(m["exact_quote"].lower()))
            sim = len(pt & mt) / max(1, len(pt | mt))
            out.append({**m, "lineage_cluster_id": cid, "parent_source_id": parent["source_id"],
                        "derived_from": None if m["id"] == parent["id"] else parent["id"], "similarity": round(sim, 4)})
    return out
def effective_independent(evidences: list[dict]) -> int:
    return len({e.get("lineage_cluster_id", e["id"]) for e in evidences})
