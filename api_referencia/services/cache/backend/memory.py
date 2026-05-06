from datetime import datetime, time, timedelta
from typing import Any


def _get_next_reset_time(reset_time: time) -> datetime:
    now = datetime.now()
    reset_dt = datetime.combine(now.date(), reset_time)
    if now > reset_dt:
        reset_dt += timedelta(days=1)
    return reset_dt


class InMemoryCacheBackend:
    """Backend local para desenvolvimento e testes."""

    def __init__(self):
        self._store: dict[str, dict] = {}

    async def get(self, key: str) -> Any | None:
        entry = self._store.get(key)
        if entry is None:
            return None
        expire_at = entry.get("expire_at")
        if expire_at and datetime.now() >= expire_at:
            del self._store[key]
            return None
        return entry["data"]

    async def set(
        self,
        key: str,
        value: Any,
        ttl_seconds: int | None = None,
        reset_at: time | None = None,
    ) -> None:
        expire_at = None
        if reset_at:
            expire_at = _get_next_reset_time(reset_at)
        elif ttl_seconds is not None:
            expire_at = datetime.now() + timedelta(seconds=ttl_seconds)
        self._store[key] = {"data": value, "expire_at": expire_at}
