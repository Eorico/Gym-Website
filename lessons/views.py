from django.contrib import messages
from django.shortcuts import redirect
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View

from core.views import AppTemplateView, AppView
from workouts.services import WorkoutService

from .constants import DIFFICULTY_LEVELS
from .services import LessonCatalogService, LessonProgressService


class LessonContextMixin:
    service_class = LessonProgressService

    @property
    def catalog(self) -> LessonCatalogService:
        return self.service.catalog


class LessonIndexView(LessonContextMixin, AppTemplateView):
    template_name = "lessons/index.html"
    page_title = "Free Lessons"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        by_category = self.service.by_category(user)
        context.update(
            category_progress=by_category,
            completed=sum(item.completed for item in by_category),
            total=sum(item.total for item in by_category),
            favorites=self.service.favorites(user),
        )
        return context


class CategoryView(LessonContextMixin, AppTemplateView):
    template_name = "lessons/category.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        category = self.catalog.get_category(self.kwargs["slug"])
        context.update(category=category, summary=self.service.summary(self.request.user),
                       levels=DIFFICULTY_LEVELS, page_title=category.name)
        return context


class ExerciseView(LessonContextMixin, AppTemplateView):
    template_name = "lessons/exercise.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        exercise = self.catalog.get_exercise(self.kwargs["slug"], self.kwargs["exercise"])
        summary = self.service.summary(self.request.user)
        siblings = list(self.catalog.get_category(exercise.category.slug).exercises.all())
        index = next(i for i, item in enumerate(siblings) if item.pk == exercise.pk)
        context.update(
            exercise=exercise,
            is_completed=exercise.pk in summary.completed_ids,
            is_favorite=exercise.pk in summary.favorite_ids,
            levels=DIFFICULTY_LEVELS,
            workouts=WorkoutService().list_for(self.request.user),
            previous=siblings[index - 1] if index > 0 else None,
            next=siblings[index + 1] if index + 1 < len(siblings) else None,
            page_title=exercise.name,
        )
        return context


class ToggleProgressView(LessonContextMixin, AppView, View):
    http_method_names = ["post"]

    def post(self, request, pk: int, flag: str):
        value = self.service.toggle(request.user, pk, flag)
        label = {"completed": ("Lesson cleared! +1 XP", "Marked as not done."),
                 "favorite": ("Added to favorites.", "Removed from favorites.")}[flag]
        messages.success(request, label[0] if value else label[1])
        target = request.POST.get("next", "")
        if url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()}):
            return redirect(target)
        return redirect("lessons:index")
