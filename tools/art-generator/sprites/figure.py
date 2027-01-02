"""A figure seen straight from the front or back: its look, hair, beard, head and torso."""

import numpy as np

from colors import OUTLINE
from lib import COLORS, fill, pixel
from shapes import bar


def make_look(**parts):
    """Everything a figure can wear, `parts` replaces the defaults."""
    look = dict(
        hair="short",
        hair_color="hbrown",
        skin="skin",
        top="navy",
        arm=None,
        pants="blackarm",
        boots="leather",
        belt="leather",
        cape=None,
        beard=0,
        weapon=None,
        head=None,
        robe=0,
        broad=0,
        pads=None,
        jacket=None,
        apron=None,
        ribbon=None,
        mount=None,
        mount_color=None,
        skirt=0,
        chain=0,
        trim=None,
        collar=None,
    )
    look.update(parts)
    return look


def layer_look(traits=(), **parts):
    """A look for the layers: no head, the skin in its key colour, `traits` on top."""
    return make_look(skin="skin_tone", headless=1, traits=traits, **parts)


def gait(anim, frame):
    """-> stride (1, 0 or -1) and how far the body bobs, of a frame while idle (i) or walking (w)."""
    if anim == "w":
        return [1, 0, -1, 0][frame], [0, -1, 0, -1][frame]
    return 0, [0, 0, 1, 1][frame]


