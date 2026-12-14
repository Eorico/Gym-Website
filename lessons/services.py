from dataclasses import dataclass, field

from django.utils import timezone

from core.cache import CacheManager
from core.services import BaseService

from .repositories import CategoryRepository, ExerciseRepository, LessonProgressRepository

CATALOG_TTL = 60 * 60  # lesson content rarely changes


@dataclass
class CategoryProgress:
    category: object
    completed: int
    total: int

    @property
    def percent(self) -> int:
        return round(self.completed / self.total * 100) if self.total else 0


@dataclass
class ProgressSummary:
    completed_ids: set[int] = field(default_factory=set)
    favorite_ids: set[int] = field(default_factory=set)

    @property
    def completed_count(self) -> int:
        return len(self.completed_ids)


class LessonCatalogService(BaseService):
    """Read-only lesson catalogue, cached because every user reads the same data."""

    def __init__(self, categories: CategoryRepository | None = None, exercises: ExerciseRepository | None = None,
                 cache: CacheManager | None = None):
        self.categories = categories or CategoryRepository()
        self.exercises = exercises or ExerciseRepository()
        self.cache = cache or CacheManager("lessons", timeout=CATALOG_TTL)

    def all_categories(self) -> list:
        return self.cache.get_or_set(self.cache.key("catalog"), lambda: list(self.categories.with_exercises()))

    def get_category(self, slug: str):
        for category in self.all_categories():
            if category.slug == slug:
                return category
        return self.categories.get(slug=slug)  # raises NotFoundError

    def get_exercise(self, category_slug: str, exercise_slug: str):
        return self.exercises.get(category__slug=category_slug, slug=exercise_slug)

    def get_exercise_by_id(self, exercise_id):
        return self.exercises.get(pk=exercise_id)

    def total_exercises(self) -> int:
        return sum(len(category.exercises.all()) for category in self.all_categories())

    def clear(self) -> None:
        self.cache.delete(self.cache.key("catalog"))


class LessonProgressService(BaseService):
    """Each user's own journey through the free lessons."""

    def __init__(self, progress: LessonProgressRepository | None = None,
                 catalog: LessonCatalogService | None = None, cache: CacheManager | None = None):
        self.progress = progress or LessonProgressRepository()
        self.catalog = catalog or LessonCatalogService()
        self.cache = cache or CacheManager("lesson-progress")

    def summary(self, user) -> ProgressSummary:
        def build() -> ProgressSummary:
            rows = self.progress.for_user(user).values_list("exercise_id", "completed", "favorite")
            return ProgressSummary(completed_ids={pk for pk, done, _ in rows if done},
                                   favorite_ids={pk for pk, _, fav in rows if fav})
        return self.cache.get_or_set(self.cache.user_key(user.pk, "summary"), build)

    def by_category(self, user) -> list[CategoryProgress]:
        summary = self.summary(user)
        result = []
        for category in self.catalog.all_categories():
            ids = [exercise.pk for exercise in category.exercises.all()]
            result.append(CategoryProgress(category, len(summary.completed_ids.intersection(ids)), len(ids)))
        return result

    def favorites(self, user) -> list:
        favorite_ids = self.summary(user).favorite_ids
        return [exercise for category in self.catalog.all_categories()
                for exercise in category.exercises.all() if exercise.pk in favorite_ids]

    def toggle(self, user, exercise_id, flag: str) -> bool:
        if flag not in {"completed", "favorite"}:
            raise ValueError(flag)
        exercise = self.catalog.get_exercise_by_id(exercise_id)
        record = self.progress.get_or_create(user, exercise)
        new_value = not getattr(record, flag)
        changes = {flag: new_value}
        if flag == "completed":
            changes["completed_at"] = timezone.now() if new_value else None
        self.progress.update(record, **changes)
        self.cache.invalidate_user(user.pk)
        return new_value
