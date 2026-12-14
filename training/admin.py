from django.contrib import admin

from .models import PlanDay, TrainingPlan


class PlanDayInline(admin.TabularInline):
    model = PlanDay
    extra = 0


@admin.register(TrainingPlan)
class TrainingPlanAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "goal", "level", "weeks", "created_at")
    list_filter = ("goal", "level")
    search_fields = ("name", "user__username")
    raw_id_fields = ("user",)
    inlines = [PlanDayInline]
