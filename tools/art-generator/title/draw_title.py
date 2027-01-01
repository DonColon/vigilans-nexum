"""Draws the title screen as still pictures, a draft: the knights above Bellum, and the logo.

The picture grows with the story. Stage 1 shows the children at dawn, stage 2 the same eight as adults on a bright
morning, in the same places, above a city that is being rebuilt after the war.

The picture is 640 by 360 pixels and is shown twice as large, so its pixels are as big as those of the maps. Everything
is lit from behind by the sun, which stands right below the X of the logo. Gold belongs to the thread alone.

Run: python tools/art-generator/title/draw_title.py  (needs numpy and Pillow, see ../README.md)
"""

import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))  # for lib.py, which all the art shares
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "logo"))  # for the letters

from letters import coarse, FINE, LETTERS, Pen  # noqa: E402
from emblem import emblem  # noqa: E402
from lib import around, COLORS, fill, line, over, pixel, ramp, rgb, rng, scale  # noqa: E402

PREVIEW = os.path.join(HERE, "output")
WIDTH, HEIGHT = 640, 360
HORIZON, SUN = 198, 320  # the height of the water line, and where the sun stands
def mix(c, d, t):
    return tuple(round(p + (q - p) * t) for p, q in zip(c, d))


# What changes from one stage to the next. The names become the globals the drawing code uses.
STAGES = {
    1: dict(
        STAGE=1,
        SKY=ramp("141938 1b2249 262d5b 373a6e 504780 70558b 94658f b87a8c d8937f efb183 f9cf98 fee8bd"),
        SEA=ramp("232c54 2f3862 414572 5b5582 7d688d a47d90 c99589"),
        ROCK=ramp("0d102b 141737 1c1f45 282a55 3a3765 594b78"),
        SHADE=rgb("20234a"), HAZE=rgb("b07c8d"), LIGHT=rgb("f3b487"), BRIGHT=rgb("ffe2b0"), LAND=rgb("5c4a7b"), DEEP=rgb("1a1d42"),
        SMOKE=rgb("e9b9a6"), SUN_Y=197, LAMPS=0.3, LEAVES=0.45, TINT=0.36, DUSK=1, STREET=mix(rgb("20234a"), rgb("b07c8d"), 0.22),
    ),
    2: dict(
        STAGE=2,
        SKY=ramp("2a4c8c 32599c 3d69ab 4d7db9 6495c6 82add1 a0c2d8 bfd3da d9dfd6 eee6c8 f9edc2 fff7dc"),
        SEA=ramp("28517e 31618e 40749d 5689ab 72a0b8 97b9c3 c2d3cd"),
        ROCK=ramp("1d2340 2b3153 3a4266 4c557a 666f90 8c93aa"),
        SHADE=rgb("3c4775"), HAZE=rgb("a8bccb"), LIGHT=rgb("ffdfa6"), BRIGHT=rgb("fff3d0"), LAND=rgb("5d8480"), DEEP=rgb("2b4a4a"),
        SMOKE=rgb("f4efe2"), SUN_Y=172, LAMPS=0.04, LEAVES=0.16, TINT=0.2, DUSK=0.5, STREET=rgb("77757f"),
    ),
}


def enter(stage):
    """Makes the colours and the light of a stage the ones that are drawn with."""
    globals().update(STAGES[stage])


NIGHT = rgb("0f1230")
enter(1)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32


def dither(field, colors, strength=0.8):
    """Turns a field of numbers into the colours of a ramp, with a fine pattern between two of them."""
    h, w = field.shape
    pattern = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
    places = np.clip(np.floor(field + 0.5 + (pattern - 0.5) * strength), 0, len(colors) - 1).astype(int)
    return np.array([(*c, 255) for c in colors], np.uint8)[places]


def polygon(points, ellipse=False):
    """Mask of a shape, smooth at its slopes."""
    mask = np.zeros((HEIGHT, WIDTH), bool)
    xs, ys = zip(*points)
    x0, y0 = max(0, math.floor(min(xs)) - 1), max(0, math.floor(min(ys)) - 1)
    x1, y1 = min(WIDTH, math.ceil(max(xs)) + 2), min(HEIGHT, math.ceil(max(ys)) + 2)
    if x1 <= x0 or y1 <= y0:
        return mask
    image = Image.new("L", ((x1 - x0) * 4, (y1 - y0) * 4), 0)
    spots = [((x - x0) * 4, (y - y0) * 4) for x, y in points]
    pen = ImageDraw.Draw(image)
    (pen.ellipse if ellipse else pen.polygon)(spots, fill=255)
    mask[y0:y1, x0:x1] = np.asarray(image).reshape(y1 - y0, 4, x1 - x0, 4).mean((1, 3)) > 127
    return mask


# ---------------------------------------------------------------- sky and sea


def draw_sky(a):
    y, x = np.mgrid[0:HORIZON, 0:WIDTH].astype(float)
    t = y / HORIZON
    far = np.hypot((x - SUN) * 0.62, y - SUN_Y - 1)
    field = 9.2 * t**1.45 - 1.9 * t * np.minimum(1, np.abs(x - SUN) / 330) + 3.4 * np.exp(-far / 42)
    a[:HORIZON] = dither(field, SKY)
    if STAGE > 1:
        return
    r = rng("title stars")
    for _ in range(95):
        sx, sy = r.randrange(WIDTH), int(r.random() ** 1.7 * 112)
        pixel(a, sx, sy, mix(SKY[3], rgb("f4ecff"), r.choice((0.3, 0.45, 0.8)) * (1 - sy / 150)))


def cloud(a, cx, cy, length, height, name):
    """A long flat cloud: its belly lit by the sun, its back in the colour of the sky above."""
    r = rng("title cloud", name)
    mask = np.zeros((HEIGHT, WIDTH), bool)
    for _ in range(int(length / 7)):
        u = r.uniform(-1, 1)
        w, h = r.uniform(0.12, 0.34) * length * (1.1 - abs(u)), height * (1.1 - abs(u)) * r.uniform(0.35, 1)
        x, y = cx + u * length / 2, cy - h * 0.35 + r.uniform(-1, 1)
        mask |= polygon([(x - w / 2, y - h / 2), (x + w / 2, y + h / 2)], True)
    mask[cy + 2 :] = False
    near = max(0, 1 - abs(cx - SUN) / 420)
    low = min(1, cy / 185)
    back, middle = mix(SKY[3], SKY[6], low), mix(SKY[5], SKY[8], low)
    belly = mix(SKY[6], SKY[10], low * (0.45 + 0.55 * near))
    for x in np.flatnonzero(mask.any(0)):
        column = np.flatnonzero(mask[:, x])
        top, foot = column[0], column[-1]
        for y in column:
            u = (y - top + 1) / (foot - top + 2) + (BAYER[y % 4, x % 4] - 0.5) * 0.25
            pixel(a, x, y, belly if u > 0.72 else middle if u > 0.4 else back)


