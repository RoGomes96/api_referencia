from datetime import datetime, time
from typing import Any

import orjson
from redis.asyncio import Redis


def _seconds_until_reset(reset_time: time) -> int:
    now = datetime.now()
    reset_dt = datetime.combine(now.date(), reset_time)
    if now > reset_dt:
        from datetime import timedelta

        reset_dt += timedelta(days=1)
    return int((reset_dt - now).total_seconds())


class RedisCacheBackend:
    """Backend distribuído para produção (Redis / Dragonfly)."""

    def __init__(
        self,
        host: str,
        port: int,
        db: int,
        max_connections: int = 50,
        socket_timeout: float = 2.0,
        socket_connect_timeout: float = 1.0,
        health_check_interval: int = 30,
    ):
        self._client = Redis(
            host=host,
            port=port,
            db=db,
            max_connections=max_connections,
            socket_timeout=socket_timeout,
            socket_connect_timeout=socket_connect_timeout,
            health_check_interval=30,
            decode_responses=False,
        )

    async def get(self, key: str) -> Any | None:
        raw = await self._client.get(key)
        if raw is None:
            return None
        return orjson.loads(raw)

    async def set(
        self,
        key: str,
        value: Any,
        ttl_seconds: int | None = None,
        reset_at: time | None = None,
    ) -> None:
        payload = orjson.dumps(value)
        if reset_at:
            ttl = _seconds_until_reset(reset_at)
            await self._client.setex(key, ttl, payload)
        elif ttl_seconds is not None:
            await self._client.setex(key, ttl_seconds, payload)
        else:
            await self._client.set(key, payload)

    async def close(self) -> None:
        await self._client.close()
