"""Figures on foot and in the saddle, seen diagonally (towards the lower left; the lower right is mirrored).
Both eyes are visible, the near arm lies in front of the body."""

import numpy as np

from colors import OUTLINE
from figure import draw_beard, gait, long_beard, straight_figure
from lib import COLORS, fill, outline, over, pixel
from shapes import bar, lay, tube
from weapons import draw_weapon, saddle_weapon


def head_diagonal(a, look, cx, y):
    """Three-quarter head, cx = centre of the head, y = crown."""
    b = np.zeros_like(a)
    skin = COLORS[look["skin"]]
    hair = COLORS[look["hair_color"]]
    style = look["hair"]
    headgear = look["head"]

    def area(x0, y0, x1, y1, c):
        fill(b, cx + x0, y + y0, cx + x1, y + y1, c)

    def strand(x0, y0, x1, y1, c):
        area(x0, y0, x1, y1, hair[c])

    # long hair behind
    if headgear not in ("great_helm", "hood"):
        length = 14 if style in ("long", "wavy", "curly") else 0
        if length:
            strand(2, 4, 6, length, 2)
            strand(5, 5, 6, length - 1, 1)
            strand(2, 6, 2, length - 1, 3)
            strand(3, length + 1, 5, length + 1, 1)
            strand(-6, 4, -6, length - 3, 2)
            if style != "long":
                for i in range(4, length, 3):
                    pixel(b, cx + 7, y + i, hair[2])
                    pixel(b, cx - 7, y + i - 1 if i < length - 3 else y + 8, hair[2])
        if style == "ponytail":
            strand(3, -3, 6, -1, 3)
            strand(5, -1, 8, 5, 2)
            strand(6, 6, 9, 10, 1)
            strand(5, -2, 6, 3, 3)
            rb = COLORS[look["ribbon"] or "red"]
            area(3, -1, 4, 1, rb[3])
        if style == "braid":
            strand(3, 7, 5, 15, 2)
            for i in range(8, 15, 2):
                pixel(b, cx + 4, y + i, hair[4])
            for i in range(9, 15, 2):
                pixel(b, cx + 3, y + i, hair[3])
            strand(3, 16, 4, 16, 1)
        if style == "bun":
            strand(0, -3, 4, 0, 2)
            strand(0, -3, 2, -2, 4)
    # face
    area(-5, 3, 2, 8, skin[4])
    area(-4, 9, 1, 9, skin[3])
    area(1, 4, 2, 8, skin[3])
    area(-5, 4, 1, 4, skin[3])
    for x in (-4, 0):
        area(x, 5, x, 6, OUTLINE)
    pixel(b, cx - 3, y + 5, COLORS["white"][5])
    pixel(b, cx + 1, y + 5, COLORS["white"][5])
    pixel(b, cx - 3, y + 7, skin[5])
    area(-3, 8, -2, 8, skin[2])
    area(3, 5, 3, 7, skin[2])
    # hair
    if headgear not in ("great_helm", "hood"):
        strand(-3, 0, 2, 0, 3)
        strand(-4, 1, 4, 1, 3)
        strand(-5, 2, 5, 3, 3)
        strand(3, 4, 5, 7, 2)
        strand(5, 3, 5, 7, 1)
        strand(3, 8, 4, 8, 1)
        strand(-6, 3, -6, 5, 2)
        strand(-3, 0, 0, 0, 5)
        strand(-4, 1, 0, 1, 4)
        strand(-5, 2, -2, 2, 4)
        strand(-5, 3, 2, 3, 2)
        strand(-1, 4, 2, 4, 2)
        pixel(b, cx - 5, y + 4, hair[2])
        strand(3, 2, 4, 3, 2)
        if style in ("spikes", "forward"):
            for x in (-4, -2, 0, 2):
                pixel(b, cx + x, y - 1, hair[4])
            if style == "spikes":
                for x in (-1, 2):
                    pixel(b, cx + x, y - 2, hair[3])
                pixel(b, cx + 6, y + 2, hair[2])
                pixel(b, cx + 6, y + 5, hair[1])
            else:
                strand(-6, 2, -4, 3, 4)
        if style == "parting":
            pixel(b, cx - 1, y + 1, hair[1])
            pixel(b, cx - 1, y + 2, hair[1])
            strand(-5, 4, -4, 4, 3)
            strand(0, 4, 2, 5, 3)
        if style in ("medium", "wavy", "long", "curly"):
            strand(-6, 3, -6, 7, 3)
            strand(3, 5, 5, 9, 2)
            strand(6, 5, 6, 8, 1)
        if style == "side":
            strand(-6, 3, -4, 5, 3)
            strand(-6, 6, -6, 8, 3)
        if style == "curls":  # short ones, down to the ears
            for x, c in ((-4, 4), (-3, 5), (-1, 5), (0, 4), (2, 4), (3, 3)):
                pixel(b, cx + x, y - 1, hair[c])
            for i, c in ((2, 3), (3, 2), (5, 2), (6, 1)):
                pixel(b, cx + 6, y + i, hair[c])
            pixel(b, cx - 6, y + 2, hair[3])
            for x, i in ((-3, 1), (0, 1), (2, 1), (-4, 3), (-1, 2), (1, 3), (3, 3), (4, 5)):
                pixel(b, cx + x, y + i, hair[2])
            for x in (-4, -2, 1):
                pixel(b, cx + x, y + 4, hair[3])
        if style == "curly":
            for x in (-4, -2, 0, 2, 4):
                pixel(b, cx + x, y - 1 + (x % 2), hair[4])
            for i in (3, 6):
                pixel(b, cx + 6, y + i, hair[2])
    if look["beard"] and headgear not in ("great_helm", "hood"):
        draw_beard(b, look, cx, y, "q")
    armour = COLORS[look["arm"] or "iron"]
    top = COLORS[look["top"]]
    if headgear == "great_helm":
        b[:] = 0
        for i in range(11):
            hw = [3, 4, 5, 5, 5, 5, 5, 5, 5, 4, 3][i]
            bar(b, cx - hw, y + i, cx + hw - 1, y + i, armour, 3)
        area(-5, 5, 0, 5, OUTLINE)
        area(-3, 3, -3, 9, armour[5])
        area(2, 3, 2, 9, armour[2])
        for x in (-5, -1):
            pixel(b, cx + x, y + 8, OUTLINE)
        t = COLORS[look["trim"]] if look["trim"] else armour
        area(-1, -2, 2, -1, t[3])
        area(3, -1, 5, 1, t[2])
        area(-1, -2, 0, -2, t[4])
    if headgear == "hood":
        c = COLORS[look["cape"] or look["top"]]
        b[:] = 0
        for i in range(12):
            hw = [2, 4, 5, 6, 6, 6, 6, 6, 6, 6, 5, 5][i]
            bar(b, cx - hw, y - 1 + i, cx + hw - 1, y - 1 + i, c, 3)
        area(-5, 3, 1, 9, c[0])
        area(-5, 5, 0, 8, skin[2])
        area(-5, 4, 0, 5, skin[0])
        area(-4, 6, -4, 6, OUTLINE)
        pixel(b, cx - 1, y + 6, OUTLINE)
        area(-4, -1, -1, -1, c[4])
    if headgear == "helm":
        for i in range(6):
            hw = [3, 4, 5, 6, 6, 6][i]
            bar(b, cx - hw + (1 if i > 2 else 0), y - 1 + i, cx + hw - 1, y - 1 + i, armour, 3)
        area(-5, 4, 3, 4, armour[1])
        area(3, 4, 5, 8, armour[2])
        area(5, 4, 5, 8, armour[1])
        area(-6, 4, -6, 6, armour[3])
        area(-3, 0, -1, 1, armour[5])
        area(-3, 4, -2, 5, armour[3])
        area(0, -2, 4, -1, top[3])
        area(4, -1, 7, 0, top[2])
        area(0, -2, 2, -2, top[4])
    if headgear in ("captains_hat", "hat"):
        c = COLORS["blackarm" if headgear == "captains_hat" else "leather"]
        area(-8, 2, 6, 3, c[3])
        area(-8, 2, -3, 2, c[4])
        area(-4, -2, 4, 1, c[2])
        area(-4, -2, 0, -1, c[4])
        area(4, -1, 4, 1, c[1])
        area(-4, 1, 4, 1, COLORS["ochre"][3] if headgear == "captains_hat" else c[1])
    if headgear == "shawl":
        c = COLORS[look["trim"] or "red"]
        area(-5, 1, 4, 3, c[3])
        area(-4, 0, 3, 0, c[3])
        area(-4, 0, -1, 1, c[4])
        area(3, 1, 5, 3, c[2])
        area(6, 3, 7, 5, c[2])
        pixel(b, cx + 7, y + 6, c[1])
    lay(a, b, OUTLINE)
    return a


