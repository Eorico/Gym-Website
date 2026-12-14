import datetime as dt
from dataclasses import dataclass, field
from typing import Any

from core.exceptions import BusinessRuleError, NotFoundError
from core.services import OwnedCrudService

from .calculator import MacroCalculator, Macros
from .models import MealEntry
from .repositories import FoodItemRepository, MealEntryRepository, NutritionTargetRepository


@dataclass
class MealGroup:
    key: str
    label: str
    entries: list = field(default_factory=list)
    macros: Macros = field(default_factory=Macros)


@dataclass
class DaySummary:
    date: dt.date
    meals: list[MealGroup]
    totals: Macros
    target: Any

    def percent(self, macro: str) -> int:
        goal = getattr(self.target, macro)
        return min(100, round(getattr(self.totals, macro) / goal * 100)) if goal else 0

    @property
    def bars(self) -> list[dict]:
        rows = (("kcal", "Calories", "kcal"), ("protein", "Protein", "g"),
                ("carbs", "Carbs", "g"), ("fat", "Fat", "g"))
        return [{"key": key, "label": label, "unit": unit, "value": getattr(self.totals, key),
                 "goal": getattr(self.target, key), "percent": self.percent(key)} for key, label, unit in rows]


class NutritionService(OwnedCrudService[MealEntry]):
    repository_class = MealEntryRepository

    def __init__(self, *args, foods: FoodItemRepository | None = None,
                 targets: NutritionTargetRepository | None = None, calculator: MacroCalculator | None = None,
                 **kwargs):
        super().__init__(*args, **kwargs)
        self.foods = foods or FoodItemRepository()
        self.targets = targets or NutritionTargetRepository()
        self.calculator = calculator or MacroCalculator()

    # Queries ------------------------------------------------------------ #
    def foods_for(self, user):
        return self.foods.available_to(user)

    def custom_foods(self, user):
        return self.foods.custom_for(user)

    def target_for(self, user):
        return self.targets.for_user(user)

    def day_summary(self, user, date: dt.date) -> DaySummary:
        groups = {key: MealGroup(key, label) for key, label in MealEntry.Meal.choices}
        totals = Macros()
        for entry in self.repository.for_day(user, date):
            entry.macros = self.calculator.for_portion(entry.food, entry.grams).rounded()
            group = groups[entry.meal]
            group.entries.append(entry)
            group.macros = group.macros + entry.macros
            totals = totals + entry.macros
        return DaySummary(date, list(groups.values()), totals.rounded(), self.target_for(user))

    # Commands ----------------------------------------------------------- #
    def create_for(self, user, data: dict[str, Any]) -> MealEntry:
        if not self.foods.available_to(user).filter(pk=data["food"].pk).exists():
            raise BusinessRuleError("Choose a food from the list.")
        return super().create_for(user, data)

    def add_custom_food(self, user, data: dict[str, Any]):
        if self.foods.available_to(user).filter(name__iexact=data["name"]).exists():
            raise BusinessRuleError("A food with that name already exists.")
        return self.foods.create(owner=user, **data)

    def delete_custom_food(self, user, food_id: Any) -> None:
        food = self.foods.custom_for(user).filter(pk=food_id).first()
        if food is None:
            raise NotFoundError("Food not found.")
        self.foods.delete(food)
        self._after_write(user)

    def update_target(self, user, data: dict[str, Any]):
        target = self.targets.update(self.target_for(user), **data)
        self._after_write(user)
        return target
