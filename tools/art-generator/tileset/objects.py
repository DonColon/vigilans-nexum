"""Things of towns and camps."""

import math

import numpy as np

from lib import COLORS, fill, line, outline, pixel, rgb, rng
from registry import Group
from textures import border, bricks

GROUP = Group("object")


def crate(a, x, y, s=11, r=None):
    r = r or COLORS["wood"]
    fill(a, x, y, x + s, y + s, r[3])
    fill(a, x, y, x + s, y + 3, r[5])
    border(a, x, y + 4, x + s, y + s, r[1])
    fill(a, x + 1, y + 4, x + s - 1, y + 4, r[4])
    line(a, x + 2, y + s - 1, x + s - 2, y + 6, r[2])
    border(a, x, y, x + s, y + s, r[0])


def barrel(a, x, y):
    wood = COLORS["wood"]
    for i in range(10):
        c = [2, 4, 5, 4, 3, 3, 2, 2, 1, 1][i]
        fill(a, x + i, y + (1 if i in (0, 9) else 0), x + i, y + 13 - (1 if i in (0, 9) else 0), wood[c])
    fill(a, x + 1, y, x + 8, y + 2, wood[4])
    fill(a, x + 2, y + 1, x + 7, y + 1, wood[1])
    for yy in (y + 4, y + 10):
        fill(a, x, yy, x + 9, yy, COLORS["iron"][3])
    for yy in range(y + 1, y + 13):
        pixel(a, x - 1, yy, wood[0])
        pixel(a, x + 10, yy, wood[0])
    fill(a, x + 1, y - 1, x + 8, y - 1, wood[0])
    fill(a, x + 1, y + 14, x + 8, y + 14, wood[0])


@GROUP.prop("crate")
def single_crate(a):
    crate(a, 5, 7, 13)


@GROUP.prop("crates")
def crates(a):
    crate(a, 1, 10, 11)
    crate(a, 12, 10, 11)
    crate(a, 7, 1, 10)


