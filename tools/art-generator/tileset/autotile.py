"""Shapes that join their neighbours: which of the eight neighbours belong to the same surface, as a mask m of bits."""

import math

import numpy as np
from lib import TILE

N, NE, E, SE, S, SW, W, NW = 1, 2, 4, 8, 16, 32, 64, 128
NEIGHBOURS = ((N, 0, -1), (NE, 1, -1), (E, 1, 0), (SE, 1, 1), (S, 0, 1), (SW, -1, 1), (W, -1, 0), (NW, -1, -1))
# How far an edge bulges, pixel by pixel; it repeats after one tile.
WOBBLE = [0, 0.3, 0.9, 1.2, 0.8, 0.2, -0.3, -0.6, -0.2, 0.5, 1.1, 1.3, 0.7, 0, -0.5, -0.9, -0.6, 0, 0.6, 0.9, 0.5, 0.1, -0.2, -0.1]


def canon(m):
    """The mask without corners that make no difference, since a side beside them is missing."""
    if not (m & N and m & E):
        m &= ~NE
    if not (m & S and m & E):
        m &= ~SE
    if not (m & S and m & W):
        m &= ~SW
    if not (m & N and m & W):
        m &= ~NW
    return m


BLOB = sorted({canon(m) for m in range(256)})  # the 47 masks that remain


def mask_of(x, y, cells):
    """The mask of a cell within a set of cells."""
    return sum(bit for bit, dx, dy in NEIGHBOURS if (x + dx, y + dy) in cells)


def measure(m, radius, rough):
    distances = np.full((TILE, TILE), 99.0)
    for y in range(TILE):
        for x in range(TILE):
            left, top, right, bottom = x + 0.5, y + 0.5, TILE - x - 0.5, TILE - y - 0.5
            v = 99.0
            nx, ny = WOBBLE[x] * rough, WOBBLE[(y + 5) % TILE] * rough
            if not m & N:
                v = min(v, top - nx)
            if not m & S:
                v = min(v, bottom - nx)
            if not m & W:
                v = min(v, left - ny)
            if not m & E:
                v = min(v, right - ny)
            corners = ((N, W, NW, left, top), (N, E, NE, right, top), (S, W, SW, left, bottom), (S, E, SE, right, bottom))
            for side1, side2, corner, dx, dy in corners:
                if not m & side1 and not m & side2:  # rounded outer corner
                    if dx < radius and dy < radius:
                        v = min(v, radius - math.hypot(radius - dx, radius - dy) - (nx + ny) * 0.3)
                elif m & side1 and m & side2 and not m & corner:  # inner corner
                    v = min(v, math.hypot(dx, dy))
            distances[y, x] = v
    return distances


MEASURED = {}


def edge_distance(m, radius=8, rough=1.0):
    """How far each pixel lies inside the shape. radius rounds the corners, rough makes the edges uneven."""
    key = (m, radius, rough)
    if key not in MEASURED:
        MEASURED[key] = measure(m, radius, rough)
    return MEASURED[key]


def depth(shape, m, down):
    """Rows inside the shape up to its upper edge (down=False) or lower edge (True)."""
    rows = np.full((TILE, TILE), 99, int)
    for x in range(TILE):
        run = 99
        order = range(TILE) if not down else range(TILE - 1, -1, -1)
        first = True
        for y in order:
            if first and shape[y, x]:
                run = 99 if (m & (S if down else N)) else 0
            first = False
            if not shape[y, x]:
                run = -1
                continue
            if run == -1:
                run = 0
            rows[y, x] = run
            run = min(99, run + 1)
    return rows
