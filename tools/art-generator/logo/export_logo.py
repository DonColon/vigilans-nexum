"""Draws the logo of the title screen into src/assets/title, and a preview to output/.

The name stands in one line, in smooth gold. The X of NEXUM is two crossed swords, held by the knot of the bond. The
thread of the bond runs below the name and through their hilts.

Run: python tools/art-generator/logo/export_logo.py  (needs numpy and Pillow, see ../README.md)
"""

import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))  # for lib.py, which all the art shares

from letters import coarse, FINE, LETTERS, Pen  # noqa: E402
from lib import around, over, pixel, rgb, save_png, scale  # noqa: E402

ASSETS = os.path.join(HERE, "..", "..", "..", "src", "assets", "title")
PREVIEW = os.path.join(HERE, "output")
WIDTH, HEIGHT = 600, 92
FRAMES, COLUMNS = 16, 4
SIZE, TOP = 46, 16
GAP = 24  # between the two words
MIDDLE = TOP + SIZE // 2
# From the top of the letters to their foot: one soft run of gold, nothing cut into it.
GOLD = [(0.0, rgb("fff3b8")), (0.3, rgb("ffdc6a")), (0.62, rgb("f2b534")), (1.0, rgb("c9821f"))]
SHINE = rgb("fffdf0")
THREAD = [rgb("5f4216"), rgb("8a5f1e"), rgb("b98528"), rgb("ffe391")]
OUTLINE = rgb("070912")


def golden(fine, frame):
    """Fills a shape with the run of gold, and with the light that wanders across the name."""
    a = np.zeros((HEIGHT, WIDTH, 4), np.uint8)
    places, colours = zip(*GOLD)
    # The light crosses the name in the first half of the round and is gone in the second.
    light = -60 + (WIDTH + 120) * frame / (FRAMES * 0.55)
    for y, x in np.argwhere(coarse(fine)):
        t = np.clip((y - TOP) / SIZE, 0, 1)
        colour = np.array([np.interp(round(t * 16) / 16, places, [c[i] for c in colours]) for i in range(3)])
        far = abs(x + (y - MIDDLE) * 0.5 - light)
        share = 0.85 if far < 5 else 0.45 if far < 11 else 0.18 if far < 17 else 0
        a[y, x] = (*np.round(colour + (np.array(SHINE) - colour) * share).astype(int), 255)
    return a


def word(text):
    """The letters of a word with their places, and its width."""
    x, placed = 0, []
    for name in text:
        draw, advance = LETTERS[name]
        placed.append((draw, x))
        x += advance * SIZE / 100
    return placed, x


def word_mask(placed, left):
    total = np.zeros((HEIGHT * FINE, WIDTH * FINE), bool)
    for draw, x in placed:
        pen = Pen(WIDTH, HEIGHT, left + x, TOP, SIZE)
        draw(pen)
        total |= pen.fine()
    return total


def sword_mask(cross, mirrored):
    """One sword as a flat shape, its point up. The points are numbers along the blade and across it."""
    angle = math.radians(34)
    along = np.array([math.sin(angle), -math.cos(angle)])
    if mirrored:
        along[0] *= -1
    across = np.array([-along[1], along[0]])
    image = Image.new("L", (WIDTH * FINE, HEIGHT * FINE), 0)
    for part in (
        ((-28, -3.4), (29, -3.1), (39, 0), (29, 3.1), (-28, 3.4)),
        ((-24, -10), (-27, -11.5), (-29, -3), (-29, 3), (-27, 11.5), (-24, 10), (-25.5, 0)),
        ((-28, -1.7), (-39, -1.7), (-39, 1.7), (-28, 1.7)),
        ((-38, -2), (-40, -3.4), (-43, -2), (-43, 2), (-40, 3.4), (-38, 2)),
    ):
        spots = [((cross + 0.5 + a * along[0] + b * across[0]) * FINE, (MIDDLE + 0.5 + a * along[1] + b * across[1]) * FINE) for a, b in part]
        ImageDraw.Draw(image).polygon(spots, fill=255)
    return np.asarray(image) > 127


def threads(cross):
    """The thread as points from the swords outwards: two strands that wind around each other and run out at the ends."""
    paths = []
    for end in (14, WIDTH - 14):
        for strand in (-1, 1):
            points = []
            for i in range(900):
                t = i / 899
                x = cross + (end - cross) * t
                sway = 1.6 * math.sin(x * 0.021)
                points.append((x, MIDDLE + 36 + sway + strand * 2.6 * math.sin((x - cross) * 0.085) * (1 - t) ** 0.7))
            paths.append((points, strand > 0))
    return paths


