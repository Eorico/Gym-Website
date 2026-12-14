from django.contrib import admin

from .models import FoodItem, MealEntry, NutritionTarget


@admin.register(FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = ("name", "kcal", "protein", "carbs", "fat", "owner")
    list_filter = (("owner", admin.EmptyFieldListFilter),)
    search_fields = ("name",)
    raw_id_fields = ("owner",)


@admin.register(MealEntry)
class MealEntryAdmin(admin.ModelAdmin):
    list_display = ("user", "date", "meal", "food", "grams")
    list_filter = ("meal", "date")
    raw_id_fields = ("user", "food")


admin.site.register(NutritionTarget)
