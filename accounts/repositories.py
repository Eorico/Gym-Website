from django.contrib.auth import get_user_model

from core.repositories import BaseRepository

from .models import Profile


class UserRepository(BaseRepository):
    model = get_user_model()

    def email_taken(self, email: str, exclude_pk=None) -> bool:
        queryset = self.get_queryset().filter(email__iexact=email)
        if exclude_pk is not None:
            queryset = queryset.exclude(pk=exclude_pk)
        return queryset.exists()

    def username_taken(self, username: str) -> bool:
        return self.get_queryset().filter(username__iexact=username).exists()

    def create_user(self, username: str, email: str, password: str):
        return self.model._default_manager.create_user(username=username, email=email, password=password)


class ProfileRepository(BaseRepository[Profile]):
    model = Profile

    def for_user(self, user) -> Profile:
        profile, _ = self.model.objects.get_or_create(user=user)
        return profile
