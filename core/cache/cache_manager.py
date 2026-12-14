"""Namespaced cache wrapper with cheap per-user invalidation.

User-scoped keys embed a version number. Bumping the version makes every old
key for that user unreachable at once, without needing to know the keys.
"""

from typing import Any, Callable, TypeVar

from django.core.cache import BaseCache, cache as default_cache

T = TypeVar("T")


class CacheManager:
    VERSION_TIMEOUT = None  # version counters never expire

    def __init__(self, namespace: str, backend: BaseCache | None = None, timeout: int = 300):
        self.namespace = namespace
        self.backend = backend or default_cache
        self.timeout = timeout

    # Keys -------------------------------------------------------------- #
    def key(self, *parts: Any) -> str:
        return ":".join(["gp", self.namespace, *map(str, parts)])

    def _user_version_key(self, user_id: int) -> str:
        return f"gp:user-version:{user_id}"

    def user_version(self, user_id: int) -> int:
        version = self.backend.get(self._user_version_key(user_id))
        if version is None:
            version = 1
            self.backend.set(self._user_version_key(user_id), version, self.VERSION_TIMEOUT)
        return version

    def user_key(self, user_id: int, *parts: Any) -> str:
        return self.key("u", user_id, f"v{self.user_version(user_id)}", *parts)

    # Operations -------------------------------------------------------- #
    def get(self, key: str, default: Any = None) -> Any:
        return self.backend.get(key, default)

    def set(self, key: str, value: Any, timeout: int | None = None) -> None:
        self.backend.set(key, value, self.timeout if timeout is None else timeout)

    def delete(self, key: str) -> None:
        self.backend.delete(key)

    def get_or_set(self, key: str, factory: Callable[[], T], timeout: int | None = None) -> T:
        sentinel = object()
        value = self.backend.get(key, sentinel)
        if value is sentinel:
            value = factory()
            self.set(key, value, timeout)
        return value

    def invalidate_user(self, user_id: int) -> None:
        """Invalidate every user-scoped key across all namespaces for this user."""
        key = self._user_version_key(user_id)
        try:
            self.backend.incr(key)
        except ValueError:
            self.backend.set(key, 2, self.VERSION_TIMEOUT)
