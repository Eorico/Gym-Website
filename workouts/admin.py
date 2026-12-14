from django.contrib import admin

from .models import Workout, WorkoutExercise


class WorkoutExerciseInline(admin.TabularInline):
    model = WorkoutExercise
    extra = 0
    raw_id_fields = ("exercise",)


@admin.register(Workout)
class WorkoutAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "scheduled_for", "created_at")
    search_fields = ("name", "user__username")
    raw_id_fields = ("user",)
    inlines = [WorkoutExerciseInline]
