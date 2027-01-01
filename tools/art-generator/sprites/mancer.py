"""The nine mancer classes. The element is in the cut, cloth and colour of the clothes,
not in effects. Team colour: sash, undergarment or stole."""

from figure import layer_look
from lib import COLORS, fill, line, pixel
from shapes import tube
from traits import PARTICLES, trait

MANCER = {
    "pyromancer": layer_look(top="team", pants="soot", boots="blackarm", traits=("bare", "pyro")),
    "aeromancer": layer_look(top="t_aero", pants="cream", boots="leather", belt="team", traits=("aero",)),
    "electromancer": layer_look(
        top="team", jacket="t_electro", pants="blackarm", boots="blackarm", gloves="blackarm", belt="copper", traits=("electro",)
    ),
    "hydromancer": layer_look(top="t_hydro", pants="slate", boots="leather", gloves="cream", belt="team", traits=("hydro",)),
    "cryomancer": layer_look(top="team", jacket="t_cryo", pants="slate", boots="pelt", belt="leather", traits=("cryo",)),
    "geomancer": layer_look(top="t_geo", pants="soot", boots="leather", broad=1, gloves="stone", belt="team", traits=("bare", "geo")),
    "dendromancer": layer_look(
        top="team", jacket="t_dendro", pants="wood", boots="leather", gloves="leather", belt="leather", traits=("dendro",)
    ),
    "luxmancer": layer_look(top="lux", robe=1, traits=("lux",)),
    "umbramancer": layer_look(top="team", jacket="t_umbra", pants="blackarm", boots="blackarm", traits=("coat:t_umbra", "umbra")),
}


def skirt(a, cx, ty, hip, stride, r, h, w0, w1, hem=None, slanted=0, slit=None, up=False):
    """Panel of cloth from the hip down; slanted: the hem falls off to one side."""
    for x in range(int(cx - w1), int(cx + w1) + 1):
        t = (x - cx + w1) / (2 * w1)
        length = int(round(h + slanted * (t - 0.5) * (-1 if up else 1)))
        for k in range(length + 1):
            hw = w0 + (w1 - w0) * min(1, k / 3)
            if abs(x - cx) > hw or (slit is not None and k > 1 and abs(x - slit) < 1):
                continue
            i = 4 if x < cx - hw * 0.45 else 2 if x > cx + hw * 0.45 else 3
            pixel(a, x + (stride if k > h - 2 and h > 5 else 0), hip + k, (hem[4 if x < cx + 1 else 3] if hem and k == length else r[i]))


def coat_tails(a, cx, hip, stride, r, h, w, hem, view, slit):
    """Split skirt: each half follows its leg"""
    q = view == "q"
    middle = slit
    for side, o in ((0, stride), (1, -stride)):
        x0, x1 = (cx - w, middle - 1) if side == 0 else (middle + 1, cx + w)
        length = h - (1 if o < 0 else 0)  # a raised leg lifts the hem
        for k in range(length + 1):
            shift = int(round(-o * 1.8 * k / h)) if q else 0
            first = x0 + (1 if k == 0 and side == 0 else 0)
            last = x1 - (1 if k == 0 and side == 1 else 0)
            for x in range(first, last + 1):
                i = (4 if x <= x0 + 1 else 3) if side == 0 else (2 if x >= x1 - 1 else 3)
                pixel(a, x + shift, hip + k, hem[4 if side == 0 else 3] if hem and k == length else r[i])
            if side == 1 and k <= 1:
                pixel(a, middle, hip + k, r[2])
            elif side == 1 and not (q and stride):
                pixel(a, middle, hip + k, r[0])


def sash(a, cx, hip, mid, up, length=4, r=None):
    """Sash around the hip, l the length of the end that hangs down."""
    end = cx + 4 if mid == cx else cx + 2  # in the diagonal view the near arm stays free
    r = r or COLORS["team"]
    fill(a, cx - 4, hip - 2, end, hip - 1, r[3])
    fill(a, cx - 4, hip - 2, cx - 2, hip - 2, r[5])
    fill(a, end - 1, hip - 1, end, hip - 1, r[2])
    x = mid + 1 if not up else cx - 2
    if length:
        fill(a, x, hip, x + 1, hip + length, r[3])
        fill(a, x + 1, hip, x + 1, hip + length, r[2])


