"""What reacts in a battle or marks a place that matters: chests, levers, gates, siege engines, the Nexus."""

import math

import numpy as np

from lib import COLORS, TILE, fill, line, outline, over, pixel, rgb
from registry import Group, frame_name
from textures import border, bricks, new

GROUP = Group("mechanism")


def chest(r, opened=False):
    def draw(a):
        iron = COLORS["iron"]
        fill(a, 3, 10, 20, 19, r[3])
        fill(a, 3, 18, 20, 19, r[1])
        if opened:
            fill(a, 3, 2, 20, 8, r[2])
            fill(a, 3, 2, 20, 2, r[4])
            fill(a, 4, 8, 19, 12, rgb("17131d"))
        else:
            fill(a, 3, 5, 20, 11, r[4])
            fill(a, 4, 4, 19, 4, r[5])
            fill(a, 3, 11, 20, 11, r[0])
            fill(a, 10, 9, 13, 14, COLORS["ochre"][4])
            fill(a, 11, 11, 12, 13, COLORS["ochre"][0])
        for x in (5, 17):
            fill(a, x, 4 if not opened else 2, x + 1, 19, iron[3])
        outline(a, r[0])

    return draw


GROUP.add_prop("chest", chest(COLORS["wood"]))
GROUP.add_prop("chest_open", chest(COLORS["wood"], opened=True))
GROUP.add_prop("chest_ornate", chest(COLORS["blue"]))
GROUP.add_prop("chest_ornate_open", chest(COLORS["blue"], opened=True))


def lever(left):
    def draw(a):
        fill(a, 6, 14, 17, 19, COLORS["stone"][3])
        fill(a, 6, 14, 17, 14, COLORS["stone"][5])
        line(a, 12, 14, 5 if left else 18, 4, COLORS["iron"][4])
        line(a, 13, 14, 6 if left else 19, 4, COLORS["iron"][2])
        fill(a, 4 if left else 17, 2, 6 if left else 19, 4, COLORS["red"][3])
        outline(a, COLORS["dark"][0])

    return draw


GROUP.add_prop("lever_an", lever(True))
GROUP.add_prop("lever_off", lever(False))


def plate(pressed):
    a = new()
    stone = COLORS["stone"]
    fill(a, 3, 3, 20, 20, stone[1])
    fill(a, 4, 4, 19, 18 if not pressed else 19, stone[4 if not pressed else 2])
    if not pressed:
        fill(a, 4, 4, 19, 4, stone[5])
        fill(a, 4, 17, 19, 18, stone[2])
    border(a, 8, 8, 15, 14, stone[2 if not pressed else 1])
    return a


GROUP.tile("pressure_plate", plate(False), "plain")
GROUP.tile("pressure_plate_an", plate(True), "plain")


def portcullis(opened):
    a = new(2, 2)
    dark = COLORS["dark"]
    b = bricks(dark, "ga", 2, 2, 3)
    a[:] = b
    fill(a, 8, 6, 39, 47, rgb("14121a"))
    for x, y in ((8, 6), (9, 6), (8, 7), (39, 6), (38, 6), (39, 7)):
        pixel(a, x, y, dark[3])
    border(a, 6, 4, 41, 47, dark[4])
    yb = 14 if opened else 47
    if opened:
        a[30:48, 8:40] = 0
    for x in range(10, 40, 5):
        fill(a, x, 6, x + 1, yb, COLORS["iron"][3])
        fill(a, x + 1, 6, x + 1, yb, COLORS["iron"][1])
    for y in range(11, yb, 8):
        fill(a, 8, y, 39, y + 1, COLORS["iron"][2])
    return a


GROUP.tile("portcullis_closed", portcullis(False), "wall")
GROUP.tile("portcullis_open", portcullis(True), "plain")


@GROUP.prop("winch")
def winch(a):
    wood = COLORS["wood"]
    fill(a, 3, 8, 5, 20, wood[3])
    fill(a, 18, 8, 20, 20, wood[2])
    fill(a, 6, 9, 17, 16, wood[4])
    for x in range(7, 18, 2):
        fill(a, x, 9, x, 16, COLORS["iron"][3])
    fill(a, 20, 10, 22, 11, COLORS["iron"][4])
    outline(a, wood[0])


