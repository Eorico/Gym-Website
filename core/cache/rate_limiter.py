"""Fixed-window rate limiter and login lockout tracker backed by the cache."""

import time
from dataclasses import dataclass

from django.conf import settings
from django.core.cache import BaseCache, cache as default_cache


@dataclass(frozen=True)
class RateLimitResult:
    allowed: bool
    remaining: int
    retry_after: int


class RateLimiter:
    def __init__(self, backend: BaseCache | None = None, clock=time.time):
        self.backend = backend or default_cache
        self.clock = clock

    def hit(self, identifier: str, limit: int, window: int) -> RateLimitResult:
        now = int(self.clock())
        bucket = now // window
        key = f"gp:rl:{identifier}:{bucket}"
        if self.backend.add(key, 1, window):
            count = 1
        else:
            try:
                count = self.backend.incr(key)
            except ValueError:  # key expired between add() and incr()
                self.backend.set(key, 1, window)
                count = 1
        retry_after = window - (now % window)
        return RateLimitResult(allowed=count <= limit, remaining=max(limit - count, 0), retry_after=retry_after)


class LoginAttemptTracker:
    """Locks an identifier (username + IP) after too many failed logins."""

    def __init__(self, backend: BaseCache | None = None, max_attempts: int | None = None,
                 lockout_seconds: int | None = None):
        self.backend = backend or default_cache
        self.max_attempts = max_attempts or settings.LOGIN_MAX_ATTEMPTS
        self.lockout_seconds = lockout_seconds or settings.LOGIN_LOCKOUT_SECONDS

    def _key(self, identifier: str) -> str:
        return f"gp:login-fail:{identifier.lower()}"

    def is_locked(self, identifier: str) -> bool:
        return self.backend.get(self._key(identifier), 0) >= self.max_attempts

    def register_failure(self, identifier: str) -> int:
        key = self._key(identifier)
        if self.backend.add(key, 1, self.lockout_seconds):
            return 1
        try:
            return self.backend.incr(key)
        except ValueError:
            self.backend.set(key, 1, self.lockout_seconds)
            return 1

    def reset(self, identifier: str) -> None:
        self.backend.delete(self._key(identifier))