def draw_shield(a, x, y, c):
    """Shield on the arm, x its middle, y its upper edge."""
    b = np.zeros_like(a)
    for i in range(12):
        hw = [4, 4, 4, 4, 4, 4, 4, 4, 3, 3, 2, 1][i]
        bar(b, x - hw, y + i, x + hw, y + i, c, 3)
    fill(b, x - 1, y + 1, x - 1, y + 10, COLORS["ochre"][3])
    fill(b, x - 3, y + 4, x + 3, y + 4, COLORS["ochre"][3])
    fill(b, x - 3, y, x + 1, y, c[5])
    lay(a, b, c[0])


def torso(a, look, view, cx, ty, hip, swing=0, seat=False):
    """Torso, arms, weapon and head. View: q diagonal, d front, u back."""
    armour = COLORS[look["arm"]] if look["arm"] else None
    top = COLORS[look["top"]]
    jacket = COLORS[look["jacket"]] if look.get("jacket") else None
    skin = COLORS[look["skin"]]
    broad = 0.5 if look["broad"] else 0
    sleeve = armour or jacket or top
    gloves = COLORS[look["gloves"]] if look.get("gloves") else None
    q = view == "q"
    up = view == "u"
    mid = cx - 2 if q else cx
    weapon = look["weapon"]
    hand_at = (cx - 7, ty + 7) if not up else (cx + 7, ty + 7)

    def arm(x0, x1, swing, sleeve, near):
        tube(a, [(x0, ty + 2, 1.9 + broad), (x1, ty + 5 + swing * 0.4, 1.7 + broad)], sleeve)
        if gloves:
            tube(a, [(x1, ty + 5 + swing * 0.4, 1.6 + broad), (x1, ty + 6 + swing * 0.5, 1.6 + broad)], gloves)
        X, Y = int(round(x1)), int(ty + 7 + (swing > 0))
        hand = armour if armour is not None else skin
        fill(a, X - 1, Y, X + 1, Y + 1, hand[4 if near else 3])
        pixel(a, X + 1, Y + 1, hand[2])

    if up and weapon:
        draw_weapon(a, weapon, *hand_at, "u")
    # far arm (diagonal) behind the torso
    if q:
        arm(cx - 4 - broad, cx - 6, swing, sleeve, False)
    cloth = armour or jacket or top
    rx = cx + ((0.5 if seat else 0) if q else 0)
    tube(a, [(rx, ty + 2.6, 3.9 + broad), (rx, hip - 1.6, 3.2 + broad)], cloth, hi=4)
    if not up:
        if armour is not None:
            fill(a, mid - 2, ty + 2, mid, ty + 3, armour[5])
            fill(a, cx - 3, ty + 6, cx + 3, ty + 6, armour[1])
            if look["trim"]:
                fill(a, mid - 1, ty + 3, mid, ty + 5, COLORS[look["trim"]][3])
        elif jacket is not None:
            fill(a, mid - 1, ty + 1, mid + 1, hip - 2, top[4])
            fill(a, mid + 1, ty + 1, mid + 1, hip - 2, top[3])
            fill(a, mid - 2, ty + 1, mid - 2, hip - 2, jacket[1])
            fill(a, mid + 2, ty + 1, mid + 2, hip - 2, jacket[1])
        elif not look["robe"]:
            fill(a, mid, ty + 2, mid, hip - 3, top[2])
        if look["chain"]:
            for i in range(6):
                pixel(a, mid - 3 + i, ty + 1 + (i in (1, 2, 3, 4)) + (i in (2, 3)), COLORS["silver"][5 if i % 2 else 3])
        if look["collar"]:
            c = COLORS[look["collar"]]
            fill(a, mid - 2, ty + 1, mid + 1, ty + 1, c[4])
            pixel(a, mid, ty + 2, c[4])
        if look["trim"] and look["robe"]:
            fill(a, mid - 1, ty + 1, mid, hip + 4, COLORS[look["trim"]][3])
        if look["apron"]:
            c = COLORS[look["apron"]]
            fill(a, mid - 2, ty + 3, mid + 2, hip + 3, c[3])
            fill(a, mid - 2, ty + 3, mid - 2, hip + 3, c[4])
            fill(a, mid + 2, ty + 3, mid + 2, hip + 3, c[2])
    elif jacket is not None or armour is not None:
        fill(a, cx, ty + 2, cx, hip - 3, cloth[2])
    if not look["robe"] or not look["trim"]:
        fill(a, cx - 3, hip - 1, cx + 3, hip - 1, COLORS[look["belt"]][3 if look["belt"] != look["top"] else 2])
        if not up and not look["robe"]:
            fill(a, mid - 1, hip - 1, mid, hip - 1, COLORS["silver"][4])
    if look.get("crystal") and not up:
        fill(a, mid - 1, ty + 2, mid, ty + 3, COLORS["ochre"][4])
    if look["cape"] and up:
        c = COLORS[look["cape"]]
        tube(a, [(cx, ty + 2, 4.4 + broad), (cx, hip + 3, 5.0 + broad)], c, hi=4)
        fill(a, cx - 1, ty + 5, cx - 1, hip + 6, c[1])
        fill(a, cx + 2, ty + 6, cx + 2, hip + 6, c[1])
    if weapon and q and not seat:
        draw_weapon(a, weapon, *hand_at, "d")
        hand = armour if armour is not None else skin
        fill(a, hand_at[0] - 1, hand_at[1], hand_at[0] + 1, hand_at[1] + 1, hand[4])
    if view == "d":
        arm(cx - 5 - broad, cx - 6 - broad, swing, sleeve, True)
        arm(cx + 5 + broad, cx + 6 + broad, -swing, sleeve, False)
        if weapon:
            draw_weapon(a, weapon, *hand_at, "d")
            hand = armour if armour is not None else skin
            fill(a, hand_at[0] - 1, hand_at[1], hand_at[0] + 1, hand_at[1] + 1, hand[4])
    elif up and not look["cape"]:
        arm(cx - 5 - broad, cx - 6 - broad, swing, sleeve, True)
        arm(cx + 5 + broad, cx + 6 + broad, -swing, sleeve, False)
    elif up:
        fill(a, hand_at[0] - 1, hand_at[1], hand_at[0] + 1, hand_at[1] + 1, skin[3])
    else:
        if not seat:
            arm(cx + 4 + broad, cx + 4 + broad, -swing, sleeve, True)
    if look["pads"]:
        p = COLORS[look["pads"]]
        pad_trim = COLORS[look["pad_trim"]] if look.get("pad_trim") else None
        for x, radius in (((cx - 5 - broad, 2.2), (cx + 4.5 + broad, 2.8)) if q else ((cx - 5 - broad, 2.5), (cx + 5 + broad, 2.5))):
            tube(a, [(x, ty + 1.5, radius), (x, ty + 2, radius)], p)
            if pad_trim:
                fill(a, int(x - 1), int(ty + 4), int(x + 1), int(ty + 4), pad_trim[4])
    if look.get("shield") and not up:
        draw_shield(a, int(cx + 6), ty + 3, COLORS[look["shield"]])
    if look.get("headless"):
        return
    draw_head(a, look, view, cx - 1 if q and seat else cx, ty)


