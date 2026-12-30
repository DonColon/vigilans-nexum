"""What a body wears beyond its cut: straps, quivers, coats. One function per trait, registered by name.
The letters: cx centre, ty top of the torso, mid middle of the chest, q seen diagonally, up seen from behind, broad how much wider than usual.
"""

from lib import COLORS, fill, line, pixel
from shapes import tube

WORN = {}  # drawn on the body
BEHIND = {}  # drawn first, the body covers it
PARTICLES = {}  # drawn after the outline, on foot only


def trait(*names, layer=WORN):
    """Registers a drawing under the name a look lists in `traits`. It takes the values it needs, see wear()."""

    def register(draw):
        for name in names:
            if name in layer:
                raise ValueError(f"{name} is defined twice")
            layer[name] = draw
        return draw

    return register


def wear(layer, a, look, view, cx, ty, hip, foot, stride=0, frame=0, seat=False):
    """Draws the traits of a look that belong to a layer. A trait "name:color" hands the colour on as `key`."""
    q, up = view == "q", view == "u"
    broad = 0.6 if look["broad"] else 0
    values = dict(look=look, view=view, cx=cx, ty=ty, hip=hip, foot=foot, stride=stride, frame=frame, seat=seat, q=q, up=up, broad=broad)
    values["mid"] = cx - 2 if q else cx
    values["arms"] = ((cx - 6, stride), (cx + 4 if q else cx + 6, -stride))
    values["below"] = hip if seat else foot - 3
    values["shoulders"] = ((cx - 5.4 - broad, 2.3), (cx + 4.9 + broad, 2.9)) if q else ((cx - 5.4 - broad, 2.6), (cx + 5.4 + broad, 2.6))
    for entry in look["traits"]:
        name, _, key = entry.partition(":")
        if name in layer:
            layer[name](a, name=name, key=key, **values)


def quiver(a, x, ty):
    tube(a, [(x - 1, ty + 8, 2), (x + 2, ty + 1, 2.2)], COLORS["leather"])
    for i in range(3):
        pixel(a, x + 1 + i, ty - 3, COLORS["cream"][5])
        pixel(a, x + 1 + i, ty - 2, COLORS["red"][3])
        pixel(a, x + 1 + i, ty - 1, COLORS["cream"][3])


@trait("quiver", layer=BEHIND)
def quiver_beside(a, cx, ty, up, **_):
    if not up:
        quiver(a, cx + 5, ty)


@trait("bare")
def bare(a, look, cx, ty, stride, q, **_):
    """Sleeveless: upper arms in the skin colour."""
    skin = COLORS["skin_tone"]
    for x, o in (((cx - 6, stride), (cx + 4, -stride)) if q else ((cx - 6, stride), (cx + 6, -stride))):
        broad = 0.5 if look["broad"] else 0
        x += broad if x > cx else -broad
        tube(a, [(x, ty + 3, 1.7 + broad), (x, ty + 5 + o * 0.4, 1.6 + broad)], skin)
        if look.get("gloves"):
            h = COLORS[look["gloves"]]
            tube(
                a,
                [
                    (x, ty + 6 + o * 0.4, 1.5 + broad),
                    (x, ty + 6.4 + o * 0.4, 1.5 + broad),
                ],
                h,
            )
    if look["pads"]:
        r = COLORS[look["pads"]]
        for x, radius in (((cx - 5.2, 2.3), (cx + 4.8, 2.9)) if q else ((cx - 5.3, 2.6), (cx + 5.3, 2.6))):
            tube(a, [(x, ty + 1.4, radius), (x, ty + 1.8, radius)], r)


@trait("bandages")
def bandages(a, cx, ty, q, **_):
    for x in ((cx - 6, cx + 4) if q else (cx - 6, cx + 6)):
        fill(a, int(x) - 1, ty + 5, int(x) + 1, ty + 6, COLORS["cream"][4])
        pixel(a, int(x), ty + 5, COLORS["cream"][2])


@trait("sash")
def sash(a, cx, hip, mid, up, **_):
    r = COLORS["team2"]
    fill(a, cx - 3, hip - 2, cx + 3, hip - 1, r[3])
    fill(a, cx - 3, hip - 2, cx - 1, hip - 2, r[5])
    if not up:
        fill(a, mid + 1, hip, mid + 2, hip + 4, r[3])
        fill(a, mid + 2, hip, mid + 2, hip + 4, r[2])
    else:
        fill(a, cx, hip, cx + 1, hip + 4, r[3])


@trait("quiver")
def worn_quiver(a, cx, ty, hip, mid, up, **_):
    if up:
        quiver(a, cx, ty + 1)
    else:
        line(a, mid - 3, ty + 1, mid + 3, hip - 2, COLORS["leather"][3])


@trait("neckerchief")
def neckerchief(a, cx, ty, stride, q, up, **_):
    r = COLORS["team"]
    fill(a, cx - 3, ty - 1, cx + 3, ty, r[3])
    fill(a, cx - 3, ty - 1, cx - 1, ty - 1, r[4])
    fill(a, cx - 2, ty + 1, cx + 1, ty + 1, r[2])
    if up:
        fill(a, cx + 1, ty + 1, cx + 2, ty + 6 - stride, r[3])
        pixel(a, cx + 2, ty + 7 - stride, r[2])
    elif q:
        fill(a, cx + 4, ty, cx + 6, ty + 1, r[3])
        fill(a, cx + 6, ty + 2, cx + 7, ty + 4, r[2])


