from decimal import Decimal

from django.contrib.auth import get_user_model
from core.testing import SeededTestCase
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django.utils import timezone

from nutrition.calculator import MacroCalculator
from nutrition.models import FoodItem, MealEntry

User = get_user_model()


class CalculatorTests(SimpleTestCase):
    def test_portion_macros(self):
        food = FoodItem(name="Rice", kcal=Decimal("130"), protein=Decimal("2.7"), carbs=Decimal("28"), fat=Decimal("0.3"))
        macros = MacroCalculator.for_portion(food, Decimal("250"))
        self.assertEqual(macros.kcal, Decimal("325"))
        self.assertEqual(macros.rounded().carbs, Decimal("70"))


class PlannerTests(SeededTestCase):
    def setUp(self):
        super().setUp()
        self.alice = User.objects.create_user("alice", "a@example.com", "Sup3r-Secret!")
        self.bob = User.objects.create_user("bob", "b@example.com", "Sup3r-Secret!")
        self.client.force_login(self.alice)
        self.chicken = FoodItem.objects.get(name="Chicken breast (cooked)")

    def test_log_food_updates_totals(self):
        today = timezone.localdate().isoformat()
        self.client.post(reverse("nutrition:planner"), {"action": "entry", "date": today, "meal": "lunch",
                                                        "food": self.chicken.pk, "grams": "200"})
        response = self.client.get(reverse("nutrition:planner"), {"date": today})
        self.assertEqual(response.context["summary"].totals.kcal, Decimal("330"))
        self.assertEqual(response.context["summary"].totals.protein, Decimal("62"))

    def test_custom_foods_are_private(self):
        secret = FoodItem.objects.create(owner=self.bob, name="Bob shake", kcal=1, protein=1, carbs=1, fat=1)
        response = self.client.post(reverse("nutrition:planner"), {"action": "entry", "meal": "lunch",
                                                                   "food": secret.pk, "grams": "100"})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(MealEntry.objects.filter(user=self.alice).exists())
        self.assertEqual(self.client.post(reverse("nutrition:food_delete", kwargs={"pk": secret.pk})).status_code, 404)

    def test_bad_date_falls_back_to_today(self):
        response = self.client.get(reverse("nutrition:planner"), {"date": "2024-99-99"})
        self.assertEqual(response.context["date"], timezone.localdate())