def hands(a, ty, arms):
    """The hands always lie over the cloth."""
    skin = COLORS["skin_tone"]
    for x, o in arms:
        x, y = int(round(x)), ty + 7 + (o > 0)
        fill(a, x - 1, y, x + 1, y + 1, skin[4])
        pixel(a, x + 1, y + 1, skin[2])


def spark(a, cx, ty, x, y, color, alpha=255):
    """One pixel beside the figure, never on it."""
    x, y = int(cx + x), int(ty + y)
    if 0 <= x < 48 and 0 <= y < 48 and a[y, x, 3] == 0:
        pixel(a, x, y, color, alpha)


@trait("pyro")
def pyro(a, cx, ty, hip, seat, mid, up, arms, below, frame, **_):
    """Smith: heavy, singed leather apron, forge gloves, hammer."""
    r = COLORS["soot"]
    if up:
        line(a, cx - 3, ty + 1, cx + 3, hip - 1, r[3])
        line(a, cx + 3, ty + 1, cx - 3, hip - 1, r[3])
        fill(a, cx - 1, hip - 1, cx, hip + 3, r[3])
        pixel(a, cx - 2, hip + 1, r[3])
        pixel(a, cx + 1, hip + 1, r[3])
    else:
        for y in range(ty + 2, below + 1):
            hw = 2 if y < ty + 5 else 3 if y < hip else 4
            for x in range(mid - hw, mid + hw + 1):
                pixel(a, x, y, r[4 if x == mid - hw else 2 if x >= mid + hw - 1 else 3])
        fill(a, mid - 2, ty, mid - 2, ty + 1, r[3])
        fill(a, mid + 2, ty, mid + 2, ty + 1, r[3])
        fill(a, mid - 3, hip - 1, mid + 3, hip - 1, r[1])
        fill(a, mid - 1, ty + 3, mid + 1, ty + 3, r[5])
        if not seat:
            for i, x in enumerate(range(mid - 4, mid + 5)):  # glowing hem
                pixel(a, x, below, COLORS["fire"][[3, 2, 4, 2, 3, 1, 4, 2, 3][(i + frame) % 9]])
                if i % 3 == 1:
                    pixel(a, x, below - 1, COLORS["fire"][1])
            for x, y in ((-2, 3), (2, 1), (0, 5)):
                pixel(a, mid + x, hip + y - 1, r[1])
    for x, o in arms:
        tube(a, [(x, ty + 6, 1.9), (x, ty + 7.6, 1.8)], COLORS["leather"])
        fill(a, int(x) - 1, ty + 5, int(x) + 1, ty + 5, COLORS["leather"][5])
    if not seat:
        hx = cx + 5 if not up else cx - 6
        fill(a, hx, hip, hx, hip + 5, COLORS["wood"][4])
        fill(a, hx - 1, hip - 1, hx + 2, hip + 1, COLORS["iron"][4])
        fill(a, hx - 1, hip - 1, hx + 2, hip - 1, COLORS["iron"][5])


@trait("aero")
def aero(a, cx, ty, hip, stride, seat, mid, q, up, arms, **_):
    """Light and wide: shawl over one side, open sleeves, two long panels."""
    r = COLORS["t_aero"]
    if not seat:
        skirt(a, cx, ty, hip, 0, r, 6, 3.6, 6.4 if q and stride > 0 else 5, slit=mid + 1 if not up else None, up=up)
    for x, o in arms:
        tube(a, [(x, ty + 3, 1.8), (x - (0.4 if x < cx else -0.4), ty + 6, 2.3)], r, hi=5)
        fill(a, int(x) - 1, ty + 8, int(x) + 1, ty + 8, r[1])
    for k in range(6):  # shawl laid diagonally
        x0, x1 = (cx - 5, cx + 4 - k) if not up else (cx - 4 + k, cx + 5)
        if x1 >= x0:
            fill(a, x0, ty + k, x1, ty + k, r[5 if k < 2 else 4])
        pixel(a, x1 if not up else x0, ty + k, r[1])
    sash(a, cx, hip, mid, up, 5)
    if not seat:
        hands(a, ty + 1, arms[1:] if q else arms)


