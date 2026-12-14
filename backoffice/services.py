import datetime as dt
import logging
from dataclasses import dataclass

from django.contrib.auth.forms import PasswordResetForm
from django.utils import timezone

from accounts.plans import PLANS
from accounts.rbac import Role
from accounts.repositories import ProfileRepository
from accounts.services import SubscriptionService
from core.exceptions import BusinessRuleError
from core.services import BaseService
from lessons.models import LessonProgress
from nutrition.models import MealEntry
from training.models import TrainingPlan
from workouts.models import Workout

from .repositories import ManagedUserRepository, ProfileStatsRepository

audit = logging.getLogger("gym")


@dataclass
class PlanCount:
    plan: object
    count: int
    percent: int


@dataclass
class Overview:
    total_users: int
    active_users: int
    admins: int
    new_this_week: int
    paying: int
    plans: list[PlanCount]
    recent: list


@dataclass
class UserActivity:
    lessons_completed: int
    training_plans: int
    workouts: int
    meals_logged: int


class UserAdminService(BaseService):
    """Everything an admin can do to user accounts, with safety rules and an audit log."""

    def __init__(self, users: ManagedUserRepository | None = None, profiles: ProfileRepository | None = None,
                 stats: ProfileStatsRepository | None = None, subscriptions: SubscriptionService | None = None):
        self.users = users or ManagedUserRepository()
        self.profiles = profiles or ProfileRepository()
        self.stats = stats or ProfileStatsRepository()
        self.subscriptions = subscriptions or SubscriptionService(self.profiles)

    # Queries ------------------------------------------------------------ #
    def overview(self) -> Overview:
        total = self.users.all().count()
        plans = []
        for plan in PLANS:
            count = self.stats.count_by("plan", plan.code)
            plans.append(PlanCount(plan, count, round(count / total * 100) if total else 0))
        return Overview(
            total_users=total,
            active_users=self.users.filter(is_active=True).count(),
            admins=self.stats.count_by("role", Role.ADMIN),
            new_this_week=self.users.joined_since(timezone.now() - dt.timedelta(days=7)),
            paying=sum(item.count for item in plans if not item.plan.is_free),
            plans=plans,
            recent=list(self.users.all()[:6]),
        )

    def search(self, **filters):
        return self.users.search(**filters)

    def get_user(self, pk):
        return self.users.get(pk=pk)

    def activity(self, user) -> UserActivity:
        return UserActivity(
            lessons_completed=LessonProgress.objects.filter(user=user, completed=True).count(),
            training_plans=TrainingPlan.objects.filter(user=user).count(),
            workouts=Workout.objects.filter(user=user).count(),
            meals_logged=MealEntry.objects.filter(user=user).count(),
        )

    # Commands ----------------------------------------------------------- #
    def set_active(self, actor, pk, active: bool):
        user = self._editable(actor, pk, "deactivate your own account")
        if not active:
            self._guard_last_admin(user)
        self.users.update(user, is_active=active)
        audit.info("admin=%s %s user=%s", actor.pk, "activated" if active else "deactivated", user.pk)
        return user

    def set_role(self, actor, pk, role: str):
        if role not in Role.values:
            raise BusinessRuleError("Unknown role.")
        user = self._editable(actor, pk, "change your own role")
        if role != Role.ADMIN:
            self._guard_last_admin(user)
        self.profiles.update(user.profile, role=role)
        audit.info("admin=%s set role=%s user=%s", actor.pk, role, user.pk)
        return user

    def set_plan(self, actor, pk, plan_code: str):
        user = self.get_user(pk)
        self.subscriptions.subscribe(user, plan_code)
        audit.info("admin=%s set plan=%s user=%s", actor.pk, plan_code, user.pk)
        return user

    def send_password_reset(self, actor, pk, request) -> None:
        user = self.get_user(pk)
        if not user.email:
            raise BusinessRuleError("This user has no email address.")
        form = PasswordResetForm({"email": user.email})
        form.is_valid()
        form.save(request=request, use_https=request.is_secure(),
                  subject_template_name="accounts/email/password_reset_subject.txt",
                  email_template_name="accounts/email/password_reset_email.txt",
                  html_email_template_name="accounts/email/password_reset_email.html")
        audit.info("admin=%s sent password reset to user=%s", actor.pk, user.pk)

    def delete_user(self, actor, pk) -> str:
        user = self._editable(actor, pk, "delete your own account here")
        self._guard_last_admin(user)
        username = user.get_username()
        self.users.delete(user)
        audit.info("admin=%s deleted user=%s (%s)", actor.pk, pk, username)
        return username

    # Rules -------------------------------------------------------------- #
    def _editable(self, actor, pk, action: str):
        user = self.get_user(pk)
        if str(user.pk) == str(actor.pk):
            raise BusinessRuleError(f"You can't {action}.")
        return user

    def _guard_last_admin(self, user) -> None:
        if user.profile.role == Role.ADMIN and user.is_active and self.users.active_admin_count() <= 1:
            raise BusinessRuleError("There must always be at least one active admin.")
