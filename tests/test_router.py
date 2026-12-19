from src.pricing import estimate_cost_usd


def test_estimate_cost_usd():
    cost = estimate_cost_usd("gemini", 1000, 1000)
    assert cost > 0
