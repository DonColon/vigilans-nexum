"""Draws the emblem of the start screen into src/assets/title/emblem.png.

Three cells side by side, the emblem in the middle of each: the light behind it, the emblem before it is lit, and the
emblem in gold. The game fills the second with the third while it fetches the title
(src/game/campaign/view/StartScreen.ts, which holds the sizes too).

Run: python tools/art-generator/title/export_start.py  (needs numpy and Pillow, see ../README.md)
"""

import os

import numpy as np

from emblem import emblem, GOLD, NIGHT  # first, because it makes lib.py known
from lib import over, rgb, save_png

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(HERE, "..", "..", "..", "src", "assets", "title", "emblem.png")
CELL, SIZE, MARGIN = 256, 128, 4
# The unlit emblem, from its dark lines to its light edges.
UNLIT, UNLIT_EDGE = rgb("2a3160"), rgb("414a80")
# The light falls off in rings, like the other lights of the pixel art.
RINGS, STRONGEST = 14, 150


def light():
    a = np.zeros((CELL, CELL, 4), np.uint8)
    y, x = np.mgrid[0:CELL, 0:CELL] - (CELL - 1) / 2
    near = np.clip(1 - np.hypot(x, y) / (CELL / 2), 0, 1)
    # A checkered half step softens the edge from ring to ring.
    checker = (np.indices((CELL, CELL)).sum(0) % 2) * 0.5
    ring = np.floor(near * RINGS + checker) / RINGS
    a[..., :3] = rgb("e08a2e")
    a[..., 3] = np.clip(ring, 0, 1) ** 1.6 * STRONGEST
    return a


def unlit(gold):
    a = gold.copy()
    ink = (gold[..., :3] == NIGHT).all(-1)
    edge = (gold[..., :3] == GOLD[4]).all(-1) | (gold[..., :3] == GOLD[5]).all(-1)
    a[(gold[..., 3] > 0) & ~ink, :3] = UNLIT
    a[(gold[..., 3] > 0) & edge, :3] = UNLIT_EDGE
    return a


def main():
    sheet = np.zeros((CELL, CELL * 3, 4), np.uint8)
    sheet[:, :CELL] = light()
    gold = emblem(SIZE, MARGIN)
    corner = (CELL - gold.shape[0]) // 2
    over(sheet, unlit(gold), CELL + corner, corner)
    over(sheet, gold, 2 * CELL + corner, corner)
    save_png(sheet, TARGET)
    print("emblem of", gold.shape[0], "pixels from", corner, "in cells of", CELL)


if __name__ == "__main__":
    main()
