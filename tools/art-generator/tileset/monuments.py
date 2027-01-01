"""Temples, domes, the colosseum, statues, thrones and graves."""

import math

from lib import COLORS, TILE, fill, line, outline, pixel, rgb, rng, shadow
from registry import Group
from textures import bricks, new

GROUP = Group("monument")


def column(r, broken=False):
    """Pillar on two cells."""
    a = new(1, 2)
    height = 2 * TILE
    shadow(a, 13, height - 3, 9, 3)
    top = 2 if not broken else 14
    fill(a, 5, height - 6, 18, height - 3, r[4])
    fill(a, 5, height - 6, 18, height - 6, r[5])
    fill(a, 5, height - 3, 18, height - 3, r[1])
    for y in range(top + 5 if not broken else top, height - 6):
        for x in range(7, 17):
            c = [2, 4, 5, 3, 5, 4, 3, 2, 2, 1][x - 7]
            if broken and y < top + 4 and (x * 3) % 5 > y - top:
                continue
            pixel(a, x, y, r[c])
    if not broken:
        fill(a, 4, top, 19, top + 3, r[4])
        fill(a, 4, top, 19, top, r[5])
        fill(a, 5, top + 4, 18, top + 4, r[1])
        fill(a, 4, top + 3, 19, top + 3, r[2])
    else:
        fill(a, 2, height - 5, 6, height - 3, r[3])
    return a


for name in ("marble", "cold", "dark", "glow", "black"):
    GROUP.tile(f"pillar_{name}", column(COLORS[name]), "wall")
    GROUP.tile(f"pillar_{name}_broken", column(COLORS[name], broken=True), "wall")


