from django import forms

from core.forms import PixelModelForm

from .models import PlanDay, TrainingPlan


class TrainingPlanForm(PixelModelForm):
    strip_html_fields = ("name", "notes")

    class Meta:
        model = TrainingPlan
        fields = ("name", "goal", "level", "start_date", "weeks", "notes")
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 4}),
        }


class PlanDayForm(PixelModelForm):
    strip_html_fields = ("focus", "details")

    class Meta:
        model = PlanDay
        fields = ("weekday", "focus", "details")
        widgets = {"details": forms.Textarea(attrs={"rows": 3, "placeholder": "Bench press 4x8, Incline DB 3x10..."})}
