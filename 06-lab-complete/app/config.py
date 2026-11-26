"""Application settings loaded from the process environment."""
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    port: int = int(os.getenv("PORT", "8000"))
    environment: str = os.getenv("ENVIRONMENT", "development")
    agent_api_key: str = os.getenv("AGENT_API_KEY", "")
    redis_url: str = os.getenv("REDIS_URL", "")
    rate_limit_per_minute: int = int(os.getenv("RATE_LIMIT_PER_MINUTE", "10"))
    daily_budget_usd: float = float(os.getenv("DAILY_BUDGET_USD", os.getenv("MONTHLY_BUDGET_USD", "1.0")))
    budget_period: str = "monthly" if "MONTHLY_BUDGET_USD" in os.environ and "DAILY_BUDGET_USD" not in os.environ else "daily"


settings = Settings()
