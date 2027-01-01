"""Grounds: whole tiles that repeat in every direction."""

import math

from lib import COLORS, TILE, pixel, rgb, rng
from registry import Group
from textures import cobbles, ground, planks, slabs, wrap_pixel

GROUP = Group("ground")

FLOWERS = ("e6dcc4", "c9756b", "8a86b8")


def flower_meadow(i):
    a = ground(COLORS["grass"], 20 + i, 3, 8, True)
    random = rng("fl", i)
    for _ in range(5):
        x, y = random.randrange(2, 22), random.randrange(2, 21)
        c = rgb(FLOWERS[i])
        pixel(a, x, y, c)
        pixel(a, x + 1, y, c)
        pixel(a, x, y + 1, COLORS["grass"][1])
        pixel(a, x + 1, y - 1, COLORS["cream"][5])
    return a


def rippled_sand(i):
    sand = COLORS["sand"]
    a = ground(sand, i, 3, 6)
    if i > 1:
        for x in range(TILE):
            y = int(9 + i * 2 + 2.2 * math.sin(x / TILE * 2 * math.pi))
            pixel(a, x, y, sand[2])
            pixel(a, x, y - 1, sand[4])
            pixel(a, x, (y + 11) % TILE, sand[2])
            pixel(a, x, (y + 10) % TILE, sand[4])
    return a


def mossy_cobbles(i):
    a = cobbles(COLORS["cobble"], 10 + i)
    random = rng("moss", i)
    for _ in range(16):
        x, y = random.randrange(TILE), random.randrange(TILE)
        if tuple(a[y, x, :3]) == COLORS["cobble"][2]:
            for k in range(4):
                wrap_pixel(a, x + k, y, COLORS["grass"][2 + k % 2])
    return a


for i in range(8):
    GROUP.tile(f"grass{i}", ground(COLORS["grass"], i, 3, 9 if i < 5 else 6, tuft=i >= 3, contrast=1 if i % 2 else -1), "plain")
for i in range(3):
    GROUP.tile(f"flowers{i}", flower_meadow(i), "plain")
for i in range(4):
    GROUP.tile(f"grassdry{i}", ground(COLORS["grassdry"], i, 3, 9, tuft=i > 1), "plain")
for i in range(4):
    GROUP.tile(f"mistgrass{i}", ground(COLORS["mist"], i, 2, 9, tuft=i > 1), "plain")
for i in range(4):
    GROUP.tile(f"dirt{i}", ground(COLORS["dirt"], i, 3, 11), "plain")
for i in range(4):
    GROUP.tile(f"sand{i}", rippled_sand(i), "plain")
for i in range(4):
    GROUP.tile(f"snow{i}", ground(COLORS["snow"], i, 4, 7, contrast=-1 if i % 2 else 1), "plain")
for i in range(4):
    GROUP.tile(f"ash{i}", ground(COLORS["ash"], i, 2, 12), "plain")
for i in range(4):
    GROUP.tile(f"blackrock{i}", ground(COLORS["umbra"], i, 1, 9), "plain")
for i in range(6):
    GROUP.tile(f"cobble{i}", cobbles(COLORS["cobble"], i), "plain")
for i in range(3):
    GROUP.tile(f"cobble_moss{i}", mossy_cobbles(i), "plain")
for i in range(4):
    GROUP.tile(f"graystone{i}", slabs(COLORS["stone"], i, 3, 12), "plain")
for i in range(4):
    GROUP.tile(f"marblefloor{i}", slabs(COLORS["marble"], i, 4, 12 if i < 2 else 24), "plain")
for i in range(4):
    GROUP.tile(f"coldfloor{i}", slabs(COLORS["cold"], i, 3, 24 if i > 1 else 12), "plain")
for i in range(4):
    GROUP.tile(f"darkfloor{i}", slabs(COLORS["dark"], i, 2, 12), "plain")
for i in range(4):
    GROUP.tile(f"glowfloor{i}", slabs(COLORS["glow"], i, 2, 12), "plain")
for i in range(4):
    GROUP.tile(f"woodfloor{i}", planks(COLORS["wood"], i, 3), "plain")
for i in range(4):
    GROUP.tile(f"deck{i}", planks(COLORS["plank"], i, 3), "plain")
for i in range(2):
    GROUP.tile(f"deckv{i}", planks(COLORS["plank"], 8 + i, 3, True), "plain")


def mosaic(pattern, center, kind):
    """Marble with a pattern: 0 diamond, 1 border, 2 checks, 3 round."""
    a = slabs(COLORS["marble"], "m" + str(kind), 4, 24)
    for y in range(TILE):
        for x in range(TILE):
            u, v = abs(x - 11.5), abs(y - 11.5)
            d = u + v
            if kind == 0 and 7 < d < 10:
                a[y, x, :3] = pattern[2 + (x // 2 + y // 2) % 2]
            elif kind == 0 and d <= 4:
                a[y, x, :3] = center[3 - (x + y) % 2]
            elif kind == 1 and max(u, v) > 8 and max(u, v) < 11:
                a[y, x, :3] = pattern[2 + ((x // 3 + y // 3) % 2)]
            elif kind == 2 and (x // 4 + y // 4) % 2:
                a[y, x, :3] = pattern[3] if (x % 4 and y % 4) else pattern[2]
            elif kind == 3:
                distance = math.hypot(u, v)
                if 7.5 < distance < 10.5:
                    a[y, x, :3] = pattern[2 + (int(math.degrees(math.atan2(y - 11.5, x - 11.5)) // 22) % 2)]
                elif distance < 4.5:
                    a[y, x, :3] = center[3]
    return a


GROUP.tile("mosaic_diamond", mosaic(COLORS["blue"], COLORS["ochre"], 0), "plain")
GROUP.tile("mosaic_border", mosaic(COLORS["blue"], COLORS["ochre"], 1), "plain")
GROUP.tile("mosaic_check", mosaic(COLORS["terra"], COLORS["ochre"], 2), "plain")
GROUP.tile("mosaic_round", mosaic(COLORS["blue"], COLORS["ochre"], 3), "plain")
GROUP.tile("checker_dark", mosaic(COLORS["black"], COLORS["ochre"], 2), "plain")
for i in range(3):
    GROUP.tile(f"arenasand{i}", ground(COLORS["sand"], 30 + i, 2, 10), "plain")


def field(kind, i=0):
    """Furrows, empty (tilled) or with wheat or a crop."""
    a = ground(COLORS["dirt"], ("f", kind, i), 2, 6)
    random = rng("fd", kind, i)
    for y in range(0, TILE, 6):
        a[y + 4 : y + 6, :, :3] = COLORS["dirt"][1]
        a[y, :, :3] = COLORS["dirt"][3]
        if kind == "tilled":
            continue
        for x in range(0, TILE, 3):
            if kind == "wheat":
                for k in range(5):
                    pixel(a, x + random.randrange(2), y + 4 - k, COLORS["ochre"][[2, 3, 3, 4, 5][k]])
                pixel(a, x + 2, y + 2, COLORS["ochre"][2])
                pixel(a, x + 2, y + 3, COLORS["ochre"][1])
            if kind == "crop" and x % 6 == 0:
                for dx, dy, c in ((1, 3, 2), (0, 2, 3), (2, 2, 3), (1, 1, 4), (3, 3, 2), (1, 2, 4)):
                    pixel(a, x + dx, y + dy, COLORS["leaf"][c])
    return a


GROUP.tile("field_tilled", field("tilled"), "plain")
for i in range(2):
    GROUP.tile(f"field_wheat{i}", field("wheat", i), "plain")
GROUP.tile("field_crop", field("crop"), "plain")
