from django import forms

from core.forms import PixelModelForm

from .models import Workout, WorkoutExercise


class WorkoutForm(PixelModelForm):
    strip_html_fields = ("name", "notes")

    class Meta:
        model = Workout
        fields = ("name", "scheduled_for", "notes")
        widgets = {
            "scheduled_for": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }
        labels = {"scheduled_for": "Scheduled for"}


class WorkoutExerciseForm(PixelModelForm):
    strip_html_fields = ("name",)

    class Meta:
        model = WorkoutExercise
        fields = ("name", "sets", "reps", "weight_kg", "rest_seconds")
        labels = {"weight_kg": "Weight (kg)", "rest_seconds": "Rest (sec)"}
        widgets = {"name": forms.TextInput(attrs={"placeholder": "e.g. Barbell squat"})}
