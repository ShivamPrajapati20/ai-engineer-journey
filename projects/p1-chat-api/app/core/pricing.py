"""Token prices and per-request cost. USD per million tokens, from the official Claude pricing page."""

PRICES: dict[str, tuple[float, float]] = {        # model -> (input, output) per MTok
    "claude-haiku-5-5": (0.10, 0.50),               # prompts up to 100K input tokens
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
}
HAIKU_LONG_PROMPT = (0.50, 2.50)                    # Haiku 5.5 when input > 100K tokens (whole request)


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    """Dollar cost of one request. Unknown models cost 0.0 (logged, never guessed)."""
    base = next((m for m in PRICES if model.startswith(m)), None)
    if base is None:
        return 0.0
    price_in, price_out = PRICES[base]
    if base == "claude-haiku-5-5" and input_tokens > 100_000:
        price_in, price_out = HAIKU_LONG_PROMPT
    return round((input_tokens * price_in + output_tokens * price_out) / 1_000_000, 8)
