"""Redis-backed daily or monthly spending guard."""
import hashlib
import time

from fastapi import HTTPException
from redis.exceptions import RedisError

from app.config import settings
from app.redis_client import require_redis

PRICE_INPUT_PER_1K = 0.00015
PRICE_OUTPUT_PER_1K = 0.0006


def _budget_key(api_key: str) -> str:
    now = time.gmtime()
    period = "monthly" if settings.budget_period == "monthly" else "daily"
    period_id = time.strftime("%Y-%m" if period == "monthly" else "%Y-%m-%d", now)
    identity = hashlib.sha256(api_key.encode("utf-8")).hexdigest()
    return f"llm-cost:{period}:{period_id}:{identity}"


def check_budget(api_key: str = "default") -> None:
    """Reject the request before the LLM call when the configured budget is spent."""
    client = require_redis()
    try:
        spent = float(client.get(_budget_key(api_key)) or 0.0)
    except (RedisError, ValueError) as exc:
        raise HTTPException(status_code=503, detail="Cost guard store is unavailable") from exc
    if spent >= settings.daily_budget_usd:
        raise HTTPException(
            status_code=402,
            detail={"error": "Budget exceeded", "budget_usd": settings.daily_budget_usd},
        )


def record_cost(input_tokens: int, output_tokens: int, api_key: str = "default") -> float:
    """Add estimated token charges to Redis and return this request's cost."""
    input_tokens = max(0, int(input_tokens))
    output_tokens = max(0, int(output_tokens))
    cost = (input_tokens / 1000 * PRICE_INPUT_PER_1K) + (
        output_tokens / 1000 * PRICE_OUTPUT_PER_1K
    )
    client = require_redis()
    key = _budget_key(api_key)
    ttl = 35 * 24 * 60 * 60 if settings.budget_period == "monthly" else 2 * 24 * 60 * 60
    try:
        client.incrbyfloat(key, cost)
        client.expire(key, ttl)
    except RedisError as exc:
        raise HTTPException(status_code=503, detail="Cost guard store is unavailable") from exc
    return cost