def temple_front(r, gable, w=7):
    """Temple with columns, a gable in the ramp gable and steps, w cells wide."""
    a = new(w, 4)
    width = w * TILE
    for y in range(0, 25):
        hw = int((y + 1) / 25 * (width / 2))
        fill(a, width // 2 - hw, y + 1, width // 2 + hw - 1, y + 1, r[3])
        fill(a, width // 2 - hw, y + 1, width // 2 - hw + 2, y + 1, r[5])
        fill(a, width // 2 + hw - 3, y + 1, width // 2 + hw - 1, y + 1, r[2])
    for y in range(8, 22):
        hw = int((y - 5) / 25 * (width / 2))
        fill(a, width // 2 - hw, y + 1, width // 2 + hw - 1, y + 1, gable[2])
    for x in range(-2, 3):
        fill(a, width // 2 + x * 2 - 1, 16 - abs(x) * 2, width // 2 + x * 2, 20, COLORS["ochre"][3])
    fill(a, 0, 26, width - 1, 33, r[4])
    fill(a, 0, 26, width - 1, 26, r[5])
    fill(a, 0, 33, width - 1, 33, r[1])
    for x in range(4, width - 4, 6):
        fill(a, x, 28, x + 2, 31, r[2])
    fill(a, 4, 34, width - 5, 83, rgb("2a2433"))
    fill(a, 4, 34, width - 5, 37, rgb("1b1724"))
    for i in range(w + 1):
        x0 = round(2 + i * (width - 14) / w)
        for x in range(10):
            c = [2, 4, 5, 3, 5, 4, 3, 2, 2, 1][x]
            fill(a, x0 + x, 36, x0 + x, 82, r[c])
        fill(a, x0 - 1, 34, x0 + 10, 36, r[5])
        fill(a, x0 - 1, 37, x0 + 10, 37, r[1])
        fill(a, x0 - 1, 80, x0 + 10, 83, r[4])
    cx = width // 2
    fill(a, cx - 4, 46, cx + 3, 83, rgb("4b3a2c"))
    fill(a, cx - 4, 46, cx - 4, 83, COLORS["ochre"][2])
    fill(a, cx + 3, 46, cx + 3, 83, COLORS["ochre"][2])
    fill(a, cx - 4, 46, cx + 3, 46, COLORS["ochre"][3])
    for i in range(3):
        fill(a, 0, 84 + i * 4, width - 1, 87 + i * 4, r[4])
        fill(a, 0, 84 + i * 4, width - 1, 84 + i * 4, r[5])
        fill(a, 0, 87 + i * 4, width - 1, 87 + i * 4, r[1])
    return a


GROUP.tile("temple_front", temple_front(COLORS["marble"], COLORS["blue"]), "wall")
GROUP.tile("temple_old", temple_front(COLORS["cobble"], COLORS["stone"], 5), "wall")


def dome(r, trim, w=5, h=4, base=None):
    """Ribbed dome on a drum with windows."""
    base = base or COLORS["cold"]
    a = new(w, h)
    width, height = w * TILE, h * TILE
    cx = width / 2
    cy = height * 0.62
    rx = width * 0.42
    ry = height * 0.5
    for y in range(height):
        for x in range(width):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            if dy <= 0 and dx * dx + dy * dy <= 1:
                z = math.sqrt(max(0, 1 - dx * dx - dy * dy))
                v = -dx * 0.55 - dy * 0.45 + z * 0.35
                c = 0 if v < -0.2 else 1 if v < 0.15 else 2 if v < 0.5 else 3 if v < 0.8 else 4
                rib = abs((math.asin(max(-1, min(1, dx / max(0.05, math.sqrt(1 - dy * dy))))) / math.pi * 8) % 1 - 0.5)
                if rib < 0.06:
                    c = max(0, c - 1)
                pixel(a, x, y, r[c])
    y0 = int(cy)
    fill(a, int(cx - rx) - 2, y0, int(cx + rx) + 1, y0 + 4, trim[3])
    fill(a, int(cx - rx) - 2, y0, int(cx + rx) + 1, y0, trim[4])
    fill(a, int(cx - rx) - 2, y0 + 4, int(cx + rx) + 1, y0 + 4, trim[1])
    x0, x1 = int(cx - rx), int(cx + rx)
    fill(a, x0, y0 + 5, x1 - 1, height - 1, base[3])
    fill(a, x0, y0 + 5, x1 - 1, y0 + 7, base[1])
    for x in range(x0 + 4, x1 - 8, 12):
        fill(a, x, y0 + 11, x + 6, height - 6, COLORS["blue"][0])
        fill(a, x + 1, y0 + 10, x + 5, y0 + 10, base[5])
        fill(a, x + 1, y0 + 11, x + 2, y0 + 15, COLORS["blue"][3])
        fill(a, x - 1, height - 5, x + 7, height - 5, base[5])
    fill(a, x1 - 4, y0 + 5, x1 - 1, height - 1, base[2])
    fill(a, int(cx) - 2, 2, int(cx) + 1, int(cy - ry) + 4, trim[3])
    fill(a, int(cx) - 1, 0, int(cx), 2, trim[5])
    return a


GROUP.tile("dome_emira", dome(COLORS["black"], COLORS["ochre"]), "wall")
GROUP.tile("dome_bellum", dome(COLORS["terra"], COLORS["cream"], 4, 4, COLORS["plaster"]), "wall")


def arches():
    cream = COLORS["cream"]
    a = bricks(cream, ("co", 0), 1, 3, 3, 12, 8, 0.2)
    for lv in range(3):
        y0 = lv * 24
        fill(a, 0, y0, 23, y0 + 1, cream[5])
        fill(a, 0, y0 + 2, 23, y0 + 2, cream[1])
        for y in range(y0 + 5, y0 + 24):
            for x in range(5, 19):
                if y >= y0 + 12 or math.hypot(x - 11.5, y - y0 - 12) < 6.6:
                    pixel(a, x, y, rgb("2b2230") if y - y0 > 7 else rgb("1d1722"))
        fill(a, 0, y0 + 3, 1, y0 + 23, cream[4])
        fill(a, 22, y0 + 3, 23, y0 + 23, cream[2])
    return a


GROUP.tile("colosseum_wall", arches(), "wall")


def stands():
    cream = COLORS["cream"]
    a = new()
    for y in range(0, 24, 8):
        fill(a, 0, y, 23, y + 1, cream[4])
        fill(a, 0, y + 2, 23, y + 6, cream[2])
        fill(a, 0, y + 7, 23, y + 7, cream[1])
    return a


def crowd():
    a = stands()
    random = rng("crowd")
    for y in (7, 15, 23):
        for x in range(0, 24, 6):
            if random.random() < 0.8:
                cloth = COLORS[random.choice(["terra", "blue", "olive", "cream", "stone", "thatch"])]
                left = random.randrange(2) + x
                fill(a, left, y - 3, left + 3, y, cloth[2])
                fill(a, left, y - 3, left, y, cloth[3])
                fill(a, left + 1, y - 6, left + 2, y - 4, COLORS["skin"][random.choice((1, 2, 3))])
                fill(a, left + 1, y - 7, left + 2, y - 6, COLORS["wood"][random.choice((0, 1, 3))])
    return a


GROUP.tile("colosseum_stands", stands(), "wall")
GROUP.tile("colosseum_crowd", crowd(), "wall")


def statue(r, kind):
    a = new(1, 2)
    shadow(a, 13, 44, 10, 3)
    fill(a, 4, 36, 19, 44, r[3])
    fill(a, 4, 36, 19, 37, r[5])
    fill(a, 4, 43, 19, 44, r[1])
    fill(a, 17, 38, 19, 44, r[2])

    def lit_box(x0, y0, x1, y1):
        fill(a, x0, y0, x1, y1, r[3])
        fill(a, x0, y0, x0 + (x1 - x0) // 3, y1, r[5])
        fill(a, x1 - (x1 - x0) // 4, y0, x1, y1, r[2])

    if kind == "goddess":
        for y in range(18, 36):
            h = 3 + (y - 18) // 5
            lit_box(12 - h, y, 11 + h, y)
        for x in (10, 13):
            fill(a, x, 24, x, 35, r[2])
        lit_box(9, 14, 14, 20)
        for i in range(6):
            lit_box(8 - i, 14 - i, 9 - i, 16 - i)
            lit_box(14 + i, 14 - i, 15 + i, 16 - i)
        lit_box(9, 6, 14, 13)
        fill(a, 8, 6, 8, 15, r[4])
        fill(a, 15, 6, 15, 15, r[2])
        fill(a, 9, 5, 14, 5, r[4])
        pixel(a, 10, 10, r[1])
        pixel(a, 13, 10, r[1])
        fill(a, 8, 4, 15, 4, COLORS["ochre"][3])
    else:
        lit_box(8, 26, 10, 35)
        lit_box(13, 26, 15, 35)
        lit_box(7, 16, 16, 26)
        lit_box(4, 15, 7, 19)
        lit_box(16, 15, 19, 19)
        lit_box(5, 19, 6, 25)
        lit_box(17, 19, 18, 25)
        lit_box(8, 6, 15, 14)
        fill(a, 9, 10, 14, 11, r[0])
        fill(a, 11, 3, 12, 6, r[4])
        fill(a, 11, 22, 12, 36, COLORS["iron"][4])
        fill(a, 8, 24, 15, 25, COLORS["iron"][3])
        fill(a, 7, 27, 16, 27, r[1])
    outline(a, r[0])
    return a


GROUP.tile("statue_aurevia", statue(COLORS["marble"], "goddess"), "wall")
GROUP.tile("statue_knight", statue(COLORS["stone"], "knight"), "wall")


def altar(r):
    a = new(2, 1)
    shadow(a, 24, 20, 22, 3)
    fill(a, 3, 8, 44, 20, r[3])
    fill(a, 2, 5, 45, 8, r[5])
    fill(a, 2, 9, 45, 9, r[1])
    fill(a, 3, 19, 44, 20, r[1])
    fill(a, 18, 5, 29, 17, COLORS["blue"][2])
    fill(a, 18, 16, 29, 17, COLORS["ochre"][3])
    for x in (8, 38):
        fill(a, x, 1, x + 1, 5, COLORS["cream"][5])
        pixel(a, x, 0, COLORS["fire"][3])
    return a


GROUP.tile("altar", altar(COLORS["marble"]), "wall")
GROUP.tile("altar_dark", altar(COLORS["ash"]), "wall")


def throne(r, cushion):
    a = new(1, 2)
    shadow(a, 12, 44, 10, 3)
    fill(a, 4, 8, 19, 42, r[2])
    fill(a, 4, 8, 5, 42, r[4])
    fill(a, 18, 8, 19, 42, r[1])
    fill(a, 7, 13, 16, 30, cushion[2])
    fill(a, 7, 13, 8, 30, cushion[3])
    fill(a, 3, 28, 20, 33, r[3])
    fill(a, 6, 29, 17, 33, cushion[3])
    fill(a, 2, 26, 5, 40, r[3])
    fill(a, 18, 26, 21, 40, r[2])
    fill(a, 2, 26, 5, 26, r[5])
    fill(a, 18, 26, 21, 26, r[5])
    for i, x in enumerate((4, 8, 11, 15, 18)):
        fill(a, x, 4 + abs(i - 2), x + 1, 8, r[4])
    fill(a, 11, 5, 12, 6, cushion[4])
    outline(a, r[0])
    return a


GROUP.tile("throne_adolla", throne(COLORS["wood"], COLORS["blue"]), "fort")
GROUP.tile("throne_vaestrall", throne(COLORS["black"], COLORS["red"]), "fort")


def coffin(r, opened=False):
    a = new(1, 2)
    shadow(a, 13, 42, 11, 4)
    fill(a, 3, 6, 20, 42, r[2])
    fill(a, 3, 6, 20, 38, r[4])
    fill(a, 3, 6, 4, 38, r[5])
    fill(a, 19, 6, 20, 38, r[2])
    fill(a, 3, 39, 20, 42, r[1])
    if opened:
        fill(a, 6, 9, 17, 35, rgb("17131d"))
        fill(a, 14, 12, 22, 40, r[3])
        fill(a, 14, 12, 14, 40, r[5])
    else:
        fill(a, 9, 10, 14, 15, r[3])
        fill(a, 8, 16, 15, 33, r[3])
        fill(a, 8, 16, 8, 33, r[5])
        fill(a, 11, 18, 12, 32, COLORS["iron"][3])
        fill(a, 9, 21, 14, 21, COLORS["iron"][2])
    return a


GROUP.tile("sarcophagus", coffin(COLORS["stone"]), "wall")
GROUP.tile("sarcophagus_open", coffin(COLORS["stone"], True), "wall")


def gravestone(cracked):
    a = new()
    stone = COLORS["stone"]
    shadow(a, 12, 20, 9, 3)
    fill(a, 6, 6, 17, 19, stone[3])
    fill(a, 7, 5 if cracked else 4, 16, 6, stone[4])
    fill(a, 6, 6, 7, 19, stone[5])
    fill(a, 16, 6, 17, 19, stone[1])
    fill(a, 9, 9, 14, 9, stone[1])
    fill(a, 9, 12, 13, 12, stone[1])
    if cracked:
        line(a, 12, 5, 9, 19, stone[0])
        fill(a, 5, 17, 9, 19, COLORS["grass"][3])
    return a


def wooden_cross():
    a = new()
    wood = COLORS["wood"]
    shadow(a, 12, 20, 9, 3)
    fill(a, 11, 3, 13, 19, wood[3])
    fill(a, 6, 7, 18, 9, wood[4])
    fill(a, 6, 9, 18, 9, wood[1])
    return a


GROUP.tile("grab0", gravestone(False), "wall")
GROUP.tile("grab1", gravestone(True), "wall")
GROUP.tile("grab2", wooden_cross(), "wall")
