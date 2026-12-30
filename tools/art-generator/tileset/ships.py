"""Railings, masts and what stands on deck. The deck itself is the autotile `ship` in additions.py."""

import math

from lib import COLORS, TILE, fill, line, outline, pixel, rgb
from registry import Group
from textures import border, new, planks

GROUP = Group("ship")


def hull(face):
    """Railing at one side of the deck."""
    a = new()
    plank = COLORS["plank"]
    if face == "above":
        a[:] = planks(plank, "hu", 3)
        fill(a, 0, 0, 23, 2, plank[5])
        fill(a, 0, 3, 23, 4, plank[3])
        fill(a, 0, 5, 23, 6, plank[0])
        for x in range(4, 24, 10):
            fill(a, x, 0, x + 1, 6, plank[1])
    if face == "below":
        fill(a, 0, 0, 23, 2, plank[5])
        fill(a, 0, 3, 23, 4, plank[3])
        fill(a, 0, 5, 23, 5, plank[0])
        for y in range(6, 22):
            fill(a, 0, y, 23, y, plank[[3, 2, 2, 2, 1][y % 5]])
        fill(a, 0, 18, 23, 19, COLORS["wood"][0])
        fill(a, 0, 22, 23, 23, COLORS["sea"][4])
        fill(a, 0, 23, 23, 23, COLORS["sea"][3])
        fill(a, 8, 9, 15, 14, rgb("17131d"))
        border(a, 7, 8, 16, 15, plank[4])
    if face == "left":
        a[:] = planks(plank, "hl", 3)
        fill(a, 0, 0, 2, 23, plank[5])
        fill(a, 3, 0, 4, 23, plank[2])
        fill(a, 5, 0, 5, 23, plank[0])
    if face == "right":
        a[:] = planks(plank, "hl", 3)
        fill(a, 21, 0, 23, 23, plank[4])
        fill(a, 19, 0, 20, 23, plank[2])
        fill(a, 18, 0, 18, 23, plank[0])
        fill(a, 23, 0, 23, 23, plank[1])
    return a


for f in ("above", "below", "left", "right"):
    GROUP.tile(f"railing_{f}", hull(f), "wall")


def bow(left, cols=3, rows=4):
    """Bow or stern as a triangle, rows deck rows high; the side of the hull follows its lower edge."""
    plank = COLORS["plank"]
    width = cols * TILE
    deck_height = rows * TILE
    a = new(cols, rows + 1)
    texture = planks(plank, "sd", 3)
    face = hull_side()
    for x in range(width):
        share = (x + 2) / width
        half = max(1.5, deck_height / 2 * share)
        top, bottom = int(round(deck_height / 2 - half)), int(round(deck_height / 2 + half)) - 1
        X = x if left else width - 1 - x
        for y in range(top, bottom + 1):
            u, v = y - top, bottom - y
            c = texture[y % TILE, X % TILE, :3]
            if u <= 2:
                c = plank[5] if u < 2 else plank[4]
            elif u <= 5:
                c = plank[2]
            elif u == 6:
                c = plank[0]
            if v <= 3:
                c = [plank[2], plank[4], plank[4], plank[5]][v]
            elif v == 4:
                c = plank[1]
            if x < 3:
                c = plank[4]
            a[y, X] = (*map(int, c), 255)
        for k in range(24):
            if bottom + 1 + k < a.shape[0]:
                a[bottom + 1 + k, X] = face[k, X % TILE]
        if x < 3:
            for k in range(0, 20):
                pixel(a, X, bottom + 1 + k, plank[5 if x == 0 else 4])
    return a


def hull_side():
    """The side of the hull above the waterline."""
    a = new()
    plank = COLORS["plank"]
    for y in range(0, 20):
        fill(a, 0, y, 23, y, plank[[3, 2, 2, 2, 1][y % 5]])
    fill(a, 0, 0, 23, 0, plank[0])
    fill(a, 0, 1, 23, 2, plank[4])
    fill(a, 0, 3, 23, 3, plank[1])
    fill(a, 0, 16, 23, 17, COLORS["wood"][0])
    fill(a, 0, 20, 23, 20, COLORS["wood"][0])
    for x in range(TILE):
        pixel(a, x, 21, COLORS["sea"][5 if x % 7 < 5 else 4])
        pixel(a, x, 22, COLORS["sea"][4 if x % 5 < 3 else 3])
        a[23, x] = (18, 30, 50, 90)
    return a


GROUP.tile("prow_left", bow(True), "wall")
GROUP.tile("prow_right", bow(False), "wall")


