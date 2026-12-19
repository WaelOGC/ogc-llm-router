# Approximate USD per 1M tokens for basic observability logging.
# Update these rates as providers adjust their pricing.
TOKEN_RATES_PER_1M: dict[str, tuple[float, float]] = {
    "gemini": (0.15, 0.60),
    "anthropic": (0.80, 4.00),
    "deepseek": (0.27, 1.10),
    "qwen": (0.40, 1.20),
}


def estimate_cost_usd(provider: str, input_tokens: int, output_tokens: int) -> float:
    in_rate, out_rate = TOKEN_RATES_PER_1M.get(provider, (0.50, 1.50))
    cost = (input_tokens / 1_000_000) * in_rate + (output_tokens / 1_000_000) * out_rate
    return round(cost, 6)
