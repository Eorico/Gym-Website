from django.contrib.auth import get_user_model
from django.core.cache import cache
from core.testing import SeededTestCase
from django.test import TestCase
from django.urls import reverse

from lessons.models import Category, Exercise
from workouts.models import Workout

User = get_user_model()


class LessonTests(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()
        self.alice = User.objects.create_user("alice", "a@example.com", "Sup3r-Secret!")
        self.bob = User.objects.create_user("bob", "b@example.com", "Sup3r-Secret!")
        self.exercise = Exercise.objects.select_related("category").first()

    def test_seeded_catalog(self):
        self.assertEqual(Category.objects.count(), 6)
        self.assertEqual(Exercise.objects.count(), 36)

    def test_progress_is_per_user(self):
        self.client.force_login(self.alice)
        self.client.post(reverse("lessons:toggle", kwargs={"pk": self.exercise.pk, "flag": "completed"}))
        response = self.client.get(reverse("lessons:index"))
        self.assertEqual(response.context["completed"], 1)
        self.client.force_login(self.bob)
        response = self.client.get(reverse("lessons:index"))
        self.assertEqual(response.context["completed"], 0)

    def test_pages_render(self):
        self.client.force_login(self.alice)
        self.assertEqual(self.client.get(self.exercise.category.get_absolute_url()).status_code, 200)
        self.assertEqual(self.client.get(self.exercise.get_absolute_url()).status_code, 200)
        self.assertEqual(self.client.get("/app/lessons/nope/").status_code, 404)

    def test_add_lesson_to_quick_workout(self):
        self.client.force_login(self.alice)
        self.client.post(reverse("workouts:add_from_lesson", kwargs={"exercise_id": self.exercise.pk}))
        workout = Workout.objects.get(user=self.alice)
        self.assertEqual(workout.items.get().exercise, self.exercise)

    def test_cannot_add_lesson_to_someone_elses_workout(self):
        bobs = Workout.objects.create(user=self.bob, name="Bob's")
        self.client.force_login(self.alice)
        response = self.client.post(reverse("workouts:add_from_lesson", kwargs={"exercise_id": self.exercise.pk}),
                                    {"workout": bobs.pk})
        self.assertEqual(response.status_code, 404)
        self.assertEqual(bobs.items.count(), 0)
