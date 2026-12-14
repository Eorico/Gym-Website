"""Procedural pixel-art mascot: "Rex", a buzz-cut boy with big muscles.

The character is a small cutout rig on a 64x64 grid. A ``Pose`` moves the
joints (shoulder -> elbow -> hand), the biceps size, the body bob and the face;
every pose is rendered from the same parts, so all animations stay on-model.

Each part is drawn on its own layer and gets:
  * automatic cel-shading (dark rim bottom-right, 1px highlight top-left), and
  * a thick dark outline (silhouette dilated by one grid pixel),
which gives the chunky, flat cartoon look. Frames are scaled up with
nearest-neighbour and packed side by side into sprite sheets that CSS plays
with ``steps()``.
"""

import math
from dataclasses import dataclass, field, replace

from PIL import Image, ImageChops, ImageDraw, ImageFilter

GRID = 64
SCALE = 4

OUTLINE = (27, 20, 38, 255)
PALETTE = {
    # name: (base, shade, highlight)
    "skin": ((244, 181, 139), (215, 138, 95), (255, 214, 182)),
    "hair": ((96, 76, 84), (66, 50, 60), (132, 108, 116)),  # short stubble, not a solid helmet
    "top": ((229, 37, 58), (168, 20, 42), (255, 107, 107)),
    "shorts": ((43, 58, 140), (29, 39, 102), (72, 92, 186)),
    "shoe": ((255, 255, 255), (201, 198, 221), (255, 255, 255)),
}
EYE = (27, 20, 38)
WHITE = (255, 255, 255)
BLUSH = (255, 143, 143)
MOUTH = (122, 31, 43)
SPARKLE = (255, 210, 63)
GROUND = (27, 20, 38, 46)

Point = tuple[float, float]


@dataclass(frozen=True)
class Arm:
    shoulder: Point
    elbow: Point
    hand: Point
    bulge: float = 1.0          # biceps size multiplier
    bulge_side: int = -1        # -1 bulge toward smaller y (up), +1 toward the outside
    open_hand: bool = False


@dataclass(frozen=True)
class Pose:
    left: Arm                   # viewer's left
    right: Arm
    body_dy: int = 0            # torso/head bob (feet stay planted)
    face: str = "grin"          # grin | smile | blink
    brows: str = "flat"         # flat | power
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


def _dist(a: Point, b: Point) -> float:
    return math.hypot(b[0] - a[0], b[1] - a[1])


