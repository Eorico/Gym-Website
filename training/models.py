from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse

from core.models import OwnedModel, TimeStampedModel


class TrainingPlan(OwnedModel):
    class Goal(models.TextChoices):
        STRENGTH = "strength", "Build strength"
        MUSCLE = "muscle", "Build muscle"
        FAT_LOSS = "fat_loss", "Lose fat"
        ENDURANCE = "endurance", "Endurance"
        GENERAL = "general", "General fitness"

    class Level(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        VETERAN = "veteran", "Veteran"

    name = models.CharField(max_length=80)
    goal = models.CharField(max_length=20, choices=Goal.choices, default=Goal.GENERAL)
    level = models.CharField(max_length=20, choices=Level.choices, default=Level.BEGINNER)
    start_date = models.DateField(null=True, blank=True)
    weeks = models.PositiveSmallIntegerField(default=4, validators=[MinValueValidator(1), MaxValueValidator(52)])
    notes = models.TextField(blank=True, max_length=2000)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self) -> str:
        return self.name

    def get_absolute_url(self) -> str:
        return reverse("training:detail", kwargs={"pk": self.pk})


class PlanDay(TimeStampedModel):
    class Weekday(models.IntegerChoices):
        MONDAY = 0, "Monday"
        TUESDAY = 1, "Tuesday"
        WEDNESDAY = 2, "Wednesday"
        THURSDAY = 3, "Thursday"
        FRIDAY = 4, "Friday"
        SATURDAY = 5, "Saturday"
        SUNDAY = 6, "Sunday"

    plan = models.ForeignKey(TrainingPlan, on_delete=models.CASCADE, related_name="days")
    weekday = models.PositiveSmallIntegerField(choices=Weekday.choices)
    focus = models.CharField(max_length=80, help_text="e.g. Push day, Legs, Rest")
    details = models.TextField(blank=True, max_length=2000, help_text="Exercises, sets, reps...")

    class Meta:
        ordering = ("weekday",)
        constraints = [models.UniqueConstraint(fields=("plan", "weekday"), name="unique_day_per_plan")]

    def __str__(self) -> str:
        return f"{self.get_weekday_display()}: {self.focus}"
