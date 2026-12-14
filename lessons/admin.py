from django.contrib import admin

from .models import Category, Exercise, LessonProgress


class ExerciseInline(admin.TabularInline):
    model = Exercise
    extra = 0
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "order")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ExerciseInline]


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "order")
    list_filter = ("category",)
    search_fields = ("name",)


@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = ("user", "exercise", "completed", "favorite", "completed_at")
    list_filter = ("completed", "favorite")
    raw_id_fields = ("user", "exercise")
