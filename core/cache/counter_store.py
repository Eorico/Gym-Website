"""Expiring counters used by the rate limiter and the login lockout.

``CounterStore`` is the abstraction; two implementations:

* ``MongoCounterStore`` (default): one shared, atomic counter per key in a
  MongoDB collection with a TTL index, so limits hold across every gunicorn
  worker and server instance.
* ``CacheCounterStore``: Django's cache backend (handy for unit tests).
"""

import datetime as dt
from abc import ABC, abstractmethod

from django.conf import settings
from django.core.cache import BaseCache, cache as default_cache
from django.utils.module_loading import import_string


class CounterStore(ABC):
    @abstractmethod
    def incr(self, key: str, ttl: int) -> int:
        """Add one to ``key`` (creating it with a lifetime of ``ttl`` seconds) and return the new value."""

    @abstractmethod
    def get(self, key: str) -> int: ...

    @abstractmethod
    def delete(self, key: str) -> None: ...

    @abstractmethod
    def clear(self) -> None: ...


class CacheCounterStore(CounterStore):
    def __init__(self, backend: BaseCache | None = None):
        self.backend = backend or default_cache

    def incr(self, key: str, ttl: int) -> int:
        if self.backend.add(key, 1, ttl):
            return 1
        try:
            return self.backend.incr(key)
        except ValueError:  # expired between add() and incr()
            self.backend.set(key, 1, ttl)
            return 1

    def get(self, key: str) -> int:
        return self.backend.get(key, 0)

    def delete(self, key: str) -> None:
        self.backend.delete(key)

    def clear(self) -> None:
        self.backend.clear()


class MongoCounterStore(CounterStore):
    COLLECTION = "rate_limit_counters"
    _index_ready = False

    def _collection(self):
        from django.db import connection

        connection.ensure_connection()
        collection = connection.database[self.COLLECTION]
        if not MongoCounterStore._index_ready:
            collection.create_index("expires_at", expireAfterSeconds=0)  # MongoDB TTL cleanup
            MongoCounterStore._index_ready = True
        return collection

    @staticmethod
    def _now() -> dt.datetime:
        return dt.datetime.now(dt.timezone.utc)

    def incr(self, key: str, ttl: int) -> int:
        from pymongo import ReturnDocument

        now = self._now()
        collection = self._collection()
        # A lingering expired document (TTL sweeps run once a minute) restarts at 1.
        collection.delete_one({"_id": key, "expires_at": {"$lte": now}})
        document = collection.find_one_and_update(
            {"_id": key},
            {"$inc": {"count": 1}, "$setOnInsert": {"expires_at": now + dt.timedelta(seconds=ttl)}},
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )
        return document["count"]

    def get(self, key: str) -> int:
        document = self._collection().find_one({"_id": key, "expires_at": {"$gt": self._now()}})
        return document["count"] if document else 0

    def delete(self, key: str) -> None:
        self._collection().delete_one({"_id": key})

    def clear(self) -> None:
        self._collection().delete_many({})


def default_store() -> CounterStore:
    return import_string(settings.RATE_LIMIT_STORE)()