@trait("electro")
def electro(a, view, cx, ty, hip, stride, seat, mid, q, up, arms, **_):
    """Tight and angular: short skirt with a stand-up collar and a slanted copper button strip."""
    team = COLORS["team"]
    r = COLORS["t_electro"]
    c = COLORS["copper"]
    if not up:
        fill(a, mid - 2, ty + 1, mid + 2, hip - 2, r[3])
        fill(a, mid - 2, ty + 1, mid - 1, hip - 2, r[4])
        for k, x in enumerate((2, 2, 1, 1, 0, 0, -1, -1)):
            y = ty + 1 + k
            if y < hip - 1:
                pixel(a, mid + x, y, c[4])
                pixel(a, mid + x + 1, y, team[3])
                pixel(a, mid + x + 2, y, team[2])
    else:
        fill(a, cx, ty + 2, cx, hip - 2, c[2])
    fill(a, cx - 3, ty - 1, cx + 3, ty, r[2])
    fill(a, cx - 3, ty - 1, cx + 3, ty - 1, c[4])
    if not seat:
        coat_tails(a, cx, hip, stride, r, 2, 4, c, view, mid)
    for x, o in arms:
        fill(a, int(x) - 1, ty + 5, int(x) + 1, ty + 5, c[4])
        pixel(a, int(x) + 1, ty + 5, c[2])
    fill(a, cx - 3, hip - 1, cx + (2 if q else 3), hip - 1, c[3])
    if not up:
        pixel(a, mid, hip - 1, COLORS["ochre"][5])
    if not seat:
        hands(a, ty, arms[1:] if q else arms)


@trait("hydro")
def hydro(a, view, cx, ty, hip, stride, seat, mid, q, up, arms, **_):
    """Short wrap jacket, open at the front, trousers and boots below."""
    r = COLORS["t_hydro"]
    c = COLORS["cream"]
    if not seat:
        coat_tails(a, cx, hip, stride, r, 3, 4, c, view, mid)
    if not up:
        for k in range(6):
            pixel(a, mid - 3 + k, ty + 1 + k, c[4])
        for k in range(2):
            pixel(a, mid + 3 - k, ty + 1 + k, c[3])
    else:
        fill(a, cx - 3, ty, cx + 3, ty, c[4])
    sash(a, cx, hip, mid, up, 0)
    for x, o in arms:
        fill(a, int(x) - 1, ty + 5, int(x) + 1, ty + 6, c[4])
        fill(a, int(x) + 1, ty + 5, int(x) + 1, ty + 6, c[3])
    if not seat:
        hands(a, ty, arms[1:] if q else arms)


@trait("cryo")
def cryo(a, view, cx, ty, hip, stride, seat, mid, q, up, arms, **_):
    """Thick quilted coat with fur at collar, sleeves and hem."""
    r = COLORS["t_cryo"]
    w = COLORS["pelt"]
    if not seat:
        coat_tails(a, cx, hip, stride, r, 4, 5, w, view, mid)
    if up:
        fill(a, cx - 4, ty + 5, cx + 4, ty + 5, r[2])
    tube(a, [(cx - 3.6, ty + 0.4, 1.4), (cx, ty + 1, 1.3), (cx + 3.6, ty + 0.4, 1.5)], w)
    for x, o in arms:
        fill(a, int(x) - 1, ty + 5, int(x) + 1, ty + 6, w[4])
        pixel(a, int(x) + 1, ty + 6, w[1])
    fill(a, cx - 4, hip - 1, cx + (2 if q else 4), hip - 1, COLORS["leather"][3])
    if not seat:
        hands(a, ty, arms[1:] if q else arms)


