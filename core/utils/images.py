"""Safe handling of user-uploaded images."""

from dataclasses import dataclass

from django.core.exceptions import ValidationError
from PIL import Image, UnidentifiedImageError

ALLOWED_FORMATS = {"JPEG", "PNG", "GIF", "WEBP"}
MAX_PIXELS = 4096 * 4096  # guards against decompression bombs


@dataclass
class ImageUploadValidator:
    max_bytes: int

    def __call__(self, upload) -> Image.Image:
        if upload.size > self.max_bytes:
            raise ValidationError(f"Image must be smaller than {self.max_bytes // (1024 * 1024)} MB.")
        try:
            upload.seek(0)
            with Image.open(upload) as probe:
                probe.verify()  # detects truncated / non-image payloads
            upload.seek(0)
            image = Image.open(upload)
            if image.format not in ALLOWED_FORMATS:
                raise ValidationError("Upload a JPG, PNG, GIF or WEBP image.")
            if image.width * image.height > MAX_PIXELS:
                raise ValidationError("That image is too large.")
            image.load()
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
            raise ValidationError("That file is not a valid image.") from exc
        return image


def center_square(image: Image.Image) -> Image.Image:
    side = min(image.size)
    left = (image.width - side) // 2
    top = (image.height - side) // 2
    return image.crop((left, top, left + side, top + side))
