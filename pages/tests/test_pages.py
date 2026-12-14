from django.contrib.auth import get_user_model
from django.core.cache import cache
from core.testing import SeededTestCase
from django.test import TestCase
from django.urls import reverse

from pages.models import ContactMessage


class PagesTests(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def test_home_renders_public(self):
        response = self.client.get(reverse("pages:home"))
        self.assertContains(response, "START YOUR")

    def test_contact_stores_sanitised_message(self):
        self.client.post(reverse("pages:contact"), {"name": "<script>x</script>Ana", "email": "a@example.com",
                                                    "message": "Hi <b>there</b>"})
        message = ContactMessage.objects.get()
        self.assertEqual(message.name, "xAna")
        self.assertEqual(message.message, "Hi there")

    def test_dashboard_for_user(self):
        user = get_user_model().objects.create_user("ana", "ana@example.com", "Sup3r-Secret!")
        self.client.force_login(user)
        response = self.client.get(reverse("pages:dashboard"))
        self.assertContains(response, "Welcome back")
        self.assertEqual(response.context["stats"].lessons_total, 36)

    def test_custom_404(self):
        self.assertContains(self.client.get("/definitely-missing/"), "Level not found", status_code=404)


class SmokeTests(SeededTestCase):
    """Every page renders (catches template errors) for guests and signed-in users."""

    PUBLIC = ["pages:home", "accounts:login", "accounts:signup", "accounts:password_reset",
              "accounts:password_reset_done", "accounts:password_reset_complete"]
    PRIVATE = ["pages:dashboard", "lessons:index", "training:list", "training:create", "workouts:list",
               "workouts:create", "nutrition:planner", "accounts:profile", "accounts:subscription",
               "accounts:password_change"]

    def setUp(self):
        super().setUp()
        cache.clear()

    def test_public_pages(self):
        for name in self.PUBLIC:
            with self.subTest(name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_private_pages_with_data(self):
        from training.models import TrainingPlan
        from workouts.models import Workout

        user = get_user_model().objects.create_user("ana", "ana@example.com", "Sup3r-Secret!")
        self.client.force_login(user)
        plan = TrainingPlan.objects.create(user=user, name="Plan")
        plan.days.create(weekday=2, focus="Legs")
        workout = Workout.objects.create(user=user, name="W")
        workout.items.create(name="Squat")
        urls = [reverse(name) for name in self.PRIVATE] + [
            plan.get_absolute_url(), reverse("training:update", kwargs={"pk": plan.pk}),
            workout.get_absolute_url(), reverse("workouts:update", kwargs={"pk": workout.pk}),
            "/app/lessons/full-body/", "/app/lessons/abs/planks/",
        ]
        for url in urls:
            with self.subTest(url):
                self.assertEqual(self.client.get(url).status_code, 200)