def draw_hair(a, look, cx, y, view):
    """Hair and headgear of a head seen straight, y = crown."""
    hair = COLORS[look["hair_color"]]
    style = look["hair"]
    headgear = look["head"]

    def strand(x0, y0, x1, y1, c):
        fill(a, cx + x0, y + y0, cx + x1, y + y1, hair[c])

    if headgear == "great_helm":
        armour = COLORS[look["arm"] or "iron"]
        for i in range(10):
            hw = [3, 4, 5, 5, 5, 5, 5, 5, 4, 3][i]
            bar(a, cx - hw, y + i, cx + hw - 1, y + i, armour, 3)
        if view != "u":
            fill(a, cx - 4, y + 5, cx + 3, y + 5, OUTLINE)
            fill(a, cx - 1, y + 3, cx - 1, y + 8, armour[4])
        fill(a, cx - 1, y - 2, cx, y, COLORS[look["trim"]][3] if look["trim"] else armour[4])
        return
    if headgear == "hood":
        c = COLORS[look["cape"] or look["top"]]
        for i in range(12):
            hw = [2, 4, 5, 6, 6, 6, 6, 6, 6, 6, 5, 5][i]
            bar(a, cx - hw, y - 1 + i, cx + hw - 1, y - 1 + i, c, 3)
        if view == "d":
            fill(a, cx - 4, y + 3, cx + 3, y + 8, c[0])
            fill(a, cx - 3, y + 4, cx + 2, y + 8, COLORS[look["skin"]][2])
            fill(a, cx - 3, y + 4, cx + 2, y + 5, COLORS[look["skin"]][0])
            pixel(a, cx - 3, y + 6, OUTLINE)
            pixel(a, cx + 2, y + 6, OUTLINE)
        return
    if view == "u":
        for i in range(9):
            hw = [3, 4, 5, 5, 5, 5, 5, 4, 3][i]
            bar(a, cx - hw, y + i, cx + hw - 1, y + i, hair, 2)
        strand(-3, 0, 0, 0, 4)
        strand(-4, 1, -1, 1, 4)
        strand(-4, 2, -2, 2, 3)
    elif view == "d":
        strand(-3, 0, 2, 0, 3)
        strand(-4, 1, 3, 1, 3)
        strand(-5, 2, 4, 3, 3)
        strand(-5, 4, -4, 6, 3)
        strand(4, 2, 4, 6, 1)
        strand(3, 4, 3, 5, 2)
        strand(-3, 0, 0, 0, 5)
        strand(-4, 1, -1, 1, 4)
        strand(-5, 2, -3, 2, 4)
        strand(-3, 3, 2, 3, 2)
        strand(2, 1, 3, 2, 2)
    falls_long = style in ("long", "wavy", "plait", "curly")
    if style in ("spikes", "forward"):
        for x in (-4, -2, 0, 2):
            pixel(a, cx + x, y - 1, hair[4])
        if style == "spikes":
            for x in (-2, 1):
                pixel(a, cx + x, y - 2, hair[3])
            pixel(a, cx + 5, y + 2, hair[2])
            pixel(a, cx - 6, y + 3, hair[3])
        elif view != "u":
            strand(-3, 3, -1, 4, 4)
    if style == "parting" and view == "d":
        strand(-1, 4, 2, 4, 3)
        pixel(a, cx - 2, y + 1, hair[1])
        pixel(a, cx - 2, y + 2, hair[1])
    if style == "medium":
        strand(-6, 4, -5, 8, 3)
        strand(4, 4, 5, 8, 1)
    if style == "side" and view == "d":
        strand(-5, 4, -2, 5, 3)
        strand(-6, 3, -5, 8, 3)
        strand(4, 4, 4, 7, 1)
    if falls_long:
        length = 13 if style != "plait" else 9
        if view == "d":
            strand(-6, 3, -5, length, 3)
            strand(4, 3, 5, length, 1)
            pixel(a, cx - 6, y + 4, hair[4])
            pixel(a, cx - 5, y + length + 1, hair[2])
            pixel(a, cx + 4, y + length + 1, hair[1])
        elif view == "u":
            bar(a, cx - 5, y + 7, cx + 4, y + length + 1, hair, 2)
            strand(-3, 8, -3, length, 3)
            strand(1, 8, 1, length, 1)
        if style in ("wavy", "curly"):
            for i in range(3, length, 3):
                pixel(a, cx - 7, y + i, hair[3])
                pixel(a, cx + 6, y + i + 1, hair[1])
    if style == "curly":
        for x in (-3, -1, 1, 3):
            pixel(a, cx + x, y - 1 + (x % 2), hair[4])
    if style == "curls":  # short ones, down to the ears
        for x, c in ((-4, 4), (-3, 5), (-1, 5), (0, 4), (2, 4), (3, 3)):
            pixel(a, cx + x, y - 1, hair[c])
        for i, c in ((2, 4), (3, 3), (5, 3), (6, 2)):
            pixel(a, cx - 6, y + i, hair[c])
        for i, c in ((2, 3), (3, 2), (5, 2), (6, 1)):
            pixel(a, cx + 5, y + i, hair[c])
        for x, i in ((-3, 1), (0, 1), (2, 1), (-4, 3), (-1, 2), (1, 3), (3, 3)):
            pixel(a, cx + x, y + i, hair[2])
        if view == "d":
            for x in (-3, 0, 2):
                pixel(a, cx + x, y + 4, hair[3])
    if style == "ponytail":
        ribbon = COLORS[look["ribbon"] or "red"]
        if view == "d":
            strand(1, -3, 4, -1, 3)
            strand(4, -2, 6, 5, 2)
            strand(5, 6, 6, 9, 1)
            fill(a, cx + 1, y - 1, cx + 2, y, ribbon[3])
        elif view == "u":
            strand(-2, -2, 1, 0, 3)
            strand(-1, 1, 1, 13, 3)
            strand(1, 1, 1, 13, 1)
            strand(-1, 2, -1, 10, 4)
            fill(a, cx - 2, y, cx + 1, y + 1, ribbon[3])
    if style == "bun":
        strand(-2, -3, 1, -1, 3)
        strand(-2, -3, -1, -3, 4)
        if view == "d":
            strand(-6, 4, -6, 8, 3)
            strand(5, 4, 5, 8, 1)
    if style == "braid":
        if view == "d":
            strand(-6, 3, -5, 8, 3)
            strand(3, 8, 5, 15, 2)
            for i in range(8, 15, 2):
                pixel(a, cx + 4, y + i, hair[4])
        elif view == "u":
            for i in range(7, 16):
                strand(-1, i, 1, i, 4 if i % 2 else 2)
    if headgear == "captains_hat" or headgear == "hat":
        c = COLORS["blackarm" if headgear == "captains_hat" else "leather"]
        fill(a, cx - 7, y + 1, cx + 6, y + 2, c[3])
        fill(a, cx - 4, y - 2, cx + 3, y + 1, c[2])
        fill(a, cx - 4, y - 2, cx - 1, y - 2, c[4])
        fill(a, cx - 4, y + 1, cx + 3, y + 1, COLORS["ochre"][3] if headgear == "captains_hat" else c[1])
    if headgear == "shawl":
        c = COLORS[look["trim"] or "red"]
        bar(a, cx - 5, y, cx + 4, y + 3, c, 3)
        pixel(a, cx + 5, y + 3, c[2])
        pixel(a, cx + 6, y + 4, c[2])
    if headgear == "helm":
        c = COLORS[look["arm"] or "iron"]
        for i in range(5):
            hw = [3, 4, 5, 5, 5][i]
            bar(a, cx - hw, y - 1 + i, cx + hw - 1, y - 1 + i, c, 3)
        if view == "d":
            fill(a, cx - 1, y + 3, cx, y + 5, c[3])
        fill(a, cx - 5, y + 4, cx - 5, y + 7, c[3])
        fill(a, cx + 4, y + 4, cx + 4, y + 7, c[1])