@trait("geo")
def geo(a, view, cx, ty, hip, stride, seat, mid, q, up, arms, **_):
    """Heavy and straight: vest with a broad shoulder hem, two layers of skirt."""
    r = COLORS["t_geo"]
    if not seat:
        coat_tails(a, cx, hip, stride, r, 4, 5, COLORS["soot"], view, mid)
    tube(a, [(cx - 4.6, ty + 1.6, 2.2), (cx, ty + 1, 1.8), (cx + 4.6, ty + 1.6, 2.4)], COLORS["stone"])  # shoulder layer of grey felt
    if not up:
        fill(a, mid - 1, ty, mid + 1, ty + 1, r[5])
        pixel(a, mid, ty + 2, r[5])
    sash(a, cx, hip, mid, up, 0)
    if not up:
        fill(a, mid - 1, hip - 2, mid + 1, hip - 1, COLORS["stone"][4])
    if not seat:
        hands(a, ty, arms[1:] if q else arms)


@trait("dendro")
def dendro(a, view, cx, ty, hip, stride, seat, mid, q, up, arms, **_):
    """Forest garb: short shoulder collar with a jagged edge, bast belt."""
    r = COLORS["t_dendro"]
    if not seat:
        coat_tails(a, cx, hip, stride, r, 3, 4, COLORS["wood"], view, mid)
    for x in range(cx - 6, cx + 7):
        h = 4 + [1, 0, -1, 0][(x - cx) % 4] - (abs(x - cx) > 5)
        for k in range(h):
            pixel(a, x, ty + k, r[5 if k == 0 and x < cx + 2 else 4 if x < cx - 1 else 3 if x < cx + 4 else 2])
        pixel(a, x, ty + h, r[1])
    if not up:
        fill(a, mid - 1, ty, mid + 1, ty, r[1])
        fill(a, mid, ty + 1, mid, ty + 2, COLORS["wood"][5])
    fill(a, cx - 4, hip - 1, cx + (2 if q else 4), hip - 1, COLORS["leather"][4])
    if not seat:
        hands(a, ty, arms[1:] if q else arms)


@trait("lux")
def lux(a, cx, ty, hip, seat, mid, up, arms, **_):
    """Plain long robe, wide sleeves, stole in the team colour."""
    team = COLORS["team"]
    l = COLORS["lux"]
    for x, o in arms:
        tube(a, [(x, ty + 3, 1.8), (x, ty + 6, 2.2)], l)
        fill(a, int(x) - 1, ty + 8, int(x) + 1, ty + 8, COLORS["ochre"][4])
    if not up:
        for x in (mid - 3, mid + 2):
            fill(a, x, ty + 1, x + 1, hip + (4 if not seat else 0), team[4 if x < mid else 3])
            if not seat:
                fill(a, x, hip + 4, x + 1, hip + 4, COLORS["ochre"][4])
    else:
        for k in range(4):
            fill(a, cx - 4 + k, ty + k, cx + 4 - k, ty + k, team[3 if k < 3 else 2])


@trait("umbra")
def umbra(a, cx, ty, mid, up, arms, **_):
    """Oversized long coat with a high collar."""
    r = COLORS["t_umbra"]
    raised = COLORS["umbra"]
    for x, o in arms:
        tube(a, [(x, ty + 3, 2), (x, ty + 7, 2.1)], r, hi=4)
    fill(a, cx - 4, ty - 1, cx + 4, ty + 1, r[3])
    fill(a, cx - 4, ty - 1, cx - 1, ty - 1, r[4])
    fill(a, cx + 3, ty - 1, cx + 4, ty + 1, r[1])
    if not up:
        fill(a, mid - 1, ty - 1, mid + 1, ty + 1, raised[2])
        pixel(a, mid - 3, ty, raised[5])
        pixel(a, mid + 3, ty, raised[5])


@trait("pyro", layer=PARTICLES)
def embers(a, cx, ty, frame, **_):
    """Sparks rise and cool."""
    for i, (x, y) in enumerate(((-9, 12), (9, 11), (8, 4), (-10, 6))):
        k = (frame + i) % 4
        spark(a, cx, ty, x, y - 2 * k, COLORS["fire"][5 - k])