class MascotRenderer:
    def __init__(self, grid: int = GRID, scale: int = SCALE):
        self.grid = grid
        self.scale = scale

    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #
    def frame(self, pose: Pose) -> Image.Image:
        canvas = Image.new("RGBA", (self.grid, self.grid), (0, 0, 0, 0))
        dy = pose.body_dy
        self._ground(canvas)
        # Back to front.
        self._part(canvas, "skin", lambda d: self._legs(d))
        self._part(canvas, "shoe", lambda d: self._shoes(d), detail=self._shoe_stripes)
        self._part(canvas, "shorts", lambda d: d.rectangle([23, 44, 40, 51]), detail=self._shorts_seam)
        for arm in self._arms_behind(pose):
            self._arm(canvas, arm, dy)
        self._part(canvas, "skin", lambda d: d.rectangle([29, 27 + dy, 35, 32 + dy]))  # neck
        self._part(canvas, "top", lambda d: self._torso(d, dy), detail=lambda c: self._top_detail(c, dy))
        for arm in self._arms_front(pose):
            self._arm(canvas, arm, dy)
        self._part(canvas, "skin", lambda d: self._ears(d, dy))
        self._part(canvas, "skin", lambda d: d.ellipse([20, 6 + dy, 44, 29 + dy]),
                   detail=lambda c: self._face(c, pose, dy))
        self._part(canvas, "hair", lambda d: self._hair(d, dy), detail=lambda c: self._buzz(c, dy),
                   clip=lambda d: d.ellipse([20, 6 + dy, 44, 29 + dy]))
        self._sparkles(canvas, pose.sparkles)
        return canvas.resize((self.grid * self.scale, self.grid * self.scale), Image.Resampling.NEAREST)

    def sheet(self, poses: list[Pose]) -> Image.Image:
        frames = [self.frame(pose) for pose in poses]
        size = frames[0].width
        sheet = Image.new("RGBA", (size * len(frames), size), (0, 0, 0, 0))
        for index, frame in enumerate(frames):
            sheet.paste(frame, (index * size, 0))
        return sheet

    # ------------------------------------------------------------------ #
    # Part pipeline: layer -> cel shading -> outline -> composite
    # ------------------------------------------------------------------ #
    @staticmethod
    def _mask_draw(mask) -> "_SolidDraw":
        return _SolidDraw(mask)

    def _part(self, canvas, colour: str, draw_shape, detail=None, clip=None):
        mask = Image.new("L", canvas.size, 0)
        draw_shape(self._mask_draw(mask))
        if clip is not None:
            clip_mask = Image.new("L", canvas.size, 0)
            clip(self._mask_draw(clip_mask))
            mask = ImageChops.multiply(mask, clip_mask)
        base, shade, light = PALETTE[colour]
        fill = lambda colour_, mask_: canvas.paste(  # noqa: E731
            Image.new("RGBA", canvas.size, colour_[:3] + (255,)), (0, 0), mask_)
        outline = mask.filter(ImageFilter.MaxFilter(3))
        fill(OUTLINE, outline)
        fill(base, mask)
        # Shade: pixels whose neighbour 2px down-right is outside the shape.
        shade_mask = ImageChops.subtract(mask, ImageChops.offset(mask, -2, -2))
        fill(shade, shade_mask)
        # Highlight: 1px rim top-left.
        light_mask = ImageChops.subtract(mask, ImageChops.offset(mask, 1, 1))
        light_mask = ImageChops.subtract(light_mask, shade_mask)
        fill(light, light_mask)
        if detail is not None:
            detail(canvas)

    # ------------------------------------------------------------------ #
    # Body parts
    # ------------------------------------------------------------------ #
    def _ground(self, canvas):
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
        d.line([24, 58, 29, 58], fill=PALETTE["top"][0])
        d.line([35, 58, 40, 58], fill=PALETTE["top"][0])

    @staticmethod
    def _shorts_seam(canvas):
        ImageDraw.Draw(canvas).line([32, 48, 32, 51], fill=OUTLINE)

    @staticmethod
    def _torso(d, dy):
        # V-taper: wide shoulders, narrow waist.
        d.polygon([(20, 31 + dy), (44, 31 + dy), (40, 46), (24, 46)])

    @staticmethod
    def _top_detail(canvas, dy):
        d = ImageDraw.Draw(canvas)
        d.line([28, 31 + dy, 36, 31 + dy], fill=WHITE)          # collar trim
        d.line([27, 37 + dy, 31, 38 + dy], fill=PALETTE["top"][1])  # pec lines
        d.line([33, 38 + dy, 37, 37 + dy], fill=PALETTE["top"][1])
        d.rectangle([30, 41 + dy, 34, 43 + dy], fill=PALETTE["top"][2])  # chest badge
        d.point((32, 42 + dy), fill=WHITE)

    @staticmethod
    def _ears(d, dy):
        d.ellipse([17, 15 + dy, 22, 22 + dy])
        d.ellipse([42, 15 + dy, 47, 22 + dy])

    @staticmethod
    def _hair(d, dy):
        # Buzz cut: a thin cap on top of the skull with a high, slightly rounded hairline.
        d.rectangle([18, 4 + dy, 46, 9 + dy])
        d.ellipse([22, 6 + dy, 42, 12 + dy])
        d.rectangle([19, 9 + dy, 22, 14 + dy])  # temples / short sideburns
        d.rectangle([42, 9 + dy, 45, 14 + dy])

    @staticmethod
    def _buzz(canvas, dy):
        d = ImageDraw.Draw(canvas)
        for y in range(7 + dy, 11 + dy):  # stubble speckle
            for x in range(22 + (y % 3), 43, 3):
                d.point((x, y), fill=PALETTE["hair"][1])

    def _face(self, canvas, pose: Pose, dy):
        d = ImageDraw.Draw(canvas)
        if pose.face == "blink":
            d.line([26, 19 + dy, 28, 19 + dy], fill=EYE)
            d.line([36, 19 + dy, 38, 19 + dy], fill=EYE)
        else:
            for x in (26, 36):
                d.rectangle([x, 17 + dy, x + 2, 20 + dy], fill=EYE)
                d.point((x, 17 + dy), fill=WHITE)
        if pose.brows == "power":
            d.line([25, 14 + dy, 29, 15 + dy], fill=EYE, width=1)
            d.line([35, 15 + dy, 39, 14 + dy], fill=EYE, width=1)
        else:
            d.line([25, 15 + dy, 29, 15 + dy], fill=EYE)
            d.line([35, 15 + dy, 39, 15 + dy], fill=EYE)
        d.point((24, 22 + dy), fill=BLUSH)
        d.point((25, 22 + dy), fill=BLUSH)
        d.point((39, 22 + dy), fill=BLUSH)
        d.point((40, 22 + dy), fill=BLUSH)
        if pose.face == "smile":
            d.rectangle([29, 23 + dy, 35, 25 + dy], fill=MOUTH)
            d.line([30, 23 + dy, 34, 23 + dy], fill=WHITE)
        else:  # confident grin
            d.line([29, 24 + dy, 35, 24 + dy], fill=MOUTH)
            d.line([30, 23 + dy, 34, 23 + dy], fill=WHITE)
            d.point((36, 23 + dy), fill=MOUTH)

    def _arms_behind(self, pose: Pose) -> list[Arm]:
        return [arm for arm in (pose.left, pose.right) if arm.hand[1] > 34]

    def _arms_front(self, pose: Pose) -> list[Arm]:
        return [arm for arm in (pose.left, pose.right) if arm.hand[1] <= 34]

    def _arm(self, canvas, arm: Arm, dy: int):
        shift = lambda p: (p[0], p[1] + dy)  # noqa: E731
        shoulder, elbow, hand = shift(arm.shoulder), shift(arm.elbow), shift(arm.hand)

        def shape(d):
            d.ellipse(self._circle(shoulder, 5))                       # deltoid
            d.line([shoulder, elbow], width=7)                        # upper arm
            d.ellipse(self._circle(elbow, 3))
            d.line([elbow, hand], width=6)                            # forearm
            d.ellipse(self._circle(self._biceps(shoulder, elbow, arm), 4.2 * arm.bulge))
            if arm.open_hand:
                d.ellipse(self._circle(hand, 4))
                d.rectangle([hand[0] - 3, hand[1] - 6, hand[0] + 3, hand[1] - 2])  # fingers
            else:
                d.ellipse(self._circle(hand, 4))                      # fist

        def detail(c):
            d = ImageDraw.Draw(c)
            if arm.open_hand:  # finger gaps
                for x in (hand[0] - 1, hand[0] + 1):
                    d.line([x, hand[1] - 6, x, hand[1] - 3], fill=PALETTE["skin"][1])
            else:  # knuckle line
                d.line([hand[0] - 2, hand[1], hand[0] + 2, hand[1]], fill=PALETTE["skin"][1])

        self._part(canvas, "skin", shape, detail=detail)

    @staticmethod
    def _biceps(shoulder: Point, elbow: Point, arm: Arm) -> Point:
        vx, vy = elbow[0] - shoulder[0], elbow[1] - shoulder[1]
        length = math.hypot(vx, vy) or 1
        px, py = -vy / length, vx / length
        if arm.bulge_side < 0 and py > 0 or arm.bulge_side > 0 and px * (shoulder[0] - 32) < 0:
            px, py = -px, -py
        cx, cy = shoulder[0] + vx * 0.5, shoulder[1] + vy * 0.5
        offset = 2.2 * arm.bulge
        return cx + px * offset, cy + py * offset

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
def _flex(bulge: float, lift: float = 0, sparkles=()) -> Pose:
    return Pose(
        left=Arm((21, 33), (9, 33 - lift), (8, 20 - lift), bulge),
        right=Arm((43, 33), (55, 33 - lift), (56, 20 - lift), bulge),
        body_dy=-1 if bulge > 1.3 else 0, face="grin", brows="power", sparkles=tuple(sparkles))


