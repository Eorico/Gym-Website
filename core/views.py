"""Reusable class-based view building blocks.

Feature views declare a ``service_class`` and a ``form_class``; the generic
views below handle the request/response flow, so each feature only writes what
is unique to it (Open/Closed + DRY).
"""

from typing import Any

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from django.urls import reverse
from django.views import View
from django.views.generic import FormView, TemplateView

from core.exceptions import ServiceError


class PageMixin:
    page_title = ""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.setdefault("page_title", self.page_title)
        return context


class ServiceMixin:
    service_class: type | None = None

    @property
    def service(self):
        if not hasattr(self, "_service"):
            self._service = self.service_class()
        return self._service


class PermissionRequiredMixin:
    """RBAC gate: the view names a permission, ``accounts.rbac`` maps roles to permissions.

    A signed-in user without the permission is sent to their own role's home page
    when they open a member page (e.g. an admin following an old link), and gets a
    403 for anything else (e.g. a member trying the admin area).
    """

    required_perm = None  # None = any signed-in user

    def dispatch(self, request, *args, **kwargs):
        from accounts.rbac import Perm, has_perm, home_url_name

        if self.required_perm is not None and request.user.is_authenticated \
                and not has_perm(request.user, self.required_perm):
            if self.required_perm == Perm.USE_MEMBER_APP and request.method == "GET":
                return redirect(home_url_name(request.user))
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)


class AppView(LoginRequiredMixin, PermissionRequiredMixin, PageMixin, ServiceMixin):
    """Base for every signed-in member page."""

    required_perm = "app.use"


class AppTemplateView(AppView, TemplateView):
    pass


class OwnedListView(AppTemplateView):
    context_object_name = "objects"

    def get_queryset(self):
        return self.service.list_for(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context[self.context_object_name] = self.get_queryset()
        return context


class OwnedDetailView(AppTemplateView):
    context_object_name = "object"

    def get_object(self):
        if not hasattr(self, "_object"):
            self._object = self.service.get_for(self.request.user, self.kwargs["pk"])
        return self._object

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context[self.context_object_name] = self.get_object()
        return context


class OwnedFormView(AppView, FormView):
    """Shared create/update flow. Subclasses implement ``perform``."""

    template_name = "components/form_page.html"
    success_message = "Saved."
    success_url_name = ""
    submit_label = "Save"
    cancel_url_name = ""

    def perform(self, form) -> Any:
        raise NotImplementedError

    def form_valid(self, form):
        try:
            self.object = self.perform(form)
        except ServiceError as error:
            form.add_error(None, error.message)
            return self.form_invalid(form)
        messages.success(self.request, self.success_message)
        return redirect(self.get_success_url())

    def get_success_url(self) -> str:
        if hasattr(self.object, "get_absolute_url"):
            return self.object.get_absolute_url()
        return reverse(self.success_url_name)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["submit_label"] = self.submit_label
        context["cancel_url"] = reverse(self.cancel_url_name or self.success_url_name)
        return context


class OwnedCreateView(OwnedFormView):
    submit_label = "Create"

    def perform(self, form):
        return self.service.create_for(self.request.user, form.cleaned_data)


class OwnedUpdateView(OwnedFormView):
    def get_object(self):
        if not hasattr(self, "_object"):
            self._object = self.service.get_for(self.request.user, self.kwargs["pk"])
        return self._object

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["instance"] = self.get_object()
        return kwargs

    def perform(self, form):
        return self.service.update_for(self.request.user, self.kwargs["pk"], form.cleaned_data)


class OwnedDeleteView(AppView, View):
    """POST-only delete; GET is never allowed to change data."""

    http_method_names = ["post"]
    success_url_name = ""
    success_message = "Deleted."

    def post(self, request, *args, **kwargs):
        self.service.delete_for(request.user, kwargs["pk"])
        messages.success(request, self.success_message)
        return redirect(self.success_url_name)
