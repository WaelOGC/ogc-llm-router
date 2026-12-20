import os
import unittest
from unittest.mock import AsyncMock, patch

import httpx
from fastapi.testclient import TestClient

from src.config import get_settings
from src.pricing import estimate_cost_usd, load_model_rates
from src.providers.base import ProviderResponse
from src.router import AllProvidersFailedError, LLMRouter
from src import main


def provider(*responses, configured=True):
    p = AsyncMock()
    p.is_configured = lambda: configured
    p.chat.side_effect = responses
    return p


def http_error(status):
    request = httpx.Request("POST", "https://example.invalid")
    return httpx.HTTPStatusError("test", request=request,
                                 response=httpx.Response(status, request=request))


def response(name="gemini", model="gemini-2.5-flash"):
    return ProviderResponse(name, model, "hello", 100, 50)


class PricingTests(unittest.TestCase):
    def test_exact_model_rates(self):
        self.assertEqual(estimate_cost_usd("gemini", "gemini-2.5-flash", 1000, 1000,
                                          load_model_rates("{}")), 0.00075)

    def test_unknown_model(self):
        self.assertIsNone(estimate_cost_usd("gemini", "unknown", 1000, 1000,
                                           load_model_rates("{}")))

    def test_override(self):
        rates = load_model_rates('{"gemini/custom":[1,2]}')
        self.assertEqual(estimate_cost_usd("gemini", "custom", 1000, 1000, rates), 0.003)

    def test_invalid_rates(self):
        for raw in ('[]', '{"gemini/custom":[-1,2]}', '{"gemini/custom":[1,NaN]}'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                load_model_rates(raw)


class RoutingTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        with patch.dict(os.environ, {"MODEL_RATES_JSON": "{}"}):
            self.router = LLMRouter(get_settings())
        self.router.settings.provider_priority = ["gemini", "anthropic"]
        self.router.settings.max_retries_per_provider = 1

    async def test_transient_retry(self):
        p = provider(http_error(429), response())
        self.router.providers = {"gemini": p}
        result = await self.router.route([])
        self.assertEqual(result["routing"]["attempts"], 2)
        self.assertEqual(p.chat.await_count, 2)

    async def test_fallback_after_retries(self):
        p = provider(http_error(503), http_error(503))
        q = provider(response("anthropic", "claude-3-5-haiku-latest"))
        self.router.providers = {"gemini": p, "anthropic": q}
        result = await self.router.route([])
        self.assertEqual(result["provider"], "anthropic")
        self.assertEqual(result["routing"]["attempts"], 3)
        self.assertEqual(len(result["routing"]["failed_providers"]), 2)

    async def test_nontransient_not_retried(self):
        p = provider(http_error(401))
        q = provider(response("anthropic", "claude-3-5-haiku-latest"))
        self.router.providers = {"gemini": p, "anthropic": q}
        await self.router.route([])
        self.assertEqual(p.chat.await_count, 1)

    async def test_timeout_retry(self):
        p = provider(httpx.ReadTimeout("test"), response())
        self.router.providers = {"gemini": p}
        self.assertEqual((await self.router.route([]))["routing"]["attempts"], 2)

    async def test_skip_unconfigured_and_order(self):
        p = provider(configured=False)
        q = provider(response("anthropic", "claude-3-5-haiku-latest"))
        self.router.providers = {"gemini": p, "anthropic": q}
        result = await self.router.route([], fallback_order=["unknown", "gemini", "anthropic"])
        self.assertEqual(result["routing"]["attempts"], 1)
        p.chat.assert_not_awaited()

    async def test_all_fail(self):
        self.router.providers = {"gemini": provider(http_error(500), http_error(500))}
        with self.assertRaises(AllProvidersFailedError) as ctx:
            await self.router.route([])
        self.assertEqual(len(ctx.exception.summary), 2)


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(main.app)
        self.payload = {"messages": [{"role": "user", "content": "hello"}]}

    def test_auth_required_when_configured(self):
        with patch.object(main.settings, "router_api_key", "test-secret"):
            for headers in ({}, {"Authorization": "Bearer invalid"}):
                result = self.client.post("/v1/chat", json=self.payload, headers=headers)
                self.assertEqual(result.status_code, 401)

    def test_authorized_and_local_mode(self):
        for key in ("test-secret", ""):
            with patch.object(main.settings, "router_api_key", key), \
                 patch.object(main.router, "active_providers", return_value=["gemini"]), \
                 patch.object(main.router, "route", new=AsyncMock(return_value={"content": "ok"})):
                headers = {"Authorization": "Bearer " + key} if key else {}
                self.assertEqual(self.client.post("/v1/chat", json=self.payload, headers=headers).status_code, 200)

    def test_no_providers(self):
        with patch.object(main.settings, "router_api_key", ""), \
             patch.object(main.router, "active_providers", return_value=[]):
            self.assertEqual(self.client.post("/v1/chat", json=self.payload).status_code, 503)

    def test_health(self):
        self.assertEqual(self.client.get("/health").status_code, 200)
