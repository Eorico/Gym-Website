"""Service layer: business rules live here, views stay thin.

``OwnedCrudService`` gives every per-user feature (training plans, workouts,
meals) the same create/read/update/delete behaviour, with ownership checks and
cache invalidation, so feature services only add what is specific to them.
"""

import logging
from typing import Any, Generic, TypeVar

from django.db import models
from django.db.models import QuerySet

from core.cache import CacheManager
from core.repositories import OwnedRepository

ModelT = TypeVar("ModelT", bound=models.Model)


class BaseService:
    logger = logging.getLogger("gym")


class OwnedCrudService(BaseService, Generic[ModelT]):
    repository_class: type[OwnedRepository]

    def __init__(self, repository: OwnedRepository | None = None, cache: CacheManager | None = None):
        self.repository = repository or self.repository_class()
        self.cache = cache or CacheManager(namespace=self.__class__.__name__.lower())

    def list_for(self, user) -> QuerySet[ModelT]:
        return self.repository.for_user(user)

    def get_for(self, user, pk: Any) -> ModelT:
        return self.repository.get_for_user(user, pk)

    def create_for(self, user, data: dict[str, Any]) -> ModelT:
        instance = self.repository.create_for_user(user, **data)
        self._after_write(user)
        return instance

    def update_for(self, user, pk: Any, data: dict[str, Any]) -> ModelT:
        instance = self.get_for(user, pk)
        instance = self.repository.update(instance, **data)
        self._after_write(user)
        return instance

    def delete_for(self, user, pk: Any) -> None:
        instance = self.get_for(user, pk)
        self.repository.delete(instance)
        self._after_write(user)

    def _after_write(self, user) -> None:
        self.cache.invalidate_user(user.pk)
