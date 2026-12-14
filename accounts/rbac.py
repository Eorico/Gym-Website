"""Role-based access control.

Each user has one role (stored on their Profile). A role grants a fixed set of
permissions; views ask for a *permission*, never for a role, so roles can be
reshaped without touching views (Open/Closed).
"""

from enum import StrEnum

from django.db import models


class Role(models.TextChoices):
    MEMBER = "member", "Member"
    ADMIN = "admin", "Admin"


class Perm(StrEnum):
    USE_MEMBER_APP = "app.use"            # lessons, plans, workouts, food planner
    VIEW_ADMIN = "admin.view"             # admin dashboard
    VIEW_USERS = "users.view"
    MANAGE_USERS = "users.manage"         # activate/deactivate, change role/plan, delete
    VIEW_SUBSCRIPTIONS = "subscriptions.view"


ROLE_PERMISSIONS: dict[str, frozenset[Perm]] = {
    Role.MEMBER: frozenset({Perm.USE_MEMBER_APP}),
    Role.ADMIN: frozenset({Perm.VIEW_ADMIN, Perm.VIEW_USERS, Perm.MANAGE_USERS, Perm.VIEW_SUBSCRIPTIONS}),
}

HOME_URL_BY_ROLE = {Role.MEMBER: "pages:dashboard", Role.ADMIN: "backoffice:dashboard"}


def role_of(user) -> str:
    if not getattr(user, "is_authenticated", False):
        return ""
    profile = getattr(user, "profile", None)
    return profile.role if profile is not None else Role.MEMBER


def has_perm(user, perm: Perm) -> bool:
    if not getattr(user, "is_authenticated", False) or not user.is_active:
        return False
    return perm in ROLE_PERMISSIONS.get(role_of(user), frozenset())


def home_url_name(user) -> str:
    return HOME_URL_BY_ROLE.get(role_of(user), "pages:dashboard")
