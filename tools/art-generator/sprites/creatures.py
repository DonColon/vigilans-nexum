"""Beast, golem and wraith, each diagonal and straight."""

import math

import numpy as np

from diagonal import walking_figure
from figure import make_look
from lib import COLORS, fill, outline, pixel, rgb, rng
from shapes import bar, far_side, polygon, tube


def beast_straight(view, anim, frame):
    """Beast from the front or back."""
    a = np.zeros((48, 48, 4), np.uint8)
    r = COLORS["umbra"]
    dark = [rgb("0b0a12"), rgb("16131f"), rgb("231d31"), rgb("342b47"), rgb("4c3f66"), rgb("6f5c92")]
    ground = 42
    bob = [0, 0, 1, 1][frame] if anim != "w" else [0, -2, -1, 0][frame]
    y = ground - 15 + bob
    for i, x in enumerate((15, 29)):
        raised = 2 if anim == "w" and frame == (1 if i == 0 else 3) else 0
        bar(a, x, y + 4, x + 4, ground - raised, dark, 2 if view == "d" else 1)
        fill(a, x - 1, ground - raised, x + 4, ground + 1 - raised, dark[3])
    for yy in range(15):
        hw = int(10 * math.sqrt(max(0, 1 - ((yy - 7) / 8) ** 2)))
        bar(a, 24 - hw, y - 3 + yy, 23 + hw, y - 3 + yy, dark, 3)
    for i in range(5):
        x = 16 + i * 4
        fill(a, x, y - 7 + abs(i - 2), x + 1, y - 2, dark[4])
    if view == "d":
        bar(a, 18, y - 1, 29, y + 7, dark, 3)
        bar(a, 20, y + 7, 27, y + 11, dark, 3)
        fill(a, 17, y - 5, 19, y, dark[4])
        fill(a, 28, y - 5, 30, y, dark[2])
        fill(a, 19, y + 3, 21, y + 4, r[5])
        fill(a, 26, y + 3, 28, y + 4, r[5])
        for x in (21, 23, 26):
            pixel(a, x, y + 11, COLORS["cream"][4])
    else:
        bar(a, 22, y + 3, 25, y + 13, dark, 2)
    outline(a, rgb("07060c"))
    random = rng("bs", view, frame)
    for _ in range(9):  # unused, but the numbers after them depend on it
        random.randrange(8, 42)
        random.randrange(12, 40)
    for i in range(7):
        x = random.randrange(10, 38)
        yy = y - 10 - random.randrange(0, 8) + (frame * 2) % 5
        pixel(a, x, yy, r[4], 190)
        pixel(a, x, yy + 1, r[3], 110)
    return a


def golem_straight(view, anim, frame):
    """Golem from the front or back."""
    a = np.zeros((48, 48, 4), np.uint8)
    r = COLORS["cobble"]
    ground = 44
    bob = [0, 0, 1, 1][frame] if anim != "w" else [0, -1, 0, -1][frame]
    y = ground - 34 + bob
    stride = [1, 0, -1, 0][frame] if anim == "w" else 0
    for i, x in enumerate((15, 26)):
        bar(a, x, y + 23, x + 7, ground - (stride == (1 if i == 0 else -1)) * 2, r, 3 if i == 0 else 2)
        fill(a, x, y + 26, x + 7, y + 26, r[1])
    bar(a, 12, y + 8, 35, y + 20, r, 3)
    bar(a, 15, y + 20, 32, y + 24, r, 2)
    fill(a, 12, y + 8, 28, y + 8, r[5])
    fill(a, 12, y + 15, 35, y + 15, r[1])
    fill(a, 23, y + 9, 23, y + 14, r[1])
    for i, x in enumerate((4, 36)):
        o = stride * (1 if i == 0 else -1)
        bar(a, x, y + 7, x + 7, y + 14, r, 4 if i == 0 else 2)
        bar(a, x + 1, y + 15 + o, x + 6, y + 22 + o, r, 3 if i == 0 else 2)
        bar(a, x, y + 23 + o, x + 7, y + 29 + o, r, 3 if i == 0 else 2)
        fill(a, x, y + 14, x + 7, y + 14, r[1])
    bar(a, 18, y - 1, 29, y + 8, r, 4)
    fill(a, 18, y - 1, 26, y - 1, r[5])
    if view != "u":
        fill(a, 20, y + 3, 21, y + 4, COLORS["glow"][5])
        fill(a, 26, y + 3, 27, y + 4, COLORS["glow"][5])
        fill(a, 21, y + 11, 26, y + 13, COLORS["glow"][4])
    random = rng("gm")
    for i in range(14):
        x, yy = random.randrange(12, 36), random.randrange(y + 9, y + 22)
        if a[yy, x, 3]:
            pixel(a, x, yy, COLORS["grass"][2 + i % 2])
    outline(a, r[0])
    return a


