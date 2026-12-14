from typing import Any

from core.exceptions import BusinessRuleError
from core.services import OwnedCrudService

from .models import TrainingPlan
from .repositories import PlanDayRepository, TrainingPlanRepository


class TrainingPlanService(OwnedCrudService[TrainingPlan]):
    repository_class = TrainingPlanRepository

    def __init__(self, *args, days: PlanDayRepository | None = None, **kwargs):
        super().__init__(*args, **kwargs)
        self.days = days or PlanDayRepository()

    def add_day(self, user, plan_id: Any, data: dict[str, Any]):
        plan = self.get_for(user, plan_id)
        if self.days.day_taken(plan, data["weekday"]):
            raise BusinessRuleError("That weekday already has a session. Edit or remove it first.")
        day = self.days.create(plan=plan, **data)
        self._after_write(user)
        return day

    def delete_day(self, user, day_id: Any) -> TrainingPlan:
        day = self.days.get_for_user(user, day_id)
        plan = day.plan
        self.days.delete(day)
        self._after_write(user)
        return plan
