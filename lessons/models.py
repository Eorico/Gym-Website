from django.db import models
from django.urls import reverse

from core.models import OwnedModel


class Category(models.Model):
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=60)
    tagline = models.CharField(max_length=160)
    cover = models.CharField(max_length=200, help_text="Static path of the pixelated cover image.")
    badge = models.CharField(max_length=200, blank=True, help_text="Static path of the pixelated badge.")
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ("order", "name")
        verbose_name_plural = "categories"

    def __str__(self) -> str:
        return self.name

    def get_absolute_url(self) -> str:
        return reverse("lessons:category", kwargs={"slug": self.slug})


class Exercise(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="exercises")
    slug = models.SlugField()
    name = models.CharField(max_length=80)
    description = models.TextField()
    media = models.CharField(max_length=200, help_text="Static path of the pixelated GIF.")
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ("category__order", "order")
        constraints = [models.UniqueConstraint(fields=("category", "slug"), name="unique_exercise_per_category")]

    def __str__(self) -> str:
        return f"{self.name} ({self.category.name})"

    def get_absolute_url(self) -> str:
        return reverse("lessons:exercise", kwargs={"slug": self.category.slug, "exercise": self.slug})


class LessonProgress(OwnedModel):
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE, related_name="progress")
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    favorite = models.BooleanField(default=False)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("user", "exercise"), name="unique_progress_per_user")]
        verbose_name_plural = "lesson progress"
