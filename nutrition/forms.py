from django import forms

from core.forms import PixelModelForm

from .models import FoodItem, MealEntry, NutritionTarget


class MealEntryForm(PixelModelForm):
    class Meta:
        model = MealEntry
        fields = ("meal", "food", "grams")
        widgets = {"grams": forms.NumberInput(attrs={"step": "1", "min": "1", "placeholder": "150"})}
        labels = {"grams": "Grams"}

    def __init__(self, *args, food_queryset=None, **kwargs):
        super().__init__(*args, **kwargs)
        if food_queryset is not None:
            self.fields["food"].queryset = food_queryset
        self.fields["food"].empty_label = "Pick a food..."


class FoodItemForm(PixelModelForm):
    strip_html_fields = ("name",)

    class Meta:
        model = FoodItem
        fields = ("name", "kcal", "protein", "carbs", "fat")
        labels = {"kcal": "kcal", "protein": "Protein (g)", "carbs": "Carbs (g)", "fat": "Fat (g)"}


class NutritionTargetForm(PixelModelForm):
    class Meta:
        model = NutritionTarget
        fields = ("kcal", "protein", "carbs", "fat")
        labels = {"kcal": "Calories", "protein": "Protein (g)", "carbs": "Carbs (g)", "fat": "Fat (g)"}
