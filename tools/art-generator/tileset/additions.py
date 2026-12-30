"""Added later: Thysia, jetties, ships, objects of one tile. They come last in the atlas, so that older indices stay valid."""

import numpy as np

from autotile import E, N, NE, NW, S, SE, SW, W, canon, mask_of
from lib import COLORS, TILE, fill, outline, over, pixel, ramp, rgb, rng, shadow
from registry import AUTOTILES, Group, TILES, register_autotile
from ships import hull_side
from textures import border, foliage, new, planks

ADDITIONS = ["thysia_ground", "auto_jetty", "auto_jetty_lengthwise", "auto_ship", "jetty_parts", "ship_tips", "single_tile"]
THYSIA = Group("thysia_ground")
JETTY_PARTS = Group("jetty_parts")
SHIP_TIPS = Group("ship_tips")
SINGLE_TILE = Group("single_tile")

COLORS["sandstone"] = ramp("6f4f45 93705a b48f6d c9a67f d9bb94 e8d1ad")


def sandstone_floor(key):
    """Irregular sandstone slabs, calm enough for units to stand out."""
    sandstone = COLORS["sandstone"]
    a = new()
    a[..., :3] = sandstone[2]
    a[..., 3] = 255
    random = rng("ts", key)
    first = random.choice((14, 10))
    layout = [(0, 0, first, 9), (first, 0, 24 - first, 9), (0, 9, 8, 8), (8, 9, 9, 8), (17, 9, 7, 8), (0, 17, 13, 7), (13, 17, 11, 7)]
    for x, y, w, h in layout:
        tone = random.random()
        c = (
            sandstone[3]
            if tone < 0.72
            else (
                tuple((np.array(sandstone[3]) * 0.6 + np.array(sandstone[4]) * 0.4).astype(int))
                if tone < 0.88
                else tuple((np.array(sandstone[3]) * 0.65 + np.array(sandstone[2]) * 0.35).astype(int))
            )
        )
        fill(a, x, y, x + w - 2, y + h - 2, c)
        fill(a, x, y, x + w - 3, y, sandstone[4])
        pixel(a, x, y, sandstone[3])
        pixel(a, x + w - 2, y + h - 2, sandstone[2])
        if random.random() < 0.3:
            fill(a, x + 2, y + 3, x + 4, y + 3, sandstone[2])
    return a


for i in range(6):
    THYSIA.tile(f"thysia_floor{i}", sandstone_floor(i), "plain")


def patterned_trim():
    """A band of blue diamonds on marble across the sandstone."""
    a = sandstone_floor("b")
    fill(a, 0, 7, 23, 16, COLORS["marble"][4])
    fill(a, 0, 7, 23, 7, COLORS["sandstone"][1])
    fill(a, 0, 16, 23, 16, COLORS["sandstone"][1])
    for x in range(24):
        for y in range(9, 15):
            if abs((x % 8) - 3.5) + abs(y - 11.5) < 3.6:
                pixel(a, x, y, COLORS["blue"][3 if y < 12 else 2])
    return a


THYSIA.tile("thysia_trim_h", patterned_trim(), "plain")
THYSIA.tile("thysia_trim_v", np.transpose(patterned_trim(), (1, 0, 2)).copy(), "plain")


