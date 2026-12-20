# HTTP API

Base URL for the default local Compose deployment: `http://127.0.0.1:8000`.

## GET /health

Returns process status and the configured provider names. This is a local readiness hint, not a live check of provider availability.

## POST /v1/chat

Send JSON containing:

| Field | Type | Default / notes |
| --- | --- | --- |
| messages | array of objects | Required; each object has string `role` and `content` |
| fallback_order | array of strings or null | Uses configured priority if absent or empty |
| max_tokens | integer | 512; range 1–8192 |
| temperature | number | 0.2; range 0–2 |

Provider adapters translate the message format; supported roles and generation options can vary by upstream service. This is not an OpenAI-compatible public endpoint.

If configured, use `Authorization: Bearer YOUR_ROUTER_KEY`. Never send the upstream provider key to this endpoint.

The response contains `request_id`, `provider`, `model`, `content`, `usage` (input/output token counts and nullable estimated USD cost), and `routing` (attempt count, overall latency and failed attempts). Latency is elapsed gateway processing time, not just successful upstream response time. Cost covers the successful returned response only; it is not a full accounting of failed/retried calls, caching, or provider billing.

| Status | Meaning |
| --- | --- |
| 200 | Successful provider response |
| 401 | Missing or invalid router access key when configured |
| 422 | Invalid input |
| 503 | No configured provider |
| 502 | All attempted providers failed or no eligible provider in the requested order |

See the live FastAPI OpenAPI schema at `/docs` and `/openapi.json`.

