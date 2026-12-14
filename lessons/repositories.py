from django.db.models import Prefetch

from core.repositories import BaseRepository, OwnedRepository

from .models import Category, Exercise, LessonProgress


class CategoryRepository(BaseRepository[Category]):
    model = Category
    default_ordering = ("order", "name")

    def with_exercises(self):
        return self.get_queryset().prefetch_related(
            Prefetch("exercises", queryset=Exercise.objects.order_by("order"))
        )


class ExerciseRepository(BaseRepository[Exercise]):
    model = Exercise

    def get_queryset(self):
        return super().get_queryset().select_related("category")


class LessonProgressRepository(OwnedRepository[LessonProgress]):
    model = LessonProgress

    def get_or_create(self, user, exercise) -> LessonProgress:
        progress, _ = self.model.objects.get_or_create(user=user, exercise=exercise)
        return progress
