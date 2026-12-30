"""Shapes the figures and mounts are built from."""

import math

import numpy as np

from lib import around, fill, line, over, pixel, rgb


def bar(a, x0, y0, x1, y1, r, base=3):
    """Area lit on the left, shaded on the right."""
    for x in range(x0, x1 + 1):
        c = base + 1 if x == x0 and x1 - x0 > 1 else base - 1 if x >= x1 - (1 if x1 - x0 > 4 else 0) else base
        fill(a, x, y0, x, y1, r[max(0, min(5, c))])


def far_side(r):
    """The ramp of a part on the far side, shaded violet."""
    return [tuple(int(c * 0.55 + p * 0.45) for c, p in zip(color, rgb("3a3052"))) for color in r]


def lay(a, b, edge):
    """Lays part b on top of a; where it covers something, a line in its own colour separates them."""
    a[around(b[..., 3] > 0) & (a[..., 3] > 200)] = (*edge, 255)
    over(a, b)


def tube(a, points, r, hi=5):
    """Soft body shape: circles (x, y, radius) along a line, lit from the upper left in hard steps, up to colour hi."""
    h, w = a.shape[:2]
    height = np.full((h, w), -9.0)
    light = np.zeros((h, w))
    circles = []
    for (x0, y0, r0), (x1, y1, r1) in zip(points, points[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2))
        for i in range(n + 1):
            t = i / n
            circles.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t))
    for cx, cy, radius in circles:
        for y in range(max(0, int(cy - radius)), min(h, int(cy + radius) + 2)):
            for x in range(max(0, int(cx - radius)), min(w, int(cx + radius) + 2)):
                dx, dy = (x - cx) / (radius + 0.01), (y - cy) / (radius + 0.01)
                distance = dx * dx + dy * dy
                if distance <= 1:
                    z = math.sqrt(1 - distance)
                    if z * radius > height[y, x]:
                        height[y, x] = z * radius
                        light[y, x] = -dx * 0.45 - dy * 0.65 + z * 0.35
    b = np.zeros_like(a)
    for y in range(h):
        for x in range(w):
            if height[y, x] > -9:
                v = light[y, x]
                c = 1 if v < -0.3 else 2 if v < 0.08 else 3 if v < 0.62 else 4 if v < 0.86 else 5
                pixel(b, x, y, r[min(hi, c)])
    lay(a, b, r[0])


def polygon(a, points, color, edge):
    """Polygon; color(x, y) gives the colour of a pixel."""
    b = np.zeros_like(a)
    h, w = a.shape[:2]
    for y in range(h):
        for x in range(w):
            inside = False
            for (x0, y0), (x1, y1) in zip(points, points[-1:] + points[:-1]):
                if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                    inside = not inside
            if inside:
                pixel(b, x, y, color(x, y))
    lay(a, b, edge)


def blanket(a, points, r, trim):
    """Saddle blanket with a trim along its lower edge."""
    b = np.zeros_like(a)
    x0 = min(x for x, _ in points)
    x1 = max(x for x, _ in points)
    polygon(b, points, lambda x, y: r[4 if x < x0 + (x1 - x0) * 0.3 else 3 if x < x0 + (x1 - x0) * 0.72 else 2], r[0])
    covered = b[..., 3] > 0
    for x in range(48):
        rows = np.where(covered[:, x])[0]
        if len(rows):
            pixel(b, x, rows[-1], trim[4 if x < (x0 + x1) / 2 else 2])
    lay(a, b, r[0])


def blade_wing(a, root, tip, width, r):
    """Blade-shaped wing: bright leading edge, flight feathers along the trailing edge."""
    rx, ry = root
    tx, ty = tip
    length = math.hypot(tx - rx, ty - ry)
    ux, uy = (tx - rx) / length, (ty - ry) / length
    nx, ny = -uy, ux
    if ny < 0:
        nx, ny = -nx, -ny
    b = np.zeros_like(a)
    for y in range(48):
        for x in range(48):
            t = ((x - rx) * ux + (y - ry) * uy) / length  # along the wing, 0 root to 1 tip
            n = (x - rx) * nx + (y - ry) * ny + 3.2 * math.sin(max(0, min(1, t)) * math.pi)  # across it
            if not -0.04 <= t <= 1:
                continue
            k = (t * 5) % 1  # within one feather
            reach = width * (1 - max(0, t) ** 2.2) * (0.62 + 0.38 * math.sin(min(1, t * 1.5 + 0.25) * math.pi / 2))
            reach += 1.2 - (1.6 * k if t > 0.2 else 0)
            if 0 <= n <= reach:
                c = 5 if n < 1.3 else 4 if n < reach * 0.45 else 3 if n < reach * 0.75 else 2
                if n > reach * 0.42 and k < 0.17 and t > 0.15:
                    c = 1
                pixel(b, x, y, r[c])
    lay(a, b, r[0])


def feather_wing(a, root, tip, width, r):
    """Full, short feathered wing: bright leading edge, two layers, stepped flight feathers."""
    rx, ry = root
    tx, ty = tip
    length = math.hypot(tx - rx, ty - ry)
    ux, uy = (tx - rx) / length, (ty - ry) / length
    nx, ny = -uy, ux
    steep = abs(uy) > abs(ux) * 1.6
    if (steep and nx * (1 if tx > rx else -1) < 0) or (not steep and ny < 0):
        nx, ny = -nx, -ny
    b = np.zeros_like(a)
    for y in range(48):
        for x in range(48):
            t = ((x - rx) * ux + (y - ry) * uy) / length  # along the wing, 0 root to 1 tip
            n = (x - rx) * nx + (y - ry) * ny + 1.6 * math.sin(max(0, min(1, t)) * math.pi)  # across it
            if not -0.06 <= t <= 1.02:
                continue
            k = (t * 4) % 1  # within one feather
            reach = width * (0.55 + 0.45 * min(1, max(0, t) * 2.4)) * (1 - max(0, t - 0.45) ** 1.5 * 1.75)
            reach += 0.6 - (1.7 * k if t > 0.25 else 0)
            if 0 <= n <= reach:
                c = 5 if n < 1.4 else 4 if n < reach * 0.5 else 3 if n < reach * 0.8 else 2
                if n > reach * 0.5 and k < 0.2 and t > 0.2:
                    c = 1
                pixel(b, x, y, r[c])
    lay(a, b, r[0])


def dragon_wing(a, root, wrist, tip, ends, bone, membrane):
    """Dragon wing: bones in front, bright membrane with a notched edge."""
    points = [root, wrist, tip]
    previous = tip
    for end in ends:
        x, y = (previous[0] + end[0]) / 2, (previous[1] + end[1]) / 2
        points += [(x + (wrist[0] - x) * 0.22, y + (wrist[1] - y) * 0.22), end]
        previous = end
    length = max(8, math.hypot(tip[0] - root[0], tip[1] - root[1]))

    def shade(x, y):
        distance = math.hypot(x - wrist[0], y - wrist[1])
        return membrane[4 if distance < length * 0.34 else 3 if distance < length * 0.66 else 2]

    polygon(a, points, shade, bone[0])
    for x, y in ends[:-1]:
        line(a, int(wrist[0]), int(wrist[1]), int(x), int(y), bone[2])
    tube(a, [(*root, 1.5), (*wrist, 1.3), (*tip, 0.7)], bone, hi=4)