@GROUP.prop("fruit_crate", "fort")
def fruit_crate(a):
    crate(a, 4, 8, 14)
    for i in range(8):
        fill(
            a,
            6 + (i % 4) * 3,
            8 + (i // 4) * 2,
            8 + (i % 4) * 3,
            9 + (i // 4) * 2,
            COLORS["red"][3 + (i % 3 == 0)] if i % 2 else COLORS["ochre"][4],
        )


@GROUP.prop("barrel")
def single_barrel(a):
    barrel(a, 7, 6)


@GROUP.prop("barrels")
def barrels(a):
    barrel(a, 2, 7)
    barrel(a, 13, 7)
    barrel(a, 8, 2)


def sack(a, x, y):
    thatch = COLORS["thatch"]
    fill(a, x, y + 3, x + 9, y + 10, thatch[3])
    fill(a, x + 1, y + 2, x + 8, y + 11, thatch[3])
    fill(a, x + 1, y + 3, x + 3, y + 8, thatch[4])
    fill(a, x + 7, y + 4, x + 9, y + 10, thatch[2])
    fill(a, x + 3, y, x + 6, y + 1, thatch[4])
    fill(a, x + 3, y + 2, x + 6, y + 2, thatch[1])


@GROUP.prop("sacks", "fort")
def pile_of_sacks(a):
    sack(a, 2, 9)
    sack(a, 12, 9)
    sack(a, 7, 4)
    outline(a, COLORS["wood"][0])


def vase(a, x, y, r):
    fill(a, x + 2, y, x + 5, y + 1, r[4])
    fill(a, x + 3, y + 2, x + 4, y + 2, r[2])
    fill(a, x, y + 3, x + 7, y + 8, r[3])
    fill(a, x + 1, y + 3, x + 2, y + 7, r[5])
    fill(a, x + 1, y + 9, x + 6, y + 11, r[2])
    fill(a, x + 6, y + 4, x + 7, y + 8, r[1])


@GROUP.prop("amphorae")
def amphorae(a):
    vase(a, 3, 9, COLORS["terra"])
    vase(a, 13, 9, COLORS["ochre"])
    vase(a, 8, 3, COLORS["terra"])
    outline(a, COLORS["terra"][0])


def stall(stripe1, stripe2, goods):
    def draw(a):
        wood = COLORS["wood"]
        fill(a, 3, 18, 5, 43, wood[3])
        fill(a, 42, 18, 44, 43, wood[2])
        fill(a, 2, 30, 45, 41, wood[3])
        fill(a, 2, 30, 45, 31, wood[5])
        fill(a, 2, 40, 45, 41, wood[1])
        for x in range(6, 45, 8):
            fill(a, x, 32, x, 40, wood[2])
        random = rng(goods)
        for x in range(4, 43, 4):
            c = COLORS[random.choice(goods.split())]
            fill(a, x, 26, x + 2, 29, c[3])
            fill(a, x, 26, x + 1, 26, c[4])
        for x in range(0, 48):
            s = stripe1 if (x // 6) % 2 else stripe2
            for y in range(4, 22):
                c = 4 if y < 7 else 3 if y < 17 else 2
                pixel(a, x, y, s[c])
            for y in range(22, 25 if x % 6 in (1, 2, 3, 4) else 23):
                pixel(a, x, y, s[1])
        fill(a, 0, 3, 47, 3, wood[1])
        fill(a, 2, 25, 45, 25, rgb("2b2230"))

    return draw


# awning, goods
STALLS = (
    ("red", "red ochre leaf"),
    ("blue", "cold blue iron"),
    ("green", "leaf terra ochre"),
    ("ochre", "purple red terra"),
)
for i, (awning, goods) in enumerate(STALLS):
    GROUP.add_prop(f"market_stall{i}", stall(COLORS[awning], COLORS["cream"], goods), "wall", 2, 2)


@GROUP.prop("cart", "wall", 2)
def cart(a, load=True):
    wood = COLORS["wood"]
    fill(a, 4, 10, 38, 20, wood[3])
    fill(a, 4, 10, 38, 11, wood[5])
    fill(a, 4, 19, 38, 20, wood[1])
    fill(a, 38, 17, 46, 18, wood[4])
    for x in range(8, 38, 6):
        fill(a, x, 12, x, 19, wood[2])
    if load:
        for x in (7, 16, 25):
            sack(a, x, 1)
        fill(a, 4, 10, 38, 11, wood[5])
    for cx in (12, 31):
        for y in range(24):
            for x in range(48):
                distance = math.hypot(x - cx, y - 17.5)
                if 4 < distance <= 5.6:
                    pixel(a, x, y, wood[1])
                elif distance <= 4:
                    if x == cx or y == 17 or distance < 1.5:
                        pixel(a, x, y, wood[4])


@GROUP.prop("cart_empty", "wall", 2)
def empty_cart(a):
    cart(a, False)


@GROUP.prop("well", "wall", 2, 2)
def well(a):
    stone = COLORS["stone"]
    wood = COLORS["wood"]
    for y in range(26, 45):
        for x in range(4, 44):
            dx = (x - 23.5) / 19
            if y < 38 and dx * dx + ((y - 33) / 7) ** 2 <= 1:
                pixel(a, x, y, stone[4] if dx * dx + ((y - 33) / 7) ** 2 > 0.62 else COLORS["water"][1 if y < 33 else 2])
            elif y >= 33 and dx * dx + ((y - 38) / 7) ** 2 <= 1:
                pixel(a, x, y, stone[1] if (y % 4 == 0 or (x + (y // 4) * 4) % 8 == 0) else stone[3 if x < 24 else 2])
    fill(a, 6, 10, 8, 32, wood[3])
    fill(a, 39, 10, 41, 32, wood[2])
    for y in range(9):
        fill(a, 3, 3 + y, 44, 3 + y, COLORS["terra"][4 if y < 2 else 3 if y % 3 else 1])
    fill(a, 9, 16, 38, 17, wood[2])
    fill(a, 23, 18, 23, 24, wood[4])
    fill(a, 21, 24, 26, 28, wood[4])
    fill(a, 21, 24, 26, 24, COLORS["iron"][3])
    outline(a, wood[0])


@GROUP.prop("fountain", "wall", 2, 2)
def fountain(a):
    marble = COLORS["marble"]
    water = COLORS["water"]
    for y in range(18, 46):
        for x in range(1, 47):
            dx = (x - 23.5) / 22
            q = dx * dx + ((y - 31) / 12) ** 2
            q2 = dx * dx + ((y - 35) / 11) ** 2
            if q <= 1:
                pixel(a, x, y, marble[4] if q > 0.76 else (water[4] if (x + y * 2) % 9 < 2 else water[3]))
            elif y >= 31 and q2 <= 1:
                pixel(a, x, y, marble[2 if x < 30 else 1])
    fill(a, 21, 12, 26, 32, marble[3])
    fill(a, 21, 12, 22, 32, marble[5])
    fill(a, 15, 14, 32, 17, marble[4])
    fill(a, 15, 14, 32, 14, marble[5])
    fill(a, 15, 18, 32, 18, marble[1])
    for i in range(8):
        pixel(a, 14 - i // 3, 18 + i * 2, water[5])
        pixel(a, 33 + i // 3, 18 + i * 2, water[5])
        pixel(a, 14 - i // 3, 19 + i * 2, water[4])
        pixel(a, 33 + i // 3, 19 + i * 2, water[4])
    for i in range(5):
        pixel(a, 23 - i, 6 + i, water[5])
        pixel(a, 24 + i, 6 + i, water[5])


def tent(c, trim):
    def draw(a):
        for y in range(4, 42):
            hw = int(3 + (y - 4) * 0.5)
            fill(a, 24 - hw, y, 23 + hw, y, c[3])
            fill(a, 24 - hw, y, 24 - hw // 2, y, c[4])
            fill(a, 24 + hw // 3, y, 23 + hw, y, c[2])
            pixel(a, 24 - hw, y, c[5])
            pixel(a, 23 + hw, y, c[0])
            if y > 18:
                h = (y - 18) // 3
                fill(a, 24 - h, y, 23 + h, y, rgb("1d1822"))
        fill(a, 3, 40, 18, 41, trim[3])
        fill(a, 30, 40, 45, 41, trim[2])
        fill(a, 23, 0, 24, 5, COLORS["wood"][3])
        fill(a, 25, 0, 31, 3, trim[3])

    return draw


GROUP.add_prop("tent", tent(COLORS["cream"], COLORS["blue"]), "fort", 2, 2)
GROUP.add_prop("tent_vaestrall", tent(COLORS["black"], COLORS["ochre"]), "fort", 2, 2)
GROUP.add_prop("tent_red", tent(COLORS["red"], COLORS["ochre"]), "fort", 2, 2)


@GROUP.prop("anvil")
def anvil(a):
    iron = COLORS["iron"]
    fill(a, 7, 14, 16, 20, COLORS["wood"][2])
    fill(a, 4, 7, 19, 10, iron[3])
    fill(a, 4, 7, 19, 7, iron[5])
    fill(a, 2, 8, 4, 9, iron[3])
    fill(a, 9, 11, 14, 13, iron[2])
    outline(a, iron[0])


@GROUP.prop("forge", "wall", 2, 2)
def forge(a):
    dark = COLORS["dark"]
    b = bricks(dark, "fo", 2, 2)
    a[8:44, 4:44] = b[8:44, 4:44]
    fill(a, 4, 8, 43, 9, dark[4])
    fill(a, 14, 24, 33, 42, rgb("15101a"))
    fill(a, 16, 36, 31, 41, COLORS["fire"][2])
    fill(a, 18, 34, 29, 38, COLORS["fire"][3])
    fill(a, 21, 36, 26, 39, COLORS["fire"][5])
    fill(a, 16, 0, 31, 8, dark[2])
    fill(a, 16, 0, 31, 1, dark[4])


@GROUP.prop("shelf_books", "wall", 1, 2)
def shelf(a):
    wood = COLORS["wood"]
    fill(a, 1, 2, 22, 45, wood[2])
    fill(a, 1, 2, 22, 4, wood[4])
    border(a, 1, 2, 22, 45, wood[0])
    random = rng("bk", 1)
    for y in (7, 17, 27, 37):
        fill(a, 3, y, 20, y + 7, wood[0])
        x = 3
        while x < 20:
            c = COLORS[random.choice(["red", "blue", "green", "ochre", "purple", "cream"])]
            h = random.randrange(4, 8)
            bw = random.choice((1, 2, 2))
            if random.random() < 0.9:
                fill(a, x, y + 8 - h, min(20, x + bw - 1), y + 7, c[3])
                pixel(a, x, y + 8 - h, c[4])
            x += bw
        fill(a, 2, y + 8, 21, y + 8, wood[4])


@GROUP.prop("table", "wall", 2)
def table(a):
    wood = COLORS["wood"]
    fill(a, 3, 15, 5, 21, wood[1])
    fill(a, 42, 15, 44, 21, wood[1])
    fill(a, 1, 5, 46, 14, wood[4])
    fill(a, 1, 5, 46, 5, wood[5])
    fill(a, 1, 14, 46, 16, wood[2])
    outline(a, wood[0])


@GROUP.prop("table_map", "wall", 2)
def table_map(a):
    table(a)
    fill(a, 9, 6, 38, 13, COLORS["cream"][4])
    line(a, 12, 11, 20, 8, COLORS["terra"][3])
    line(a, 20, 8, 33, 10, COLORS["terra"][3])
    fill(a, 30, 7, 34, 8, COLORS["blue"][3])


@GROUP.prop("stool", "plain")
def stool(a):
    fill(a, 7, 10, 16, 14, COLORS["wood"][4])
    fill(a, 7, 15, 8, 19, COLORS["wood"][2])
    fill(a, 15, 15, 16, 19, COLORS["wood"][2])
    outline(a, COLORS["wood"][0])


@GROUP.prop("bed", "wall", 1, 2)
def bed(a):
    fill(a, 3, 3, 20, 43, COLORS["wood"][2])
    fill(a, 4, 8, 19, 40, COLORS["cream"][4])
    fill(a, 6, 9, 17, 15, COLORS["cream"][5])
    fill(a, 4, 19, 19, 40, COLORS["blue"][3])
    fill(a, 4, 19, 19, 21, COLORS["blue"][4])
    fill(a, 17, 19, 19, 40, COLORS["blue"][2])
    outline(a, COLORS["wood"][0])


@GROUP.prop("cauldron")
def cauldron(a):
    fill(a, 5, 9, 18, 18, COLORS["iron"][1])
    fill(a, 4, 8, 19, 10, COLORS["iron"][3])
    fill(a, 6, 9, 17, 9, COLORS["leaf"][3])
    fill(a, 6, 12, 7, 16, COLORS["iron"][2])
    outline(a, COLORS["iron"][0])


@GROUP.prop("anchor", None)
def anchor(a):
    iron = COLORS["iron"]
    fill(a, 11, 4, 13, 20, iron[3])
    fill(a, 7, 7, 17, 8, iron[4])
    fill(a, 10, 1, 14, 4, iron[3])
    fill(a, 12, 2, 12, 3, rgb("1b1822"))
    for k in range(8):
        pixel(a, 12 - k, 20 - k // 2, iron[3])
        pixel(a, 12 + k, 20 - k // 2, iron[2])
    for k in range(8):
        pixel(a, 12 - k, 21 - k // 2, iron[2])
        pixel(a, 12 + k, 21 - k // 2, iron[1])
    outline(a, iron[0])


@GROUP.prop("net", None)
def net(a):
    for y in range(6, 20):
        for x in range(3, 21):
            if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                pixel(a, x, y, COLORS["thatch"][3])


@GROUP.prop("fish_crate")
def fish_crate(a):
    crate(a, 4, 8, 14)
    for k in range(3):
        fill(a, 6 + k * 4, 9, 8 + k * 4, 10, COLORS["cold"][3 + k % 2])


@GROUP.prop("wreckage")
def wreck(a):
    crate(a, 2, 9, 8, COLORS["ash"])
    random = rng("wr")
    for _ in range(12):
        line(
            a,
            random.randrange(2, 22),
            random.randrange(8, 21),
            random.randrange(2, 22),
            random.randrange(8, 21),
            COLORS[random.choice(["ash", "wood", "cobble"])][random.randrange(1, 4)],
        )


def rubble(r):
    def draw(a):
        random = rng("ru", r)
        for i in range(16):
            x, y = random.randrange(1, 20), random.randrange(9, 20)
            s = random.choice((1, 2, 3))
            fill(a, x, y, x + s + 1, y + s, COLORS[r][3])
            fill(a, x, y, x + s + 1, y, COLORS[r][5])
            fill(a, x, y + s, x + s + 1, y + s, COLORS[r][1])

    return draw


for r in ("cobble", "marble", "dark"):
    GROUP.add_prop(f"rubble_{r}", rubble(r), "mountain")


@GROUP.prop("straw_bale", "fort")
def straw_bale(a):
    fill(a, 3, 7, 20, 19, COLORS["thatch"][3])
    fill(a, 3, 7, 20, 9, COLORS["thatch"][5])
    fill(a, 8, 7, 9, 19, COLORS["wood"][2])
    fill(a, 15, 7, 16, 19, COLORS["wood"][2])
    outline(a, COLORS["thatch"][0])


@GROUP.prop("weapon_rack")
def weapon_rack(a):
    fill(a, 2, 17, 21, 19, COLORS["wood"][3])
    for x in (5, 10, 15, 19):
        fill(a, x, 3, x, 17, COLORS["wood"][4])
        fill(a, x - 1, 2, x + 1, 5, COLORS["iron"][4])
    fill(a, 2, 10, 21, 11, COLORS["wood"][2])


@GROUP.prop("training_dummy", "wall", 1, 2)
def dummy(a):
    fill(a, 11, 8, 13, 43, COLORS["wood"][3])
    fill(a, 3, 18, 20, 20, COLORS["wood"][4])
    fill(a, 7, 15, 16, 31, COLORS["thatch"][3])
    fill(a, 7, 15, 9, 31, COLORS["thatch"][4])
    fill(a, 8, 5, 15, 13, COLORS["thatch"][4])
    fill(a, 7, 22, 16, 23, COLORS["wood"][2])
    outline(a, COLORS["wood"][0])


@GROUP.prop("windmill", "wall", 3, 4)
def windmill(a):
    cream = COLORS["cream"]
    wood = COLORS["wood"]
    for y in range(26, 94):
        hw = 13 + (y - 26) * 0.16
        for x in range(-int(hw), int(hw)):
            pixel(a, int(36 + x), y, cream[5 if x < -hw * 0.6 else 4 if x < hw * 0.1 else 3 if x < hw * 0.6 else 2])
    for y in range(12, 28):
        hw = 2 + (y - 12) * 0.85
        for x in range(-int(hw), int(hw)):
            pixel(a, int(36 + x), y, COLORS["terra"][4 if x < -hw * 0.3 else 3 if x < hw * 0.4 else 1])
    fill(a, 31, 76, 40, 93, wood[2])
    fill(a, 31, 76, 32, 93, wood[3])
    fill(a, 33, 50, 39, 58, COLORS["blue"][1])
    border(a, 32, 49, 40, 59, wood[3])
    for angle in (0.5, 0.5 + math.pi / 2, 0.5 + math.pi, 0.5 + 3 * math.pi / 2):
        for t in np.arange(3, 32, 0.5):
            t = float(t)
            x, y = 36 + math.cos(angle) * t, 34 + math.sin(angle) * t
            pixel(a, int(x), int(y), wood[1])
            pixel(a, int(x) + 1, int(y), wood[3])
            if t > 7:
                for k in np.arange(2, 8, 0.5):
                    pixel(a, int(x - math.sin(angle) * k), int(y + math.cos(angle) * k), cream[5] if (int(t) % 5 and k < 7) else wood[4])
    fill(a, 34, 32, 38, 36, wood[4])
    outline(a, wood[0])


@GROUP.prop("lighthouse", "wall", 2, 5)
def lighthouse(a):
    marble = COLORS["marble"]
    for y in range(26, 116):
        hw = 9 + (y - 26) * 0.07
        for x in range(-int(hw), int(hw)):
            pixel(a, int(24 + x), y, (COLORS["red"] if (y // 18) % 2 else marble)[4 if x < -hw * 0.3 else 3 if x < hw * 0.4 else 2])
    fill(a, 12, 24, 36, 27, COLORS["iron"][2])
    fill(a, 16, 12, 32, 23, COLORS["fire"][4])
    fill(a, 20, 14, 27, 22, COLORS["fire"][5])
    for x in (16, 24, 32):
        fill(a, x, 12, x, 23, COLORS["iron"][1])
    for y in range(10):
        fill(a, 24 - y, 3 + y, 24 + y, 3 + y, COLORS["red"][3 if y % 3 else 2])
    fill(a, 20, 100, 28, 115, COLORS["wood"][2])
    outline(a, COLORS["dark"][0])
