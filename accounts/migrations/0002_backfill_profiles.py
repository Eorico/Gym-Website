"""Give every pre-existing user a profile (superusers become admins)."""

from django.conf import settings
from django.db import migrations


def backfill(apps, schema_editor):
    User = apps.get_model(*settings.AUTH_USER_MODEL.split("."))
    Profile = apps.get_model("accounts", "Profile")
    existing = set(Profile.objects.values_list("user_id", flat=True))
    for user in User.objects.all():
        if user.pk not in existing:
            Profile.objects.create(user=user, role="admin" if user.is_superuser else "member")


class Migration(migrations.Migration):
    dependencies = [("accounts", "0001_initial"), migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [migrations.RunPython(backfill, migrations.RunPython.noop)]
