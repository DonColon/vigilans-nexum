"""Building blocks of the art generator: colours and how pixels get into a picture.

A picture is a numpy array of rows, columns and RGBA. A ramp is six colours from dark to bright, with cool shadows and
warm highlights. The letters mean the same everywhere: a the picture drawn on, b a part that is laid onto it, r a ramp,
c a colour or its place in a ramp, x y a pixel, w h width and height, cx cy a centre, hw half a width, t a share from
0 to 1, dx dy an offset, i j k counters.
"""

import random

import numpy as np
from PIL import Image

TILE = 24


def rgb(code):
    return tuple(int(code[i : i + 2], 16) for i in (0, 2, 4))


def ramp(codes):
    return [rgb(code) for code in codes.split()]


COLORS = dict(
    grass=ramp("2b3f38 3a5641 4d6d48 668553 839c60 a4b577"),
    grassdry=ramp("4a4634 686044 877b52 a49563 bfae78 d6c794"),
    leaf=ramp("1f332f 2c4a3a 3f6343 587d4b 789757 9db36c"),
    olive=ramp("2f3b35 435144 5c6b52 788663 97a37a b6be95"),
    pine=ramp("1a2b30 243d3d 325349 456b55 5f8463 84a27c"),
    mist=ramp("1f2a35 2c3b46 3d5057 53686a 6d8380 8da19a"),
    autumn=ramp("45292a 6b3a2e 93522f b57039 cf9250 e2b673"),
    dead=ramp("2a2328 3f353a 584a4a 74625c 917d70 ae9a88"),
    dirt=ramp("3f3131 5a4539 785d46 977859 b39570 cbb08a"),
    sand=ramp("7d5f4a a07d58 c09d6d d6b782 e5cd9c f1e0b8"),
    snow=ramp("6d7f99 92a5b8 b6c6d1 d2dde2 e6edee f6f8f5"),
    water=ramp("1d3347 27485e 356177 4b7d8e 74a3a8 b5d0c8"),
    sea=ramp("19304a 1f4562 2c607c 407f94 6ba6ac b9d8cd"),
    swamp=ramp("1f2b2c 2c3d38 3e5146 556852 728263 98a27e"),
    cobble=ramp("46404a 625a60 7f7573 9c9088 b8ab9d d0c5b3"),
    stone=ramp("34343f 4c4e59 696c73 888b8c a7a9a4 c6c6bb"),
    dark=ramp("1f1f2a 2f303c 434550 5a5c65 757779 949591"),
    marble=ramp("7a7480 a09a9e c2bbb6 dad4c9 ebe6da f8f5ea"),
    cold=ramp("5a6478 838ea1 aab4c2 c8d0d8 dfe4e8 f3f5f5"),
    plaster=ramp("7c5a4a a37b5c c39c70 d8b888 e7cfa4 f3e3c1"),
    cream=ramp("83705f a99579 c8b694 ddcfaf ebe1c6 f6f0dc"),
    terra=ramp("4f2a2c 74392f 9a4d37 b96845 d08a5d e2ad7e"),
    slate=ramp("232b3d 32405a 465a76 5f7690 8094a6 a8b6bd"),
    black=ramp("15151e 21222d 31323f 464753 5f606a 7f7f84"),
    thatch=ramp("4d3b2e 6c5338 8d7045 aa8c57 c4a970 d9c48f"),
    wood=ramp("2f2224 4a342d 684a38 866347 a37f5b bf9d77"),
    plank=ramp("3d2c2a 5a4034 795842 977354 b38f6b cbab88"),
    red=ramp("3f1a26 65232d 8d3236 b04a44 c96e5c dd9a80"),
    blue=ramp("1b2342 26355f 354d80 4c6b9d 7090b6 a0b7cd"),
    green=ramp("1d3530 2a4f40 3c6c4f 578a60 7fa87a adc79f"),
    purple=ramp("241b38 382a55 513f74 705a92 947fae b9a8c9"),
    ochre=ramp("5a4029 7f5c33 a37a42 c09757 d3b173 e4cc98"),
    iron=ramp("25252f 3a3c49 565a66 787d86 9da2a5 c9ccc8"),
    fire=ramp("6b1f22 a8362a d9622f ee9742 f8c867 fdf0b4"),
    gold=ramp("8a5a1c c2891f f0b92e ffd95a ffec96 fffbe0"),  # ONLY for the Nexus and its bond
    umbra=ramp("0c0a14 17122a 2a1d47 47306e 6f4c98 a585c4"),
    void=ramp("0b0b18 13142a 1e2140 2e3459 4a5279 7a83a5"),
    ash=ramp("17161d 24232b 35333b 4a474d 635f62 827d7c"),
    glow=ramp("6f5c4a 9b8461 c4ab7c dfcb9b f0e2bb fbf5dd"),
    skin=ramp("6b3f3a 9c6350 c98d6d e3b18c f2cfab f9e4c9"),
)
# The seeds decide every scattered pixel. These names were translated after the art was made, their seeds were not.
SEEDS = {
    "adolla_landscape": "adolla_landschaft",
    "athea_colosseum": "athea_kolosseum",
    "bellum_marketplace": "bellum_marktplatz",
    "emira_imperial_palace": "emira_kaiserpalast",
    "eravan_fortress": "eravan_festung",
    "island_of_the_dajjal": "insel_des_dajjal",
    "kala_harbor": "kala_hafen",
    "sea_battle": "seeschlacht",
    "solmare_oasis": "solmare_oase",
    "temple_light_guardians": "tempel_lichtwaechter",
    "velinor_mist_forest": "velinor_nebelwald",
    "fortress": "festung",
    "ruin": "ruine",
    "village": "dorf",
}


