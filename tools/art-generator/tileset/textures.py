"""Textures and the tools to paint them. The letters are those of lib.py, and key is what seeds the random numbers.
A texture is one tile and repeats without a seam.
"""

import math

import numpy as np

from lib import TILE, fill, pixel, rng


def new(w=1, h=1):
    """An empty picture of w times h tiles."""
    return np.zeros((h * TILE, w * TILE, 4), np.uint8)


def wrap_pixel(a, x, y, c):
    """A pixel that comes back in on the other side, for textures without a seam."""
    a[y % a.shape[0], x % a.shape[1]] = (*c, 255)


def border(a, x0, y0, x1, y1, c):
    """Rectangle of one pixel's width."""
    fill(a, x0, y0, x1, y0, c)
    fill(a, x0, y1, x1, y1, c)
    fill(a, x0, y0, x0, y1, c)
    fill(a, x1, y0, x1, y1, c)


def ground(r, key, base=2, strokes=16, tuft=False, contrast=1):
    """Loose ground: strokes on a plain colour. base: its place in the ramp, tuft: with blades of grass."""
    a = new()
    random = rng("g", key)
    a[..., :3] = r[base]
    a[..., 3] = 255
    for i in range(strokes):
        x, y = random.randrange(TILE), random.randrange(TILE)
        c = r[base + (contrast if random.random() < 0.5 else -contrast)]
        for k in range(random.choice((2, 3, 3, 4))):
            wrap_pixel(a, x + k, y, c)
        if random.random() < 0.6:
            for k in range(random.choice((1, 2))):
                wrap_pixel(a, x + 1 + k, y + 1, c)
    if tuft:
        for i in range(random.choice((2, 3, 4))):
            x, y = random.randrange(2, TILE - 3), random.randrange(4, TILE - 2)
            pixel(a, x, y, r[base - 1])
            pixel(a, x + 1, y, r[base - 2])
            pixel(a, x + 2, y, r[base - 1])
            pixel(a, x, y - 1, r[base + 1])
            pixel(a, x + 2, y - 1, r[base + 2])
            pixel(a, x + 1, y - 2, r[base + 2])
            pixel(a, x + 1, y - 1, r[base + 1])
    return a


def cobbles(r, key, base=3):
    """Irregular cobblestones."""
    random = rng("c", key)
    a = new()
    a[..., :3] = r[base - 1]
    a[..., 3] = 255
    rows = [(0, 6), (6, 6), (12, 6), (18, 6)]
    for i, (y, h) in enumerate(rows):
        x = (i % 2) * 4
        widths = random.choice([(8, 8, 8), (7, 9, 8), (9, 8, 7), (8, 7, 9)])
        for w in widths:
            tone = random.choice((0, 0, 0, 0, 0, 0, 1, -1, -1))
            c = r[min(5, max(1, base + (tone > 0)))]
            if tone < 0:
                c = tuple((np.array(r[base]) * 0.6 + np.array(r[base - 1]) * 0.4).astype(int))
            for yy in range(y, y + h - 1):
                for xx in range(x, x + w - 1):
                    corner = (xx in (x, x + w - 2)) and (yy in (y, y + h - 2))
                    if not corner:
                        wrap_pixel(a, xx, yy, c)
            for xx in range(x + 1, x + w - 3):
                if random.random() < 0.45:
                    wrap_pixel(a, xx, y, r[min(5, base + 1)])
            x += w
    return a


def slabs(r, key, base=3, size=12, joint=None):
    """Square slabs. joint: colour of the joints."""
    random = rng("s", key)
    a = new()
    a[..., 3] = 255
    for sy in range(0, TILE, size):
        for sx in range(0, TILE, size):
            c = np.array(r[base])
            if random.random() < 0.3:
                c = (c * 0.7 + np.array(r[base - 1]) * 0.3).astype(int)
            a[sy : sy + size, sx : sx + size, :3] = c
            a[sy, sx : sx + size, :3] = r[min(5, base + 1)]
            a[sy : sy + size, sx, :3] = r[min(5, base + 1)]
            a[sy + size - 1, sx : sx + size, :3] = joint or r[base - 1]
            a[sy : sy + size, sx + size - 1, :3] = joint or r[base - 1]
            if random.random() < 0.35:
                x, y = sx + random.randrange(2, size - 4), sy + random.randrange(2, size - 3)
                for k in range(3):
                    pixel(a, x + k, y + (k > 1), r[base - 1])
    return a