def beast_diagonal(anim, frame):
    """Beast towards the lower left."""
    a = np.zeros((48, 48, 4), np.uint8)
    dark = [rgb("0b0a12"), rgb("16131f"), rgb("231d31"), rgb("342b47"), rgb("4c3f66"), rgb("6f5c92")]
    r = COLORS["umbra"]
    walking = anim == "w"
    bob = [0, -1, 0, -1][frame] if walking else [0, 0, 1, 1][frame]
    stride = [2, 0, -2, 0][frame] if walking else 0
    y = bob
    tube(a, [(33, 25 + y, 2.6), (39, 21 + y, 2), (43, 15 + y - (frame % 2), 1.3), (42, 11 + y - (frame % 2), 0.8)], dark)
    tube(a, [(36, 30 + y, 3), (37 - stride * 0.5, 35, 2.1), (35 - stride, 39, 2)], far_side(dark))
    tube(a, [(30, 31 + y, 3.6), (31 + stride * 0.5, 37, 2.2), (29 + stride, 41, 2.2)], dark)
    tube(a, [(32, 27 + y, 6), (26, 27 + y, 6), (20, 28 + y, 7.6)], dark)
    for x0, side in ((14, 1), (24, -1)):
        raised = 2 if stride * side < 0 else 0
        dy = -1 if x0 == 24 else 0
        X = x0 - stride * side * 0.5
        tube(a, [(x0, 31 + y, 3.4), (x0, 37, 2.6), (X - 1, 42 + dy - raised, 2.6)], dark)
        for i in range(3):
            fill(a, int(X) - 4 + i * 2, 44 + dy - raised, int(X) - 4 + i * 2, 45 + dy - raised, COLORS["cream"][3])
    for i, (x, yy, h) in enumerate(((22, 20, 7), (26, 20, 6), (30, 20, 5), (34, 22, 4))):
        polygon(a, [(x - 2, yy + y + 2), (x + 2, yy + y + 2), (x + 2, yy + y - h)], lambda X, Y, x=x: dark[4 if X < x else 2], dark[0])
    tube(a, [(17, 25 + y, 6), (14, 28 + y, 5.4)], dark)
    for x, s_ in ((9, -1), (19, 1)):
        polygon(a, [(x - 2, 23 + y), (x + 3, 23 + y), (x + s_ * 2, 14 + y)], lambda X, Y: dark[4 if s_ < 0 else 2], dark[0])
    tube(a, [(13, 28 + y, 4.6), (11, 33 + y, 3.8)], dark)
    fill(a, 7, 35 + y, 14, 36 + y, dark[0])
    for x in (7, 9, 11, 13):
        pixel(a, x, 35 + y, COLORS["cream"][5])
    for x in (8, 12):
        pixel(a, x, 36 + y, COLORS["cream"][4])
    fill(a, 9, 31 + y, 11, 31 + y, dark[1])
    for x in (8, 15):
        fill(a, x, 26 + y, x + 2, 27 + y, r[5])
        pixel(a, x, 26 + y, rgb("e8d6ff"))
    for x, yy in ((25, 25), (29, 28), (27, 31), (33, 26)):
        pixel(a, x, yy + y, r[4])
        pixel(a, x + 1, yy + y, r[3])
    outline(a, rgb("07060c"))
    random = rng("bq", frame)
    for i in range(7):
        x = random.randrange(12, 40)
        yy = y + 16 - random.randrange(0, 8) + (frame * 2) % 5
        if a[yy, x, 3] == 0:
            pixel(a, x, yy, r[4], 190)
            pixel(a, x, yy + 1, r[3], 110)
    return a


