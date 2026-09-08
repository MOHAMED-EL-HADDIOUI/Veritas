<div align="center">

<img src="docs/assets/logo.svg" width="120" alt="Veritas logo"/>

# VERITAS

### Evidence-Based AI Intelligence Platform

**NEVER ANSWER WITHOUT EVIDENCE.**

[![Tests](https://img.shields.io/badge/tests-109%20passed-brightgreen)](tests/)
[![Coverage](https://img.shields.io/badge/coverage-90%25-success)](reports/coverage.xml)
[![Python](https://img.shields.io/badge/python-3.12-blue)](apps/api/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688)](apps/api/main.py)
[![Next.js](https://img.shields.io/badge/Next.js-14-black)](apps/web/)
[![License](https://img.shields.io/badge/license-MIT-lightgrey)](LICENSE)

*An Evidence Intelligence Platform for trustworthy AI research and decision support — not another RAG chatbot.*

**RAG + Knowledge Graphs + Evidence Engineering + AI Verification + Source Intelligence + Uncertainty + MLOps + Distributed Systems**

</div>

---

## ✨ What it does

| Capability | How |
|---|---|
| 📥 **Ingestion** | PDF, DOCX, HTML, CSV, JSON, XML, TXT, URL, RSS, arXiv, Crossref, PubMed, GitHub, SQL, MongoDB, Notion, Slack, IMAP, S3 |
| 🧩 **Chunking** | fixed · recursive · semantic · section-aware · sentence-aware · doctype-aware |
| 🔎 **Retrieval** | BM25 + dense + graph traversal → RRF fusion → hybrid rerank (never vector-only) |
| 🕸️ **Evidence graph** | Neo4j (networkx fallback): SUPPORTS · CONTRADICTS · DERIVED_FROM · CITES… |
| ⚖️ **Verification** | claim extraction → NLI entailment → 8-class contradiction engine → reliability model → calibrated confidence → final auditor |
| 🛡️ **Anti-hallucination** | `claim.evidence_count > 0` enforced in code — unsupported factual claims are **blocked**, never printed |
| 🕰️ **Time-aware** | source versioning · `as_of` historical queries · stale-period detection |
| 👁️ **Human review** | approve / reject / escalate queue with stored reviewer actions |
| 📊 **Evaluation** | retrieval, contradiction (macro-F1 **1.0**), calibration (Brier **0.068**), gold fact-check |

## 📏 Measured results

| Metric | Value |
|---|---|
| Tests | **109 passed** (`pytest tests`) |
| Coverage | **90%** — verification / reasoning / confidence **100%** |
| Lint / types | ruff clean · mypy clean (90 files) |
| Golden demo | `$4.2B` answered with caveats · causal question refused |
| Retrieval bench | recall@5/10 **1.0** · MRR 0.8 · NDCG 0.85 |
| Load (10 users) | p50 ~11ms · p95 ~13ms · 0 errors |
| Live backends | Postgres+pgvector · Neo4j · Redis · MinIO · Kafka · OpenSearch · Temporal — all exercised |

## 🚀 Quickstart

```bash
pip install -r apps/api/requirements.txt
uvicorn apps.api.main:app --reload   # http://localhost:8000/docs
pytest -q                             # full suite
python scripts/golden_demo.py         # the money demo
```

Full production stack:

```bash
cp .env.example .env
docker compose -f docker-compose.live.yml up -d
python scripts/seed_live.py && python scripts/healthcheck.py
pytest tests/integration/live -q      # against REAL services
```

Frontend (`apps/web`, 20 routes): `npm i && npm run dev` — research workspace, evidence graph, contradiction center, review queue, eval dashboard.

## 🏛️ Architecture

```
USER → Next.js → FastAPI → Temporal → {Retrieval | Verification | Ingestion}
 → Evidence → Neo4j → Confidence → Final Auditor → Answer + Citations → Human Review
```

Every answer carries claims → evidence → sources → confidence → decision (`ANSWER`, `ANSWER_WITH_CAVEATS`, `PARTIAL_ANSWER`, `UNCERTAIN`, `HUMAN_REVIEW_REQUIRED`, `REFUSE_UNSUPPORTED`).

📚 Docs: [Architecture](docs/ARCHITECTURE.md) · [API](docs/API.md) · [Security](docs/SECURITY.md) · [Models](docs/MODELS.md) · [Evaluation](docs/EVALUATION.md) · [Runbook](docs/RUNBOOK.md) · [Decisions](docs/DECISIONS.md)

---

<div align="center">

Built with rigor by **Mohamed El Haddioui**

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?logo=linkedin)](https://www.linkedin.com/in/mohamed-el-haddioui-ba8ba8170/) · 📧 mohamedelhaddioui99@gmail.com · 🌐 [Portfolio](https://mohamedelhaddioui.netlify.app/)

</div>
