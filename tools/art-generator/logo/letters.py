"""The letters of the logo: Roman capitals with wedge serifs, as polygons.

A letter is a function that draws into a Pen in units of its own: 0 to 100 from the top line to the base line.
Shapes are drawn large and cut to pixels afterwards, so that slopes and curves come out even.
"""

import math

import numpy as np
from PIL import Image, ImageDraw

FINE = 8  # times the shapes are drawn larger than the pixels they become
THICK, THIN, SERIF = 19, 8, 8


class Pen:
    """Fills polygons of one letter, moved and scaled to its place in the picture."""

    def __init__(self, width, height, x, y, size):
        self.image = Image.new("L", (width * FINE, height * FINE), 0)
        self.draw = ImageDraw.Draw(self.image)
        self.x, self.y, self.size = x, y, size

    def at(self, x, y):
        return (self.x + x * self.size / 100) * FINE, (self.y + y * self.size / 100) * FINE

    def shape(self, *points, ink=255):
        self.draw.polygon([self.at(x, y) for x, y in points], fill=ink)

    def fine(self):
        return np.asarray(self.image) > 127


def coarse(fine):
    """The pixels that are more than half covered."""
    h, w = fine.shape
    return fine.reshape(h // FINE, FINE, w // FINE, FINE).mean((1, 3)) > 0.5


def serif(pen, x0, x1, y, up, left=SERIF, right=SERIF):
    """Wedge at the end of a stem between x0 and x1. up is 1 at the base line and -1 at the top line."""
    pen.shape((x0 - left, y), (x1 + right, y), (x1 + right, y - 3 * up), (x1, y - 13 * up), (x0, y - 13 * up), (x0 - left, y - 3 * up))


def stem(pen, x, w=THICK, top=(SERIF, SERIF), base=(SERIF, SERIF)):
    pen.shape((x, 0), (x + w, 0), (x + w, 100), (x, 100))
    serif(pen, x, x + w, 0, -1, *top)
    serif(pen, x, x + w, 100, 1, *base)


def slope(pen, x0, x1, w, y0=0, y1=100):
    pen.shape((x0, y0), (x0 + w, y0), (x1 + w, y1), (x1, y1))


def ring(pen, cx, cy, rx, ry, w, h, start, end):
    """Part of an oval, thick at its sides and thin above and below. Degrees run clockwise from the right."""
    turn = [math.radians(start + (end - start) * i / 60) for i in range(61)]
    outer = [(cx + rx * math.cos(t), cy + ry * math.sin(t)) for t in turn]
    inner = [(cx + (rx - w) * math.cos(t), cy + (ry - h) * math.sin(t)) for t in turn]
    pen.shape(*outer, *reversed(inner))


def letter_v(pen):
    slope(pen, 6, 40, 21)
    slope(pen, 77, 44, 9)
    pen.shape((40, 100), (44, 86), (56, 86), (53, 100))
    serif(pen, 6, 27, 0, -1)
    serif(pen, 77, 86, 0, -1)


def letter_i(pen):
    stem(pen, 8)


def letter_g(pen):
    ring(pen, 47, 50, 45, 52, 20, 9, 50, 318)
    pen.shape((70, 56), (88, 56), (88, 90), (70, 97))
    serif(pen, 70, 88, 56, -1, 9, 7)
    pen.shape((74, 4), (83, 4), (85, 32), (80, 32), (70, 16))


def letter_l(pen):
    stem(pen, 8, base=(SERIF, 0))
    pen.shape((20, 91), (62, 91), (68, 70), (73, 70), (70, 100), (20, 100))


def letter_a(pen):
    slope(pen, 42, 12, 9)
    slope(pen, 40, 71, 21)
    pen.shape((40, 0), (45, -5), (58, -3), (61, 0))
    pen.shape((26, 62), (66, 62), (68, 70), (24, 70))
    serif(pen, 12, 21, 100, 1)
    serif(pen, 71, 92, 100, 1)


def letter_n(pen):
    stem(pen, 9, 9, top=(SERIF, 0))
    pen.shape((9, 0), (30, 0), (86, 88), (86, 102), (80, 102), (18, 12))
    stem(pen, 77, 9, base=(0, 0))
    pen.shape((70, 86), (86, 86), (86, 102), (80, 102))


def letter_s(pen):
    ring(pen, 35, 27, 29, 29, 18, 8, 90, 325)
    ring(pen, 35, 73, 31, 29, 19, 8, -90, 145)
    pen.shape((8, 34), (24, 40), (54, 52), (63, 66), (46, 62), (18, 51))
    pen.shape((52, 2), (59, 2), (61, 28), (56, 28), (48, 12))
    pen.shape((5, 72), (10, 72), (19, 88), (14, 98), (7, 98))


def letter_e(pen):
    stem(pen, 8, top=(SERIF, 0), base=(SERIF, 0))
    pen.shape((20, 0), (66, 0), (68, 28), (63, 28), (57, 9), (20, 9))
    pen.shape((20, 45), (46, 45), (51, 34), (55, 34), (55, 65), (51, 65), (46, 54), (20, 54))
    pen.shape((20, 91), (59, 91), (66, 70), (71, 70), (68, 100), (20, 100))


def letter_u(pen):
    pen.shape((9, 0), (28, 0), (28, 62), (9, 62))
    serif(pen, 9, 28, 0, -1)
    pen.shape((76, 0), (85, 0), (85, 62), (76, 62))
    serif(pen, 76, 85, 0, -1)
    turn = [math.pi * i / 60 for i in range(61)]
    outer = [(47 + 38 * math.cos(t), 61 + 41 * math.sin(t)) for t in turn]
    inner = [(52 + 24 * math.cos(t), 61 + 31 * math.sin(t)) for t in turn]
    pen.shape(*outer, *reversed(inner))


def letter_m(pen):
    stem(pen, 8, 8, top=(SERIF, 0))
    pen.shape((8, 0), (28, 0), (59, 82), (54, 100), (48, 100), (15, 12))
    pen.shape((85, 0), (94, 0), (54, 100), (49, 90))
    stem(pen, 84, 19, top=(0, SERIF))


# How to draw each letter, and how far the next one stands from it.
LETTERS = dict(
    V=(letter_v, 101), I=(letter_i, 46), G=(letter_g, 102), L=(letter_l, 79), A=(letter_a, 109), N=(letter_n, 105), S=(letter_s, 74), E=(letter_e, 82), U=(letter_u, 103), M=(letter_m, 118)
)
