# Specification: OGC LLM Router

A lightweight HTTP gateway for normalized text chat, sequential provider fallback, bounded retries, and structured latency/cost telemetry.

- `POST /v1/chat` accepts a normalized JSON payload.
- Select providers by configured priority or per-request fallback order; skip unconfigured entries.
- Retry HTTP 429/500/502/503/504 and HTTP transport errors, then move to the next eligible provider. Other errors skip further retries for that provider.
- Return the first successful response; report an error if no eligible provider succeeds.
- Log structured success telemetry without message contents or credentials.
- Cost estimates are model-specific and configurable; unknown rates are null.
- Optional shared bearer access key protects chat. Local Compose binds to loopback.

Out of scope today: streaming, durable telemetry, tenant isolation, advanced rate limiting, guaranteed provider availability, and automatic live pricing. See [API](API.md), [configuration](CONFIGURATION.md) and [security](../SECURITY.md).