def mast(sail, flag):
    def draw(a):
        wood = COLORS["wood"]
        fill(a, 46, 6, 50, 115, wood[3])
        fill(a, 46, 6, 46, 115, wood[5])
        fill(a, 50, 6, 50, 115, wood[1])
        fill(a, 10, 18, 86, 20, wood[3])
        fill(a, 10, 21, 86, 21, wood[1])
        for y in range(22, 76):
            b = int(6 * math.sin((y - 22) / 54 * math.pi))
            for x in range(14 - b // 3, 83 + b // 3):
                v = (x - 48) / 36
                c = 5 if v < -0.4 else 4 if v < 0.25 else 3
                if (x - 14) % 23 == 0:
                    c -= 1
                if y > 70:
                    c -= 1
                pixel(a, x, y, sail[max(0, c)])
        fill(a, 48, 0, 49, 6, wood[3])
        fill(a, 50, 0, 62, 5, flag[2])
        fill(a, 50, 0, 62, 1, flag[3])
        fill(a, 42, 110, 54, 117, wood[2])
        outline(a, wood[0])

    return draw


GROUP.add_prop("mast", mast(COLORS["cream"], COLORS["blue"]), "wall", 4, 5, shaded=False)
GROUP.add_prop("mast_pirate", mast(COLORS["black"], COLORS["black"]), "wall", 4, 5, shaded=False)
GROUP.add_prop("mast_vaestrall", mast(COLORS["cold"], COLORS["black"]), "wall", 4, 5, shaded=False)


@GROUP.prop("cannon")
def cannon(a):
    iron = COLORS["iron"]
    fill(a, 6, 14, 17, 19, COLORS["wood"][3])
    fill(a, 4, 7, 20, 13, iron[1])
    fill(a, 4, 7, 20, 8, iron[3])
    fill(a, 19, 6, 22, 14, iron[2])
    fill(a, 5, 18, 8, 21, COLORS["wood"][1])
    fill(a, 14, 18, 17, 21, COLORS["wood"][1])
    outline(a, iron[0])


@GROUP.prop("ships_wheel")
def wheel(a):
    for y in range(24):
        for x in range(24):
            distance = math.hypot(x - 11.5, y - 10)
            if 6 < distance < 8.2:
                pixel(a, x, y, COLORS["wood"][3 if x < 12 else 2])
    for k in range(8):
        angle = k * math.pi / 4
        line(a, 11, 10, int(11.5 + math.cos(angle) * 10), int(10 + math.sin(angle) * 9), COLORS["wood"][4])
    fill(a, 10, 17, 13, 22, COLORS["wood"][2])


@GROUP.prop("rope_coil", None)
def rope_coil(a):
    for y in range(6, 22):
        for x in range(3, 21):
            if math.hypot(x - 12, (y - 14) * 1.4) < 9:
                pixel(a, x, y, COLORS["thatch"][3 if int(math.hypot(x - 12, (y - 14) * 1.4)) % 3 else 1])


@GROUP.prop("cargo_hatch", "plain", shaded=False)
def cargo_hatch(a):
    fill(a, 2, 3, 21, 20, COLORS["wood"][1])
    for x in range(4, 20, 4):
        fill(a, x, 4, x + 1, 19, COLORS["wood"][3])
    for y in range(6, 20, 4):
        fill(a, 3, y, 20, y, COLORS["wood"][2])


@GROUP.prop("bollard")
def post(a):
    fill(a, 8, 2, 15, 20, COLORS["wood"][3])
    fill(a, 8, 2, 9, 20, COLORS["wood"][4])
    fill(a, 14, 2, 15, 20, COLORS["wood"][1])
    fill(a, 8, 1, 15, 4, COLORS["wood"][5])
    fill(a, 7, 9, 16, 11, COLORS["thatch"][3])
    outline(a, COLORS["wood"][0])


@GROUP.prop("rowboat", "wall", 2, shaded=False)
def boat(a):
    """Rowing boat, bow and stern in steps."""
    plank = COLORS["plank"]
    for x in range(1, 47):
        step = min(3, min(x, 47 - x) // 5)
        top = 10 - 2 * step
        bottom = (11, 12, 13, 14)[step]
        for y in range(top, bottom + 1):
            pixel(a, x, y, plank[5] if y == top or y == bottom else plank[4] if y == top + 1 else plank[0] if y == top + 2 else plank[1])
        for k in range(1, 6):
            pixel(a, x, bottom + k, plank[[3, 2, 2, 1, 0][k - 1]])
        pixel(a, x, bottom + 7, COLORS["sea"][4])
    for x in (14, 23, 32):
        fill(a, x, 6, x + 2, 13, plank[4])
        fill(a, x, 6, x, 13, plank[5])
        fill(a, x + 3, 7, x + 3, 13, plank[0])
    line(a, 18, 2, 29, 12, plank[5])
    line(a, 18, 3, 29, 13, plank[2])
    foam = [(x, y) for y in range(24) for x in range(48) if a[y, x, 3] and tuple(a[y, x, :3]) == COLORS["sea"][4]]
    for x, y in foam:
        a[y, x] = 0
    outline(a, plank[0])
    for x, y in foam:
        pixel(a, x, min(23, y), COLORS["sea"][4])
