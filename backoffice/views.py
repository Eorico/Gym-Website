from django.contrib import messages
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.views import View
from django.shortcuts import redirect

from accounts.plans import PLAN_BY_CODE
from accounts.rbac import Perm
from core.exceptions import ServiceError
from accounts.services import ProfileService
from core.views import AppTemplateView, AppView

from .forms import PlanForm, RoleForm, UserFilterForm
from .services import UserAdminService

PAGE_SIZE = 15


class AdminView(AppTemplateView):
    required_perm = Perm.VIEW_ADMIN
    service_class = UserAdminService


class DashboardView(AdminView):
    template_name = "backoffice/dashboard.html"
    page_title = "Admin Overview"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["overview"] = self.service.overview()
        return context


class UserListView(AdminView):
    required_perm = Perm.VIEW_USERS
    template_name = "backoffice/users.html"
    page_title = "User Accounts"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        form = UserFilterForm(self.request.GET or None)
        page = Paginator(self.service.search(**form.filters()), PAGE_SIZE).get_page(self.request.GET.get("page"))
        query = self.request.GET.copy()
        query.pop("page", None)
        context.update(filter_form=form, page_obj=page, querystring=query.urlencode())
        return context


class SubscriptionsView(UserListView):
    required_perm = Perm.VIEW_SUBSCRIPTIONS
    template_name = "backoffice/subscriptions.html"
    page_title = "Subscriptions"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["overview"] = self.service.overview()
        return context


class UserDetailView(AdminView):
    required_perm = Perm.VIEW_USERS
    template_name = "backoffice/user_detail.html"

    ACTIONS = ("activate", "deactivate", "role", "plan", "reset", "delete")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        member = self.service.get_user(self.kwargs["pk"])
        context.update(
            member=member,
            activity=self.service.activity(member),
            role_form=RoleForm(initial={"role": member.profile.role}),
            plan_form=PlanForm(initial={"plan": member.profile.plan}),
            is_self=str(member.pk) == str(self.request.user.pk),
            page_title=member.profile.name,
        )
        return context

    def post(self, request, pk):
        from accounts.rbac import has_perm

        if not has_perm(request.user, Perm.MANAGE_USERS):
            messages.error(request, "You don't have permission to manage users.")
            return redirect("backoffice:user", pk=pk)
        action = request.POST.get("action")
        try:
            if action == "delete":
                username = self.service.delete_user(request.user, pk)
                messages.success(request, f"Deleted @{username}.")
                return redirect("backoffice:users")
            message = self._run(request, pk, action)
        except ServiceError as error:
            messages.error(request, error.message)
        else:
            if message:
                messages.success(request, message)
        return redirect("backoffice:user", pk=pk)

    def _run(self, request, pk, action) -> str:
        actor = request.user
        if action in ("activate", "deactivate"):
            user = self.service.set_active(actor, pk, action == "activate")
            return f"@{user.get_username()} is now {'active' if user.is_active else 'deactivated'}."
        if action == "role":
            form = RoleForm(request.POST)
            if form.is_valid():
                user = self.service.set_role(actor, pk, form.cleaned_data["role"])
                return f"@{user.get_username()} is now {user.profile.get_role_display()}."
        if action == "plan":
            form = PlanForm(request.POST)
            if form.is_valid():
                self.service.set_plan(actor, pk, form.cleaned_data["plan"])
                return f"Plan changed to {PLAN_BY_CODE[form.cleaned_data['plan']].name}."
        if action == "reset":
            self.service.send_password_reset(actor, pk, request)
            return "Password reset email sent."
        return ""


class UserSpriteView(AppView, View):
    """Generated pixel sprite of any user, for admin lists."""

    required_perm = Perm.VIEW_USERS
    service_class = ProfileService

    def get(self, request, pk):
        member = UserAdminService().get_user(pk)
        response = HttpResponse(self.service.sprite_png(member), content_type="image/png")
        response["Cache-Control"] = "private, max-age=86400"
        return response
