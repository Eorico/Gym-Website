"""Deterministic pixel-sprite avatars (mirrored 8x8 'space invader' style)."""

import hashlib
from io import BytesIO

from PIL import Image, ImageDraw

PALETTE = [
    (255, 59, 59), (255, 210, 63), (61, 220, 132), (76, 201, 240),
    (181, 114, 255), (255, 133, 64), (255, 102, 196), (120, 230, 220),
]
BACKGROUND = (22, 20, 38)


class PixelAvatarGenerator:
    def __init__(self, cells: int = 8, padding: int = 1, cell_size: int = 24):
        self.cells = cells
        self.padding = padding
        self.cell_size = cell_size

    def generate(self, seed: str) -> Image.Image:
        digest = hashlib.sha256(seed.encode("utf-8")).digest()
        colour = PALETTE[digest[0] % len(PALETTE)]
        grid = self.cells + self.padding * 2
        size = grid * self.cell_size
        image = Image.new("RGB", (size, size), BACKGROUND)
        draw = ImageDraw.Draw(image)
        half = (self.cells + 1) // 2
        bits = int.from_bytes(digest[1:], "big")
        for row in range(self.cells):
            for col in range(half):
                if (bits >> (row * half + col)) & 1:
                    for mirrored in {col, self.cells - 1 - col}:
                        x = (mirrored + self.padding) * self.cell_size
                        y = (row + self.padding) * self.cell_size
                        draw.rectangle([x, y, x + self.cell_size - 1, y + self.cell_size - 1], fill=colour)
        return image

    def generate_png(self, seed: str) -> bytes:
        buffer = BytesIO()
        self.generate(seed).save(buffer, format="PNG", optimize=True)
        return buffer.getvalue()