def jetty(lengthwise):
    """Jetty: corners and branches run through."""
    plank = COLORS["plank"]
    texture = planks(plank, ("st", lengthwise), 3, lengthwise)

    def fn(m, frame):
        a = new()
        s = not m & S
        bot = 15 if s else 23
        for y in range(TILE):
            for x in range(TILE):
                if y <= bot:
                    a[y, x] = texture[y, x]
        if s:
            fill(a, 0, 12, 23, 14, plank[4])
            fill(a, 0, 12, 23, 12, plank[5])
            fill(a, 0, 15, 23, 15, plank[1])
            fill(a, 0, 16, 23, 18, plank[2])
            fill(a, 0, 18, 23, 18, plank[0])
            for y in range(19, 24):
                for x in range(TILE):
                    a[y, x] = (18, 30, 50, 110 if y < 22 else 60)
            for x0 in (3, 17):
                fill(a, x0, 16, x0 + 3, 22, plank[2])
                fill(a, x0, 16, x0, 22, plank[4])
                fill(a, x0 + 3, 16, x0 + 3, 22, plank[0])
                fill(a, x0 - 1, 23, x0 + 4, 23, COLORS["sea"][4])
        end = 14 if s else 23
        if not m & W:
            fill(a, 0, 0, 2, end, plank[4])
            fill(a, 0, 0, 0, end, plank[5])
            fill(a, 3, 0, 3, end - (2 if s else 0), plank[1])
        if not m & E:
            fill(a, 21, 0, 23, end, plank[4])
            fill(a, 21, 0, 21, end, plank[5])
            fill(a, 20, 0, 20, end - (2 if s else 0), plank[1])
            fill(a, 23, 0, 23, end, plank[2])
        if not m & N:
            fill(a, 0, 0, 23, 2, plank[4])
            fill(a, 0, 0, 23, 0, plank[5])
            fill(a, 0, 3, 23, 3, plank[1])
        # inner corners: the edge beams run around the corner
        for side1, side2, corner, x0, y0 in ((N, W, NW, 0, 0), (N, E, NE, 21, 0), (S, W, SW, 0, 21), (S, E, SE, 21, 21)):
            if m & side1 and m & side2 and not m & corner:
                if corner in (NW, NE):
                    fill(a, x0, 0, x0 + 2, 2, plank[4])
                    fill(a, x0, 0, x0 + 2, 0, plank[5])
                else:
                    fill(a, x0, 21, x0 + 2, 23, plank[4])
        # posts on the outer corners
        for side1, side2, x0, y0 in ((N, W, 0, 0), (N, E, 19, 0), (S, W, 0, 10), (S, E, 19, 10)):
            if not m & side1 and not m & side2:
                fill(a, x0, y0, x0 + 4, y0 + 5, plank[2])
                fill(a, x0, y0, x0 + 4, y0 + 2, plank[5])
                fill(a, x0 + 4, y0 + 3, x0 + 4, y0 + 5, plank[0])
                fill(a, x0 + 1, y0 + 1, x0 + 3, y0 + 1, plank[3])
                fill(a, x0, y0 + 5, x0 + 4, y0 + 5, plank[0])
        return a

    return fn


register_autotile("jetty", jetty(False), "plain")
register_autotile("jetty_lengthwise", jetty(True), "plain")


def ship_deck(m, frame):
    """Deck of any size with a railing around it."""
    plank = COLORS["plank"]
    a = planks(plank, "sd", 3)
    if not m & N:
        fill(a, 0, 0, 23, 2, plank[5])
        fill(a, 0, 3, 23, 5, plank[2])
        fill(a, 0, 6, 23, 6, plank[0])
        for x in (3, 11, 19):
            fill(a, x, 3, x + 1, 5, plank[4])
    if not m & W:
        fill(a, 0, 0, 3, 23, plank[4])
        fill(a, 0, 0, 0, 23, plank[5])
        fill(a, 4, 7 if not m & N else 0, 4, 23, plank[0])
    if not m & E:
        fill(a, 20, 0, 23, 23, plank[4])
        fill(a, 20, 0, 20, 23, plank[5])
        fill(a, 23, 0, 23, 23, plank[2])
        fill(a, 19, 7 if not m & N else 0, 19, 23, plank[1])
    if not m & S:
        fill(a, 0, 20, 23, 22, plank[4])
        fill(a, 0, 20, 23, 20, plank[5])
        fill(a, 4 if not m & W else 0, 19, 19 if not m & E else 23, 19, plank[1])
        fill(a, 0, 23, 23, 23, plank[2])
    for side1, side2, corner, x0, y0 in ((N, W, NW, 0, 0), (N, E, NE, 18, 0), (S, W, SW, 0, 17), (S, E, SE, 18, 17)):
        if m & side1 and m & side2 and not m & corner:
            fill(a, x0, y0, x0 + 5, y0 + 6, plank[3])
            fill(a, x0, y0, x0 + 5, y0 + 3, plank[5])
            fill(a, x0 + 1, y0 + 1, x0 + 4, y0 + 2, plank[4])
            fill(a, x0, y0 + 6, x0 + 5, y0 + 6, plank[0])
    for side1, side2, x0, y0 in ((N, W, 0, 0), (N, E, 18, 0), (S, W, 0, 17), (S, E, 18, 17)):
        if not m & side1 and not m & side2:
            fill(a, x0, y0, x0 + 5, y0 + 6, plank[3])
            fill(a, x0, y0, x0 + 5, y0 + 3, plank[5])
            fill(a, x0 + 1, y0 + 1, x0 + 4, y0 + 2, plank[4])
            fill(a, x0, y0 + 6, x0 + 5, y0 + 6, plank[0])
    return a


