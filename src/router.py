import json
import logging
import time
import uuid
import httpx

from src.config import Settings
from src.pricing import estimate_cost_usd, load_model_rates
from src.providers.base import BaseProvider
from src.providers.gemini import GeminiProvider
from src.providers.anthropic import AnthropicProvider
from src.providers.compatible import OpenAICompatibleProvider

logger = logging.getLogger("ogc_llm_router")
logging.basicConfig(level=logging.INFO, format="%(message)s")

TRANSIENT_STATUS_CODES = {429, 500, 502, 503, 504}


class AllProvidersFailedError(Exception):
    def __init__(self, summary: list[dict]):
        super().__init__("All configured LLM providers failed.")
        self.summary = summary


class LLMRouter:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.model_rates = load_model_rates()
        self.providers: dict[str, BaseProvider] = {
            "gemini": GeminiProvider(settings.gemini_api_key, settings.gemini_model),
            "anthropic": AnthropicProvider(settings.anthropic_api_key, settings.anthropic_model),
            "deepseek": OpenAICompatibleProvider(
                "deepseek", settings.deepseek_api_key, settings.deepseek_base_url, settings.deepseek_model
            ),
            "qwen": OpenAICompatibleProvider(
                "qwen", settings.qwen_api_key, settings.qwen_base_url, settings.qwen_model
            ),
        }

    def active_providers(self) -> list[str]:
        return [name for name, p in self.providers.items() if p.is_configured()]

    async def route(
        self,
        messages: list[dict[str, str]],
        fallback_order: list[str] | None = None,
        max_tokens: int = 512,
        temperature: float = 0.2,
    ) -> dict:
        request_id = f"req_{uuid.uuid4().hex[:8]}"
        start_time = time.perf_counter()
        timeout_seconds = self.settings.request_timeout_ms / 1000.0
        order = fallback_order if fallback_order else self.settings.provider_priority

        attempts = 0
        failed_providers: list[dict] = []

        for provider_name in order:
            key = provider_name.strip().lower()
            provider = self.providers.get(key)
            if not provider or not provider.is_configured():
                continue

            for attempt_idx in range(self.settings.max_retries_per_provider + 1):
                attempts += 1
                try:
                    result = await provider.chat(
                        messages=messages,
                        max_tokens=max_tokens,
                        temperature=temperature,
                        timeout_seconds=timeout_seconds,
                    )
                    latency_ms = int((time.perf_counter() - start_time) * 1000)
                    cost_usd = estimate_cost_usd(result.provider, result.model, result.input_tokens, result.output_tokens, self.model_rates)

                    log_entry = {
                        "request_id": request_id,
                        "provider_used": result.provider,
                        "model": result.model,
                        "latency_ms": latency_ms,
                        "attempts": attempts,
                        "estimated_cost_usd": cost_usd,
                    }
                    logger.info(json.dumps(log_entry))

                    return {
                        "request_id": request_id,
                        "provider": result.provider,
                        "model": result.model,
                        "content": result.content,
                        "usage": {
                            "input_tokens": result.input_tokens,
                            "output_tokens": result.output_tokens,
                            "estimated_cost_usd": cost_usd,
                        },
                        "routing": {
                            "attempts": attempts,
                            "latency_ms": latency_ms,
                            "failed_providers": failed_providers,
                        },
                    }
                except httpx.HTTPStatusError as exc:
                    status = exc.response.status_code
                    failed_providers.append({"provider": key, "reason": f"HTTP {status}"})
                    if status not in TRANSIENT_STATUS_CODES:
                        break
                except httpx.RequestError as exc:
                    failed_providers.append({"provider": key, "reason": type(exc).__name__})
                except Exception as exc:
                    failed_providers.append({"provider": key, "reason": type(exc).__name__})
                    break

        raise AllProvidersFailedError(failed_providers)
