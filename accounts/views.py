from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth import views as auth_views
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.shortcuts import redirect
from django.urls import reverse, reverse_lazy
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View
from django.views.generic import FormView

from core.exceptions import ServiceError
from core.views import AppTemplateView, PageMixin, ServiceMixin

from .forms import (AvatarForm, LoginForm, PixelPasswordChangeForm, PixelPasswordResetForm,
                    PixelSetPasswordForm, ProfileForm, SignupForm)
from .plans import PLANS
from .rbac import home_url_name
from .services import AuthService, ProfileService, RegistrationService, SubscriptionService


class GuestOnlyMixin:
    """Signed-in users have no business on the login/signup pages."""

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect(home_url_name(request.user))
        return super().dispatch(request, *args, **kwargs)


class AuthFormView(GuestOnlyMixin, ServiceMixin, PageMixin, FormView):
    def safe_next_url(self) -> str:
        candidate = self.request.POST.get("next") or self.request.GET.get("next", "")
        if candidate and url_has_allowed_host_and_scheme(candidate, allowed_hosts={self.request.get_host()},
                                                         require_https=self.request.is_secure()):
            return candidate
        return ""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["next"] = self.request.GET.get("next", "")
        return context


class LoginView(AuthFormView):
    template_name = "accounts/login.html"
    form_class = LoginForm
    service_class = AuthService
    page_title = "Log in"

    def form_valid(self, form):
        data = form.cleaned_data
        try:
            user = self.service.login(self.request, data["identifier"], data["password"], data["remember"])
        except ServiceError as error:
            form.add_error(None, error.message)
            return self.form_invalid(form)
        messages.success(self.request, f"Welcome back, {user.profile.name}!")
        return redirect(self.safe_next_url() or home_url_name(user))


class SignupView(AuthFormView):
    template_name = "accounts/signup.html"
    form_class = SignupForm
    service_class = RegistrationService
    page_title = "Sign up"

    def form_valid(self, form):
        data = form.cleaned_data
        try:
            user = self.service.register(username=data["username"], email=data["email"],
                                         password=data["password1"], display_name=data["display_name"])
        except ServiceError as error:
            form.add_error(None, error.message)
            return self.form_invalid(form)
        login(self.request, user, backend="accounts.backends.EmailOrUsernameBackend")
        messages.success(self.request, "Account created. Press START to begin your training!")
        return redirect("pages:dashboard")


class LogoutView(auth_views.LogoutView):
    next_page = reverse_lazy("pages:home")


class PasswordResetView(auth_views.PasswordResetView):
    template_name = "accounts/password_reset.html"
    email_template_name = "accounts/email/password_reset_email.txt"
    html_email_template_name = "accounts/email/password_reset_email.html"
    subject_template_name = "accounts/email/password_reset_subject.txt"
    form_class = PixelPasswordResetForm
    success_url = reverse_lazy("accounts:password_reset_done")


class PasswordResetDoneView(auth_views.PasswordResetDoneView):
    template_name = "accounts/password_reset_done.html"


class PasswordResetConfirmView(auth_views.PasswordResetConfirmView):
    template_name = "accounts/password_reset_confirm.html"
    form_class = PixelSetPasswordForm
    success_url = reverse_lazy("accounts:password_reset_complete")


class PasswordResetCompleteView(auth_views.PasswordResetCompleteView):
    template_name = "accounts/password_reset_complete.html"


class PasswordChangeView(auth_views.PasswordChangeView):
    template_name = "accounts/password_change.html"
    form_class = PixelPasswordChangeForm
    success_url = reverse_lazy("accounts:profile")

    def form_valid(self, form):
        messages.success(self.request, "Password updated.")
        return super().form_valid(form)


class ProfileView(AppTemplateView):
    required_perm = None  # members and admins both have a profile
    template_name = "accounts/profile.html"
    service_class = ProfileService
    page_title = "Profile"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        profile = self.service.get(user)
        context.setdefault("profile_form", ProfileForm(initial={"display_name": profile.display_name,
                                                                "email": user.email}))
        context.setdefault("avatar_form", AvatarForm())
        context["profile"] = profile
        return context

    def post(self, request, *args, **kwargs):
        handler = {
            "details": self._save_details,
            "avatar": self._save_avatar,
            "remove_avatar": self._remove_avatar,
        }.get(request.POST.get("action"))
        if handler is None:
            return redirect("accounts:profile")
        return handler(request)

    def _save_details(self, request):
        form = ProfileForm(request.POST)
        if form.is_valid():
            try:
                self.service.update_details(request.user, **form.cleaned_data)
                messages.success(request, "Profile saved.")
                return redirect("accounts:profile")
            except ServiceError as error:
                form.add_error(None, error.message)
        return self.render_to_response(self.get_context_data(profile_form=form))

    def _save_avatar(self, request):
        form = AvatarForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                self.service.set_avatar(request.user, form.cleaned_data["avatar"])
                messages.success(request, "New pixel avatar generated!")
                return redirect("accounts:profile")
            except ValidationError as error:
                form.add_error("avatar", error)
        return self.render_to_response(self.get_context_data(avatar_form=form))

    def _remove_avatar(self, request):
        self.service.remove_avatar(request.user)
        messages.info(request, "Avatar reset to your pixel sprite.")
        return redirect("accounts:profile")


class SpriteView(LoginRequiredMixin, ServiceMixin, View):
    """The signed-in user's generated default avatar."""

    service_class = ProfileService

    def get(self, request):
        response = HttpResponse(self.service.sprite_png(request.user), content_type="image/png")
        response["Cache-Control"] = "private, max-age=86400"
        return response


class SubscriptionView(AppTemplateView):
    template_name = "accounts/subscription.html"
    service_class = SubscriptionService
    page_title = "Subscription"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["plans"] = PLANS
        context["current_plan"] = self.request.user.profile.plan
        return context

    def post(self, request, *args, **kwargs):
        try:
            profile = self.service.subscribe(request.user, request.POST.get("plan", ""))
        except ServiceError as error:
            messages.error(request, error.message)
        else:
            messages.success(request, f"You are now on the {profile.plan_info.name} plan (demo - no charge).")
        return redirect("accounts:subscription")
