"""Fire, light, haze and shadows."""

import math

from autotile import edge_distance
from lib import COLORS, TILE, fill, line, pixel, rng, shadow
from registry import Group, frame_name, register_autotile
from textures import border, new

GROUP = Group("effect")


def flame(a, cx, by, h, w, frame, seed):
    """Flame h pixels high that burns from the row by upwards."""
    random = rng("fl", frame, seed)
    fire = COLORS["fire"]
    for y in range(h):
        t = y / h
        hw = w * (1 - t) ** 0.7 * (0.75 + 0.25 * math.sin(t * 6 + frame * 1.57 + seed))
        sway = math.sin(t * 4 + frame * 1.57 + seed) * 1.6 * t
        for x in range(-int(hw) - 1, int(hw) + 2):
            outward = abs(x) / (hw + 0.6)
            if outward > 1:
                continue
            v = (1 - outward) * (1 - t * 0.7)
            c = 5 if v > 0.72 else 4 if v > 0.5 else 3 if v > 0.28 else 2 if v > 0.1 else 1
            pixel(a, int(cx + x + sway), by - y, fire[c])
    for i in range(2):
        pixel(a, cx + random.randrange(-w, w + 1), by - h - random.randrange(0, 3), fire[3])


def blaze(frame):
    a = new()
    flame(a, 6, 21, 12, 4, frame, 0)
    flame(a, 18, 21, 11, 4, frame, 2)
    flame(a, 12, 22, 18, 5, frame, 1)
    return a


def campfire(frame):
    a = new()
    wood = COLORS["wood"]
    shadow(a, 12, 20, 10, 3)
    line(a, 4, 20, 18, 15, wood[3])
    line(a, 4, 21, 18, 16, wood[1])
    line(a, 6, 15, 20, 20, wood[4])
    line(a, 6, 16, 20, 21, wood[2])
    for x, y in ((2, 18), (5, 21), (10, 22), (16, 21), (20, 18)):
        fill(a, x, y, x + 2, y + 1, COLORS["stone"][3])
    flame(a, 12, 19, 14, 5, frame, 3)
    return a


def torch(frame):
    a = new()
    fill(a, 11, 11, 12, 19, COLORS["wood"][3])
    fill(a, 10, 10, 13, 11, COLORS["iron"][3])
    flame(a, 11, 10, 8, 2, frame, 1)
    return a


def brazier(frame):
    a = new(1, 2)
    iron = COLORS["iron"]
    shadow(a, 12, 44, 7, 3)
    fill(a, 11, 24, 12, 43, iron[2])
    fill(a, 11, 24, 11, 43, iron[4])
    fill(a, 6, 20, 17, 24, iron[2])
    fill(a, 6, 20, 17, 20, iron[4])
    fill(a, 8, 42, 15, 43, iron[3])
    flame(a, 11, 20, 14, 5, frame, 4)
    return a


def haze(frame):
    a = new()
    random = rng("fg")
    for _ in range(7):
        y = random.randrange(2, 22)
        left = (random.randrange(TILE) + frame * 6) % TILE
        length = random.randrange(8, 16)
        for k in range(length):
            x = (left + k) % TILE
            a[y, x] = (200, 210, 214, 90 if 2 < k < length - 2 else 45)
            a[(y + 1) % TILE, x] = (200, 210, 214, 60)
    return a


def umbra_shimmer(frame):
    a = new()
    random = rng("um")
    for _ in range(16):
        x = random.randrange(2, 22)
        y = (random.randrange(TILE) - frame * 6) % TILE
        c = COLORS["umbra"][random.choice((3, 4, 4, 5))]
        pixel(a, x, y, c, 200)
        pixel(a, x, (y + 1) % TILE, c, 120)
        pixel(a, x, (y + 2) % TILE, c, 60)
    return a


ANIMATED = {  # what draws a frame, and the terrain
    "blaze": (blaze, "fire"),
    "campfire": (campfire, "fire"),
    "torch": (torch, None),
    "brazier": (brazier, "wall"),
    "haze": (haze, None),
    "umbra_shimmer": (umbra_shimmer, None),
}
for frame in range(4):
    for name, (draw, terrain) in ANIMATED.items():
        GROUP.tile(frame_name(name, frame), draw(frame), terrain)


@GROUP.prop("lantern", None, shaded=False)
def lantern(a):
    iron, fire = COLORS["iron"], COLORS["fire"]
    fill(a, 11, 7, 12, 19, iron[1])
    fill(a, 9, 2, 14, 8, fire[4])
    fill(a, 10, 3, 12, 6, fire[5])
    fill(a, 8, 1, 15, 1, iron[2])
    fill(a, 8, 9, 15, 9, iron[2])
    fill(a, 11, 0, 12, 0, iron[2])


@GROUP.prop("street_lantern", "wall", 1, 2, shaded=False)
def street_lantern(a):
    iron, fire = COLORS["iron"], COLORS["fire"]
    shadow(a, 12, 44, 6, 3)
    fill(a, 11, 14, 12, 43, iron[2])
    fill(a, 11, 14, 11, 43, iron[3])
    fill(a, 8, 5, 15, 13, fire[4])
    fill(a, 10, 7, 12, 11, fire[5])
    border(a, 8, 4, 15, 13, iron[1])
    fill(a, 9, 2, 14, 3, iron[2])
    fill(a, 9, 42, 14, 43, iron[2])


def fog(m, frame):
    """Fog that drifts sideways and thins out at its edge."""
    edge = edge_distance(m, 9, 1.8)
    a = new()
    random = rng("fogt")
    waves = [(random.uniform(0, 6.28), random.choice((1, 2)), random.choice((1, 2, 3))) for _ in range(4)]
    for y in range(TILE):
        for x in range(TILE):
            inside = edge[y, x]
            n = sum(math.sin(2 * math.pi * (kx * (x - frame * 6) / TILE + ky * y / TILE) + p) for p, kx, ky in waves) / 4
            alpha = 0 if inside < 2 else 26 if inside < 5 else 42 if inside < 8 else 54
            if alpha and n > 0.3:
                alpha += 26
            if alpha and ((inside < 3) or 4.4 < inside < 5) and (x + y) % 2:
                alpha = max(0, alpha - 20)
            if alpha:
                a[y, x] = (196, 208, 214, alpha)
    return a


register_autotile("fog_field", fog, None, 4)


def cast_shadow(columns, rows):
    a = new()
    a[:rows, :columns] = (26, 22, 48, 84)
    return a


GROUP.tile("shadows_s", cast_shadow(24, 9))
GROUP.tile("shadows_e", cast_shadow(7, 24))
GROUP.tile("shadows_se", cast_shadow(7, 9))
GROUP.tile("shadows_full", cast_shadow(24, 24))
