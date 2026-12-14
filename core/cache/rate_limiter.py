"""Fixed-window rate limiter and login lockout tracker."""

import time
from dataclasses import dataclass

from django.conf import settings

from .counter_store import CounterStore, default_store


@dataclass(frozen=True)
class RateLimitResult:
    allowed: bool
    limit: int
    remaining: int
    retry_after: int


class RateLimiter:
    def __init__(self, store: CounterStore | None = None, clock=time.time):
        self.store = store or default_store()
        self.clock = clock

    def hit(self, identifier: str, limit: int, window: int) -> RateLimitResult:
        now = int(self.clock())
        bucket = now // window
        count = self.store.incr(f"rl:{identifier}:{bucket}", window)
        retry_after = window - (now % window)
        return RateLimitResult(allowed=count <= limit, limit=limit, remaining=max(limit - count, 0),
                               retry_after=retry_after)


class LoginAttemptTracker:
    """Locks an identifier (username + IP) after too many failed logins."""

    def __init__(self, store: CounterStore | None = None, max_attempts: int | None = None,
                 lockout_seconds: int | None = None):
        self.store = store or default_store()
        self.max_attempts = max_attempts or settings.LOGIN_MAX_ATTEMPTS
        self.lockout_seconds = lockout_seconds or settings.LOGIN_LOCKOUT_SECONDS

    def _key(self, identifier: str) -> str:
        return f"login-fail:{identifier.lower()}"

    def is_locked(self, identifier: str) -> bool:
        return self.store.get(self._key(identifier)) >= self.max_attempts

    def register_failure(self, identifier: str) -> int:
        return self.store.incr(self._key(identifier), self.lockout_seconds)

    def reset(self, identifier: str) -> None:
        self.store.delete(self._key(identifier))
