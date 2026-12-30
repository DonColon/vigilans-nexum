"""The dimension of the Nexus and the threads of the bond."""

import math

from lib import COLORS, TILE, pixel, rng
from registry import Group, frame_name, register_autotile
from textures import ground, new, slabs
from transitions import cliff

GROUP = Group("nexus")


def emptiness(i):
    a = ground(COLORS["void"], i, 1, 5)
    random = rng("st", i)
    for k in range(4):
        x, y = random.randrange(TILE), random.randrange(TILE)
        a[y, x, :3] = COLORS["void"][5 if k else 4]
    return a


for i in range(3):
    GROUP.tile(f"emptiness{i}", emptiness(i), "wall")


register_autotile("nexus_island", cliff(slabs(COLORS["glow"], "ni", 3, 12), COLORS["void"], 10, 0.4, 4, edge=COLORS["glow"]), "plain")


def thread(dirs, frame):
    """Golden thread from the middle of the cell towards every direction in dirs."""
    a = new()
    gold = COLORS["gold"]
    ends = {"n": (12, -1), "s": (12, 24), "w": (-1, 12), "e": (24, 12), "ne": (24, -1), "sw": (-1, 24), "nw": (-1, -1), "se": (24, 24)}
    for d in dirs:
        x1, y1 = ends[d]
        for t in range(0, 49):
            share = t / 48
            x = 12 + (x1 - 12) * share
            y = 12 + (y1 - 12) * share
            sway = math.sin(share * math.pi) * 1.5 * math.sin(share * 6.28 + frame * 1.57)
            if d in "ns":
                x += sway
            else:
                y += sway
            for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                X, Y = int(x) + ox, int(y) + oy
                if 0 <= X < TILE and 0 <= Y < TILE and a[Y, X, 3] == 0:
                    a[Y, X] = (*gold[1], 90)
            pixel(a, int(x), int(y), gold[5 if (t + frame * 12) % 48 < 8 else 3])
    return a


for name, dirs in (
    ("h", "we"),
    ("v", "ns"),
    ("ne", ["ne", "sw"]),
    ("nw", ["nw", "se"]),
    ("end_w", "w"),
    ("end_e", "e"),
    ("end_n", "n"),
    ("end_s", "s"),
):
    for f in range(4):
        GROUP.tile(frame_name(f"thread_{name}", f), thread(dirs, f))
