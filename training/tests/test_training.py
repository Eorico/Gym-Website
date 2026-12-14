from django.contrib.auth import get_user_model
from core.testing import SeededTestCase
from django.test import TestCase
from django.urls import reverse

from training.models import TrainingPlan

User = get_user_model()


class TrainingPlanTests(SeededTestCase):
    def setUp(self):
        super().setUp()
        self.alice = User.objects.create_user("alice", "a@example.com", "Sup3r-Secret!")
        self.bob = User.objects.create_user("bob", "b@example.com", "Sup3r-Secret!")
        self.client.force_login(self.alice)

    def test_create_plan_and_add_days(self):
        self.client.post(reverse("training:create"), {"name": "PPL <b>split</b>", "goal": "muscle",
                                                      "level": "beginner", "weeks": 8})
        plan = TrainingPlan.objects.get(user=self.alice)
        self.assertEqual(plan.name, "PPL split")  # HTML stripped
        self.client.post(plan.get_absolute_url(), {"weekday": 0, "focus": "Push"})
        response = self.client.post(plan.get_absolute_url(), {"weekday": 0, "focus": "Again"})
        self.assertContains(response, "already has a session")
        self.assertEqual(plan.days.count(), 1)

    def test_other_users_plan_is_404(self):
        bobs = TrainingPlan.objects.create(user=self.bob, name="Bob plan")
        self.assertEqual(self.client.get(bobs.get_absolute_url()).status_code, 404)
        self.assertEqual(self.client.post(reverse("training:delete", kwargs={"pk": bobs.pk})).status_code, 404)
        self.assertTrue(TrainingPlan.objects.filter(pk=bobs.pk).exists())

    def test_delete_requires_post(self):
        plan = TrainingPlan.objects.create(user=self.alice, name="Mine")
        self.assertEqual(self.client.get(reverse("training:delete", kwargs={"pk": plan.pk})).status_code, 405)
