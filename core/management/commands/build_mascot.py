"""Render the mascot sprite sheets used by the CSS ``steps()`` animations.

    python manage.py build_mascot

Writes static/pixel/mascot/{flex,wave,idle}.png (one row of 256x256 frames).
"""

from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from core.utils.mascot import MascotRenderer, flex_animation, idle_animation, wave_then_idle

SHEETS = {
    "flex": flex_animation,     # hero section
    "wave": wave_then_idle,     # sidebars: wave, then idle breathing
    "idle": idle_animation,
}


class Command(BaseCommand):
    help = "Render the pixel mascot sprite sheets."

    def handle(self, *args, **options):
        out_dir = Path(settings.BASE_DIR) / "static" / "pixel" / "mascot"
        out_dir.mkdir(parents=True, exist_ok=True)
        renderer = MascotRenderer()
        for name, animation in SHEETS.items():
            poses = animation()
            path = out_dir / f"{name}.png"
            renderer.sheet(poses).save(path, optimize=True)
            self.stdout.write(f"{path.relative_to(settings.BASE_DIR)}: {len(poses)} frames")
