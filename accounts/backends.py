from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.db.models import Q


class EmailOrUsernameBackend(ModelBackend):
    """Sign in with either username or email (both case-insensitive)."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None or password is None:
            return None
        user_model = get_user_model()
        user = user_model._default_manager.filter(
            Q(username__iexact=username) | Q(email__iexact=username)
        ).order_by("pk").first()
        if user is None:
            user_model().set_password(password)  # equalise timing to resist user enumeration
            return None
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
