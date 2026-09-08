# Development
- Python 3.12, `pip install -r apps/api/requirements.txt`, `make dev` (:8000), web: `cd apps/web && npm i && npm run dev`.
- Default AI mode is mock/deterministic (`VERITAS_AI_MODE=mock`): no downloads. Remote models need keys (never commit).
- `docker compose --profile ai-local up ollama` for local models (8B needs ~8GB RAM, CPU slow; 70B needs ~40GB VRAM — not assumed).
- Conventions: strict typing, DI, small modules, TDD; ruff+mypy+pytest green; coverage: verification/reasoning/confidence 100%.

---
<div align="center">

<img src="assets/logo.svg" width="64" alt="Veritas logo"/>

**Veritas** — *Never answer without evidence.*<br/>
Mohamed El Haddioui · [LinkedIn](https://www.linkedin.com/in/mohamed-el-haddioui-ba8ba8170/) · mohamedelhaddioui99@gmail.com · [Portfolio](https://mohamedelhaddioui.netlify.app/)

</div>
