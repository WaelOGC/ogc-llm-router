<div align="center">
  <img src="assets/ogc-llm-router-banner.jpg" alt="OGC NewFinity Open Source — OGC LLM Router: One gateway. Multiple AI providers." width="100%">

  [![CI](https://github.com/WaelOGC/ogc-llm-router/actions/workflows/ci.yml/badge.svg)](https://github.com/WaelOGC/ogc-llm-router/actions/workflows/ci.yml)
  [![License: MIT](https://img.shields.io/badge/license-MIT-C9A24A)](LICENSE)
  [![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB)](https://www.python.org/)
  [![Releases](https://img.shields.io/github/v/release/WaelOGC/ogc-llm-router?color=C9A24A)](https://github.com/WaelOGC/ogc-llm-router/releases)

  **One HTTP gateway for Gemini, Claude, DeepSeek and Qwen.**

  [Quick start](#quick-start) · [API](docs/API.md) · [Configuration](docs/CONFIGURATION.md) · [Contribute](CONTRIBUTING.md) · [Professional services](#professional-services)
</div>

## Why OGC LLM Router?

A lightweight, self-hosted Python gateway for developers who want to reduce provider coupling without operating a complex platform.

- **Provider fallback:** attempt an ordered list of configured providers when a request fails.
- **Bounded retries:** retry transient HTTP and network errors, then move to the next provider.
- **Observability:** return request ID, selected provider, attempts, elapsed time and approximate token cost.
- **Self-hosting:** run with Docker Compose or Python / FastAPI.
- **Optional access key:** protect the chat endpoint with a shared bearer key.
- **MIT licensed:** use, modify and redistribute the code under the license.

### How it works

```mermaid
flowchart LR
    Client[Your application] --> Gateway[OGC LLM Router]
    Gateway --> Order[Ordered routing and retries]
    Order --> Gemini[Gemini]
    Order --> Claude[Anthropic Claude]
    Order --> DeepSeek[DeepSeek]
    Order --> Qwen[Qwen]
    Order --> Result[Response and telemetry]
    Result --> Client
```

Providers are attempted **sequentially**, not all at once. Unconfigured providers are skipped. The gateway returns the first successful result.

| Provider | Adapter | Model selection |
| --- | --- | --- |
| Google Gemini | Native Gemini API | `GEMINI_MODEL` |
| Anthropic Claude | Native Messages API | `ANTHROPIC_MODEL` |
| DeepSeek | OpenAI-compatible upstream API | `DEEPSEEK_MODEL` |
| Qwen | OpenAI-compatible upstream API | `QWEN_MODEL` |

The gateway itself exposes its own normalized `POST /v1/chat` interface; it is not a drop-in OpenAI API replacement.

## Quick start

Requirements: Docker with Compose and at least one supported provider API key.

```bash
git clone https://github.com/WaelOGC/ogc-llm-router.git
cd ogc-llm-router
cp .env.example .env
# Edit .env and add your own provider API key.
docker compose up --build
```

The default Compose binding is loopback-only at `http://127.0.0.1:8000`.

```bash
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/v1/chat \
  -H 'Content-Type: application/json' \
  -d '{"messages":[{"role":"user","content":"Hello from OGC Router!"}]}'
```

If `ROUTER_API_KEY` is set, also include `Authorization: Bearer YOUR_ROUTER_KEY` for chat requests. Provider calls may incur charges from your chosen providers.

Interactive API docs: [localhost:8000/docs](http://127.0.0.1:8000/docs).

### Example response

Illustrative JSON (not a benchmark or live provider response):

```json
{
  "request_id": "req_example",
  "provider": "gemini",
  "model": "gemini-2.5-flash",
  "content": "Hello from the router!",
  "usage": {
    "input_tokens": 12,
    "output_tokens": 8,
    "estimated_cost_usd": 0.000007
  },
  "routing": {
    "attempts": 1,
    "latency_ms": 240,
    "failed_providers": []
  }
}
```

Cost estimates use configurable, model-specific rates. Unknown models return `null` rather than a made-up estimate. Historical defaults are not live pricing; check your provider's actual invoice and rates.

## Documentation

| Guide | Purpose |
| --- | --- |
| [API reference](docs/API.md) | Request options, response fields and errors |
| [Configuration](docs/CONFIGURATION.md) | Credentials, routing, cost estimates and local deployment |
| [Specification](docs/SPEC.md) | Architecture and scope |
| [Changelog](CHANGELOG.md) | Released and upcoming changes |
| [Security policy](SECURITY.md) | Safe deployment and private reporting |
| [Contributing](CONTRIBUTING.md) | Reproducible issues, proposals and pull requests |

## Roadmap

Community proposals are welcome, but roadmap items are not delivery commitments.

- Streaming (SSE)
- Persistent usage metrics
- Per-route cost limits and circuit breakers
- Additional provider adapters and operational hardening

## Professional services

**The tool is open source. Professional engineering services are separate and optional.**

OGC NewFinity builds public developer tools as functional demonstrations of our engineering work. The MIT-licensed code remains available to everyone; there is no obligation to buy services.

| Community | Commercial engagement |
| --- | --- |
| Self-host and modify the code | Tailored integrations and custom features |
| File reproducible bugs or suggest improvements | Prioritized engineering and dedicated support |
| Contribute pull requests | Deployment, configuration and maintenance |
| Best-effort review when maintainer capacity permits | Agreed scope, pricing and delivery terms |

Public issue reports and feature requests are not automatic commitments to deliver free work. General improvements may be accepted into the open-source project at the maintainers' discretion. Paid work is scoped and quoted individually before it begins; no payment is implied by posting an issue.

**Need a tailored AI gateway, integration or implementation?** [Contact OGC NewFinity](https://ogcnewfinity.com/).

## License

[MIT](LICENSE). The license grants rights to the software; use of company logos or branding does not imply affiliation or endorsement.

<div align="center">
  <img src="assets/ogc-logo.webp" alt="OGC NewFinity logo" width="70">

  **Built & maintained by [OGC NewFinity](https://ogcnewfinity.com/)**

  Open-source developer tools · AI systems · custom technology services
</div>
