"""Autotiles: surfaces of any shape whose edges find themselves.

Each function returns what draws one tile: draw(m, frame) for the neighbours in the mask m, see autotile.py.
"""

import numpy as np

from autotile import N, S, depth, edge_distance
from lib import COLORS, TILE, rng
from registry import register_autotile
from textures import cobbles, foliage, ground, new, wrap_pixel


def dissolving(tex, edge, wid=4.2, r=8):
    """Ground over ground, the edge dissolves into scattered pixels."""

    def fn(m, frame):
        inside = edge_distance(m, r)
        a = new()
        for y in range(TILE):
            for x in range(TILE):
                v = inside[y, x]
                if v >= wid or (v >= wid - 1.6 and (x + y) % 2 == 0) or (1.2 < v < wid - 1.6 and ((x * 5 + y * 3) % 7 == 0)):
                    a[y, x] = tex[y, x]
                    if edge is not None and v < wid + 1.2:
                        a[y, x, :3] = edge
        return a

    return fn


register_autotile("path", dissolving(ground(COLORS["dirt"], "P", 3, 10), COLORS["dirt"][2]), "plain")
register_autotile("sandpatch", dissolving(ground(COLORS["sand"], "S", 3, 6), COLORS["sand"][2]), "plain")
register_autotile("grasspatch", dissolving(ground(COLORS["grass"], "GP", 3, 9, True), COLORS["grass"][2]), "plain")
register_autotile("snowpatch", dissolving(ground(COLORS["snow"], "N", 4, 6), COLORS["snow"][2]), "plain")
register_autotile("scorch", dissolving(ground(COLORS["ash"], "A", 2, 10), COLORS["ash"][3]), "plain")


