# Workers

Idempotent, restartable background jobs (see `apps/api/workers.py` — run with `python -m apps.api.workers`):

| Worker | Job |
|---|---|
| ingestion | parse → OCR → embed → index → graph-extract (keyed by content_hash) |
| retrieval | hybrid BM25+dense+RRF+rerank request handling |
| verification | NLI + contradiction + confidence + auditor gate |
| graph | networkx → Neo4j sync (batched, idempotent by node id) |
| indexing | pgvector + OpenSearch sync (idempotent by content_hash) |
| notifications | review-event fan-out |

All workers are one-shot batch jobs in compose (`restart: "no"`); production runs them on a schedule.
