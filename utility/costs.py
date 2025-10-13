##NEEDS TO BE UPDATED FOR THE CURRENT PRICES-- NEED TO FIND A BETTER WAY TO DO IT

PRICING_PER_TOKEN = {
    "gpt-4o-mini": {"input": 0.15 / 1_000_000, "output": 0.60 / 1_000_000},
    "claude-3.5-sonnet": {"input": 3.0 / 1_000_000, "output": 15.0 / 1_000_000},
    "gemini-1.5-flash": {"input": 0.075 / 1_000_000, "output": 0.30 / 1_000_000},
    "deepseek-chat": {"input": 0.20 / 1_000_000, "output": 0.80 / 1_000_000},
}

def unit_prices(model: str) -> tuple[float, float]:
    p = PRICING_PER_TOKEN.get(model, {})
    return p.get("input", 0.0), p.get("output", 0.0)

def compute_cost(model: str, in_tokens: int, out_tokens: int) -> float:
    cin, cout = unit_prices(model)
    return in_tokens * cin + out_tokens * cout