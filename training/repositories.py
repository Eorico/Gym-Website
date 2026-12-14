from core.repositories import OwnedRepository

from .models import PlanDay, TrainingPlan


class TrainingPlanRepository(OwnedRepository[TrainingPlan]):
    model = TrainingPlan

    def get_queryset(self):
        return super().get_queryset().prefetch_related("days")


class PlanDayRepository(OwnedRepository[PlanDay]):
    model = PlanDay
    owner_field = "plan__user"

    def day_taken(self, plan, weekday: int) -> bool:
        return self.exists(plan=plan, weekday=weekday)
