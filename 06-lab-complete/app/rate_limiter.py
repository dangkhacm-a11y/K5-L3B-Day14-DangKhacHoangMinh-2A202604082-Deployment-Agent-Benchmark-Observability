"""Redis-backed sliding-window rate limiter shared by workers and instances."""
import hashlib
import time
import uuid

from fastapi import HTTPException
from redis.exceptions import RedisError

from app.config import settings
from app.redis_client import require_redis

_SLIDING_WINDOW = """
local key = KEYS[1]
local now = tonumber(ARGV[1])
local cutoff = now - tonumber(ARGV[2])
local limit = tonumber(ARGV[3])
local member = ARGV[4]
redis.call('ZREMRANGEBYSCORE', key, '-inf', cutoff)
local count = redis.call('ZCARD', key)
if count >= limit then
  local oldest = redis.call('ZRANGE', key, 0, 0, 'WITHSCORES')
  local retry = math.max(1, math.ceil(tonumber(oldest[2]) + tonumber(ARGV[2]) - now))
  redis.call('EXPIRE', key, tonumber(ARGV[2]) + 1)
  return {0, retry}
end
redis.call('ZADD', key, now, member)
redis.call('EXPIRE', key, tonumber(ARGV[2]) + 1)
return {1, 0}
"""


def check_rate_limit(key: str) -> None:
    """Allow at most configured requests per rolling 60-second window."""
    client = require_redis()
    key_id = hashlib.sha256(key.encode("utf-8")).hexdigest()
    now = time.time()
    try:
        allowed, retry_after = client.eval(
            _SLIDING_WINDOW,
            1,
            f"rate-limit:{key_id}",
            now,
            60,
            max(1, settings.rate_limit_per_minute),
            f"{now:.6f}:{uuid.uuid4().hex}",
        )
    except RedisError as exc:
        raise HTTPException(status_code=503, detail="Rate limit store is unavailable") from exc

    if int(allowed) == 0:
        retry_after = max(1, int(retry_after))
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded",
            headers={"Retry-After": str(retry_after)},
        )
