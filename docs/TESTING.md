# Testing
- `make test` unit+all offline (mock AI, mock transports). Live: `make test-live` (needs `make up`).
- E2E: `make test-e2e` — canonical golden corpus (tests/fixtures/golden/corpus.json): 20 docs/10 sources/52 chunks/34 claims/94 links.
- Benchmarks: `make evaluation` → reports/eval.{json,csv,html} + retrieval/contradiction benches.
- Fault injection: tests/integration/test_faults.py (fallbacks explicit, DLQ, no silent corruption).
- Security: tests/integration/test_security.py (SSRF, traversal, zip-bomb, malware sig, injection, tenant breakout, 429, idempotency).

---
<div align="center">

<img src="assets/logo.svg" width="64" alt="Veritas logo"/>

**Veritas** — *Never answer without evidence.*<br/>
Mohamed El Haddioui · [LinkedIn](https://www.linkedin.com/in/mohamed-el-haddioui-ba8ba8170/) · mohamedelhaddioui99@gmail.com · [Portfolio](https://mohamedelhaddioui.netlify.app/)

</div>