def draw_head(a, look, view, cx, ty):
    """The head above a torso that starts at ty."""
    q = view == "q"
    up = view == "u"
    if q:  # on foot the head sits centred above the shoulders
        head_diagonal(a, look, cx, ty - 10)
    else:
        b = np.zeros_like(a)
        whole = straight_figure(
            dict(look, weapon=None, cape=look["cape"] if look["head"] == "hood" else None), view, cx, ty + 15, a.shape[0]
        )
        lowest = ty - 1 + (6 if look["hair"] in ("long", "wavy", "curly", "braid", "ponytail") and look["head"] is None else 0)
        b[: max(0, ty)] = whole[: max(0, ty)]
        if lowest > ty:
            hair_colors = [tuple(c) for c in COLORS[look["hair_color"]]]
            for y in range(ty, min(a.shape[0], ty + 6)):
                for x in range(cx - 7, cx + 8):
                    if (
                        0 <= x < a.shape[1]
                        and whole[y, x, 3]
                        and tuple(int(v) for v in whole[y, x, :3]) in hair_colors
                        and (up or abs(x - cx) >= 4 or x == cx + 3)
                    ):
                        b[y, x] = whole[y, x]
        lay(a, b, OUTLINE)
        if view == "d" and look["beard"] == "long":  # no outline above the mouth
            c = np.zeros_like(a)
            long_beard(c, look, cx, ty - 10, False)
            c[: ty - 1] = 0
            above = a[: ty - 1].copy()
            lay(a, c, OUTLINE)
            a[: ty - 1] = above


