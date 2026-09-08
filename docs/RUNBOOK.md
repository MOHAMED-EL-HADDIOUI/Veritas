# Runbook
## Bring-up
```
cp .env.example .env
make up        # live stack (postgres:5434 redis:6381 neo4j:7474/7687 kafka:9094 minio:9002 temporal:7234 opensearch:9200)
make seed
make health
```
## Verify
`make test-integration` (mock/offline) · `make test-live` (needs stack) · `make test-e2e` · `make evaluation`
## Kafka from host vs network
Host→broker metadata can flap on Docker Desktop. Canonical proof runs in-network:
`make test-live-kafka` (= docker run on veritas_default with VERITAS_KAFKA=kafka:9092).
## Failure modes
- Port taken (5432/6379/9000/9092 by other stacks) → live compose uses 5434/6381/9002-3/9094/7234.
- Host postgres on 5433 with different password → use 5434 (own container).
- `kafka:9092` unresolvable from host → EXTERNAL listener localhost:9094 for host, PLAINTEXT for network.
- Temporal needs DB=postgres12 (not postgresql).
- Docker daemon OOM (8GB box, many stacks) → restart Docker Desktop, retry.
## Backup/DR
`make backup` → tarball(sqlite, objectstore, datasets, model config). Restore: extract, run integrity (`GET /v1/system/integrity`).

---
<div align="center">

<img src="assets/logo.svg" width="64" alt="Veritas logo"/>

**Veritas** — *Never answer without evidence.*<br/>
Mohamed El Haddioui · [LinkedIn](https://www.linkedin.com/in/mohamed-el-haddioui-ba8ba8170/) · mohamedelhaddioui99@gmail.com · [Portfolio](https://mohamedelhaddioui.netlify.app/)

</div>
