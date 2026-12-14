from django.db.models import Q

from core.repositories import BaseRepository, OwnedRepository

from .models import FoodItem, MealEntry, NutritionTarget


class FoodItemRepository(BaseRepository[FoodItem]):
    model = FoodItem
    default_ordering = ("name",)

    def available_to(self, user):
        return self.get_queryset().filter(Q(owner__isnull=True) | Q(owner=user))

    def custom_for(self, user):
        return self.get_queryset().filter(owner=user)


class MealEntryRepository(OwnedRepository[MealEntry]):
    model = MealEntry

    def get_queryset(self):
        return super().get_queryset().select_related("food")

    def for_day(self, user, date):
        return self.for_user(user).filter(date=date)


class NutritionTargetRepository(BaseRepository[NutritionTarget]):
    model = NutritionTarget

    def for_user(self, user) -> NutritionTarget:
        target, _ = self.model.objects.get_or_create(user=user)
        return target
