import uuid

from django.conf import settings
from django.db import models
from django.urls import reverse

from core.models import TimeStampedModel

from .plans import DEFAULT_PLAN, PLAN_BY_CODE, PLAN_CHOICES
from .rbac import Role


def avatar_upload_path(instance, filename: str) -> str:
    # Never trust the client's filename.
    return f"avatars/{instance.user_id}/{uuid.uuid4().hex}.png"


class Profile(TimeStampedModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    display_name = models.CharField(max_length=60, blank=True)
    avatar = models.ImageField(upload_to=avatar_upload_path, blank=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.MEMBER, db_index=True)
    plan = models.CharField(max_length=20, choices=PLAN_CHOICES, default=DEFAULT_PLAN, db_index=True)
    plan_started_at = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:
        return self.name

    @property
    def name(self) -> str:
        return self.display_name or self.user.get_username()

    @property
    def avatar_url(self) -> str:
        return self.avatar.url if self.avatar else reverse("accounts:sprite")

    @property
    def admin_avatar_url(self) -> str:
        """Avatar URL usable on admin pages (where the viewer is not this user)."""
        return self.avatar.url if self.avatar else reverse("backoffice:sprite", kwargs={"pk": self.user_id})

    @property
    def is_admin(self) -> bool:
        return self.role == Role.ADMIN

    @property
    def plan_info(self):
        return PLAN_BY_CODE[self.plan]
