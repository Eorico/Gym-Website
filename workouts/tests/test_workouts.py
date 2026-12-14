from django.contrib.auth import get_user_model
from core.testing import SeededTestCase
from django.test import TestCase
from django.urls import reverse

from workouts.models import Workout

User = get_user_model()


class WorkoutTests(SeededTestCase):
    def setUp(self):
        super().setUp()
        self.alice = User.objects.create_user("alice", "a@example.com", "Sup3r-Secret!")
        self.bob = User.objects.create_user("bob", "b@example.com", "Sup3r-Secret!")
        self.client.force_login(self.alice)

    def test_add_toggle_and_delete_item(self):
        workout = Workout.objects.create(user=self.alice, name="Leg day")
        self.client.post(workout.get_absolute_url(), {"name": "Squat", "sets": 5, "reps": 5, "rest_seconds": 120})
        item = workout.items.get()
        self.client.post(reverse("workouts:item_toggle", kwargs={"pk": item.pk}))
        item.refresh_from_db()
        self.assertTrue(item.done)
        self.client.post(reverse("workouts:item_delete", kwargs={"pk": item.pk}))
        self.assertFalse(workout.items.exists())

    def test_cannot_touch_other_users_items(self):
        bobs = Workout.objects.create(user=self.bob, name="Bob")
        item = bobs.items.create(name="Curl")
        self.assertEqual(self.client.post(reverse("workouts:item_toggle", kwargs={"pk": item.pk})).status_code, 404)
        self.assertEqual(self.client.post(bobs.get_absolute_url(), {"name": "x", "sets": 1, "reps": 1,
                                                                    "rest_seconds": 1}).status_code, 404)