@GROUP.prop("chains", None, shaded=False)
def chains(a):
    for x in (6, 16):
        for y in range(0, 20, 3):
            fill(a, x + (y // 3 % 2), y, x + 1 + (y // 3 % 2), y + 1, COLORS["iron"][4 if y % 2 else 2])


@GROUP.prop("ballista", "fort", 2, 2)
def ballista(a):
    wood = COLORS["wood"]
    iron = COLORS["iron"]
    fill(a, 8, 28, 39, 36, wood[3])
    fill(a, 8, 28, 39, 29, wood[5])
    fill(a, 20, 8, 27, 38, wood[4])
    fill(a, 26, 8, 27, 38, wood[2])
    for k in range(18):
        pixel(a, 23 - k, 14 + k // 3, wood[2])
        pixel(a, 23 - k, 15 + k // 3, wood[4])
        pixel(a, 24 + k, 14 + k // 3, wood[2])
        pixel(a, 24 + k, 15 + k // 3, wood[3])
    line(a, 6, 20, 23, 30, COLORS["cream"][3])
    line(a, 41, 20, 24, 30, COLORS["cream"][3])
    fill(a, 23, 2, 24, 30, iron[4])
    fill(a, 22, 2, 25, 5, iron[5])
    fill(a, 8, 36, 13, 43, wood[1])
    fill(a, 34, 36, 39, 43, wood[1])
    outline(a, wood[0])


@GROUP.prop("catapult", "fort", 2, 2)
def catapult(a):
    wood = COLORS["wood"]
    fill(a, 6, 30, 41, 36, wood[3])
    fill(a, 6, 30, 41, 31, wood[5])
    line(a, 14, 30, 36, 8, wood[4])
    line(a, 15, 30, 37, 8, wood[3])
    line(a, 16, 30, 38, 8, wood[1])
    fill(a, 34, 3, 42, 10, wood[2])
    fill(a, 35, 2, 41, 6, COLORS["stone"][3])
    fill(a, 22, 14, 25, 30, wood[4])
    for cx in (12, 35):
        for y in range(28, 46):
            for x in range(48):
                if math.hypot(x - cx, y - 37) <= 7:
                    pixel(a, x, y, wood[1] if math.hypot(x - cx, y - 37) > 5 else wood[3])
    outline(a, wood[0])


@GROUP.prop("fort", "fort")
def fort(a):
    stone = COLORS["stone"]
    b = bricks(stone, "ft", 1, 1, 3)
    a[6:22, 2:22] = b[6:22, 2:22]
    for x in (2, 8, 14, 19):
        fill(a, x, 2, x + 2, 6, stone[4])
        fill(a, x, 2, x + 2, 2, stone[5])
    fill(a, 2, 6, 21, 6, stone[5])
    fill(a, 9, 13, 14, 21, rgb("17131d"))
    fill(a, 10, 12, 13, 12, rgb("17131d"))
    fill(a, 20, 7, 21, 21, stone[1])
    outline(a, stone[0])


def nexus_symbol(frame):
    """The symbol of the Nexus, pulsing."""
    a = new()
    gold = COLORS["gold"]
    c = [2, 3, 4, 3][frame]
    for y in range(TILE):
        for x in range(TILE):
            u, v = x - 11.5, y - 11.5
            distance = math.hypot(u, v)
            angle = math.degrees(math.atan2(v, u)) % 60
            if 9.2 < distance < 10.4:
                pixel(a, x, y, gold[c])
            elif 5.2 < distance < 6.2:
                pixel(a, x, y, gold[c - 1])
            elif 6 < distance < 9.4 and (angle < 7 or angle > 53):
                pixel(a, x, y, gold[c - 1])
            elif distance < 2:
                pixel(a, x, y, gold[min(5, c + 1)])
            elif distance < 9.2 and (x + y) % 4 == 0 and frame % 2:
                pixel(a, x, y, gold[1], 110)
    return a


for f in range(4):
    GROUP.tile(frame_name("nexus_symbol", f), nexus_symbol(f), "fort")


@GROUP.prop("crypt_gate", "plain", 2, 2, shaded=False)
def crypt_gate(a):
    stone = COLORS["stone"]
    a[:] = bricks(stone, "gt", 2, 2, 2)
    fill(a, 12, 10, 35, 47, rgb("0e0c14"))
    border(a, 10, 8, 37, 47, stone[5])
    border(a, 11, 9, 36, 47, stone[3])


def tower(part):
    """The tower of the Dajjal: base, a middle that repeats, broken top."""
    ash = COLORS["ash"]
    a = np.concatenate([bricks(ash, ("tw", i), 1, 3, 2, 12, 8, 0.4) for i in range(5)], 1)
    for x in range(120):
        v = (x - 60) / 60
        k = 1.15 - abs(v + 0.35) * 0.75
        a[:, x, :3] = np.clip(a[:, x, :3] * k, 0, 255)
    for x0 in (0, 28, 86, 112):
        fill(a, x0, 0, x0 + 7, 71, ash[2])
        fill(a, x0, 0, x0 + 1, 71, ash[4])
        fill(a, x0 + 6, 0, x0 + 7, 71, ash[0])
    if part == "bases":
        for y in range(14, 72):
            for x in range(42, 78):
                if y > 34 or math.hypot(x - 59.5, (y - 34) * 0.9) < 18:
                    pixel(a, x, y, rgb("08070d") if abs(x - 59.5) < 14 else ash[1])
        fill(a, 0, 66, 41, 71, ash[3])
        fill(a, 78, 66, 119, 71, ash[3])
        fill(a, 0, 66, 41, 66, ash[5])
        fill(a, 78, 66, 119, 66, ash[5])
    if part == "middle":
        for cx in (18, 60, 101):
            fill(a, cx - 2, 16, cx + 1, 44, COLORS["umbra"][0])
            fill(a, cx - 1, 20, cx, 40, COLORS["umbra"][3])
            fill(a, cx - 1, 26, cx, 34, COLORS["umbra"][4])
    if part == "above":
        for i, x in enumerate(range(0, 120, 10)):
            h = int(26 + 14 * math.sin(i * 2.1))
            a[:h, x : x + 10] = 0
            fill(a, x, h, x + 9, h + 1, ash[4])
    return a


for p in ("above", "middle", "bases"):
    GROUP.tile(f"dajjal_tower_{p}", tower(p), "wall")


def crystal(r):
    def draw(a):
        for cx, h, hw in ((6, 9, 2), (17, 11, 2), (12, 17, 3)):
            b = np.zeros_like(a)
            for y in range(h):
                half = min(hw, int((y + 1) * 0.7))
                for x in range(-half, half + 1):
                    pixel(b, cx + x, 20 - h + y, r[5 if x == -half and y > 1 else 4 if x < 0 else 3 if x == 0 else 1])
            outline(b, r[0])
            over(a, b)
        fill(a, 3, 20, 20, 21, r[1])

    return draw


GROUP.add_prop("crystal_umbra", crystal(COLORS["umbra"]))
GROUP.add_prop("crystal_ice", crystal(COLORS["cold"]))
GROUP.add_prop("crystal_amber", crystal(COLORS["ochre"]))