def flex_animation() -> list[Pose]:
    rest = _flex(1.0)
    pump = _flex(1.25, lift=1)
    peak = _flex(1.55, lift=2, sparkles=((3, 9), (61, 8)))
    peak2 = _flex(1.55, lift=2, sparkles=((5, 14), (59, 13), (32, 1)))
    return [rest, rest, pump, peak, peak2, peak, peak2, pump]


IDLE_LEFT = Arm((21, 34), (17, 41), (19, 47), 1.0, bulge_side=1)
IDLE_RIGHT = Arm((43, 34), (47, 41), (45, 47), 1.0, bulge_side=1)


def idle_animation() -> list[Pose]:
    calm = Pose(IDLE_LEFT, IDLE_RIGHT, body_dy=0, face="smile")
    breathe = replace(calm, body_dy=1)
    blink = replace(calm, face="blink")
    return [calm, calm, calm, breathe, breathe, breathe, calm, calm, blink, calm, breathe, breathe]


def wave_animation() -> list[Pose]:
    def wave(hand_x: float, dy: int = 0) -> Pose:
        right = Arm((43, 33), (51, 26), (hand_x, 15), 1.1, open_hand=True)
        return Pose(IDLE_LEFT, right, body_dy=dy, face="smile")

    return [wave(55), wave(52, 1), wave(48), wave(52, 1)] * 2


def wave_then_idle() -> list[Pose]:
    """Sidebar loop: a friendly wave, then relaxed idle breathing."""
    return wave_animation() + idle_animation()
