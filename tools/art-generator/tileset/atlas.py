"""Packs all tiles into one atlas. Index = row * COLUMNS + column. Objects stay in one piece."""

import numpy as np

# The order of these modules decides the index of every tile: new tiles go to the end of additions.py.
import grounds  # noqa: F401
import transitions  # noqa: F401
import nature  # noqa: F401
import ways  # noqa: F401
import houses  # noqa: F401
import interiors  # noqa: F401
import monuments  # noqa: F401
import objects  # noqa: F401
import ships  # noqa: F401
import mechanisms  # noqa: F401
import effects  # noqa: F401
import nexus  # noqa: F401
import interface  # noqa: F401
from additions import ADDITIONS
from lib import TILE
from registry import TILES

COLUMNS = 48
BY_HEIGHT = ("nature", "object", "monument", "ship", "mechanism")  # packed with their tallest objects first


def ordered_groups():
    """The tiles group by group: everything, then the animation frames, then what was added later."""
    groups = {}
    for tile in TILES.values():
        if "~" not in tile["name"] and tile["group"] not in ADDITIONS:
            groups.setdefault(tile["group"], []).append(tile)
    for name in BY_HEIGHT:
        groups[name].sort(key=lambda tile: -tile["img"].shape[0])
    frames = [tile for tile in TILES.values() if "~" in tile["name"]]
    added = [[tile for tile in TILES.values() if tile["group"] == name] for name in ADDITIONS]
    return [*groups.values(), frames, *added]


def first_gap(taken, top, w, h):
    y = top
    while True:
        for x in range(COLUMNS - w + 1):
            cells = {(x + i, y + j) for i in range(w) for j in range(h)}
            if not cells & taken:
                taken |= cells
                return x, y
        y += 1


def pack():
    """-> {name: (column, row, width, height)}, number of rows. Every group starts on a new row."""
    taken = set()
    places = {}
    top = 0
    for tiles in ordered_groups():
        bottom = top
        for tile in tiles:
            h, w = tile["img"].shape[0] // TILE, tile["img"].shape[1] // TILE
            x, y = first_gap(taken, top, w, h)
            places[tile["name"]] = (x, y, w, h)
            bottom = max(bottom, y + h)
        top = bottom
    return places, top


PLACES, ROWS = pack()


def tile_index(name, i=0, j=0):
    """The index of a tile, or of the cell i, j of an object."""
    x, y, _, _ = PLACES[name]
    return (y + j) * COLUMNS + x + i


def paint():
    a = np.zeros((ROWS * TILE, COLUMNS * TILE, 4), np.uint8)
    for name, tile in TILES.items():
        x, y, w, h = PLACES[name]
        a[y * TILE : (y + h) * TILE, x * TILE : (x + w) * TILE] = tile["img"]
    return a


def terrain_by_index():
    """The terrain of every cell that is more than a haze or a shadow."""
    terrain = {}
    for name, tile in TILES.items():
        if not tile["terrain"]:
            continue
        _, _, w, h = PLACES[name]
        for j in range(h):
            for i in range(w):
                if tile["img"][j * TILE : (j + 1) * TILE, i * TILE : (i + 1) * TILE, 3].max() > 150:
                    terrain[tile_index(name, i, j)] = tile["cells"][j][i] if "cells" in tile else tile["terrain"]
    return terrain


def animations():
    """-> {index of the first frame: indices of the four frames}. Two frames swing back and forth."""
    moving = {}
    for name in TILES:
        if "~" not in name:
            continue
        base, frame = name.split("~")
        _, _, w, h = PLACES[base]
        for j in range(h):
            for i in range(w):
                first = tile_index(base, i, j)
                moving.setdefault(first, [first] * 4)[int(frame)] = tile_index(name, i, j)
    for first, frames in moving.items():
        if frames[2] == first and frames[3] == first and frames[1] != first:
            frames[3] = frames[1]
    return moving


ATLAS = paint()
TERRAIN = terrain_by_index()
ANIMATIONS = animations()