def seed(key):
    if isinstance(key, tuple):
        return tuple(map(seed, key))
    return SEEDS.get(key, key) if isinstance(key, str) else key


def rng(*key):
    """Random numbers that are the same in every run, seeded by the names given."""
    return random.Random(repr(seed(key)))


def fill(a, x0, y0, x1, y1, c, alpha=255):
    """Rectangle, both corners included."""
    h, w = a.shape[:2]
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(w - 1, x1), min(h - 1, y1)
    if x1 >= x0 and y1 >= y0:
        a[y0 : y1 + 1, x0 : x1 + 1] = (*c, alpha)


def pixel(a, x, y, c, alpha=255):
    if 0 <= x < a.shape[1] and 0 <= y < a.shape[0]:
        a[y, x] = (*c, alpha)


def line(a, x0, y0, x1, y1, c):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        pixel(a, round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), c)


def over(a, b, x=0, y=0):
    """Blends b onto a, its upper left corner at x, y."""
    left, top = max(0, -x), max(0, -y)
    right, bottom = min(b.shape[1], a.shape[1] - x), min(b.shape[0], a.shape[0] - y)
    if right <= left or bottom <= top:
        return
    source = b[top:bottom, left:right].astype(np.int32)
    target = a[y + top : y + bottom, x + left : x + right]
    below = target.astype(np.int32)
    alpha, rest = source[..., 3:4], 255 - source[..., 3:4]
    total = alpha + below[..., 3:4] * rest // 255
    color = (source[..., :3] * alpha + below[..., :3] * below[..., 3:4] * rest // 255) // np.maximum(total, 1)
    target[..., :3] = np.clip(np.where(total > 0, color, 0), 0, 255)
    target[..., 3:4] = np.clip(total, 0, 255)


def shadow(a, cx, cy, rx, ry, alpha=80):
    """Elliptic shadow on the ground, only where nothing is drawn yet."""
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 and a[y, x, 3] == 0:
                a[y, x] = (24, 20, 40, alpha)


def around(mask):
    """The pixels right beside a mask."""
    ring = np.zeros_like(mask)
    ring[1:] |= mask[:-1]
    ring[:-1] |= mask[1:]
    ring[:, 1:] |= mask[:, :-1]
    ring[:, :-1] |= mask[:, 1:]
    return ring & ~mask


def outline(a, c):
    """Line of one pixel around everything opaque -> the same picture."""
    a[around(a[..., 3] > 200)] = (*c, 255)
    return a


def scale(a, k):
    """Enlarged by whole pixels, as an image."""
    return Image.fromarray(np.repeat(np.repeat(a, k, 0), k, 1))


def save_png(a, path):
    """Writes a picture with a palette when 256 colours are enough, which is much smaller. Every visible pixel stays exact."""
    a = np.where(a[..., 3:] > 0, a, 0).astype(np.uint8)
    # Read as numbers with alpha on top, so the see-through colours come first and only they need an alpha entry.
    colors, places = np.unique(a.reshape(-1, 4).copy().view("<u4"), return_inverse=True)
    if len(colors) > 256:
        Image.fromarray(a).save(path, optimize=True)
        return
    palette = colors.view(np.uint8).reshape(-1, 4)
    image = Image.fromarray(places.reshape(a.shape[:2]).astype(np.uint8))
    image.putpalette(palette[:, :3].tobytes())
    image.save(path, optimize=True, transparency=palette[palette[:, 3] < 255, 3].tobytes())
