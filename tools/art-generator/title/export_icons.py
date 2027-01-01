"""Draws the icons of the game from its emblem into src/assets/icons, and a preview to output/.

The icons of the browser tab are the bare emblem, drawn anew for each size. The icons of the installed game stand on a
tile in the blue of the night sky, and are enlarged by whole pixels. They come in three kinds, named by their purpose in
src/assets/manifest.json: "any" is shown as it is, "maskable" is cut to the shape of the system, and of "monochrome" the
system takes the shape only and colours it itself.

Run: python tools/art-generator/title/export_icons.py  (needs numpy and Pillow, see ../README.md)
"""

import os

import numpy as np
from PIL import Image

from emblem import emblem, NIGHT  # first, because it makes lib.py known
from lib import fill, over, ramp, rgb, save_png

HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = os.path.join(HERE, "..", "..", "..", "src", "assets", "icons")
PREVIEW = os.path.join(HERE, "output")
SKY = ramp("141938 1b2249 262d5b 373a6e")
TABS = (16, 32, 48)
# A mask may cut everything outside a circle of 80 percent. This share keeps the tips of the emblem inside it.
SAFE = 0.56


def tab(size):
    """The emblem with a dark rim, so that it stands out on light and on dark tabs."""
    return emblem(size - 2, 1, 1)


def tile(side, rounded, share=0.7):
    """The emblem on the night sky. Corners are cut only where the system does not do it."""
    a = np.zeros((side, side, 4), np.uint8)
    for y in range(side):
        fill(a, 0, y, side - 1, y, SKY[min(3, y * 4 // side)])
    sign = emblem(round(side * share), 4, 2)
    over(a, sign, (side - sign.shape[0]) // 2, (side - sign.shape[0]) // 2)
    if rounded:
        r = side // 8
        for y in range(side):
            for x in range(side):
                dx, dy = max(r - x - 0.5, x + 0.5 - side + r, 0), max(r - y - 0.5, y + 0.5 - side + r, 0)
                if dx * dx + dy * dy > r * r:
                    a[y, x] = 0
    return a


def shape(side):
    """The emblem in plain white. Its dark lines are left open, so that star and strokes stay apart."""
    a, sign = np.zeros((side, side, 4), np.uint8), emblem(round(side * SAFE), 4, 1)
    sign[(sign[..., :3] == NIGHT).all(-1)] = 0
    sign[sign[..., 3] > 0] = 255
    over(a, sign, (side - sign.shape[0]) // 2, (side - sign.shape[0]) // 2)
    return a


def enlarged(a, k):
    return np.repeat(np.repeat(a, k, 0), k, 1)


def main():
    os.makedirs(PREVIEW, exist_ok=True)
    tabs = {size: tab(size) for size in TABS}
    for size in (16, 32):
        save_png(tabs[size], os.path.join(ICONS, f"favicon-{size}x{size}.png"))
    images = [Image.fromarray(tabs[size]) for size in sorted(TABS, reverse=True)]
    images[0].save(os.path.join(ICONS, "favicon.ico"), sizes=[(size, size) for size in TABS], append_images=images[1:])
    kinds = {"android-chrome": tile(64, True), "maskable": tile(64, False, SAFE), "monochrome": shape(64)}
    for name, a in kinds.items():
        for k in (3, 8):
            save_png(enlarged(a, k), os.path.join(ICONS, f"{name}-{64 * k}x{64 * k}.png"))
    save_png(enlarged(tile(60, False), 3), os.path.join(ICONS, "apple-touch-icon.png"))

    b = np.zeros((130, 404, 4), np.uint8)
    for row, ground in enumerate(("dfe1e8", "2b2c33")):
        fill(b, 0, row * 65, 403, row * 65 + 64, rgb(ground))
        x = 6
        for size in TABS:
            over(b, tabs[size], x, row * 65 + 32 - size // 2)
            x += size + 8
        over(b, kinds["android-chrome"], 136, row * 65)
        # Cut to the circle that is always kept, which is the hardest mask there is.
        cut = kinds["maskable"].copy()
        Y, X = np.mgrid[0:64, 0:64] - 31.5
        cut[np.hypot(X, Y) > 64 * 0.4] = 0
        over(b, kinds["maskable"], 204, row * 65)
        over(b, cut, 270, row * 65)
        fill(b, 338, row * 65, 401, row * 65 + 63, rgb("3d5a4c"))
        over(b, kinds["monochrome"], 338, row * 65)
    Image.fromarray(enlarged(b, 5)).convert("RGB").save(os.path.join(PREVIEW, "icons.png"))
    print("icons of", ", ".join(map(str, (*TABS, 180, 192, 512))), "pixels")


if __name__ == "__main__":
    main()
