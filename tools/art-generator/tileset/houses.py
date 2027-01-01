"""Houses, one set of parts per place. A house is put together from them on the map, see Map.house()."""

import math

import numpy as np

from lib import COLORS, TILE, fill, line, pixel, ramp, rgb, rng, shadow
from registry import Group
from textures import border, bricks, new, planks, slabs

COLORS["limewash"] = ramp("6f7d9c a3adc2 d3d8e0 eceef0 f8f8f5 ffffff")  # limewashed white, cool shadows
COLORS["sandtrim"] = ramp("6a4f48 8f7160 b39478 cdb193 dfc9ad eedfc8")


def masonry(kind, r, key, w=1, h=1):
    """Bare wall of a kind of masonry, on w times h tiles."""
    random = rng("wb", key)
    if kind in ("plaster", "timber"):
        a = new(w, h)
        a[..., :3] = r[3]
        a[..., 3] = 255
        for i in range(10 * w * h):
            x, y = random.randrange(w * TILE), random.randrange(h * TILE)
            c = r[4 if i % 3 else 2]
            for k in range(random.choice((2, 3, 5))):
                pixel(a, min(w * TILE - 1, x + k), y, c)
        return a
    if kind == "brick":
        return bricks(r, key, w, h, 3 if r is not COLORS["dark"] else 2, 8, 6)
    if kind == "block":
        return bricks(r, key, w, h, 3, 12, 8, 0.25)
    if kind == "wood":
        a = np.concatenate([planks(COLORS["plank"], (key, i), 2, True) for i in range(w)], 1)
        return np.concatenate([a] * h, 0)
    if kind == "rock":
        return bricks(r, key, w, h, 3, 24, 12, 0.2)


# Per place: ramps of roof, wall, trim, shop shutters and the base of the walls, kinds of roof, wall and window, colours of the flag.
STYLES = {
    "bellum": dict(
        roof="terra",
        wall="plaster",
        trim="cobble",
        shutter="green",
        roof_kind="tile",
        wall_kind="plaster",
        window="arch",
        flag=("terra", "ochre"),
        base="cobble",
    ),
    "bellumalt": dict(
        roof="terra",
        wall="cream",
        trim="wood",
        shutter="wood",
        roof_kind="tile",
        wall_kind="timber",
        window="sq",
        flag=("ochre", "red"),
        base="stone",
    ),
    "adolla": dict(
        roof="slate",
        wall="stone",
        trim="wood",
        shutter="blue",
        roof_kind="slate",
        wall_kind="block",
        window="sq",
        flag=("blue", "ochre"),
        base="stone",
    ),
    "village": dict(
        roof="thatch",
        wall="plank",
        trim="wood",
        shutter="wood",
        roof_kind="thatch",
        wall_kind="wood",
        window="sq",
        flag=("green", "cream"),
        base="wood",
    ),
    "thysia": dict(
        roof="limewash",
        wall="limewash",
        trim="sandtrim",
        shutter="blue",
        roof_kind="flat",
        wall_kind="plaster",
        window="sq",
        flag=("blue", "cream"),
        base="sandtrim",
    ),
    "vaestrall": dict(
        roof="black",
        wall="cold",
        trim="black",
        shutter="black",
        roof_kind="slate",
        wall_kind="block",
        window="tall",
        flag=("black", "ochre"),
        base="cold",
    ),
    "fortress": dict(
        roof="dark",
        wall="dark",
        trim="dark",
        shutter="iron",
        roof_kind="slate",
        wall_kind="brick",
        window="slit",
        flag=("stone", "black"),
        base="dark",
    ),
    "alvorath": dict(
        roof="cream",
        wall="cream",
        trim="glow",
        shutter="glow",
        roof_kind="flat",
        wall_kind="rock",
        window="tall",
        flag=("cream", "ochre"),
        base="cream",
    ),
    "ruin": dict(
        roof="ash",
        wall="ash",
        trim="wood",
        shutter="ash",
        roof_kind="tile",
        wall_kind="brick",
        window="broken",
        flag=("ash", "red"),
        base="ash",
    ),
}


