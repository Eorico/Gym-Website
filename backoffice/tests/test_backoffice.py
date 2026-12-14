import os
from unittest import mock

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.management import call_command
from django.urls import reverse

from accounts.rbac import Perm, Role, has_perm
from core.testing import SeededTestCase

User = get_user_model()
PASSWORD = "Sup3r-Secret!"


def make_user(username, role=Role.MEMBER, **extra):
    user = User.objects.create_user(username, f"{username}@example.com", PASSWORD, **extra)
    user.profile.role = role
    user.profile.save()
    return user


class RbacTests(SeededTestCase):
    def setUp(self):
        super().setUp()
        self.admin = make_user("boss", Role.ADMIN)
        self.member = make_user("ana")

    def test_permission_matrix(self):
        self.assertTrue(has_perm(self.admin, Perm.MANAGE_USERS))
        self.assertFalse(has_perm(self.admin, Perm.USE_MEMBER_APP))
        self.assertTrue(has_perm(self.member, Perm.USE_MEMBER_APP))
        self.assertFalse(has_perm(self.member, Perm.VIEW_ADMIN))

    def test_admin_login_lands_on_admin_dashboard(self):
        response = self.client.post(reverse("accounts:login"), {"identifier": "boss", "password": PASSWORD})
        self.assertRedirects(response, reverse("backoffice:dashboard"))

    def test_member_login_lands_on_member_dashboard(self):
        response = self.client.post(reverse("accounts:login"), {"identifier": "ana", "password": PASSWORD})
        self.assertRedirects(response, reverse("pages:dashboard"))

    def test_member_gets_403_in_admin_area(self):
        self.client.force_login(self.member)
        for url in (reverse("backoffice:dashboard"), reverse("backoffice:users"),
                    reverse("backoffice:user", kwargs={"pk": self.admin.pk})):
            self.assertEqual(self.client.get(url).status_code, 403)
        response = self.client.post(reverse("backoffice:user", kwargs={"pk": self.admin.pk}), {"action": "delete"})
        self.assertEqual(response.status_code, 403)
        self.assertTrue(User.objects.filter(pk=self.admin.pk).exists())

    def test_admin_is_sent_to_admin_home_from_member_pages(self):
        self.client.force_login(self.admin)
        self.assertRedirects(self.client.get(reverse("pages:dashboard")), reverse("backoffice:dashboard"))
        self.assertEqual(self.client.get(reverse("accounts:profile")).status_code, 200)

    def test_admin_pages_render(self):
        self.client.force_login(self.admin)
        for url in (reverse("backoffice:dashboard"), reverse("backoffice:users") + "?q=ana&plan=free",
                    reverse("backoffice:subscriptions"), reverse("backoffice:user", kwargs={"pk": self.member.pk}),
                    reverse("backoffice:sprite", kwargs={"pk": self.member.pk})):
            with self.subTest(url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_user_list_search(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("backoffice:users"), {"q": "ana"})
        self.assertEqual([u.username for u in response.context["page_obj"]], ["ana"])


class ManageUserTests(SeededTestCase):
    def setUp(self):
        super().setUp()
        self.admin = make_user("boss", Role.ADMIN)
        self.member = make_user("ana")
        self.client.force_login(self.admin)

    def act(self, user, **data):
        return self.client.post(reverse("backoffice:user", kwargs={"pk": user.pk}), data)

    def test_deactivate_and_activate(self):
        self.act(self.member, action="deactivate")
        self.member.refresh_from_db()
        self.assertFalse(self.member.is_active)
        self.client.logout()
        response = self.client.post(reverse("accounts:login"), {"identifier": "ana", "password": PASSWORD})
        self.assertNotIn("_auth_user_id", self.client.session)
        self.client.force_login(self.admin)
        self.act(self.member, action="activate")
        self.member.refresh_from_db()
        self.assertTrue(self.member.is_active)

    def test_change_role_and_plan(self):
        self.act(self.member, action="plan", plan="vip")
        self.act(self.member, action="role", role="admin")
        self.member.refresh_from_db()
        self.assertEqual(self.member.profile.plan, "vip")
        self.assertEqual(self.member.profile.role, "admin")

    def test_admin_cannot_lock_themselves_out(self):
        self.act(self.admin, action="deactivate")
        self.act(self.admin, action="role", role="member")
        self.act(self.admin, action="delete")
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)
        self.assertEqual(self.admin.profile.role, "admin")

    def test_last_admin_is_protected(self):
        other_admin = make_user("boss2", Role.ADMIN)
        self.act(other_admin, action="role", role="member")  # allowed: boss is still admin
        other_admin.refresh_from_db()
        self.assertEqual(other_admin.profile.role, "member")
        self.assertEqual(User.objects.filter(profile__role="admin", is_active=True).count(), 1)

    def test_send_reset_and_delete(self):
        self.act(self.member, action="reset")
        self.assertEqual(len(mail.outbox), 1)
        response = self.act(self.member, action="delete")
        self.assertRedirects(response, reverse("backoffice:users"))
        self.assertFalse(User.objects.filter(username="ana").exists())


class CreateAdminCommandTests(SeededTestCase):
    def test_creates_admin_from_env_password(self):
        with mock.patch.dict(os.environ, {"ADMIN_PASSWORD": "Coach-Pixel-2026!"}):
            call_command("create_admin", username="coach", email="coach@example.com", stdout=open(os.devnull, "w"))
        user = User.objects.get(username="coach")
        self.assertEqual(user.profile.role, "admin")
        self.assertTrue(user.check_password("Coach-Pixel-2026!"))