def draw_sun(a):
    for y in range(SUN_Y - 13, min(SUN_Y + 14, HORIZON)):
        for x in range(SUN - 14, SUN + 15):
            far = math.hypot(x - SUN, y - SUN_Y)
            if far < 12.5:
                a[y, x] = (*(rgb("fffbea") if far < 10.5 else BRIGHT), 255)


def draw_sea(a):
    y, x = np.mgrid[HORIZON:280, 0:WIDTH].astype(float)
    depth = (y - HORIZON) / 62
    a[HORIZON:280] = dither(5.6 - 5.2 * depth**0.7 - 2.3 * np.minimum(1, np.abs(x - SUN) / 300), SEA, 0.7)
    r = rng("title sea")
    for row in range(HORIZON + 1, 280):
        d = (row - HORIZON) / 62
        for _ in range(int(16 - 8 * d)):
            sx, n = r.randrange(WIDTH), r.randint(2, 4 + int(7 * d))
            for i in range(n):
                if sx + i < WIDTH:
                    a[row, sx + i, :3] = mix(tuple(int(c) for c in a[row, sx + i, :3]), SEA[6] if r.random() < 0.9 else LIGHT, 0.22)
        spread = 9 + 30 * d
        for _ in range(int(9 + 5 * d)):
            sx, n = int(r.gauss(SUN, spread * 0.55)), r.randint(2, 5 + int(6 * d))
            near = abs(sx - SUN) / spread
            fill(a, sx, row, sx + n, row, rgb("fff3d2") if near < 0.35 and r.random() < 0.8 - 0.4 * d else LIGHT if near < 1 else SEA[6])


def ridge(a, points, color, rim=None, name="", foot=300):
    """Land as a line of points with everything below it filled, a little rough."""
    xs, ys = zip(*points)
    r = rng("title ridge", name)
    rough = 0.0
    for x in range(max(0, xs[0]), min(WIDTH, xs[-1] + 1)):
        rough = rough * 0.8 + r.uniform(-0.7, 0.7)
        y = round(float(np.interp(x, xs, ys)) + rough)
        fill(a, x, y, x, foot, color)
        if rim:
            pixel(a, x, y, rim)


def draw_coast(a):
    ridge(a, [(0, 176), (40, 180), (84, 187), (130, 193), (176, 198)], mix(SKY[7], SKY[5], 0.35), name="far east", foot=HORIZON + 1)
    ridge(a, [(452, 199), (500, 193), (548, 184), (590, 178), (640, 170)], mix(SKY[7], SKY[5], 0.35), name="far west", foot=HORIZON + 1)
    ridge(a, [(0, 192), (60, 200), (120, 213), (180, 229), (232, 249)], LAND, SKY[7], "near east")
    ridge(a, [(446, 247), (500, 228), (556, 212), (604, 203), (640, 192)], LAND, SKY[7], "near west")


def draw_woods(a):
    """The wooded slope between the city and the ledge: calm ground behind the knights."""
    r = rng("title woods")
    trees = []
    for _ in range(620):
        x = r.uniform(-5, 232)
        top = 204 + x * 0.19
        trees.append((r.uniform(top, 318), x))
    for y, x in sorted(trees):
        if y < 222 + x * 0.16 or x < 224 - (y - 250) * 0.35:
            near = min(1, max(0, (y - 205) / 100))
            size = 3 + 5 * near
            back = mix(LAND, mix(COLORS["pine"][1 if STAGE == 1 else 3], SHADE, 0.55 if STAGE == 1 else 0.25), near)
            mask = polygon([(x - size, y - size), (x + size, y + size * 0.8)], True)
            for Y, X in np.argwhere(mask):
                u = math.hypot(X - x + size * 0.5, Y - y - size * 0.7) / size
                a[Y, X] = (*(mix(back, SKY[8], 0.24 * (1 - 0.6 * near)) if u > 1.45 else back if u > 0.75 else mix(back, NIGHT, 0.18)), 255)


