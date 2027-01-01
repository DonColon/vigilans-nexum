"""Fences, walls and hedges, bridges and stairs."""

import numpy as np

from lib import COLORS, TILE, fill, pixel
from registry import Group, register_line
from textures import foliage, new, planks, slabs

GROUP = Group("ways")


def fence(m):
    """Wooden fence with a post in the middle."""
    a = new()
    wood = COLORS["wood"]

    def post(x, y):
        fill(a, x, y - 8, x + 2, y + 2, wood[3])
        fill(a, x + 2, y - 8, x + 2, y + 2, wood[1])
        fill(a, x, y - 9, x + 2, y - 9, wood[5])

    if m & 8:
        for y in (7, 12):
            fill(a, 0, y, 11, y + 1, wood[4])
            fill(a, 0, y + 2, 11, y + 2, wood[1])
    if m & 2:
        for y in (7, 12):
            fill(a, 12, y, 23, y + 1, wood[4])
            fill(a, 12, y + 2, 23, y + 2, wood[1])
    if m & 1:
        fill(a, 11, 0, 12, 12, wood[4])
        fill(a, 13, 0, 13, 12, wood[1])
    if m & 4:
        fill(a, 11, 12, 12, 23, wood[4])
        fill(a, 13, 12, 13, 23, wood[1])
    post(11, 14)
    if m & 4:
        post(11, 23)
    return a


def low_wall(r):
    """Wall of stone, waist-high."""

    def fn(m):
        a = new()

        body = []
        if m & 8:
            body.append((0, 8, 14, 12))
        if m & 2:
            body.append((9, 8, 23, 12))
        if m & 1:
            body.append((8, 0, 15, 12))
        if m & 4:
            body.append((8, 8, 15, 23))
        body.append((8, 8, 15, 12))
        shape = np.zeros((TILE, TILE), bool)
        for x0, y0, x1, y1 in body:
            shape[y0 : y1 + 1, x0 : x1 + 1] = 1
        for y in range(TILE):
            for x in range(TILE):
                if shape[y, x]:
                    pixel(a, x, y, r[4] if (x + y * 3) % 8 else r[3])
        for x in range(TILE):
            ys = [y for y in range(TILE) if shape[y, x]]
            if ys and ys[-1] < TILE - 1:
                b = ys[-1]
                for k in range(1, 9):
                    if b + k < TILE:
                        pixel(a, x, b + k, r[1] if k == 8 or k % 4 == 0 or (x + (k // 4) * 3) % 6 == 0 else r[2])
            for y in ys:
                if y > 0 and not shape[y - 1, x]:
                    pixel(a, x, y, r[5])
                if y + 1 < TILE and not shape[y + 1, x]:
                    pixel(a, x, y, r[5])
                if x > 0 and not shape[y, x - 1]:
                    pixel(a, x, y, r[5])
                if x + 1 < TILE and not shape[y, x + 1]:
                    pixel(a, x, y, r[2])
        return a

    return fn


def palisade(m):
    """Pointed stakes."""
    a = new()
    wood = COLORS["wood"]

    def stake(x, y, h):
        for k in range(h):
            for d in range(4):
                pixel(a, x + d, y - k, wood[[3, 4, 2, 1][d]])
        pixel(a, x + 1, y - h, wood[5])
        pixel(a, x + 2, y - h, wood[3])

    if m & 1:
        for y in (9, 14):
            stake(10, y, 10)
    if m & 8:
        for x in (0, 4, 8):
            stake(x, 20, 15 + (x // 4 % 2))
    if m & 2 or m == 0:
        for x in (12, 16, 20):
            stake(x, 20, 16 - (x // 4 % 2))
    stake(10, 20, 16)
    if m & 4:
        stake(10, 23, 17)
    if m & 10:
        fill(a, 0 if m & 8 else 10, 12, 23 if m & 2 else 13, 12, wood[0])
        fill(a, 0 if m & 8 else 10, 11, 23 if m & 2 else 13, 11, wood[4])
    return a


def hedge(m):
    """Trimmed hedge."""
    a = new()
    blobs = [(12, 13, 6.5)]
    if m & 1:
        blobs += [(12, 6, 6.2), (12, 0, 6.2)]
    if m & 4:
        blobs += [(12, 19, 6.2), (12, 24, 6.2)]
    if m & 8:
        blobs += [(5, 13, 6.2), (0, 13, 6.2)]
    if m & 2:
        blobs += [(18, 13, 6.2), (24, 13, 6.2)]
    return foliage(a, blobs, COLORS["green"], ("h", m), 0.3)


register_line("fence", fence, "wall")
register_line("stonewall", low_wall(COLORS["stone"]), "wall")
register_line("ruin_wall", low_wall(COLORS["cobble"]), "wall")
register_line("palisade", palisade, "wall")
register_line("hedge", hedge, "wall")


def bridge(r, stone, horiz, part):
    """Deck of a bridge; part: a and c the sides with a railing, b between them, s a bridge one cell wide."""
    a = planks(r, ("br", int(horiz)), 3, vertical=horiz) if not stone else slabs(r, ("bs", int(horiz)), 3, 12)
    if horiz:
        if part in ("a", "s"):
            fill(a, 0, 0, 23, 3, r[4])
            fill(a, 0, 0, 23, 0, r[5])
            fill(a, 0, 3, 23, 3, r[1])
        if part in ("c", "s"):
            fill(a, 0, 17, 23, 19, r[4])
            fill(a, 0, 17, 23, 17, r[5])
            fill(a, 0, 20, 23, 23, r[1])
            for x in range(3, 24, 8):
                fill(a, x, 15, x + 2, 22, r[3])
                fill(a, x, 15, x + 2, 15, r[5])
    else:
        if part in ("a", "s"):
            fill(a, 0, 0, 3, 23, r[4])
            fill(a, 0, 0, 0, 23, r[5])
            fill(a, 3, 0, 3, 23, r[1])
        if part in ("c", "s"):
            fill(a, 20, 0, 23, 23, r[3])
            fill(a, 20, 0, 20, 23, r[5])
            fill(a, 23, 0, 23, 23, r[1])
    return a


for name, r, stone in (("wood", COLORS["plank"], False), ("stone", COLORS["stone"], True), ("marble", COLORS["marble"], True)):
    for horiz in (True, False):
        for part in "abcs":
            GROUP.tile(f'bridge_{name}_{"h" if horiz else "v"}_{part}', bridge(r, stone, horiz, part), "plain")


def stairs(r, sideways=False):
    """Steps that lead up to the north, or to the side."""
    a = new()
    a[..., 3] = 255
    for i in range(6):
        y = i * 4
        a[y : y + 4, :, :3] = r[3]
        a[y, :, :3] = r[5]
        a[y + 3, :, :3] = r[1]
        a[y + 2, :, :3] = r[2]
    a[:, 0:2, :3] = r[2]
    a[:, 22:, :3] = r[1]
    return np.transpose(a, (1, 0, 2)).copy() if sideways else a


for name in ("stone", "marble", "cold", "wood", "glow", "ash"):
    GROUP.tile(f"stairs_{name}", stairs(COLORS[name]), "plain")
    GROUP.tile(f"stairs_{name}_side", stairs(COLORS[name], sideways=True), "plain")
