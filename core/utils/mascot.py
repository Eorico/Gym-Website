"""Procedural pixel-art characters for GYM PREDATOR.

One cutout rig on a 64x64 grid, many skins. A ``Character`` is a skin
(skin tone, hairstyle, tank top, shorts, forearm size, face); a ``Pose``
moves the rig's joints (shoulder -> elbow -> hand), the muscle pump, the body
bob and the expression. Every character plays every animation, so the mascot
and the trainer portraits are one consistent family.

The look is an original cartoon strongman: skinny upper arms with huge
forearms, a square jaw and a squinting grin.

Each part is drawn on its own mask, then gets automatic cel-shading (dark rim
bottom-right, 1px highlight top-left) and a thick dark outline, which gives the
chunky, flat cartoon look. Frames are scaled with nearest-neighbour and packed
into sprite sheets that CSS plays with ``steps()``.
"""

import math
from dataclasses import dataclass, field, replace

from PIL import Image, ImageChops, ImageDraw, ImageFilter

GRID = 64
SCALE = 4

Colour = tuple[int, int, int]
Tone = tuple[Colour, Colour, Colour]  # base, shade, highlight
Point = tuple[float, float]

OUTLINE = (27, 20, 38)
EYE = (27, 20, 38)
WHITE = (255, 255, 255)
MOUTH = (122, 31, 43)
SPARKLE = (255, 210, 63)
GROUND = (27, 20, 38, 46)
RED = (229, 37, 58)

SHOE: Tone = ((255, 255, 255), (201, 198, 221), (255, 255, 255))


@dataclass(frozen=True)
class Character:
    name: str
    skin: Tone
    hair: Tone
    hairstyle: str            # quiff | swept | buzz
    top: Tone
    stripes: tuple[Colour, ...] = ()
    shorts: Tone = ((52, 50, 64), (34, 32, 44), (82, 80, 98))
    forearm: float = 1.0      # forearm size multiplier
    headband: Colour | None = None
    blush: Colour = (236, 120, 110)
    backdrop: Colour = (255, 236, 179)


ICO = Character(
    name="Ico",
    skin=((198, 134, 92), (158, 98, 64), (226, 170, 126)),
    hair=((38, 28, 30), (20, 14, 18), (78, 62, 62)),
    hairstyle="quiff",
    top=((36, 32, 44), (18, 16, 24), (74, 68, 88)),
    stripes=(RED, WHITE),
    forearm=1.25,
    backdrop=(255, 214, 214),
)

DAVID = Character(
    name="David",
    skin=((243, 200, 166), (214, 156, 120), (255, 224, 196)),
    hair=((150, 104, 62), (108, 72, 40), (196, 148, 96)),
    hairstyle="swept",
    top=((44, 44, 52), (24, 24, 30), (88, 88, 100)),
    stripes=((76, 201, 240),),
    shorts=((40, 58, 120), (26, 38, 86), (70, 92, 170)),
    forearm=1.1,
    backdrop=(208, 238, 255),
)

EBUM = Character(
    name="E-bum",
    skin=((222, 160, 118), (186, 122, 84), (244, 194, 152)),
    hair=((232, 196, 92), (190, 150, 56), (255, 230, 150)),
    hairstyle="buzz",
    top=((255, 210, 63), (214, 160, 20), (255, 236, 150)),
    stripes=(OUTLINE,),
    shorts=((36, 32, 44), (18, 16, 24), (74, 68, 88)),
    forearm=1.35,
    headband=RED,
    backdrop=(214, 247, 226),
)

MASCOT = ICO
TRAINERS = {"ico": ICO, "david": DAVID, "ebum": EBUM}


@dataclass(frozen=True)
class Arm:
    shoulder: Point
    elbow: Point
    hand: Point
    pump: float = 1.0           # muscle size multiplier for this frame
    bulge_side: int = -1        # -1 biceps bulge up, +1 toward the outside
    open_hand: bool = False


@dataclass(frozen=True)
class Pose:
    left: Arm                   # viewer's left
    right: Arm
    body_dy: int = 0            # torso/head bob (feet stay planted)
    face: str = "grin"          # grin | smile | blink
    sparkles: tuple[Point, ...] = field(default_factory=tuple)


