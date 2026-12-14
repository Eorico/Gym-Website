from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.generic import FormView, TemplateView

from core.views import AppTemplateView, PageMixin, ServiceMixin
from lessons.services import LessonCatalogService

from .content import CONTACT, FEATURES, TRAINERS
from .forms import ContactForm
from .services import ContactService, DashboardService


class HomeView(PageMixin, TemplateView):
    template_name = "pages/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from accounts.plans import PLANS

        context.update(trainers=TRAINERS, features=FEATURES, contact=CONTACT, plans=PLANS,
                       categories=LessonCatalogService().all_categories(),
                       contact_form=kwargs.get("contact_form") or ContactForm())
        return context


class ContactView(ServiceMixin, FormView):
    form_class = ContactForm
    service_class = ContactService
    http_method_names = ["post"]

    def form_valid(self, form):
        self.service.submit(form.cleaned_data)
        messages.success(self.request, "Message sent! We'll get back to you soon.")
        return redirect("/#contact")

    def form_invalid(self, form):
        context = HomeView(request=self.request).get_context_data(contact_form=form)
        return render(self.request, "pages/home.html", context, status=400)


class DashboardView(AppTemplateView):
    template_name = "pages/dashboard.html"
    service_class = DashboardService
    page_title = "Dashboard"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["stats"] = self.service.stats(self.request.user)
        return context


# Error handlers ----------------------------------------------------------- #
def _error(request, status: int, title: str, text: str):
    return render(request, "errors/error.html", {"code": status, "title": title, "text": text}, status=status)


def page_not_found(request, exception=None):
    return _error(request, 404, "Level not found", "This page wandered off the map.")


def permission_denied(request, exception=None):
    return _error(request, 403, "Access denied", "You don't have the key for this door.")


def server_error(request):
    return _error(request, 500, "Game crashed", "Something broke on our side. Please try again.")


def csrf_failure(request, reason=""):
    return _error(request, 403, "Session expired", "Your form timed out. Go back, refresh and try again.")
