from dataclasses import dataclass

from django.utils import timezone

from core.cache import CacheManager
from core.repositories import BaseRepository
from core.services import BaseService
from lessons.services import LessonCatalogService, LessonProgressService
from nutrition.services import NutritionService
from training.services import TrainingPlanService
from workouts.services import WorkoutService

from .models import ContactMessage


class ContactRepository(BaseRepository[ContactMessage]):
    model = ContactMessage


class ContactService(BaseService):
    def __init__(self, repository: ContactRepository | None = None):
        self.repository = repository or ContactRepository()

    def submit(self, data: dict) -> ContactMessage:
        return self.repository.create(**data)


@dataclass
class DashboardStats:
    lessons_completed: int
    lessons_total: int
    favorites: int
    plans: int
    workouts: int
    next_workout: object
    nutrition: object

    @property
    def lesson_percent(self) -> int:
        return round(self.lessons_completed / self.lessons_total * 100) if self.lessons_total else 0

    @property
    def level(self) -> int:
        return 1 + self.lessons_completed // 3


class DashboardService(BaseService):
    """Composes the per-feature services into one cached snapshot for the home screen."""

    def __init__(self, cache: CacheManager | None = None):
        self.cache = cache or CacheManager("dashboard", timeout=120)
        self.catalog = LessonCatalogService()
        self.progress = LessonProgressService(catalog=self.catalog)
        self.plans = TrainingPlanService()
        self.workouts = WorkoutService()
        self.nutrition = NutritionService()

    def stats(self, user) -> DashboardStats:
        today = timezone.localdate()
        return self.cache.get_or_set(self.cache.user_key(user.pk, "stats", today), lambda: self._build(user, today))

    def _build(self, user, today) -> DashboardStats:
        summary = self.progress.summary(user)
        return DashboardStats(
            lessons_completed=summary.completed_count,
            lessons_total=self.catalog.total_exercises(),
            favorites=len(summary.favorite_ids),
            plans=self.plans.list_for(user).count(),
            workouts=self.workouts.list_for(user).count(),
            next_workout=self.workouts.next_workout(user),
            nutrition=self.nutrition.day_summary(user, today),
        )