def planks(r, key, base=3, vertical=False):
    """Boards six pixels wide."""
    random = rng("p", key)
    a = new()
    a[..., 3] = 255
    for i in range(0, TILE, 6):
        c = r[base] if random.random() < 0.7 else tuple((np.array(r[base]) * 0.6 + np.array(r[base - 1]) * 0.4).astype(int))
        a[i : i + 6, :, :3] = c
        a[i, :, :3] = r[base + 1]
        a[i + 6 - 1, :, :3] = r[base - 2]
        x = random.randrange(TILE)
        a[i : i + 6 - 1, x, :3] = r[base - 2]
        pixel(a, (x + 2) % TILE, i + 2, r[base - 1])
        pixel(a, (x - 2) % TILE, i + 2, r[base - 1])
        for k in range(2):
            x = random.randrange(TILE)
            for q in range(random.choice((3, 5, 6))):
                random.randrange(2)  # unused, but the numbers after it depend on it
                wrap_pixel(a, x + q, i + 2 + k, r[base - 1])
    return np.transpose(a, (1, 0, 2)).copy() if vertical else a


def bricks(r, key, w=1, h=1, base=2, bw=8, bh=6, rough=0.3):
    """Bricks of bw times bh pixels with their joints, on w times h tiles. rough: share of bricks in another tone."""
    random = rng("b", key)
    a = new(w, h)
    a[..., 3] = 255
    a[..., :3] = r[base - 1]
    width = w * TILE
    for i, y in enumerate(range(0, h * TILE, bh)):
        for x in range(-(i % 2) * (bw // 2), width, bw):
            c = np.array(r[base])
            tone = random.random()
            if tone < rough:
                c = (c * 0.65 + np.array(r[base - 1]) * 0.35).astype(int)
            elif tone > 1 - rough * 0.6:
                c = (c * 0.55 + np.array(r[base + 1]) * 0.45).astype(int)
            for xx in range(x, x + bw - 1):
                for yy in range(y, min(h * TILE, y + bh - 1)):
                    a[yy, xx % width, :3] = c
                a[y, xx % width, :3] = r[base + 1]
    return a


def foliage(a, blobs, r, key, leaf=0.22):
    """Masses of foliage: spheres (x, y, radius) lit from the upper left, in hard steps."""
    random = rng("f", key)
    h, w = a.shape[:2]
    heights = np.full((h, w), -1e9)
    light = np.zeros((h, w))
    for cx, cy, radius in blobs:
        for y in range(max(0, int(cy - radius) - 1), min(h, int(cy + radius) + 2)):
            for x in range(max(0, int(cx - radius) - 1), min(w, int(cx + radius) + 2)):
                dx, dy = (x - cx) / radius, (y - cy) / radius
                square = dx * dx + dy * dy
                if square <= 1.0 - (0.12 if (x * 7 + y * 5) % 3 == 0 else 0):
                    nz = math.sqrt(max(0, 1 - square))
                    height = nz * radius + cy * 0.8
                    if height > heights[y, x]:
                        heights[y, x] = height
                        light[y, x] = -dx * 0.5 - dy * 0.72 + nz * 0.45
    noise = np.array([[random.random() for _ in range(w // 2 + 1)] for _ in range(h // 2 + 1)])
    for y in range(h):
        for x in range(w):
            if heights[y, x] > -1e8:
                v = (
                    light[y, x]
                    + (noise[y // 2, (x + (y // 2 % 2)) // 2 if (x + (y // 2 % 2)) // 2 < noise.shape[1] else -1] - 0.5) * 2 * leaf
                )
                i = 0 if v < -0.35 else 1 if v < 0.02 else 2 if v < 0.42 else 3 if v < 0.78 else 4
                pixel(a, x, y, r[i])
    covered = heights > -1e8
    for y in range(h):
        for x in range(w):
            if covered[y, x] and (
                (y + 1 < h and not covered[y + 1, x]) or (x > 0 and not covered[y, x - 1]) or (x + 1 < w and not covered[y, x + 1])
            ):
                pixel(a, x, y, r[0])
    return a