def walking_figure(look, view, anim, frame, cx=16, foot=29, size=32):
    """A figure on foot, without its outline."""
    a = np.zeros((size, size, 4), np.uint8)
    stride, bob = gait(anim, frame)
    ty = foot - 15 + bob
    hip = foot - 7
    pants = COLORS[look["pants"]]
    boots = COLORS[look["boots"]]
    top = COLORS[look["top"]]
    q = view == "q"
    if look["cape"] and view != "u":
        c = COLORS[look["cape"]]
        tube(
            a,
            [(cx + (2 if q else 0), ty + 3, 4.6), (cx + (3 if q else 0) + (stride if q else 0), foot - 5, 5.2 if not q else 4.6)],
            c,
            hi=3,
        )
    if look["robe"]:
        trim = COLORS[look["trim"]] if look["trim"] else top
        for x in ((cx - 3 - stride, cx + 2 - stride) if not q else (cx - 4 - stride, cx + 1 + stride)):
            fill(a, x - 1, foot - 1, x + 1, foot, boots[3])
        tube(a, [(cx, hip - 2, 3.6), (cx + (stride * 0.5), foot - 5, 4.7)], top, hi=4)
        for x in range(cx - 6, cx + 7):
            if a[foot - 2, x, 3] or a[foot - 3, x, 3]:
                pixel(a, x, foot - 2, trim[3 if x < cx + 2 else 2])
                pixel(a, x, foot - 1, top[1])
        fill(a, cx + 1, hip + 1, cx + 1, foot - 4, top[1])
    else:
        legs = ((cx - 2.4, -1 if q else 0, stride), (cx + 2.6, 0, -stride))
        for x, dy, o in legs:
            raised = 1 if o < 0 else 0
            X = x - (o * 1.8 if q else 0)
            tube(a, [(x, hip - 1, 2.1), (X, foot - 4 + dy - raised, 1.7)], pants, hi=4)
            tube(a, [(X, foot - 3.4 + dy - raised, 1.7), (X, foot - 1 + dy - raised, 1.6)], boots, hi=4)
            toe = 2 if q else 1
            fill(a, int(X) - toe, foot - 1 + dy - raised, int(X) + 1, foot + dy - raised, boots[2])
            pixel(a, int(X) - toe, foot - 1 + dy - raised, boots[4])
            if look["arm"] and look["pads"]:
                pixel(a, int(X) - 1, foot - 4 + dy - raised, COLORS[look["arm"]][5])
                pixel(a, int(X), foot - 4 + dy - raised, COLORS[look["arm"]][4])
        if look["skirt"]:
            raised = COLORS[look["under"]] if look.get("under") else top
            tube(a, [(cx, hip - 1, 3.4), (cx, hip + 1.6, 4.6)], raised, hi=4)
            fill(a, cx - 1, hip + 1, cx - 1, hip + 5, raised[2])
            fill(a, cx + 2, hip, cx + 2, hip + 5, raised[2])
    torso(a, look, view, cx, ty, hip, stride)
    return a


