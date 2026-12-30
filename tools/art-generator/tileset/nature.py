"""Trees, bushes, rocks, mountains and what grows between them."""

import math

import numpy as np

from lib import COLORS, TILE, fill, line, outline, over, pixel, rgb, rng, shadow
from registry import Group
from textures import foliage, new

GROUP = Group("nature")


def broadleaf(r, key, w=2, h=2, trunk="wood"):
    """Broad-leaved tree on w times h cells."""
    a = new(w, h)
    width, height = w * TILE, h * TILE
    cx = width / 2
    random = rng("t", key)
    t = COLORS[trunk]
    for y in range(int(height * 0.6), height - 3):
        k = 3 if y < height - 6 else 4
        for x in range(-k + 1, k):
            pixel(a, int(cx) + x, y, t[3] if x < -1 else t[2] if x < 1 else t[1])
    for x in range(-6, 7):
        if x % 3 == 0:
            pixel(a, int(cx) + x, height - 4, t[1])
    radius = width * 0.2
    blobs = [
        (cx, height * 0.36, width * 0.3),
        (cx - width * 0.21, height * 0.42, radius),
        (cx + width * 0.21, height * 0.43, radius),
        (cx - width * 0.12, height * 0.24, radius),
        (cx + width * 0.13, height * 0.23, radius * 0.95),
        (cx, height * 0.55, radius),
    ]
    blobs = [(x + random.uniform(-1.5, 1.5), y + random.uniform(-1.5, 1.5), z) for x, y, z in blobs]
    foliage(a, blobs, r, key)
    shadow(a, cx + 1, height - 4, width * 0.27, 4)
    return a


def pine(r, key, snow=False):
    """Conifer of five tiers."""
    a = new(1, 2)
    width, height = TILE, 2 * TILE
    cx = width // 2
    random = rng("pi", key)
    fill(a, cx - 1, height - 9, cx + 1, height - 3, COLORS["wood"][1])
    fill(a, cx - 1, height - 9, cx - 1, height - 3, COLORS["wood"][2])
    tiers = 5
    for tier in range(tiers):
        y0 = 3 + tier * (height - 16) // tiers
        length = (height - 16) // tiers + 7
        spread = 3 + tier * 1.9
        for y in range(length):
            hw = spread * (y + 1) / length + 0.8
            for x in range(-int(hw), int(hw) + 1):
                v = -x / hw * 0.6 + (0.25 if y < length * 0.5 else -0.35) + random.uniform(-0.25, 0.25)
                c = 1 if v < -0.5 else 2 if v < 0.1 else 3 if v < 0.55 else 4
                if y >= length - 2:
                    c = 0 if (x + tier) % 3 else 1
                col = r[c]
                if snow and y < length * 0.55 and v > -0.3:
                    col = COLORS["snow"][5 if v > 0.2 else 3]
                pixel(a, cx + x, y0 + y, col)
    shadow(a, cx + 1, height - 4, 9, 3)
    return a


for i in range(2):
    GROUP.tile(f"tree_oak{i}", broadleaf(COLORS["leaf"], i), "tree")
GROUP.tile("tree_autumn", broadleaf(COLORS["autumn"], 5), "tree")
for i in range(2):
    GROUP.tile(f"tree_olive{i}", broadleaf(COLORS["olive"], 7 + i), "tree")
for i in range(2):
    GROUP.tile(f"tree_mist{i}", broadleaf(COLORS["mist"], 11 + i), "tree")
GROUP.tile("tree_great", broadleaf(COLORS["leaf"], "great", 3, 3), "tree")
for i in range(2):
    GROUP.tile(f"pine{i}", pine(COLORS["pine"], i), "tree")
for i in range(2):
    GROUP.tile(f"pine_snow{i}", pine(COLORS["pine"], 5 + i, snow=True), "tree")


def cypress(key):
    a = new(1, 2)
    foliage(a, [(12, 10, 3.2), (12, 16, 4.2), (12, 22, 5), (12, 29, 5.6), (12, 36, 5.2)], COLORS["pine"], key, 0.3)
    fill(a, 11, 41, 13, 44, COLORS["wood"][1])
    shadow(a, 13, 44, 8, 3)
    return a