register_autotile("ship", ship_deck, "plain")


def side(edge, porthole=False):
    """The side of the hull below a deck; edge l and r where the ship ends."""
    a = hull_side()
    plank = COLORS["plank"]
    if porthole:
        fill(a, 8, 7, 15, 12, rgb("17131d"))
        border(a, 7, 6, 16, 13, plank[4])
        fill(a, 7, 13, 16, 13, plank[1])
    if edge == "l":
        fill(a, 0, 0, 3, 20, plank[4])
        fill(a, 0, 0, 0, 20, plank[5])
        fill(a, 4, 0, 4, 20, plank[0])
    if edge == "r":
        fill(a, 20, 0, 23, 20, plank[2])
        fill(a, 20, 0, 20, 20, plank[4])
        fill(a, 23, 0, 23, 20, plank[0])
    return a


JETTY_PARTS.tile("hull_side_l", side("l"), "water")
JETTY_PARTS.tile("hull_side_m", side("m"), "water")
JETTY_PARTS.tile("hull_side_porthole", side("m", True), "water")
JETTY_PARTS.tile("hull_side_r", side("r"), "water")


def threshold(direction):
    """Threshold from the jetty onto solid ground."""
    a = new()
    plank = COLORS["plank"]
    fill(a, 0, 0, 23, 3, plank[4])
    fill(a, 0, 0, 23, 0, plank[5])
    fill(a, 0, 4, 23, 4, plank[1])
    for x in (2, 10, 18):
        fill(a, x, 1, x + 1, 2, COLORS["iron"][2])
    for x in range(TILE):
        a[5, x] = (24, 20, 40, 70)
    return np.rot90(a, {"n": 0, "w": 1, "s": 2, "e": 3}[direction]).copy()


for d in "nwse":
    JETTY_PARTS.tile(f"jetty_threshold_{d}", threshold(d), "plain")


def boarding_plank(part, lengthwise=False):
    """Boarding plank: narrow, its ends rest on the deck."""
    a = new()
    plank = COLORS["plank"]
    y0, y1 = (8, 23) if part == "start" else (0, 15) if part == "end" else (0, 23)
    for y in range(y0, y1 + 1):
        for x in range(19, 22):
            a[y, x] = (18, 22, 40, 95)
    for i, x0 in enumerate((4, 9, 14)):
        fill(a, x0, y0, x0 + 4, y1, plank[4 if i == 0 else 3])
        fill(a, x0, y0, x0, y1, plank[5])
        fill(a, x0 + 4, y0, x0 + 4, y1, plank[1])
    for y in range(3, 24, 8):
        if y0 <= y and y + 2 <= y1:
            fill(a, 3, y, 19, y + 1, plank[2])
            fill(a, 3, y, 19, y, plank[5])
            fill(a, 3, y + 2, 19, y + 2, plank[0])
    if part == "start":
        fill(a, 4, 8, 18, 8, plank[5])
        fill(a, 4, 7, 18, 7, plank[0])
    if part == "end":
        fill(a, 4, 15, 18, 15, plank[1])
        fill(a, 4, 16, 18, 16, (24, 20, 40), 130)
    return np.transpose(a, (1, 0, 2)).copy() if lengthwise else a


