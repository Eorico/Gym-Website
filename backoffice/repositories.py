import datetime as dt

from django.contrib.auth import get_user_model
from django.db.models import Q

from accounts.models import Profile
from core.repositories import BaseRepository


class ManagedUserRepository(BaseRepository):
    """User queries for the admin area (always joined with the profile)."""

    model = get_user_model()
    default_ordering = ("-date_joined",)

    def get_queryset(self):
        return super().get_queryset().select_related("profile")

    def search(self, *, query: str = "", role: str = "", plan: str = "", status: str = ""):
        queryset = self.get_queryset()
        if query:
            queryset = queryset.filter(Q(username__icontains=query) | Q(email__icontains=query)
                                       | Q(profile__display_name__icontains=query))
        if role:
            queryset = queryset.filter(profile__role=role)
        if plan:
            queryset = queryset.filter(profile__plan=plan)
        if status == "active":
            queryset = queryset.filter(is_active=True)
        elif status == "inactive":
            queryset = queryset.filter(is_active=False)
        return queryset

    def joined_since(self, since: dt.datetime) -> int:
        return self.get_queryset().filter(date_joined__gte=since).count()

    def active_admin_count(self) -> int:
        return self.get_queryset().filter(is_active=True, profile__role="admin").count()


class ProfileStatsRepository(BaseRepository[Profile]):
    model = Profile

    def count_by(self, field: str, value: str) -> int:
        return self.get_queryset().filter(**{field: value}).count()