GROUP.tile("cypress", cypress(1), "tree")


def dead_tree(r, key):
    """Tree without leaves; the branches fork until they get too short."""
    a = new(2, 2)
    random = rng("ba", key)
    width = a.shape[1]
    height = a.shape[0]

    def branch(x, y, angle, length, thickness):
        if length < 3:
            return
        x1, y1 = x + math.cos(angle) * length, y + math.sin(angle) * length
        for k in range(int(thickness)):
            line(a, int(x) + k, int(y), int(x1) + k, int(y1), r[4] if k == 0 else r[2] if k < thickness - 1 else r[1])
        for side in (-1, 1):
            branch(x1, y1, angle + side * random.uniform(0.35, 0.7), length * random.uniform(0.6, 0.78), max(1, thickness - 1.4))

    branch(width / 2 - 2, height - 4, -math.pi / 2 + random.uniform(-0.1, 0.1), height * 0.3, 4.5)
    outline(a, r[0])
    shadow(a, width / 2, height - 4, 11, 3)
    return a


for i in range(2):
    GROUP.tile(f"tree_dead{i}", dead_tree(COLORS["dead"], i), "tree")
GROUP.tile("tree_burnt", dead_tree(COLORS["ash"], 9), "tree")


def palm(key):
    a = new(2, 2)
    x = 22.0
    for y in range(44, 14, -1):
        x += 0.12 if y < 34 else 0.05
        for k in range(4 if y > 38 else 3):
            pixel(a, int(x) + k, y, COLORS["ochre"][[4, 3, 2, 1][k]] if y % 4 else COLORS["ochre"][1])
    cx, cy = int(x) + 1, 14
    for angle in (-2.9, -2.35, -1.75, -1.2, -0.6, -0.1, 0.35, 2.8):
        L = 17
        for t in range(L):
            X = cx + math.cos(angle) * t
            Y = cy + math.sin(angle) * t * 0.7 + t * t * 0.032
            for k in range(-1, 3):
                if k == 2 and t % 3 == 0:
                    continue
                pixel(a, int(X), int(Y) + k, COLORS["green"][4 if k < 0 else 3 if k == 0 else 2 if k == 1 else 1])
    for d in ((-1, 1), (1, 2), (3, 0)):
        fill(a, cx + d[0], cy + d[1], cx + d[0] + 1, cy + d[1] + 1, COLORS["autumn"][2])
    outline(a, COLORS["green"][0])
    shadow(a, 24, 44, 10, 3)
    return a


for i in range(2):
    GROUP.tile(f"palm{i}", palm(i), "tree")


def forest(r, key, conifer=False):
    """Forest that can be entered: three small trees on one cell."""
    a = new()
    random = rng("fo", key)
    shadow(a, 12, 20, 11, 3, 70)
    b = new()
    for cx, cy in ((6, 8), (17, 7), (12, 13)):
        cx += random.randrange(-1, 2)
        fill(b, cx - 1, cy + 5, cx, cy + 8, COLORS["wood"][2])
        fill(b, cx + 1, cy + 5, cx + 1, cy + 8, COLORS["wood"][1])
        if conifer:
            for y in range(13):
                hw = (y % 5 + 1) * 0.9 + y * 0.18
                for x in range(-int(hw), int(hw) + 1):
                    pixel(b, cx + x, cy - 7 + y, r[4 if x < -hw * 0.4 else 2 if x < hw * 0.4 else 1] if y % 5 != 4 else r[0])
        else:
            foliage(b, [(cx, cy, 5.6), (cx - 2.5, cy + 1.5, 3.8), (cx + 2.8, cy + 1.6, 3.8)], r, (key, cx))
    over(a, b)
    return a


for name in ("leaf", "mist", "olive", "autumn", "pine"):
    for i in range(3):
        GROUP.tile(f"forest_{name}{i}", forest(COLORS[name], (name, i), name == "pine"), "forest")