class _SolidDraw:
    """ImageDraw proxy for masks: every shape/line is drawn solid (fill=255) unless told otherwise."""

    def __init__(self, image: Image.Image):
        self._draw = ImageDraw.Draw(image)

    def __getattr__(self, name):
        method = getattr(self._draw, name)

        def solid(*args, **kwargs):
            kwargs.setdefault("fill", 255)
            return method(*args, **kwargs)

        return solid


class MascotRenderer:
    def __init__(self, character: Character = MASCOT, grid: int = GRID, scale: int = SCALE):
        self.character = character
        self.grid = grid
        self.scale = scale

    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #
    def frame(self, pose: Pose, scaled: bool = True) -> Image.Image:
        c = self.character
        canvas = Image.new("RGBA", (self.grid, self.grid), (0, 0, 0, 0))
        dy = pose.body_dy
        self._ground(canvas)
        # Back to front.
        self._part(canvas, c.skin, self._legs)
        self._part(canvas, SHOE, self._shoes, detail=self._shoe_stripes)
        self._part(canvas, c.shorts, lambda d: d.rectangle([23, 44, 40, 51]), detail=self._shorts_seam)
        self._part(canvas, c.skin, lambda d: d.rectangle([29, 26 + dy, 35, 32 + dy]))  # neck
        self._part(canvas, c.top, lambda d: self._torso(d, dy), detail=lambda cv: self._top_detail(cv, dy))
        for arm in (pose.left, pose.right):  # arms sit in front so the big forearms always read
            self._arm(canvas, arm, dy)
        self._part(canvas, c.skin, lambda d: self._ears(d, dy))
        self._part(canvas, c.skin, lambda d: self._head(d, dy), detail=lambda cv: self._face(cv, pose, dy))
        self._hair(canvas, dy)
        self._sparkles(canvas, pose.sparkles)
        if not scaled:
            return canvas
        return canvas.resize((self.grid * self.scale, self.grid * self.scale), Image.Resampling.NEAREST)

    def sheet(self, poses: list[Pose]) -> Image.Image:
        frames = [self.frame(pose) for pose in poses]
        size = frames[0].width
        sheet = Image.new("RGBA", (size * len(frames), size), (0, 0, 0, 0))
        for index, frame in enumerate(frames):
            sheet.paste(frame, (index * size, 0))
        return sheet

    def portrait(self, pose: Pose | None = None, scale: int = 6) -> Image.Image:
        """Square trainer card: the character flexing on a coloured pixel backdrop."""
        pose = pose or _flex(1.15, lift=1)
        figure = self.frame(pose, scaled=False)
        card = Image.new("RGBA", figure.size, self.character.backdrop + (255,))
        draw = ImageDraw.Draw(card)
        shade = tuple(max(0, channel - 28) for channel in self.character.backdrop)
        for x in range(-self.grid, self.grid, 8):  # diagonal pixel stripes
            draw.line([(x, self.grid), (x + self.grid, 0)], fill=shade, width=2)
        draw.rectangle([0, 55, self.grid, self.grid], fill=shade)  # floor
        card.alpha_composite(figure)
        return card.resize((self.grid * scale, self.grid * scale), Image.Resampling.NEAREST)

    # ------------------------------------------------------------------ #
    # Part pipeline: mask -> fill -> cel shading -> outline
    # ------------------------------------------------------------------ #
    def _part(self, canvas, tone: Tone, draw_shape, detail=None, clip=None):
        mask = Image.new("L", canvas.size, 0)
        draw_shape(_SolidDraw(mask))
        if clip is not None:
            clip_mask = Image.new("L", canvas.size, 0)
            clip(_SolidDraw(clip_mask))
            mask = ImageChops.multiply(mask, clip_mask)
        base, shade, light = tone

        def fill(colour, area):
            canvas.paste(Image.new("RGBA", canvas.size, colour[:3] + (255,)), (0, 0), area)

        fill(OUTLINE, mask.filter(ImageFilter.MaxFilter(3)))
        fill(base, mask)
        shade_mask = ImageChops.subtract(mask, ImageChops.offset(mask, -2, -2))
        fill(shade, shade_mask)
        light_mask = ImageChops.subtract(ImageChops.subtract(mask, ImageChops.offset(mask, 1, 1)), shade_mask)
        fill(light, light_mask)
        if detail is not None:
            detail(canvas)

    # ------------------------------------------------------------------ #
    # Body parts
    # ------------------------------------------------------------------ #
    @staticmethod
    def _ground(canvas):
        layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).ellipse([17, 58, 47, 63], fill=GROUND)
        canvas.alpha_composite(layer)

    @staticmethod
    def _legs(d):
        d.rectangle([25, 50, 30, 57])
        d.rectangle([34, 50, 39, 57])

    @staticmethod
    def _shoes(d):
        d.rounded_rectangle([22, 56, 31, 61], radius=2)
        d.rounded_rectangle([33, 56, 42, 61], radius=2)

    @staticmethod
    def _shoe_stripes(canvas):
        d = ImageDraw.Draw(canvas)
        d.line([24, 58, 29, 58], fill=RED)
        d.line([35, 58, 40, 58], fill=RED)

    @staticmethod
    def _shorts_seam(canvas):
        ImageDraw.Draw(canvas).line([32, 48, 32, 51], fill=OUTLINE)

    @staticmethod
    def _torso(d, dy):
        # V-taper: wide shoulders, narrow waist.
        d.polygon([(20, 31 + dy), (44, 31 + dy), (40, 46), (24, 46)])

    def _top_detail(self, canvas, dy):
        c = self.character
        d = ImageDraw.Draw(canvas)
        d.ellipse([28, 28 + dy, 36, 34 + dy], fill=c.skin[0])        # scoop neckline (tank top)
        d.line([29, 34 + dy, 35, 34 + dy], fill=OUTLINE)
        d.line([27, 38 + dy, 31, 39 + dy], fill=c.top[1])           # pec lines
        d.line([33, 39 + dy, 37, 38 + dy], fill=c.top[1])
        for offset, colour in enumerate(c.stripes):                 # side stripes
            x = 22 + offset
            d.line([x, 33 + dy, x + 3, 45], fill=colour)
            d.line([42 - offset, 33 + dy, 39 - offset, 45], fill=colour)

    @staticmethod
    def _ears(d, dy):
        d.ellipse([17, 14 + dy, 22, 21 + dy])
        d.ellipse([42, 14 + dy, 47, 21 + dy])

    @staticmethod
    def _head(d, dy):
        d.ellipse([20, 5 + dy, 44, 27 + dy])
        d.rounded_rectangle([23, 17 + dy, 41, 30 + dy], radius=5)  # square strongman jaw

    def _face(self, canvas, pose: Pose, dy):
        c = self.character
        d = ImageDraw.Draw(canvas)
        # Left eye: a cocky squint. Right eye: open (or both shut on a blink).
        d.line([25, 18 + dy, 29, 17 + dy], fill=EYE)
        d.line([25, 15 + dy, 29, 16 + dy], fill=EYE)                  # brow pressed down
        if pose.face == "blink":
            d.line([35, 18 + dy, 38, 18 + dy], fill=EYE)
        else:
            d.rectangle([35, 16 + dy, 37, 19 + dy], fill=EYE)
            d.point((35, 16 + dy), fill=WHITE)
        d.line([34, 14 + dy, 39, 13 + dy], fill=EYE)                  # raised brow
        d.point((32, 21 + dy), fill=c.skin[1])                        # nose
        d.line([31, 22 + dy, 33, 22 + dy], fill=c.skin[1])
        for x in (24, 25, 39, 40):
            d.point((x, 22 + dy), fill=c.blush)
        if pose.face == "smile":
            d.rectangle([28, 25 + dy, 36, 27 + dy], fill=MOUTH)
            d.line([29, 25 + dy, 35, 25 + dy], fill=WHITE)
        else:  # lopsided grin toward the squinting side
            d.line([27, 25 + dy, 36, 26 + dy], fill=MOUTH)
            d.line([28, 24 + dy, 33, 24 + dy], fill=WHITE)
            d.point((26, 24 + dy), fill=MOUTH)
        d.line([30, 29 + dy, 34, 29 + dy], fill=c.skin[1])            # chin dimple

    # Hair ------------------------------------------------------------------- #
    def _hair(self, canvas, dy):
        c = self.character
        if c.hairstyle == "quiff":
            # Faded sides close to the skull, volume on top swept up and forward.
            self._part(canvas, c.hair, lambda d: self._fade(d, dy),
                       clip=lambda d: d.ellipse([20, 5 + dy, 44, 27 + dy]))
            self._part(canvas, c.hair, lambda d: self._quiff(d, dy), detail=lambda cv: self._quiff_lines(cv, dy))
        elif c.hairstyle == "swept":
            self._part(canvas, c.hair, lambda d: self._swept(d, dy), detail=lambda cv: self._swept_lines(cv, dy))
        else:
            self._part(canvas, c.hair, lambda d: self._buzz(d, dy), detail=lambda cv: self._stubble(cv, dy),
                       clip=lambda d: d.ellipse([20, 5 + dy, 44, 27 + dy]))
        if c.headband:
            band = (c.headband, tuple(max(0, v - 50) for v in c.headband), tuple(min(255, v + 40) for v in c.headband))
            self._part(canvas, band, lambda d: d.rectangle([19, 10 + dy, 45, 12 + dy]),
                       detail=lambda cv: ImageDraw.Draw(cv).rectangle([30, 10 + dy, 33, 12 + dy], fill=WHITE))

    @staticmethod
    def _fade(d, dy):
        d.rectangle([18, 5 + dy, 46, 11 + dy])
        d.rectangle([19, 11 + dy, 22, 15 + dy])
        d.rectangle([42, 11 + dy, 45, 15 + dy])

    @staticmethod
    def _quiff(d, dy):
        d.ellipse([21, 1 + dy, 43, 11 + dy])
        d.polygon([(26, 4 + dy), (38, -1 + dy), (46, 2 + dy), (42, 8 + dy), (30, 8 + dy)])  # front flick

    def _quiff_lines(self, canvas, dy):
        d = ImageDraw.Draw(canvas)
        light = self.character.hair[2]
        d.line([27, 4 + dy, 37, 1 + dy], fill=light)
        d.line([30, 6 + dy, 40, 3 + dy], fill=light)

    @staticmethod
    def _swept(d, dy):
        d.ellipse([18, 1 + dy, 46, 14 + dy])
        # Messy fringe falling over the forehead.
        d.polygon([(20, 8 + dy), (26, 15 + dy), (28, 9 + dy), (32, 14 + dy), (34, 9 + dy), (40, 13 + dy), (45, 8 + dy)])
        d.rectangle([18, 9 + dy, 21, 16 + dy])
        d.rectangle([43, 9 + dy, 46, 16 + dy])

    def _swept_lines(self, canvas, dy):
        d = ImageDraw.Draw(canvas)
        light = self.character.hair[2]
        d.line([23, 4 + dy, 30, 9 + dy], fill=light)
        d.line([31, 3 + dy, 37, 8 + dy], fill=light)

    @staticmethod
    def _buzz(d, dy):
        d.rectangle([18, 4 + dy, 46, 9 + dy])
        d.ellipse([22, 6 + dy, 42, 12 + dy])
        d.rectangle([19, 9 + dy, 22, 13 + dy])
        d.rectangle([42, 9 + dy, 45, 13 + dy])

    def _stubble(self, canvas, dy):
        d = ImageDraw.Draw(canvas)
        for y in range(6 + dy, 10 + dy):
            for x in range(22 + (y % 3), 43, 3):
                d.point((x, y), fill=self.character.hair[1])

    # Arms ------------------------------------------------------------------- #
    def _arm(self, canvas, arm: Arm, dy: int):
        shift = lambda p: (p[0], p[1] + dy)  # noqa: E731
        shoulder, elbow, hand = shift(arm.shoulder), shift(arm.elbow), shift(arm.hand)
        forearm = self.character.forearm * arm.pump
        fore_mid = (elbow[0] + (hand[0] - elbow[0]) * 0.55, elbow[1] + (hand[1] - elbow[1]) * 0.55)

        def shape(d):
            d.ellipse(self._circle(shoulder, 4.5))                     # deltoid
            d.line([shoulder, elbow], width=5)                         # skinny upper arm
            d.ellipse(self._circle(self._biceps(shoulder, elbow, arm), 2.6 * arm.pump))
            d.ellipse(self._circle(elbow, 2.5))
            d.line([elbow, hand], width=5)
            d.ellipse(self._circle(fore_mid, 5.2 * forearm))           # huge forearm
            d.ellipse(self._circle(hand, 3.6))
            if arm.open_hand:
                d.rectangle([hand[0] - 3, hand[1] - 6, hand[0] + 3, hand[1] - 2])

        def detail(cv):
            d = ImageDraw.Draw(cv)
            shade = self.character.skin[1]
            if arm.open_hand:
                for x in (hand[0] - 1, hand[0] + 1):
                    d.line([x, hand[1] - 6, x, hand[1] - 3], fill=shade)
            else:
                d.line([hand[0] - 2, hand[1], hand[0] + 2, hand[1]], fill=shade)

        self._part(canvas, self.character.skin, shape, detail=detail)

    @staticmethod
    def _biceps(shoulder: Point, elbow: Point, arm: Arm) -> Point:
        vx, vy = elbow[0] - shoulder[0], elbow[1] - shoulder[1]
        length = math.hypot(vx, vy) or 1
        px, py = -vy / length, vx / length
        if arm.bulge_side < 0 and py > 0 or arm.bulge_side > 0 and px * (shoulder[0] - 32) < 0:
            px, py = -px, -py
        return shoulder[0] + vx * 0.5 + px * 1.5, shoulder[1] + vy * 0.5 + py * 1.5

    @staticmethod
    def _circle(center: Point, radius: float):
        x, y = center
        return [round(x - radius), round(y - radius), round(x + radius), round(y + radius)]

    @staticmethod
    def _sparkles(canvas, points):
        d = ImageDraw.Draw(canvas)
        for x, y in points:
            x, y = int(x), int(y)
            d.line([x - 2, y, x + 2, y], fill=SPARKLE)
            d.line([x, y - 2, x, y + 2], fill=SPARKLE)
            d.point((x, y), fill=WHITE)


