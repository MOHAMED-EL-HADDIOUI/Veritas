# Models
Abstraction: packages/ai (LLM/Embedding/Reranker/NLI protocols) + deterministic mock (default) + registry + YAML router.
```
VERITAS_AI_MODE=mock   # default: deterministic, no downloads
VERITAS_AI_MODE=remote # OpenAI/Anthropic/Google via env keys
```
Routing (packages/ai/model_config.yaml): extraction→small, verification→medium, synthesis/contradiction→large.
Health/pricing: GET /v1/system/models (no secrets). Usage/budgets: GET /v1/system/usage.
Local profile: `docker compose --profile ai-local up ollama` (llama3.1-8B ≈ 4.7GB pull, 8GB RAM min, CPU ~5 tok/s; GPU recommended, not required).

---
<div align="center">

<img src="assets/logo.svg" width="64" alt="Veritas logo"/>

**Veritas** — *Never answer without evidence.*<br/>
Mohamed El Haddioui · [LinkedIn](https://www.linkedin.com/in/mohamed-el-haddioui-ba8ba8170/) · mohamedelhaddioui99@gmail.com · [Portfolio](https://mohamedelhaddioui.netlify.app/)

</div>
