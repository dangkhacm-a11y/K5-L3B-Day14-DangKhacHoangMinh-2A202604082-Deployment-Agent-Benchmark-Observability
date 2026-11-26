"""Lazy Redis client: importing the app never requires Redis to be online."""
import redis

from app.config import settings

r = (
    redis.Redis.from_url(
        settings.redis_url,
        decode_responses=True,
        socket_connect_timeout=1.0,
        socket_timeout=1.0,
        health_check_interval=30,
    )
    if settings.redis_url
    else None
)


def redis_healthy() -> bool:
    if r is None:
        return False
    try:
        return bool(r.ping())
    except redis.RedisError:
        return False


def require_redis():
    """Return the client or raise a service-unavailable error when Redis is down."""
    from fastapi import HTTPException

    if r is None:
        raise HTTPException(status_code=503, detail="Redis is not configured")
    try:
        r.ping()
    except redis.RedisError as exc:
        raise HTTPException(status_code=503, detail="Redis is unavailable") from exc
    return r
