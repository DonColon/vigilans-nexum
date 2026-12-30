"""The list of all tiles. Modules add to it when they are imported, in the order that decides the index of a tile.

A tile that spans several cells is an object. "name~1" is the second frame of the animated tile "name".
"""

import numpy as np
from autotile import BLOB
from lib import TILE, over, shadow
from textures import new

TILES = {}  # name -> dict(name, img, terrain, group); terrain None where the ground below decides
AUTOTILES = {}  # name -> {mask of the neighbours: name of the tile}


def frame_name(name, frame):
    return name if frame == 0 else f"{name}~{frame}"


class Group:
    """Tiles that belong together and lie together in the atlas."""

    def __init__(self, name):
        self.name = name

    def tile(self, name, img, terrain=None):
        if name in TILES:
            raise ValueError(f"{name} is defined twice")
        TILES[name] = dict(name=name, img=img, terrain=terrain, group=self.name)

    def add_prop(self, name, draw, terrain="wall", w=1, h=1, shaded=True):
        """An object of w times h cells: draw(a) paints it, shaded puts a shadow below it."""
        a = new(w, h)
        if shaded:
            shadow(a, w * TILE // 2 + 1, h * TILE - 4, w * 10.5, 3)
        b = np.zeros_like(a)
        draw(b)
        over(a, b)
        self.tile(name, a, terrain)

    def prop(self, name, *options, **named_options):
        """add_prop as a decorator."""

        def add(draw):
            self.add_prop(name, draw, *options, **named_options)
            return draw

        return add


def register_autotile(name, draw, terrain, frames=1):
    """47 tiles that join on their own: draw(m, frame) paints the one for the neighbours in the mask m."""
    group = Group(f"auto_{name}")
    for frame in range(frames):
        for m in BLOB:
            group.tile(frame_name(f"{name}_{m}", frame), draw(m, frame), terrain)
    AUTOTILES[name] = {m: f"{name}_{m}" for m in BLOB}


def register_line(name, draw, terrain):
    """16 tiles for fences and walls: draw(m) with the bits 1 north, 2 east, 4 south, 8 west."""
    group = Group(f"line_{name}")
    for m in range(16):
        group.tile(f"{name}_{m}", draw(m), terrain)