def rider_diagonal(a, look, cx, sy, nod=0):
    """Rider in the saddle at cx, sy; the near leg lies over the flank."""
    ty = sy - 10 + nod
    pants = COLORS[look["pants"]]
    boots = COLORS[look["boots"]]
    if look["cape"]:
        tube(a, [(cx + 3, ty + 3, 3.4), (cx + 7, sy + 3, 3.2)], COLORS[look["cape"]])
    torso(a, look, "q", cx, ty, sy, 0, True)
    # the near leg lies over the flank
    tube(a, [(cx + 3, sy, 2.5), (cx + 3, sy + 4, 2.2)], pants)
    tube(a, [(cx + 3, sy + 5, 1.9), (cx + 1, sy + 9, 1.7), (cx - 1, sy + 10, 1.2)], boots)
    # rein arm
    sleeve = COLORS[look["arm"] or look.get("jacket") or look["top"]]
    hand = COLORS[look["arm"]] if look["arm"] else COLORS[look["skin"]]
    tube(a, [(cx + 4, ty + 3, 2.0), (cx + 3, ty + 7, 1.8), (cx, ty + 9, 1.6)], sleeve)
    fill(a, cx - 2, ty + 8, cx, ty + 9, hand[4])
    if look["pads"]:
        tube(a, [(cx + 4.5, ty + 1.5, 2.9), (cx + 5, ty + 2.2, 2.8)], COLORS[look["pads"]])
    # weapon arm to the front
    hx, hy = cx - 8, ty + 7
    if look["weapon"] != "lance":
        saddle_weapon(a, look["weapon"], hx, hy)
    tube(a, [(cx - 5, ty + 3, 1.9), (hx, hy - 1, 1.7)], sleeve)
    fill(a, hx - 1, hy - 1, hx + 1, hy + 1, hand[4])
    pixel(a, hx + 1, hy + 1, hand[2])
    if look["pads"]:
        tube(a, [(cx - 5, ty + 1.5, 2.2), (cx - 5, ty + 2.2, 2.2)], COLORS[look["pads"]])