def draw_threads(cross, frame):
    """The thread with a glow, and lights that wander outwards along it."""
    glow, line = np.zeros((HEIGHT, WIDTH, 4), np.uint8), np.zeros((HEIGHT, WIDTH, 4), np.uint8)
    for number, (points, front) in enumerate(threads(cross)):
        for i, (x, y) in enumerate(points):
            behind = (frame / FRAMES + number * 0.31 - i / len(points)) % 1
            bright = behind < 0.07
            X0, Y0 = int(x), int(y)
            for ox in range(-3, 4):
                for oy in range(-3, 4):
                    alpha = int((90 if bright else 26) * max(0, 1 - math.hypot(ox, oy) / 3.6))
                    X, Y = X0 + ox, Y0 + oy
                    if 0 <= X < WIDTH and 0 <= Y < HEIGHT and glow[Y, X, 3] < alpha:
                        glow[Y, X] = (*THREAD[2], alpha)
            pixel(line, X0, Y0, THREAD[3 if behind < 0.05 else 2 if bright or front else 1])
    over(glow, line)
    # Both ends run out into the dark.
    fade = np.clip((WIDTH / 2 - 14 - np.abs(np.arange(WIDTH) - WIDTH / 2)) / 90, 0, 1)
    glow[..., 3] = (glow[..., 3] * np.round(fade * 8) / 8).astype(np.uint8)
    return glow


def knot(cross, frame):
    """The knot of the bond in the crossing of the swords, breathing light."""
    a = np.zeros((HEIGHT, WIDTH, 4), np.uint8)
    pulse = round(2 + 2 * math.cos(2 * math.pi * frame / FRAMES)) / 4
    for y in range(-13, 14):
        for x in range(-13, 14):
            alpha = int((60 + 60 * pulse) * max(0, 1 - math.hypot(x, y) / 12)) // 20 * 20
            if alpha:
                a[MIDDLE + y, cross + x] = (*GOLD[1][1], alpha)
    for y in range(-6, 7):
        for x in range(-6, 7):
            far = abs(x) + abs(y)
            if far <= 6:
                a[MIDDLE + y, cross + x] = (*(OUTLINE if far == 6 else GOLD[2][1] if far >= 4 else SHINE if far <= 1 + 2 * pulse else GOLD[0][1]), 255)
    return a


def outlined(a, thickness=2):
    """A dark rim, so that the name stands out from threads and background."""
    mask = a[..., 3] > 200
    rim = mask.copy()
    for _ in range(thickness):
        rim |= around(rim)
    b = np.zeros_like(a)
    b[rim] = (*OUTLINE, 255)
    over(b, a)
    return b


def shapes():
    """The letters and the two swords as shapes, and where the swords cross."""
    first, first_width = word("VIGILANS")
    start, start_width = word("NE")
    end, end_width = word("UM")
    room = 27  # either side of the crossing
    # The last letter's advance holds a space that nothing follows.
    left = (WIDTH - (first_width + GAP + start_width + 2 * room + end_width - 6)) / 2
    second = left + first_width + GAP
    cross = round(second + start_width + room)
    letters = word_mask(first, left) | word_mask(start, second) | word_mask(end, cross + room)
    return letters, sword_mask(cross, True), sword_mask(cross, False), cross


def draw():
    letters, back, front, cross = shapes()
    frames = []
    for frame in range(FRAMES):
        a = draw_threads(cross, frame)
        for shape in (letters, back, front):
            over(a, outlined(golden(shape, frame)))
        over(a, knot(cross, frame))
        frames.append(a)
    return frames


def main():
    frames = draw()
    sheet = np.zeros((HEIGHT * (FRAMES // COLUMNS), WIDTH * COLUMNS, 4), np.uint8)
    for i, a in enumerate(frames):
        sheet[i // COLUMNS * HEIGHT :, i % COLUMNS * WIDTH :][:HEIGHT, :WIDTH] = a
    # Few steps of transparency, so that the picture fits into a palette.
    soft = sheet[..., 3] < 255
    sheet[soft] = np.minimum(sheet[soft].astype(int) // [16, 16, 16, 12] * [16, 16, 16, 12] + [8, 8, 8, 0], 255)
    sheet[sheet[..., 3] == 0] = 0
    os.makedirs(ASSETS, exist_ok=True)
    os.makedirs(PREVIEW, exist_ok=True)
    save_png(sheet, os.path.join(ASSETS, "logo.png"))

    ground = np.zeros((HEIGHT, WIDTH, 4), np.uint8)
    ground[...] = (13, 17, 32, 255)
    over(ground, frames[12])
    scale(ground, 4).save(os.path.join(PREVIEW, "logo.png"))
    print(f"logo of {WIDTH} by {HEIGHT} pixels, {FRAMES} frames, {len(np.unique(sheet.reshape(-1, 4), axis=0))} colours")


if __name__ == "__main__":
    main()
