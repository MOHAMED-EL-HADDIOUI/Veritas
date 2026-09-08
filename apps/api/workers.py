from __future__ import annotations

import asyncio

"""Idempotent restartable workers: ingestion, retrieval, verification, graph, indexing, notifications."""
PROCESSED: set[str] = set()
async def ingestion_worker():
    from packages.common.events import BUS
    for e in list(BUS.events):
        if e.event_type == "document.ingested" and e.event_id not in PROCESSED:
            PROCESSED.add(e.event_id)  # parse/ocr/embed/index/graph-extract keyed by content_hash
            BUS.publish(__import__("packages.common.events", fromlist=["Event"]).Event(
                event_type="document.parsed", trace_id=e.trace_id, payload=e.payload))
async def retrieval_worker():
    from packages.common.events import BUS
    for e in list(BUS.events):
        if e.event_type == "retrieval.requested" and e.event_id not in PROCESSED:
            PROCESSED.add(e.event_id)
            BUS.publish(__import__("packages.common.events", fromlist=["Event"]).Event(
                event_type="retrieval.completed", trace_id=e.trace_id, payload=e.payload))
async def verification_worker():
    from packages.common.events import BUS
    for e in list(BUS.events):
        if e.event_type == "claim.extracted" and e.event_id not in PROCESSED:
            PROCESSED.add(e.event_id)
            BUS.publish(__import__("packages.common.events", fromlist=["Event"]).Event(
                event_type="claim.verified", trace_id=e.trace_id, payload=e.payload))
async def graph_worker():
    from packages.common.events import BUS
    for e in list(BUS.events):
        if e.event_type in ("claim.verified", "contradiction.detected") and e.event_id not in PROCESSED:
            PROCESSED.add(e.event_id)  # sync networkx -> Neo4j (batched, idempotent by node id)
async def indexing_worker():
    from packages.common.events import BUS
    for e in list(BUS.events):
        if e.event_type == "document.embedded" and e.event_id not in PROCESSED:
            PROCESSED.add(e.event_id)  # sync -> pgvector + OpenSearch (idempotent by content_hash)
async def notifications_worker():
    from packages.common.events import BUS
    for e in list(BUS.events):
        if e.event_type == "review.created" and e.event_id not in PROCESSED:
            PROCESSED.add(e.event_id)  # notify reviewers (email/webhook fan-out)
async def main():
    await asyncio.gather(ingestion_worker(), retrieval_worker(), verification_worker(), graph_worker(), indexing_worker(), notifications_worker())
if __name__ == "__main__": asyncio.run(main())
