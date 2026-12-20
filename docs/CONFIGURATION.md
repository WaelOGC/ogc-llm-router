# Configuration & deployment

Copy `.env.example` to `.env`. Do not commit credentials. The router uses the environment and local dotenv file.

| Variable | Purpose |
| --- | --- |
| PROVIDER_PRIORITY | Comma-separated provider order |
| REQUEST_TIMEOUT_MS | Timeout setting passed to the HTTP client for each attempt |
| MAX_RETRIES_PER_PROVIDER | Additional attempts per provider |
| GEMINI_API_KEY / GEMINI_MODEL | Google credentials and model |
| ANTHROPIC_API_KEY / ANTHROPIC_MODEL | Anthropic credentials and model |
| DEEPSEEK_API_KEY / DEEPSEEK_BASE_URL / DEEPSEEK_MODEL | DeepSeek configuration |
| QWEN_API_KEY / QWEN_BASE_URL / QWEN_MODEL | Qwen configuration |
| ROUTER_API_KEY | Optional bearer access key; empty only for trusted local development |
| MODEL_RATES_JSON | Optional JSON mapping of `provider/model` to [input, output] USD per million tokens |

Use a supported current model identifier and verify its upstream availability yourself. Historical defaults may change or be deprecated upstream.

Example model rate override (illustrative, not a price quote):
```dotenv
MODEL_RATES_JSON='{"gemini/my-model":[0.10,0.50]}'
```

Exact model IDs are matched. Unknown rates produce a null estimate. The four bundled historical model rates are illustrative and must be checked against current provider billing. Update overrides for real deployments. Estimates exclude charges for failed requests and may differ from invoices.

## Local Python

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn src.main:app --host 127.0.0.1 --port 8000
```

## Remote deployment

Default Compose binds only to localhost. For remote use, configure a strong random `ROUTER_API_KEY`, a TLS reverse proxy, firewall/network restrictions, rate limits and resource budgets. Protect the health/docs endpoints if necessary. A shared key is not a multi-tenant identity system. Never expose an unauthenticated gateway to the internet; downstream requests spend your provider credits. Provide operational monitoring and secret rotation before production use.

Requests and text are sent to the selected external LLM provider; fallback may send the same input to multiple providers. Review their data policies and do not send confidential data without authorization.

