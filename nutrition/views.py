import datetime as dt

from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse
from django.views import View

from core.exceptions import ServiceError
from core.utils.dates import parse_iso_date
from core.views import AppTemplateView, AppView

from .forms import FoodItemForm, MealEntryForm, NutritionTargetForm
from .services import NutritionService


def planner_url(date: dt.date) -> str:
    return f"{reverse('nutrition:planner')}?date={date.isoformat()}"


class PlannerView(AppTemplateView):
    """Daily food grams planner. One page, three small forms, each with its own action."""

    template_name = "nutrition/planner.html"
    service_class = NutritionService
    page_title = "Food Grams Planner"

    def get_date(self) -> dt.date:
        return parse_iso_date(self.request.POST.get("date") or self.request.GET.get("date"))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user, date = self.request.user, self.get_date()
        context.setdefault("entry_form", MealEntryForm(food_queryset=self.service.foods_for(user)))
        context.setdefault("food_form", FoodItemForm())
        context.setdefault("target_form", NutritionTargetForm(instance=self.service.target_for(user)))
        context.update(
            summary=self.service.day_summary(user, date),
            custom_foods=self.service.custom_foods(user),
            date=date,
            previous_day=date - dt.timedelta(days=1),
            next_day=date + dt.timedelta(days=1),
        )
        return context

    def post(self, request, *args, **kwargs):
        actions = {"entry": self._add_entry, "food": self._add_food, "target": self._update_target}
        action = actions.get(request.POST.get("action"))
        return action(request) if action else redirect(planner_url(self.get_date()))

    def _handle(self, request, form, context_key: str, operation, success: str):
        if form.is_valid():
            try:
                operation(form.cleaned_data)
                messages.success(request, success)
                return redirect(planner_url(self.get_date()))
            except ServiceError as error:
                form.add_error(None, error.message)
        return self.render_to_response(self.get_context_data(**{context_key: form}))

    def _add_entry(self, request):
        form = MealEntryForm(request.POST, food_queryset=self.service.foods_for(request.user))
        date = self.get_date()
        return self._handle(request, form, "entry_form",
                            lambda data: self.service.create_for(request.user, {**data, "date": date}),
                            "Food logged.")

    def _add_food(self, request):
        return self._handle(request, FoodItemForm(request.POST), "food_form",
                            lambda data: self.service.add_custom_food(request.user, data), "Custom food saved.")

    def _update_target(self, request):
        return self._handle(request, NutritionTargetForm(request.POST), "target_form",
                            lambda data: self.service.update_target(request.user, data), "Daily targets updated.")


class EntryDeleteView(AppView, View):
    service_class = NutritionService
    http_method_names = ["post"]

    def post(self, request, pk):
        entry = self.service.get_for(request.user, pk)
        self.service.delete_for(request.user, pk)
        messages.success(request, "Entry removed.")
        return redirect(planner_url(entry.date))


class FoodDeleteView(AppView, View):
    service_class = NutritionService
    http_method_names = ["post"]

    def post(self, request, pk):
        self.service.delete_custom_food(request.user, pk)
        messages.success(request, "Custom food deleted.")
        return redirect(planner_url(parse_iso_date(request.POST.get("date"))))