def blend(p, q, t):
    """The colour a share t of the way from p to q."""
    return tuple(int(x * (1 - t) + y * t) for x, y in zip(p, q))


SHORT = ("short", "spikes", "forward", "parting", "side", "curls")


def long_beard(b, look, cx, y, q):
    """The part of a long beard that hangs below the face."""
    hair = COLORS[look["hair_color"]]
    shift = 0 if q else 1
    for i, (x0, x1) in enumerate(((-4, 1), (-4, 1), (-3, 0), (-3, 0), (-2, -1))):
        fill(b, cx + x0 + shift, y + 9 + i, cx + x1 + shift, y + 9 + i, hair[4])
        pixel(b, cx + x0 + shift, y + 9 + i, hair[5])
        pixel(b, cx + x1 + shift, y + 9 + i, hair[2])
    fill(b, cx - 1 + shift, y + 10, cx - 1 + shift, y + 12, hair[3])


def draw_beard(b, look, cx, y, view):
    """Beard, drawn after the hair: another tone, ear and cheek stay clear, so that both do not merge into a ring."""
    kind = look["beard"]
    hair = COLORS[look["hair_color"]]
    skin = COLORS[look["skin"]]
    q = view == "q"

    def area(x0, y0, x1, y1, c):
        fill(b, cx + x0, y + y0, cx + x1, y + y1, c)

    left, right = (-5, 2) if q else (-4, 3)  # edges of the face
    mouth_left, mouth_right = (-3, -2) if q else (-1, 0)  # mouth
    if look["hair"] in SHORT and look["head"] in (None, "shawl", "hat"):
        if q:
            b[y + 8, cx + 3 : cx + 6] = 0
            b[y + 7, cx + 5] = 0
            area(3, 5, 3, 7, skin[3])
            pixel(b, cx + 4, y + 6, skin[2])
            pixel(b, cx + 3, y + 6, skin[2])
            pixel(b, cx + 4, y + 5, skin[3])
            pixel(b, cx + 4, y + 7, skin[2])
        else:
            area(-5, 5, -5, 6, skin[3])
            area(4, 5, 4, 6, skin[2])
            area(-4, 5, -4, 7, skin[4])
            area(3, 5, 3, 7, skin[3])
    if look["hair"] == "medium" and kind == "full" and look["head"] is None:  # longer hair ends at the ear, the beard stands clear
        if q:
            b[y + 8 : y + 11, cx + 3 : cx + 8] = 0
            b[y + 7, cx + 5 : cx + 8] = 0
            b[y + 7 : y + 10, cx - 7 : cx - 5] = 0
            area(3, 6, 3, 8, skin[3])
            pixel(b, cx + 4, y + 7, skin[2])
        else:
            b[y + 7 : y + 10, cx - 7 : cx - 4] = 0
            b[y + 7 : y + 10, cx + 4 : cx + 8] = 0
            area(-5, 6, -5, 7, skin[3])
            area(4, 6, 4, 7, skin[2])
    stubble = blend(skin[2], hair[2], 0.32)
    dense = blend(skin[2], hair[2], 0.6)
    full = blend(hair[4], skin[2], 0.42)
    full_dark = blend(hair[3], skin[1], 0.4)
    if kind in ("stubble", "dense"):
        c = stubble if kind == "stubble" else dense
        area(left + 1, 9, right - 1, 9, c)
        pixel(b, cx + left, y + 8, blend(skin[3], c, 0.7))
        pixel(b, cx + right, y + 8, blend(skin[3], c, 0.7))
        pixel(b, cx + mouth_left - 1, y + 8, blend(skin[4], c, 0.45))
        pixel(b, cx + mouth_right + 1, y + 8, blend(skin[4], c, 0.45))
        if kind == "dense":
            area(mouth_left - 1, 7, mouth_right + 1, 7, blend(skin[4], c, 0.5))
            pixel(b, cx + left, y + 8, c)
            pixel(b, cx + right, y + 8, c)
        area(mouth_left, 8, mouth_right, 8, skin[1])
    if kind == "chin":
        area(mouth_left, 9, mouth_right, 9, full_dark)
        area(mouth_left - 1, 9, mouth_left - 1, 9, blend(skin[3], full_dark, 0.4))
        area(mouth_left, 8, mouth_right, 8, skin[1])
    if kind == "full":
        area(left, 8, right, 8, full)
        area(left + 1, 9, right - 1, 9, full)
        area(right - 1, 8, right, 9, full_dark)
        area(mouth_left - 1, 7, mouth_right + 1, 7, full)
        area(mouth_left, 8, mouth_right, 8, skin[1])
        area(mouth_left - 1, 10, mouth_right + 1, 10, full_dark)
        pixel(b, cx + right, y + 9, full_dark)
        b[y + 9, cx + right] = b[y + 9, cx + right] if q else 0
    if kind == "long":  # long beard with a moustache, ear and cheek clear
        if q:
            b[y + 8 : y + 11, cx + 3 : cx + 8] = 0
            b[y + 7, cx + 5 : cx + 8] = 0
            area(3, 5, 3, 7, skin[3])
            pixel(b, cx + 4, y + 6, skin[2])
        else:
            b[y + 7 : y + 10, cx - 7 : cx - 4] = 0
            b[y + 7 : y + 10, cx + 4 : cx + 8] = 0
            area(-5, 5, -5, 6, skin[3])
            area(4, 5, 4, 6, skin[2])
        area(left, 8, right - 1, 8, hair[4])
        long_beard(b, look, cx, y, q)
        area(mouth_left - 1, 7, mouth_right + 1, 7, hair[5])
        pixel(b, cx + mouth_left - 2, y + 8, hair[5])
        pixel(b, cx + mouth_right + 2, y + 8, hair[5])
        area(mouth_left, 8, mouth_right, 8, skin[1])
    if kind == "moustache":
        area(mouth_left - 2, 7, mouth_right + 2, 7, hair[5])
        pixel(b, cx + mouth_left - 2, y + 8, hair[4])
        pixel(b, cx + mouth_right + 2, y + 8, hair[3])
        area(mouth_left, 8, mouth_right, 8, skin[1])


