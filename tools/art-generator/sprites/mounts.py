"""Stocky mounts: the rider sits low, short torso, wings up and back instead of sideways.
Horse about 30, flying mounts about 36 pixels wide."""

import numpy as np

from colors import OUTLINE
from diagonal import rider_diagonal, rider_front
from lib import COLORS, fill, line, pixel
from shapes import blanket, dragon_wing, far_side, feather_wing, lay, polygon, tube
from weapons import saddle_lance

SEAT_DIAGONAL = (26, 28)
SEAT_STRAIGHT = (24, 28)

WING_BEAT = [0, 1, 2, 1]


def hover(look, anim, frame):
    """-> lift of the animal, nod of the rider."""
    walking = anim == "w"
    flying = look["mount"] != "horse"
    return (-(2 + [0, -1, 0, 1][frame]) if flying else (-[0, 1, 0, 1][frame] if walking else 0)), (0 if walking else [0, 0, 1, 1][frame])


def mount_colors(look):
    kinshi = look["mount"] == "kinshi"
    animal = "griffon" if kinshi else look["mount"]
    r = COLORS[look["mount_color"]]
    return (
        kinshi,
        animal,
        r,
        far_side(r),
        COLORS["kinshik"] if kinshi else COLORS["white"],
        COLORS[look.get("mane") or "hdbrown"],
        COLORS[look.get("tack") or "leather"],
        COLORS["ochre"],
        COLORS["wings"] if animal == "pegasus" else COLORS["kinshif"] if kinshi else COLORS["hbrown"],
    )


def wings(a, root, beat, side, r, width, size=1, lift=0, membrane=None, front=False):
    """k: 0 top, 1 middle, 2 bottom. sg: direction. front: seen from the front/back"""
    X, Y = root
    if membrane is None:
        dx, dy = (((12, -17), (15, -7), (13, 7)) if front else ((7, -19), (11, -12), (12, 4)))[beat]
        feather_wing(a, (X, Y + lift), (X + side * dx * size, max(2, Y + dy * size + lift)), width, r)
        return
    pose = (
        ((0, 0), (6, -11), (12, -17), [(13, -8), (8, -2), (1, 4)]),
        ((0, 0), (8, -8), (14, -9), [(14, 0), (8, 3), (1, 5)]),
        ((0, 0), (8, -1), (13, 9), [(9, 10), (5, 9), (0, 7)]),
    )[beat]
    spread = 1.08 if front else 1

    def at(t):
        return (X + side * t[0] * spread * size, max(1, Y + t[1] * size + lift))

    dragon_wing(a, at(pose[0]), at(pose[1]), at(pose[2]), [at(x) for x in pose[3]], r, membrane)


