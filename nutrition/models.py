from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from core.models import OwnedModel, TimeStampedModel

PER_100G = [MinValueValidator(0), MaxValueValidator(1000)]


class FoodItem(TimeStampedModel):
    """Macros per 100 g. ``owner`` is empty for the shared catalogue, set for custom foods."""

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True,
                              related_name="custom_foods")
    name = models.CharField(max_length=80)
    kcal = models.DecimalField("kcal / 100 g", max_digits=6, decimal_places=1, validators=PER_100G)
    protein = models.DecimalField("protein g / 100 g", max_digits=5, decimal_places=1, validators=PER_100G)
    carbs = models.DecimalField("carbs g / 100 g", max_digits=5, decimal_places=1, validators=PER_100G)
    fat = models.DecimalField("fat g / 100 g", max_digits=5, decimal_places=1, validators=PER_100G)

    class Meta:
        ordering = ("name",)

    def __str__(self) -> str:
        return self.name


class MealEntry(OwnedModel):
    class Meal(models.TextChoices):
        BREAKFAST = "breakfast", "Breakfast"
        LUNCH = "lunch", "Lunch"
        DINNER = "dinner", "Dinner"
        SNACK = "snack", "Snacks"

    date = models.DateField()
    meal = models.CharField(max_length=12, choices=Meal.choices, default=Meal.BREAKFAST)
    food = models.ForeignKey(FoodItem, on_delete=models.CASCADE, related_name="entries")
    grams = models.DecimalField(max_digits=6, decimal_places=1,
                                validators=[MinValueValidator(1), MaxValueValidator(5000)])

    class Meta:
        ordering = ("date", "created_at")
        verbose_name_plural = "meal entries"

    def __str__(self) -> str:
        return f"{self.grams} g {self.food}"


class NutritionTarget(TimeStampedModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="nutrition_target")
    kcal = models.PositiveIntegerField(default=2200, validators=[MinValueValidator(800), MaxValueValidator(8000)])
    protein = models.PositiveIntegerField(default=150, validators=[MaxValueValidator(600)])
    carbs = models.PositiveIntegerField(default=250, validators=[MaxValueValidator(1000)])
    fat = models.PositiveIntegerField(default=70, validators=[MaxValueValidator(400)])