def roof_texture(kind, r, row):
    """Covering of a sloping roof."""
    a = new()
    a[..., 3] = 255
    for y in range(TILE):
        for x in range(TILE):
            if kind == "tile":
                u = x % 4
                k = y % 6
                c = [4, 3, 3, 1][u]
                if k == 5:
                    c = max(0, c - 2)
                elif k == 0:
                    c = min(5, c + (1 if u < 2 else 0))
                if (x // 4 * 5 + y // 6 * 3 + row) % 11 == 0:
                    c = max(1, c - 1)
            elif kind == "slate":
                k = y % 5
                shift = (y // 5 % 2) * 3
                u = (x + shift) % 6
                c = 3
                if k == 4 or u == 5:
                    c = 1
                elif k == 0:
                    c = 4
                elif ((x + shift) // 6 * 7 + y // 5 * 3 + row) % 5 == 0:
                    c = 2
            elif kind == "thatch":
                c = 3 if (x * 5 + y // 5 * 3) % 7 < 4 else 2
                if (x * 3 + y) % 11 == 0:
                    c = 4
                if y % 8 == 7:
                    c = 1 if x % 3 else 2
                if y % 8 == 0:
                    c = 4
            a[y, x, :3] = r[c]
    return a


def flat_roof(r, row, col):
    """Flat roof with a parapet."""
    a = slabs(r, ("fr", row, col), 4 if r is not COLORS["limewash"] else 2, 12)
    if row == 0:
        fill(a, 0, 0, 23, 5, r[5])
        fill(a, 0, 5, 23, 6, r[1])
        fill(a, 0, 7, 23, 8, r[3])
    if row == 2:
        fill(a, 0, 17, 23, 20, r[5])
        fill(a, 0, 16, 23, 16, r[2])
        fill(a, 0, 21, 23, 23, r[1])
        fill(a, 0, 21, 23, 21, r[2])
    if col == 0:
        fill(a, 0, 0, 3, 20 if row == 2 else 23, r[5])
        fill(a, 4, 6 if row == 0 else 0, 5, 16 if row == 2 else 23, r[2])
    if col == 2:
        fill(a, 20, 0, 23, 20 if row == 2 else 23, r[5])
        fill(a, 19, 6 if row == 0 else 0, 19, 16 if row == 2 else 23, r[2])
        fill(a, 23, 0, 23, 23, r[2])
    return a


def window(a, cx, y, style, lit=False, shutters=True):
    """Window with its frame, y its upper edge."""
    r = COLORS[style["trim"]]
    walls = COLORS[style["wall"]]
    hw = 4
    glass = COLORS["fire"][4] if lit else COLORS["blue"][1]
    shine = COLORS["fire"][3] if lit else COLORS["blue"][3]
    kind = style["window"]
    if kind == "slit":
        fill(a, cx - 1, y, cx, y + 10, rgb("15151e"))
        fill(a, cx + 1, y, cx + 1, y + 10, COLORS["stone"][3])
        return
    if kind == "broken":
        fill(a, cx - 5, y, cx + 4, y + 11, rgb("0f0f16"))
        for d in (0, 3, 7):
            pixel(a, cx - 5 + d, y + 11 - d % 3, COLORS["wood"][2])
        line(a, cx - 5, y + 3, cx + 4, y + 9, COLORS["wood"][1])
        return
    h = 12 if kind != "tall" else 15
    fill(a, cx - hw - 1, y - 1, cx + hw, y + h, r[4] if style["trim"] != "black" else COLORS["ochre"][3])
    fill(a, cx - hw, y, cx + hw - 1, y + h - 1, glass)
    fill(a, cx - hw, y, cx - hw + 2, y + 3, shine)
    fill(a, cx + 1, y + 5, cx + 2, y + 7, shine)
    fill(a, cx - 1, y, cx - 1, y + h - 1, r[1])
    fill(a, cx - hw, y + h // 2, cx + hw - 1, y + h // 2, r[1])
    fill(a, cx - hw, y, cx + hw - 1, y, r[1])
    if kind in ("arch", "tall"):
        pixel(a, cx - hw - 1, y - 1, walls[3])
        pixel(a, cx + hw, y - 1, walls[3])
        fill(a, cx - hw + 1, y - 2, cx + hw - 2, y - 2, r[4])
        pixel(a, cx - hw, y, r[4])
        pixel(a, cx + hw - 1, y, r[4])
    fill(a, cx - hw - 2, y + h, cx + hw + 1, y + h, r[5])
    fill(a, cx - hw - 1, y + h + 1, cx + hw, y + h + 1, walls[1])
    if shutters and kind != "tall":
        c = COLORS[style["shutter"]]
        for x0 in (cx - hw - 5, cx + hw + 1):
            fill(a, x0, y, x0 + 3, y + h - 1, c[3])
            fill(a, x0, y, x0, y + h - 1, c[4])
            fill(a, x0 + 3, y, x0 + 3, y + h - 1, c[1])
            for yy in range(y + 2, y + h - 1, 3):
                fill(a, x0 + 1, yy, x0 + 2, yy, c[1])


def roof(name, style, row, col):
    """row 0 ridge, 2 eaves; col 0 and 2 the gables."""
    r = COLORS[style["roof"]]
    if style["roof_kind"] == "flat":
        return flat_roof(r, row, col)
    a = roof_texture(style["roof_kind"], r, row)
    if row == 0:
        fill(a, 0, 0, 23, 3, r[4])
        fill(a, 0, 0, 23, 0, r[5])
        fill(a, 0, 4, 23, 4, r[0])
        for x in range(0, 24, 6):
            fill(a, x, 1, x, 3, r[2])
    if row == 2:
        fill(a, 0, 20, 23, 21, r[1])
        fill(a, 0, 22, 23, 23, r[0])
        if style["roof_kind"] == "tile":
            for x in range(0, 24, 4):
                fill(a, x, 19, x + 2, 21, r[3])
                pixel(a, x + 1, 20, r[1])
        if name == "vaestrall":
            fill(a, 0, 19, 23, 20, COLORS["ochre"][3])
            fill(a, 0, 21, 23, 21, COLORS["ochre"][1])
    if col == 0:
        fill(a, 0, 0, 1, 23, r[5])
        fill(a, 2, 0, 2, 23, r[1])
    if col == 2:
        fill(a, 22, 0, 23, 23, r[1])
        fill(a, 21, 0, 21, 23, r[4])
    return a


def chimney(style):
    walls, trim = COLORS[style["wall"]], COLORS[style["trim"]]
    a = new()
    fill(a, 8, 3, 16, 15, walls[3])
    fill(a, 14, 3, 16, 15, walls[1])
    fill(a, 7, 1, 17, 4, trim[4])
    fill(a, 7, 4, 17, 4, trim[1])
    fill(a, 9, 1, 15, 2, rgb("1b1822"))
    for y in (7, 11):
        fill(a, 8, y, 16, y, walls[2])
    shadow(a, 17, 15, 5, 3, 70)
    return a


def dormer(style):
    r = COLORS[style["roof"]]
    a = new()
    for y in range(10):
        hw = y + 2
        fill(a, 12 - hw, 2 + y, 11 + hw, 2 + y, r[4] if y < 2 else r[3])
        pixel(a, 12 - hw, 2 + y, r[5])
        pixel(a, 11 + hw, 2 + y, r[1])
    fill(a, 5, 11, 18, 20, COLORS[style["wall"]][4])
    fill(a, 9, 11, 14, 18, COLORS["blue"][1])
    fill(a, 9, 11, 10, 13, COLORS["blue"][3])
    border(a, 8, 10, 15, 19, COLORS[style["trim"]][2])
    fill(a, 5, 20, 18, 21, r[0])
    return a


def wall(name, style, storey, col=1):
    """storey: upper or lower; col 0 and 2 the corners."""
    walls, trim = COLORS[style["wall"]], COLORS[style["trim"]]
    upper = storey == "upper"
    timber = style["wall_kind"] == "timber"
    wood = COLORS["wood"]
    a = masonry(style["wall_kind"], walls, (name, "o" if upper else "u"))
    if upper:
        fill(a, 0, 0, 23, 2, walls[0])
        fill(a, 0, 3, 23, 4, walls[1])
        fill(a, 0, 22, 23, 22, trim[5] if name != "vaestrall" else COLORS["ochre"][3])
        fill(a, 0, 23, 23, 23, trim[1])
    else:
        base = COLORS[style["base"]]
        fill(a, 0, 0, 23, 0, walls[1])
        if style["wall_kind"] != "wood":
            a[17:] = bricks(base, (name, "so"), 1, 1, 2, 12, 4)[17:]
            fill(a, 0, 17, 23, 17, base[4])
        fill(a, 0, 23, 23, 23, base[0])
    top = 3 if upper else 0
    if timber:
        fill(a, 0, top, 23, top + 2, wood[2])
        fill(a, 0, top, 23, top, wood[3])
        if upper:
            line(a, 0, 21, 10, 6, wood[2])
            line(a, 1, 21, 11, 6, wood[1])
            fill(a, 11, 5, 12, 21, wood[2])
            fill(a, 13, 5, 13, 21, wood[1])
    if col != 1:  # corner stones
        c = wood if timber else trim
        for y in range(top, 24, 4):
            w = 3 if (y // 4) % 2 else 4
            x = 0 if col == 0 else 23 - w
            fill(a, x, y, x + w, y + 3, c[3])
            fill(a, x, y, x + w, y, c[4])
            fill(a, x, y + 3, x + w, y + 3, c[1])
        if col == 2:
            fill(a, 23, top, 23, 23, walls[1])
    return a


def window_wall(name, style):
    """The upper wall behind a window, without its diagonal beams."""
    if style["wall_kind"] != "timber":
        return wall(name, style, "upper")
    walls = COLORS[style["wall"]]
    a = masonry("plaster", walls, (name, "tw"))
    fill(a, 0, 0, 23, 2, walls[0])
    fill(a, 0, 3, 23, 5, COLORS["wood"][2])
    fill(a, 0, 22, 23, 23, COLORS["wood"][2])
    return a


def upper_window(name, style, lit=False):
    a = window_wall(name, style)
    window(a, 12, 7, style, lit)
    return a


def flower_window(name, style):
    a = upper_window(name, style)
    green = COLORS["green"]
    fill(a, 5, 19, 18, 21, COLORS["wood"][3])
    random = rng("fb", name)
    for x in range(5, 19):
        pixel(a, x, 18, green[3])
        pixel(a, x, 17, [green[4], COLORS["red"][4], rgb("f0e2d0"), green[2]][random.randrange(4)])
    return a


def lower_window(name, style):
    a = wall(name, style, "lower")
    window(a, 12, 3, style, shutters=style["wall_kind"] != "wood")
    return a


def door(a, name, style, cx=12, w=5):
    trim = COLORS[style["trim"]]
    fill(a, cx - w - 2, 3, cx + w + 1, 23, trim[4])
    fill(a, cx - w - 2, 3, cx - w - 2, 23, trim[5])
    fill(a, cx + w + 1, 3, cx + w + 1, 23, trim[2])
    r = COLORS[{"vaestrall": "black", "thysia": "blue"}.get(name, "wood")]
    fill(a, cx - w, 5, cx + w - 1, 23, r[2])
    for x in range(cx - w, cx + w, 3):
        fill(a, x, 5, x, 23, r[3])
        fill(a, x + 2, 5, x + 2, 23, r[1])
    fill(a, cx - w, 9, cx + w - 1, 9, COLORS["iron"][1])
    fill(a, cx - w, 18, cx + w - 1, 18, COLORS["iron"][1])
    pixel(a, cx + w - 3, 14, COLORS["ochre"][4])
    pixel(a, cx + w - 3, 15, COLORS["ochre"][2])
    for x, y in ((cx - w, 5), (cx - w + 1, 5), (cx - w, 6), (cx + w - 1, 5), (cx + w - 2, 5), (cx + w - 1, 6)):
        pixel(a, x, y, trim[4])
    return a


def arcade(name, style):
    trim = COLORS[style["trim"]]
    a = wall(name, style, "lower")
    for y in range(3, 24):
        for x in range(3, 21):
            if y >= 11 or math.hypot(x - 11.5, y - 11.5) < 8.6:
                pixel(a, x, y, rgb("231d2b") if y < 20 else rgb("342b38"))
    for x in range(1, 23):
        for y in range(1, 12):
            if 8.6 <= math.hypot(x - 11.5, y - 11.5) < 10.4:
                pixel(a, x, y, trim[4] if (int(math.degrees(math.atan2(y - 11.5, x - 11.5))) // 20) % 2 else trim[3])
    for x in (0, 21):
        fill(a, x, 11, x + 2, 23, trim[4])
        fill(a, x + 2, 11, x + 2, 23, trim[2])
        fill(a, x, 11, x + 2, 12, trim[5])
        fill(a, x, 13, x + 2, 13, trim[1])
        fill(a, x, 21, x + 2, 23, trim[3])
    return a


def double_gate(name, style):
    a = np.concatenate([wall(name, style, "lower")] * 2, 1)
    door(a, name, style, cx=24, w=10)
    fill(a, 23, 5, 24, 23, rgb("1b1822"))
    return a


CREST = (
    (11, 9),
    (12, 9),
    (10, 10),
    (13, 10),
    (9, 11),
    (14, 11),
    (11, 11),
    (12, 11),
    (11, 12),
    (12, 12),
    (10, 13),
    (13, 13),
    (11, 14),
    (12, 14),
)


def banner(style):
    cloth, crest = (COLORS[name] for name in style["flag"])
    a = new()
    fill(a, 6, 2, 17, 3, COLORS["wood"][3])
    fill(a, 7, 4, 16, 19, cloth[2])
    fill(a, 7, 4, 8, 19, cloth[3])
    fill(a, 15, 4, 16, 19, cloth[1])
    fill(a, 7, 17, 16, 17, crest[3])
    fill(a, 7, 5, 16, 5, crest[3])
    for i in range(4):
        fill(a, 7 + i, 20 + i, 16 - i, 20 + i, cloth[2])
    for x, y in CREST:
        pixel(a, x, y, crest[3])
    return a


def shop_sign(goods):
    a = new()
    wood, iron = COLORS["wood"], COLORS["iron"]
    fill(a, 4, 4, 18, 5, iron[1])
    fill(a, 7, 6, 7, 7, iron[2])
    fill(a, 15, 6, 15, 7, iron[2])
    fill(a, 5, 8, 17, 17, wood[3])
    border(a, 5, 8, 17, 17, wood[1])
    fill(a, 6, 9, 16, 9, wood[5])
    if goods == "weapons":
        line(a, 8, 15, 14, 10, iron[5])
        line(a, 9, 15, 14, 11, iron[3])
        line(a, 8, 12, 11, 15, COLORS["ochre"][3])
    if goods == "wares":
        fill(a, 10, 10, 12, 11, COLORS["cream"][4])
        fill(a, 9, 12, 13, 15, COLORS["red"][3])
        fill(a, 9, 12, 10, 13, COLORS["red"][5])
    if goods == "tavern":
        fill(a, 8, 11, 13, 15, COLORS["ochre"][3])
        fill(a, 8, 10, 13, 11, COLORS["cream"][5])
        fill(a, 14, 12, 14, 14, COLORS["ochre"][2])
    return a


def rampart_material(style):
    """-> kind of masonry and ramp of the town wall: houses of plaster or wood stand behind walls of stone."""
    if style["wall_kind"] in ("plaster", "timber", "wood"):
        return "block", COLORS[style["base"]]
    return style["wall_kind"], COLORS[style["wall"]]


def rampart(name, style):
    return masonry(*rampart_material(style), (name, "mz"))


def battlement(name, style):
    _, r = rampart_material(style)
    b = rampart(name, style)
    a = b.copy()
    a[0:8] = 0
    for x in (0, 12):
        a[0:8, x : x + 7] = b[8:16, x : x + 7]
        fill(a, x, 0, x + 6, 1, r[5])
        fill(a, x + 6, 0, x + 6, 7, r[1])
    fill(a, 0, 8, 23, 8, r[5])
    fill(a, 0, 18, 23, 19, r[1])
    fill(a, 0, 17, 23, 17, r[4])
    return a


def wall_walk(name, style):
    _, r = rampart_material(style)
    a = slabs(r, (name, "wg"), 3, 12)
    fill(a, 0, 0, 23, 1, r[1])
    return a


def rampart_foot(name, style):
    _, r = rampart_material(style)
    a = rampart(name, style)
    fill(a, 0, 20, 23, 23, r[1])
    fill(a, 0, 20, 23, 20, r[4])
    fill(a, 0, 23, 23, 23, r[0])
    return a


def breach(name, style):
    _, r = rampart_material(style)
    a = rampart(name, style)
    random = rng("br", name)
    for y in range(TILE):
        hw = 7 + random.randrange(-1, 2) + (y // 6)
        a[y, 12 - hw : 12 + hw] = 0
        pixel(a, 12 - hw - 1, y, r[1])
        pixel(a, 12 + hw, y, r[5])
    for _ in range(9):
        x = random.randrange(4, 20)
        y = random.randrange(17, 23)
        fill(a, x, y, x + 2, y + 1, r[3])
        fill(a, x, y + 2, x + 2, y + 2, r[1])
    return a


def register_style(name, style):
    group = Group(f"house_{name}")

    def add(part, img, terrain="wall"):
        group.tile(f"{name}_{part}", img, terrain)

    for row, row_name in enumerate("tmb"):
        for col, col_name in enumerate("lmr"):
            add(f"roof_{row_name}{col_name}", roof(name, style, row, col))
    add("chimney", chimney(style))
    add("dormer", dormer(style))
    for storey in ("upper", "lower"):
        for col, col_name in enumerate("lmr"):
            add(f"wall_{storey}_{col_name}", wall(name, style, storey, col))
    add("window_upper", upper_window(name, style))
    add("window_upper_lit", upper_window(name, style, lit=True))
    add("window_flowers", flower_window(name, style))
    add("window_lower", lower_window(name, style))
    add("doorway", door(wall(name, style, "lower"), name, style))
    add("arcade", arcade(name, style))
    add("gate", double_gate(name, style))
    add("banner", banner(style), None)
    for goods in ("weapons", "wares", "tavern"):
        add(f"shield_{goods}", shop_sign(goods), None)
    add("battlement", battlement(name, style))
    add("wall_walk", wall_walk(name, style), "fort")
    add("rampart", rampart(name, style))
    add("rampart_foot", rampart_foot(name, style))
    add("breach", breach(name, style), "plain")


for name, style in STYLES.items():
    register_style(name, style)
