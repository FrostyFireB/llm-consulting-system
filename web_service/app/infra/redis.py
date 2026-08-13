from redis.asyncio import Redis

from app.core.config import settings


def get_redis() -> Redis:
    return Redis.from_url(
        settings.redis_url,
        encoding="utf-8",
        decode_responses=True,
    )


def token_key(client_id: str) -> str:
    return f"client:{client_id}:jwt"