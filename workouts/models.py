from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse

from core.models import OwnedModel, TimeStampedModel


class Workout(OwnedModel):
    name = models.CharField(max_length=80)
    scheduled_for = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True, max_length=2000)

    class Meta:
        ordering = ("-scheduled_for", "-created_at")

    def __str__(self) -> str:
        return self.name

    def get_absolute_url(self) -> str:
        return reverse("workouts:detail", kwargs={"pk": self.pk})

    @property
    def progress(self) -> tuple[int, int]:
        items = list(self.items.all())
        return sum(item.done for item in items), len(items)


class WorkoutExercise(TimeStampedModel):
    workout = models.ForeignKey(Workout, on_delete=models.CASCADE, related_name="items")
    exercise = models.ForeignKey("lessons.Exercise", on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=80)
    sets = models.PositiveSmallIntegerField(default=3, validators=[MinValueValidator(1), MaxValueValidator(20)])
    reps = models.PositiveSmallIntegerField(default=10, validators=[MinValueValidator(1), MaxValueValidator(200)])
    weight_kg = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True,
                                    validators=[MinValueValidator(0), MaxValueValidator(1000)])
    rest_seconds = models.PositiveSmallIntegerField(default=60, validators=[MaxValueValidator(900)])
    done = models.BooleanField(default=False)
    position = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ("position", "created_at")

    def __str__(self) -> str:
        return f"{self.name} {self.sets}x{self.reps}"
