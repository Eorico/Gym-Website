"""Repository layer: the only place that talks to the ORM.

Services depend on repositories instead of on models directly, so data access
can be swapped or faked in tests (Dependency Inversion).
"""

from typing import Any, Generic, Iterable, TypeVar

from bson.errors import InvalidId
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import QuerySet

from core.exceptions import NotFoundError

ModelT = TypeVar("ModelT", bound=models.Model)


class BaseRepository(Generic[ModelT]):
    model: type[ModelT]
    default_ordering: Iterable[str] = ()

    def get_queryset(self) -> QuerySet[ModelT]:
        queryset = self.model._default_manager.all()
        return queryset.order_by(*self.default_ordering) if self.default_ordering else queryset

    def all(self) -> QuerySet[ModelT]:
        return self.get_queryset()

    def filter(self, **lookups: Any) -> QuerySet[ModelT]:
        return self.get_queryset().filter(**lookups)

    def get(self, **lookups: Any) -> ModelT:
        try:
            return self.get_queryset().get(**lookups)
        except (self.model.DoesNotExist, ValidationError, InvalidId, ValueError, TypeError) as exc:
            raise NotFoundError(f"{self.model._meta.verbose_name.capitalize()} not found.") from exc

    def first(self, **lookups: Any) -> ModelT | None:
        return self.get_queryset().filter(**lookups).first()

    def exists(self, **lookups: Any) -> bool:
        return self.get_queryset().filter(**lookups).exists()

    def create(self, **data: Any) -> ModelT:
        instance = self.model(**data)
        instance.full_clean()
        instance.save()
        return instance

    def update(self, instance: ModelT, **data: Any) -> ModelT:
        for field, value in data.items():
            setattr(instance, field, value)
        instance.full_clean()
        instance.save()
        return instance

    def delete(self, instance: ModelT) -> None:
        instance.delete()


class OwnedRepository(BaseRepository[ModelT]):
    """Every read is scoped to an owner, which prevents IDOR by construction."""

    owner_field = "user"

    def for_user(self, user) -> QuerySet[ModelT]:
        return self.get_queryset().filter(**{self.owner_field: user})

    def get_for_user(self, user, pk: Any) -> ModelT:
        try:
            return self.for_user(user).get(pk=pk)
        except (self.model.DoesNotExist, ValidationError, InvalidId, ValueError, TypeError) as exc:
            raise NotFoundError(f"{self.model._meta.verbose_name.capitalize()} not found.") from exc

    def create_for_user(self, user, **data: Any) -> ModelT:
        return self.create(**{self.owner_field: user}, **data)
