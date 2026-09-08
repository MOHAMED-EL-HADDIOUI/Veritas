from __future__ import annotations


def lineage_clusters(evidences: list[dict]) -> dict:
    seen: dict[str,dict] = {}
    for e in evidences:
        key = e["exact_quote"][:60].lower()
        seen.setdefault(key, {**e, "count":0}); seen[key]["count"] += 1
    clusters = list(seen.values())
    return {"independent_support_count": len(clusters), "effective_source_count": len(clusters),
            "source_cluster_count": len(clusters), "total": len(evidences)}
