from typing import Any

from django.utils import timezone

from core.services import OwnedCrudService

from .models import Workout
from .repositories import WorkoutExerciseRepository, WorkoutRepository

QUICK_LIST_NAME = "My Lesson Picks"


class WorkoutService(OwnedCrudService[Workout]):
    repository_class = WorkoutRepository

    def __init__(self, *args, items: WorkoutExerciseRepository | None = None, **kwargs):
        super().__init__(*args, **kwargs)
        self.items = items or WorkoutExerciseRepository()

    def next_workout(self, user):
        return self.repository.upcoming(user, timezone.localdate()).first()

    def add_item(self, user, workout_id: Any, data: dict[str, Any]):
        workout = self.get_for(user, workout_id)
        item = self.items.create(workout=workout, position=self.items.next_position(workout), **data)
        self._after_write(user)
        return item

    def add_from_lesson(self, user, exercise, workout_id: Any = None):
        """Copy a free-lesson exercise into one of the user's lists (or a quick list)."""
        if workout_id:
            workout = self.get_for(user, workout_id)
        else:
            workout = (self.repository.for_user(user).filter(name=QUICK_LIST_NAME).first()
                       or self.repository.create_for_user(user, name=QUICK_LIST_NAME))
        return self.add_item(user, workout.pk, {"name": exercise.name, "exercise": exercise})

    def toggle_item(self, user, item_id: Any):
        item = self.items.get_for_user(user, item_id)
        self.items.update(item, done=not item.done)
        self._after_write(user)
        return item

    def delete_item(self, user, item_id: Any):
        item = self.items.get_for_user(user, item_id)
        workout = item.workout
        self.items.delete(item)
        self._after_write(user)
        return workout