def straight_figure(look, view, cx, foot, size):
    """A figure standing still from the front or back, the way a rider sits."""
    a = np.zeros((size, size, 4), np.uint8)
    skin = COLORS[look["skin"]]
    top = COLORS[look["top"]]
    pants = COLORS[look["pants"]]
    boots = COLORS[look["boots"]]
    armour = COLORS[look["arm"]] if look["arm"] else None
    broad = 1 if look["broad"] else 0
    hip = foot - 8
    ty = foot - 15
    hy = foot - 25
    cape = COLORS[look["cape"]] if look["cape"] else None
    # cape behind
    if cape and view != "u":
        bar(a, cx - 6 - broad, ty + 1, cx + 5 + broad, foot - 3, cape, 2)
    x = cx - 5
    bar(a, x, foot - 8, x + 3, foot - 3, pants, 3)
    bar(a, x, foot - 3, x + 3, foot, boots, 3)
    bar(a, cx + 2, foot - 8, cx + 5, foot - 3, pants, 2)
    bar(a, cx + 2, foot - 3, cx + 5, foot, boots, 2)
    # torso
    cloth = armour if armour is not None else top
    x0, x1 = cx - 4 - broad, cx + 3 + broad
    bar(a, x0, ty, x1, hip, cloth, 3)
    if armour is not None:
        fill(a, x0 + 1, ty + 3, x1 - 1, ty + 3, cloth[4])
        fill(a, x0, ty + 5, x1, ty + 5, cloth[1])
        fill(a, x0, hip - 1, x1, hip, top[2])
        if look["trim"] and view == "d":
            fill(a, cx - 1, ty + 1, cx, ty + 4, COLORS[look["trim"]][3])
    elif view == "d":
        if look.get("jacket"):
            j = COLORS[look["jacket"]]
            fill(a, x0, ty, x0 + 1, hip, j[3])
            fill(a, x1 - 1, ty, x1, hip, j[1])
            fill(a, x0 + 2, ty, x0 + 2, ty + 3, j[2])
            fill(a, x1 - 2, ty, x1 - 2, ty + 3, j[2])
        else:
            fill(a, cx, ty + 1, cx, hip - 2, top[2])
        if look["chain"]:
            fill(a, cx - 2, ty, cx + 1, ty + 1, COLORS["iron"][4])
            pixel(a, cx - 1, ty + 1, COLORS["iron"][2])
            pixel(a, cx + 1, ty, COLORS["iron"][2])
        if look["collar"]:
            fill(a, cx - 2, ty, cx + 1, ty, COLORS[look["collar"]][4])
            pixel(a, cx - 1, ty + 1, COLORS[look["collar"]][4])
            pixel(a, cx, ty + 1, COLORS[look["collar"]][3])
        if look["trim"] and look["robe"]:
            fill(a, cx - 1, ty + 1, cx, foot - 1, COLORS[look["trim"]][3])
    elif look.get("jacket"):
        bar(a, x0, ty, x1, hip, COLORS[look["jacket"]], 3)
    if look["apron"] and view != "u":
        bar(a, x0 + 1, ty + 2, x1 - 1, foot - 4, COLORS[look["apron"]], 3)
    if not look["robe"] or not look["trim"]:
        fill(a, x0, hip - 1, x1, hip - 1, COLORS[look["belt"]][3])
    if view == "d" and not look["robe"]:
        pixel(a, cx, hip - 1, COLORS["silver"][5])
        pixel(a, cx - 1, hip - 1, COLORS["silver"][4])
    # cape from behind
    if cape and view == "u":
        bar(a, cx - 5 - broad, ty, cx + 4 + broad, foot - 3, cape, 3)
        fill(a, cx - 1, ty + 3, cx - 1, foot - 4, cape[1])
        fill(a, cx + 2, ty + 5, cx + 2, foot - 4, cape[1])
    # arms
    sleeve = armour if armour is not None else COLORS[look["jacket"]] if look.get("jacket") else top
    if cape is None or view != "u":  # a cape covers them
        for i, x in enumerate((cx - 7 - broad, cx + 4 + broad)):
            bar(a, x, ty + 1, x + 2, ty + 6, sleeve, 3 if i == 0 else 2)
            if look.get("gloves"):
                fill(a, x, ty + 5, x + 2, ty + 6, COLORS[look["gloves"]][3 if i == 0 else 2])
            fill(a, x, ty + 7, x + 2, ty + 7, skin[3 if i == 0 else 2])
    if look["pads"]:
        p = COLORS[look["pads"]]
        bar(a, cx - 7 - broad, ty - 1, cx - 4 - broad, ty + 2, p, 3)
        bar(a, cx + 3 + broad, ty - 1, cx + 6 + broad, ty + 2, p, 2)
        fill(a, cx - 7 - broad, ty - 1, cx - 5 - broad, ty - 1, p[5])
        if look.get("pad_trim"):
            fill(a, cx - 7 - broad, ty + 2, cx - 4 - broad, ty + 2, COLORS[look["pad_trim"]][3])
            fill(a, cx + 3 + broad, ty + 2, cx + 6 + broad, ty + 2, COLORS[look["pad_trim"]][2])
    # head
    if view != "u":
        fill(a, cx - 2, ty - 1, cx + 1, ty, skin[2])
        fill(a, cx - 4, hy + 3, cx + 3, hy + 8, skin[4])
        fill(a, cx - 3, hy + 9, cx + 2, hy + 9, skin[3])
        fill(a, cx + 3, hy + 3, cx + 3, hy + 8, skin[3])
        fill(a, cx - 3, hy + 4, cx + 2, hy + 4, skin[3])
        for x in (cx - 3, cx + 2):
            fill(a, x, hy + 5, x, hy + 6, OUTLINE)
        pixel(a, cx - 2, hy + 5, COLORS["white"][5])
        pixel(a, cx + 1, hy + 5, COLORS["white"][5])
        fill(a, cx - 1, hy + 8, cx, hy + 8, skin[2])
    draw_hair(a, look, cx, hy, view)
    if look["beard"] and view == "d":
        draw_beard(a, look, cx, hy, "d")
    if look.get("crystal") and view == "d":
        pixel(a, cx, ty + 2, COLORS["ochre"][4])
        pixel(a, cx - 1, ty + 2, COLORS["ochre"][5])
    if look.get("shield"):
        c = COLORS[look["shield"]]
        if view == "d":
            bar(a, cx + 3 + broad, ty + 3, cx + 9 + broad, ty + 11, c, 3)
            fill(a, cx + 4 + broad, ty + 12, cx + 8 + broad, ty + 12, c[2])
            fill(a, cx + 5 + broad, ty + 13, cx + 7 + broad, ty + 13, c[1])
            fill(a, cx + 6 + broad, ty + 4, cx + 6 + broad, ty + 11, COLORS["ochre"][3])
            fill(a, cx + 4 + broad, ty + 7, cx + 8 + broad, ty + 7, COLORS["ochre"][3])
    return a
