"""Regenerate every bundled image/GIF as pixel art.

    python manage.py pixelate_assets            # only missing outputs
    python manage.py pixelate_assets --force    # rebuild everything

Sources live in assets/source (not served); outputs go to static/pixel.
"""

from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from core.utils.pixelate import PixelArtConfig, PixelArtConverter

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".gif"}


class Command(BaseCommand):
    help = "Convert assets/source images and GIFs into 32-colour pixel art under static/pixel."

    def add_arguments(self, parser):
        parser.add_argument("--force", action="store_true", help="Overwrite existing outputs.")

    def handle(self, *args, force: bool = False, **options):
        base = Path(settings.BASE_DIR)
        jobs = [
            # (source folder, output folder, config)
            (base / "assets/source/img", base / "static/pixel/img", PixelArtConfig(grid_width=128, scale=4)),
            (base / "assets/source/gif", base / "static/pixel/gif", PixelArtConfig(grid_width=96, scale=4)),
        ]
        converted = skipped = 0
        for source_dir, output_dir, config in jobs:
            converter = PixelArtConverter(config)
            for source in sorted(source_dir.iterdir()):
                if source.suffix.lower() not in IMAGE_SUFFIXES:
                    continue
                target = output_dir / slugify(source.stem.replace("-removebg-preview", ""))
                existing = [p for p in (target.with_suffix(".png"), target.with_suffix(".gif")) if p.exists()]
                if existing and not force:
                    skipped += 1
                    continue
                written = converter.convert_file(source, target)
                converted += 1
                self.stdout.write(f"  {source.name} -> {written.relative_to(base)}")
        self.stdout.write(self.style.SUCCESS(f"Pixelated {converted} file(s), skipped {skipped}."))