@trait("pouches")
def pouches(a, cx, hip, **_):
    for x in (cx - 4, cx + 2):
        fill(a, x, hip - 1, x + 2, hip + 1, COLORS["leather"][3])
        fill(a, x, hip - 1, x + 2, hip - 1, COLORS["leather"][5])
        pixel(a, x + 2, hip + 1, COLORS["leather"][1])


@trait("cartridges")
def cartridges(a, cx, ty, hip, mid, up, **_):
    for i in range(7):
        x, y = (mid - 3 + i, ty + 1 + i) if not up else (cx + 3 - i, ty + 1 + i)
        pixel(a, x, y, COLORS["leather"][3])
        pixel(a, x, y + 1, COLORS["leather"][2])
        if i % 2 == 0:
            pixel(a, x, y, COLORS["ochre"][4])
    if not up:
        fill(a, cx + 2, hip - 1, cx + 5, hip + 2, COLORS["leather"][2])
        fill(a, cx + 2, hip - 1, cx + 5, hip - 1, COLORS["leather"][4])


@trait("chain")
def chain(a, cx, ty, hip, mid, up, **_):
    silver = COLORS["silver"]
    for i in range(9):
        x, y = (mid - 4 + i, ty + 2 + i * 2 // 3) if not up else (cx + 4 - i, ty + 2 + i * 2 // 3)
        pixel(a, x, y, silver[4 if i % 2 else 2])
        pixel(a, x, y + 1, silver[1])
    for i in range(4):
        pixel(a, cx + 4, hip + i, silver[4 if i % 2 else 2])


@trait("coat")
def coat(a, look, cx, hip, stride, seat, up, key, **_):
    """Long coat skirt."""
    if not seat and not (up and look["cape"]):
        r = COLORS[key]
        if up:
            tube(a, [(cx, hip - 1, 3.6), (cx, hip + 3, 4.4)], r, hi=4)
            fill(a, cx, hip + 1, cx, hip + 6, r[1])
        else:
            for x, o in ((cx - 4, stride * 0.5), (cx + 3.5, -stride * 0.5)):
                tube(a, [(x, hip - 1, 1.6), (x - o, hip + 3.6, 1.9)], r, hi=4)


@trait("coat_skirt")
def coat_skirt(a, look, cx, hip, stride, seat, up, key, **_):
    if not seat:
        # split skirt, the legs stay visible
        r = COLORS[key]
        halves = [(cx - 3.6, stride * 0.6, 2), (cx + 3.4, -stride * 0.6, 2.2)]
        if up:
            halves = [(cx - 2.2, stride * 0.5, 2.4), (cx + 2.2, -stride * 0.5, 2.4)]
        for x, o, w in halves:
            tube(a, [(x, hip - 1, 1.5), (x - o, hip + 2.6, w * 0.85)], r, hi=4)
            if look["arm"]:
                fill(a, int(x - o - 1), hip + 4, int(x - o + 1), hip + 4, COLORS["ochre"][3])


@trait("mail_shirt")
def mail_shirt(a, cx, ty, hip, seat, mid, up, **_):
    silver = COLORS["silver"]
    for y in range(ty + 3, hip - 2):
        for x in range(mid - 2, mid + 3):
            if not up and a[y, x, 3]:
                pixel(a, x, y, silver[4] if (x + y) % 2 else silver[1])
    for x in range(cx - 4, cx + 5):
        if a[hip + 1, x, 3] and not seat and not up:
            pixel(a, x, hip, silver[3] if x % 2 else silver[1])
            pixel(a, x, hip + 1, silver[1] if x % 2 else silver[3])


@trait("fur_collar")
def fur_collar(a, cx, ty, **_):
    r = COLORS["fur"]
    tube(a, [(cx - 5, ty + 0.5, 1.9), (cx, ty + 1, 1.6), (cx + 5, ty + 0.5, 2.1)], r)
    for x in range(cx - 5, cx + 6, 2):
        pixel(a, x, ty + 2 + (x % 2), r[1])


@trait("gauntlet")
def gauntlet(a, cx, ty, q, **_):
    silver = COLORS["silver"]
    for x in ((cx - 6, cx + 4) if q else (cx - 6, cx + 6)):
        fill(a, int(x) - 1, ty + 4, int(x) + 1, ty + 4, silver[5])


@trait("thread")
def thread(a, cx, ty, mid, up, **_):
    """Bright gold: Dardan carries the Nexus."""
    gold = COLORS["gold"]
    if up:
        for i in range(10):
            pixel(a, cx + 3 - i // 2, ty + 3 + i, gold[4 if i % 3 else 5])
    else:
        for i in range(7):
            pixel(a, mid - 3 + i, ty + 2 + [0, 1, 1, 2, 3, 3, 4][i], gold[4 if i % 3 else 5])


@trait("cape_hem")
def cape_hem(a, look, view, cx, ty, hip, foot, seat, key, **_):
    if look["cape"] and not seat and view != "d":
        c = [tuple(v) for v in COLORS[look["cape"]]]
        t = COLORS[key]
        for x in range(cx - 8, cx + 12):
            ys = [y for y in range(ty, foot + 1) if a[y, x, 3] > 0 and tuple(int(v) for v in a[y, x, :3]) in c]
            if ys and ys[-1] > hip + 1:
                pixel(a, x, ys[-1], t[4 if x < cx + 2 else 2])


@trait("sash_red", layer=BEHIND)
def red_sash(a, cx, hip, stride, up, **_):
    if not up:
        tube(a, [(cx + 4, hip - 1, 1.6), (cx + 8 - stride, hip + 4, 1.5), (cx + 9 - stride, hip + 7, 1)], COLORS["bloodred"])