def ship(a, x, y, size):
    """A moored ship against the light: hull, masts and sails."""
    far = max(0, 1 - (y - 215) / 35)
    color, sail = mix(mix(SHADE, NIGHT, 0.3), HAZE, far * 0.5), mix(rgb("d99a8c"), HAZE, far * 0.6)
    half = size // 2
    deep = max(2, size // 5)
    for k, mast in enumerate((-half // 2, half // 2) if size > 11 else (0,)):
        tall = size + 2 if k == 0 else size - 1
        for low, high, wide in ((0.2, 0.52, 0.24), (0.58, 0.86, 0.17)):
            span = max(1, round(size * wide))
            fill(a, x + mast - span, y - round(tall * high), x + mast + span, y - round(tall * low), sail)
            fill(a, x + mast - span, y - round(tall * high), x + mast + span, y - round(tall * high), color)
            fill(a, x + mast - span, y - round(tall * high), x + mast - span, y - round(tall * low), mix(sail, color, 0.45))
        fill(a, x + mast, y - tall, x + mast, y, color)
    for i in range(deep):
        fill(a, x - half + i, y + i, x + half - i, y + i, color)
    fill(a, x - half - 1, y - 1, x - half + 1, y - 1, color)
    fill(a, x + half - 1, y - 1, x + half + 2, y - 1, color)


# ---------------------------------------------------------------- the city

ROOFS = [COLORS[name][2] for name in ("terra", "terra", "terra", "red", "slate", "slate", "wood", "ochre")]
WALLS = [COLORS[name][3] for name in ("plaster", "cream", "stone", "plaster", "wood")]
SQUARE = (392, 293, 56, 11)  # the market place: middle and half axes


def quay(x):
    return 244 + 9 * math.exp(-(((x - 345) / 75) ** 2))


def house(a, x, foot, w, far, r, big=False):
    """A house seen from above and from its dark side -> whether its roof lies open to us. far is 1 at the harbour and 0 in front."""

    def seen(c, dark=0.5):
        return mix(mix(mix(c, SHADE, dark * DUSK), HAZE, far * (0.3 + 0.2 * DUSK)), NIGHT, (0.3 if STAGE == 1 else 0.12) * (1 - far))

    wall_height = max(2, round(w * (0.42 if not big else 0.55)))
    roof_height = max(3, round(w * (0.5 if not big else 0.42)))
    roof, wall = r.choice(ROOFS), r.choice(WALLS)
    dark, mid, pale = seen(roof, 0.66), seen(roof, 0.5), seen(roof, 0.34)
    front, front_dark = seen(wall, 0.62), seen(wall, 0.76)
    light = mix(mix(LIGHT, HAZE, far * 0.35), mid, 0.5 - 0.35 * far)
    top = foot - wall_height - roof_height
    side = 1 if x + w / 2 < SUN else -1  # where the sun is
    fill(a, x, foot - wall_height, x + w - 1, foot, front)
    fill(a, x, foot - wall_height, x + w - 1, foot - wall_height, front_dark)
    shady = x if side > 0 else x + w - 1
    fill(a, min(shady, shady + side * (w // 6)), foot - wall_height, max(shady, shady + side * (w // 6)), foot, front_dark)
    gable = r.random() < 0.38 and not big
    for i in range(roof_height):
        t = i / max(1, roof_height - 1)
        inset = round((1 - t) * (w / 2 if gable else w * 0.14))
        x0, x1 = x - 1 + inset, x + w - inset
        y = top + i
        if gable:
            fill(a, x0, y, x1, y, front if i > 1 else dark)
            thick = max(1, w // 9)
            fill(a, x0, y, min(x0 + thick, x1), y, light if side < 0 else dark)
            fill(a, max(x1 - thick, x0), y, x1, y, light if side > 0 else dark)
        else:
            fill(a, x0, y, x1, y, mid if (i // 2) % 2 or w < 14 else dark)
            if w >= 14:
                for k in range(x0 + (i // 2 % 2) * 2, x1, 5):
                    pixel(a, k, y, pale if r.random() < 0.3 else dark)
            if i == 0:
                fill(a, x0, y, x1, y, mix(light, BRIGHT, 0.3))
            edge = x1 if side > 0 else x0
            pixel(a, edge, y, light)
    if not gable:
        fill(a, x - 1, foot - wall_height, x + w, foot - wall_height, front_dark)
    if w >= 10 and r.random() < 0.6:  # chimney
        cx = x + r.randint(w // 4, max(w // 4, w * 3 // 4 - 2))
        size = max(1, w // 12)
        cy = top + (roof_height // 3 if gable else 0)
        fill(a, cx, cy - 2 - size * 2, cx + size, cy + 1, seen(COLORS["stone"][1]))
        fill(a, cx, cy - 2 - size * 2, cx + size, cy - 2 - size * 2, light)
    # Lamps are lit here and there: the city wakes up.
    size = 1 if w < 15 else 2
    step = max(3, w // 4)
    for wx in range(x + step // 2 + 1, x + w - size, step):
        lit = r.random() < LAMPS
        tall = min(size + 1, wall_height - 2)
        if tall > 0:
            wy = foot - wall_height + max(1, wall_height // 3)
            fill(a, wx, wy, wx + size - 1, wy + tall - 1, rgb("ffc978") if lit else mix(front_dark, NIGHT, 0.4))
    return not gable


HALL = (392, 323, 62)  # the town hall: middle, foot and width


def town_hall(a):
    """The largest house at the market place, seen from behind: stone, a high wooden roof and banners on its ridge."""
    cx, foot, w = HALL
    x0, x1 = cx - w // 2, cx + w // 2
    stone = [mix(mix(c, SHADE, 0.5 * DUSK), HAZE, 0.12) for c in COLORS["stone"]]
    roof = [mix(mix(c, SHADE, 0.45 * DUSK), HAZE, 0.1) for c in COLORS["wood"]]
    light = mix(LIGHT, HAZE, 0.1)
    eaves, ridge_line = foot - 14, foot - 31
    fill(a, x0, eaves, x1, foot, stone[3])
    for y in range(eaves, foot + 1, 3):
        for x in range(x0 + (y // 3 % 2) * 3, x1, 6):
            fill(a, x, y, x + 1, y, stone[2])
    for x in range(x0, x1 + 1, w // 5):  # buttresses between the windows
        fill(a, x, eaves, min(x + 1, x1), foot, stone[1])
        fill(a, min(x + 1, x1), eaves, min(x + 1, x1), foot, stone[4])
    for x in range(x0 + 5, x1 - 5, w // 5):
        fill(a, x, eaves + 4, x + 3, eaves + 9, stone[0])
        fill(a, x + 1, eaves + 3, x + 2, eaves + 9, rgb("ffc978") if STAGE == 1 else mix(SKY[4], NIGHT, 0.35))
        fill(a, x, eaves + 6, x + 3, eaves + 6, stone[0])
    for y in range(ridge_line, eaves + 1):
        inset = round((eaves - y) * 0.42) - 2
        fill(a, x0 + inset, y, x1 - inset, y, roof[2 if (y - ridge_line) % 3 else 1])
        for x in range(x0 + inset + (y % 2) * 3, x1 - inset, 7):
            pixel(a, x, y, roof[3])
        pixel(a, x0 + inset, y, light)
    inset = round((eaves - ridge_line) * 0.42) - 2
    fill(a, x0 + inset, ridge_line, x1 - inset, ridge_line, BRIGHT)
    fill(a, x0 - 2, eaves + 1, x1 + 2, eaves + 1, stone[0])
    for x in (x0 + inset + 2, cx, x1 - inset - 2):  # banners
        tall = 15 if x == cx else 11
        fill(a, x, ridge_line - tall, x, ridge_line, mix(COLORS["wood"][1], NIGHT, 0.3))
        for i in range(8):
            cloth = COLORS["red"][3 if i % 4 < 2 else 2]
            fill(a, x + 1 + i, ridge_line - tall + (i // 3), x + 1 + i, ridge_line - tall + 4 + (i // 3) - (1 if i == 7 else 0), mix(cloth, LIGHT, 0.25))


TEMPLE = (586, 208)  # middle of its steps


def draw_temple(a):
    """The old temple on the mountain: broken columns, half a gable, ivy, and a way down to the city."""
    cx, foot = TEMPLE
    stone = [mix(c, SKY[6], 0.42) for c in COLORS["marble"]]
    dark, ivy = mix(SKY[4], SHADE, 0.35), mix(COLORS["pine"][1], SKY[5], 0.35)
    for i in range(46):  # the way
        x, y = cx - 6 - round(20 * math.sin(i * 0.11)) - i // 2, foot + 3 + i
        if y < quay(x):
            fill(a, x, y, x + 1 + i // 14, y, mix(SKY[8], SKY[5], 0.45))
    fill(a, cx - 30, foot + 1, cx + 30, foot + 6, LAND)
    for i, half in enumerate((23, 25, 27)):  # steps
        fill(a, cx - half, foot - 2 + i, cx + half, foot - 2 + i, stone[3 - i])
        pixel(a, cx - half, foot - 2 + i, BRIGHT)
    top = foot - 21
    fill(a, cx - 17, top + 2, cx + 15, foot - 3, dark)  # the hall behind the columns
    fill(a, cx - 3, foot - 14, cx + 3, foot - 3, mix(dark, NIGHT, 0.5))  # the gate, half open
    fill(a, cx - 3, foot - 14, cx - 1, foot - 3, stone[1])
    for k, x in enumerate(range(cx - 20, cx + 21, 8)):
        tall = (18, 18, 18, 18, 12, 7)[k]
        fill(a, x, foot - 2 - tall, x + 2, foot - 3, stone[2])
        fill(a, x, foot - 2 - tall, x, foot - 3, mix(stone[5], BRIGHT, 0.5))
        fill(a, x + 2, foot - 2 - tall, x + 2, foot - 3, stone[1])
        if tall == 18:
            fill(a, x - 1, foot - 2 - tall, x + 3, foot - 2 - tall, stone[4])
    fill(a, cx - 22, top - 1, cx + 8, top, stone[3])
    fill(a, cx - 22, top - 2, cx + 7, top - 2, mix(stone[5], BRIGHT, 0.4))
    for i in range(8):  # the gable breaks off behind its top
        x0, x1 = cx - 21 + round(i * 2.7), min(cx + 21 - round(i * 2.7), cx + 5 - (i * 3 % 4))
        if x1 >= x0:
            fill(a, x0, top - 3 - i, x1, top - 3 - i, stone[2])
            fill(a, x0, top - 3 - i, min(x0 + 2, x1), top - 3 - i, mix(stone[5], BRIGHT, 0.6))
    for x, y, w, h in ((22, 1, 5, 3), (29, 3, 4, 2), (-31, 2, 4, 2)):  # fallen blocks
        fill(a, cx + x, foot + y - h, cx + x + w, foot + y, stone[2])
        fill(a, cx + x, foot + y - h, cx + x + w, foot + y - h, stone[4])
    r = rng("title ivy")
    for x, y, tall in ((cx - 12, top - 1, 9), (cx - 10, top, 6), (cx + 5, top, 12), (cx + 13, foot - 14, 9), (cx + 20, foot - 8, 5)):
        for i in range(tall):
            fill(a, x - r.randint(0, 1), y + i, x + r.randint(0, 2), y + i, ivy)
    for x, tall in ((cx - 37, 17), (cx - 43, 12), (cx + 36, 19), (cx + 43, 14)):  # cypresses
        base = foot + 10 if x < cx else foot + 1
        for i in range(tall):
            half = round(2.8 * min(1, (i + 1) / tall * 1.7)) if i < tall - 2 else 0
            fill(a, x - half, base - tall + i, x + half, base - tall + i, ivy)
            pixel(a, x - half, base - tall + i, mix(LIGHT, ivy, 0.35))


def scar(a, x, foot, w, r):
    """What the war left of a roof and what was mended since: fresh planks, bare beams, a crack in the wall."""
    wall, roof = max(2, round(w * 0.42)), max(3, round(w * 0.5))
    top, kind = foot - wall - roof, r.random()
    x0, x1 = x + w // 4, x + w // 4 + max(4, w // 3)
    if kind < 0.45:  # new planks
        for y in range(top + 2, top + roof - 1):
            fill(a, x0, y, x1, y, mix(COLORS["plank"][5 if y % 3 else 3], SHADE, 0.22))
    elif kind < 0.75:  # a hole with new beams across
        gap, beam = mix(COLORS["wood"][0], SHADE, 0.35), mix(COLORS["plank"][4], SHADE, 0.15)
        for i in range(roof - 4):
            fill(a, x0 + (i * 5 % 3), top + 3 + i, x1 - (i * 7 % 4), top + 3 + i, gap)
        for y in range(top + 5, top + roof - 1, 4):
            fill(a, x0, y, x1, y, beam)
        fill(a, (x0 + x1) // 2, top + 2, (x0 + x1) // 2, top + roof - 1, mix(beam, LIGHT, 0.3))
    else:  # scaffold in front of the wall
        beam = mix(COLORS["plank"][4], SHADE, 0.1)
        for bx in range(x, x + w + 1, max(4, w // 3)):
            fill(a, bx, top + roof // 2, bx, foot, beam)
        for y in (foot - wall, top + roof // 2):
            fill(a, x - 1, y, x + w, y, mix(beam, LIGHT, 0.4))
    cx, cy = x + w - w // 4, foot - wall + 1
    for i in range(wall - 1):
        pixel(a, cx + (i // 2) % 2, cy + i, mix(SHADE, NIGHT, 0.5))


def draw_city(a):
    for x in range(WIDTH):
        y = round(quay(x))
        fill(a, x, y, x, HEIGHT - 1, STREET)
        fill(a, x, y, x, y + 1, mix(LIGHT, HAZE, 0.4))
        fill(a, x, y + 2, x, y + 3, mix(SHADE, HAZE, 0.5))
    for x, y, size in ((404, 221, 9), (268, 224, 9), (432, 234, 13), (286, 237, 15), (378, 241, 19)):
        ship(a, x, y, size)
    for pier in (318, 392, 448):
        fill(a, pier, round(quay(pier)) - 7, pier + 2, round(quay(pier)), mix(SHADE, HAZE, 0.3))

    r, war = rng("title city"), rng("title war")
    cx, cy, rx, ry = SQUARE
    # The paved yard around the town hall, then the market place itself.
    for mx, my, wide, deep, dark in ((HALL[0], HALL[1] - 4, 52, 15, 0.56), (cx, cy, rx, ry, 0.28)):
        for y in range(my - deep, my + deep + 1):
            half = int(wide * math.sqrt(1 - ((y - my) / (deep + 0.5)) ** 2))
            for x in range(mx - half, mx + half + 1):
                pixel(a, x, y, mix(COLORS["cobble"][3], SHADE, dark * DUSK + 0.12 * ((x // 2 + y) % 2)))
    for i in range(9):  # stalls and the trees of the small park
        x, y = cx - 42 + i * 10 + r.randint(-2, 2), cy + r.randint(-5, 2)
        if 3 <= i <= 5:
            leaf = mix(COLORS["leaf"][2], SHADE, 0.45)
            fill(a, x - 2, y - 7, x + 2, y - 3, leaf)
            fill(a, x - 3, y - 6, x + 3, y - 4, leaf)
            fill(a, x - 2, y - 7, x + 1, y - 7, mix(COLORS["leaf"][4], LIGHT, 0.5))
            fill(a, x, y - 2, x, y, mix(COLORS["wood"][1], SHADE, 0.4))
        else:
            fill(a, x - 2, y - 3, x + 3, y - 3, mix(LIGHT, COLORS[r.choice(("red", "cream", "blue"))][3], 0.5))
            fill(a, x - 2, y - 2, x + 3, y - 2, mix(COLORS["red"][2], SHADE, 0.3))
            fill(a, x - 1, y - 1, x + 2, y, mix(COLORS["wood"][1], SHADE, 0.4))

    foot, w, built = 253.0, 8.0, False
    while foot < HEIGHT + 34:
        if foot > HALL[1] and not built:
            town_hall(a)
            built = True
        far = max(0.0, 1 - (foot - 250) / 95)
        x = 150 - r.randint(0, int(w))
        while x < WIDTH:
            width = max(6, round(w * r.uniform(0.75, 1.35)))
            base = round(foot + r.uniform(-0.12, 0.12) * w)
            big = r.random() < 0.05
            inside = abs(x + width / 2 - cx) < rx + width * 0.3 and base - width * 0.95 < cy + ry and base > cy - ry + 1
            hall = abs(x + width / 2 - HALL[0]) < HALL[2] / 2 + width / 2 + 2 and HALL[1] - 30 < base < HALL[1] + 2 + width * 0.8
            if base > quay(x) + 4 and not inside and not hall:
                open_roof = house(a, x, base, round(width * 1.5) if big else width, far, r, big)
                if STAGE > 1 and open_roof and width >= 14 and not big and war.random() < 0.4:
                    scar(a, x, base, width, war)
            x += width + (r.randint(2, 5) if r.random() < 0.2 else 1 if w > 12 else 0)
        foot += w * 0.72
        w *= 1.15


def draw_smoke(a):
    r = rng("title smoke")
    for x, y, tall in ((468, 268, 44), (348, 272, 30), (560, 262, 50), (286, 262, 30)):
        for i in range(tall):
            t = i / tall
            cx = x + 5 * math.sin(i * 0.13 + x) + t * 7
            for k in range(-2, 3):
                X, Y = round(cx + k), y - i
                if abs(k) <= 0.6 + 1.9 * t and r.random() < 0.95 - 0.6 * t:
                    a[Y, X, :3] = mix(tuple(int(c) for c in a[Y, X, :3]), SMOKE, 0.42 * (1 - t))


# ---------------------------------------------------------------- the ledge and the knights


def ground(x):
    """Height of the ledge's edge."""
    return float(np.interp(x, [0, 40, 90, 150, 205, 260, 292, 304], [287, 291, 296, 299, 302, 305, 309, 318]))


def draw_ledge(a):
    r = rng("title ledge")
    rock = ROCK
    cliff = [(296, 311), (305, 318), (301, 329), (308, 341), (299, 353), (303, 361)]
    mask = polygon([(-2, 287), *((x, ground(x)) for x in range(0, 296, 5)), *cliff, (-2, 361)])
    # Blocks of rock: every pixel belongs to its nearest point, which has one brightness.
    spots = [(r.uniform(0, 315), r.uniform(290, 365), r.choice((0, 1, 1, 2, 2, 3))) for _ in range(85)]
    Y, X = np.mgrid[0:HEIGHT, 0:WIDTH]
    far = np.stack([np.abs(X - x) * 0.7 + np.abs(Y - y) * 1.3 for x, y, _ in spots])
    nearest = np.argsort(far, 0)[:2]
    gap = np.diff(np.take_along_axis(far, nearest, 0), axis=0)[0]
    for y, x in np.argwhere(mask):
        tone = spots[nearest[0, y, x]][2] if gap[y, x] > 1.3 else 0
        tone += 1 if x > 284 and tone else 0
        a[y, x] = (*rock[min(tone, 4)], 255)
    for x in range(0, 297):  # turf
        y = round(ground(x))
        deep = 5 + r.randint(0, 3) + (2 if (x // 7) % 3 == 0 else 0)
        for i in range(deep):
            a[y + i, x] = (*mix(COLORS["leaf"][2 if i < 2 else 1], DEEP, 0.3 + 0.1 * i), 255)
        pixel(a, x, y, mix(COLORS["olive"][4], LIGHT, 0.35 + 0.35 * x / 297))
    for y, x in np.argwhere(mask & ~np.roll(mask, -1, 1)):
        if x > 282:
            a[y, x] = (*LIGHT, 255)
            a[y, x - 1] = (*mix(LIGHT, rock[4], 0.6), 255)


def draw_grass(a):
    r = rng("title grass")
    for x in range(0, 294):
        if r.random() < 0.5:
            y, tall, lean = round(ground(x)), r.choice((2, 2, 3, 3, 4, 6)), r.choice((0, 1, 1))
            c = mix(COLORS["leaf"][2], SHADE, 0.4)
            for i in range(tall):
                pixel(a, x + (lean if i > tall // 2 else 0), y - i, mix(c, LIGHT, 0.65) if i >= tall - 1 else c)


GROWN = 1.28  # how much larger the knights are than the numbers they are drawn with


class Figure:
    """A child seen from behind. Parts are laid on one another, then the light of the sun runs along its edge."""

    def __init__(self, x, y):
        self.x, self.y = x, y
        self.a = np.zeros((HEIGHT, WIDTH, 4), np.uint8)

    def part(self, colors, *points, ellipse=False, seam=True):
        mask = polygon([(self.x + x * GROWN, self.y + y * GROWN) for x, y in points], ellipse)
        if not mask.any():
            return
        columns = np.flatnonzero(mask.any(0))
        x0, x1 = columns[0], columns[-1]
        tones = [mix(c, SHADE, TINT) for c in colors]
        for y, x in np.argwhere(mask):
            t = (x - x0 + 0.5) / (x1 - x0 + 1)
            self.a[y, x] = (*tones[0 if t < 0.34 else 1 if t < 0.76 else 2], 255)
        if not seam:
            return
        edge = around(mask) & (self.a[..., 3] > 0)
        lower = np.zeros_like(edge)
        lower[1:] = mask[:-1]
        self.a[edge & lower] = (*mix(colors[0], NIGHT, 0.7), 255)

    def finish(self, picture):
        solid = self.a[..., 3] > 0
        right, above = np.roll(solid, -1, 1), np.roll(solid, 1, 0)
        self.a[solid & ~above] = (*LIGHT, 255)
        self.a[solid & ~right] = (*BRIGHT, 255)
        rim = around(solid)
        dark = np.zeros_like(self.a)
        left = np.roll(solid, -1, 1) & ~solid
        dark[rim & left] = (*NIGHT, 255)
        over(picture, dark)
        over(picture, self.a)


def tones(name, k=1):
    return COLORS[name][k : k + 3]


HAIR = {"brown": [rgb("4a2f2b"), rgb("6d4636"), rgb("8f6044")], "black": tones("black", 0), "blond": tones("sand", 2), "dark": [rgb("33262b"), rgb("4b383a"), rgb("675048")]}

SKIN = {"light": tones("skin", 1), "tan": tones("skin", 0)}


def knight(picture, x, sitting, top, hair, style, skin="light", legs="dark", size=1.0, turn=0, extra=(), tall=(12, 14)):
    """One of the eight from behind. turn moves the head a little to one side, as if looking at a friend; tall is the
    length of legs and trunk, which is what tells an adult from a child."""
    f = Figure(x, round(ground(x)) + (2 if sitting else 1))
    k, (leg, trunk) = size, tall
    shirt, trousers, flesh = top if isinstance(top, list) else tones(top, 1), tones(legs, 0), SKIN[skin]
    if sitting:
        hip = 0
        f.part(trousers, (-8 * k, -4), (8 * k, -4), (9 * k, 1), (-9 * k, 1))
    else:
        hip = -leg * k
        f.part(trousers, (-5 * k, hip - 2), (-0.6, hip - 2), (-1, 0), (-5 * k, 0))
        f.part(trousers, (0.6, hip - 2), (5 * k, hip - 2), (5 * k, 0), (1, 0))
        boot = -leg / 4
        f.part(tones("wood", 0), (-5.4 * k, boot), (-0.8, boot), (-0.8, 1), (-5.4 * k, 1))
        f.part(tones("wood", 0), (0.8, boot), (5.4 * k, boot), (5.4 * k, 1), (0.8, 1))
    shoulder = hip - trunk * k
    head = shoulder - 5.5
    for part in extra:
        part(f, hip, shoulder, head, False)
    if sitting:
        f.part(shirt, (-6 * k, shoulder + 1), (-8.5 * k, shoulder + 5), (-10 * k, -2), (-7 * k, -2), (-5 * k, shoulder + 7))
        f.part(shirt, (6 * k, shoulder + 1), (8.5 * k, shoulder + 5), (10 * k, -2), (7 * k, -2), (5 * k, shoulder + 7))
    else:
        f.part(flesh, (-8 * k, hip - 3), (-5 * k, hip), ellipse=True)
        f.part(flesh, (5 * k, hip - 3), (8 * k, hip), ellipse=True)
        f.part(shirt, (-5 * k, shoulder), (-8 * k, shoulder + 3), (-8.4 * k, hip - 2), (-5.4 * k, hip - 2), (-4 * k, shoulder + 6))
        f.part(shirt, (5 * k, shoulder), (8 * k, shoulder + 3), (8.4 * k, hip - 2), (5.4 * k, hip - 2), (4 * k, shoulder + 6))
    f.part(shirt, (-5 * k, shoulder), (5 * k, shoulder), (6.4 * k, shoulder + 4), (6 * k, hip), (-6 * k, hip), (-6.4 * k, shoulder + 4))
    f.part(flesh, (-2, head + 2), (2, head + 2), (2, shoulder + 1), (-2, shoulder + 1))
    locks = HAIR[hair]
    f.part(flesh, (turn - 7, head - 1.5), (turn + 7, head + 2.5), ellipse=True)
    f.part(flesh, (turn - 5, head - 5), (turn + 5, head + 5), ellipse=True)
    f.part(locks, (turn - 5.9, head - 7), (turn + 5.9, head + 2.6), ellipse=True)
    if style == "long":
        f.part(locks, (turn - 5.8, head - 1), (turn + 5.8, head - 1), (turn + 6.6, head + 8), (turn + 3, head + 11), (turn - 3, head + 10), (turn - 6.6, head + 8))
    elif style == "swept":  # full on top and laid to one side, short at the nape
        f.part(locks, (turn - 6.2, head - 0.6), (turn - 6.9, head - 3), (turn - 5, head - 7), (turn - 1, head - 9), (turn + 4, head - 8.4), (turn + 7, head - 5), (turn + 6.4, head - 0.6),
               (turn + 5.4, head + 3), (turn + 3.8, head + 5), (turn - 3.8, head + 5), (turn - 5.4, head + 3), seam=False)
        for lock in (((-4, -5.6), (1, -6), (5.4, -2.6)), ((-5, -2.4), (0, -2.6), (4, 0.6))):  # the way the hair is combed
            for (x0, y0), (x1, y1) in zip(lock, lock[1:]):
                line(f.a, *(round(v) for v in (f.x + (turn + x0) * GROWN, f.y + (head + y0) * GROWN, f.x + (turn + x1) * GROWN, f.y + (head + y1) * GROWN)), mix(locks[0], NIGHT, 0.45))
    elif style == "ears":
        f.part(locks, (turn - 6.4, head - 1), (turn + 6.4, head - 1), (turn + 6.4, head + 5), (turn - 6.4, head + 5))
    elif style == "braid":
        for i in range(4):
            f.part(locks, (turn - 2.2, head + 3 + i * 3), (turn + 2.2, head + 7 + i * 3), ellipse=True)
        f.part(tones("red", 2), (turn - 1.5, head + 14.5), (turn + 1.5, head + 16.5), ellipse=True)
    elif style == "spiky":
        for sx, tall in ((-4.2, 6.6), (-1.4, 8.6), (1.8, 9.4), (4.6, 7)):
            f.part(locks, (turn + sx - 2.4, head - 3), (turn + sx + 1, head - tall), (turn + sx + 2, head - 3), seam=False)
    elif style == "parting":
        f.part(locks, (turn - 4, head - 5), (turn + 2, head - 8.4), (turn + 7, head - 3), (turn + 6, head + 0.5), (turn + 2, head - 3), seam=False)
    for part in extra:
        part(f, hip, shoulder, head, True)
    f.finish(picture)


def wooden_sword(f, hip, shoulder, head, front):
    """Dardan's stick, stuck into the turf between him and Hasan."""
    if not front:
        wood = tones("plank", 2)
        f.part(wood, (13.6, -24), (15.6, -24), (15.6, 1), (13.6, 1))
        f.part(wood, (10.6, -19.6), (18.6, -19.6), (18.6, -17.6), (10.6, -17.6))


def pot_lid(f, hip, shoulder, head, front):
    """Hasan's shield, worn on his back."""
    if front:
        f.part(tones("iron", 3), (-6.4, shoulder + 0.5), (6.4, shoulder + 12), ellipse=True)
        f.part(tones("iron", 2), (-4, shoulder + 2.8), (4, shoulder + 9.8), ellipse=True)
        f.part(tones("wood", 2), (-1.6, shoulder + 4.9), (1.6, shoulder + 7.8), ellipse=True)


def cape(f, hip, shoulder, head, front):
    if front:
        f.part(tones("void", 1), (-5, shoulder), (5, shoulder), (7.5, hip * 0.6), (10, hip * 0.34), (3, hip * 0.5), (-6.5, hip * 0.5))


def satchel(f, hip, shoulder, head, front):
    if front:
        f.part(tones("wood", 1), (-5, shoulder), (-3.4, shoulder), (5.5, hip - 3), (4, hip - 2))
        f.part(tones("wood", 2), (2.5, hip - 5), (8.5, hip - 5), (8.5, hip + 1), (2.5, hip + 1))


def skirt(f, hip, shoulder, head, front):
    if not front:
        f.part(tones("green", 1), (-6, -6), (6, -6), (11, 2), (-11, 2))


def sword(f, hip, shoulder, head, front):
    """A real one now, in the place of the wooden one."""
    if not front:
        f.part(tones("iron", 3), (14.4, -24), (17.2, -24), (17.2, 1), (14.4, 1))
        f.part(tones("iron", 1), (10.8, -25.6), (20.8, -25.6), (20.8, -23.6), (10.8, -23.6))
        f.part(tones("wood", 1), (14.8, -32), (16.8, -32), (16.8, -25.6), (14.8, -25.6))
        f.part(tones("iron", 2), (14.2, -34), (17.4, -31), ellipse=True)


def pauldrons(f, hip, shoulder, head, front):
    """Padded leather on the shoulders, with silver on its edge."""
    if front:
        for side in (-1, 1):
            f.part(tones("black", 1), *((side * x, shoulder + y) for x, y in ((3.6, -0.6), (7.4, 0.6), (9.4, 4.6), (5, 5.4))))
            f.part(tones("iron", 3), *((side * x, shoulder + y) for x, y in ((9.4, 4), (9.4, 5.4), (5, 6.2), (5, 5))), seam=False)


def tunic(f, hip, shoulder, head, front):
    """The blue hem of Dardan's tunic below his jacket."""
    if front:
        f.part(tones("blue", 1), (-6.6, hip - 5), (6.6, hip - 5), (9.6, 0.6), (-9.6, 0.6))


def mail(f, hip, shoulder, head, front):
    """Hasan's shirt of mail shows at neck and hem, and his shoulders are sewn twice."""
    if front:
        f.part(tones("iron", 3), (-3.6, shoulder - 0.6), (3.6, shoulder - 0.6), (2.4, shoulder + 1.6), (-2.4, shoulder + 1.6))
        f.part(tones("iron", 2), (-7, -4), (7, -4), (7.4, 0), (-7.4, 0))
        for side in (-1, 1):
            f.part(tones("iron", 1), *((side * x, shoulder + y) for x, y in ((5, 0.6), (8, 3), (7.4, 4.4), (4.4, 2))), seam=False)


def dress(f, hip, shoulder, head, front):
    """Leona's cream dress, spread over the grass below the green gown with its stitched edge."""
    if not front:
        f.part(tones("cream", 2), (-7, -6), (7, -6), (11.4, 1.6), (-11.4, 1.6))
    else:
        f.part(tones("green", 1), (-6.4, hip - 6), (6.4, hip - 6), (10.4, 0), (-10.4, 0))
        for x in range(-8, 9, 4):
            f.part(tones("cream", 3), (x - 0.5, -2), (x + 0.6, -2), (x + 0.6, -1), (x - 0.5, -1), seam=False)


def knife(f, hip, shoulder, head, front):
    """Marven's belt with the knife and the small pouch."""
    if front:
        f.part(tones("wood", 1), (-6.2, hip - 4), (6.2, hip - 4), (6.2, hip - 2.2), (-6.2, hip - 2.2))
        f.part(tones("iron", 3), (3, hip - 3.6), (4.6, hip - 3.6), (4.6, hip + 3), (3, hip + 3))
        f.part(tones("wood", 2), (-5, hip - 3), (-1.6, hip - 3), (-1.6, hip + 1), (-5, hip + 1))


def draw_knights(a):
    """Everyone keeps their place, so that the children can be found again in the adults."""
    if STAGE == 1:
        knight(a, 42, False, "void", "brown", "spiky", legs="black", size=0.96, turn=1, extra=[cape])  # Mikael
        knight(a, 76, False, "wood", "brown", "parting", legs="iron", turn=1, extra=[satchel])  # Maksimo
        knight(a, 109, True, "green", "blond", "long", turn=1, extra=[skirt])  # Leona
        knight(a, 142, True, "blue", "brown", "short", turn=1, extra=[wooden_sword])  # Dardan
        knight(a, 181, True, "stone", "black", "spiky", skin="tan", size=1.14, turn=-1, extra=[pot_lid])  # Hasan
        knight(a, 213, True, "red", "brown", "braid", skin="tan", turn=-1)  # Lina
        knight(a, 244, False, "plank", "dark", "ears", legs="wood", size=1.08, turn=-1)  # Ivan
        knight(a, 276, False, "green", "dark", "swept", legs="wood", turn=-1)  # Marven
        return
    knight(a, 42, False, "void", "brown", "spiky", legs="black", size=1.02, turn=1, extra=[cape], tall=(18, 17))
    knight(a, 75, False, "wood", "brown", "parting", legs="iron", size=1.1, turn=1, extra=[satchel], tall=(18, 17))
    knight(a, 109, True, "green", "blond", "long", turn=1, extra=[dress], tall=(0, 17))
    knight(a, 142, True, tones("black", 1), "brown", "short", turn=1, extra=[sword, tunic, pauldrons], tall=(0, 18))
    knight(a, 183, True, "ash", "black", "spiky", skin="tan", size=1.16, turn=-1, extra=[mail], tall=(0, 17))
    knight(a, 214, True, "red", "brown", "braid", skin="tan", size=0.98, turn=-1, tall=(0, 17))
    knight(a, 245, False, "plank", "dark", "ears", legs="wood", size=1.14, turn=-1, tall=(17, 16))
    knight(a, 278, False, "green", "dark", "swept", legs="wood", size=1.06, turn=-1, extra=[knife], tall=(18, 17))


def draw_tree(a):
    """An old tree at the left edge, which frames the picture."""
    r = rng("title tree")
    bark = [mix(c, NIGHT, 0.55) for c in COLORS["wood"][:3]]
    trunk = polygon([(-4, 300), (30, 300), (24, 289), (16, 283), (11, 262), (9, 220), (14, 180), (22, 150), (15, 148), (4, 176), (-4, 190)])
    branch = polygon([(8, 200), (30, 168), (60, 146), (62, 149), (34, 175), (11, 212)])
    for x in range(40):
        trunk[round(ground(x)) + 1 :, x] = False
    for mask in (trunk, branch):
        for y, x in np.argwhere(mask):
            a[y, x] = (*bark[1 if (x * 3 + y // 5) % 4 else 0], 255)
        for y, x in np.argwhere(mask & ~np.roll(mask, -1, 1)):
            a[y, x] = (*mix(LIGHT, bark[2], 0.35), 255)
    leaves = np.zeros((HEIGHT, WIDTH), bool)
    clumps = []
    for _ in range(80):
        u = r.random()
        x, y = u * 92 - 14, 132 + r.gauss(0, 15) - 16 * (1 - u)
        clumps.append((x, y, r.uniform(6, 14) * (1.15 - 0.55 * u)))
    clumps.sort(key=lambda spot: spot[1])
    for x, y, size in clumps:
        mask = polygon([(x - size, y - size * 0.62), (x + size, y + size * 0.62)], True)
        for Y, X in np.argwhere(mask):
            u = (X - x) / size + (y - Y) / size
            noise = r.random()
            if noise < 0.1 and abs(u) > 0.7:
                continue
            a[Y, X] = (*mix(COLORS["leaf"][2 if u > 0.55 else 1 if u > -0.2 else 0], NIGHT, LEAVES), 255)
            leaves[Y, X] = True
    edge = leaves & ~np.roll(leaves, -1, 1)
    for y, x in np.argwhere(edge):
        if r.random() < 0.7:
            a[y, x] = (*mix(LIGHT, COLORS["leaf"][3], 0.35), 255)


def draw_birds(a):
    for x, y, size in ((402, 160, 3), (415, 154, 2), (424, 163, 2), (236, 172, 2), (246, 168, 2)):
        for i in range(size + 1):
            lift = -1 if i == size else -(i + 1) // 2
            pixel(a, x + i, y + lift, SKY[4])
            pixel(a, x - i, y + lift, SKY[4])


# ---------------------------------------------------------------- the logo

CREAM = ramp("b99f9c dcc5b0 f0dfc4 f9eed8 fffaec")
GOLD = COLORS["gold"]


def write(text, left, top, size, spacing):
    """Mask of a word; its letters are set apart by spacing. A space leaves room."""
    total = np.zeros((HEIGHT * FINE, WIDTH * FINE), bool)
    x = left
    for name in text:
        drawing, advance = LETTERS[name]
        pen = Pen(WIDTH, HEIGHT, x, top, size)
        drawing(pen)
        total |= pen.fine()
        x += advance * size / 100 + spacing
    return coarse(total), x - spacing


def letters(a, mask, top, size):
    b = np.zeros_like(a)
    rim = mask.copy()
    for _ in range(2):
        rim |= around(rim)
    b[rim] = (*NIGHT, 255)
    b[np.roll(rim, 2, 0) & ~rim] = (*NIGHT, 150)
    for y, x in np.argwhere(mask):
        t = (y - top) / size
        b[y, x] = (*CREAM[4 if t < 0.3 else 3 if t < 0.6 else 2 if t < 0.88 else 1], 255)
    over(a, b)


def curve(points, n=4000):
    """A smooth line through points (x, y, thickness)."""
    p = np.array([points[0], *points, points[-1]], float)
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1 : i + 3]
        for t in np.linspace(0, 1, n // (len(p) - 3), endpoint=False):
            out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t**2 + (3 * p1 - p0 - 3 * p2 + p3) * t**3))
    return out


def strand(a, points):
    """One thread of gold with its glow. Where it is thin it is a line of light."""
    mask = np.zeros((HEIGHT, WIDTH), bool)
    big = Image.new("L", (WIDTH * 4, HEIGHT * 4), 0)
    pen = ImageDraw.Draw(big)
    spots = curve(points)
    for x, y, w in spots:
        if w < 2.4:
            continue
        pen.ellipse([(x - w / 2) * 4, (y - w / 2) * 4, (x + w / 2) * 4, (y + w / 2) * 4], fill=255)
    mask = np.asarray(big).reshape(HEIGHT, 4, WIDTH, 4).mean((1, 3)) > 120
    for x, y, w in spots:
        if 0 <= int(y) < HEIGHT and 0 <= int(x) < WIDTH:
            mask[int(y) : int(y) + (2 if w >= 1.5 else 1), int(x)] = True
    thick = np.zeros((HEIGHT, WIDTH), bool)
    for x, y, w in spots:
        if w >= 2.4:
            thick[int(y) - 5 : int(y) + 6, int(x) - 5 : int(x) + 6] = True
    b = np.zeros_like(a)
    ring = mask.copy()
    for alpha in (80, 44, 20):
        ring2 = ring | around(ring)
        b[ring2 & ~ring] = (*GOLD[2], alpha)
        ring = ring2
    rim = mask & thick
    for _ in range(2):
        rim = rim | around(rim)
    b[rim & thick] = (*NIGHT, 255)
    upper, lower = np.roll(mask, 1, 0), np.roll(mask, -1, 0)
    b[mask] = (*GOLD[3], 255)
    b[mask & ~upper] = (*GOLD[4], 255)
    if STAGE > 1:  # a bright sky needs a deeper gold, and a shadow below it
        b[np.roll(mask, 1, 0) & ~mask & ~thick] = (*GOLD[0], 150)
        b[mask & ~thick] = (*GOLD[2], 255)
    b[mask & ~upper & thick] = (*GOLD[5], 255)
    b[mask & ~lower & thick] = (*GOLD[1], 255)
    over(a, b)


def draw_logo(a):
    top, size, sign = 70, 62, 84
    middle = top + size // 2 + 1
    # The chi stands right above the sun; the other letters keep the same distance from it on both sides.
    room = 45
    _, width = write("NE", 0, 0, size, 3)
    left = SUN - room - width
    start, _ = write("NE", left, top, size, 3)
    end, right = write("UM", SUN + room, top, size, 3)
    _, small = write("VIGILANS", 0, 0, 24, 13)
    first, _ = write("VIGILANS", (left + right - small) / 2, 26, 24, 13)
    letters(a, first, 26, 24)
    letters(a, start | end, top, size)
    # The thread rises from the sun, swings below the first letters and runs into the foot of the chi.
    foot = middle + sign * 0.42
    strand(a, [(SUN, SUN_Y - 8, 1), (SUN - 22, SUN_Y - 15, 1), (SUN - 78, 167 if STAGE == 1 else 158, 1), (left + 6, 157, 1), (left - 10, 148, 1), (left + 14, 142, 1), (SUN - 64, 143, 1.6), (SUN - 33, foot + 1, 2)])
    strand(a, [(SUN + 32, foot + 2, 2), (SUN + 62, 143, 1.6), (right - 30, 143, 1), (right + 16, 138, 1), (right + 34, 131, 1), (right + 30, 126, 1)])
    sheet = emblem(sign, 8)
    over(a, sheet, SUN - sheet.shape[1] // 2, middle - sheet.shape[0] // 2)


def draw(stage):
    enter(stage)
    a = np.zeros((HEIGHT, WIDTH, 4), np.uint8)
    draw_sky(a)
    for number, place in enumerate(((120, 156, 190, 11), (520, 148, 210, 13), (236, 176, 130, 6), (430, 178, 150, 7), (590, 100, 150, 10), (100, 74, 130, 8), (350, 187, 90, 4))):
        cloud(a, *place, number)
    draw_sun(a)
    draw_sea(a)
    draw_coast(a)
    draw_temple(a)
    draw_city(a)
    draw_woods(a)
    draw_smoke(a)
    draw_birds(a)
    draw_ledge(a)
    draw_tree(a)
    draw_knights(a)
    draw_grass(a)
    draw_logo(a)
    return a


def show_emblem():
    """The emblem alone, large and as small as in the tab of a browser, on light, dark and blue ground."""
    b = np.zeros((176, 400, 4), np.uint8)
    b[...] = (*rgb("171a3a"), 255)
    over(b, emblem(144, 10), 6, 6)
    for column, ground in enumerate((rgb("dfe1e8"), rgb("2b2c33"), SKY[2])):
        x = 180 + column * 72
        fill(b, x, 8, x + 67, 167, ground)
        for size, middle in ((52, 42), (28, 98), (14, 138)):
            sign = emblem(size, 2, 1)
            over(b, sign, x + 34 - sign.shape[1] // 2, 8 + middle - sign.shape[0] // 2)
    return b


def main():
    """Draws the stages named on the command line, or all of them."""
    os.makedirs(PREVIEW, exist_ok=True)
    stages = [int(name) for name in sys.argv[1:]] or list(STAGES)
    for stage in stages:
        scale(draw(stage), 2).convert("RGB").save(os.path.join(PREVIEW, f"title-stage-{stage}.png"))
    enter(1)
    scale(show_emblem(), 4).convert("RGB").save(os.path.join(PREVIEW, "emblem.png"))
    print(f"title of {WIDTH} by {HEIGHT} pixels, stages {stages}, and the emblem")


if __name__ == "__main__":
    main()
