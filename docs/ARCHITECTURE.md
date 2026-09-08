# Architecture
Correctness > performance > cost.
USER -> Next.js -> FastAPI -> Temporal -> {Retrieval(pgvector+OpenSearch), Verification(LLM/NLI), Ingestion(Kafka)} -> Evidence -> Neo4j -> Confidence -> Auditor -> Answer+Evidence -> Human Review.
Local mode: SQLite + TF-IDF + BM25 + in-memory graph; adapters for Postgres/pgvector/OpenSearch/Neo4j/Kafka/Temporal keep prod swap clean.

---
<div align="center">

<img src="assets/logo.svg" width="64" alt="Veritas logo"/>

**Veritas** — *Never answer without evidence.*<br/>
Mohamed El Haddioui · [LinkedIn](https://www.linkedin.com/in/mohamed-el-haddioui-ba8ba8170/) · mohamedelhaddioui99@gmail.com · [Portfolio](https://mohamedelhaddioui.netlify.app/)

</div>