def bush(r, key, flowers=None):
    """Bush, with flowers or berries in the colour flowers."""
    a = new()
    shadow(a, 12, 19, 10, 3, 70)
    b = new()
    foliage(b, [(7, 14, 5.5), (16, 14, 5.6), (12, 11, 6)], r, key)
    random = rng("bu", key)
    if flowers:
        for i in range(7):
            x, y = random.randrange(5, 20), random.randrange(7, 17)
            if b[y, x, 3]:
                pixel(b, x, y, flowers)
                pixel(b, x + 1, y, flowers)
    over(a, b)
    return a


GROUP.tile("bush0", bush(COLORS["leaf"], 0), "bush")
GROUP.tile("bush1", bush(COLORS["leaf"], 1, rgb("d9b7a0")), "bush")
GROUP.tile("bush_mist", bush(COLORS["mist"], 2), "bush")
GROUP.tile("bush_dry", bush(COLORS["olive"], 3), "bush")
GROUP.tile("bush_berry", bush(COLORS["green"], 4, COLORS["red"][3]), "bush")


def rock(r, key, w=1, h=1, size=1.0, top=None):
    """Rock of three blocks, top the ramp of what lies on it."""
    a = new(w, h)
    width, height = w * TILE, h * TILE
    shadow(a, width / 2 + 1, height - 5, width * 0.42 * size, 4, 70)
    b = np.zeros_like(a)
    for cx, cy, rx, ry in (
        (width * 0.5, height * 0.55, width * 0.36 * size, height * 0.3 * size),
        (width * 0.3, height * 0.66, width * 0.2 * size, height * 0.18 * size),
        (width * 0.72, height * 0.68, width * 0.18 * size, height * 0.16 * size),
    ):
        for y in range(height):
            for x in range(width):
                dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                distance = abs(dx) ** 1.6 + abs(dy) ** 1.6
                if distance <= 1:
                    v = -dx * 0.55 - dy * 0.8
                    facet = ((x * 2 + y) // 5 + (x - y) // 6) % 3
                    c = 4 if v > 0.55 else 3 if v > 0.1 else 2 if v > -0.4 else 1
                    if facet == 0:
                        c = max(0, c - 1)
                    pixel(b, x, y, (top or r)[5] if v > 0.8 else r[c])
    outline(b, r[0])
    over(a, b)
    return a


for i in range(2):
    GROUP.tile(f"rock{i}", rock(COLORS["stone"], i, size=0.85 + 0.15 * i), "wall")
GROUP.tile("rock_sand", rock(COLORS["ochre"], 3), "wall")
GROUP.tile("rock_black", rock(COLORS["ash"], 4), "wall")
GROUP.tile("rock_snow", rock(COLORS["cold"], 5, top=COLORS["snow"]), "wall")
GROUP.tile("boulder", rock(COLORS["stone"], 6, 2, 2), "wall")


def mountain(r, key, w, h, cap=None):
    """Mountain with a jagged ridge, cap the ramp of its summit."""
    a = new(w, h)
    width, height = w * TILE, h * TILE
    random = rng("mt", key)
    shadow(a, width / 2, height - 3, width * 0.48, 3, 60)
    peaks = [(width * 0.5, 2, width * 0.5)] + (
        [(width * 0.2, height * 0.42, width * 0.27), (width * 0.8, height * 0.36, width * 0.27)] if w > 1 else []
    )
    for cx, ty, hw in peaks:
        jag = [random.uniform(-2.2, 2.2) for _ in range(height + 2)]
        ridge = cx
        for y in range(int(ty), height - 2):
            down = max(0, (y - ty) / (height - 2 - ty))
            half = hw * (down**0.85)
            ridge = cx + math.sin(y * 0.45) * 1.6 + down * 2
            left, right = int(cx - half + jag[y // 3] * down), int(cx + half + jag[y // 3 + 1] * down)
            for x in range(max(0, left), min(width, right)):
                lit = x < ridge + ((y // 3) % 3 - 1)
                c = (4 if (x * 2 + y) % 9 < 5 else 3) if lit else (2 if (x - y) % 8 < 5 else 1)
                if (x + y * 2) % 13 == 0:
                    c -= 1
                col = r[max(0, c)]
                if cap and down < 0.38 + ((x * 3) % 5) * 0.03:
                    col = cap[5 if lit else 3]
                if x in (left, right - 1):
                    col = r[1]
                pixel(a, x, y, col)
    return a


for i in range(3):
    GROUP.tile(f"mountain{i}", mountain(COLORS["stone"], i, 1, 1), "mountain")
GROUP.tile("mountain_big", mountain(COLORS["stone"], 7, 2, 2), "mountain")
GROUP.tile("mountain_huge", mountain(COLORS["stone"], 8, 3, 3, COLORS["snow"]), "mountain")
GROUP.tile("mountain_snow", mountain(COLORS["cold"], 9, 2, 2, COLORS["snow"]), "mountain")
GROUP.tile("mountain_sand", mountain(COLORS["ochre"], 10, 2, 2), "mountain")
GROUP.tile("mountain_black", mountain(COLORS["ash"], 11, 2, 2), "mountain")


@GROUP.prop("reeds", None, shaded=False)
def reeds(a):
    olive = COLORS["olive"]
    for x, h in ((4, 12), (7, 16), (10, 11), (14, 15), (17, 12), (19, 9)):
        tip = x + (x % 3 - 1)
        line(a, x, 21, tip, 21 - h, olive[3])
        line(a, x + 1, 21, x + 1, 21 - h // 2, olive[1])
        fill(a, tip, 21 - h, tip + 1, 24 - h, COLORS["autumn"][1])


@GROUP.prop("tallgrass", None, shaded=False)
def tall_grass(a):
    random = rng("tall")
    for i in range(26):
        x, y = random.randrange(1, 23), random.randrange(9, 23)
        h = random.randrange(4, 8)
        for k in range(h):
            pixel(a, x + (k > h - 3) * (i % 2), y - k, COLORS["grass"][min(5, 1 + k * 4 // h)])


@GROUP.prop("lily", None, shaded=False)
def lily(a):
    for x, y in ((6, 8), (15, 14), (9, 18)):
        for dy in range(-2, 3):
            for dx in range(-3, 4):
                if dx * dx / 12 + dy * dy / 5 <= 1 and not (dx > 0 and dy == 0):
                    pixel(a, x + dx, y + dy, COLORS["green"][3 if dy < 1 else 2])
    pixel(a, 15, 13, rgb("e8c9c4"))
    pixel(a, 16, 13, rgb("f3e4da"))
    pixel(a, 15, 12, rgb("f3e4da"))


@GROUP.prop("bones", None, shaded=False)
def bones(a):
    cream = COLORS["cream"]
    for x in (6, 10, 14):
        line(a, x, 9, x - 1, 16, cream[4])
        line(a, x + 1, 9, x, 16, cream[2])
    line(a, 3, 9, 18, 9, cream[4])
    line(a, 3, 10, 18, 10, cream[2])
    fill(a, 17, 6, 21, 10, cream[4])
    pixel(a, 19, 8, cream[0])
    fill(a, 18, 11, 20, 11, cream[3])


@GROUP.prop("stump", "fort", shaded=False)
def stump(a):
    wood = COLORS["wood"]
    shadow(a, 12, 18, 8, 3)
    fill(a, 7, 10, 16, 17, wood[2])
    fill(a, 7, 10, 8, 17, wood[3])
    fill(a, 8, 7, 15, 11, wood[5])
    fill(a, 10, 8, 13, 10, wood[4])
    pixel(a, 11, 9, wood[2])
    outline(a, wood[0])


@GROUP.prop("log", shaded=False)
def log(a):
    wood = COLORS["wood"]
    shadow(a, 12, 18, 11, 3)
    fill(a, 2, 10, 20, 16, wood[3])
    fill(a, 2, 10, 20, 11, wood[4])
    fill(a, 2, 15, 20, 16, wood[1])
    fill(a, 18, 10, 21, 16, wood[5])
    fill(a, 19, 12, 20, 14, wood[3])
    fill(a, 6, 9, 10, 10, COLORS["grass"][3])
    outline(a, wood[0])
