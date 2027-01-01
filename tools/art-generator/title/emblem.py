"""The emblem of the game: the X of NEXUM as a Greek chi, written with a broad pen in the gold of the bond.

A stroke is a line of points (x, y, nib, ink) in units of 0 to 100. The nib is a flat edge held at one angle, as in
calligraphy: a stroke across it is broad, a stroke along it is a hairline. Ink is the least thickness of a line.
"""

import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # for lib.py

from lib import around, COLORS, over, rgb  # noqa: E402

GOLD, NIGHT = COLORS["gold"], rgb("0f1230")
ANGLE = math.radians(40)
FINE = 8



def turned(points):
    """The other half of a shape: the emblem looks the same when it is turned upside down."""
    return [(100 - x, 100 - y, *rest) for x, y, *rest in points]


BROAD_HALF = [(0, 24, 1, 0.3), (11, 11, 7, 0.8), (24, 9, 15, 1), (37, 26, 19, 1)]
SLIM_HALF = [(62, 20, 1, 0.3), (76, 10, 6, 0.9), (94, 2, 7, 1.3), (86, 14, 10, 2), (69, 30, 9, 2.4)]
BROAD = [*BROAD_HALF, (50, 50, 20, 1), *reversed(turned(BROAD_HALF))]
SLIM = [*SLIM_HALF, (50, 50, 9, 2.6), *reversed(turned(SLIM_HALF))]
# A thorn runs from its base over the tip back to the base; its sides bend inwards to the points in between.
BROAD_THORN = [(30, 22), (29, 38), (10, 51), (31, 43), (46, 49)]
SLIM_THORN = [(71, 27), (71, 32), (83, 41), (68, 35), (58, 40)]


def thorn(points):
    """The outline of a thorn with its bent sides."""
    a, b, tip, c, d = (np.array(p, float) for p in points)
    steps = np.linspace(0, 1, 20)[:, None]
    return [tuple(p) for p0, p1, p2 in ((a, b, tip), (tip, c, d)) for p in (1 - steps) ** 2 * p0 + 2 * steps * (1 - steps) * p1 + steps**2 * p2]


def smooth(points, n=60):
    p = np.array([points[0], *points, points[-1]], float)
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1 : i + 3]
        for t in np.linspace(0, 1, n, endpoint=i == len(p) - 3):
            out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t**2 + (3 * p1 - p0 - 3 * p2 + p3) * t**3))
    return np.array(out)


class Sheet:
    """A square of pixels the emblem is written on. Margin is room around it, in pixels."""

    def __init__(self, size, margin):
        self.size, self.margin, self.side = size, margin, size + 2 * margin
        self.a = np.zeros((self.side, self.side, 4), np.uint8)

    def at(self, x, y):
        return (self.margin + x * self.size / 100) * FINE, (self.margin + y * self.size / 100) * FINE

    def mask(self, draw):
        image = Image.new("L", (self.side * FINE, self.side * FINE), 0)
        draw(ImageDraw.Draw(image))
        return np.asarray(image).reshape(self.side, FINE, self.side, FINE).mean((1, 3)) > 115

    def stroke(self, points, low=-1.0, high=1.0):
        """Mask of a stroke, or of the part of its nib from low to high."""
        line = smooth(points)
        nib = np.array([math.cos(ANGLE), -math.sin(ANGLE)])

        def draw(pen):
            ends = [(self.at(*(p[:2] + nib * p[2] / 2 * low)), self.at(*(p[:2] + nib * p[2] / 2 * high)), p[3]) for p in line]
            for (a, b, ink), (c, d, _) in zip(ends, ends[1:]):
                pen.polygon([a, b, d, c], fill=255)
                # Never thinner than a pixel, so that hairlines hold together.
                r = max(ink * self.size / 100, 0.5) * FINE
                for x, y in (a, b):
                    pen.ellipse([x - r, y - r, x + r, y + r], fill=255)

        return self.mask(draw)

    def lay(self, mask, shade=None, rim=1):
        """Gold with a light edge towards the upper left and a dark one below, and a dark rim around it."""
        b = np.zeros_like(self.a)
        edge = mask.copy()
        for _ in range(rim):
            edge |= around(edge)
        b[edge] = (*NIGHT, 255)
        b[mask] = (*GOLD[3], 255)
        if shade is not None:
            b[mask & shade] = (*GOLD[2], 255)
        lower, right = np.roll(mask, -1, 0), np.roll(mask, -1, 1)
        upper, left = np.roll(mask, 1, 0), np.roll(mask, 1, 1)
        if self.size >= 28:
            b[mask & ~lower] = (*GOLD[1], 255)
            b[mask & ~right & lower] = (*GOLD[1], 255)
        b[mask & ~upper] = (*GOLD[5], 255)
        b[mask & ~left & upper] = (*GOLD[4], 255)
        over(self.a, b)


def emblem(size, margin=4, rim=2):
    """The emblem as a picture; its crossing lies in the middle. Small ones go without thorns and star."""
    sheet = Sheet(size, margin)
    broad, slim = sheet.stroke(BROAD), sheet.stroke(SLIM)
    if size >= 24:
        for mask, points in ((broad, BROAD_THORN), (slim, SLIM_THORN)):
            for half in (points, turned(points)):
                mask |= sheet.mask(lambda pen, half=half: pen.polygon([sheet.at(*p) for p in thorn(half)], fill=255))
    sheet.lay(broad | slim, rim=rim)
    sheet.lay(broad, sheet.stroke(BROAD, 0.25, 1), rim=min(rim, 1))
    sheet.lay(slim, rim=min(rim, 1))
    if size >= 24:
        star = [(50 + d * math.cos(t), 50 + d * math.sin(t)) for d, t in (((3.4, i * math.pi / 4) if i % 2 else (13, i * math.pi / 4)) for i in range(8))]
        mask = sheet.mask(lambda pen: pen.polygon([sheet.at(*p) for p in star], fill=255))
        sheet.a[around(mask)] = (*NIGHT, 255)
        sheet.a[mask] = (*GOLD[5], 255)
    return sheet.a
