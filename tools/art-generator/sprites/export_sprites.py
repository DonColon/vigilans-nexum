"""Writes the finished sprites and the modular layers to src/assets/sprites and an overview to output/.

Run: python tools/art-generator/sprites/export_sprites.py  (needs numpy and Pillow, see README.md)
"""

import json
import os
import shutil
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))  # for lib.py, which the tileset shares

import modular  # noqa: E402
from lib import COLORS, over, scale  # noqa: E402
from roster import finished_figures  # noqa: E402

ASSETS = os.path.join(HERE, "..", "..", "..", "src", "assets", "sprites")
PREVIEW = os.path.join(HERE, "output")
CELL = 48


def meadow(height, width):
    """Empty preview, green like the ground the figures stand on."""
    a = np.zeros((height, width, 4), np.uint8)
    a[...] = (*COLORS["grass"][3], 255)
    return a


def write_figures(figures):
    """Writes one PNG per figure and lists them in sprites.json."""
    listed = []
    for (group, name), (sheet, size) in figures.items():
        sprite_id = f"{group}/{name}".replace("_", "-")
        path = os.path.join(ASSETS, f"{sprite_id}.png")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        Image.fromarray(sheet).save(path)
        listed.append(dict(id=sprite_id, frame=size))
    content = dict(
        rows=["idle_diagonal", "walk_down", "walk_diagonal_left", "walk_up"],
        frames=4,
        right="mirror walk_diagonal_left",
        footY={"32": 29, "48": 44},
        sprites=listed,
    )
    with open(os.path.join(ASSETS, "sprites.json"), "w", encoding="utf-8", newline="\n") as file:
        json.dump(content, file, ensure_ascii=False, indent=1)


def preview_all(figures, columns=14):
    """The first frame of every figure."""
    a = meadow(-(-len(figures) // columns) * CELL, columns * CELL)
    for i, (sheet, size) in enumerate(figures.values()):
        x, y = i % columns * CELL + (CELL - size) // 2, i // columns * CELL + CELL - size - (6 if size == 32 else 0)
        over(a, sheet[:size, :size], x, y)
    scale(a, 3).save(os.path.join(PREVIEW, "all-sprites.png"))


def preview_mounts(figures):
    """Every mounted figure in motion, one column each."""
    sheets = [sheet for (_, name), (sheet, size) in figures.items() if size == CELL and name not in ("beast", "golem")]
    pictures = []
    for frame in range(4):
        a = meadow(4 * (CELL + 4), len(sheets) * (CELL + 2))
        for i, sheet in enumerate(sheets):
            for row in range(4):
                part = sheet[row * CELL : (row + 1) * CELL, frame * CELL : (frame + 1) * CELL]
                over(a, part, i * (CELL + 2) + 1, row * (CELL + 4) + 2)
        pictures.append(scale(a, 2).convert("RGB").quantize(255, dither=0))
    path = os.path.join(PREVIEW, "animated-mounts.gif")
    pictures[0].save(path, save_all=True, append_images=pictures[1:], duration=190, loop=0)


def main():
    shutil.rmtree(PREVIEW, ignore_errors=True)
    os.makedirs(PREVIEW)
    figures = finished_figures()
    write_figures(figures)
    preview_all(figures)
    preview_mounts(figures)
    layers = modular.export(os.path.join(ASSETS, "modular"))
    print(len(figures), "sprites,", ", ".join(f"{len(layers[kind])} {kind}" for kind in ("bodies", "heads", "weapons", "mounts")))


if __name__ == "__main__":
    main()
