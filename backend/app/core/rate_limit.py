"""In-memory fixed-window rate limiter for expensive public endpoints.

The state is per-process (no Redis in MVP). For multi-worker deployments move
the bucket store to a shared backend; the dependency contract stays the same.
"""

from __future__ import annotations

import threading
import time
from collections import defaultdict, deque

from fastapi import Depends, Request

from app.core.config import settings
from app.core.exceptions import RateLimitError

_buckets: dict[tuple[str, str], deque[float]] = defaultdict(deque)
_lock = threading.Lock()


def reset_rate_limits() -> None:
    """Clear counters (used by tests and on settings changes)."""
    with _lock:
        _buckets.clear()


def _client_key(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def check_rate_limit(scope: str, key: str, limit: int, window_seconds: int) -> None:
    """Allow up to ``limit`` requests per ``window_seconds`` for one key."""
    if not settings.RATE_LIMIT_ENABLED or limit <= 0:
        return

    now = time.monotonic()
    bucket_key = (scope, key)
    with _lock:
        timestamps = _buckets[bucket_key]
        while timestamps and now - timestamps[0] >= window_seconds:
            timestamps.popleft()
        if len(timestamps) >= limit:
            raise RateLimitError("Too many requests. Please try again later.")
        timestamps.append(now)


def rate_limit(scope: str, limit_attr: str):
    """FastAPI dependency factory; ``limit_attr`` is a settings field name."""

    def dependency(request: Request) -> None:
        limit = int(getattr(settings, limit_attr))
        check_rate_limit(
            scope,
            _client_key(request),
            limit=limit,
            window_seconds=settings.RATE_LIMIT_WINDOW_SECONDS,
        )

    return dependency


rate_limit_login = Depends(rate_limit("login", "RATE_LIMIT_LOGIN"))
rate_limit_register = Depends(rate_limit("register", "RATE_LIMIT_REGISTER"))
rate_limit_recognize = Depends(rate_limit("recognize", "RATE_LIMIT_RECOGNIZE"))
rate_limit_password_reset = Depends(rate_limit("password-reset", "RATE_LIMIT_PASSWORD_RESET"))