def mount_diagonal(look, anim, frame, rider=None):
    """rider(a) draws whoever sits in the saddle, the look itself if there is none."""
    a = np.zeros((48, 48, 4), np.uint8)
    kinshi, animal, r, far, head, mane, tack, trim, wing = mount_colors(look)
    walking = anim == "w"
    flying = animal != "horse"
    hoof = COLORS["dark"] if animal != "griffon" else COLORS["ochre"]
    beat = WING_BEAT[frame]
    lift, nod = hover(look, anim, frame)
    y = lift + nod
    cx, sy = SEAT_DIAGONAL
    membrane = COLORS["membran"]

    def seat_rider():
        if rider:
            rider(a)
        else:
            rider_diagonal(a, look, cx, sy + lift, nod)

    stride = [2, 0, -2, 0][frame] if walking and not flying else 0
    if animal == "wyvern":
        wings(a, (19, 28), beat, -1, far, 0, 0.68, lift, far_side(membrane))
        t = frame % 2
        tube(a, [(31, 32 + lift, 3.4), (35, 34 + lift, 2.3), (38, 31 + lift + t, 1.6), (39, 28 + lift + t, 0.9)], r)
        fill(a, 38, 26 + lift + t, 40, 28 + lift + t, r[4])
        tube(a, [(31, 35 + lift, 2.4), (33, 39 + lift, 1.6), (31, 42 + lift, 1.2)], far)
        tube(a, [(30, 32 + lift, 4.6), (24, 33 + lift, 5.2), (19, 34 + lift, 4.8)], r)
        for x0 in (18, 25):
            tube(a, [(x0, 37 + lift, 2.3), (x0, 41 + lift, 1.6), (x0 - 1, 43 + lift, 1.3)], r)
            for i in range(3):
                pixel(a, x0 - 3 + 2 * i, 45 + lift, COLORS["cream"][4])
        for i in range(3):
            fill(a, 15 + i // 2, 34 + lift + i * 2, 19 - i // 2, 34 + lift + i * 2, membrane[4 if i % 2 else 3])
            fill(a, 15 + i // 2, 35 + lift + i * 2, 19 - i // 2, 35 + lift + i * 2, membrane[2])
        blanket(a, [(23, 29 + lift), (33, 29 + lift), (34, 35 + lift), (28, 38 + lift), (23, 36 + lift)], tack, trim)
        seat_rider()
        tube(a, [(18, 32 + lift, 3.8), (15, 28 + y, 3.6), (14, 28 + y, 3.5)], r)
        for side, x0 in ((-1, 11), (1, 17)):
            for i in range(5):
                fill(
                    a,
                    x0 + side * (i // 2),
                    26 + y - i,
                    x0 + side * (i // 2) + (1 if i < 3 else 0),
                    26 + y - i,
                    COLORS["cream"][4 if i < 3 else 2],
                )
        tube(a, [(14, 28 + y, 3.7), (12, 32 + y, 3), (11, 36 + y, 2.2)], r)
        line(a, 13, 27 + y, 11, 34 + y, r[5])
        fill(a, 10, 30 + y, 11, 30 + y, COLORS["fire"][4])
        fill(a, 15, 30 + y, 16, 30 + y, COLORS["fire"][4])
        pixel(a, 10, 31 + y, r[0])
        pixel(a, 16, 31 + y, r[0])
        pixel(a, 9, 37 + y, r[0])
        pixel(a, 12, 37 + y, r[0])
        wings(a, (30, 29), beat, 1, r, 0, 0.82, lift, membrane)
        return a
    if flying:
        wings(a, (18, 30), beat, -1, far_side(wing), 5.5, 0.76, lift)
    # tail and hindquarters
    if kinshi:
        for i, (x, y_) in enumerate(((38, 27), (39, 32), (37, 38))):
            tube(
                a,
                [(32, 31 + lift, 1.6), (36, (31 + y_) / 2 + lift, 1.5), (x, y_ + lift + (frame + i) % 2, 1.1)],
                COLORS["kinshif"] if i != 1 else r,
            )
    elif animal == "griffon":
        t = frame % 2
        tube(a, [(32, 31 + lift, 1.3), (37, 33 + lift, 1.1), (39, 30 + lift + t, 1.1)], r)
        tube(a, [(39, 29 + lift + t, 1.7), (40, 26 + lift + t, 1.1)], COLORS["hbrown"])
    else:
        swing = [0, 1, 2, 1][frame] * 0.5
        tube(a, [(33, 30 + lift, 1.7), (36, 32 + lift, 2), (36.5 + swing, 36 + lift, 1.8), (36 + swing * 2, 39 + lift, 1)], mane)
    e = lift - 1 if flying else 0

    def lift_leg(v):
        return 2 if walking and not flying and v < 0 else 0

    if not kinshi:
        tube(a, [(32, 34 + lift, 2.2), (33 - stride * 0.5, 38 + lift, 1.5), (32 - stride, 40 + e, 1.4)], far)
        fill(a, int(32 - stride) - 1, 41 + e, int(32 - stride) + 1, 42 + e, far_side(hoof)[2])
        tube(a, [(28, 35 + lift, 2.5), (28 + stride * 0.5, 39 + lift, 1.6), (28 + stride, 42 + e, 1.5)], r)
        fill(a, 28 + stride - 2, 43 + e, 28 + stride + 1, 44 + e, hoof[1])
    tube(a, [(30, 31 + lift, 4.7), (25, 32 + lift, 4.8), (20, 33 + lift, 5.1)], r)
    for x0, side in ((16, 1), (22, -1)):
        b_ = -1 if x0 == 22 else 0
        raised = lift_leg(stride * side)
        if flying and x0 == 16:
            tube(a, [(16, 37 + lift, 2.2), (14, 40 + lift, 1.6), (15, 42 + lift, 1.4)], r)
            fill(a, 14, 42 + lift, 16, 43 + lift, hoof[2 if animal != "griffon" else 3])
            continue
        X = int(x0 - stride * side * 0.5)
        tube(a, [(x0, 37 + lift, 2.3), (x0, 40 + lift - raised * 0.5, 1.6), (X, 42 + b_ - raised + e * flying, 1.5)], r)
        fill(a, X - 2, 43 + b_ - raised + e * flying, X + 1, 44 + b_ - raised + e * flying, hoof[1 if animal != "griffon" else 3])
        pixel(a, X - 2, 43 + b_ - raised + e * flying, hoof[3])
    blanket(a, [(28, 28 + lift), (34, 29 + lift), (34, 35 + lift), (30, 37 + lift), (28, 36 + lift)], tack, trim)
    blanket(a, [(14, 32 + lift), (25, 32 + lift), (25, 37 + lift), (19, 40 + lift), (14, 38 + lift)], tack, trim)
    if animal == "griffon":
        tube(a, [(18, 32 + lift, 4.6), (16, 28 + y, 4.4)], head)
        for i in range(4):
            pixel(a, 14 + i * 2, 34 + lift + (i % 2), head[2])
    seat_rider()
    if animal == "griffon":
        for x, yy in ((20, 21), (21, 25)):
            polygon(a, [(16, yy + y - 2), (x + 2, yy + y - 1), (16, yy + y + 4)], lambda X, Y: head[3 if Y < yy + y + 1 else 2], head[0])
        tube(a, [(16, 27 + y, 4.4), (15, 24 + y, 4.4)], head)
        for i in range(4):
            pixel(a, 13 + i * 2, 30 + y + (i % 2), head[2])
        fill(a, 12, 20 + y, 16, 20 + y, head[5])
        beak = COLORS["ochre"]
        b = np.zeros_like(a)
        for yy, (x0, x1) in enumerate(((11, 14), (10, 14), (9, 14), (9, 13), (9, 11), (9, 10), (10, 10))):
            for x in range(x0, x1 + 1):
                pixel(b, x, 24 + y + yy, beak[5 if yy < 2 and x < 13 else 4 if yy < 3 and x < 14 else 3 if x < 12 else 2])
        pixel(b, 11, 26 + y, beak[1])
        fill(b, 11, 27 + y, 12, 27 + y, beak[1])
        lay(a, b, beak[0])
        for x in (10, 16):
            fill(a, x, 22 + y, x + 1, 23 + y, OUTLINE)
            pixel(a, x, 23 + y, COLORS["fire"][4])
        fill(a, 10, 21 + y, 11, 21 + y, head[2])
        fill(a, 15, 21 + y, 18, 21 + y, head[2])
        if kinshi:
            for i in range(3):
                polygon(
                    a,
                    [(12 + i * 2, 20 + y), (15 + i * 2, 20 + y), (15 + i * 2, 15 + y + i)],
                    lambda X, Y: COLORS["kinshif"][3],
                    COLORS["kinshif"][0],
                )
    else:
        tube(a, [(18, 32 + lift, 4.2), (16, 27 + y, 3.6)], r)
        tube(a, [(18, 20 + y, 1.5), (19, 24 + y, 1.9), (20, 29 + lift, 1.7)], mane)
        for x in (12, 17):
            fill(a, x, 17 + y, x + 1, 20 + y, r[4 if x < 14 else 2])
            pixel(a, x + (x > 14), 16 + y, r[4 if x < 14 else 2])
        tube(a, [(15.4, 22 + y, 3.5), (13.6, 27 + y, 2.8), (12, 31 + y, 2.4)], r)
        fill(a, 14, 18 + y, 16, 19 + y, mane[3])
        fill(a, 14, 20 + y, 15, 21 + y, mane[2])
        line(a, 13, 23 + y, 11, 29 + y, COLORS["white"][4] if animal == "horse" else r[5])
        fill(a, 11, 23 + y, 11, 24 + y, OUTLINE)
        fill(a, 16, 24 + y, 16, 25 + y, OUTLINE)
        pixel(a, 17, 24 + y, COLORS["white"][5])
        pixel(a, 10, 32 + y, r[0])
        pixel(a, 13, 33 + y, r[0])
        line(a, 10, 28 + y, 14, 29 + y, tack[3])
        line(a, 14, 29 + y, 18, 24 + y, tack[2])
        pixel(a, 14, 29 + y, trim[4])
        pixel(a, 10, 28 + y, trim[4])
    if rider is None:
        saddle_lance(a, look, cx, sy + lift, nod)
    if flying:
        wings(a, (30, 30), beat, 1, wing, 8.5, 0.9, lift)
    return a


def mount_straight(look, view, anim, frame, rider=None):
    """The mount from the front or back. rider(a) as in mount_diagonal."""
    a = np.zeros((48, 48, 4), np.uint8)
    kinshi, animal, r, far, head, mane, tack, trim, wing = mount_colors(look)
    walking = anim == "w"
    flying = animal != "horse"
    hoof = COLORS["dark"] if animal != "griffon" else COLORS["ochre"]
    beat = WING_BEAT[frame]
    lift, nod = hover(look, anim, frame)
    y = lift + nod
    up = view == "u"
    stride = [1, 0, -1, 0][frame] if walking and not flying else 0
    ground = 43 if not flying else 42 + lift
    membrane = COLORS["membran"]

    def seat_rider():
        if rider:
            rider(a)
        else:
            rider_front(a, look, view, 10 + lift + nod)

    if flying:
        for side, x in ((-1, 20), (1, 27)):
            wings(a, (x, 31), beat, side, r if animal == "wyvern" else wing, 8, 0.84, lift, membrane if animal == "wyvern" else None, True)
    if not up:
        seat_rider()
    for i, x in enumerate((21, 27)):
        raised = 2 if (stride == 1 and i == 0) or (stride == -1 and i == 1) else 0
        tube(a, [(x, 36 + lift, 2.5), (x, 40 + lift, 1.7), (x, ground - raised, 1.5)], r)
        fill(a, x - 2, ground - raised, x + 1, ground + 1 - raised, hoof[2] if animal != "wyvern" else COLORS["cream"][3])
    tube(a, [(24, 32 + lift, 5.4), (24, 35 + lift, 5.2)], r)
    if up:
        blanket(a, [(18, 29 + lift), (31, 29 + lift), (32, 37 + lift), (24, 39 + lift), (17, 37 + lift)], tack, trim)
        if animal == "wyvern":
            tube(a, [(24, 33 + lift, 2.4), (25 + (frame % 2), 39 + lift, 1.7), (27, 43 + lift, 0.9)], r)
        elif kinshi:
            for x in (-5, 5, 0):
                tube(
                    a,
                    [(24, 33 + lift, 1.8), (24 + x * 0.6, 38 + lift, 1.5), (24 + x + (frame % 2), 43 + lift, 1.1)],
                    COLORS["kinshif"] if x else r,
                )
        elif animal == "griffon":
            tube(a, [(24, 33 + lift, 1.2), (25, 38 + lift, 1.1)], r)
            tube(a, [(25 + (frame % 2), 39 + lift, 1.8), (26, 42 + lift, 1.1)], COLORS["hbrown"])
        else:
            tube(a, [(24, 31 + lift, 1.9), (24, 36 + lift, 2.2), (24 + (frame % 2), 41 + lift, 1.1)], mane)
        seat_rider()
        return a
    blanket(a, [(18, 32 + lift), (31, 32 + lift), (32, 38 + lift), (24, 40 + lift), (17, 38 + lift)], tack, trim)
    if animal == "griffon":
        tube(a, [(24, 33 + lift, 4.8), (24, 29 + y, 4.3)], head)
        polygon(
            a,
            [(22, 30 + y), (27, 30 + y), (27, 33 + y), (25, 37 + y), (22, 33 + y)],
            lambda x, yy: COLORS["ochre"][5 if x < 24 else 4 if yy < 33 + y else 2],
            COLORS["ochre"][0],
        )
        for x in (20, 27):
            fill(a, x, 28 + y, x + 1, 29 + y, OUTLINE)
            pixel(a, x, 28 + y, COLORS["fire"][4])
        fill(a, 22, 25 + y, 25, 25 + y, head[5])
        fill(a, 19, 27 + y, 21, 27 + y, head[2])
        fill(a, 27, 27 + y, 29, 27 + y, head[2])
        if kinshi:
            for x in (21, 24, 27):
                polygon(
                    a,
                    [(x - 1, 25 + y), (x + 2, 25 + y), (x + (x - 24) * 0.5, 20 + y + abs(x - 24) // 2)],
                    lambda X, Y: COLORS["kinshif"][3],
                    COLORS["kinshif"][0],
                )
    elif animal == "wyvern":
        for side in (-1, 1):
            for i in range(5):
                X = 24 + side * (3 + i // 2)
                fill(a, min(X, X + side * (i < 3)), 27 + y - i, max(X, X + side * (i < 3)), 27 + y - i, COLORS["cream"][4 if i < 3 else 2])
        tube(a, [(24, 30 + y, 3.8), (24, 34 + y, 3), (24, 38 + y, 2.2)], r)
        for x in (21, 26):
            fill(a, x, 31 + y, x + 1, 31 + y, COLORS["fire"][4])
        pixel(a, 23, 39 + y, r[0])
        pixel(a, 25, 39 + y, r[0])
        fill(a, 24, 29 + y, 24, 35 + y, r[5])
    else:
        tube(a, [(24, 33 + lift, 4), (24, 29 + y, 3.4)], r)
        tube(a, [(24, 27 + y, 3.3), (24, 32 + y, 2.6), (24, 36 + y, 2.3)], r)
        for x in (21, 27):
            fill(a, x - 1, 21 + y, x, 24 + y, r[4 if x < 24 else 2])
        fill(a, 23, 22 + y, 25, 25 + y, mane[3])
        fill(a, 24, 25 + y, 24, 27 + y, mane[2])
        fill(a, 24, 28 + y, 24, 33 + y, COLORS["white"][4])
        for x in (21, 27):
            fill(a, x, 27 + y, x, 28 + y, OUTLINE)
        pixel(a, 23, 37 + y, r[0])
        pixel(a, 25, 37 + y, r[0])
        fill(a, 22, 32 + y, 26, 32 + y, tack[3])
        pixel(a, 22, 32 + y, trim[4])
        pixel(a, 26, 32 + y, trim[4])
    return a
