import logging

from django.conf import settings
from django.contrib.auth import authenticate, login
from django.core.files.base import ContentFile
from django.db import transaction
from django.utils import timezone

from core.cache import CacheManager, LoginAttemptTracker
from core.exceptions import BusinessRuleError
from core.services import BaseService
from core.utils.http import get_client_ip
from core.utils.images import ImageUploadValidator, center_square
from core.utils.pixelate import PixelArtConfig, PixelArtConverter
from core.utils.sprites import PixelAvatarGenerator

from .plans import DEFAULT_PLAN, PLAN_BY_CODE
from .repositories import ProfileRepository, UserRepository

logger = logging.getLogger("gym")
INVALID_LOGIN = "Invalid username/email or password."


class RegistrationService(BaseService):
    def __init__(self, users: UserRepository | None = None, profiles: ProfileRepository | None = None):
        self.users = users or UserRepository()
        self.profiles = profiles or ProfileRepository()

    @transaction.atomic
    def register(self, *, username: str, email: str, password: str, display_name: str = ""):
        if self.users.username_taken(username):
            raise BusinessRuleError("That username is already taken.")
        if self.users.email_taken(email):
            raise BusinessRuleError("An account with that email already exists.")
        user = self.users.create_user(username=username, email=email.lower(), password=password)
        self.profiles.update(self.profiles.for_user(user), display_name=display_name)
        logger.info("New account registered: user_id=%s", user.pk)
        return user


class AuthService(BaseService):
    """Authenticates with brute-force protection (per username + IP lockout)."""

    def __init__(self, tracker: LoginAttemptTracker | None = None):
        self.tracker = tracker or LoginAttemptTracker()

    def login(self, request, identifier: str, password: str, remember: bool = False):
        key = f"{identifier.strip().lower()}|{get_client_ip(request)}"
        if self.tracker.is_locked(key):
            minutes = settings.LOGIN_LOCKOUT_SECONDS // 60
            raise BusinessRuleError(f"Too many failed attempts. Try again in {minutes} minutes.")
        user = authenticate(request, username=identifier.strip(), password=password)
        if user is None:
            self.tracker.register_failure(key)
            logger.warning("Failed login for identifier=%r", identifier[:150])
            raise BusinessRuleError(INVALID_LOGIN)
        self.tracker.reset(key)
        login(request, user)  # rotates the session key (prevents session fixation)
        request.session.set_expiry(None if remember else 0)
        return user


class ProfileService(BaseService):
    AVATAR_CONFIG = PixelArtConfig(grid_width=32, scale=8)  # a true 32x32 pixel avatar

    def __init__(self, profiles: ProfileRepository | None = None, users: UserRepository | None = None,
                 cache: CacheManager | None = None):
        self.profiles = profiles or ProfileRepository()
        self.users = users or UserRepository()
        self.cache = cache or CacheManager("profile")
        self.converter = PixelArtConverter(self.AVATAR_CONFIG)
        self.sprites = PixelAvatarGenerator()

    def get(self, user):
        return self.profiles.for_user(user)

    @transaction.atomic
    def update_details(self, user, *, display_name: str, email: str):
        if self.users.email_taken(email, exclude_pk=user.pk):
            raise BusinessRuleError("An account with that email already exists.")
        self.users.update(user, email=email.lower())
        profile = self.profiles.update(self.get(user), display_name=display_name)
        self.cache.invalidate_user(user.pk)
        return profile

    def set_avatar(self, user, upload):
        image = ImageUploadValidator(settings.MAX_AVATAR_UPLOAD_BYTES)(upload)
        png = self.converter.to_png_bytes(center_square(image.convert("RGBA")).resize((256, 256)))
        profile = self.get(user)
        old = profile.avatar.name if profile.avatar else None
        profile.avatar.save("avatar.png", ContentFile(png), save=True)  # re-encoded: strips EXIF/payloads
        if old:
            profile.avatar.storage.delete(old)
        return profile

    def remove_avatar(self, user):
        profile = self.get(user)
        if profile.avatar:
            profile.avatar.delete(save=True)
        return profile

    def sprite_png(self, user) -> bytes:
        return self.cache.get_or_set(self.cache.key("sprite", user.pk),
                                     lambda: self.sprites.generate_png(f"{user.pk}:{user.get_username()}"),
                                     timeout=60 * 60 * 24)


class SubscriptionService(BaseService):
    """Mock subscriptions: switches the plan on the profile, no payment involved."""

    def __init__(self, profiles: ProfileRepository | None = None):
        self.profiles = profiles or ProfileRepository()

    def subscribe(self, user, plan_code: str):
        if plan_code not in PLAN_BY_CODE:
            raise BusinessRuleError("Unknown plan.")
        profile = self.profiles.for_user(user)
        started = None if plan_code == DEFAULT_PLAN else timezone.now()
        return self.profiles.update(profile, plan=plan_code, plan_started_at=started)

    def cancel(self, user):
        return self.subscribe(user, DEFAULT_PLAN)
