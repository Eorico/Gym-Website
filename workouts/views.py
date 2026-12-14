from django.contrib import messages
from django.shortcuts import redirect
from django.views import View

from core.views import AppView, OwnedCreateView, OwnedDeleteView, OwnedDetailView, OwnedListView, OwnedUpdateView
from lessons.services import LessonCatalogService

from .forms import WorkoutExerciseForm, WorkoutForm
from .services import WorkoutService


class WorkoutServiceMixin:
    service_class = WorkoutService


class WorkoutListView(WorkoutServiceMixin, OwnedListView):
    template_name = "workouts/list.html"
    page_title = "Workout List"
    context_object_name = "workouts"


class WorkoutCreateView(WorkoutServiceMixin, OwnedCreateView):
    form_class = WorkoutForm
    page_title = "New Workout"
    success_message = "Workout created. Add some exercises!"
    cancel_url_name = "workouts:list"


class WorkoutUpdateView(WorkoutServiceMixin, OwnedUpdateView):
    form_class = WorkoutForm
    page_title = "Edit Workout"
    success_message = "Workout updated."
    cancel_url_name = "workouts:list"


class WorkoutDeleteView(WorkoutServiceMixin, OwnedDeleteView):
    success_url_name = "workouts:list"
    success_message = "Workout deleted."


class WorkoutDetailView(WorkoutServiceMixin, OwnedDetailView):
    template_name = "workouts/detail.html"
    context_object_name = "workout"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.setdefault("item_form", WorkoutExerciseForm())
        context["page_title"] = context["workout"].name
        return context

    def post(self, request, pk):
        form = WorkoutExerciseForm(request.POST)
        if form.is_valid():
            self.service.add_item(request.user, pk, form.cleaned_data)
            messages.success(request, "Exercise added.")
            return redirect("workouts:detail", pk=pk)
        return self.render_to_response(self.get_context_data(item_form=form))


class ItemToggleView(WorkoutServiceMixin, AppView, View):
    http_method_names = ["post"]

    def post(self, request, pk):
        item = self.service.toggle_item(request.user, pk)
        return redirect(item.workout.get_absolute_url())


class ItemDeleteView(WorkoutServiceMixin, AppView, View):
    http_method_names = ["post"]

    def post(self, request, pk):
        workout = self.service.delete_item(request.user, pk)
        messages.success(request, "Exercise removed.")
        return redirect(workout.get_absolute_url())


class AddFromLessonView(WorkoutServiceMixin, AppView, View):
    http_method_names = ["post"]

    def post(self, request, exercise_id):
        exercise = LessonCatalogService().get_exercise_by_id(exercise_id)
        item = self.service.add_from_lesson(request.user, exercise, request.POST.get("workout") or None)
        messages.success(request, f"{exercise.name} added to \u201c{item.workout.name}\u201d.")
        return redirect(exercise.get_absolute_url())
