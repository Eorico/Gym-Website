from django.contrib import messages
from django.shortcuts import redirect
from django.views import View

from core.exceptions import ServiceError
from core.views import AppView, OwnedCreateView, OwnedDeleteView, OwnedDetailView, OwnedListView, OwnedUpdateView

from .forms import PlanDayForm, TrainingPlanForm
from .services import TrainingPlanService


class PlanServiceMixin:
    service_class = TrainingPlanService


class PlanListView(PlanServiceMixin, OwnedListView):
    template_name = "training/list.html"
    page_title = "Training Plans"
    context_object_name = "plans"


class PlanCreateView(PlanServiceMixin, OwnedCreateView):
    form_class = TrainingPlanForm
    page_title = "New Training Plan"
    success_message = "Training plan created. Now add your weekly sessions!"
    cancel_url_name = "training:list"


class PlanUpdateView(PlanServiceMixin, OwnedUpdateView):
    form_class = TrainingPlanForm
    page_title = "Edit Training Plan"
    success_message = "Training plan updated."
    cancel_url_name = "training:list"


class PlanDeleteView(PlanServiceMixin, OwnedDeleteView):
    success_url_name = "training:list"
    success_message = "Training plan deleted."


class PlanDetailView(PlanServiceMixin, OwnedDetailView):
    template_name = "training/detail.html"
    context_object_name = "plan"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.setdefault("day_form", PlanDayForm())
        context["page_title"] = context["plan"].name
        return context

    def post(self, request, pk):
        form = PlanDayForm(request.POST)
        if form.is_valid():
            try:
                self.service.add_day(request.user, pk, form.cleaned_data)
                messages.success(request, "Session added to your week.")
                return redirect("training:detail", pk=pk)
            except ServiceError as error:
                form.add_error(None, error.message)
        return self.render_to_response(self.get_context_data(day_form=form))


class DayDeleteView(PlanServiceMixin, AppView, View):
    http_method_names = ["post"]

    def post(self, request, pk):
        plan = self.service.delete_day(request.user, pk)
        messages.success(request, "Session removed.")
        return redirect(plan.get_absolute_url())
