"""What the game shows on top of the map: areas, the cursor, the path."""

from lib import COLORS, TILE, fill, line, outline, pixel
from registry import Group, frame_name
from textures import border, new

GROUP = Group("ui")


def area(c, alpha=105):
    a = new()
    a[...] = (*c[3], alpha)
    for k in range(TILE):
        a[0, k] = a[k, 0] = (*c[5], 190)
        a[23, k] = a[k, 23] = (*c[1], 150)
    return a


for name, c in (("movement", "blue"), ("attack", "red"), ("healing", "green"), ("danger", "purple"), ("lineup", "ochre")):
    GROUP.tile(f"ui_{name}", area(COLORS[c]))


def cursor(inset):
    """Four corners, inset by a pixel in the second frame."""
    a = new()
    cream, wood = COLORS["cream"], COLORS["wood"]
    for cx, cy, sx, sy in ((0, 0, 1, 1), (23, 0, -1, 1), (0, 23, 1, -1), (23, 23, -1, -1)):
        for k in range(7):
            for i in range(2):
                pixel(a, cx + sx * (k + inset), cy + sy * (i + inset), cream[5 if i == 0 else 3])
                pixel(a, cx + sx * (i + inset), cy + sy * (k + inset), cream[5 if i == 0 else 3])
        for k in range(2, 8):
            pixel(a, cx + sx * (k + inset), cy + sy * (2 + inset), wood[0])
            pixel(a, cx + sx * (2 + inset), cy + sy * (k + inset), wood[0])
    return a


for frame in range(2):
    GROUP.tile(frame_name("ui_cursor", frame), cursor(frame))


@GROUP.prop("ui_target", None, shaded=False)
def target(a):
    border(a, 1, 1, 22, 22, COLORS["ochre"][3])
    border(a, 2, 2, 21, 21, COLORS["ochre"][1])
    fill(a, 8, 5, 8, 19, COLORS["wood"][3])
    fill(a, 9, 5, 17, 11, COLORS["red"][3])
    fill(a, 9, 5, 17, 6, COLORS["red"][4])


@GROUP.prop("ui_escape", None, shaded=False)
def escape(a):
    blue = COLORS["blue"]
    border(a, 1, 1, 22, 22, blue[4])
    for y in (5, 10):
        line(a, 12, y, 6, y + 5, blue[5])
        line(a, 12, y, 18, y + 5, blue[5])


def arrow(shape):
    """Piece of the path preview: a line, a bend, or the tip towards a side."""
    a = new()
    ochre = COLORS["ochre"]
    lines = {
        "h": [(0, 9, 23, 14)],
        "v": [(9, 0, 14, 23)],
        "ne": [(9, 0, 14, 14), (9, 9, 23, 14)],
        "nw": [(9, 0, 14, 14), (0, 9, 14, 14)],
        "se": [(9, 9, 14, 23), (9, 9, 23, 14)],
        "sw": [(9, 9, 14, 23), (0, 9, 14, 14)],
    }
    if shape in lines:
        for b in lines[shape]:
            fill(a, *b, ochre[4])
    else:
        body = {"n": (9, 10, 14, 23), "s": (9, 0, 14, 13), "w": (10, 9, 23, 14), "e": (0, 9, 13, 14)}[shape]
        fill(a, *body, ochre[4])
        for k in range(10):
            if shape == "n":
                fill(a, 11 - k, 1 + k, 12 + k, 1 + k, ochre[4])
            if shape == "s":
                fill(a, 11 - k, 22 - k, 12 + k, 22 - k, ochre[4])
            if shape == "w":
                fill(a, 1 + k, 11 - k, 1 + k, 12 + k, ochre[4])
            if shape == "e":
                fill(a, 22 - k, 11 - k, 22 - k, 12 + k, ochre[4])
    outline(a, ochre[0])
    return a


for d in ("h", "v", "ne", "nw", "se", "sw", "n", "s", "w", "e"):
    GROUP.tile(f"ui_arrow_{d}", arrow(d))
