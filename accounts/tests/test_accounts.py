from io import BytesIO

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from core.testing import SeededTestCase
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

PASSWORD = "Sup3r-Secret!"
User = get_user_model()


class SignupLoginTests(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def test_signup_creates_user_profile_and_logs_in(self):
        response = self.client.post(reverse("accounts:signup"), {
            "username": "ico", "display_name": "Ico", "email": "ICO@Example.com",
            "password1": PASSWORD, "password2": PASSWORD,
        })
        self.assertRedirects(response, reverse("pages:dashboard"))
        user = User.objects.get(username="ico")
        self.assertEqual(user.email, "ico@example.com")
        self.assertEqual(user.profile.name, "Ico")
        self.assertEqual(user.profile.plan, "free")

    def test_signup_rejects_duplicate_email_and_weak_password(self):
        User.objects.create_user("taken", "taken@example.com", PASSWORD)
        response = self.client.post(reverse("accounts:signup"), {
            "username": "new", "email": "Taken@example.com", "password1": PASSWORD, "password2": PASSWORD})
        self.assertContains(response, "already exists", status_code=200)
        response = self.client.post(reverse("accounts:signup"), {
            "username": "new2", "email": "n@example.com", "password1": "12345678", "password2": "12345678"})
        self.assertFalse(User.objects.filter(username="new2").exists())

    def test_login_with_email_and_safe_next(self):
        User.objects.create_user("bob", "bob@example.com", PASSWORD)
        response = self.client.post(reverse("accounts:login"),
                                    {"identifier": "BOB@example.com", "password": PASSWORD,
                                     "next": "https://evil.example.com/"})
        self.assertRedirects(response, reverse("pages:dashboard"))

    @override_settings(LOGIN_MAX_ATTEMPTS=3, RATE_LIMITS={})
    def test_lockout_after_failed_attempts(self):
        User.objects.create_user("bob", "bob@example.com", PASSWORD)
        for _ in range(3):
            self.client.post(reverse("accounts:login"), {"identifier": "bob", "password": "wrong"})
        response = self.client.post(reverse("accounts:login"), {"identifier": "bob", "password": PASSWORD})
        self.assertContains(response, "Too many failed attempts")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_requires_post(self):
        user = User.objects.create_user("bob", "bob@example.com", PASSWORD)
        self.client.force_login(user)
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)
        self.client.post(reverse("accounts:logout"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_app_pages_require_login(self):
        response = self.client.get(reverse("pages:dashboard"))
        self.assertRedirects(response, f"{reverse('accounts:login')}?next={reverse('pages:dashboard')}")


class PasswordResetTests(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def test_reset_email_sent_only_for_known_address_same_response(self):
        User.objects.create_user("bob", "bob@example.com", PASSWORD)
        known = self.client.post(reverse("accounts:password_reset"), {"email": "bob@example.com"})
        unknown = self.client.post(reverse("accounts:password_reset"), {"email": "nobody@example.com"})
        self.assertRedirects(known, reverse("accounts:password_reset_done"))
        self.assertRedirects(unknown, reverse("accounts:password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("/accounts/reset/", mail.outbox[0].body)


class ProfileAndSubscriptionTests(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()
        self.user = User.objects.create_user("bob", "bob@example.com", PASSWORD)
        self.client.force_login(self.user)

    def _upload(self, fmt="PNG", content_type="image/png"):
        buffer = BytesIO()
        Image.new("RGB", (300, 200), (200, 30, 30)).save(buffer, format=fmt)
        return SimpleUploadedFile("me.png", buffer.getvalue(), content_type=content_type)

    def test_avatar_upload_is_pixelated_png(self):
        with self.settings(MEDIA_ROOT=self._tmp()):
            self.client.post(reverse("accounts:profile"), {"action": "avatar", "avatar": self._upload()})
            self.user.profile.refresh_from_db()
            with Image.open(self.user.profile.avatar.path) as image:
                self.assertEqual(image.size, (256, 256))
                self.assertEqual(image.format, "PNG")

    def test_non_image_upload_rejected(self):
        fake = SimpleUploadedFile("x.png", b"<?php echo 'hi'; ?>", content_type="image/png")
        response = self.client.post(reverse("accounts:profile"), {"action": "avatar", "avatar": fake})
        self.assertContains(response, "not a valid image")

    def test_sprite_served_as_png(self):
        response = self.client.get(reverse("accounts:sprite"))
        self.assertEqual(response["Content-Type"], "image/png")

    def test_profile_and_subscription_pages_render(self):
        self.assertContains(self.client.get(reverse("accounts:subscription")), "Current plan")
        self.assertContains(self.client.get(reverse("accounts:profile")), "Pixelate")
        self.assertEqual(self.client.get(reverse("accounts:password_change")).status_code, 200)

    def test_mock_subscribe_and_unknown_plan(self):
        self.client.post(reverse("accounts:subscription"), {"plan": "vip"})
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.plan, "vip")
        self.client.post(reverse("accounts:subscription"), {"plan": "hacker"})
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.plan, "vip")

    def _tmp(self):
        import tempfile
        return tempfile.mkdtemp()
