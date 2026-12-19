# OGC LLM Router

A lightweight, self-hosted **multi-provider LLM router** with automatic fallback, retries, and latency/cost logging. Built as a clean starter template you can run in under 2 minutes and extend for production AI apps.

## Why use this?
- **Zero lock-in:** Switch or combine Gemini, Anthropic Claude, DeepSeek, and Qwen behind one API.
- **Automatic fallback:** Transient `429` or `5xx` errors automatically fall back to the next configured provider.
- **Observability built-in:** Every response includes `attempts`, `latency_ms`, and `estimated_cost_usd`.
- **Hackable by design:** Minimal Python (`FastAPI`) codebase with a clean provider interface.

## Quick Start (Docker)
```bash
git clone [https://github.com/WaelOGC/ogc-llm-router.git](https://github.com/WaelOGC/ogc-llm-router.git)
cd ogc-llm-router
cp .env.example .env
# Add at least one provider API key in .env
docker compose up --build
```

## Test it
```bash
curl -X POST http://localhost:8000/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"Hello from OGC Router!"}]}'
```

## Roadmap
- [ ] Streaming (SSE) support
- [ ] Redis / SQLite usage metrics export
- [ ] Per-route cost caps & circuit breaker

## License
MIT

---
Built & maintained by **OGC NewFinity** — custom AI systems, full-stack platforms, and developer tooling.
Need a custom enterprise AI gateway or managed hosting? Visit [ogcnewfinity.com](https://ogcnewfinity.com).