def golem_diagonal(anim, frame):
    """Golem towards the lower left."""
    a = np.zeros((48, 48, 4), np.uint8)
    r = COLORS["cobble"]
    bob = [0, 0, 1, 1][frame] if anim != "w" else [0, -1, 0, -1][frame]
    y = 10 + bob
    stride = [1, 0, -1, 0][frame] if anim == "w" else 0
    bar(a, 3, y + 8, 9, y + 15, far_side(r), 4)
    bar(a, 3, y + 16 + stride, 8, y + 21 + stride, far_side(r), 3)
    bar(a, 2, y + 22 + stride, 8, y + 27 + stride, far_side(r), 4)
    bar(a, 14, y + 22, 20, 42 - (stride < 0) * 2, r, 3)
    bar(a, 25, y + 23, 32, 44 - (stride > 0) * 2, r, 3)
    fill(a, 14, y + 26, 20, y + 26, r[1])
    fill(a, 25, y + 27, 32, y + 27, r[1])
    bar(a, 10, y + 7, 33, y + 20, r, 3)
    fill(a, 10, y + 7, 26, y + 7, r[5])
    fill(a, 27, y + 7, 33, y + 20, r[2])
    fill(a, 10, y + 14, 33, y + 14, r[1])
    fill(a, 19, y + 8, 19, y + 13, r[1])
    bar(a, 13, y + 20, 31, y + 24, r, 2)
    fill(a, 27, y + 7, 27, y + 20, r[1])
    bar(a, 14, y - 2, 25, y + 8, r, 4)
    fill(a, 14, y - 2, 22, y - 2, r[5])
    fill(a, 23, y - 1, 25, y + 8, r[2])
    fill(a, 14, y + 2, 22, y + 2, r[1])
    for x in (15, 20):
        fill(a, x, y + 3, x + 1, y + 4, COLORS["glow"][5])
    fill(a, 14, y + 10, 19, y + 13, COLORS["glow"][4])
    fill(a, 14, y + 10, 16, y + 10, COLORS["glow"][5])
    fill(a, 19, y + 10, 19, y + 13, r[1])
    o = -stride
    bar(a, 33, y + 7, 42, y + 15, r, 4)
    fill(a, 33, y + 15, 42, y + 15, r[1])
    bar(a, 34, y + 16 + o, 41, y + 23 + o, r, 3)
    bar(a, 33, y + 24 + o, 42, y + 31 + o, r, 4)
    fill(a, 33, y + 7, 33, y + 15, r[1])
    random = rng("gm")
    for i in range(16):
        x, yy = random.randrange(10, 42), random.randrange(y + 8, y + 22)
        if a[yy, x, 3]:
            pixel(a, x, yy, COLORS["grass"][2 + i % 2])
    return outline(a, r[0])


def wraith(view, anim, frame):
    """A hooded figure of light that fades out towards the ground."""
    look = make_look(
        hair="short", hair_color="white", skin="glow", top="glow", robe=1, head="hood", cape="glow", weapon="lance", trim="white"
    )
    a = walking_figure(look, view, anim, frame)
    a[28:] = 0
    for x in range(8, 25):
        if (x + frame) % 3:
            a[27, x] = 0
    outline(a, COLORS["glow"][0])
    drawn = a[..., 3] > 0
    a[drawn, 3] = 205
    return a