@trait("aero", layer=PARTICLES)
def wind(a, cx, ty, frame, **_):
    """Short streaks of wind drift past horizontally."""
    for i, (x, y) in enumerate(((7, 4), (-13, 1), (6, 12))):
        k = (frame + i) % 4
        if k < 3:
            for j in range(3):
                spark(a, cx, ty, x + k * 2 + j, y - (j == 2), COLORS["aero"][5 if j else 4], 230)


@trait("electro", layer=PARTICLES)
def discharge(a, cx, ty, frame, **_):
    """Tiny discharge, jumps from place to place."""
    x, y, g = ((8, 2, 1), (-10, 13, -1), (8, 10, 1), (-10, 0, -1))[frame]
    for ox, oy, c in ((0, 0, 5), (1, 1, 4), (0, 2, 5), (1, 3, 4))[: 4 if frame % 2 == 0 else 3]:
        spark(a, cx, ty, x + ox * g, y + oy, COLORS["electro"][c])


@trait("hydro", layer=PARTICLES)
def drops(a, cx, ty, frame, **_):
    """Drops fall, two pixels tall each."""
    for i, (x, y) in enumerate(((8, 2), (-9, 10), (10, 7))):
        k = (frame + i) % 4
        Y = y + [0, 1, 3, 5][k]
        if k < 3:
            spark(a, cx, ty, x, Y - 1, (188, 228, 240))
        spark(a, cx, ty, x, Y, (74, 150, 196))


@trait("cryo", layer=PARTICLES)
def snow(a, cx, ty, frame, **_):
    """Snow sinks slowly and sways."""
    white = COLORS["white"][5]
    for i, (x, y) in enumerate(((-9, 0), (9, 2), (-10, 11), (8, 9))):
        k = (frame + i) % 4
        spark(a, cx, ty, x + (k in (1, 2)), y + k, white if i % 2 else COLORS["cold"][5])


@trait("geo", layer=PARTICLES)
def pebbles(a, cx, ty, frame, **_):
    """Pebbles hop close to the ground."""
    for i, (x, y) in enumerate(((-9, 14), (8, 14), (10, 13))):
        k = (frame + i) % 4
        spark(a, cx, ty, x, y - [0, 2, 3, 1][k], COLORS["geo"][5 if i % 2 else 4])
        if i == 1:
            spark(a, cx, ty, x + 1, y - [0, 2, 3, 1][k], COLORS["geo"][3])


@trait("dendro", layer=PARTICLES)
def leaves(a, cx, ty, frame, **_):
    """Small leaves sail down at a slant."""
    for i, (x, y) in enumerate(((7, 2), (-11, 9), (9, 9))):
        k = (frame + i) % 4
        X_ = x + [0, 1, 2, 1][k]
        Y = y + k
        spark(a, cx, ty, X_, Y, (206, 224, 124))
        spark(a, cx, ty, X_ + (1 if k % 2 else -1), Y + (k % 2), COLORS["leaf"][2])


@trait("lux", layer=PARTICLES)
def motes(a, cx, ty, frame, **_):
    """Motes of light flare up and fade."""
    white = COLORS["white"][5]
    for i, (x, y) in enumerate(((-10, 1), (9, 4), (-9, 13), (9, 12))):
        k = (frame + i) % 4
        if k < 3:
            spark(a, cx, ty, x, y, white)
        if k == 1:
            for raised, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                spark(a, cx, ty, x + raised, y + v, COLORS["lux"][4], 200)


@trait("umbra", layer=PARTICLES)
def shreds(a, cx, ty, frame, **_):
    """Dark shreds come loose from the hem."""
    for i, (x, y) in enumerate(((-9, 14), (8, 13), (9, 7), (-10, 8))):
        k = (frame + i) % 4
        spark(a, cx, ty, x + (k == 2), y - k * 2, COLORS["umbra"][[2, 3, 4, 4][k]], [255, 255, 220, 150][k])
        if k < 2:
            spark(a, cx, ty, x, y - k * 2 - 1, COLORS["umbra"][3])
