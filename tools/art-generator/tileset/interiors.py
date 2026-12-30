"""Inner walls: the front of a wall, one tile high. Their tops are the autotiles crown_*."""

from houses import masonry
from lib import COLORS, TILE, fill, pixel, rgb, rng
from registry import Group
from textures import new

GROUP = Group("inner_wall")

WALLS = {  # ramp and kind of masonry
    "dark": ("dark", "brick"),
    "marble": ("marble", "block"),
    "cold": ("cold", "block"),
    "glow": ("glow", "block"),
    "wood": ("plank", "wood"),
    "rock": ("stone", "rock"),
}


def natural_rock():
    stone = COLORS["stone"]
    a = new()
    a[..., 3] = 255
    for y in range(TILE):
        for x in range(TILE):
            streak = (x * 7 + (x // 5) * 3 + (y // 9) * 4) % 11
            c = 1 if streak in (0, 1) else 3 if streak in (4, 5) else 2
            layer = (y + x // 4 * 3) % 8
            a[y, x, :3] = stone[c - 1 if layer == 0 else c + 1 if layer == 1 else c]
    return a


def inner_wall(name):
    ramp_name, kind = WALLS[name]
    r = COLORS[ramp_name]
    a = natural_rock() if kind == "rock" else masonry(kind, r, ("iw", name))
    fill(a, 0, 0, 23, 1, r[1])
    fill(a, 0, 20, 23, 23, r[2])
    fill(a, 0, 20, 23, 20, r[4])
    fill(a, 0, 23, 23, 23, r[0])
    return a


def holder(a, r, name):
    """For a torch, which is an object of its own."""
    fill(a, 10, 8, 13, 9, COLORS["iron"][2])
    fill(a, 11, 9, 12, 15, COLORS["wood"][3])


def crack(a, r, name):
    random = rng("cr", name)
    x = 8
    for y in range(3, 20):
        x += random.choice((-1, 0, 1, 1))
        pixel(a, x, y, r[0])
        pixel(a, x + 1, y, r[1])
    for i in range(5):
        pixel(a, x - 3 + i, 12 + i, r[0])


def passage(a, r, name):
    fill(a, 5, 3, 18, 23, r[4])
    fill(a, 18, 3, 18, 23, r[1])
    fill(a, 7, 5, 16, 23, rgb("14121c"))
    pixel(a, 7, 5, r[4])
    pixel(a, 16, 5, r[4])


def doorway(a, r, name):
    wood, iron = COLORS["wood"], COLORS["iron"]
    fill(a, 5, 3, 18, 23, r[4])
    fill(a, 7, 5, 16, 23, wood[2])
    for x in (7, 10, 13):
        fill(a, x, 5, x, 23, wood[3])
        fill(a, x + 2, 5, x + 2, 23, wood[1])
    fill(a, 7, 9, 16, 9, iron[2])
    fill(a, 7, 18, 16, 18, iron[2])
    fill(a, 14, 13, 14, 14, COLORS["ochre"][4])


def bars(a, r, name):
    iron = COLORS["iron"]
    fill(a, 4, 3, 19, 21, rgb("14121c"))
    for x in range(5, 20, 3):
        fill(a, x, 3, x, 21, iron[3])
        fill(a, x + 1, 3, x + 1, 21, iron[1])
    fill(a, 4, 11, 19, 12, iron[2])
    fill(a, 4, 3, 19, 3, iron[4])


def window(a, r, name):
    glass, shine = ("8fb0bd", "d9e6e2") if name != "dark" else ("4f6a80", "8aa3ae")
    fill(a, 8, 2, 15, 16, r[5])
    fill(a, 9, 3, 14, 15, rgb(glass))
    fill(a, 9, 3, 10, 8, rgb(shine))
    fill(a, 11, 3, 12, 15, r[2])
    fill(a, 9, 9, 14, 9, r[2])


PARTS = {"holder": holder, "crack": crack, "passage": passage, "doorway": doorway, "bars": bars, "window": window}

for name, (ramp_name, _) in WALLS.items():
    GROUP.tile(f"inner_wall_{name}", inner_wall(name), "wall")
    for part, draw in PARTS.items():
        a = inner_wall(name)
        draw(a, COLORS[ramp_name], name)
        GROUP.tile(f"inner_wall_{name}_{part}", a, "plain" if part == "passage" else "wall")