def rider_front(a, look, view, hy):
    """Rider from the front or back; the legs disappear behind the mount."""
    weapon = look["weapon"]
    figure = straight_figure(dict(look, weapon=None), view, 24, hy + 25, 48)
    figure[hy + 20 :] = 0
    outline(figure, OUTLINE)
    over(a, figure)
    b = np.zeros_like(a)
    side = -1 if view == "d" else 1
    hx = 24 + side * 8
    y = hy + 16
    if weapon == "lance":
        for i in range(-7, 12):
            pixel(b, int(hx + side * i * 0.35), y - i, COLORS["wood"][5])
            pixel(b, int(hx + side * i * 0.35) + 1, y - i, COLORS["wood"][2])
        X = int(hx + side * 12 * 0.35)
        for i in range(5):
            fill(b, X - (1 if 0 < i < 4 else 0), y - 16 + i, X + 1, y - 16 + i, COLORS["silver"][5 if i < 3 else 3])
    elif weapon == "axe":
        for i in range(-3, 10):
            pixel(b, int(hx + side * i * 0.4), y - i, COLORS["wood"][4])
            pixel(b, int(hx + side * i * 0.4) + 1, y - i, COLORS["wood"][2])
        X = int(hx + side * 3.5)
        for i in range(-4, 5):
            fill(
                b,
                min(X + side, X + side * (5 - abs(i) // 2)),
                y - 9 + i,
                max(X + side, X + side * (5 - abs(i) // 2)),
                y - 9 + i,
                COLORS["silver"][4 if i < 1 else 3],
            )
    else:
        for i in range(2, 13):
            x = int(hx + side * i * 0.45)
            pixel(b, x, y - i, COLORS["silver"][5])
            pixel(b, x + 1, y - i, COLORS["silver"][3])
        fill(b, hx - 2, y - 1, hx + 2, y - 1, COLORS["ochre"][4])
    outline(b, OUTLINE)
    over(a, b)
    fill(a, hx - 1, y - 1, hx + 1, y + 1, COLORS[look["arm"] or look["skin"]][4 if look["arm"] else 3])
