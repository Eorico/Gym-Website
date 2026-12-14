"""Create (or promote) an admin account for the in-app admin dashboard.

    python manage.py create_admin --username boss --email boss@example.com

The password is read from the ADMIN_PASSWORD environment variable or asked
interactively; it is never accepted on the command line (shell history).
"""

import getpass
import os

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError

from accounts.models import Profile
from accounts.rbac import Role


class Command(BaseCommand):
    help = "Create or promote an admin account (role=admin)."

    def add_arguments(self, parser):
        parser.add_argument("--username", default=os.getenv("ADMIN_USERNAME", "admin"))
        parser.add_argument("--email", default=os.getenv("ADMIN_EMAIL", ""))
        parser.add_argument("--if-missing", action="store_true",
                            help="Do nothing if the user already exists (safe for build scripts).")

    def handle(self, *args, username: str, email: str, if_missing: bool, **options):
        users = get_user_model()._default_manager
        user = users.filter(username__iexact=username).first()
        if user and if_missing:
            self.stdout.write(f"Admin '{username}' already exists; nothing to do.")
            return
        if user is None:
            password = os.getenv("ADMIN_PASSWORD") or self._ask_password()
            candidate = get_user_model()(username=username, email=email)
            try:
                validate_password(password, candidate)
            except ValidationError as error:
                raise CommandError(" ".join(error.messages)) from error
            user = users.create_user(username=username, email=email.lower(), password=password)
        profile, _ = Profile.objects.get_or_create(user=user)
        profile.role = Role.ADMIN
        profile.display_name = profile.display_name or "Head Coach"
        profile.save()
        self.stdout.write(self.style.SUCCESS(f"'{username}' is an admin."))

    def _ask_password(self) -> str:
        first = getpass.getpass("Admin password: ")
        if first != getpass.getpass("Repeat password: "):
            raise CommandError("Passwords do not match.")
        return first