def breaking(r, tex):
    """Paving whose edge breaks off stone by stone."""

    def fn(m, frame):
        inside = edge_distance(m, 5, 0.6)
        a = new()
        for y in range(TILE):
            for x in range(TILE):
                v = inside[y, x]
                if v >= 2.6 or (v >= 1 and (x // 4 * 3 + y // 6 * 5 + m) % 3 == 0):
                    a[y, x] = tex[y, x]
                    if v < 3.4 and not m & S and y > 18:
                        a[y, x, :3] = r[1]
        return a

    return fn


register_autotile("pave", breaking(COLORS["cobble"], cobbles(COLORS["cobble"], "pv")), "plain")


def waves(r, frame, key):
    """Open water with waves that sway in four frames."""
    a = new()
    a[..., :3] = r[2]
    a[..., 3] = 255
    random = rng("w", key)
    for i in range(9):
        x, y, length = random.randrange(TILE), random.randrange(TILE), random.choice((3, 4, 6))
        phase = random.randrange(4)
        c = r[3] if i % 3 else r[1]
        shift = [0, 1, 2, 1][(frame + phase) % 4]
        for k in range(length):
            wrap_pixel(a, x + k + shift, y + (1 if 0 < k < length - 1 else 0), c)
        if i % 3 == 1 and (frame + phase) % 4 == 0:
            wrap_pixel(a, x + 1 + shift, y + 1, r[4])
            wrap_pixel(a, x + 2 + shift, y + 1, r[4])
    return a


def water(r, bank, quay=False, key="w"):
    """Water with a visible bank at its upper edge. quay: the bank is a wall of stone."""
    texture = [waves(r, f, key) for f in range(4)]

    def fn(m, frame):
        inside = edge_distance(m, 8 if not quay else 1, 1.0 if not quay else 0)
        shape = inside > (1.3 if not quay else 0)
        rows = depth(shape, m, False)
        a = new()
        bank_height = 6 if not quay else 9
        br = [0, 1, 1, 0][frame]
        for y in range(TILE):
            for x in range(TILE):
                if not shape[y, x]:
                    continue
                u = rows[y, x]
                v = inside[y, x]
                if u < bank_height:
                    if quay:
                        c = (
                            bank[4]
                            if u == 0
                            else bank[1] if (u % 4 == 0 or (x + (u // 4) * 4) % 8 == 0) else bank[2] if u < bank_height - 2 else bank[1]
                        )
                    else:
                        c = bank[4] if u == 0 else bank[3] if u == 1 else bank[2] if (x * 3 + u) % 5 else bank[1]
                    if u == bank_height - 1:
                        c = bank[0]
                elif u == bank_height + br:
                    c = r[5] if (x + frame) % 7 < 5 else r[4]
                elif u < bank_height + 3:
                    c = r[1]
                elif v < 2.6:
                    c = bank[1] if not quay else bank[3] if v < 1.5 else bank[1]
                elif v < 3.7 + br * 0.6:
                    c = r[4] if (x + y + frame) % 5 < 3 else r[3]
                elif v < 6:
                    c = r[3] if (x + y) % 2 or v < 4.8 else texture[frame][y, x, :3]
                else:
                    c = texture[frame][y, x, :3]
                a[y, x] = (*map(int, c), 255)
        return a

    return fn


register_autotile("water", water(COLORS["water"], COLORS["dirt"]), "water", 4)
register_autotile("sea", water(COLORS["sea"], COLORS["sand"], key="s"), "water", 4)
register_autotile("canal", water(COLORS["water"], COLORS["stone"], True, "c"), "water", 4)
register_autotile("wharf", water(COLORS["sea"], COLORS["marble"], True, "k"), "water", 4)
register_autotile("swamp", water(COLORS["swamp"], COLORS["mist"], key="sw"), "water")


def cliff(top, rock, front=13, rough=1.0, radius=7, edge=None):
    """Raised ground: its surface `top` and a front of rock, front pixels high, lit from above."""

    def fn(m, frame):
        inside = edge_distance(m, radius, rough)
        shape = inside > 0.6
        rows = depth(shape, m, True)
        a = new()
        for y in range(TILE):
            for x in range(TILE):
                if not shape[y, x]:
                    continue
                u = rows[y, x]
                v = inside[y, x]
                if u < front:
                    s = (x * 7 + (x // 5) * 3) % 11
                    c = 2
                    if s in (0, 1):
                        c = 1
                    if s in (4, 5):
                        c = 3
                    if (y + x // 4 * 3) % 7 == 0:
                        c = max(0, c - 1)
                    if (y + x // 4 * 3) % 7 == 1:
                        c = min(5, c + 1)
                    if u < 2:
                        c = 0
                    elif u < 4:
                        c = max(0, c - 1)
                    if u >= front - 1:
                        c = 5
                    elif u == front - 2:
                        c = 4
                    col = rock[c]
                else:
                    col = top[y, x, :3]
                    if v < 2:
                        col = (edge or rock)[5 if (not m & N and y < 5) or x < 4 else 3]
                    elif v < 3 and (x + y) % 2:
                        col = (edge or rock)[3]
                a[y, x] = (*map(int, col), 255)
        return a

    return fn


register_autotile("cliff", cliff(ground(COLORS["grass"], "CT", 3, 8), COLORS["stone"], edge=COLORS["grass"]), "wall")
register_autotile("rockmass", cliff(ground(COLORS["stone"], "RT", 2, 10), COLORS["stone"]), "wall")
register_autotile("dune", cliff(ground(COLORS["sand"], "DT", 4, 5), COLORS["sand"], 9, edge=COLORS["sand"]), "mountain")
register_autotile("snowcliff", cliff(ground(COLORS["snow"], "ST", 4, 5), COLORS["cold"], edge=COLORS["snow"]), "wall")
register_autotile("blackcliff", cliff(ground(COLORS["umbra"], "BT", 2, 8), COLORS["ash"]), "wall")


def crown(r):
    """Top of the inner walls, dark; their front is one of the inner_wall_*."""
    t = new()
    t[..., :3] = r[0]
    t[..., 3] = 255

    def fn(m, frame):
        inside = edge_distance(m, 1, 0)
        a = t.copy()
        for y in range(TILE):
            for x in range(TILE):
                v = inside[y, x]
                if v < 1:
                    a[y, x, :3] = r[1]
                elif v < 3:
                    a[y, x, :3] = r[4] if (y < 4 or x < 4) else r[3]
                elif v < 4:
                    a[y, x, :3] = r[2]
                elif v < 5:
                    a[y, x, :3] = r[1]
        return a

    return fn


register_autotile("crown_dark", crown(COLORS["dark"]), "wall")
register_autotile("crown_marble", crown(COLORS["marble"]), "wall")
register_autotile("crown_cold", crown(COLORS["cold"]), "wall")
register_autotile("crown_glow", crown(COLORS["glow"]), "wall")
register_autotile("crown_wood", crown(COLORS["wood"]), "wall")


def carpet(r, trim):
    """Carpet with a border in the colour trim."""

    def fn(m, frame):
        inside = edge_distance(m, 1, 0)
        a = new()
        for y in range(TILE):
            for x in range(TILE):
                v = inside[y, x]
                if v < 1:
                    continue
                c = r[1] if v < 2 else trim if v < 4 else r[1] if v < 5 else r[2]
                if v >= 8 and ((x % 12 in (5, 6) and y % 12 in (5, 6))):
                    c = r[3]
                a[y, x] = (*c, 255)
        return a

    return fn


register_autotile("carpet_red", carpet(COLORS["red"], COLORS["ochre"][3]), "plain")
register_autotile("carpet_blue", carpet(COLORS["blue"], COLORS["iron"][4]), "plain")
register_autotile("carpet_black", carpet(COLORS["black"], COLORS["ochre"][3]), "plain")


def chasm(m, frame):
    """Crack in the ground with pulsing Umbra at its bottom."""
    edge = edge_distance(m, 6, 1.3)
    shape = edge > 1.5
    rows = depth(shape, m, False)
    a = new()
    umbra = COLORS["umbra"]
    pulse = [2, 3, 4, 3][frame]
    for y in range(TILE):
        for x in range(TILE):
            if not shape[y, x]:
                continue
            down = rows[y, x]
            inside = edge[y, x]
            c = (
                COLORS["ash"][3]
                if down == 0
                else (
                    COLORS["ash"][2 if (x * 5 + down) % 4 else 1]
                    if down < 5
                    else (
                        umbra[min(5, pulse + 1)]
                        if down < 6 or inside < 2.6
                        else (
                            umbra[pulse]
                            if down < 8 or inside < 4
                            else umbra[pulse - 1] if inside < 6 or down < 11 else umbra[1] if inside < 8.5 else umbra[0]
                        )
                    )
                )
            )
            if inside > 6 and (x * 11 + y * 7) % 53 == frame * 3:
                c = umbra[pulse]
            a[y, x] = (*c, 255)
    return a


register_autotile("chasm", chasm, "water", 4)


def canopy(r, key):
    """Dense forest from above, not to be entered."""
    big = np.zeros((TILE * 3, TILE * 3, 4), np.uint8)
    random = rng("cp", key)
    blobs = []
    pts = [(random.uniform(0, TILE), random.uniform(0, TILE), random.uniform(6, 8)) for _ in range(14)]
    for x, y, radius in pts:
        for ox in (0, TILE, 2 * TILE):
            for oy in (0, TILE, 2 * TILE):
                blobs.append((x + ox, y + oy, radius))
    big[...] = (*r[1], 255)
    foliage(big, blobs, r, key)
    texture = big[TILE : 2 * TILE, TILE : 2 * TILE]

    def fn(m, frame):
        inside = edge_distance(m, 9, 1.6)
        shape = inside > 0.8
        rows = depth(shape, m, True)
        a = new()
        for y in range(TILE):
            for x in range(TILE):
                if not shape[y, x]:
                    continue
                v = inside[y, x]
                u = rows[y, x]
                c = texture[y, x, :3]
                if u < 5:
                    c = COLORS["wood"][1] if x % 8 in (3, 4) else r[0]
                elif u < 7:
                    c = r[0] if (x + y) % 2 else r[1]
                elif v < 1.9:
                    c = r[0] if (y > 12 or x > 12) else r[2]
                elif v < 3.4 and (y < 8 or x < 8):
                    c = r[4] if (x + y) % 3 else r[3]
                a[y, x] = (*map(int, c), 255)
        return a

    return fn


for name, r in (("wood_leaf", "leaf"), ("wood_mist", "mist"), ("wood_pine", "pine")):
    register_autotile(name, canopy(COLORS[r], name), "tree")