# ---------------------------------------------------------------------- #
# Animations (lists of poses; repeated poses = holds, CSS plays them evenly)
# ---------------------------------------------------------------------- #
def _flex(pump: float, lift: float = 0, sparkles=()) -> Pose:
    return Pose(
        left=Arm((21, 33), (9, 33 - lift), (8, 19 - lift), pump),
        right=Arm((43, 33), (55, 33 - lift), (56, 19 - lift), pump),
        body_dy=-1 if pump > 1.15 else 0, face="grin", sparkles=tuple(sparkles))


def flex_animation() -> list[Pose]:
    rest = _flex(0.9)
    pump = _flex(1.05, lift=1)
    peak = _flex(1.25, lift=2, sparkles=((3, 7), (61, 6)))
    peak2 = _flex(1.25, lift=2, sparkles=((5, 12), (59, 11), (32, 0)))
    return [rest, rest, pump, peak, peak2, peak, peak2, pump]


IDLE_LEFT = Arm((21, 34), (15, 40), (13, 49), 0.85, bulge_side=1)
IDLE_RIGHT = Arm((43, 34), (49, 40), (51, 49), 0.85, bulge_side=1)


def idle_animation() -> list[Pose]:
    calm = Pose(IDLE_LEFT, IDLE_RIGHT, body_dy=0, face="smile")
    breathe = replace(calm, body_dy=1)
    blink = replace(calm, face="blink")
    return [calm, calm, calm, breathe, breathe, breathe, calm, calm, blink, calm, breathe, breathe]


def wave_animation() -> list[Pose]:
    def wave(hand_x: float, dy: int = 0) -> Pose:
        right = Arm((43, 33), (51, 27), (hand_x, 15), 0.95, open_hand=True)
        return Pose(IDLE_LEFT, right, body_dy=dy, face="smile")

    return [wave(55), wave(52, 1), wave(48), wave(52, 1)] * 2


def wave_then_idle() -> list[Pose]:
    """Sidebar loop: a friendly wave, then relaxed idle breathing."""
    return wave_animation() + idle_animation()
