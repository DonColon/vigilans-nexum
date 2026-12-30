"""Weapons in the hand, on foot and in the saddle."""

import math

import numpy as np

from colors import OUTLINE
from lib import COLORS, fill, outline, over, pixel


def draw_weapon(a, kind, hx, hy, view):
    """Weapon in a hand at hx, hy, seen from the front (d) or back (u)."""
    silver = COLORS["silver"]
    wood = COLORS["wood"]
    if kind in ("sword", "blade"):
        length = 9 if kind == "sword" else 11
        for i in range(length):
            pixel(a, hx - 1 - i // 2, hy + 1 - i if view == "u" else hy - i, silver[5])
            pixel(a, hx - i // 2, hy - i, silver[3])
        fill(a, hx - 1, hy, hx + 1, hy, COLORS["ochre"][3])
        pixel(a, hx, hy + 1, wood[3])
        pixel(a, hx, hy + 2, wood[2])
    if kind == "greatsword":
        for i in range(12):
            fill(a, hx - 1 - i // 2, hy - i, hx + 1 - i // 2, hy - i, silver[3])
            pixel(a, hx - 1 - i // 2, hy - i, silver[5])
            pixel(a, hx + 1 - i // 2, hy - i, silver[1])
        fill(a, hx - 2, hy, hx + 2, hy, COLORS["iron"][3])
        fill(a, hx, hy + 1, hx, hy + 3, wood[3])
    if kind == "lance":
        fill(a, hx, hy - 14, hx, hy + 7, wood[4])
        fill(a, hx + 1, hy - 12, hx + 1, hy + 7, wood[2])
        for i in range(5):
            fill(a, hx - (1 if 0 < i < 4 else 0), hy - 19 + i, hx + (1 if 0 < i < 4 else 0), hy - 19 + i, silver[5])
            pixel(a, hx + 1, hy - 19 + i, silver[3])
    if kind == "axe":
        fill(a, hx, hy - 10, hx, hy + 4, wood[4])
        fill(a, hx + 1, hy - 10, hx + 1, hy + 4, wood[2])
        fill(a, hx - 4, hy - 10, hx - 1, hy - 6, silver[4])
        fill(a, hx - 5, hy - 11, hx - 5, hy - 5, silver[5])
        fill(a, hx - 1, hy - 10, hx - 1, hy - 6, silver[2])
    if kind == "bow":
        for i in range(-8, 9):
            x = hx - 3 + round((i * i) / 20)
            pixel(a, x, hy + i, wood[4])
            pixel(a, x + 1, hy + i, wood[2])
        fill(a, hx + 1, hy - 7, hx + 1, hy + 7, COLORS["cream"][4])
    if kind == "knife":  # short and slanted outwards, to stand out from the forearm and the sword
        side = 1 if view == "u" else -1
        iron = COLORS["iron"]
        leather = COLORS["leather"]
        for i in range(5):  # bright spine, bellied edge, point
            x, y = hx + side * (3 + i), hy - 1 - (i * 2) // 3
            pixel(a, x, y, silver[5])
            if i < 4:
                pixel(a, x, y + 1, silver[4 if i < 3 else 3])
            if 0 < i < 3:
                pixel(a, x, y + 2, silver[2])
        fill(a, hx + side * 2, hy - 3, hx + side * 2, hy + 2, iron[1])
        pixel(a, hx + side * 2, hy - 2, iron[3])
        pixel(a, hx - side, hy + 1, leather[4])
        pixel(a, hx - side * 2, hy + 2, leather[3])
        pixel(a, hx - side * 2, hy + 1, leather[4])
    if kind == "knife_r":  # steeper in the saddle, clear of the horse's neck
        iron = COLORS["iron"]
        for i in range(7):
            x = hx - 1 - i // 2
            pixel(a, x, hy - 3 - i, silver[5])
            if i < 6:
                pixel(a, x + 1, hy - 3 - i, silver[3])
        fill(a, hx - 2, hy - 2, hx + 2, hy - 2, iron[4])
        pixel(a, hx, hy + 2, COLORS["leather"][3])
    if kind == "staff":
        fill(a, hx, hy - 12, hx, hy + 7, wood[4])
        fill(a, hx + 1, hy - 11, hx + 1, hy + 7, wood[2])
        fill(a, hx - 2, hy - 15, hx + 3, hy - 15, COLORS["ochre"][4])
        fill(a, hx - 2, hy - 14, hx - 2, hy - 12, COLORS["ochre"][3])
        fill(a, hx + 3, hy - 14, hx + 3, hy - 12, COLORS["ochre"][2])
        fill(a, hx, hy - 14, hx + 1, hy - 13, COLORS["cold"][5])
    if kind == "battle_staff":
        fill(a, hx, hy - 12, hx, hy + 8, wood[5])
        fill(a, hx + 1, hy - 12, hx + 1, hy + 8, wood[2])
        fill(a, hx, hy - 12, hx + 1, hy - 11, silver[4])
        fill(a, hx, hy + 7, hx + 1, hy + 8, silver[3])
    if kind.startswith("tome"):
        c = COLORS[kind.split(":")[1]]
        fill(a, hx - 3, hy - 3, hx + 1, hy + 2, c[3])
        fill(a, hx - 3, hy - 3, hx - 3, hy + 2, c[1])
        fill(a, hx - 2, hy + 2, hx + 1, hy + 2, COLORS["cream"][5])
        pixel(a, hx - 1, hy - 1, c[5])
        pixel(a, hx, hy, c[5])
    if kind == "gauntlet":
        fill(a, hx - 1, hy - 1, hx + 1, hy + 1, COLORS["iron"][3])
        pixel(a, hx - 1, hy - 1, COLORS["iron"][5])
        fill(a, hx - 1, hy - 3, hx + 1, hy - 3, silver[4])


def saddle_weapon(a, kind, hx, hy):
    """Weapon in the hand of a rider seen diagonally."""
    silver = COLORS["silver"]
    wood = COLORS["wood"]
    b = np.zeros_like(a)
    if kind in ("sword", "blade", "greatsword"):
        for i in range(2, 14):
            x, y = hx - i * 0.12, hy - i
            pixel(b, int(x), int(y), silver[5])
            pixel(b, int(x) + 1, int(y), silver[3])
        fill(b, hx - 3, hy - 1, hx + 1, hy - 1, COLORS["ochre"][4])
        pixel(b, hx + 1, hy + 1, wood[3])
    elif kind == "axe":
        for i in range(-4, 13):
            pixel(b, int(hx - i * 0.8), int(hy - i * 0.7), wood[4])
            pixel(b, int(hx - i * 0.8), int(hy - i * 0.7) + 1, wood[2])
        X, Y = int(hx - 10 * 0.8), int(hy - 10 * 0.7)
        for y in range(-5, 7):
            width = 5 - abs(y - 1) // 2
            for x in range(width):
                pixel(b, X - 3 - x + abs(y - 1) // 4, Y + y, silver[5 if x >= width - 1 else 4 if y < 0 else 3 if y < 3 else 2])
        fill(b, X - 2, Y - 1, X, Y + 2, COLORS["iron"][2])
    outline(b, OUTLINE)
    over(a, b)


def saddle_lance(a, look, cx, sy, nod):
    """Lance of a rider, drawn last: the shaft lies over the neck of the mount."""
    if look["weapon"] != "lance":
        return
    ty = sy - 10 + nod
    hx, hy = cx - 7, ty + 8
    b = np.zeros_like(a)
    wood = COLORS["wood"]
    silver = COLORS["silver"]
    for i in range(-15, 13):
        x, y = hx - i * 0.72, hy - i * 0.9
        pixel(b, int(x), int(y), wood[5 if i % 5 else 3])
        pixel(b, int(x) + 1, int(y), wood[2])
    X, Y = int(hx - 13 * 0.72), int(hy - 13 * 0.9)
    for i, (p, q) in enumerate(((0, 1), (-1, 1), (-1, 2), (-1, 2), (0, 2))):
        for j in range(p, q + 1):
            pixel(b, X - 3 + i + j, Y - 4 + i, silver[5 if j <= 0 else 4 if j == 1 else 2])
    outline(b, OUTLINE)
    over(a, b)
    hand = COLORS[look["arm"] or look["skin"]]
    fill(a, hx - 1, hy - 1, hx + 1, hy + 1, hand[4])
    pixel(a, hx + 1, hy + 1, hand[2])


def hand_weapon(b, kind, view, x, y):
    """Like draw_weapon, with the weapons only the layers have."""
    silver = COLORS["silver"]
    wood = COLORS["wood"]
    iron = COLORS["iron"]
    side = 1 if view == "u" else -1
    if kind == "chain":
        for i in range(8):
            X = x + side * int(round(2.6 * math.sin(i * 0.7)))
            fill(b, X, y - 1 + i, X + (i % 2), y - 1 + i, silver[4 if i % 2 else 2])
        X = x + side * 2
        fill(b, X - 1, y + 6, X + 2, y + 9, iron[3])
        fill(b, X - 1, y + 6, X, y + 6, iron[5])
        fill(b, X + 2, y + 8, X + 2, y + 9, iron[1])
    elif kind == "artillery":
        length = 14
        for i in range(length):
            X, Y = x + 4 - i if view != "u" else x - 4 + i, y + 3 - i // 2
            fill(b, X, Y - 1, X, Y + 1, iron[4])
            pixel(b, X, Y, iron[3])
            pixel(b, X, Y + 1, iron[1])
            if i < 6:
                pixel(b, X, Y + 1, wood[3])
                pixel(b, X, Y + 2, wood[1])
        X = x + 4 - length if view != "u" else x - 4 + length
        Y = y + 3 - length // 2
        fill(b, X - 1, Y - 2, X + 1, Y + 2, COLORS["ochre"][3])
        fill(b, X - 1, Y - 2, X + 1, Y - 2, COLORS["ochre"][5])
        fill(b, X, Y - 1, X, Y + 1, OUTLINE)
    else:
        draw_weapon(b, kind, x, y, view if view == "u" else "d")