for p in ("start", "middle", "end"):
    JETTY_PARTS.tile(f"plank_v_{p}", boarding_plank(p), "plain")
    JETTY_PARTS.tile(f"plank_h_{p}", boarding_plank(p, lengthwise=True), "plain")


STEPS = {3: (1, 3), 4: (2, 2, 4), 5: (1, 3, 5)}  # deck height per column, from the tip to the hull


def ship_tip(left, rows):
    """Bow or stern, tapers cell by cell; assembled from the autotile `ship` and the hull side -> picture, terrain per cell."""
    heights = STEPS[rows]
    width = len(heights)
    a = new(width, rows + 1)
    deck = set()
    terrain = [["water"] * width for _ in range(rows + 1)]
    for i, height in enumerate(heights):
        x = i if left else width - 1 - i
        top = (rows - height) // 2
        deck |= {(x, y) for y in range(top, top + height)}
    hull = {(width if left else -1, y) for y in range(rows)}
    for x, y in deck:
        m = canon(mask_of(x, y, deck | hull))
        over(a, TILES[AUTOTILES["ship"][m]]["img"], x * TILE, y * TILE)
        terrain[y][x] = "plain"
        if (x, y + 1) not in deck:
            outer = (x - 1 if left else x + 1, y) not in deck
            edge = "m" if not outer else "l" if left else "r"
            over(a, TILES[f"hull_side_{edge}"]["img"], x * TILE, (y + 1) * TILE)
    return a, terrain


for rows in STEPS:
    for direction in ("left", "right"):
        a, cells = ship_tip(direction == "left", rows)
        SHIP_TIPS.tile(f"ship_tip_{direction}_{rows}", a, "water")
        TILES[f"ship_tip_{direction}_{rows}"]["cells"] = cells
        if rows == 4:  # the older name of the same piece
            TILES[f"prow_{direction}"].update(img=a, cells=cells)


# Objects of one tile, for battle maps where every cell has to say on its own whether it can be entered.


def small_tree(key):
    a = new()
    random = rng("small_tree", key)
    wood = COLORS["wood"]
    shadow(a, 12, 21, 8, 2)
    fill(a, 10, 15, 13, 21, wood[2])
    fill(a, 10, 15, 10, 21, wood[3])
    fill(a, 13, 15, 13, 21, wood[1])
    blobs = [(12, 8, 7.5), (7, 10, 5), (17, 10, 5), (9.5, 5.5, 5), (14.5, 5.5, 5), (12, 13, 5)]
    foliage(
        a, [(x + random.uniform(-0.8, 0.8), y + random.uniform(-0.6, 0.6), z) for x, y, z in blobs], COLORS["leaf"], ("small_tree", key)
    )
    return a


for i in range(3):
    SINGLE_TILE.tile(f"tree_small{i}", small_tree(i), "tree")


def small_well():
    a = new()
    stone = COLORS["stone"]
    shadow(a, 12, 20, 11, 3)
    for y in range(3, 22):
        for x in range(1, 23):
            top = ((x - 11.5) / 10.5) ** 2 + ((y - 9) / 6) ** 2
            side = ((x - 11.5) / 10.5) ** 2 + ((y - 15) / 6) ** 2
            if top <= 1:
                pixel(a, x, y, stone[4 if y < 9 else 3] if top > 0.55 else COLORS["water"][1 if y < 8 else 2])
            elif y >= 9 and side <= 1:
                pixel(a, x, y, stone[1] if y % 4 == 0 or (x + (y // 4) * 3) % 6 == 0 else stone[3 if x < 12 else 2])
    outline(a, stone[0])
    return a


SINGLE_TILE.tile("well_small", small_well(), "water")
