from django.db.models import Max

from core.repositories import OwnedRepository

from .models import Workout, WorkoutExercise


class WorkoutRepository(OwnedRepository[Workout]):
    model = Workout

    def get_queryset(self):
        return super().get_queryset().prefetch_related("items")

    def upcoming(self, user, today):
        return self.for_user(user).filter(scheduled_for__gte=today).order_by("scheduled_for")


class WorkoutExerciseRepository(OwnedRepository[WorkoutExercise]):
    model = WorkoutExercise
    owner_field = "workout__user"

    def next_position(self, workout) -> int:
        current = self.filter(workout=workout).aggregate(top=Max("position"))["top"]
        return 0 if current is None else current + 1
