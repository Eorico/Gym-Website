"""Pixel-art conversion for stills and animations.

An image is shrunk onto a coarse logical grid, reduced to a 32-colour palette
with no dithering (flat retro colour blocks), then scaled back up with
nearest-neighbour so every logical pixel becomes a crisp square block.
Animated GIF/WebP files share one palette across frames to avoid flicker.
"""

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps, ImageSequence

RESAMPLE_DOWN = Image.Resampling.BOX
RESAMPLE_UP = Image.Resampling.NEAREST


@dataclass(frozen=True)
class PixelArtConfig:
    grid_width: int = 128      # logical pixels across the image
    scale: int = 4             # each logical pixel becomes scale x scale real pixels
    palette_colors: int = 32   # the "32-bit" retro palette size
    alpha_threshold: int = 128 # alpha below this becomes fully transparent


class PixelArtConverter:
    def __init__(self, config: PixelArtConfig | None = None):
        self.config = config or PixelArtConfig()

    # Public API --------------------------------------------------------- #
    def pixelate(self, image: Image.Image) -> Image.Image:
        """Pixelate a single still image. Transparency is kept with hard edges."""
        image = ImageOps.exif_transpose(image)
        has_alpha = self._has_alpha(image)
        small = self._shrink(image.convert("RGBA"))
        rgb = self._quantize(small.convert("RGB")).convert("RGB")
        if has_alpha:
            alpha = small.getchannel("A").point(lambda a: 255 if a >= self.config.alpha_threshold else 0)
            rgb = rgb.convert("RGBA")
            rgb.putalpha(alpha)
        return self._enlarge(rgb)

    def pixelate_frames(self, animation: Image.Image) -> tuple[list[Image.Image], list[int]]:
        """Pixelate every frame of an animation using one shared palette."""
        small_frames, durations = [], []
        for frame in ImageSequence.Iterator(animation):
            small_frames.append(self._shrink(self._flatten(frame.convert("RGBA"))))
            durations.append(int(frame.info.get("duration", animation.info.get("duration", 80)) or 80))
        palette = self._shared_palette(small_frames)
        frames = [
            self._enlarge(frame.quantize(palette=palette, dither=Image.Dither.NONE))
            for frame in small_frames
        ]
        return frames, durations

    def convert_file(self, source: Path, destination: Path) -> Path:
        destination.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(source) as image:
            if getattr(image, "is_animated", False) and image.n_frames > 1:
                frames, durations = self.pixelate_frames(image)
                destination = destination.with_suffix(".gif")
                frames[0].save(destination, save_all=True, append_images=frames[1:],
                               duration=durations, loop=0, disposal=1, optimize=False)
            else:
                destination = destination.with_suffix(".png")
                self.pixelate(image).save(destination, optimize=True)
        return destination

    def to_png_bytes(self, image: Image.Image) -> bytes:
        buffer = BytesIO()
        self.pixelate(image).save(buffer, format="PNG", optimize=True)
        return buffer.getvalue()

    # Internals ---------------------------------------------------------- #
    @staticmethod
    def _has_alpha(image: Image.Image) -> bool:
        return image.mode in ("RGBA", "LA") or (image.mode == "P" and "transparency" in image.info)

    @staticmethod
    def _flatten(frame: Image.Image) -> Image.Image:
        background = Image.new("RGB", frame.size, (255, 255, 255))
        background.paste(frame, mask=frame.getchannel("A"))
        return background

    def _shrink(self, image: Image.Image) -> Image.Image:
        width, height = image.size
        grid_w = min(self.config.grid_width, width)
        grid_h = max(1, round(height * grid_w / width))
        return image.resize((grid_w, grid_h), RESAMPLE_DOWN)

    def _enlarge(self, image: Image.Image) -> Image.Image:
        width, height = image.size
        return image.resize((width * self.config.scale, height * self.config.scale), RESAMPLE_UP)

    def _quantize(self, image: Image.Image) -> Image.Image:
        return image.quantize(colors=self.config.palette_colors, method=Image.Quantize.MEDIANCUT,
                              dither=Image.Dither.NONE)

    def _shared_palette(self, frames: list[Image.Image]) -> Image.Image:
        step = max(1, len(frames) // 8)
        samples = frames[::step][:8]
        width = sum(frame.width for frame in samples)
        height = max(frame.height for frame in samples)
        sheet = Image.new("RGB", (width, height))
        offset = 0
        for frame in samples:
            sheet.paste(frame.convert("RGB"), (offset, 0))
            offset += frame.width
        return self._quantize(sheet)
