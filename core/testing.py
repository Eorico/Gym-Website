"""Test helpers.

MongoDB (standalone) has no transactions, so Django flushes the test database
after every test instead of rolling back. ``SeededTestCase`` restores the
seed data (lesson catalogue, starter foods) and clears the cache per test.
"""

from django.core.cache import cache
from django.test import TestCase

from core.cache import MongoCounterStore


class SeededTestCase(TestCase):
    def setUp(self):
        super().setUp()
        from lessons.models import Category, Exercise
        from lessons.seed import seed_catalog
        from nutrition.models import FoodItem
        from nutrition.seed import seed_foods

        cache.clear()
        MongoCounterStore().clear()  # rate-limit counters are not a Django model, so not flushed
        seed_catalog(Category, Exercise)
        seed_foods(FoodItem)
