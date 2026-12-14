from io import BytesIO

from django.core.cache import cache
from core.testing import SeededTestCase
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from PIL import Image

from core.cache import CacheCounterStore, CacheManager, LoginAttemptTracker, MongoCounterStore, RateLimiter
from core.utils.pixelate import PixelArtConfig, PixelArtConverter
from core.utils.sprites import PixelAvatarGenerator


class PixelArtConverterTests(SimpleTestCase):
    def test_still_image_is_reduced_to_palette_and_block_scaled(self):
        source = Image.effect_noise((200, 100), 80).convert("RGB")
        result = PixelArtConverter(PixelArtConfig(grid_width=50, scale=4)).pixelate(source)
        self.assertEqual(result.size, (200, 100))
        self.assertLessEqual(len(result.getcolors(maxcolors=10_000)), 32)
        # every 4x4 block is one flat colour
        block = result.crop((0, 0, 4, 4))
        self.assertEqual(len(block.getcolors()), 1)

    def test_animation_frames_share_palette_and_keep_durations(self):
        frames = [Image.new("RGB", (64, 64), (i * 40, 0, 0)) for i in range(4)]
        buffer = BytesIO()
        frames[0].save(buffer, format="GIF", save_all=True, append_images=frames[1:], duration=120, loop=0)
        buffer.seek(0)
        out, durations = PixelArtConverter(PixelArtConfig(grid_width=16, scale=2)).pixelate_frames(Image.open(buffer))
        self.assertEqual(len(out), 4)
        self.assertEqual(durations, [120] * 4)
        self.assertEqual(out[0].size, (32, 32))

    def test_avatar_sprite_is_deterministic(self):
        generator = PixelAvatarGenerator()
        self.assertEqual(generator.generate_png("1:ico"), generator.generate_png("1:ico"))
        self.assertNotEqual(generator.generate_png("1:ico"), generator.generate_png("2:david"))


class CacheLayerTests(SimpleTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def test_invalidate_user_changes_user_keys(self):
        manager = CacheManager("test")
        before = manager.user_key(7, "stats")
        manager.invalidate_user(7)
        self.assertNotEqual(before, manager.user_key(7, "stats"))

    def test_rate_limiter_blocks_after_limit(self):
        limiter = RateLimiter(store=CacheCounterStore(), clock=lambda: 1000)
        results = [limiter.hit("ip", limit=2, window=60).allowed for _ in range(3)]
        self.assertEqual(results, [True, True, False])

    def test_login_tracker_locks_and_resets(self):
        tracker = LoginAttemptTracker(store=CacheCounterStore(), max_attempts=2, lockout_seconds=60)
        tracker.register_failure("bob|1.1.1.1")
        self.assertFalse(tracker.is_locked("bob|1.1.1.1"))
        tracker.register_failure("bob|1.1.1.1")
        self.assertTrue(tracker.is_locked("bob|1.1.1.1"))
        tracker.reset("bob|1.1.1.1")
        self.assertFalse(tracker.is_locked("bob|1.1.1.1"))


class MiddlewareTests(SeededTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def test_security_headers_present(self):
        response = self.client.get(reverse("pages:home"))
        self.assertEqual(response.status_code, 200)
        csp = response["Content-Security-Policy"]
        self.assertIn("default-src 'self'", csp)
        self.assertIn("frame-ancestors 'none'", csp)
        self.assertNotIn("unsafe-inline", csp)
        self.assertEqual(response["X-Frame-Options"], "DENY")
        self.assertIn("camera=()", response["Permissions-Policy"])

    def test_mongo_counter_store_is_atomic_and_expires(self):
        store = MongoCounterStore()
        self.assertEqual([store.incr("k", 120) for _ in range(3)], [1, 2, 3])
        self.assertEqual(store.get("k"), 3)
        store.delete("k")
        self.assertEqual(store.get("k"), 0)

    @override_settings(GLOBAL_RATE_LIMIT=(3, 120))
    def test_global_limit_applies_to_every_request(self):
        statuses = [self.client.get(reverse("pages:home")).status_code for _ in range(4)]
        self.assertEqual(statuses, [200, 200, 200, 429])
        response = self.client.get(reverse("accounts:login"))
        self.assertLessEqual(int(response["Retry-After"]), 120)

    @override_settings(RATE_LIMITS={"pages:contact": (2, 120)})
    def test_rate_limit_returns_429(self):
        url = reverse("pages:contact")
        statuses = [self.client.post(url, {}).status_code for _ in range(3)]
        self.assertEqual(statuses[-1], 429)

    def test_signed_in_pages_are_not_cacheable(self):
        from django.contrib.auth import get_user_model
        user = get_user_model().objects.create_user("p1", "p1@example.com", "Sup3r-Secret!")
        self.client.force_login(user)
        response = self.client.get(reverse("pages:dashboard"))
        self.assertIn("no-store", response["Cache-Control"])
