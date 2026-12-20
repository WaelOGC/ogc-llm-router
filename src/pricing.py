"""Model-specific, configurable USD estimates, not provider invoices."""

import json
import math
import os

# Historical MVP estimates, not verified live prices. Rates are USD per 1M tokens.
DEFAULT_MODEL_RATES = {
    "gemini/gemini-2.5-flash": (0.15, 0.60),
    "anthropic/claude-3-5-haiku-latest": (0.80, 4.00),
    "deepseek/deepseek-chat": (0.27, 1.10),
    "qwen/qwen-plus": (0.40, 1.20),
}


def load_model_rates(raw: str | None = None) -> dict[str, tuple[float, float]]:
    rates = DEFAULT_MODEL_RATES.copy()
    overrides = json.loads(raw if raw is not None else os.getenv("MODEL_RATES_JSON", "{}"))
    if not isinstance(overrides, dict):
        raise ValueError("MODEL_RATES_JSON must be an object")
    for key, pair in overrides.items():
        if not isinstance(key, str) or "/" not in key:
            raise ValueError("Model rate keys must use provider/model")
        if not isinstance(pair, list) or len(pair) != 2 or any(
            isinstance(n, bool) or not isinstance(n, (int, float)) or not math.isfinite(n) or n < 0
            for n in pair
        ):
            raise ValueError(f"Invalid rates for {key}")
        rates[key] = (float(pair[0]), float(pair[1]))
    return rates


def estimate_cost_usd(
    provider: str, model: str, input_tokens: int, output_tokens: int,
    rates: dict[str, tuple[float, float]] | None = None,
) -> float | None:
    table = load_model_rates() if rates is None else rates
    pair = table.get(f"{provider}/{model}")
    if pair is None:
        return None
    in_rate, out_rate = pair
    return round((input_tokens * in_rate + output_tokens * out_rate) / 1_000_000, 6)
